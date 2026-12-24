"""Matched synthetic composition exercises, not automated aesthetic scores."""
import json,sys,itertools
from pathlib import Path
import f418_trial as base
from playwright.sync_api import sync_playwright

original=base.render
base.CASES=[
 ("record","Coffee aroma record",["Floral","Fruit","Roasted"],["0 / 3","1 / 3","2 / 3"],"multiple-choice"),
 ("inspect","Mineral specimen",[],["100%","125%","150%"],"range"),
 ("watch","Bearing dimensions",["6200","6201","6202"],["10 × 30 mm","12 × 32 mm","15 × 35 mm"],"single-choice")]
CSS="""
.record{background:#eee1ce;color:#392b22}.record figure{background:#6d4d36;color:#fff}
.record figure span{color:#392b22}.record h1{font-family:Georgia,serif}
.inspect{background:#f6e2ec;color:#402033}.inspect h1{font-family:Georgia,serif}
.watch{background:#182425;color:#f9ebcb}.watch figure span{font-size:clamp(16px,4vw,28px);text-align:center}
.v19.record main{grid-template-columns:1fr;grid-template-rows:auto;align-content:start;min-height:0}
.v19.record main>*{grid-area:auto}.v19.record figure{width:100%;height:clamp(150px,31vh,270px);border-radius:28px 28px 8px 8px}
.v18.v19.inspect main{grid-template-columns:1fr;grid-template-rows:auto;align-content:start;min-height:0}
.v18.v19.inspect main>*{grid-area:auto}.v18.v19.inspect figure{height:clamp(180px,38vh,300px);border-radius:14px}
.v19.watch main{grid-template-columns:1fr;grid-template-rows:auto;align-content:start;min-height:0}
.v19.watch main>*{grid-area:auto}.v19.watch section{grid-template-columns:1fr}.v19.watch figure{width:min(100%,220px);height:auto}
@media(min-width:560px){
 .v19.record main{grid-template-columns:1fr 1fr;gap:16px 24px}
 .v19.record h1,.v19.record figure{grid-column:1/-1}
 .v19.record figure{height:clamp(150px,26vh,260px)}
 .v19.record section{grid-column:1;grid-row:3}
 .v19.record output{grid-column:2;grid-row:3}
 .v19.record #reset{grid-column:2;grid-row:4}
 .v18.v19.inspect main{max-width:880px;grid-template-columns:1fr auto}
 .v18.v19.inspect h1,.v18.v19.inspect figure{grid-column:1/-1}
 .v18.v19.inspect output{grid-column:2;grid-row:3}
 .v18.v19.inspect section{grid-column:1;grid-row:3}
 .v19.watch main{max-width:1000px;grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:center}
 .v19.watch h1{grid-column:1/-1}
 .v19.watch output{grid-column:1;grid-row:2}
 .v19.watch section{grid-column:1;grid-row:3}
 .v19.watch figure{grid-column:2;grid-row:2/5;width:min(90%,300px)}
 .v19.watch #reset{grid-column:1;grid-row:4}
}
@media(min-width:1024px){
 .v19.record main{max-width:1150px;grid-template-columns:1.3fr .7fr}
 .v19.record figure{height:300px}
 .v18.v19.inspect main{max-width:930px}
 .v18.v19.inspect figure{height:365px}
}
"""
def render(i,v):
    html=original(i,18)
    # Original baseline behavior, new CSS-only geometry, identical DOM and values.
    if v==19:html=html.replace(' v18"', ' v18 v19"')
    return html.replace("</style>",CSS+"</style>")
base.render=render

def main(out):
    out.mkdir(parents=True,exist_ok=True);rows=[]
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for w,h in [(390,844),(600,960),(768,1024),(960,600),(1023,768),(768,768),(1440,900)]:
            batches=[[base.task(browser,w,h,i,v,out) for i in range(3)] for v in (18,19)]
            for a,b in zip(*batches,strict=True):base.compare_paths(a["paths"],b["paths"])
            # Check actual top-level region geometry independently of screenshot similarity.
            page=browser.new_page(viewport=dict(width=w,height=h),offline=True)
            for i in range(3):
                page.set_content(render(i,19))
                rects=page.locator("main > *").evaluate_all("(es)=>es.map(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})")
                for a,b in itertools.combinations(rects,2):
                    assert a[0]+a[2]<=b[0]+.5 or b[0]+b[2]<=a[0]+.5 or a[1]+a[3]<=b[1]+.5 or b[1]+b[3]<=a[1]+.5,(w,h,i,a,b)
            page.close()
            metrics=[]
            for batch in batches:
                metrics.append(dict(full=[base.dist(a["edges"],b["edges"]) for a,b in itertools.combinations(batch,2)],
                    mask=[base.dist(a["masked"],b["masked"]) for a,b in itertools.combinations(batch,2)]))
                for r in batch:del r["edges"],r["masked"]
            rows.append(dict(view=[w,h],control=batches[0],candidate=batches[1],metrics=metrics))
        browser.close()
    (out/"results.json").write_text(json.dumps(rows,indent=2))
    print("PASS F4.19 42 views, 126 paired keyboard/touch endpoints")
if __name__=="__main__": main(Path(sys.argv[1]))
