import functools,http.server,threading,json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from visual_integrity import footprint,cover_subjects,focus_check,travel
root=Path(__file__).resolve().with_name("f426-fixtures");out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=root));threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
views=[(320,700),(390,844),(600,960),(768,1024),(960,600),(1023,768),(1440,900)]
rows=[];seq=[];fail=[]
def get(p):
 return p.evaluate("""()=>{const R=s=>{let e=document.querySelector(s);if(!e)return null;let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};return {scroll:scrollY,overflow:document.documentElement.scrollWidth>innerWidth,heading:R('.intro'),focal:R('#focal'),save:R('#save'),choice:R('[aria-pressed=true]'),detail:R('#detail'),selected:document.querySelector('[aria-pressed=true]').dataset.choice,description:document.querySelector('#detail').textContent,status:document.querySelector('#status').textContent,ring:document.querySelector('.ring')?.style.width??null,photo:document.querySelector('img')?.naturalWidth??null,photoHeight:document.querySelector('img')?.naturalHeight??null,photoFit:document.querySelector('img')?getComputedStyle(document.querySelector('img')).objectFit:null,photoPosition:document.querySelector('img')?getComputedStyle(document.querySelector('img')).objectPosition:null,error:document.querySelector('#fault-error')?.textContent??null,fault:document.querySelector('#fault')?.value??null}}""")
def target(p,s,step,k=False):
 return p.locator(s).evaluate("""(e,a)=>{let r=e.getBoundingClientRect(),x=Math.max(0,r.left),y=Math.max(0,r.top),right=Math.min(innerWidth,r.right),bottom=Math.min(innerHeight,r.bottom),hit=right>x&&bottom>y?document.elementFromPoint((x+right)/2,(y+bottom)/2):null;let hits=[[.2,.2],[.8,.2],[.5,.5],[.2,.8],[.8,.8]].map(([u,v])=>{let px=r.left+r.width*u,py=r.top+r.height*v;return px>=0&&px<innerWidth&&py>=0&&py<innerHeight&&e.contains(document.elementFromPoint(px,py))});return {hits,step:a[0],scroll:scrollY,rect:[r.x,r.y,r.width,r.height],fraction:Math.max(0,right-x)*Math.max(0,bottom-y)/(r.width*r.height||1),unobscured:!!hit&&e.contains(hit),focus:!a[1]||(e===document.activeElement&&getComputedStyle(e).outlineStyle!=='none')}}""",[step,k])
def act(p,s,mode):
 e=p.locator(s)
 if mode=='keyboard':e.focus();e.press('Space')
 elif mode=='touch':e.tap()
 else:e.click()
def read(p,s,step):
 p.locator(s).scroll_into_view_if_needed();return target(p,s,step)
def fonts(p):
 c=p.context.new_cdp_session(p);c.send('DOM.enable');c.send('CSS.enable');node=c.send('DOM.getDocument')['root']['nodeId'];res={}
 for s in ['h1','.lede','.choice-main','.choice-detail']:
  n=c.send('DOM.querySelector',{'nodeId':node,'selector':s})['nodeId'];res[s]=c.send('CSS.getPlatformFontsForNode',{'nodeId':n})['fonts']
 c.detach();return res
