"""Synthetic component contract test; not installed-model regeneration or full WCAG audit."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright

HTML="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box}body{margin:0;font:16px system-ui;background:var(--bg);color:var(--ink)}
main{max-width:34rem;margin:auto;padding:20px}h1{font:var(--title);margin:0 0 20px}
button,summary,input{font:inherit}summary,button{min-height:44px;padding:12px;border-radius:var(--radius);border:1px solid var(--ink);color:var(--ink);background:var(--surface);cursor:pointer}
summary{list-style:none}summary::after{content:"⌄";float:right}details[open] summary::after{content:"⌃"}
fieldset{padding:10px;margin:8px 0;border:1px solid var(--ink);border-radius:var(--radius);background:var(--surface)}
label{display:flex;align-items:center;min-height:44px;gap:12px;padding:8px;border-radius:var(--radius)}
label:has(input:checked){background:var(--accent);color:var(--chosen)}
label:has(input:disabled){opacity:.6}input{accent-color:var(--ink)}:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
button{width:100%}output{display:block;margin:14px 0}
body[data-theme="restaurant"]{--bg:#f8eee0;--ink:#482a31;--surface:#fff8ee;--accent:#733d44;--chosen:white;--radius:20px;--focus:#9c511e;--title:40px Georgia}
body[data-theme="operations"]{--bg:#101e28;--ink:#e0eef4;--surface:#243641;--accent:#8ad8cc;--chosen:#101e28;--radius:6px;--focus:#edbd79;--title:32px system-ui}
</style>
<body data-theme="THEME"><main><h1>TITLE</h1><form><details id="chooser"><summary id="trigger">Choose an option</summary><fieldset><legend>LABEL</legend><label><input type="radio" name="selection" value="A" required>ONE</label><label><input type="radio" name="selection" value="B" disabled>TWO</label><label><input type="radio" name="selection" value="C">THREE</label><button type="button" id="apply">Apply selection</button></fieldset></details><output id="current" aria-live="polite">No selection</output><button type="submit">Confirm</button><output id="result" role="status"></output></form></main>
<script>
const chooser=document.querySelector('#chooser'),trigger=document.querySelector('#trigger'),form=document.querySelector('form'),current=document.querySelector('#current'),result=document.querySelector('#result'),items=[...document.querySelectorAll('input')];let committed='';
function restore(){items.forEach(r=>r.checked=r.value===committed)}
function close(){chooser.open=false;trigger.focus()}
document.querySelector('#apply').onclick=()=>{const r=items.find(x=>x.checked);if(!r)return;committed=r.value;current.textContent=r.parentElement.textContent.trim();result.textContent='';close()};
chooser.addEventListener('keydown',e=>{if(e.key==='Escape'&&chooser.open){e.preventDefault();restore();close()}});
trigger.addEventListener('click',()=>restore());
form.onsubmit=e=>{e.preventDefault();if(!committed){chooser.open=true;items[0].focus();return}result.textContent='Confirmed: '+committed};
</script></body></html>"""
def run(output):
    output=Path(output);output.mkdir(parents=True,exist_ok=False);rows=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for theme,title,label,one,two,three in [
            ("restaurant","Reserve a table","Available days","Dec 24","Dec 25 — unavailable","Dec 26"),
            ("operations","Service health","Telemetry range","1 hour","12 hours — unavailable","24 hours")]:
            html=HTML.replace("THEME",theme).replace("TITLE",title).replace("LABEL",label).replace("ONE",one).replace("TWO",two).replace("THREE",three)
            for width in (320,390,768,1440):
                page=browser.new_page(viewport={"width":width,"height":800});page.set_default_timeout(5000);page.set_content(html)
                assert page.locator("body").evaluate("(e) => e.scrollWidth <= innerWidth")
                page.locator("#trigger").press("Enter");assert page.locator("#chooser").evaluate("(e)=>e.open")
                assert page.get_by_role("radio").count()==3
                first=page.locator("input[value=A]");last=page.locator("input[value=C]")
                assert page.locator("input[value=B]").is_disabled()
                assert first.locator("..").inner_text().strip()==one
                assert last.locator("..").inner_text().strip()==three
                first.focus();first.press("Space");assert first.is_checked()
                first.press("ArrowRight");assert last.is_checked()
                page.screenshot(path=output/f"{theme}-{width}-open.png")
                page.locator("#apply").click()
                assert not page.locator("#chooser").evaluate("(e)=>e.open")
                assert page.locator("#trigger").evaluate("(e)=>e===document.activeElement")
                assert page.locator("#current").inner_text()==three
                page.locator("#trigger").press("Enter");assert page.locator("#chooser").evaluate("(e)=>e.open")
                first.focus();first.press("Space");assert first.is_checked();first.press("Escape")
                assert not page.locator("#chooser").evaluate("(e)=>e.open") and last.is_checked()
                assert page.locator("#trigger").evaluate("(e)=>e===document.activeElement")
                page.locator("button[type=submit]").click()
                assert page.locator("#result").inner_text()=="Confirmed: C"
                page.screenshot(path=output/f"{theme}-{width}-closed.png")
                rows.append(dict(theme=theme,width=width,passed=True));page.close()
        browser.close()
    (output/"results.json").write_text(json.dumps(dict(method="synthetic native disclosure plus radio controls; not full calendar",rows=rows),indent=2)+"\n")
    print("PASS",len(rows),"responsive component trials")
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--output",required=True);args=parser.parse_args();run(args.output)
