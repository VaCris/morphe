"""Local browser comparison. No network dependencies in the rendered fixtures."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"atlas"))
from semantic_research import check_journeys

HTML = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box}body{margin:0;background:#f4efe4;color:#211f19;font:18px system-ui}
main{max-width:540px;margin:auto;padding:20px}h1{margin:0 0 20px;font-size:32px}
output{display:block;font:bold 27px monospace;padding:12px 0;border-top:2px solid}
button{font:inherit;min-height:50px;min-width:54px;padding:8px;border:1px solid;
background:transparent;color:inherit;border-radius:9px;cursor:pointer}
button:focus-visible{outline:3px solid #006793;outline-offset:3px}
section{display:flex;align-items:center;justify-content:space-between;margin:18px 0}
#clear{display:block;margin-left:auto}button:disabled{opacity:.5}
</style><main><h1>Film inventory</h1>LAYOUT</main>
<script>
let count=[0,0];const el=id=>document.getElementById(id)
function paint(){
 const n=count[0]*24+count[1]*36
 el('total').textContent=n+' frames'
 el('clear').disabled=n===0
 count.forEach((v,i)=>{el('v'+i).textContent=v;el('m'+i).disabled=!v})
}
count.forEach((v,i)=>{
 el('p'+i).onclick=()=>{count[i]++;paint()}
 el('m'+i).onclick=()=>{count[i]--;paint();if(!count[i])el('p'+i).focus()}
})
el('clear').onclick=()=>{count=[0,0];paint();el('p0').focus()}
paint()
</script></html>"""


def fixture(version):
    controls="".join(f'<section>{n} frames <button id="m{i}" aria-label="Remove {n}">−</button>'
                     f'<b id="v{i}"></b><button id="p{i}" aria-label="Add {n}">+</button></section>'
                     for i,n in enumerate((24,36)))
    total='<output id="total"></output>'
    clear='<button id="clear">Clear rolls</button>'
    return HTML.replace("LAYOUT",(controls+total if version==13 else total+controls)+clear)


def journey(page,version,mode,directory,label):
    page.set_content(fixture(version))
    result={}
    def step(phase,commands,expected,focus):
        travel=0
        for target in commands:
            if target in ("Tab","Shift+Tab"):
                page.keyboard.press(target)
                travel+=1
            elif mode=="keyboard":
                assert page.evaluate("document.activeElement.id")==target
                page.keyboard.press("Enter")
            else:
                page.locator("#"+target).click()
        value=page.locator("#total").inner_text()
        actual=page.evaluate("document.activeElement.id")
        assert value==f"{expected} frames" and actual==focus
        assert page.evaluate("""document.documentElement.scrollWidth===innerWidth && !scrollY &&
          [...document.querySelectorAll('button,output')].every(el=>{
            const b=el.getBoundingClientRect()
            return b.top>=0 && b.bottom<=innerHeight && (el.tagName==='OUTPUT'||Math.min(b.width,b.height)>=44)
          })""")
        result[mode+"/"+phase]=dict(result=value,focus=actual,
            cost=dict(activations=len(commands)-travel,travel=travel,disclosures=0))
        if mode=="keyboard":
            page.screenshot(path=str(directory/(label+"-"+phase+".png")))
    tab=["Tab"] if mode=="keyboard" else []
    back=["Shift+Tab"] if mode=="keyboard" else []
    step("choose",tab+["p0"]+tab+["p1"],60,"p1")
    step("correct",["p1"]+back+["m1"],60,"m1")
    step("return",tab+tab+["clear"],0,"p0")
    return result


def main(directory):
    directory.mkdir(parents=True,exist_ok=True)
    report={}
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width,height in [(320,568),(390,800),(768,800),(1440,800)]:
            runs=[]
            for version in (13,14):
                data={}
                for mode in ("pointer","keyboard"):
                    page=browser.new_page(viewport=dict(width=width,height=height),offline=True)
                    data.update(journey(page,version,mode,directory,f"{width}-{version}"))
                    page.close()
                runs.append(data)
            assert not check_journeys(*runs)
            report[width]=runs
        browser.close()
    (directory/"journeys.json").write_text(json.dumps(report,indent=2))
    print("PASS F4.14 browser",len(report),"sizes")


if __name__=="__main__":
    main(Path(sys.argv[1]))
