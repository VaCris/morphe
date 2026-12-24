"""Original synthetic tasks, measured at the same screen sizes as the F4.11 lab."""
import json,sys
from pathlib import Path
from itertools import combinations
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"atlas"))
from task_research import similarities

CSS="""*{box-sizing:border-box}body{margin:0;font:18px Arial,sans-serif;color:var(--ink);background:var(--bg)}
main{width:min(90%,1040px);margin:6vh auto}h1,p,figure{margin:0}h1{font-size:clamp(32px,5vw,68px);letter-spacing:-.045em}
button,label{color:inherit;background:none;font:inherit;cursor:pointer;min-height:46px;min-width:46px}
button{border:1px solid;border-radius:22px;padding:8px 14px}
button:focus-visible,label:focus-within{outline:3px solid var(--accent);outline-offset:3px}
small{font:600 13px monospace;letter-spacing:.1em}output{display:block}
.ice{--ink:#edf6ff;--bg:#101e34;--accent:#8ff9de}
.ice main{display:grid;grid-template-columns:54% 42%;gap:4%;align-items:center}
.ice svg{display:block;width:100%;max-height:64vh}
.ice output{font:bold clamp(32px,4vw,54px) Arial;letter-spacing:-.04em;color:var(--accent);margin:18px 0}
.ice nav{display:flex;align-items:center;justify-content:space-between;border-top:1px solid #52708e;padding-top:16px}
.ice p{min-height:4em;line-height:1.35}.ice b{font-size:17px}
.paper{--bg:#faf4e6;--ink:#31271b;--accent:#b13413}
.paper main{max-width:900px}.paper h1{font:normal clamp(36px,6vw,80px) Georgia,serif;margin:12px 0 28px}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
td,th{padding:10px 6px;text-align:right;border-bottom:1px solid #988570}
th:first-child{text-align:left}thead{font-size:16px}tbody button{border:none;border-radius:5px;font:bold 22px Georgia}
tr:has([aria-pressed=true]){background:#e9e0c8;box-shadow:inset 4px 0 #a63312}
.paper output{font:normal clamp(21px,3vw,38px) Georgia,serif;margin:22px 0 10px;color:#842812}
.paper p{font-size:16px;line-height:1.4}
.flag{--bg:#ffcf48;--ink:#122a50;--accent:#922330;text-align:center}
.flag fieldset{border:0;min-width:0;margin:5vh 0 3vh;padding:0;display:flex;justify-content:center;gap:2%}
.flag label{display:block;width:30%;position:relative;font-size:26px;font-weight:bold;padding:8px 6px;border-radius:12px}
.flag label:has(:checked){background:#11294e;color:white}
input{position:absolute;inset:0;opacity:0;cursor:pointer;width:100%;height:100%;margin:0}
.flag svg{display:block;width:100%;max-height:32vh;margin:0 auto 8px}
.flag output{font-weight:bold;font-size:clamp(28px,4vw,54px)}.flag p{max-width:42ch;margin:14px auto}
.flag h1{margin-top:12px}
@media(max-width:720px){main{margin:4vh auto}.ice main{display:flex;flex-direction:column;gap:8px}.ice article{width:100%}
.ice svg{height:32vh}.ice h1{font-size:30px}.ice output{margin:6px 0;font-size:28px}.ice p{font-size:16px;min-height:3.2em}
.ice nav{padding-top:9px}.paper h1{margin:8px 0 16px}td,th{padding:6px 4px}thead{font-size:14px}
.flag fieldset{margin:4vh 0}.flag label{font-size:20px}.flag p{font-size:16px}}"""

