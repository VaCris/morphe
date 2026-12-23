"""Matched synthetic geometry fixtures; not independent model generations."""
import argparse,hashlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3]
CASES=json.loads((ROOT/"tests/fixtures/f42-context-cases.json").read_text())
# Separate hypotheses within equal markup/content; styles chosen for specific tasks,
# not a mapping of industry -> fixed radius/color/font.
DIRECTIONS={
 "consultancy":("editorial","Lo complejo, en orden.","Arquitectura e integración","Explora servicios","Modernización","Integración de sistemas","#18534e","#f8f5ed","Liberation Serif","DejaVu Sans"),
 "monitoring":("instrument","Salud de servicios","Latencia p95","Cambiar intervalo","API operativa · 120 ms","Base de datos · 284 ms","#92e0d2","#13252b","DejaVu Sans","DejaVu Sans"),
 "productivity":("guided","Organiza tu semana","Elige tu primer paso","Continuar","Trabajo","Personal","#295448","#ecf1dd","DejaVu Serif","Liberation Sans"),
 "commerce":("ledger","Pedidos del día","Revisa pago y despacho","Filtrar pendientes","Pedido 1048 · Pendiente","Pedido 1047 · Preparado","#274d39","#f4f6f0","Liberation Sans","Liberation Sans"),
 "library":("agenda","Un lugar para aprender","Agenda de enero","Ver actividades","08 enero · Lectura","12 enero · Taller","#273c9b","#fefbef","DejaVu Serif","DejaVu Sans"),
 "hospitality":("immersive","Una pausa junto al mar","Encuentra tu próxima estancia","Consultar disponibilidad","Habitación doble","Estancia de fin de semana","#75442b","#fff2df","Liberation Serif","DejaVu Serif"),
 "furniture":("comparison","Materiales que duran","Compara dimensiones y acabados","Ver detalles","Mesa de roble · 120 cm","Mesa de nogal · 160 cm","#504235","#f5f1eb","DejaVu Serif","Liberation Sans"),
 "studio":("portfolio","Ideas que toman forma","Explora proyectos seleccionados","Ver proyectos","Identidad cultural","Sistema editorial","#72385f","#f7eaf1","Liberation Sans","DejaVu Sans"),
 "banking":("guided","Configura tu cuenta","Comprueba tus datos","Continuar","Datos personales","Verificación","#204771","#f0f5f8","DejaVu Sans","Liberation Sans"),
 "health":("settings","Tus preferencias","Controla tus avisos","Revisar preferencias","Recordatorios de citas","Canal de notificación","#225a62","#eef7f6","Liberation Sans","DejaVu Sans"),
 "software":("editorial","Menos fricción, más claridad","Equipos conectados","Explorar funciones","Seguimiento de trabajo","Proyectos compartidos","#443588","#f5f0ff","DejaVu Sans","Liberation Sans"),
 "unknown":("settings","Solicita información","Describe tu consulta","Ver opciones","Consulta general","Seguimiento","#55574b","#f4f4ee","Liberation Sans","DejaVu Sans"),
}
BASE='''*{box-sizing:border-box}body{margin:0;line-height:1.55}main{max-width:1160px;margin:auto;padding:clamp(16px,4vw,56px)}header{padding:12px 0;border-bottom:1px solid currentColor;display:flex;gap:12px;align-items:center;justify-content:space-between;font-size:14px}h1{font-size:clamp(32px,6vw,72px);line-height:1.06;margin:0 0 14px;overflow-wrap:anywhere}h2{font-size:clamp(21px,3vw,34px);line-height:1.15;margin:0 0 12px}p{max-width:55ch;margin:0 0 12px}button,input{font:inherit;color:inherit;min-height:44px;max-width:100%}button{padding:9px 16px;cursor:pointer;border:1px solid currentColor;background:transparent}button:focus-visible,input:focus-visible{outline:3px solid currentColor;outline-offset:3px}input{display:block;margin:8px 0;width:min(100%,340px);padding:8px}section,article{min-width:0}.opening{padding:clamp(20px,4vw,48px);margin-top:18px}.content{padding:clamp(15px,3vw,32px)}.entry{padding:18px;overflow-wrap:anywhere}.entry p{margin:0}#detail{padding:16px;border-top:1px solid currentColor}[hidden]{display:none!important}@media(max-width:680px){main{padding:16px}.layout{display:block!important}.opening,.content{margin-block:16px}.entries{display:block!important}.entry{margin-bottom:8px}}@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}'''
CONTROL='''.opening{border:1px solid #a4a7a4;border-radius:0;background-image:linear-gradient(#00000011 1px,transparent 1px),linear-gradient(90deg,#00000011 1px,transparent 1px);background-size:21px 21px}.content{border:1px solid #a4a7a4;border-radius:0;margin-top:12px}.entries{display:grid;grid-template-columns:1fr 1fr;gap:8px}.entry{border:1px solid #a4a7a4;border-radius:0}button{border-radius:0}'''
FORM='''.opening{max-width:650px;margin-inline:auto;padding:clamp(20px,6vw,65px) 0}.content{max-width:650px;margin-inline:auto;background:var(--surface);border-radius:20px}.entries{display:grid;gap:9px}.entry{border:1px solid var(--accent);border-radius:12px}button,input{border-radius:9px}'''
GEOMETRY={
 "editorial":".layout{display:grid;grid-template-columns:1.22fr .78fr;gap:clamp(22px,5vw,66px);align-items:start}.opening{padding-inline:0}.content{margin-top:30px;padding-inline:0}.entry{padding-inline:0;border-top:1px solid currentColor}button{border-radius:6px}",
 "instrument":".opening{padding:18px 0}.content{padding:12px 0}.entries{display:grid;grid-template-columns:1fr 1fr;gap:13px}.entry{background:var(--surface);border:1px solid #728b8c;border-radius:5px}button{border-radius:5px}",
 "guided":FORM,
 "ledger":".opening{padding:16px 0}.content{background:var(--surface);border-radius:10px;padding:14px 18px}.entry{border-bottom:1px solid var(--accent);padding:14px 0}.entry:last-child{border-bottom:0}button{border-radius:5px}",
 "agenda":".opening{padding:clamp(18px,5vw,75px) 0;border-bottom:2px solid currentColor}.content{padding:16px 0}.entry{padding-inline:0;border-bottom:1px solid currentColor}.entry p{font-size:1.08em}button{border-radius:8px}",
 "immersive":".opening{background:var(--surface);border-radius:24px;padding:clamp(28px,7vw,92px);text-align:center}.opening p{margin-inline:auto}.content{padding:30px 0}.entries{display:grid;grid-template-columns:1fr 1fr;gap:20px}.entry{border-top:1px solid currentColor;padding-inline:0}button{border-radius:12px}",
 "comparison":".opening{padding:30px 0}.content{padding-inline:0}.entries{display:grid;grid-template-columns:1fr 1fr;gap:18px}.entry{background:var(--surface);border-radius:14px}button{border-radius:9px}",
 "portfolio":".opening{padding:clamp(28px,7vw,78px) 0}.content{padding:16px 0}.entries{display:grid;grid-template-columns:1.3fr .7fr;gap:14px}.entry:first-child{background:var(--surface);min-height:125px;border-radius:20px}.entry:last-child{border-bottom:1px solid currentColor}button{border-radius:8px}",
 "settings":".layout{display:grid;grid-template-columns:.7fr 1.3fr;gap:36px}.opening{padding-inline:0}.content{padding-inline:0;margin-top:30px}.entry{border-bottom:1px solid currentColor;padding-inline:0}input,button{border-radius:7px}",
}
def render(name,treatment):
    mode,title,desc,label,a,b,accent,paper,display,body=DIRECTIONS[name]
    ink="#e7f4f1" if name=="monitoring" else "#202b26"
    surface="#263c42" if name=="monitoring" else "#ffffff"
    if not treatment:accent,paper,ink,surface,display,body="#3c4b43","#fff","#202b26","#fff","Liberation Sans","Liberation Sans"
    css=BASE+f":root{{--accent:{accent};--surface:{surface}}}body{{background:{paper};color:{ink};font-family:'{body}'}}h1,h2{{font-family:'{display}'}}button{{color:{ink};background:var(--surface)}}"+(GEOMETRY[mode] if treatment else CONTROL)
    form='<label>Nombre <input id="name" required autocomplete="off"></label>' if name in ("banking","productivity","unknown") else ''
    markup=f'''<main><header><b>{name.upper()}</b><span>Consulta</span></header><div class="layout"><section class="opening"><h1>{title}</h1><p>{desc}</p>{form}<button id="action" aria-controls="detail" aria-expanded="false">{label}</button></section><section class="content"><h2>{desc}</h2><div class="entries"><article class="entry" id="first"><p>{a}</p></article><article class="entry" id="second"><p>{b}</p></article></div><p id="detail" hidden role="status">Selección actualizada</p></section></div></main>'''
    script="""<script>const action=document.querySelector('#action'),detail=document.querySelector('#detail');action.onclick=()=>{const n=document.querySelector('#name');if(n&&!n.reportValidity())return;detail.hidden=!detail.hidden;action.setAttribute('aria-expanded',String(!detail.hidden))}</script>"""
    return f'<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{name}</title><style>{css}</style>{markup}{script}</html>'
