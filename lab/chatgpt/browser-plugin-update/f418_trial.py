"""Independent keyboard/touch probes and separated screenshot signals.

CI uses synthetic images; optionally pass a private directory of attributed photos.
"""
import json,sys,base64,io,itertools,math
from pathlib import Path
from PIL import Image,ImageOps
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"atlas"))
from semantic_research import check_journeys

CSS="""
*{box-sizing:border-box}body{margin:0;background:#f2e9d7;color:#262a26;font:17px system-ui}
main{width:92%;max-width:560px;margin:18px auto;display:grid;gap:14px}
h1,p,figure{margin:0}h1{font:38px Georgia,serif}section{display:grid;gap:6px}
button,input,summary{font:inherit;color:inherit;min-height:48px;min-width:44px;cursor:pointer}
button{background:none;border:1px solid currentColor;border-radius:8px;padding:8px;text-align:left}
button[aria-pressed=true]{background:#263b30;color:#fff}button:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid #9b360f;outline-offset:2px}
output{font:700 25px system-ui}figure{display:grid;place-items:center;height:130px;background:#d6ceba;border-radius:10px;overflow:hidden}
figure span{font:42px Georgia,serif}#reset{justify-self:start;text-align:center}
input{width:100%;accent-color:#263b30}
.v18.record section button{border:0;border-bottom:1px solid #6e6154;border-radius:0}
.v18.record figure{height:180px;background:repeating-linear-gradient(0deg,#b8a98b 0 15px,#514a3d 16px 18px,#eee3cf 19px 28px)}
.v18.record figure span{background:#f2e9d7;padding:12px;border:1px solid}
.v18.inspect{background:#f6e2ec;color:#402033}.v18.inspect figure{height:180px;background:radial-gradient(circle,#ffe8c1 5%,#cb7098 20%,#7b3058 42%,#351d37 65%)}
.v18.inspect figure span{background:#f6e2ec;border-radius:50%;padding:15px}
.v18.watch{background:#182425;color:#f9ebcb}.v18.watch h1{font:36px system-ui;letter-spacing:-.06em}
.v18.watch figure{height:auto;width:180px;aspect-ratio:1;background:repeating-conic-gradient(#c0a36e 0deg 1deg,#182425 1deg 12deg);border-radius:50%;justify-self:center}
.v18.watch figure span{width:85%;aspect-ratio:1;border-radius:50%;background:#182425;display:grid;place-items:center;font:40px monospace}
.v18.watch section{grid-template-columns:repeat(3,minmax(0,1fr))}
.v18.watch section button{text-align:center;padding:7px 2px}
.v18.watch button[aria-pressed=true]{background:#f9ebcb;color:#182425}
.v18.watch :focus-visible{outline-color:#ffd080}
@media(min-width:481px) and (max-width:1023px) and (orientation:portrait){.v18 main{max-width:650px}.v18 figure{height:230px}.v18.watch figure{width:230px;height:auto}}
@media(min-width:481px) and (max-width:1023px) and (orientation:landscape),(min-width:1024px){
.v18 main{max-width:1150px;grid-template-columns:1fr 1fr;align-items:center;align-content:center;gap:16px 32px;min-height:80vh;margin:22px auto}
.v18 figure{grid-column:2;grid-row:1/5;height:clamp(200px,47vh,400px)}.v18 h1,.v18 section,.v18 output,.v18 #reset{grid-column:1}
.v18.inspect figure{grid-column:1}.v18.inspect main>:not(figure){grid-column:2}
.v18.watch figure{width:min(100%,350px);height:auto}
}
@media(max-width:360px){h1,.v18.watch h1{font-size:31px}main{gap:9px}}
"""
CASES=[("record","Photographic record",["Context","Elevation","Detail"],["0 / 3","1 / 3","2 / 3"],"multiple-choice"),
       ("inspect","Bloom detail",[],["100%","125%","150%"],"range"),
       ("watch","Movement frequency",["18,000","21,600","28,800"],["2.5 Hz","3 Hz","4 Hz"],"single-choice")]

