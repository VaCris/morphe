"""Three synthetic tasks. No external data, screenshots or assets in source."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"atlas"))
from component_discovery import compare

STYLE="""<style>
*{box-sizing:border-box}body{margin:0;font:18px Arial,sans-serif}
main{width:min(90%,920px);margin:5vh auto}h1{font-size:clamp(31px,5vw,64px);margin:14px 0}
button,summary,label{font:inherit;color:inherit;cursor:pointer;display:inline-flex;
align-items:center;justify-content:center;min-height:48px;min-width:48px;padding:8px 12px}
button{background:none;border:1px solid;border-radius:12px}
:focus-visible,label:focus-within{outline:3px solid currentColor;outline-offset:2px}
output{display:block;margin:18px 0;font-weight:bold}
.sea{background:#032c39;color:#d5fff1;font-family:monospace}
nav{display:flex;justify-content:space-around;align-items:end;height:29vh;margin:3vh 0 0}
nav button{padding:0 4px;flex-direction:column;width:23%;border-radius:15px 15px 0 0;
background:#147778;font-size:clamp(14px,3vw,23px)}
nav button[aria-pressed=true]{background:#ffcd7c;color:#092532;outline-color:#ffcd7c}
details{border-top:1px solid;padding-top:5px}summary{padding-left:0;text-decoration:underline}
.cell{background:#f0ebff;color:#291756;text-align:center}
.cell h1{font-family:Verdana,sans-serif}
figure{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;width:max-content;margin:18px auto}
i{font:700 21px Arial;width:clamp(46px,9vh,78px);aspect-ratio:1;display:grid;place-items:center;
border-radius:50%;border:2px solid}
i.on,.cell label:has(:checked){background:#291756;color:white;outline-color:#291756}
.cell label{position:relative;border-radius:50%;border:1px solid;margin:0 5px}
label input{position:absolute;inset:0;opacity:0;cursor:pointer}
.loom{background:#f8ead6;color:#512814;font:20px Georgia,serif}
.loom main{display:grid;grid-template-columns:48% 46%;gap:6%;align-items:center;margin-top:12vh}
.loom svg{display:block;width:100%;transform:rotate(-3deg)}
.loom button{background:#79351f;color:white;border-radius:30px;outline-color:#79351f}
@media(max-width:700px){.loom main{display:block;margin-top:6vh}.loom svg{height:32vh;margin-bottom:24px}}
</style>"""

SEA="""<small>BAHÍA SUR · DATOS FICTICIOS</small><h1>Mareas del día</h1>
<div>UTC−5 · Metros sobre MLLW</div>
<nav aria-label="Extremos de marea">""" + "".join(
    f'<button aria-pressed="{str(i==1).lower()}" style="height:{h}%"><b>{t}</b><span>{v} m</span></button>'
    for i,(h,t,v) in enumerate([(40,"03:00","0,3"),(100,"09:00","1,7"),(52,"15:00","0,5"),(89,"21:00","1,5")])) + """</nav>
<output>09:00 · 1,7 m</output><details><summary>Referencia de altura</summary>MLLW es una referencia vertical de bajamares. Sin uso náutico.</details>
<script>document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{
document.querySelectorAll('nav button').forEach(x=>x.setAttribute('aria-pressed',x===b))
document.querySelector('output').textContent=b.firstChild.textContent+' · '+b.lastChild.textContent})</script>"""

CELL="""<h1>Lee con puntos</h1><div>Lectura braille · Seis puntos</div>
<figure aria-hidden="true"></figure><div role="radiogroup" aria-label="Letra">
<label><input type="radio" name="letter" checked>A</label>
<label><input type="radio" name="letter">B</label>
<label><input type="radio" name="letter">C</label></div>
<output></output><script>
function show(n){let active=[[1],[1,2],[1,4]][n]
document.querySelector('figure').innerHTML=[1,4,2,5,3,6].map(x=>'<i class="'+
(active.includes(x)?'on':'')+'">'+x+'</i>').join('')
document.querySelector('output').textContent=['A · Punto 1','B · Puntos 1 y 2','C · Puntos 1 y 4'][n]}
document.querySelectorAll('input').forEach((x,i)=>x.onchange=()=>show(i));show(0)</script>"""

LOOM="""<svg role="img" aria-label="Sarga 2/2" viewBox="0 0 360 270"></svg>
<section>CUADERNO DE TELAR<h1>Sargas</h1><output></output>
<button>Cambiar a 3/1</button><p>Urdimbre en terracota</p></section><script>
let n=2
function weave(){
let g='',v=document.querySelector('svg')
for(let y=0;y<15;y++)for(let x=0;x<20;x++)
g+='<rect rx="3" x="'+18*x+'" y="'+18*y+'" width="17" height="17" fill="'+
((x+y)%4<n?'#993e24':'#ddb368')+'"/>'
v.innerHTML=g;v.setAttribute('aria-label','Sarga '+n+'/'+(4-n))
document.querySelector('output').textContent=n+' arriba · '+(4-n)+' abajo'
document.querySelector('button').textContent='Cambiar a '+(5-n)+'/'+(n-1)}
document.querySelector('button').onclick=()=>{n=5-n;weave()};weave()</script>"""

def run(out):
    out.mkdir(exist_ok=False,parents=True)
    rows=[]
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for width,height in [(320,568),(390,800),(768,800),(1440,800)]:
            directions=[]
            for name,content in [('sea',SEA),('cell',CELL),('loom',LOOM)]:
                page=browser.new_page(viewport=dict(width=width,height=height),offline=True)
                page.set_default_timeout(3000)
                html=f'<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{name}</title>{STYLE}<body class="{name}"><main>{content}</main></body></html>'
                (out/(name+'.html')).write_text(html)
                page.set_content(html)
                signature=page.evaluate("""() => ({
                 opening:document.querySelector('main').firstElementChild.tagName,
                 order:Array.from(document.querySelectorAll('main>*:not(script)')).map(x=>x.tagName).join(' '),
                 control:document.querySelector('input')?'radio':document.querySelector('nav button')?'exclusive buttons':'toggle',
                 detail:document.querySelector('details')?'disclosure':'inline',
                 media:document.querySelector('svg,figure,nav').tagName,
                 type_pair:[...document.querySelectorAll('body,h1')].map(e=>getComputedStyle(e).fontFamily).join('/')
                })""")
                directions.append(dict(signature,sector=name))
                values=[]
                for state in ('start','changed','restored'):
                    if state!='start':
                        if name=='sea':
                            page.locator("nav button").nth(2 if state=='changed' else 1).focus()
                            page.keyboard.press("Enter")
                            page.locator("summary").focus()
                            page.keyboard.press("Enter")
                            assert page.locator("details").evaluate("d=>d.open")==(state=='changed')
                        elif name=='cell':
                            page.locator('input:checked').focus()
                            page.keyboard.press("ArrowRight" if state=='changed' else "ArrowLeft")
                        else:
                            page.locator('button').focus()
                            page.keyboard.press("Space")
                    assert page.evaluate("""()=>scrollY===0 && document.documentElement.scrollWidth<=innerWidth &&
                      [...document.querySelectorAll('button,label,summary,output')].every(e=>{
                        const b=e.getBoundingClientRect()
                        return b.top>=0 && b.bottom<=innerHeight && b.right<=innerWidth && b.left>=0 &&
                        (e.tagName==='OUTPUT'||Math.min(b.width,b.height)>=44)})"""),(name,width,state)
                    changed=state=='changed'
                    val=page.locator('output').inner_text()
                    values.append(val)
                    if name=='sea':
                        assert page.locator('nav b,nav span').all_text_contents()==['03:00','0,3 m','09:00','1,7 m','15:00','0,5 m','21:00','1,5 m']
                        assert val==('15:00 · 0,5 m' if changed else '09:00 · 1,7 m')
                    elif name=='cell':
                        assert page.locator('i').all_text_contents()==list('142536')
                        assert page.locator('i.on').all_text_contents()==(['1','2'] if changed else ['1'])
                    else:
                        assert page.locator('rect[fill="#993e24"]').count()==(225 if changed else 150)
                    if state!='restored':
                        page.screenshot(path=out/f'{name}-{width}-{state}.png')
                assert values[0]==values[2]!=values[1]
                rows.append(dict(width=width,height=height,direction=directions[-1],values=values))
                page.close()
            assert not compare(directions), compare(directions)
        browser.close()
    (out/'results.json').write_text(json.dumps(rows,indent=2))
    print("PASS F4.11 12 isolated runs, 36 states, 24 views")

if __name__=='__main__':
    run(Path(sys.argv[1]))