MEASURE="""()=>{const boxes=[...document.querySelectorAll('.opening,.content,.entry')].map(e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return {name:e.className,border:parseFloat(s.borderTopWidth)>0&&s.borderTopStyle!=='none'&&parseFloat(s.borderLeftWidth)>0&&s.borderLeftStyle!=='none'&&parseFloat(s.borderRightWidth)>0&&s.borderRightStyle!=='none'&&parseFloat(s.borderBottomWidth)>0&&s.borderBottomStyle!=='none',radius:parseFloat(s.borderTopLeftRadius),bg:s.backgroundImage,x:r.x,y:r.y,w:r.width,h:r.height}});return {boxes,grid:boxes.some(b=>b.bg.includes('linear-gradient')&&b.bg.split('linear-gradient').length>=3),sharp:boxes.filter(b=>b.border&&b.radius<3).length,overflow:document.documentElement.scrollWidth>innerWidth+1,heading:getComputedStyle(document.querySelector('h1')).fontFamily}}"""
def main():
    arg=argparse.ArgumentParser(description=__doc__);arg.add_argument("--output",type=Path,required=True);arg.add_argument("--chromium");a=arg.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    results=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=a.chromium,headless=True)
        for c in CASES:
            name=c[0]
            for width in (320,390,768,1440):
                pair={}
                for variant in ("control","treatment"):
                    page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
                    errs=[];net=[]
                    page.on("pageerror",lambda e:errs.append(str(e)))
                    page.on("request",lambda r:net.append(r.url) if r.url.startswith(("http:","https:")) else None)
                    raw=render(name,variant=="treatment");page.set_content(raw);page.evaluate("document.fonts.ready")
                    before=page.evaluate(MEASURE);assert not before["overflow"],(name,width,variant,before)
                    if page.locator("#name").count():
                        page.locator("#action").click();assert page.locator("#detail").is_hidden()
                        page.locator("#name").fill("Ana Ñ")
                    page.locator("#action").focus();page.keyboard.press("Enter")
                    assert page.locator("#detail").is_visible() and page.locator("#action").get_attribute("aria-expanded")=="true"
                    assert page.evaluate("document.activeElement.id")== "action"
                    assert not page.evaluate(MEASURE)["overflow"]
                    if width in (390,1440):
                        page.screenshot(path=str(a.output/f"{name}-{variant}-{width}.png"),full_page=True,animations="disabled")
                    page.keyboard.press("Enter");assert page.locator("#detail").is_hidden()
                    assert page.locator("#action").get_attribute("aria-expanded")=="false"
                    assert not errs and not net,(name,width,variant,errs,net)
                    pair[variant]=before;results.append({"case":name,"width":width,"variant":variant,"geometry":before,
                        "interaction":"pass","sha256":hashlib.sha256(raw.encode()).hexdigest()})
                    page.close()
                assert pair["control"]["grid"] and not pair["treatment"]["grid"],(name,width,pair)
                assert pair["treatment"]["sharp"] < pair["control"]["sharp"],(name,width,pair)
            print("PASS F4.2 geometry",name,"8 matched renders, keyboard, state, overflow")
        browser.close()
    assert len(results)==96
    (a.output/"result.json").write_text(json.dumps({"results":results,"count":96,"quality_verified":False,
        "limits":"Matched synthetic fixtures; no independent model generations or human acceptance."},indent=2)+"\n")
    print("PASS F4.2: 96 browser renders, 48 matched geometry pairs, no overflow or interaction regressions in fixtures")
if __name__=="__main__":main()
