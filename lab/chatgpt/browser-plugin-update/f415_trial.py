"""Matched synthetic probes. No remote content or plugin installation."""
import json,sys
from pathlib import Path
from itertools import combinations
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"atlas"))
from semantic_research import check_journeys
from spatial_research import silhouette,compare
from audience_research import review_batch

CASES={
    "paper":("Sonobe",["Cube","Octahedron","Icosahedron"],["6 modules","12 modules","30 modules"]),
    "rail":("Scale · 960 mm",["1:160","1:120","1:80"],["6 mm","8 mm","12 mm"]),
    "deck":("Standing pins",list("789")+["10","4","5","6","2","3","1"],[])}
CSS="""
*{box-sizing:border-box}body{margin:0;background:#f6f5ef;color:#222;font:16px system-ui}
main{margin:auto;max-width:600px;padding:16px;display:flex;flex-direction:column;gap:14px}
h1{margin:0;font-size:30px}output{display:block;padding:12px;font:bold 24px monospace;background:#0001}
section,div{display:flex;gap:6px;justify-content:center;flex-wrap:wrap}
button{font:inherit;background:transparent;color:inherit;border:1px solid;min-width:46px;min-height:46px;border-radius:8px;cursor:pointer}
button[aria-pressed=true]{background:#151515;color:white}button:focus-visible{outline:3px solid #0973c6;outline-offset:2px}
#reset{align-self:flex-end;padding:0 16px}
.paper{background:#f9ebd9;color:#822f19;font:17px Georgia,serif}
.paper h1{font:italic 43px Georgia,serif}
.paper output{background:none;font:36px Georgia,serif;padding:28px 0;border-top:1px solid}
.paper section{justify-content:start}.paper button{border-radius:25px;padding:0 10px}
.rail{background:#142f38;color:#dffff8;font:17px monospace}
.rail section{flex-direction:column}.rail button{text-align:left;padding-left:20px}
.rail output{text-align:right;color:#c9ff77;font-size:34px;border-bottom:2px solid}
.deck{background:#f0f59b;color:#302669}.deck section{flex-direction:column}
.deck section button{border-radius:50%;font-weight:bold}
.deck h1{text-transform:uppercase;font-size:26px}.deck output{text-align:center}
"""

def fixture(name,version):
    title,labels,values=CASES[name]
    buttons=[f'<button aria-pressed="false" id="b{i}">{v}</button>' for i,v in enumerate(labels)]
    body="".join(buttons)
    if version==15 and name=="deck":
        body="".join("<div>"+"".join(buttons[i:j])+"</div>" for i,j in [(0,4),(4,7),(7,9),(9,10)])
    parts=dict(t=f'<h1 id="title">{title}</h1>',c=f'<section id="controls" aria-label="{title}">{body}</section>',
               o='<output id="result">—</output>',r='<button id="reset">Reset</button>')
    order="tocr" if version==14 else dict(paper="tocr",rail="tcor",deck="tcro")[name]
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><style>'+CSS+'</style><body class="'
            +(name if version==15 else "base")+'"><main>'+''.join(parts[i] for i in order)
            +'</main><script>const values='+json.dumps(values)+""";
const keys=[...document.querySelectorAll('section button')],out=document.querySelector('output');
keys.forEach((b,i)=>b.onclick=()=>{
 let selected=b.getAttribute('aria-pressed')==='true';
 if(values.length) keys.forEach(k=>k.setAttribute('aria-pressed','false'));
 b.setAttribute('aria-pressed',String(values.length>0||!selected));
 out.textContent=values.length?values[i]:'Pins '+keys.filter(k=>k.getAttribute('aria-pressed')==='true').map(k=>k.textContent).join(', ');
});
document.querySelector('#reset').onclick=()=>{
 keys.forEach(k=>k.setAttribute('aria-pressed','false'));out.textContent='—';keys[0].focus()
};
</script></html>""")

def trial(browser,name,version,w,h,out):
    page=browser.new_page(viewport=dict(width=w,height=h),offline=True)
    page.set_default_timeout(3500)
    _,labels,values=CASES[name]
    paths={}
    for mode in ("pointer","keyboard"):
        page.goto("about:blank")
        page.set_content(fixture(name,version))
        for phase,target,expected,tabs in [
            ("choose","b0",values[0] if values else "Pins 7",1),
            ("correct","b"+str(len(labels)-1),values[-1] if values else "Pins 7, 1",len(labels)-1),
            ("return","reset","—",1)]:
            travel=0
            if mode=="keyboard":
                for _ in range(tabs):
                    page.keyboard.press("Tab")
                    travel+=1
                assert page.evaluate("document.activeElement.id")==target
                page.keyboard.press("Enter")
            else:
                page.locator("#"+target).click()
            focus=page.evaluate("document.activeElement.id")
            result=page.locator("output").inner_text()
            assert focus==("b0" if phase=="return" else target) and result==expected
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight")
            paths[mode+"/"+phase]=dict(result=result,focus=focus,cost=dict(activations=1,travel=travel,disclosures=0))
            if phase=="correct" and mode=="keyboard":
                page.screenshot(path=out/f"{version}-{w}-{name}.png")
                boxes=page.evaluate("""()=>Object.fromEntries(['title','controls','result','reset'].map(id=>
                    [id,Array.from(document.querySelectorAll(id==='controls'?'section button':'#'+id),e=>{
                     const {x,y,width,height}=e.getBoundingClientRect();return [x,y,width,height]})]))""")
                assert all(min(rect[2:])>=44 for rect in boxes["controls"]+boxes["reset"])
                order=page.evaluate("Array.from(document.querySelectorAll('main>*'),e=>e.id)")
                shape=silhouette(w,h,boxes)
    page.close()
    return dict(sector=name,viewport=[w,h],order=order,shape=shape,boxes=boxes,paths=paths,
                control="multiple" if name=="deck" else "single",detail="live-result")

def main(out):
    out.mkdir(exist_ok=True,parents=True)
    data=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for w,h in [(320,568),(390,800),(768,800),(1440,800)]:
            control=[]
            for version in (14,15):
                batch=[trial(browser,n,version,w,h,out) for n in CASES]
                if control:
                    for a,b in zip(control,batch,strict=True):
                        assert not check_journeys(a["paths"],b["paths"])
                else:
                    control=batch
                review=review_batch(batch)
                pairs=[compare(a["shape"],b["shape"]) for a,b in combinations(batch,2)]
                assert review["order_alerts"]==(3 if version==14 else 0)
                data.append(dict(width=w,version=version,batch=batch,structure=review,geometry=pairs))
        browser.close()
    (out/"results.json").write_text(json.dumps(data,indent=2))
    print("PASS 24 renders, 72 paired journey endpoints")

if __name__=="__main__":
    main(Path(sys.argv[1]))
