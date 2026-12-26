"""Matched lab: real browser observations; no external requests."""
import json,sys,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright
from task_media_proximity import geometry_audit
ROOT=Path(__file__).resolve().with_name("f424-fixtures")
OUT=Path(sys.argv[1]);OUT.mkdir(parents=True,exist_ok=True)
SECTORS={"acoustic":("Space","DM","Listón de madera","Fieltro mineral"),"aquarium":("Fraunces","DM","12:30 · Visita guiada","10:00 · Recorrido libre"),"municipal":("Barlow","Manrope","Mié 13 · por la tarde","Lun 11 · por la mañana")}
VIEWS=[(320,700),(390,844),(600,960),(768,1024),(960,600),(1023,768),(1440,900)]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}"
rows=[]; enlargement=[]; sequential=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for sector,(display,body,selected,initial) in SECTORS.items():
   for version in (23,24):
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
      metrics=None;states={};focus=[]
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
      def observe(state):
       # Reset to top for matched initial-view state comparison; do not change actual selection.
       page.evaluate("window.scrollTo(0,0)")
       r=page.evaluate("""()=>{const r=e=>{if(!e)return null;let q=e.getBoundingClientRect();return [q.x,q.y,q.width,q.height]};let image=document.querySelector('.ocean img'), media=document.querySelector('.media'), focal=document.querySelector('.wall')||image;let f=r(focal);if(image&&getComputedStyle(image).objectFit==='contain'){let k=Math.min(f[2]/image.naturalWidth,f[3]/image.naturalHeight),w=image.naturalWidth*k,h=image.naturalHeight*k;f=[f[0]+(f[2]-w)/2,f[1]+(f[3]-h)/2,w,h]}return {control:r(document.querySelector('.option[aria-pressed=true]')),media:r(media),focal:f,focal_reviewed:false}}""")
       if sector=="acoustic":
        # Meaningful object is the row of panels; exclude floor and caption but retain entire surface.
        r["focal"]=page.locator(".wall").evaluate("(e)=>{const a=e.firstElementChild.getBoundingClientRect(),b=e.lastElementChild.getBoundingClientRect();return [a.x,a.y,b.right-a.x,a.height]}")
       states[state]=r
      if mode=="pointer":observe("initial")
      def action(selector):
       x=page.locator(selector)
       if mode=="pointer":x.click()
       elif mode=="touch":x.tap()
       else:
        x.focus();x.evaluate("(e)=>e.scrollIntoView({block:'center',inline:'nearest'})")
        assert x.evaluate("(e)=>e===document.activeElement")
        f=x.evaluate("""(e)=>{let q=e.getBoundingClientRect(),t=Math.max(q.top,0),b=Math.min(q.bottom,innerHeight),l=Math.max(q.left,0),r=Math.min(q.right,innerWidth),hit=b>t&&r>l?document.elementFromPoint((l+r)/2,(t+b)/2):null;return {fraction:Math.max(0,b-t)*Math.max(0,r-l)/(q.width*q.height),unobscured:!!hit&&e.contains(hit),outline:getComputedStyle(e).outlineStyle!=='none'}}""")
        assert f["fraction"]>=.999 and f["unobscured"] and f["outline"],(sector,version,w,h,selector,f)
        focus.append(dict(selector=selector,**f));x.press("Enter")
      action('[data-choice="1"]')
      assert page.locator("#detail-title").inner_text()==selected
      assert page.locator('.option[aria-pressed=true]').count()==1 and page.locator('[data-choice="1"]').get_attribute("aria-pressed")=="true"
      if mode=="pointer":observe("selected")
      changed=asset_state()
      if sector=="acoustic":assert changed[0]=="1" and changed[1]!=a[1] and selected in changed[3]
      else:assert changed==a
      action("#save");assert selected in page.locator("#status").inner_text()
      if mode=="pointer":page.screenshot(path=str(OUT/f"{sector}-{version}-{w}x{h}-selected.png"),full_page=True,animations="disabled")
      action("#reset");assert page.locator("#detail-title").inner_text()==initial and page.locator("#status").inner_text()=="" and asset_state()==a
      if mode=="pointer":
       observe("restored")
       role={"acoustic":"linked","aquarium":"essential","municipal":"none"}[sector]
       budgets={"control_min":1,"media_min":.6,"max_gap_px":100,"focal_area_min":10000 if sector=="acoustic" else 25000}
       # Separate media/container and content-focused geometry, retain all gaps; do not assert aesthetic review.
       metrics["state_geometry"]=geometry_audit([w,h],states,role,budgets)
       metrics["states"]=states
       # Initial, selected, restored comparison: at narrow/short views task scrolling is valid; record rather than conceal.
       if version==24 and sector=="acoustic":
        for state, observation in metrics["state_geometry"]["states"].items():
         assert "control-media-distance" not in observation["gaps"] and "control-focal-distance" not in observation["gaps"],(w,h,state,metrics)
      if sector=="municipal":
       action('[data-choice="2"]');assert page.locator("#save").is_disabled() and "0 disponibles" in page.locator("#condition").inner_text()
       action("#reset");assert page.locator("#save").is_enabled()
      assert page.evaluate("document.documentElement.scrollWidth<=innerWidth") and not errors and not external,(sector,version,w,mode,errors,external)
      rows.append(dict(sector=sector,version=version,viewport=[w,h],mode=mode,ok=True,steps=3,media_role={"acoustic":"linked","aquarium":"essential","municipal":"none"}[sector],media_restored=True,unavailable_blocked=sector=="municipal",metrics=metrics,focus=focus))
      c.close()
  # Real sequential navigation, reverse navigation and 200% root-text stress (not browser zoom).
  for sector,(_,_,selected,initial) in SECTORS.items():
   for w,h in VIEWS:
    for size in (100,200):
     c=b.new_context(viewport={"width":w,"height":h},reduced_motion="reduce")
     page=c.new_page();page.goto(f"{base}/index.html?sector={sector}&version=24");page.evaluate("document.fonts.ready")
     if size==200:page.evaluate("document.documentElement.style.fontSize='200%'")
     assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(sector,w,size)
     observed=[]
     for _ in range(12):
      page.keyboard.press("Tab")
      item=page.evaluate("""()=>{let e=document.activeElement,q=e.getBoundingClientRect(),y=Math.min(q.bottom,innerHeight),x=Math.min(q.right,innerWidth),t=Math.max(q.top,0),l=Math.max(q.left,0),hit=y>t&&x>l?document.elementFromPoint((l+x)/2,(t+y)/2):null;return {id:e.id,choice:e.dataset.choice||null,tag:e.tagName,visible:y>t&&x>l,unobscured:!!hit&&e.contains(hit),outline:getComputedStyle(e).outlineStyle!=='none'}}""")
      observed.append(item)
      if item["choice"]=="1":
       assert item["visible"] and item["unobscured"] and item["outline"]
       page.keyboard.press("Enter");assert page.locator("#detail-title").inner_text()==selected
      if item["id"]=="save":
       assert item["visible"] and item["unobscured"] and item["outline"]
       page.keyboard.press("Enter");assert selected in page.locator("#status").inner_text()
      if item["id"]=="reset":
       page.keyboard.press("Enter");assert page.locator("#detail-title").inner_text()==initial
       page.keyboard.press("Shift+Tab");assert page.locator("#save").evaluate("(e)=>e===document.activeElement")
       break
     assert any(x["id"]=="reset" for x in observed),(sector,w,size,observed)
     assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(sector,w,size)
     sequential.append(dict(sector=sector,viewport=[w,h],root_font_percent=size,observed=observed,ok=True))
     c.close()
  b.close()
finally:server.shutdown()
assert len(rows)==126
(OUT/"browser-results.json").write_text(json.dumps(rows,indent=2)+"\n")
(OUT/"sequential-focus-and-text.json").write_text(json.dumps(sequential,indent=2)+"\n")
assert len(sequential)==42
print("PASS F4.24 visual laboratory",len(rows),"journeys",sum(r["steps"] for r in rows),"endpoints; 42 unavailable-path checks; 84 screenshots")
