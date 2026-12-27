import json,sys,threading,math,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent/'site';out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)));threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'
widths=[(320,700),(390,844),(600,960),(768,1024),(960,600),(1023,768),(1440,900)]
def snapshot(p):
 return p.evaluate("""()=>{const R=s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};const im=document.querySelector('img');return {scroll:scrollY,overflow:document.documentElement.scrollWidth>innerWidth,focal:R('#focal'),selected:document.querySelector('[aria-pressed=true]').dataset.choice,detail:document.querySelector('#detail').textContent,status:document.querySelector('#status').textContent,note:document.querySelector('#note')?.value??null,error:document.querySelector('#error')?.textContent??null,invalid:document.querySelector('#note')?.getAttribute('aria-invalid')??null,described:document.querySelector('#note')?.getAttribute('aria-describedby')??null,band:document.querySelector('.band.active')?.dataset.band??null,transmission:document.querySelector('#offset')?.textContent??null,offset:document.querySelector('canvas')?.dataset.offset??null,canvas:document.querySelector('canvas')?.toDataURL()??null,img:im?[im.naturalWidth,im.naturalHeight]:null,position:im?getComputedStyle(im).objectPosition:null,save:R('#save'),choice:R('[aria-pressed=true]'),selector:R('.choices'),result:R('#detail')}}""")
def observe(p,s,step,keyboard=False):
 return p.locator(s).evaluate("""(e,a)=>{const r=e.getBoundingClientRect(),l=Math.max(0,r.left),t=Math.max(0,r.top),rr=Math.min(innerWidth,r.right),b=Math.min(innerHeight,r.bottom);const pts=[[.5,.5],[.2,.2],[.8,.2],[.2,.8],[.8,.8]],hits=pts.map(([x,y])=>{const hit=document.elementFromPoint(l+x*(rr-l),t+y*(b-t));return !!hit&&e.contains(hit)});return {step:a[0],scroll:scrollY,rect:[r.x,r.y,r.width,r.height],fraction:Math.max(0,rr-l)*Math.max(0,b-t)/(r.width*r.height||1),hits,focus:!a[1]||(e===document.activeElement&&getComputedStyle(e).outlineStyle!=='none'),unobscured:hits.every(Boolean)}}""",[step,keyboard])
def act(p,s,mode):
 e=p.locator(s)
 if mode=='keyboard':e.focus();e.press('Space')
 elif mode=='touch':e.tap()
 else:e.click()
def read(p,s,n):
 p.locator(s).scroll_into_view_if_needed();return observe(p,s,n)
def actual_fonts(p):
 c=p.context.new_cdp_session(p);c.send('DOM.enable');c.send('CSS.enable');rootid=c.send('DOM.getDocument')['root']['nodeId'];r={}
 for s in ['h1','.lede','.choice-main','.choice-detail','#detail']:
  id=c.send('DOM.querySelector',{'nodeId':rootid,'selector':s})['nodeId'];r[s]=c.send('CSS.getPlatformFontsForNode',{'nodeId':id})['fonts']
 c.detach();return r
