"""Matched task probes and editorial layout; synthetic images in CI."""
import base64,sys,json,itertools,io
from pathlib import Path
from PIL import Image,ImageOps
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"atlas"))
from semantic_research import check_journeys

CSS="""
*{box-sizing:border-box}body{margin:0;background:#f6f3e8;color:#20322d;font:16px system-ui}
main{width:92%;max-width:530px;margin:20px auto;display:grid;gap:15px}
h1,p,figure{margin:0}h1{font:36px Georgia,serif}button{font:inherit;color:inherit;
border:1px solid;border-radius:9px;background:none;min-width:48px;min-height:48px;padding:8px;cursor:pointer}
button:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid #a65313;outline-offset:2px}
button[aria-pressed=true]{background:#20322d;color:#fff}section{display:flex;gap:8px}
section button{flex:1}output{font:700 25px monospace;display:block}
figure{display:grid;place-items:center;height:115px;background:#c4d1bb;border-radius:8px}
figure div{font:48px Georgia,serif}#reset{justify-self:start}
.v17.map section{display:grid;gap:6px}.v17.map button{text-align:left}
.v17.map figure{background:repeating-linear-gradient(145deg,#a3c2ac 0 9px,#6e947e 10px 14px,#dfdcb6 15px 28px);height:170px}
.v17.gear{background:#e4efab;color:#29320c}.v17.gear figure{border-radius:50%;height:145px;width:145px;justify-self:center;background:#27330d;color:#e4efab}
.v17.gear h1{font:bold 45px system-ui;letter-spacing:-.06em}.gear input{width:100%;min-height:48px;accent-color:#405425}
.v17.cinema{background:#242036;color:#ffe6ce}.v17.cinema h1{font:36px system-ui;letter-spacing:-.07em}
.v17.cinema figure{background:linear-gradient(160deg,#713851,#ed9462 54%,#2c233f 55%);height:160px}
.v17.cinema section button:before{content:'';display:block;margin:3px auto 9px;width:38px;height:21px;border:2px solid}
.v17.cinema section button:nth-child(2):before{height:16px}
.v17.cinema button[aria-pressed=true]{background:#ffe6ce;color:#242036}
@media(min-width:481px) and (max-width:1023px){.v17 main{max-width:860px;gap:18px}}
@media(min-width:760px){.v17 main{max-width:1120px;min-height:62vh;margin:50px auto;grid-template-columns:1fr 1fr;align-content:center;align-items:center;gap:22px 40px}.v17 figure{grid-column:2;grid-row:1/5;height:350px}.v17.map figure{height:400px}.v17.gear figure{width:min(100%,350px);height:auto;aspect-ratio:1}.v17.cinema figure{height:440px;grid-column:1}.v17.cinema main>:not(figure){grid-column:2}.v17 output{font-size:34px}}
"""
CASES=[("map","Elevation",["400 m","600 m","800 m"],["75%","32%","7%"]),
       ("gear","Gear development",["14","15","16"],["7.20 m","6.72 m","6.30 m"]),
       ("cinema","Projection format",["Flat","Scope","4K"],["1998 × 1080","2048 × 858","3996 × 2160"])]

