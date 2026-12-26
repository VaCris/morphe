"""Matched lab: real browser observations; no external requests."""
import json,sys,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]);OUT.mkdir(parents=True,exist_ok=True)
SECTORS={"acoustic":("Space","DM","Listón de madera","Fieltro mineral"),"aquarium":("Fraunces","DM","12:30 · Visita guiada","10:00 · Recorrido libre"),"municipal":("Barlow","Manrope","Mié 13 · por la tarde","Lun 11 · por la mañana")}
VIEWS=[(320,700),(390,844),(600,960),(768,1024),(960,600),(1023,768),(1440,900)]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}"
rows=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for sector,(display,body,selected,initial) in SECTORS.items():
   for version in (22,23):
    for w,h in VIEWS:
     for mode in ("pointer","keyboard","touch"):
      c=b.new_context(viewport={"width":w,"height":h},has_touch=mode=="touch",reduced_motion="reduce",device_scale_factor=1)
      page=c.new_page();errors=[];external=[]
      page.on("pageerror",lambda e:errors.append(str(e)));page.on("request",lambda req:external.append(req.url) if not req.url.startswith(base+"/") else None)
      page.goto(f"{base}/index.html?sector={sector}&version={version}");page.evaluate("document.fonts.ready")
      assert page.locator("h1").is_visible()
      assert page.locator("#detail-title").inner_text()==initial
      assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(sector,version,w,h,mode)
      def asset_state():
       if sector=="acoustic":
        return page.locator("#preview").evaluate("(e)=>[e.dataset.selection,getComputedStyle(e.querySelector('.panel')).backgroundImage,getComputedStyle(e.querySelector('.panel')).backgroundColor,e.getAttribute('aria-label')]")
       if sector=="aquarium":
        return page.locator(".ocean img").evaluate("(e)=>[e.currentSrc,e.alt,e.complete,e.naturalWidth]")
       return page.locator(".media").count()
      a=asset_state()
      if sector=="aquarium":assert a[2] and a[3]>0
      if sector=="municipal":assert a==0
      metrics=None
      if mode=="pointer":
       s=c.new_cdp_session(page);s.send("DOM.enable");s.send("CSS.enable");root=s.send("DOM.getDocument")["root"]["nodeId"]
       fonts={}
       for selector in ("h1",".intro",".option",".condition"):
        n=s.send("DOM.querySelector",{"nodeId":root,"selector":selector})["nodeId"]
        fonts[selector]=s.send("CSS.getPlatformFontsForNode",{"nodeId":n})["fonts"]
        assert any(f["isCustomFont"] and f["glyphCount"]>0 for f in fonts[selector]),(sector,selector,fonts)
       metrics=page.evaluate("""()=>{const r=s=>{const e=document.querySelector(s);if(!e)return null;const q=e.getBoundingClientRect();return [q.x,q.y,q.width,q.height]};return {heading:r('h1'),choice:r('.option'),work:r('.work'),media:r('.media'),height:document.documentElement.scrollHeight,display:getComputedStyle(document.querySelector('h1')).fontFamily,body:getComputedStyle(document.querySelector('.intro')).fontFamily,minTarget:Math.min(...[...document.querySelectorAll('.option,.actions button')].map(e=>e.getBoundingClientRect().height))}}""")
       assert metrics["display"].startswith(display) and metrics["body"].startswith(body)
       assert metrics["minTarget"]>=44
       metrics["fonts"]=fonts
       page.screenshot(path=str(OUT/f"{sector}-{version}-{w}x{h}-initial.png"),full_page=True,animations="disabled")
       metrics["firstControlVisible"]=page.locator(".option").first.evaluate("(e)=>{const r=e.getBoundingClientRect();return Math.max(0,Math.min(r.bottom,innerHeight)-Math.max(r.top,0))/r.height}")
       if metrics["media"]:metrics["mediaVisible"]=page.locator(".media").evaluate("(e)=>{const r=e.getBoundingClientRect();return Math.max(0,Math.min(r.bottom,innerHeight)-Math.max(r.top,0))/r.height}")
      def action(selector):
       x=page.locator(selector)
       if mode=="pointer":x.click()
       elif mode=="touch":x.tap()
       else:x.focus();assert x.evaluate("(e)=>e===document.activeElement");x.press("Enter")
      action('[data-choice="1"]')
      assert page.locator("#detail-title").inner_text()==selected
      assert page.locator('.option[aria-pressed=true]').count()==1 and page.locator('[data-choice="1"]').get_attribute("aria-pressed")=="true"
      changed=asset_state()
      if sector=="acoustic":assert changed[0]=="1" and changed[1]!=a[1] and selected in changed[3]
      else:assert changed==a
      action("#save");assert selected in page.locator("#status").inner_text()
      if mode=="pointer":page.screenshot(path=str(OUT/f"{sector}-{version}-{w}x{h}-selected.png"),full_page=True,animations="disabled")
      action("#reset");assert page.locator("#detail-title").inner_text()==initial and page.locator("#status").inner_text()=="" and asset_state()==a
      if sector=="municipal":
       action('[data-choice="2"]');assert page.locator("#save").is_disabled() and "0 disponibles" in page.locator("#condition").inner_text()
       action("#reset");assert page.locator("#save").is_enabled()
      assert page.evaluate("document.documentElement.scrollWidth<=innerWidth") and not errors and not external,(sector,version,w,mode,errors,external)
      rows.append(dict(sector=sector,version=version,viewport=[w,h],mode=mode,ok=True,steps=3,media_role={"acoustic":"linked","aquarium":"essential","municipal":"none"}[sector],media_restored=True,unavailable_blocked=sector=="municipal",metrics=metrics))
      c.close()
  b.close()
finally:server.shutdown()
assert len(rows)==126
(OUT/"browser-results.json").write_text(json.dumps(rows,indent=2)+"\n")
print("PASS F4.23 visual laboratory",len(rows),"journeys",sum(r["steps"] for r in rows),"endpoints; 42 unavailable-path checks; 84 screenshots")
