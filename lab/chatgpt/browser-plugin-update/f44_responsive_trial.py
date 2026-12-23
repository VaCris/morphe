"""Matched synthetic browser fixture: viewport focal bounds/content/focus, not aesthetics."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright

# Synthetic image geometry sentinel, not a reference or proposed production artwork.
IMAGE="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 400'%3E%3Crect width='600' height='400' fill='%23dad7d0'/%3E%3Ccircle cx='300' cy='200' r='50' fill='%23753522'/%3E%3C/svg%3E"
def render(media,treatment):
    picture=f'<figure><img src="{IMAGE}" alt="Synthetic focal marker"><p id="fallback" hidden>Image unavailable</p></figure>' if media else ''
    content='<div class="copy"><h1>Explore the collection</h1><p>Available details and selection.</p><button id="action" aria-expanded="false" aria-controls="detail">Explore details</button><p id="detail" hidden role="status">Details available</p></div>'
    if not media:content=content.replace("Explore the collection","Service health")
    css='''*{box-sizing:border-box}body{margin:0;font:16px/1.5 sans-serif;background:#faf6f1;color:#282420}main{max-width:1200px;margin:auto;padding:20px}.hero{display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:center}h1{font-size:clamp(30px,5vw,60px);line-height:1.1;margin:0}figure{margin:0;min-width:0}img{display:block;width:100%;height:380px;object-fit:cover;object-position:center}button{padding:12px;min-height:44px;color:inherit;background:transparent;border:1px solid;border-radius:8px;cursor:pointer}button:focus-visible{outline:3px solid #753522;outline-offset:3px}[hidden]{display:none!important}@media(max-width:680px){.hero{grid-template-columns:1fr}img{height:380px}}'''
    if treatment:css+='@media(max-width:680px){.hero{gap:16px}img{height:clamp(150px,42vw,265px);object-position:50% 50%}}'
    if not media:css+='.hero{display:block;max-width:650px}'
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fixture</title><style>{css}</style><main><section class="hero">{content}{picture}</section></main><script>const b=document.querySelector("#action"),d=document.querySelector("#detail");b.onclick=()=>{{d.hidden=!d.hidden;b.setAttribute("aria-expanded",String(!d.hidden))}};const img=document.querySelector("img");if(img)img.onerror=()=>{{img.hidden=true;document.querySelector("#fallback").hidden=false}}</script></html>'
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);p.add_argument("--chromium");a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True);rows=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=a.chromium,headless=True,args=["--no-sandbox"])
        for media in (True,False):
            for width in (320,390,768,1440):
                for treatment in (False,True):
                    page=browser.new_page(viewport={"width":width,"height":800},reduced_motion="reduce")
                    page.set_content(render(media,treatment),wait_until="load")
                    d=page.evaluate("""()=>{let b=document.querySelector('button').getBoundingClientRect(),i=document.querySelector('img');let r=i?.getBoundingClientRect();return {overflow:document.documentElement.scrollWidth>innerWidth,actionBottom:b.bottom,imageBottom:r?.bottom??null,imageHeight:r?.height??null,loaded:i?i.complete&&i.naturalWidth>0:true}}""")
                    assert not d["overflow"] and d["actionBottom"]<=800 and d["loaded"]
                    page.keyboard.press("Tab")
                    assert page.locator("#action").evaluate("(e)=>document.activeElement===e")
                    page.keyboard.press("Enter")
                    assert page.locator("#detail").is_visible() and page.locator("#action").get_attribute("aria-expanded")=="true"
                    page.keyboard.press("Enter")
                    assert not page.locator("#detail").is_visible()
                    if media:
                        page.locator("img").evaluate("(e)=>e.src='data:image/png;base64,invalid'")
                        page.locator("#fallback").wait_for(state="visible")
                        assert page.locator("img").is_hidden() and page.locator("#action").is_visible()
                    else:assert page.locator("img").count()==0
                    rows.append(dict(media=media,width=width,treatment=treatment,measurements=d,keyboard=True,fallback=True))
                    page.close()
        browser.close()
    for width in (320,390):
        pair=[r for r in rows if r["media"] and r["width"]==width]
        assert pair[1]["measurements"]["imageBottom"]<pair[0]["measurements"]["imageBottom"]
    (a.output/"results.json").write_text(json.dumps({"fixture":"synthetic geometry; not actual-model output","rows":rows},indent=2))
    print(f"PASS {len(rows)} matched renders; focus, activation, image failure/no media, action visible, responsive bounds")
if __name__=="__main__":main()