def render(i,v):
    name,title,labels,values=CASES[i]
    if i==1:
        controls='<section><input id="range" aria-label="Sprocket teeth" type="range" min="14" max="16" step="1" value="14"></section>'
    else:
        controls='<section aria-label="Options">'+''.join(f'<button id="b{j}" aria-pressed="false">{s}</button>' for j,s in enumerate(labels))+'</section>'
    parts=dict(h=f'<h1>{title}</h1>',f='<figure aria-hidden="true"><div></div></figure>',
               c=controls,o='<output aria-live="polite"></output>',r='<button id="reset">Reset</button>')
    order="hfcor" if v==16 else ["hcofr","hofcr","hcfor"][i]
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><style>{CSS}</style><body class="{name} v{v}"><main>'+''.join(parts[x] for x in order)+ '</main><script>const vals='+json.dumps(values)+', labels='+json.dumps(labels)+""";
const range=document.querySelector('#range'),keys=[...document.querySelectorAll('section button')];
function choose(j){keys.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===j)));
document.querySelector('output').textContent=vals[j];
document.querySelector('figure div').textContent=labels[j];if(range){range.value=j+14;range.setAttribute("aria-valuetext", labels[j]+" teeth, "+vals[j]);}}
keys.forEach((b,i)=>b.onclick=()=>choose(i));if(range)range.oninput=()=>choose(+range.value-14);
document.querySelector('#reset').onclick=()=>{choose(0);(range||keys[0]).focus()};choose(0);
</script></html>"""

def edge_grid(path):
    """Luminance differences at fixed 32 × 32 resolution, no colors or DOM input."""
    with Image.open(path) as im:
        p=list(ImageOps.grayscale(im).resize((32,32)).getdata())
    return [abs(p[y*32+x]-p[y*32+x+1])/255 for y in range(32) for x in range(31)]+[
        abs(p[y*32+x]-p[(y+1)*32+x])/255 for y in range(31) for x in range(32)]

def difference(a,b):
    return sum(abs(x-y) for x,y in zip(a,b,strict=True))/len(a)

def task(page,i,v,w,h,out):
    paths={}
    for mode in ("keyboard","pointer"):
        page.goto("about:blank")
        page.set_content(render(i,v))
        for n,phase in [(1,"choose"),(2,"correct"),(0,"return")]:
            target="reset" if n==0 else "range" if i==1 else f"b{n}"
            tabs=(1 if i==1 else 2) if n==1 else (0 if i==1 else 1) if n==2 else 1
            if mode=="keyboard":
                for _ in range(tabs):page.keyboard.press("Tab")
                assert page.evaluate("document.activeElement.id")==target
                page.keyboard.press("ArrowRight" if i==1 and n else "Enter")
            elif i==1 and n:
                el=page.locator("#range")
                rect=el.bounding_box()
                el.click(position=dict(x=rect["width"]/2 if n==1 else rect["width"]-3,y=rect["height"]/2))
            else:page.locator("#"+target).click()
            focus=page.evaluate("document.activeElement.id")
            value=page.locator("output").inner_text()
            assert focus==("range" if i==1 else f"b{n}") and value==CASES[i][3][n],(w,i,v,phase,focus,value)
            paths[mode+"/"+phase]=dict(result=value,focus=focus,cost=dict(activations=1,travel=tabs if mode=="keyboard" else 0,disclosures=0))
            assert page.evaluate("""()=>document.documentElement.scrollWidth<=innerWidth &&
            Array.from(document.querySelectorAll('button,input')).every(e=>{let r=e.getBoundingClientRect();return r.width>=44&&r.height>=44&&r.bottom<=innerHeight})""")
            if phase=="choose" and mode=="keyboard":
                path=out/f"{v}-{w}-{i}.png"
                page.screenshot(path=path)
                span=page.evaluate("""()=>{let r=[...document.querySelector('main').children].map(e=>e.getBoundingClientRect());
                   return (Math.max(...r.map(e=>e.bottom))-Math.min(...r.map(e=>e.top)))/innerHeight}""")
    return dict(paths=paths,vertical_span=span,edges=edge_grid(path))

def editorial(page,w,out,photos):
    # Two distinct editorial subjects. CI uses synthetic shapes; reviewed local CC BY photographs optional.
    media=[]
    for i,name in enumerate(["china.jpg","flower.jpg"]):
        if photos:
            path=photos/name
            src="data:image/jpeg;base64,"+base64.b64encode(path.read_bytes()).decode()
            credit=["danielbuechele","vultilion"][i]+" · CC BY 2.0"
        else:
            svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="427"><rect width="640" height="427" fill="{["#6f877c","#c5b894"][i]}"/><circle cx="{[200,400][i]}" cy="170" r="130" fill="#31493c"/></svg>'
            src="data:image/svg+xml;base64,"+base64.b64encode(svg.encode()).decode()
            credit="Synthetic fixture"
        media.append((src,credit))
    page.goto("about:blank")
    page.set_content(f"""<!doctype html><html lang="en"><style>{CSS}
    body{{background:#efe8d6;color:#332b25}}main{{max-width:1050px;gap:18px}}
    img{{width:100%;height:auto;display:block}}figure{{height:auto;background:none;display:block}}
    figcaption{{font-size:14px;margin:8px 0}}article{{display:grid;gap:12px}}summary{{min-height:44px;cursor:pointer;display:flex;align-items:center;text-decoration:underline}}
    @media(min-width:760px){{main{{grid-template-columns:1.65fr 1fr;align-items:start;margin:45px auto}}header{{grid-column:1/-1}}}}
    </style><main><header><p>FIELD NOTES</p><h1>Structure & bloom</h1></header>
    <figure><img alt="{'Architectural roof and landscape' if photos else 'Large synthetic scene'}" src="{media[0][0]}"><figcaption>{media[0][1]}</figcaption></figure>
    <article><figure><img alt="{'Close-up of a flower' if photos else 'Small synthetic detail'}" src="{media[1][0]}"><figcaption>{media[1][1]}</figcaption></figure>
    <details><summary>Open field notes</summary><p>Observe the contrast between the wider scene and the close detail.</p></details></article></main></html>""")
    assert page.evaluate("Array.from(document.images).every(i=>i.naturalWidth===640&&i.naturalHeight===427 && Math.abs(i.width/i.height-640/427)<.02)")
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    assert page.locator("details p").is_visible()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.screenshot(path=out/f"editorial-{w}.png",full_page=True)
    page.locator("summary").click()
    assert not page.locator("details p").is_visible()
    page.evaluate("Array.from(document.images).forEach(i=>i.removeAttribute('src'))")
    assert page.evaluate("Array.from(document.images).every(i=>i.alt)") and page.locator("figcaption").count()==2
    return dict(photo=bool(photos),subjects=2)

def main(out,photos=None):
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        page=browser.new_page(offline=True)
        for w,h in [(320,640),(390,844),(481,800),(768,900),(1023,900),(1440,900)]:
            page.set_viewport_size(dict(width=w,height=h))
            batches=[]
            for v in (16,17):
                batch=[task(page,i,v,w,h,out) for i in range(3)]
                batches.append(batch)
            for a,b in zip(*batches,strict=True):
                assert not check_journeys(a["paths"],b["paths"])
                if w>=1024:assert b["vertical_span"]>a["vertical_span"],(w,a["vertical_span"],b["vertical_span"])
            distance=[[difference(a["edges"],b["edges"]) for a,b in itertools.combinations(batch,2)] for batch in batches]
            assert all(difference(a["edges"],a["edges"])==0 for batch in batches for a in batch)
            for batch in batches:
                for a in batch:del a["edges"]
            rows.append(dict(width=w,control=batches[0],candidate=batches[1],edge_distances=distance,editorial=editorial(page,w,out,photos)))
        browser.close()
    (out/"results.json").write_text(json.dumps(rows,indent=2))
    print("PASS 36 UI states, 108 paired endpoints, 6 editorial layouts")

if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
