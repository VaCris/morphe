"""Standalone synthetic probes. Optional local photo plate stays out of the repository."""
from pathlib import Path
from base64 import b64encode
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"atlas"))
from audience_research import review_batch,compare_paths

CSS="""
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:18px sans-serif}
main{width:min(90%,1050px);margin:6vh auto}h1,h2,p,figure{margin:0}
h1{font:700 clamp(42px,6vw,90px)/1 sans-serif;letter-spacing:-.05em}
p{line-height:1.4;margin:16px 0}small{display:block;font:600 14px monospace;letter-spacing:.08em;margin-bottom:20px}
button{color:inherit;font:inherit;cursor:pointer;border:none;background:none;min-width:46px;min-height:48px}
button[aria-pressed=true]{background:var(--ink);color:var(--bg)}
button:focus{outline:3px solid var(--accent);outline-offset:2px}
output{display:block;font-size:23px;line-height:1.2;margin-top:18px}
nav{display:flex;gap:8px}nav button{flex:1;padding:8px;border-radius:22px}
.rock{--bg:#eef3eb;--ink:#163a30;--accent:#b34b27;font-family:serif}
.rock table{width:100%;border-collapse:collapse;margin:22px 0}
.rock td,.rock th{padding:8px 4px;text-align:center;border-bottom:1px solid #99aa96}
.rock td:first-child,.rock th:first-child{text-align:left}
.rock button{min-width:130px;border-radius:6px;text-align:left;padding:9px 18px;font:700 21px sans-serif}
.rock td{font:22px monospace}
.post{--bg:#faefd9;--ink:#242658;--accent:#a53620;text-align:center;font-family:monospace}
.post h1,.post output{font-family:serif;font-weight:400}
.post main{max-width:640px}.post svg{width:100%;max-height:36vh;display:block}
.post nav{margin:14px auto;max-width:450px}.post button{border:1px solid;border-radius:5px}
.stage{--bg:#3d1047;--ink:#ffd2d9;--accent:#efee8b}
.stage h1{font:italic 700 clamp(54px,9vw,120px)/1 serif;letter-spacing:-.05em}
.stage .row{display:flex;align-items:center;justify-content:space-between;width:100%;font:22px monospace;padding:13px 16px;border-top:1px solid #996a92}
.stage strong{font:700 32px sans-serif;letter-spacing:-.04em}
.stage .row span{font-size:17px}.stage output{color:white}
.glass{--bg:#20120e;--ink:#ffdfbe;--accent:#ff8b4b;font-family:sans-serif}
.glass main{display:grid;grid-template-columns:46% 49%;gap:5%;align-items:center}
.glass h1{font:700 clamp(50px,6vw,86px)/.92 sans-serif;letter-spacing:-.06em}
.glass small{color:#ff9760}.glass nav{margin-top:28px}.glass button{font:20px monospace;border:1px solid #ae796b}
.glass output{color:#ffae77}
figure{aspect-ratio:3/4;position:relative;overflow:hidden;max-width:100%}
.glass figure{border-radius:50% 50% 8px 8px;width:min(100%,46vh);margin:auto}
figure img{display:block;position:absolute;width:200%;height:100%;top:0;left:0}
.shop{--bg:#f4f0e7;--ink:#402d20;--accent:#ad4022;font-family:serif}
.shop main{display:grid;grid-template-columns:54% 40%;gap:0 6%;align-items:center}
.shop h1{font:400 clamp(44px,6.7vw,96px)/.98 serif;letter-spacing:-.05em}
.shop small{font:italic 20px serif;letter-spacing:0}.shop figure{grid-column:2;grid-row:1/3;width:min(100%,42vh);margin:auto;border-radius:4px 42% 4px 4px}
.shop figure img{left:-100%}.shop button{width:100%;display:flex;justify-content:space-between;align-items:center;font:21px serif;border-bottom:1px solid #a99880;padding:8px 14px}
.shop button span{font:14px sans-serif}.shop output{font:18px sans-serif;border-left:3px solid #a67e43;padding:5px 10px;margin:8px 0}
.stage output{padding-bottom:12px}
.post output{margin-top:0;color:#9b321c}
.glass output{border-left:2px solid;padding-left:12px;margin:12px 0}.shop section{align-self:start}
@media(max-width:700px){
body{font-size:16px}main{margin:4vh auto}h1{font-size:36px}small{margin-bottom:12px;font-size:12px}p{margin:11px 0}
output{font-size:18px;margin-top:14px}.rock td,.rock th{padding:5px 3px;font-size:15px}
.rock button{min-width:96px;font-size:16px;padding:6px}.rock table{margin:12px 0}
.stage .row{font-size:14px;padding:15px 4px}.stage .row span{font-size:13px}.stage strong{font-size:17px}
.glass main,.shop main{display:flex;flex-direction:column;align-items:stretch;gap:14px}
.glass figure{width:min(85%,22vh)}.glass h1{font-size:38px}.glass nav{margin-top:12px}
.glass button{font-size:16px}.shop h1{font-size:38px}.shop figure{width:min(80%,19vh)}
.shop section{width:100%}.shop button{font-size:17px}.shop small{margin-bottom:6px;font-size:17px}
.shop output{font-size:16px}.post p{font:15px sans-serif}.post svg{max-height:29vh}
}
"""
DATA={
 "rock":(["Calcita","Fluorita","Cuarzo"],["Calcita no raya el vidrio","Fluorita no raya el vidrio","Cuarzo sí raya el vidrio"]),
 "post":(["10","11","12"],["Faltan 2 puntos","Falta 1 punto","12 de 12 coinciden"]),
 "stage":(["Umbral","Deriva","Pulso"],["Umbral · Sala Sur","Deriva · Patio","Pulso · Sala Norte"]),
 "glass":(["10:00","12:00","15:00"],["Termina hacia las 10:20","Termina hacia las 12:20","Termina hacia las 15:20"]),
 "shop":(["Puente","Clavijas","Arco"],["Evaluación del apoyo de las cuerdas","Revisión del ajuste de las clavijas","Consulta de cambio de cerdas"])
}
def page_html(name,photo=None):
    def buttons(markup):
        return ''.join(markup(i,v) for i,v in enumerate(DATA[name][0]))
    def image(alt):
        # CI intentionally uses synthetic color targets in a known two-panel plate.
        src=photo or 'data:image/svg+xml;base64,'+b64encode(b'<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1024"><rect width="768" height="1024" fill="#723221"/><rect x="768" width="768" height="1024" fill="#be9767"/><circle cx="364" cy="472" r="185" fill="#ff9633"/><circle cx="1220" cy="560" r="115" fill="#825833"/></svg>').decode()
        return f'<figure data-part="media"><img alt="{alt if photo else "Patrón geométrico de encuadre"}" src="{src}"></figure>'
    nav='<nav data-part="control" aria-label="Opciones">'+buttons(lambda i,v:f'<button>{v}</button>')+'</nav>'
    out='<output data-part="result" aria-live="polite"></output>'
    if name=="rock":
        rows=buttons(lambda i,v:f'<tr><td><button>{v}</button></td><td>{[3,4,7][i]}</td><td>{["No","No","Sí"][i]}</td></tr>')
        body=f'<small>ESTRATO · MINERALOGÍA</small><h1 data-part="title">¿Raya el vidrio?</h1><p data-part="reference">Vidrio de referencia · 5,5 en la escala de Mohs.</p><table data-part="comparison"><thead><tr><th>Muestra</th><th>Mohs</th><th>¿Raya?</th></tr></thead><tbody>{rows}</tbody></table>'+out
    elif name=="post":
        holes=''.join(f'<circle class="slot" cx="{30+j*30}" cy="201" r="10" fill="#faefd9"/>' for j in range(12))
        body=f"""<small>CORREO DE ALTURA · 02</small><h1 data-part="title">El dentado</h1>
        <svg data-part="diagram" viewBox="0 0 390 230" role="img" aria-label="Sello ampliado y puntos de calibre">
        <rect x="15" y="12" width="360" height="189" fill="#242658"/><rect x="28" y="24" width="334" height="163" fill="#ffc686"/>
        <circle cx="259" cy="97" r="58" fill="#c83c1f"/><path d="M28 160L134 49L242 178L306 136L362 164V187H28Z" fill="#45518b"/>
        <path d="M83 103L134 49L183 108L139 82L125 96L114 86Z" fill="white"/>{holes}<g id="marks"></g></svg>
        """+out+nav+'<p data-part="task">Alinea las marcas rojas con las muescas. Tramo ampliado de 20 mm.</p>'
    elif name=="stage":
        rows=buttons(lambda i,v:'<button class="row"><strong>'+v+'</strong><time>'+['18:30','19:30','20:30'][i]+'</time><span>'+['45 min','70 min','60 min'][i]+'</span><time>'+['19:15','20:40','21:30'][i]+'</time></button>')
        body='<small>VÉRTICE / DANZA CONTEMPORÁNEA</small><h1 data-part="title">Una noche</h1><p data-part="task">Elige una función que termine antes de las 21:00.</p>'+out+'<div data-part="control">'+rows+'</div>'
    elif name=="glass":
        body=image("Vidrio incandescente en la caña de soplado")+'<section><small>HORNO 04 / VISITAS</small><h1 data-part="title">Vidrio en vivo</h1>'+nav+out+'<p data-part="task">Cada demostración de soplado dura unos 20 minutos.</p></section>'
    else:
        rows=buttons(lambda i,v:f'<button>{v}<span aria-hidden="true"></span></button>')
        body='<header><small>Casa de cuerdas</small><h1 data-part="title">El taller</h1><p data-part="task">Elige la parte de tu violín que quieres revisar.</p></header>'+image("Detalle del puente y las cuerdas del violín")+'<section><div data-part="control">'+rows+'</div>'+out+'</section>'
    script="""
const buttons=Array.from(document.querySelectorAll('button'))
function show(i){
 buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
 const result=document.querySelector('output')
 if(document.body.className==='shop'){
   buttons[i].insertAdjacentElement('afterend',result)
   buttons.forEach((b,j)=>{b.querySelector('span').textContent=i===j?'Selección':''})
 }
 result.textContent=values[i]
 const marks=document.getElementById('marks')
 if(marks)marks.innerHTML=Array.from({length:i+10},(_,j)=>'<circle cx="'+(30+j*360/(10+i))+'" cy="201" r="5" fill="#bd391a"/>').join('')
}
buttons.forEach((b,i)=>b.onclick=()=>show(i));show(0)
"""
    return ('<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+name+'</title><style>'+CSS+'</style><body class="'+name+'"><main>'+body+'</main><script>const values='+json.dumps(DATA[name][1])+script+'</script></body></html>')


def run(out):
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True,exist_ok=False)
    rows,batch,typography,paths=[],[],{},{}
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for name,(_,expected) in DATA.items():
            html=page_html(name)
            (out/(name+'.html')).write_text(html)
            for w,h in [(320,568),(390,800),(768,800),(1440,800)]:
                p=browser.new_page(viewport=dict(width=w,height=h),has_touch=True,offline=True)
                errors=[]
                p.on("pageerror",lambda e:errors.append(str(e)))
                p.set_content(html)
                p.set_default_timeout(2400)
                buttons=p.locator('button')
                p.evaluate("()=>{window.presses=0;document.addEventListener('click',e=>{if(e.target.closest('button'))window.presses++})}")
                travel={}
                for step,i in enumerate([0,2,0,1,2,0]):
                    prior_count=p.evaluate("window.presses")
                    if step in (1,2,3):
                        b=buttons.nth(i).bounding_box()
                        p.touchscreen.tap(b['x']+b['width']/2,b['y']+b['height']/2)
                        if step in (1,2):
                            travel["tap-last" if step==1 else "tap-first"]=p.evaluate("window.presses")-prior_count
                    if step==4:
                        buttons.nth(1).focus()
                        p.keyboard.press("Tab")
                        p.keyboard.press("Enter")
                    if step==5:
                        p.keyboard.press("Shift+Tab")
                        p.keyboard.press("Shift+Tab")
                        p.keyboard.press("Space")
                    if step in (4,5):
                        travel["key-last" if step==4 else "key-first"]=p.evaluate("window.presses")-prior_count
                    assert not errors and p.locator('output').inner_text()==expected[i],(name,w,i,errors)
                    assert buttons.nth(i).get_attribute('aria-pressed')=='true'
                    if step>=4:
                        assert buttons.nth(i).evaluate("e=>document.activeElement===e")
                    m=p.evaluate("""()=>{
                     const nodes=s=>[...document.querySelectorAll(s)]
                     const b=x=>x.getBoundingClientRect()
                     const order=nodes('[data-part]').sort((a,c)=>Math.abs(b(a).top-b(c).top)<6?b(a).left-b(c).left:b(a).top-b(c).top).map(e=>e.dataset.part)
                     return {order,overflow:scrollY!==0||document.documentElement.scrollWidth>innerWidth,
                     clipped:nodes('main,button,output,figure,table,h1,p').some(e=>b(e).left<0||b(e).right>innerWidth+.2||b(e).top<0||b(e).bottom>innerHeight),
                     minTarget:Math.min(...nodes('button').map(e=>Math.min(b(e).height,b(e).width)))}
                    }""")
                    assert not m['overflow'] and not m['clipped'] and m['minTarget']>=44,(name,w,m)
                    if name=='shop':
                        assert buttons.nth(i).evaluate("e=>e.nextElementSibling.tagName==='OUTPUT'")
                    if name=='stage':
                        assert p.locator('time').all_text_contents()==['18:30','19:15','19:30','20:40','20:30','21:30']
                    if name=='post' and i==2:
                        assert p.evaluate("""()=>[...document.querySelectorAll('.slot')].every((s,j)=>['cx','cy'].every(k=>s.getAttribute(k)===document.querySelectorAll('#marks circle')[j].getAttribute(k)))""")
                    rows.append(dict(sector=name,viewport=[w,h],step=step,value=expected[i],**m))
                    if step==0:
                        # Keep a common control class. Count only actual nested detail separately.
                        attached=p.locator('output').evaluate("e=>e.previousElementSibling?.tagName==='BUTTON'")
                        batch.append(dict(**rows[-1],control="direct",detail="attached" if attached else "inline"))
                    if step in (0,1):
                        p.screenshot(path=out/f"{name}-{w}-{step}.png")
                paths[f"{name}-{w}"]=compare_paths({"tap-last":1,"tap-first":1,"key-last":1,"key-first":1},travel)
                assert not paths[f"{name}-{w}"]
                session=p.context.new_cdp_session(p)
                session.send("DOM.enable")
                session.send("CSS.enable")
                root=session.send("DOM.getDocument")["root"]["nodeId"]
                profile={}
                for selector in ["h1","p","button","output"]:
                    node=session.send("DOM.querySelector",dict(nodeId=root,selector=selector))["nodeId"]
                    used=session.send("CSS.getPlatformFontsForNode",dict(nodeId=node))["fonts"]
                    assert used and sum(f["glyphCount"] for f in used)>0
                    profile[selector]=used
                typography[f"{name}-{w}"]=profile
                if name in ("glass","shop"):
                    assert p.evaluate("""()=>{const img=document.querySelector('img'), r=img.getBoundingClientRect(), f=img.parentNode.getBoundingClientRect()
                      const x=r.left+r.width*(document.body.className==='glass'?364:1220)/1536,y=r.top+r.height*.5
                      return img.naturalWidth===1536&&x>f.left&&x<f.right&&y>f.top&&y<f.bottom}""")
                    p.locator("img").evaluate("e=>e.remove()")
                    buttons.last.click()
                    assert p.locator("output").inner_text()==expected[2] and p.evaluate('scrollY===0')
                p.close()
        browser.close()
    report=review_batch(batch)
    assert len(report["pairs"])==40 and len(rows)==120
    (out/"results.json").write_text(json.dumps(dict(checks=rows,structure=report,fonts=typography,losses=paths),indent=2))
    print("PASS F4.13 120 states, 40 views, 60 taps, 40 pairs, 80 font probes")

if __name__=="__main__":
    run(Path(sys.argv[1]))