def slim(x):return {k:v for k,v in x.items() if k!='canvas'}
def journey(p,sector,v,w,h,mode):
 errors=[];external=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if not r.url.startswith(url) else None)
 p.goto(url+f'?sector={sector}&version={v}');p.evaluate('document.fonts.ready')
 start=snapshot(p);assert not start['overflow']
 if sector=='dock':assert start['img']==[1536,1024]
 if sector=='optic':assert abs(start['focal'][2]/start['focal'][3]-1)<.02 and start['transmission']=='100%'
 if mode=='pointer':p.screenshot(path=str(out/f'{sector}-{v}-{w}-initial.png'),animations='disabled')
 row=dict(sector=sector,version=v,viewport=[w,h],mode=mode,initial=slim(start),paths=[],fonts=actual_fonts(p) if mode=='pointer' else None)
 for i in [1,2]:
  k=mode=='keyboard';begin=snapshot(p)['scroll'];steps=[];s=f'[data-choice="{i}"]';act(p,s,mode);steps.append(observe(p,s,'choice',k));selected=snapshot(p);assert selected['selected']==str(i) and selected['detail']!=start['detail']
  if sector=='optic':
   assert selected['offset']==['0','45','90'][i] and selected['transmission']==['100%','50%','0%'][i] and selected['canvas']!=start['canvas'];steps.append(read(p,'#offset','visual-result'))
  steps.append(read(p,'#detail','detail'))
  if sector=='core':
   assert selected['band']==str(i)
   # Record actual pre-trigger start, then focused input / feedback and correction.
   p.locator('#save').scroll_into_view_if_needed();steps.append(observe(p,'#save','error-trigger'))
   act(p,'#save',mode);p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');err=snapshot(p);assert 'Escribe una observación' in (err['status']+err['error']);assert p.locator('#note').evaluate('(e)=>e===document.activeElement')
   if v>=26:assert err['invalid']=='true' and err['described']=='error'
   steps.append(observe(p,'#note','error-focus',k));steps.append(read(p,'#error','error-feedback'))
   if mode=='pointer' and i==1:p.screenshot(path=str(out/f'{sector}-{v}-{w}-error.png'),animations='disabled')
   note=p.locator('#note');note.fill('Laminación fina y textura homogénea.');steps.append(observe(p,'#note','correction',k))
   assert not snapshot(p)['invalid'] and not snapshot(p)['error']
  act(p,'#save',mode);steps.append(observe(p,'#save','confirm',k));confirmed=snapshot(p);assert confirmed['status'].startswith('Guardado localmente:') and confirmed['selected']==str(i)
  if sector=='core':assert 'Laminación fina y textura homogénea.' in confirmed['status']
  steps.append(read(p,'#status','feedback'))
  if mode=='pointer':p.screenshot(path=str(out/f'{sector}-{v}-{w}-choice{i}.png'),animations='disabled')
  act(p,'#reset',mode);steps.append(observe(p,'#reset','restore',k));restored=snapshot(p);assert restored['selected']=='0' and restored['detail']==start['detail'] and restored['canvas']==start['canvas']
  if sector=='core':assert restored['band']=='0' and restored['note']=='' and not restored['invalid'] and not restored['error']
  assert not any(x['overflow'] for x in [selected,confirmed,restored])
  distance=sum(abs(a['scroll']-b['scroll']) for a,b in zip([{'scroll':begin}]+steps,steps))
  visible=all(s['fraction']>=.98 and s['unobscured'] and s['focus'] for s in steps)
  row['paths'].append(dict(choice=i,path_start=begin,steps=steps,travel=distance,visible=visible,selected=slim(selected),confirmed=slim(confirmed),restored=slim(restored)))
 assert p.locator('[data-choice="3"]').is_disabled();p.locator('[data-choice="3"]').evaluate('(e)=>e.click()');assert snapshot(p)['selected']=='0'
 assert not errors and not external,(errors,external)
 return row
