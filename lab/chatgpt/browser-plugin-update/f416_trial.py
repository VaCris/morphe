"""Offline matched trials. A local photo can be supplied separately for private review."""
import sys,json,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"atlas"))
from evidence_research import component,crop
from semantic_research import check_journeys

CASES=[
    ("inspect-sequence","Lunar phases",["New","First quarter","Full"],["0%","50%","100%"]),
    ("compare-dimensions","Paper formats",["A3","A4","A5"],["297 × 420 mm","210 × 297 mm","148 × 210 mm"]),
    ("recognize-symbol","Signal flags",["D","I","P"],["Delta","India","Papa"])]
CSS="""
*{box-sizing:border-box}body{margin:0;font:17px system-ui;background:#f6f3ee;color:#172538}
main{width:92%;max-width:480px;margin:24px auto;display:grid;gap:18px}
h1,figure,p{margin:0}h1{font:36px Georgia,serif}button,summary{font:inherit;color:inherit;
border:1px solid;border-radius:12px;min-height:48px;min-width:48px;background:none;padding:8px;cursor:pointer}
button[aria-pressed=true]{outline:3px solid;outline-offset:2px;font-weight:bold}
:focus-visible{box-shadow:inset 0 0 0 3px #db694e}section{display:flex;gap:12px}
section button{flex:1}output{font:bold 28px monospace}#reset{justify-self:start}
.phase-strip{background:#1c2136;color:#ffedc8}.phase-strip i{display:block;width:44px;height:44px;
border-radius:100%;border:1px solid;margin:6px auto 12px}
.phase-strip #b1 i{background:linear-gradient(90deg,transparent 50%,currentColor 50%)}
.phase-strip #b2 i{background:currentColor}
.dimension-rows section{flex-direction:column}.dimension-rows button{display:flex;
justify-content:space-between;font-variant-numeric:tabular-nums}
.symbol-palette{background:#fbd654;color:#102558}.symbol-palette i{display:block;margin:4px auto;
width:52px;height:52px;background:#154491}
.symbol-palette #b0 i{background:linear-gradient(#ffeb53 25%,#154491 25% 75%,#ffeb53 75%)}
.symbol-palette #b1 i{background:radial-gradient(#141319 33%,#ffeb53 34%)}
.symbol-palette #b2 i{border:13px solid #154491;background:white}
img{display:block;width:100%;height:252px;object-fit:cover;object-position:50% 0%}
figcaption{font-size:14px;margin:8px 0}summary{list-style-position:inside}
details p{margin-top:10px;line-height:1.45}article{display:grid;gap:16px;align-content:center}
@media(min-width:760px){
.wide main{max-width:1120px;grid-template-columns:1fr 1fr;align-items:center;gap:32px;margin:clamp(42px,20vh,185px) auto 32px}
.wide section{grid-column:2;grid-row:1/4}.wide h1{font-size:46px}.wide output{font-size:34px}
.wide section button{min-height:85px}.wide.symbol-palette i{width:72px;height:72px}.wide.symbol-palette #b2 i{border-width:18px}.wide img{height:480px}.wide figure{grid-column:2;grid-row:1}
.wide.phase-strip i{width:58px;height:58px}
}
"""


def render(index,version):
    task,title,labels,values=CASES[index]
    style=component(task) if version==16 else "base"
    buttons=""
    for j,label in enumerate(labels):
        extra=""
        if style=="dimension-rows":
            extra=f"<span>{values[j]}</span>"
        elif style!="base":
            extra='<i aria-hidden="true"></i>'
        buttons+=f'<button id="b{j}" aria-pressed="false">{label}{extra}</button>'
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><style>'+CSS+'</style>'
            +f'<body class="{style} {"wide" if version==16 else ""}"><main><h1>{title}</h1>'
            +f'<section aria-label="{title}">{buttons}</section><output></output>'
            +'<button id="reset">Reset</button></main><script>const values='+json.dumps(values)+""";
const keys=[...document.querySelectorAll('section button')];
function choose(i){
 keys.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
 document.querySelector('output').textContent=values[i]
}
keys.forEach((b,i)=>b.onclick=()=>choose(i));
document.querySelector('#reset').onclick=()=>{choose(0);keys[0].focus()};choose(0)
</script></html>""")