def journey(p,sector,v,w,h,mode):
 errors=[];external=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if not r.url.startswith(url) else None)
 p.goto(url+f'?sector={sector}&version={v}');p.evaluate('document.fonts.ready')
 start=get(p);assert not start['overflow']
 if sector=='wetland':assert start['photo']>0
 if sector=='optics':assert abs(start['focal'][2]/start['focal'][3]-1)<.02
 if sector=='repair':assert start['focal'] is None
 row=dict(sector=sector,version=v,viewport=[w,h],mode=mode,initial=start,paths=[],fonts=fonts(p) if mode=='pointer' else None)
 if mode=='pointer':p.screenshot(path=out/f'{sector}-{v}-{w}-initial.png',animations='disabled')
 for i in [1,2]:
  steps=[];path_start=get(p)['scroll'];k=mode=='keyboard';s=f'[data-choice="{i}"]'
  act(p,s,mode);steps.append(target(p,s,'choice',k));selected=get(p)
  assert selected['selected']==str(i) and selected['description']!=start['description']
  if sector=='optics':assert selected['ring']!=start['ring']
  steps.append(read(p,'#detail','detail'))
  if sector=='repair':
   assert get(p)['fault']==''
   # capture action start after actual click/keyboard scroll, before handler moves focus
   p.evaluate("""()=>{window.errorTrigger=null;let e=document.querySelector('#save');for(let event of ['pointerdown','keydown']) e.addEventListener(event,()=>{if(window.errorTrigger===null)window.errorTrigger=scrollY},{once:true})}""")
   act(p,'#save',mode);p.evaluate('new Promise(requestAnimationFrame)')
   trig=p.evaluate('window.errorTrigger');assert isinstance(trig,(int,float))
   steps.append(dict(step='error-trigger',scroll=trig))
   err='#fault-error' if v==26 else '#status'
   assert 'Describe el fallo' in p.locator(err).inner_text()
   assert p.locator('#fault').evaluate('(e)=>e===document.activeElement')
   if v==26:
    assert p.locator('#fault').get_attribute('aria-invalid')=='true' and p.locator('#fault').get_attribute('aria-describedby')=='fault-error'
   steps.append(target(p,'#fault','error-focus',k))
   steps.append(read(p,err,'error-feedback'))
   p.locator('#fault').fill('No funciona desde ayer.');steps.append(target(p,'#fault','correction'))
   if v==26:assert p.locator('#fault-error').is_hidden() and p.locator('#fault').get_attribute('aria-invalid') is None
  act(p,'#save',mode);steps.append(target(p,'#save','confirm',k));confirmed=get(p)
  assert confirmed['status'].startswith('Guardado localmente:') and confirmed['selected']==str(i)
  if sector=='repair':assert 'No funciona desde ayer.' in confirmed['status']
  steps.append(read(p,'#status','feedback'))
  if mode=='pointer':p.screenshot(path=out/f'{sector}-{v}-{w}-choice{i}.png',animations='disabled')
  act(p,'#reset',mode);steps.append(target(p,'#reset','restore',k));restored=get(p)
  assert restored['selected']=='0' and restored['description']==start['description'] and restored['ring']==start['ring']
  if sector=='repair':assert restored['fault']==''
  assert not any(q['overflow'] for q in [selected,confirmed,restored])
  distance=travel(path_start,steps,[s['step'] for s in steps])['travel']
  visible=all(x['fraction']>=.98 and x['unobscured'] and x['focus'] and (all(x['hits']) if x['step'] in ('choice','confirm','restore','error-focus','correction') else True) for x in steps if x['step']!='error-trigger')
  row['paths'].append(dict(choice=i,steps=steps,path_start=path_start,travel=distance,visible=visible,selected=selected,confirmed=confirmed,restored=restored))
 assert p.locator('[data-choice="3"]').is_disabled();p.locator('[data-choice="3"]').evaluate('(e)=>e.click()');assert get(p)['selected']=='0'
 assert not errors and not external,(errors,external)
 row['ok']=True;return row
