"""Synthetic controlled real-render trial. Local assets only; no original/private UI."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[3]
LAB=ROOT/"lab/chatgpt/v0.3.0-atlas-integration/morphe/atlas"
sys.path.insert(0,str(LAB))
from typography_lab import specimen, JS
from visual_rhythm import profile

# Each treatment is a deliberately chosen hypothesis, not a sector -> style mapping.
# The names in the paired candidate list are common runner platform fonts, not
# assets shipped to ChatGPT. The actual family is checked with CDP.
CASES=[
    dict(id="consultancy",title="Complejidad, en orden.",heading="Diseñamos sistemas útiles.",body="Conecta decisiones, procesos y personas.",
         families=["Liberation Serif","DejaVu Sans"],body_family="DejaVu Sans",reason="Editorial display hierarchy paired with clear service labels",
         accent="#22445b",paper="#f2eee5",ink="#18313e",direction="narrative",
         markup='<section class="opening"><h1>Complejidad, en orden.</h1><p>Conecta decisiones, procesos y personas.</p><button id="action">Ver servicios</button></section><section class="secondary" id="details" hidden><h2>Diseñamos sistemas útiles.</h2><p>Arquitectura e integración.</p></section>'),
    dict(id="observability",title="Estado del servicio",heading="Latencia p95",body="Revisa los cambios y prioriza la interrupción.",
         families=["DejaVu Sans","Liberation Sans"],body_family="DejaVu Sans",reason="Compact sans labels and separate monospaced metric values",
         accent="#49d0b3",paper="#182524",ink="#effaf7",direction="dense",
         markup='<section class="opening"><h1>Estado del servicio</h1><p>Revisa los cambios y prioriza la interrupción.</p><button id="action">Ver intervalo 24 h</button></section><section class="secondary"><h2>Latencia p95</h2><strong id="value" class="data">123 ms</strong><p id="details" hidden>Intervalo: 24 horas</p></section>'),
    dict(id="productivity",title="Empecemos por ti.",heading="¿Qué quieres organizar?",body="Elige la primera tarea que te gustaría completar.",
         families=["DejaVu Serif","Liberation Sans"],body_family="Liberation Sans",reason="Friendly editorial heading with standard readable controls",
         accent="#7561a8",paper="#f4f0f8",ink="#30243d",direction="step",
         markup='<section class="opening"><h1>Empecemos por ti.</h1><p>Elige la primera tarea que te gustaría completar.</p><label>Tu nombre <input id="input" required autocomplete="off"></label><button id="action">Continuar</button></section><section class="secondary" id="details" hidden><h2>¿Qué quieres organizar?</h2><label><input type="checkbox"> Mi semana</label></section>'),
    dict(id="commerce",title="Pedidos del día",heading="Por preparar",body="Filtra pedidos y confirma el estado de pago.",
         families=["Liberation Sans","DejaVu Sans"],body_family="Liberation Sans",reason="Dense and familiar compact business hierarchy",
         accent="#246344",paper="#f1f4ee",ink="#24372a",direction="ledger",
         markup='<section class="opening"><h1>Pedidos del día</h1><p>Filtra pedidos y confirma el estado de pago.</p><button id="action">Solo pendientes</button></section><section class="secondary"><h2>Por preparar</h2><table><thead><tr><th>Pedido</th><th>Estado</th><th>Total</th></tr></thead><tbody><tr><td class="data">1048</td><td>Pendiente</td><td>12,50</td></tr><tr id="ready"><td class="data">1047</td><td>Preparado</td><td>23,60</td></tr></tbody></table><p id="details" hidden>1 pedido pendiente</p></section>'),
    dict(id="hospitality",title="Una pausa junto al mar.",heading="Planifica tu estancia",body="Encuentra un momento para descansar.",
         families=["Liberation Serif","DejaVu Serif"],body_family="DejaVu Serif",reason="Quiet editorial display with readable booking controls",
         accent="#8b4a33",paper="#f6eadb",ink="#462f27",direction="guest",
         markup='<section class="opening"><h1>Una pausa junto al mar.</h1><p>Encuentra un momento para descansar.</p><button id="action">Consultar estancia</button></section><section class="secondary" id="details" hidden><h2>Planifica tu estancia</h2><label>Huéspedes <input id="guests" type="number" min="1" max="4" value="2"></label></section>')
]
WIDTHS=(320,390,768,1440)
BASE_CSS='''*{box-sizing:border-box}body{margin:0;line-height:1.45}main{max-width:1040px;margin:auto;padding:clamp(18px,4vw,56px)}section{min-width:0;padding:clamp(16px,4vw,40px)}h1{font-size:clamp(32px,5vw,68px);line-height:1.12;margin:0 0 16px;overflow-wrap:break-word}h2{font-size:clamp(22px,3vw,32px);margin:0 0 12px}p{max-width:54ch}button,input{font:inherit;max-width:100%;min-height:44px}button{cursor:pointer;border:1px solid currentColor;background:transparent;color:inherit;padding:9px 16px;border-radius:5px;margin:10px 0}button:focus-visible,input:focus-visible{outline:3px solid currentColor;outline-offset:3px}input:not([type=checkbox]){display:block;width:min(100%,320px);padding:8px}label{display:block}table{border-collapse:collapse;width:100%;text-align:left}th,td{border-bottom:1px solid currentColor;padding:10px 5px;overflow-wrap:anywhere}strong.data{display:block;font-size:42px}#sample{position:fixed;bottom:0;right:0;pointer-events:none} @media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}'''
def page_html(case,treatment):
    c=case
    display=c["families"][0] if treatment else "Liberation Sans"
    body=c["body_family"] if treatment else "Liberation Sans"
    geometry={
      "narrative": "main{display:grid;grid-template-columns:1.4fr 1fr;align-items:center}.opening{border-left:4px solid var(--accent)}",
      "dense": "main{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px}.secondary{border:1px solid var(--accent)}",
      "step": "main{max-width:650px}.opening{border-top:5px solid var(--accent)}.secondary{border-top:1px solid var(--accent)}",
      "ledger": "main{max-width:980px}.opening{padding-bottom:12px}.secondary{border-top:3px solid var(--accent)}",
      "guest": "main{max-width:900px}.opening{text-align:center;padding:clamp(28px,8vw,80px) 16px;border-top:1px solid var(--accent);border-bottom:1px solid var(--accent)}.opening p{margin-inline:auto}"
    }[c["direction"]] if treatment else "section{border:1px solid #aaa;margin-bottom:12px}"
    accent,paper,ink=(c["accent"],c["paper"],c["ink"]) if treatment else ("#4d4d4d","#fff","#222")
    data="Liberation Mono" if treatment and c["id"] in ("observability","commerce") else body
    style=BASE_CSS+f':root{{--accent:{accent}}}body{{background:{paper};color:{ink};font-family:"{body}"}}h1,h2,#sample{{font-family:"{display}"}}.data{{font-family:"{data}";font-variant-numeric:tabular-nums}}'+geometry+'@media(max-width:700px){main{display:block}.opening,.secondary{margin-block-end:10px}}'
    script="""<script>const action=document.querySelector('#action'),details=document.querySelector('#details');action.addEventListener('click',()=>{
      const input=document.querySelector('#input');if(input&&!input.reportValidity())return;
      details.hidden=!details.hidden;action.setAttribute('aria-expanded',String(!details.hidden));
      const ready=document.querySelector('#ready');if(ready)ready.hidden=!details.hidden;
      const value=document.querySelector('#value');if(value)value.textContent=details.hidden?'123 ms':'151 ms';
    });action.setAttribute('aria-expanded','false');action.setAttribute('aria-controls','details');</script>"""
    return f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{c["id"]}</title><style>{style}</style></head><body><main>{c["markup"]}</main><span id="sample" aria-hidden="true">¿Cómo? Ñá 12,50</span>{script}</body></html>',display,body,data

def fonts_for(page,selector):
    cdp=page.context.new_cdp_session(page)
    try:
        cdp.send("DOM.enable");cdp.send("CSS.enable")
        root=cdp.send("DOM.getDocument")["root"]["nodeId"]
        node=cdp.send("DOM.querySelector",{"nodeId":root,"selector":selector})["nodeId"]
        return {r["familyName"] for r in cdp.send("CSS.getPlatformFontsForNode",{"nodeId":node})["fonts"] if r["glyphCount"]}
    finally:cdp.detach()

def inspect(page,selector,expected):
    actual=fonts_for(page,selector)
    assert actual=={expected},(selector,expected,actual)
    return sorted(actual)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",required=True,type=Path);p.add_argument("--chromium")
    args=p.parse_args(); out=args.output;out.mkdir(parents=True,exist_ok=True)
    results=[]; specimens=[]
    fonts={s.strip() for s in subprocess.check_output(["fc-list",":","family"],text=True).replace(",","\n").splitlines()}
    required={f for c in CASES for f in c["families"]}|{"Liberation Mono"}
    assert required<=fonts,("missing platform font(s)",required-fonts)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=args.chromium,headless=True)
        for case in CASES:
            # Actual comparable display specimens, using the existing lab function.
            for family in case["families"]:
                for width in WIDTHS:
                    page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
                    page.set_content(specimen(family,[case["title"],case["heading"],case["body"]]))
                    page.evaluate("document.fonts.ready")
                    ms=page.evaluate(JS)
                    actual=inspect(page,"h1",family)
                    # The lab control can expose a wrapping problem. Record it instead
                    # of falsely equating a specimen with the final adjusted layout.
                    specimens.append({"case":case["id"],"family":family,"width":width,"actual":actual,
                                      "metrics":ms,"overflow":page.evaluate("document.documentElement.scrollWidth>innerWidth")})
                    page.close()
            for variant in ("control","treatment"):
                html,display,body,data=page_html(case,variant=="treatment")
                for width in WIDTHS:
                    page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
                    errors=[]; external=[]
                    page.on("pageerror",lambda e:errors.append(str(e)))
                    page.on("request",lambda r:external.append(r.url) if r.url.startswith(("http:","https:")) else None)
                    page.set_content(html);page.evaluate("document.fonts.ready")
                    measured={"h1":inspect(page,"h1",display),"body":inspect(page,".opening p",body),
                              "control":inspect(page,"#action",body),"glyphs":inspect(page,"#sample",display)}
                    page.locator("#sample").evaluate("e=>e.remove()")
                    if page.locator(".data").count():
                        measured["data"]=inspect(page,".data",data)
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
                    if case["id"]=="productivity":
                        page.locator("#action").click()
                        assert page.locator("#details").is_hidden()
                        page.locator("#input").fill("Ana")
                    page.locator("#action").focus();page.keyboard.press("Enter")
                    assert page.locator("#details").is_visible()
                    assert page.locator("#action").get_attribute("aria-expanded")=="true"
                    if case["id"]=="commerce":assert page.locator("#ready").is_hidden()
                    if case["id"]=="observability":assert page.locator("#value").inner_text()=="151 ms"
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
                    if width in (390,1440):page.screenshot(path=str(out/f'{case["id"]}-{variant}-{width}.png'),full_page=True,animations="disabled")
                    # Capture real section geometry, then call existing rhythm lab.
                    details=page.evaluate(r'''()=>({page:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],viewport:[innerWidth,innerHeight],sections:[...document.querySelectorAll("main>section:not([hidden])")].map((e,i)=>{let b=e.getBoundingClientRect();return {id:"section"+i,heading:e.querySelector("h1,h2").textContent,y:b.y,h:b.height,w:b.width,words:e.innerText.split(/\s+/).length,bg:getComputedStyle(e).backgroundColor}}),headings:[...document.querySelectorAll("h1,h2")].filter(e=>e.getClientRects().length).map(e=>{let b=e.getBoundingClientRect();return {tag:e.tagName.toLowerCase(),x:b.x,y:b.y,h:b.height,size:parseFloat(getComputedStyle(e).fontSize),align:getComputedStyle(e).textAlign}}),images:[]})''')
                    import hashlib
                    rhythm=profile({"file":case["id"],"sha256":hashlib.sha256(html.encode()).hexdigest(),"details":details})
                    page.keyboard.press("Enter")
                    assert page.locator("#details").is_hidden()
                    assert page.locator("#action").get_attribute("aria-expanded")=="false"
                    assert page.evaluate("document.activeElement.id")=="action"
                    assert not errors and not external,(errors,external)
                    results.append({"case":case["id"],"variant":variant,"width":width,"actual_fonts":measured,
                                    "geometry":rhythm,"interaction":"pass","overflow":False,"errors":errors})
                    page.close()
            print("PASS",case["id"],"8 interface renders, 8 type specimens")
        report={"schema":"morphe.f41.visual-trial/1","browser":browser.version,"results":results,
                "specimens":specimens,"interface_count":len(results),"specimen_count":len(specimens),
                "quality_verified":False,"limits":"Synthetic control/treatment with fixed content; locally installed runner fonts, not original F4 artifact reproduction, web font delivery, independent model behavior or aesthetic approval."}
        browser.close()
    assert len(results)==40 and len(specimens)==40
    (out/"result.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print("PASS F4.1: 40 interface renders, 40 comparative type specimens; actual fonts, state, keyboard, geometry, no overflow or external requests")
if __name__=="__main__":main()
