"""Synthetic layout comparisons. Each viewport starts in an isolated browser context."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

CASES = {
    "rail": ("VÍA SUR   /   SALIDAS", "Lima → Huancayo", "08:40", "Andén 3 · A tiempo",
             "Consultar las paradas", "Chosica · Matucana · La Oroya · Huancayo"),
    "library": ("Fondo del Pacífico", "Los ríos profundos", "1958", "José María Arguedas",
                "Ver ubicación del ejemplar", "Sala de literatura peruana · Estante 12 · Ejemplar 2")
}

def screen(name, alternate):
    brand,title,value,caption,action,detail=CASES[name]
    return f"""<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{brand}</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;font:17px Arial,sans-serif}}
main{{margin:auto;width:min(88%,920px);padding:5vh 0}}
header{{padding-bottom:16px;border-bottom:1px solid;letter-spacing:.08em;font-weight:bold}}
section{{display:flex;flex-direction:column;gap:12px;margin:5vh 0 24px}}
h1,p{{margin:0}}h1{{font-size:clamp(26px,5vw,62px);line-height:1.2}}
strong{{font:700 clamp(54px,12vw,146px)/1.25 monospace;letter-spacing:-.06em}}
button{{padding:14px 18px;min-height:48px;max-width:100%;border:none;background:var(--ink);color:var(--paper);font:inherit;border-radius:12px;cursor:pointer}}
button:focus-visible{{outline:3px solid var(--ink);outline-offset:4px}}
dialog{{width:min(88%,430px);background:var(--paper);color:var(--ink);border:none;padding:24px;border-radius:18px;line-height:1.55}}
dialog::backdrop{{background:#06161fc9}}dialog p{{margin:16px 0 24px}}
.rail{{--paper:#112536;--ink:#bcf98a;color:#fff;background:var(--paper)}}
.rail strong{{color:var(--ink);order:-1}}.rail p{{letter-spacing:.04em}}
.library{{--paper:#fff5df;--ink:#642339;color:var(--ink);background:var(--paper);text-align:center}}
.library h1,.library header{{font-family:Georgia,serif;font-weight:400}}
.library h1{{font-size:clamp(43px,8vw,95px);font-style:italic;text-wrap:balance}}
.library strong{{font:20px Georgia,serif;letter-spacing:.2em;order:1}}
.library button{{border-radius:36px}}
h1,strong,p,header{{padding-block:4px;overflow-wrap:anywhere}}header{{padding-bottom:16px}}button{{line-height:1.3}}body.alt{{text-align:left}}.alt section{{display:block;border-left:5px solid var(--ink);padding-left:16px}}
.alt h1{{font:700 clamp(26px,4vw,50px) Arial,sans-serif}}
.alt strong{{display:block;font:32px Georgia,serif;margin:18px 0;letter-spacing:0}}
</style><body class="{name} {'alt' if alternate else ''}"><main><header>{brand}</header>
<section><h1>{title}</h1><strong>{value}</strong><p>{caption}</p></section>
<button aria-haspopup="dialog" onclick="document.querySelector('dialog').showModal()">{action}</button>
<dialog aria-labelledby="heading"><b id="heading">{title}</b><p>{detail}</p>
<form method="dialog"><button autofocus>Volver</button></form></dialog></main></body></html>"""

def run(out, executable=None):
    out.mkdir(parents=True,exist_ok=False)
    rows=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=executable)
        for name in CASES:
            for variant in ("primary","alt"):
                html=screen(name,variant=="alt")
                (out/f"{name}-{variant}.html").write_text(html,encoding="utf-8")
                for w,h in [(320,568),(390,800),(768,800),(1440,800)]:
                    page=browser.new_page(viewport=dict(width=w,height=h),offline=True)
                    page.set_content(html)
                    trigger=page.locator("main>button")
                    modal=page.locator("dialog")
                    metrics={}
                    for state,control in [("start",trigger),("detail",modal.locator("button"))]:
                        box=control.bounding_box()
                        assert box and min(box["width"],box["height"])>=44
                        assert box["y"]>=0 and box["y"]+box["height"]<=h
                        assert page.evaluate("scrollY===0 && document.documentElement.scrollWidth<=innerWidth")
                        issues=page.evaluate("""() =>
                        [...document.querySelectorAll('main,header,section,h1,strong,p,button,dialog[open]')].flatMap(e=>{
                            if(!e.getClientRects().length)return [];
                            let b=e.getBoundingClientRect();
                            return b.left>=0 && b.right<=innerWidth && e.scrollWidth<=e.clientWidth+1 && e.scrollHeight<=e.clientHeight+1
                              ? [] : [[e.tagName,b.left,b.right,e.scrollWidth,e.clientWidth,e.scrollHeight,e.clientHeight]]
                        })""")
                        assert not issues,(name,variant,w,state,issues)
                        metrics[state]=box
                        page.screenshot(path=out/f"{name}-{variant}-{w}-{state}.png")
                        if state=="start":
                            page.keyboard.press("Tab")
                            assert trigger.evaluate("e=>e===document.activeElement")
                            page.keyboard.press("Enter")
                            assert modal.is_visible()
                    assert modal.locator("button").evaluate("e=>e===document.activeElement")
                    page.keyboard.press("Escape")
                    assert not modal.is_visible() and trigger.evaluate("e=>e===document.activeElement")
                    trigger.click()
                    modal.locator("button").click()
                    assert not modal.is_visible() and trigger.evaluate("e=>e===document.activeElement")
                    rows.append(dict(case=name,variant=variant,width=w,height=h,boxes=metrics))
                    page.close()
        browser.close()
    (out/"metrics.json").write_text(json.dumps(rows,indent=2))
    print("PASS F4.10",len(rows),"isolated runs",2*len(rows),"screens")

if __name__=="__main__":
    run(Path(sys.argv[1]),*sys.argv[2:])