def run(page,index,version,w,out):
    paths={}
    for mode in ("keyboard","pointer"):
        page.goto("about:blank")
        page.set_content(render(index,version))
        for phase,target,n,steps in [("choose","b1",1,2),("correct","b2",2,1),("return","reset",0,1)]:
            if mode=="keyboard":
                for _ in range(steps):
                    page.keyboard.press("Tab")
                assert page.evaluate("document.activeElement.id")==target
                page.keyboard.press("Enter")
            else:
                page.locator("#"+target).click()
            result=page.locator("output").inner_text()
            focus=page.evaluate("document.activeElement.id")
            assert focus==f"b{n}" and result==CASES[index][3][n]
            assert page.locator('[aria-pressed=true]').get_attribute('id')==focus
            assert page.evaluate("""()=>document.documentElement.scrollWidth<=innerWidth &&
              [...document.querySelectorAll('button')].every(b=>{
                const r=b.getBoundingClientRect();return r.width>=44&&r.height>=44&&r.bottom<=innerHeight
              })""")
            paths[mode+"/"+phase]=dict(result=result,focus=focus,cost=dict(
                travel=steps if mode=="keyboard" else 0,activations=1,disclosures=0))
            if phase=="choose" and mode=="keyboard":
                page.screenshot(path=out/f"{version}-{w}-{index}.png")
                span=page.evaluate("""()=>{let boxes=[...document.querySelectorAll('button')]
                .map(b=>b.getBoundingClientRect());return (Math.max(...boxes.map(b=>b.right))-
                Math.min(...boxes.map(b=>b.left)))/innerWidth}""")
    return dict(paths=paths,span=span)


def portrait(page,w,out,photo):
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="512" height="600"><rect width="512" height="600" fill="#849b95"/><rect x="103" y="60" width="306" height="270" fill="#213843"/></svg>'
    src="data:image/svg+xml;base64,"+base64.b64encode(svg.encode()).decode()
    title,credit,alt,note="Crop study","Synthetic geometry","Dark focus rectangle","Keep the full rectangle visible."
    if photo:
        src="data:image/jpeg;base64,"+base64.b64encode(photo.read_bytes()).decode()
        title,credit,alt,note=("Grace Hopper","U.S. Navy · NH 96919-KN · Matplotlib sample",
            "Grace Hopper in uniform","Official portrait from the Naval History and Heritage Command.")
    page.goto("about:blank")
    page.set_content(f"""<!doctype html><html lang="en"><meta charset="utf-8"><style>{CSS}</style>
    <body class="wide"><main><article><p>ARCHIVE / 01</p><h1>{title}</h1>
    <details><summary>View record</summary><p>{note}</p></details></article>
    <figure><img alt="{alt}" src="{src}"><figcaption>{credit}</figcaption></figure></main></html>""")
    assert page.evaluate("document.images[0].naturalWidth===512 && document.images[0].naturalHeight===600")
    frame=page.evaluate("[document.images[0].clientWidth,document.images[0].clientHeight]")
    report=crop((512,600),frame,(.2,.01,.8,.55),(.5,0))
    assert report["fits"],(w,frame,report)
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    assert page.locator("details p").is_visible()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.screenshot(path=out/f"editorial-{w}.png",full_page=True)
    page.locator("summary").click()
    assert not page.locator("details p").is_visible()
    page.evaluate("document.images[0].removeAttribute('src')")
    assert page.locator("figcaption").is_visible() and page.locator("img").get_attribute("alt")
    return dict(frame=frame,photo=bool(photo),**report)


def main(out,photo=None):
    out.mkdir(exist_ok=True,parents=True)
    data=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        page=browser.new_page(offline=True)
        page.set_default_timeout(3000)
        for w,h in [(320,568),(390,844),(768,900),(1440,900)]:
            page.set_viewport_size(dict(width=w,height=h))
            items=[]
            for idx in range(3):
                old,new=[run(page,idx,v,w,out) for v in (15,16)]
                assert not check_journeys(old["paths"],new["paths"])
                if w>=760:
                    assert new["span"]>old["span"]
                items.append(dict(task=CASES[idx][0],control=old,candidate=new))
            data.append(dict(width=w,items=items,portrait=portrait(page,w,out,photo)))
        browser.close()
    (out/"results.json").write_text(json.dumps(data,indent=2))
    print("PASS 24 UI states, 72 paired endpoints, 4 editorial frames")


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