def stress(p,s,v,w,h,percent,long):
 p.goto(url+f'?sector={s}&version={v}');p.evaluate(f'document.documentElement.style.fontSize="{percent}%"')
 if long:p.evaluate("""()=>{document.querySelectorAll('.choice-detail').forEach((e,i)=>e.textContent=['Polarisationsfilterorientierung','Gesteinsprobenbeschreibung','HistorischeTrockendockbesichtigung','Nicht verfügbar'][i]);document.querySelector('#save').textContent='Auswahlkonfiguration speichern';document.querySelector('#reset').textContent='Ursprüngliche Auswahl wiederherstellen'}""")
 p.evaluate('document.fonts.ready');obs=[];expected_order=p.locator('a[href],button:not([disabled]),textarea').evaluate_all("es=>es.map(e=>[e.tagName,e.id,e.dataset.choice??null,e.getAttribute('href')])");expected=len(expected_order)
 for i in range(expected*2-1):
  direction='Tab' if i<expected else 'Shift+Tab';p.keyboard.press(direction);p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');r=p.evaluate("""()=>{let e=document.activeElement;let r=e.getBoundingClientRect();let x=Math.max(0,r.left),y=Math.max(0,r.top),rr=Math.min(innerWidth,r.right),b=Math.min(innerHeight,r.bottom);let pts=[[.5,.5],[.2,.2],[.8,.2],[.2,.8],[.8,.8]];return {tag:e.tagName,id:e.id,choice:e.dataset.choice??null,href:e.getAttribute('href'),text:e.textContent.slice(0,60),fraction:Math.max(0,rr-x)*Math.max(0,b-y)/(r.width*r.height||1),hits:pts.map(([a,c])=>e.contains(document.elementFromPoint(x+a*(rr-x),y+c*(b-y)))),outline:getComputedStyle(e).outlineStyle!=='none',overflow:document.documentElement.scrollWidth>innerWidth}}""");r['direction']=direction;obs.append(r)
 # large controls beyond viewport are reported rather than hidden
 identity=lambda r:(r['tag'],r['id'],r['choice'],r['href']);ordered=[identity(r) for r in obs[:expected]]==[tuple(x) for x in expected_order] and [identity(r) for r in obs[:expected-1]]==[identity(r) for r in reversed(obs[expected:])];ok=ordered and all(r['fraction']>=.98 and all(r['hits']) and r['outline'] and not r['overflow'] for r in obs)
 return dict(sector=s,version=v,viewport=[w,h],percent=percent,long=long,observations=obs,expected_order=expected_order,focus_audit=p.evaluate('window.focusAudit'),ordered=ordered,ok=ok)
rows=[];stressrows=[];fail=[];special=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch()
 for s in ['optic','dock','core']:
  for v in [26,27]:
   for w,h in widths:
    for mode in ['pointer','keyboard','touch']:
     c=browser.new_context(viewport={'width':w,'height':h},has_touch=mode=='touch',is_mobile=False)
     try:rows.append(journey(c.new_page(),s,v,w,h,mode))
     except Exception as e:fail.append(dict(sector=s,version=v,viewport=[w,h],mode=mode,error=str(e)))
     finally:c.close()
    for percent in [100,200]:
     for long in [False,True]:
      c=browser.new_context(viewport={'width':w,'height':h})
      try:stressrows.append(stress(c.new_page(),s,v,w,h,percent,long))
      except Exception as e:fail.append(dict(sector=s,version=v,viewport=[w,h],percent=percent,long=long,error=str(e)))
      finally:c.close()
 for w,h in widths:
  c=browser.new_context(viewport={'width':w,'height':h})
  try:
   p=c.new_page();p.goto(url+'?sector=core&version=27')
   p.evaluate("()=>{let e=document.querySelector('#note');e.scrollIntoView({block:'center'});e.focus({preventScroll:true});e.setSelectionRange(0,0)}")
   p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
   visible=p.evaluate('window.focusAudit.at(-1)')
   p.evaluate("()=>{let e=document.querySelector('#note');e.blur();e.focus({preventScroll:true});document.querySelector('#reset').focus({preventScroll:true})}")
   p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
   stale=p.evaluate('window.focusAudit.at(-1)')
   p.evaluate("()=>{let e=document.querySelector('#note');e.style.height='120vh';e.focus({preventScroll:true})}")
   p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
   oversized=p.evaluate('window.focusAudit.at(-1)')
   special.append(dict(viewport=[w,h],visible=visible,stale=stale,oversized=oversized,met=visible['decision']=='none' and visible['scroll']==visible['afterScroll'] and visible['active'] and visible['unchangedValue'] and visible['unchangedSelection'] and stale['decision']=='stale' and oversized['decision']=='oversized' and oversized['scroll']==oversized['afterScroll']))
  except Exception as e:fail.append(dict(viewport=[w,h],special=str(e)))
  finally:c.close()
 browser.close()