ICE="""<figure data-part="diagram"><svg viewBox="0 0 400 400" role="img" aria-label="Piedras ordenadas desde el centro">
<circle cx="200" cy="200" r="198" fill="#2958ab"/><circle cx="200" cy="200" r="139" fill="#f2fbff"/>
<circle cx="200" cy="200" r="88" fill="#de4944"/><circle cx="200" cy="200" r="37" fill="white"/>
<path d="M0 200H400M200 0V400" stroke="#183449" opacity=".4"/><g id="stones"></g></svg></figure>
<article><small>CURLING / EJERCICIO</small><h1 data-part="title">La casa</h1>
<output data-part="result"></output><p data-part="reason"></p>
<nav data-part="control" aria-label="Cambiar final"><button aria-label="Anterior">←</button><b></b><button aria-label="Siguiente">→</button></nav></article>
<script>
const teams=['RRA','ARA','RAA'],pos=[[203,183],[139,237],[318,243]]
function draw(i){
 const row=teams[i],win=row[0],points=row.split('').findIndex(x=>x!==win)
 let count={R:0,A:0},names=[]
 q('#stones').innerHTML=pos.map(([x,y],j)=>{
 let t=row[j],name=t+(++count[t]);names.push(name)
 return '<g transform="translate('+x+' '+y+')">'+(j<points?'<circle r="37" stroke="#101e34" stroke-dasharray="6 4" stroke-width="4" fill="none"/>':'')+
 '<circle r="30" stroke="#101e34" stroke-width="3" fill="'+(t==='R'?'#af162b':'#ffdb60')+'"/><text text-anchor="middle" y="8" font-size="24" font-weight="bold" fill="'+(t==='R'?'white':'#101e34')+'">'+name+'</text></g>'}).join('')
 q('output').textContent=(win==='R'?'Rojo':'Amarillo')+' · '+points+(points===1?' punto':' puntos')
 q('p').textContent=names.join(' → ')+'. '+names[points]+' es la rival más cercana. Solo puntúan las anteriores.'
 q('nav b').textContent='Final '+(i+1)+' / 3'
}
let index=0
document.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>draw(index=(index+(i?1:2))%3));draw(0)</script>"""

PAPER="""<small>PLIEGO / SERIE A</small><h1 data-part="title">Elige el papel</h1>
<table data-part="comparison" aria-label="Dimensiones verticales en milímetros">
<thead><tr><th scope="col">Formato</th><th scope="col">Ancho (mm)</th><th scope="col">Alto (mm)</th></tr></thead>
<tbody>"""+"".join(f'<tr><th scope="row"><button>{name}</button></th><td>{w}</td><td>{h}</td></tr>'
    for name,w,h in [('A3',297,420),('A4',210,297),('A5',148,210)])+"""</tbody></table>
<output data-part="result"></output><p data-part="relation"></p>
<script>const buttons=document.querySelectorAll('button')
buttons.forEach((b,i)=>b.onclick=()=>{
 buttons.forEach(x=>x.setAttribute('aria-pressed',x===b))
 const cells=b.closest('tr').cells
 q('output').textContent=b.textContent+' · '+cells[1].textContent+' × '+cells[2].textContent+' mm'
 q('p').textContent=['Dos A4 caben en un A3.','Un A4 ocupa la mitad de un A3.','Un A5 ocupa aproximadamente la mitad de un A4.'][i]
});buttons[0].click()</script>"""

SYMBOLS=['<path fill="#174592" d="M0 0H100V20H0ZM0 80H100V100H0Z"/><path fill="#c71b32" d="M0 40H100V60H0Z"/>',
 ''.join(f'<rect x="{x*25}" y="{y*25}" width="25" height="25" fill="#174592"/>' for x in range(4) for y in range(4) if (x+y)%2==0),
 '<path d="M0 0L100 100M100 0L0 100" stroke-width="15" stroke="#c71b32"/>']
FLAG="""<small>DRIZA / ALFABETO</small><h1 data-part="title">Señales de mar</h1>
<fieldset data-part="symbols" aria-label="Elige una bandera">"""+''.join(
 f'<label><input type="radio" name="signal" value="{t}"><svg aria-hidden="true" viewBox="0 0 100 100"><rect width="100" height="100" fill="white"/>{g}</svg>{t}</label>'
 for t,g in zip('CNV',SYMBOLS))+"""</fieldset><article data-part="caption"><output></output><p></p></article>
<script>document.querySelectorAll('input').forEach((b,i)=>b.onchange=()=>{
 q('output').textContent=['C · Charlie','N · November','V · Victor'][i]
 q('p').textContent=['Cinco franjas horizontales con una franja roja en el centro.','Cuatro filas alternan cuadros azules y blancos.','Dos diagonales rojas se cruzan sobre blanco.'][i]
});q('input').click()</script>"""

EXPECTED={'ice':['Rojo · 2 puntos','Amarillo · 1 punto','Rojo · 1 punto'],
          'paper':['A3 · 297 × 420 mm','A4 · 210 × 297 mm','A5 · 148 × 210 mm'],
          'flag':['C · Charlie','N · November','V · Victor']}

