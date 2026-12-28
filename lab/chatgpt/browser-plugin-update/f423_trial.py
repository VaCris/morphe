"""Matched lab: real browser observations; no external requests."""
import json,sys,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright
from editorial_balance import layout_audit
ROOT=Path(__file__).resolve().with_name("f423-fixtures")
OUT=Path(sys.argv[1]);OUT.mkdir(parents=True,exist_ok=True)
SECTORS={"riso":("Oswald","Work","Verde + mostaza","Azul + coral"),"light":("Cormorant","Lora","Casa del guardián","Paseo costero"),"tools":("Plex","Plex","Taladro manual","Serrucho manual")}
VIEWS=[(320,700),(390,844),(600,960),(768,1024),(960,600),(1023,768),(1440,900)]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}"
rows=[];enlargement=[]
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
       if sector=="riso":
        return page.locator("#preview").evaluate("(e)=>[e.dataset.selection,getComputedStyle(e.querySelector('.ink-a')).borderTopColor,getComputedStyle(e.querySelector('.ink-b')).backgroundColor,e.getAttribute('aria-label')]")
       if sector=="light":
        return page.locator(".coast img").evaluate("(e)=>[e.currentSrc,e.alt,e.complete,e.naturalWidth]")
       return page.locator(".media").count()
      a=asset_state()
      if sector=="light":assert a[2] and a[3]>0
      if sector=="tools":assert a==0
      metrics=None;focus_samples=[]
      if mode=="pointer":
       s=c.new_cdp_session(page);s.send("DOM.enable");s.send("CSS.enable");root=s.send("DOM.getDocument")["root"]["nodeId"]
       fonts={}
       for selector in ("h1",".intro",".option",".condition"):
        n=s.send("DOM.querySelector",{"nodeId":root,"selector":selector})["nodeId"]
        fonts[selector]=s.send("CSS.getPlatformFontsForNode",{"nodeId":n})["fonts"]
        assert any(f["isCustomFont"] and f["glyphCount"]>0 for f in fonts[selector]),(sector,selector,fonts)
       metrics=page.evaluate("""()=>{const r=s=>{const e=document.querySelector(s);if(!e)return null;const q=e.getBoundingClientRect();return [q.x,q.y,q.width,q.height]};return {heading:r('h1'),choice:r('.option'),work:r('.work'),media:r('.poster')||r('.coast img'),height:document.documentElement.scrollHeight,display:getComputedStyle(document.querySelector('h1')).fontFamily,body:getComputedStyle(document.querySelector('.intro')).fontFamily,minTarget:Math.min(...[...document.querySelectorAll('.option,.actions button')].map(e=>e.getBoundingClientRect().height))}}""")
       assert metrics["display"].startswith(display) and metrics["body"].startswith(body)
       assert metrics["minTarget"]>=44
       metrics["fonts"]=fonts
       role={"riso":"linked","light":"essential","tools":"none"}[sector]
       # Geometry gate only: focal review is independently required from screenshots.
       metrics["visibility"]=layout_audit([w,h],metrics["choice"],metrics["media"],role,{"control_min":1,"media_min":.6,"max_gap_px":140},None)
       if version==23 and w in (320,390):
        assert set(metrics["visibility"]["gaps"]) <= {"unreviewed-focal-subject"}, (sector,w,metrics["visibility"],metrics)
       page.screenshot(path=str(OUT/f"{sector}-{version}-{w}x{h}-initial.png"),full_page=True,animations="disabled")
      def action(selector):
       x=page.locator(selector)
       if mode=="pointer":x.click()
       elif mode=="touch":x.tap()
       else:
        radio=x.locator("input[type=radio]")
        target=radio if radio.count() else x
        target.focus();assert target.evaluate("(e)=>e===document.activeElement")
        page.evaluate("new Promise(resolve=>requestAnimationFrame(()=>resolve()))")
        focus=x.evaluate("""(e)=>{const r=e.getBoundingClientRect();const top=Math.max(r.top,0),bottom=Math.min(r.bottom,innerHeight),left=Math.max(r.left,0),right=Math.min(r.right,innerWidth);const hit=bottom>top&&right>left?document.elementFromPoint((left+right)/2,(top+bottom)/2):null;return {fraction:Math.max(0,bottom-top)*Math.max(0,right-left)/(r.width*r.height),notObscured:!!hit&&e.contains(hit)}}""")
        assert focus["notObscured"] and focus["fraction"]>0,(sector,version,w,h,selector,focus)
        if version==23:assert focus["fraction"]>=.999,(sector,version,w,h,selector,focus)
        focus_samples.append({"selector":selector,**focus})
        assert x.evaluate("(e)=>getComputedStyle(e).outlineStyle!=='none'"),(sector,version,w,h,selector)
        target.press("Space" if radio.count() else "Enter")
      action('[data-choice="1"]')
      assert page.locator("#detail-title").inner_text()==selected
      if sector=="tools" and version==23:
       assert page.locator('input[name=inventory]:checked').count()==1 and page.locator('[data-choice="1"] input').is_checked()
      else:assert page.locator('.option[aria-pressed=true]').count()==1 and page.locator('[data-choice="1"]').get_attribute("aria-pressed")=="true"
      changed=asset_state()
      if sector=="riso":assert changed[0]=="1" and changed[1]!=a[1] and changed[2]!=a[2] and selected in changed[3]
      else:assert changed==a
      action("#save");assert selected in page.locator("#status").inner_text()
      if mode=="pointer" and version==23 and w in (320,390) and sector=="riso":
       # Verify simultaneous meaningful proof and control before auto-scroll from action.
       page.evaluate("window.scrollTo(0,0)")
       assert page.locator("#preview").evaluate("(e)=>{let r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight}")
      if mode=="pointer":page.screenshot(path=str(OUT/f"{sector}-{version}-{w}x{h}-selected.png"),full_page=True,animations="disabled")
      action("#reset");assert page.locator("#detail-title").inner_text()==initial and page.locator("#status").inner_text()=="" and asset_state()==a
      if sector=="tools":
       action('[data-choice="2"]');assert page.locator("#save").is_disabled() and "0 disponibles" in page.locator("#condition").inner_text()
       action("#reset");assert page.locator("#save").is_enabled()
      assert page.evaluate("document.documentElement.scrollWidth<=innerWidth") and not errors and not external,(sector,version,w,mode,errors,external)
      rows.append(dict(sector=sector,version=version,viewport=[w,h],mode=mode,ok=True,steps=3,media_role={"riso":"linked","light":"context","tools":"none"}[sector],media_restored=True,unavailable_blocked=sector=="tools",focus=focus_samples,metrics=metrics))
      c.close()
  # Separate root-text-size stress, not a claim of browser zoom or WCAG certification.
  for sector in SECTORS:
   for w,h in [(320,700),(390,844),(768,1024)]:
    c=b.new_context(viewport={"width":w,"height":h},reduced_motion="reduce")
    page=c.new_page();page.goto(f"{base}/index.html?sector={sector}&version=23");page.evaluate("document.fonts.ready")
    page.evaluate("document.documentElement.style.fontSize='200%'")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(sector,w,"text stress")
    page.locator('[data-choice="1"]').click()
    assert page.locator("#detail-title").inner_text()==SECTORS[sector][2]
    page.locator("#save").click();assert SECTORS[sector][2] in page.locator("#status").inner_text()
    page.locator("#reset").click();assert page.locator("#detail-title").inner_text()==SECTORS[sector][3]
    enlargement.append({"sector":sector,"viewport":[w,h],"root_font_size":"200%","ok":True})
    c.close()
  b.close()
finally:server.shutdown()
assert len(rows)==126
# Matched numeric comparisons, not independent model behavior.
for sector in SECTORS:
 for w in (320,390):
  old,new=[next(r for r in rows if r["sector"]==sector and r["viewport"][0]==w and r["mode"]=="pointer" and r["version"]==v) for v in (22,23)]
  assert new["metrics"]["visibility"]["control_visible"]==1
  if sector=="light":assert new["metrics"]["visibility"]["media_visible"]>old["metrics"]["visibility"]["media_visible"]
  if sector=="riso":assert new["metrics"]["choice"][1]<old["metrics"]["choice"][1]
(OUT/"text-enlargement.json").write_text(json.dumps(enlargement,indent=2)+"\n")
(OUT/"browser-results.json").write_text(json.dumps(rows,indent=2)+"\n")
print("PASS F4.23 visual laboratory",len(rows),"journeys",sum(r["steps"] for r in rows),"endpoints; 42 unavailable-path checks; 84 screenshots")
