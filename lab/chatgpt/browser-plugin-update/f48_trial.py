"""Matched synthetic controls. Standalone Playwright lab, never shipped."""
from pathlib import Path
import json, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "atlas"))
from mobile_retrieval import continuity

CASES = {
    "network": ("Payments degraded", "Investigate", "API incident", "Latency history"),
    "furniture": ("Duna · S/ 4800", "Choose fabric", "Current photo: rust", "Full product outline"),
    "reservation": ("Dinner for two", "Choose time", "Friday", "Seasonal menu"),
    "programme": ("Concert · Hall A", "Save date", "My agenda", "Programme"),
}
def page_html(case, treatment):
    title, action, detail, secondary = CASES[case]
    priority = f'<section id="priority"><h1>{title}</h1><button id="act">{action}</button></section>'
    context = f'<aside id="context">{secondary}</aside>'
    return """<!doctype html><html lang="en"><meta charset="utf-8"><style>
    *{box-sizing:border-box}body{margin:0;font:18px system-ui;padding:16px;color:#153632}
    aside{background:#e0eee9;border-radius:18px;min-height:95vh;padding:24px}
    section{padding-bottom:20px}button{font:inherit;padding:12px;border-radius:10px}
    dialog{max-width:90vw;border:1px solid;border-radius:16px}h1{font-size:30px}
    @media(min-width:1000px){main{display:grid;grid-template-columns:1fr 1fr;gap:20px}}
    </style><main>""" + (priority+context if treatment else context+priority) + f"""
    </main><output></output><dialog aria-label="{action}"><h2>{detail}</h2>
    <button id="confirm">{action}</button></dialog>
    <script>
    (()=>{{ const modal=document.querySelector('dialog');
    document.querySelector('#act').onclick=()=>modal.showModal();
    document.querySelector('#confirm').onclick=()=>{{
      document.querySelector('output').value='{detail}';
      modal.close()
    }}
    }})();</script></html>"""

def run(out):
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    with sync_playwright() as p:
        browser=p.chromium.launch()
        context=browser.new_context()
        for case, (_,action,detail,_) in CASES.items():
            choices=[]
            for treatment in (False,True):
                spec=dict(flows=[])
                for w,h in ((320,568),(390,844),(768,900),(1440,900)):
                    # Previous keyboard activation may have scrolled the previous document.
                    page=context.new_page()
                    page.set_viewport_size(dict(width=w,height=h))
                    page.set_content(page_html(case,treatment))
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    order=page.locator("main>*").evaluate_all("els=>els.map(e=>e.id)")
                    assert page.evaluate("scrollY===0")
                    box=page.locator("#act").bounding_box()
                    visible=(box["y"]>=0 and box["y"]+box["height"]<=h)
                    print(case,w,treatment,box,flush=True)
                    if treatment or w>=1000:assert visible
                    else:assert not visible
                    if w in (320,1440):
                        key="narrow" if w==320 else "wide"
                        spec[key]=order
                        spec[key+"_visible"]=["priority"] if visible else ["context"]
                    page.screenshot(path=str(out/f"{case}-{w}-{int(treatment)}.png"))
                    page.keyboard.press("Tab")
                    assert page.locator("#act:focus").count()==1
                    page.keyboard.press("Enter")
                    assert page.get_by_role("dialog").is_visible()
                    assert page.locator("dialog").evaluate("e=>e.scrollWidth<=e.clientWidth")
                    page.keyboard.press("Escape")
                    assert page.locator("#act:focus").count()==1 and not page.locator("output").inner_text()
                    page.keyboard.press("Enter")
                    page.keyboard.press("Enter")
                    assert page.locator("output").inner_text()==detail
                    assert page.locator("#act:focus").count()==1
                    rows.append(dict(case=case,width=w,treatment=treatment,visible=visible,action=action,returned=True,box=box))
                    page.close()
                spec["flows"]=[action,"cancel","commit"]
                choices.append(spec)
            req=dict(regions=["priority","context"],flows=[action,"cancel","commit"],first_view=["priority"])
            assert continuity(req,choices,0)["errors"]
            assert not continuity(req,choices,1)["errors"]
        browser.close()
    assert len(rows)==32
    (out/"matched.json").write_text(json.dumps(rows,indent=2)+"\n")
    print("PASS 32 synthetic renderings with action, cancel, commit and focus return")
if __name__=="__main__":
    run(Path(sys.argv[1]))