def run(out):
    out.mkdir(parents=True,exist_ok=False)
    batch,checks,taps=[],[],[]
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for name,body in [('ice',ICE),('paper',PAPER),('flag',FLAG)]:
            html=f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
            <title>{name}</title><style>{CSS}</style><body class="{name}"><script>const q=s=>document.querySelector(s)</script><main>{body}</main></body></html>"""
            (out/(name+'.html')).write_text(html)
            for w,h in [(320,568),(390,800),(768,800),(1440,800)]:
                page=browser.new_page(viewport=dict(width=w,height=h),offline=True,has_touch=True)
                page.set_default_timeout(2000)
                errors=[]
                page.on('pageerror',lambda err: errors.append(str(err)))
                page.set_content(html)
                for step,i in enumerate([0,1,2,0]):
                    if step:
                        if name=='flag':
                            page.locator(':checked').press("ArrowRight")
                        else:
                            page.locator('button').nth(1 if name=='ice' else i).press("Enter")
                    value=page.locator('output').inner_text()
                    assert not errors and value==EXPECTED[name][i],(name,step,value,errors)
                    if name=='paper':
                        assert page.locator('td').all_text_contents()==['297','420','210','297','148','210']
                        assert page.locator('[aria-pressed=true]').inner_text()==value[:2]
                    elif name=='ice':
                        assert page.locator('#stones text').all_text_contents()==page.locator('p').inner_text().split('.')[0].split(' → ')
                    else:
                        assert page.locator(':checked').input_value()==value[0]
                    metrics=page.evaluate("""()=>{
                      const boxes=[...document.querySelectorAll('button,label,output,p,svg,table,h1')].map(x=>x.getBoundingClientRect())
                      const controls=[...document.querySelectorAll('button,label')].map(x=>x.getBoundingClientRect())
                      const order=[...document.querySelectorAll('[data-part]')].sort((a,b)=>{
                        const x=a.getBoundingClientRect(),y=b.getBoundingClientRect()
                        return Math.abs(x.top-y.top)<6?x.left-y.left:x.top-y.top
                      }).map(x=>x.dataset.part)
                      return {order,overflow:document.documentElement.scrollWidth>innerWidth||scrollY!==0,
                        clipped:boxes.some(b=>b.left<0||b.right>innerWidth||b.top<0||b.bottom>innerHeight),
                        bottom:Math.ceil(Math.max(...controls.map(b=>b.bottom))),
                        target:Math.min(...controls.map(b=>Math.min(b.width,b.height))),
                        control:document.querySelector('input')?'radio':document.querySelector('table')?'row button':'stepper',
                        detail:document.querySelector('fieldset')?'caption':document.querySelector('table')?'row summary':'ordered explanation',
                        focus:document.activeElement.tagName}
                    }""")
                    assert not metrics['overflow'] and not metrics['clipped'] and metrics['target']>=44,(name,w,step,metrics)
                    assert not step or metrics['focus'] in ('INPUT','BUTTON')
                    checks.append(dict(sector=name,viewport=[w,h],step=step,value=value,**metrics))
                    if step in (0,1):
                        page.screenshot(path=out/f'{name}-{w}-{step}.png')
                    if step==0:
                        batch.append(checks[-1])
                if name=='ice':
                    page.locator('button').first.press('Space')
                    assert page.locator('output').inner_text()==EXPECTED[name][2]
                # Tap the visible center, without auto-scrolling or forcing activation.
                # Curling starts at index 2 after the previous-button keyboard check.
                for i in ([0,1,2,0] if name=='ice' else [1,2,0]):
                    target=page.locator('label' if name=='flag' else 'button').nth(1 if name=='ice' else i)
                    rect=target.bounding_box()
                    page.touchscreen.tap(rect['x']+rect['width']/2,rect['y']+rect['height']/2)
                    result=page.locator('output').inner_text()
                    assert not errors and result==EXPECTED[name][i],(name,w,i,result,errors)
                    assert page.evaluate('scrollY===0 && document.documentElement.scrollWidth<=innerWidth')
                    taps.append(dict(sector=name,viewport=[w,h],selected=i,result=result))
                page.close()
        browser.close()
    comparisons=similarities(batch)
    assert len(comparisons)==12 and len(taps)==40
    (out/'results.json').write_text(json.dumps(dict(checks=checks,comparisons=comparisons,taps=taps),indent=2))
    print("PASS F4.12 12 runs, 48 states, 24 views, 40 emulated taps, 12 structural comparisons")

if __name__=="__main__":
    run(Path(sys.argv[1]))