crop=[];foot=[];prox=[]
for w,h in widths:
 a=next((r for r in rows if r['sector']=='optic' and r['version']==26 and r['viewport']==[w,h] and r['mode']=='pointer'),None);b=next((r for r in rows if r['sector']=='optic' and r['version']==27 and r['viewport']==[w,h] and r['mode']=='pointer'),None)
 if a and b:
  x=a['initial']['focal'];y=b['initial']['focal'];rw=y[2]/x[2];rh=y[3]/x[3];foot.append(dict(viewport=[w,h],control=x,candidate=y,ratio=[rw,rh,rw*rh],met=min(rw,rh,rw*rh)>=.98))
  def edge_gap(a,b): return math.hypot(max(0,a[0]-b[0]-b[2],b[0]-a[0]-a[2]),max(0,a[1]-b[1]-b[3],b[1]-a[1]-a[3]))
  old=[edge_gap(a['initial'][k],a['initial'][j]) for k,j in [('selector','result'),('result','save')]]
  new=[edge_gap(b['initial'][k],b['initial'][j]) for k,j in [('selector','result'),('result','save')]]
  states=[]
  for xa,xb in zip(a['paths'],b['paths']):
   for key in ['selected','confirmed','restored']:
    ca,cb=xa[key],xb[key]
    edges=[('selector','result'),('result','save'),('selector','focal')]
    ao=[edge_gap(ca[k],ca[j]) for k,j in edges];bo=[edge_gap(cb[k],cb[j]) for k,j in edges]
    states.append(dict(choice=xa['choice'],state=key,control=ao,candidate=bo,met=all(n<=o+12 for o,n in zip(ao,bo))))
  prox.append(dict(viewport=[w,h],control=old,candidate=new,canvas_y=[x[1],y[1]],states=states,met=all(n<=o+12 for o,n in zip(old,new)) and all(st['met'] for st in states)))
 for v in [26,27]:
  r=next((r for r in rows if r['sector']=='dock' and r['version']==v and r['viewport']==[w,h] and r['mode']=='pointer'),None)
  if not r:continue
  a=r['initial'];iw,ih=a['img'];_,_,fw,fh=a['focal'];sc=max(fw/iw,fh/ih);cw=fw/(sc*iw);ch=fh/(sc*ih);left=(1-cw)/2;top=(1-ch)/2
  cov={}
  for n,(x,y,bw,bh) in {'stone_dock':(.0,.25,.55,.70),'wooden_hull':(.69,.20,.31,.70)}.items():cov[n]=max(0,min(left+cw,x+bw)-max(left,x))*max(0,min(top+ch,y+bh)-max(top,y))/(bw*bh)
  crop.append(dict(version=v,viewport=[w,h],frame=a['focal'],coverage=cov,met=min(cov.values())>=.98))
for n,data in [('journeys',rows),('text-focus',stressrows),('crop',crop),('footprint',foot),('failures',fail),('special-focus',special),('proximity',prox)]: (out/(n+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2))
print('sessions',len(rows),'paths',sum(len(r['paths']) for r in rows),'visible',sum(s['visible'] for r in rows for s in r['paths']),'stress',sum(r['ok'] for r in stressrows),'/',len(stressrows),'failures',len(fail),flush=True)
assert len(rows)==126 and len(stressrows)==168 and not fail
assert all(r['met'] for r in foot) and all(r['met'] for r in crop if r['version']==27)
assert all(p['visible'] for r in rows if r['version']==27 for p in r['paths'])
assert all(r['ok'] for r in stressrows if r['version']==27)

assert len(special)==7 and all(r['met'] for r in special)
assert len(prox)==7 and all(r['met'] for r in prox)
assert all(r['canvas_y'][1]<r['canvas_y'][0] for r in prox if r['viewport'][0]<=420)

for row in stressrows:
 if row['version']!=27:continue
 for event in row['focus_audit']:
  assert event['active'] and event['unchangedValue'] and event['unchangedSelection']
  if event['decision']=='none':assert event['scroll']==event['afterScroll']
  elif event['decision']=='nearest':
   y=event['before'][1];height=event['before'][3];need=y if y<0 else max(0,y+height-row['viewport'][1])
   assert abs(event['afterScroll']-event['scroll']-need)<=2
  else:assert False,event