def stress(p,sector,v,w,h,percent,lang):
 p.goto(url+f'?sector={sector}&version={v}');p.evaluate(f'document.documentElement.style.fontSize="{percent}%"')
 if lang=='de':p.evaluate("""()=>{document.querySelectorAll('.choice-main').forEach((e,i)=>e.textContent=['Beobachtungskonfiguration','Gemeinschaftsreparaturwerkstatt','Langstreckenbeobachtungsweg','Nicht verfügbar'][i]);document.querySelector('#save').textContent='Auswahlkonfiguration speichern';document.querySelector('#reset').textContent='Ursprüngliche Auswahl wiederherstellen'}""")
 p.evaluate('document.fonts.ready');obs=[];order=[]
 for _ in range(18):
  p.keyboard.press('Tab');p.evaluate('new Promise(requestAnimationFrame)')
  item=p.evaluate("""()=>{let e=document.activeElement,r=e.getBoundingClientRect(),x=Math.max(0,r.x),y=Math.max(0,r.y),right=Math.min(innerWidth,r.right),bottom=Math.min(innerHeight,r.bottom),hit=right>x&&bottom>y?document.elementFromPoint((right+x)/2,(bottom+y)/2):null;let hits=[[.2,.2],[.8,.2],[.5,.5],[.2,.8],[.8,.8]].map(([u,v])=>{let px=r.left+r.width*u,py=r.top+r.height*v;return px>=0&&px<innerWidth&&py>=0&&py<innerHeight&&e.contains(document.elementFromPoint(px,py))});return {hits,id:e.id,choice:e.dataset.choice??null,tag:e.tagName,fraction:Math.max(0,right-x)*Math.max(0,bottom-y)/(r.width*r.height||1),outline:getComputedStyle(e).outlineStyle!=='none',unobscured:!!hit&&e.contains(hit)}}""")
  if item['tag']=='BODY':break
  obs.append(item)
  if item['choice'] is not None:order.append(item['choice'])
  if item['choice']=='2':p.keyboard.press('Space');assert get(p)['selected']=='2'
  if item['id']=='fault':p.keyboard.type('fallo de prueba')
  if item['id']=='save':p.keyboard.press('Space');assert get(p)['status'].startswith('Guardado localmente:')
  if item['id']=='reset':p.keyboard.press('Space');assert get(p)['selected']=='0';break
 p.keyboard.press('Shift+Tab');rev=p.evaluate('document.activeElement.id');overflow=get(p)['overflow']
 ok=bool(obs) and obs[-1]['id']=='reset' and rev=='save' and not overflow and order==['0','1','2'] and all(x['fraction']>=.98 and x['outline'] and x['unobscured'] and all(x['hits']) for x in obs)
 return dict(sector=sector,version=v,viewport=[w,h],percent=percent,lang=lang,observed=obs,reverse=rev,overflow=overflow,ok=ok)
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for sector in ['optics','wetland','repair']:
   for v in [25,26]:
    for w,h in views:
     for mode in ['pointer','keyboard','touch']:
      c=b.new_context(viewport={'width':w,'height':h},has_touch=mode=='touch',reduced_motion='reduce')
      try:rows.append(journey(c.new_page(),sector,v,w,h,mode))
      except Exception as e:fail.append([sector,v,w,h,mode,str(e)])
      finally:c.close()
     for percent in [100,200]:
      for lang in ['es','de']:
       c=b.new_context(viewport={'width':w,'height':h})
       try:seq.append(stress(c.new_page(),sector,v,w,h,percent,lang))
       except Exception as e:fail.append(['stress',sector,v,w,h,percent,lang,str(e)])
       finally:c.close()
  b.close()
finally:server.shutdown()
(out/'journeys.json').write_text(json.dumps(rows,indent=2));(out/'text-focus.json').write_text(json.dumps(seq,indent=2))
for w,h in views:
 pair=[x for x in rows if x['sector']=='optics' and x['viewport']==[w,h] and x['mode']=='pointer']
 if len(pair)!=2 or not footprint(pair[0]['initial']['focal'],pair[1]['initial']['focal'])['met']:fail.append(['plot-footprint',w])
subjects={'bird':[.37,.46,.09,.15],'hide':[.73,.17,.19,.49]}
photo=[]
for row in rows:
 if row['sector']=='wetland' and row['mode']=='pointer':
  a=row['initial'];pos=[float(x.rstrip('%'))/100 for x in a['photoPosition'].split()]
  assert a['photoFit']=='cover'
  crop=cover_subjects([a['photo'],a['photoHeight']],a['focal'],pos,subjects)
  photo.append(dict(version=row['version'],viewport=row['viewport'],frame=a['focal'],**crop))
  if row['version']==26 and not crop['met']:fail.append(['subject-crop',row['viewport'],crop])
(out/'crop.json').write_text(json.dumps(photo,indent=2))
# Retain comparative focus and geometry gaps separately, block treatment regressions.
for row in rows:
 if row['version']==26 and not all(x['visible'] for x in row['paths']):fail.append(['candidate-visibility',row['sector'],row['viewport'],row['mode'],[x['choice'] for x in row['paths'] if not x['visible']]])
for r in seq:
 if r['version']==26 and not r['ok']:fail.append(['candidate-stress',r['sector'],r['viewport'],r['percent'],r['lang']])
(out/'failures.json').write_text(json.dumps(fail,indent=2))
print('journeys',len(rows),'paths',sum(len(r['paths']) for r in rows),'stress',[(v,sum(x['ok'] for x in seq if x['version']==v)) for v in (25,26)],'failures',len(fail))
if fail or len(rows)!=126 or len(seq)!=168:raise SystemExit(1)
