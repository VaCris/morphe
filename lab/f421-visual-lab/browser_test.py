"""Matched synthetic UI lab, no remote requests. Screens/actions are real Playwright observations."""
import contextlib,json,sys,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]);OUT.mkdir(parents=True,exist_ok=True)
SECTORS={"puppet":("Fraunces","DMSans","Saludo"),"pottery":("Manrope","Manrope","Cuerpo"),"sundial":("Barlow","SpaceGrotesk","12:00")}
SIZES=[(320,700),(390,844),(600,960),(768,1024),(960,600),(1023,768),(1440,900)]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base="http://127.0.0.1:"+str(server.server_port)
results=[]
try:
 with sync_playwright() as p:
    browser=p.chromium.launch()
    for sector,(display,body,label) in SECTORS.items():
      for version in (20,21):
        for w,h in SIZES:
          measurements=None
          for mode in ("pointer","keyboard","touch"):
            ctx=browser.new_context(viewport={"width":w,"height":h},has_touch=mode=="touch",reduced_motion="reduce",device_scale_factor=1)
            page=ctx.new_page();errors=[];external=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.on("request",lambda req: external.append(req.url) if not req.url.startswith(base+"/") else None)
            page.goto(f"{base}/index.html?sector={sector}&version={version}")
            page.evaluate("document.fonts.ready")
            try:
                page.locator("h1").wait_for(timeout=5000)
            except Exception:
                print("VISIBILITY",sector,version,w,h,mode,page.evaluate("""()=>[...document.querySelectorAll('main,.canvas,.opening,h1,.visual,.work')].map(e=>[e.className,e.getBoundingClientRect().toJSON(),getComputedStyle(e).gridTemplateColumns,getComputedStyle(e).gridTemplateAreas])"""),errors,flush=True)
                page.screenshot(path=str(OUT/f"failure-{sector}-{version}-{w}-{mode}.png"),full_page=True)
                raise
            assert page.locator(".option[aria-pressed=true]").count()==1
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),(sector,version,w,"overflow")
            assert page.evaluate("document.fonts.check('16px '+getComputedStyle(document.querySelector('h1')).fontFamily.split(',')[0])")
            assert page.evaluate("document.fonts.check('16px '+getComputedStyle(document.querySelector('.intro')).fontFamily.split(',')[0])")
            if mode=="pointer":
                cdp=ctx.new_cdp_session(page);cdp.send("DOM.enable");cdp.send("CSS.enable");root=cdp.send("DOM.getDocument")["root"]["nodeId"]
                font_records={}
                for selector in ("h1",".intro",".option",".detail small"):
                    node=cdp.send("DOM.querySelector",{"nodeId":root,"selector":selector})["nodeId"]
                    font_records[selector]=cdp.send("CSS.getPlatformFontsForNode",{"nodeId":node})["fonts"]
                assert font_records["h1"] and any(x["isCustomFont"] and x["glyphCount"]>0 for x in font_records["h1"])
                assert font_records[".intro"] and any(x["isCustomFont"] and x["glyphCount"]>0 for x in font_records[".intro"])
                measurements=page.evaluate("""()=>{let p=document.querySelector('.photo'),r=p.getBoundingClientRect(),h=document.querySelector('h1').getBoundingClientRect(),w=document.querySelector('.work').getBoundingClientRect();return {photo:[r.width,r.height],headline:[h.x,h.y,h.width,h.height],work:[w.x,w.y,w.width,w.height],pageHeight:document.documentElement.scrollHeight,display:getComputedStyle(document.querySelector('h1')).fontFamily,body:getComputedStyle(document.querySelector('.intro')).fontFamily,background:getComputedStyle(document.querySelector('main')).backgroundColor,foreground:getComputedStyle(document.querySelector('main')).color,controlHeight:Math.min(...[...document.querySelectorAll('.option')].map(e=>e.getBoundingClientRect().height))}}""")
                assert abs(measurements["photo"][1]/measurements["photo"][0]-2)<0.02
                assert measurements["display"].startswith(display) and measurements["body"].startswith(body)
                assert measurements["controlHeight"]>=44
                measurements["platformFonts"]=font_records
                page.screenshot(path=str(OUT/f"{sector}-{version}-{w}x{h}-initial.png"),full_page=True,animations="disabled")
            def activate(selector):
                el=page.locator(selector)
                if mode=="pointer":el.click()
                elif mode=="touch":el.tap()
                else:
                    el.focus();assert el.evaluate("(e)=>e===document.activeElement")
                    el.press("Enter");assert el.evaluate("(e)=>e===document.activeElement")
            activate('[data-choice="1"]')
            assert page.locator('[data-choice="1"]').get_attribute("aria-pressed")=="true"
            assert page.locator(".option[aria-pressed=true]").count()==1
            assert page.locator("#detail-title").inner_text()
            if sector=="sundial":assert page.locator(".dial").get_attribute("data-position")=="1"
            activate("#save");assert label in page.locator("#status").inner_text()
            if mode=="pointer":page.screenshot(path=str(OUT/f"{sector}-{version}-{w}x{h}-selected.png"),full_page=True,animations="disabled")
            activate("#reset");assert page.locator('[data-choice="0"]').get_attribute("aria-pressed")=="true" and page.locator("#status").inner_text()==""
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),(sector,version,w,"changed overflow")
            assert not errors and not external,(errors,external)
            results.append(dict(sector=sector,version=version,viewport=[w,h],mode=mode,endpoints=3,ok=True,metrics=measurements if mode=="pointer" else None))
            ctx.close()
    browser.close()
finally:server.shutdown()
(OUT/"browser-results.json").write_text(json.dumps(results,indent=2)+"\n")
assert len(results)==126 and sum(r["endpoints"] for r in results)==378
print("PASS F4.21 visual lab: 42 views; 84 screenshots; 126 runs; 378 tested endpoints")