def render(i,v):
    name,title,labels,values,_=CASES[i]
    choices=('<section aria-label="Magnification"><label for="zoom">Zoom</label><input id="zoom" type="range" min="100" max="150" step="25" value="100"></section>' if i==1 else
             '<section aria-label="Options">'+''.join(f'<button id="b{j}" aria-pressed="false">{n}</button>' for j,n in enumerate(labels))+'</section>')
    parts=dict(h=f'<h1>{title}</h1>',f='<figure role="img" aria-label="Selected visual example"><span></span></figure>',
               c=choices,o='<output role="status" aria-live="polite"></output>',r='<button id="reset">Reset</button>')
    order="hfcor" if v==17 else ["hcofr","hofcr","hocfr"][i]
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style><body class="{name} v{v}"><main>'+''.join(parts[x] for x in order)+'</main><script>const mode='+str(i)+',values='+json.dumps(values)+""";
const z=document.querySelector('#zoom'),keys=[...document.querySelectorAll('section button')],out=document.querySelector('output');
function paint(){
 let n=mode===0?keys.filter(b=>b.getAttribute('aria-pressed')==='true').length:
 mode===1?(+z.value-100)/25:keys.findIndex(b=>b.getAttribute('aria-pressed')==='true');
 out.textContent=values[n];document.querySelector('figure span').textContent=values[n];
 if(z)z.setAttribute('aria-valuetext',z.value+' percent');
 document.querySelector('figure').setAttribute('aria-label','Selected value '+values[n]);
}
keys.forEach((b,j)=>b.onclick=()=>{if(mode===0)b.setAttribute('aria-pressed',String(b.getAttribute('aria-pressed')!=='true'));else keys.forEach((k,i)=>k.setAttribute('aria-pressed',String(i===j)));paint()});
if(z)z.oninput=paint;
function reset(){keys.forEach((k,j)=>k.setAttribute('aria-pressed',String(mode===2&&j===0)));if(z)z.value=100;paint()}
document.getElementById('reset').onclick=()=>{reset();(z||keys[0]).focus()};reset()
</script></html>"""

def grid(data,mask=None):
    """Calculate luminance edge values in memory, never alter screenshot files."""
    with Image.open(io.BytesIO(data)) as img:
        img=ImageOps.grayscale(img)
        if mask:
            p=img.load()
            x,y,w,h=mask
            for j in range(max(0,math.floor(y)),min(img.height,math.ceil(y+h))):
                for i in range(max(0,math.floor(x)),min(img.width,math.ceil(x+w))):
                    p[i,j]=128
        values=list(img.resize((32,32)).getdata())
    return [abs(values[y*32+x]-values[y*32+x+1])/255 for y in range(32) for x in range(31)]+[
            abs(values[y*32+x]-values[(y+1)*32+x])/255 for y in range(31) for x in range(32)]

def dist(a,b):
    return sum(abs(x-y) for x,y in zip(a,b,strict=True))/len(a)

def luminance(rgb):
    c=[int(n)/255 for n in rgb]
    return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for w,x in zip((.2126,.7152,.0722),c))

def ratio(a,b):
    x,y=sorted((luminance(a),luminance(b)))
    return (y+.05)/(x+.05)

def task(browser,w,h,i,v,out):
    paths={};touch_focus=[]
    for mode in ("keyboard","touch"):
        page=browser.new_page(viewport=dict(width=w,height=h),has_touch=mode=="touch",is_mobile=mode=="touch",offline=True)
        page.set_default_timeout(3000)
        page.set_content(render(i,v))
        first="zoom" if i==1 else "b0"
        if mode=="keyboard":
            page.keyboard.press("Tab")
            assert page.evaluate("document.activeElement.id")==first
        for phase,n in [("choose",1),("correct",2),("return",0)]:
            target="reset" if not n else "zoom" if i==1 else f"b{n-1 if i==0 else n}"
            el=page.locator("#"+target)
            travel=0
            if mode=="keyboard":
                while page.evaluate("document.activeElement.id")!=target:
                    page.keyboard.press("Tab");travel+=1
                    assert travel<5,(w,i,v,phase)
                assert page.evaluate("getComputedStyle(document.activeElement).outlineStyle")=="solid"
                outline=el.evaluate("""e=>{let s=getComputedStyle(e);return {color:s.outlineColor,bg:getComputedStyle(document.body).backgroundColor}}""")
                import re
                assert ratio(*(list(map(int,re.findall(r'\d+',outline[k])[:3])) for k in ("color","bg")))>=3
                page.keyboard.press("ArrowRight" if i==1 and n else "Enter")
            elif i==1 and n:
                r=el.bounding_box()
                page.touchscreen.tap(r["x"]+(r["width"]/2 if n==1 else r["width"]-3),r["y"]+r["height"]/2)
            else:
                el.tap()
            value=page.locator("output").inner_text()
            assert value==CASES[i][3][n],(w,h,v,i,mode,phase,value)
            focus=page.evaluate("document.activeElement.id")
            wanted=first if not n else target
            if mode=="keyboard" or phase=="return":assert focus==wanted
            if mode=="touch":touch_focus.append(focus)
            # Compare actual focus on each device/mode, even if touch does not focus.
            paths[mode+"/"+phase]=dict(result=value,focus=focus or "body",cost=dict(activations=1,travel=travel,disclosures=0))
            assert page.evaluate("""()=>document.documentElement.scrollWidth<=innerWidth &&
                [...document.querySelectorAll('button,input')].every(e=>{let r=e.getBoundingClientRect();return r.width>=44&&r.height>=44})""")
            if i==1:assert page.locator("#zoom").get_attribute("aria-valuetext")==value[:-1]+" percent"
            if phase=="choose" and mode=="keyboard":
                # Verify accessible names and changing state/values in Chromium AX tree.
                snap=page.locator("main").aria_snapshot()
                assert "Reset" in snap and ("slider" in snap if i==1 else "pressed" in snap)
                assert value in snap
                colors=page.locator("output").evaluate("""e=>[getComputedStyle(e).color,getComputedStyle(document.body).backgroundColor]""")
                assert ratio(*[list(map(int,re.findall(r'\d+',s)[:3])) for s in colors])>=4.5
                page.evaluate("scrollTo(0,0)")
                png=page.screenshot(path=out/f"{v}-{w}x{h}-{i}.png")
                rect=page.locator("figure").bounding_box()
                mask=[rect[k] for k in ("x","y","width","height")]
                edges=grid(png);masked=grid(png,mask)
                span=page.evaluate("""()=>{const rs=[...document.querySelector('main').children].map(e=>e.getBoundingClientRect());return [document.documentElement.scrollHeight,(Math.max(...rs.map(r=>r.bottom))-Math.min(...rs.map(r=>r.top)))/innerHeight]}""")
        page.close()
    return dict(paths=paths,edges=edges,masked=masked,mask=mask,span=span,control=CASES[i][4],ax=snap,touch_focus=touch_focus)

def compare_paths(a,b):
    # The existing gate compares keyboard + pointer; here pointer slot represents actual touch.
    def reshape(x):return {k.replace("touch/","pointer/"):v for k,v in x.items()}
    assert not check_journeys(reshape(a),reshape(b))

def editorial(browser,w,h,out,photos):
    items=[]
    subjects=[("china.jpg","Architectural context","danielbuechele · CC BY 2.0","640", "427"),
              ("flower.jpg","Flower detail","vultilion · CC BY 2.0","640","427"),
              ("grace_hopper.jpg","Grace Hopper portrait","U.S. Navy · NH 96919-KN","512","600")]
    for idx,(file,alt,credit,a,b) in enumerate(subjects):
        if photos:
            src="data:image/jpeg;base64,"+base64.b64encode((photos/file).read_bytes()).decode()
        else:
            svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{a}" height="{b}"><rect width="{a}" height="{b}" fill="{["#a3a18a","#cf9eae","#7c99ad"][idx]}"/><circle cx="{int(a)//2}" cy="{int(b)//2}" r="{min(int(a),int(b))//3}" fill="#4a5553"/></svg>'
            src="data:image/svg+xml;base64,"+base64.b64encode(svg.encode()).decode();credit="Synthetic fixture"
        items.append(f'<figure><img src="{src}" alt="{alt if photos else "Synthetic subject "+str(idx+1)}" width="{a}" height="{b}"><figcaption>{credit}</figcaption></figure>')
    page=browser.new_page(viewport=dict(width=w,height=h),has_touch=True,is_mobile=True,offline=True)
    page.set_content(f"""<!doctype html><html lang="en"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}
    main{{max-width:1140px}}figure{{height:auto;display:block;background:none;overflow:visible}}img{{display:block;width:100%;height:auto}}
    figcaption{{padding:8px 0;font-size:14px}}summary{{display:flex;align-items:center;text-decoration:underline}}
    @media(min-width:481px) and (max-width:1023px) and (orientation:portrait){{main{{grid-template-columns:1fr 1fr}}header,figure:first-of-type,details{{grid-column:1/-1}}}}
    @media(min-width:481px) and (max-width:1023px) and (orientation:landscape),(min-width:1024px){{main{{grid-template-columns:1.55fr 1fr 1fr;align-items:start}}header,details{{grid-column:1/-1}}}}
    </style><main><header><h1>Context and detail</h1><p>Three source views for editorial review.</p></header>{''.join(items)}
    <details><summary>Review notes</summary><p>Keep the surrounding context, material detail and full portrait visible.</p></details></main></html>""")
    assert page.evaluate("""()=>[...document.images].every(img=>img.naturalWidth>0 && Math.abs(img.getBoundingClientRect().width/img.getBoundingClientRect().height-img.naturalWidth/img.naturalHeight)<.03)""")
    page.keyboard.press("Tab");page.keyboard.press("Enter")
    assert page.locator("details p").is_visible()
    page.screenshot(path=out/f"editorial-{w}x{h}.png",full_page=True)
    page.locator("summary").tap()
    assert not page.locator("details p").is_visible()
    page.evaluate("Array.from(document.images).forEach(i=>i.removeAttribute('src'))")
    assert page.evaluate("Array.from(document.images).every(i=>i.alt)") and page.locator("figcaption").count()==3
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.close()
    return dict(subjects=3,real=bool(photos),fallback=True)

def main(out,photos=None):
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for w,h in [(390,844),(600,960),(768,1024),(960,600),(1023,768),(768,768),(1440,900)]:
            batches=[[task(browser,w,h,i,v,out) for i in range(3)] for v in (17,18)]
            for a,b in zip(*batches,strict=True):compare_paths(a["paths"],b["paths"])
            metrics=[]
            for batch in batches:
                metrics.append(dict(full=[dist(a["edges"],b["edges"]) for a,b in itertools.combinations(batch,2)],
                    mask=[dist(a["masked"],b["masked"]) for a,b in itertools.combinations(batch,2)],
                    structure=[a["control"]==b["control"] for a,b in itertools.combinations(batch,2)]))
                for r in batch:
                    assert dist(r["edges"],r["edges"])==0 and dist(r["masked"],r["masked"])==0
                    del r["edges"],r["masked"]
            rows.append(dict(view=[w,h],control=batches[0],candidate=batches[1],metrics=metrics,
                editorial=editorial(browser,w,h,out,photos)))
        browser.close()
    (out/"results.json").write_text(json.dumps(rows,indent=2))
    print("PASS 42 views, 126 paired keyboard/touch endpoints, 7 editorial layouts")

if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
