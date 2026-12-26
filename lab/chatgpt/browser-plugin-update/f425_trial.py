"""Matched F4.25 holdout, actual Chromium actions/scroll. Synthetic only."""
import functools,http.server,threading,json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from task_continuity import journey_geometry
root=Path(__file__).resolve().with_name('f425-fixtures');out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=root));threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
views=[(320,700),(390,844),(600,960),(768,1024),(960,600),(1023,768),(1440,900)]
sectors=['weave','glass','seeds'];rows=[];seq=[];fail=[]
def target(page,selector,step,keyboard=False):
 return page.locator(selector).evaluate("""(e,args)=>{let r=e.getBoundingClientRect(),x=Math.max(0,r.x),y=Math.max(0,r.y),right=Math.min(innerWidth,r.right),bottom=Math.min(innerHeight,r.bottom),hit=right>x&&bottom>y?document.elementFromPoint((x+right)/2,(y+bottom)/2):null,f=document.querySelector('#focal')?.getBoundingClientRect();return {step:args[0],scroll_y:scrollY,target:[r.x,r.y,r.width,r.height],unobscured:!!hit&&e.contains(hit),keyboard:args[1],focused:e===document.activeElement,outline:getComputedStyle(e).outlineStyle!=='none',focal:f?[f.x,f.y,f.width,f.height]:null}}""",[step,keyboard])
def get(page):
 return page.evaluate("""()=>{const R=s=>{let e=document.querySelector(s);if(!e)return null;let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};return {scroll:scrollY,overflow:document.documentElement.scrollWidth>innerWidth,heading:R('.intro'),work:R('.work'),choice:R('[aria-pressed=true]'),detail:R('#detail'),save:R('#save'),focal:R('#focal'),status:document.querySelector('#status').textContent,selected:document.querySelector('[aria-pressed=true]').dataset.choice,description:document.querySelector('#detail').textContent,pattern:document.querySelector('.sample')?.innerHTML??null,photo:document.querySelector('img')?.naturalWidth??null}}""")
def act(p,s,mode):
 e=p.locator(s)
 if mode=='keyboard':e.focus();e.press('Space')
 elif mode=='touch':e.tap()
 else:e.click()
def read(p,s,step):
 p.locator(s).scroll_into_view_if_needed();return target(p,s,step)
def journey(page,sector,v,w,h,mode):
 errors=[];external=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('request',lambda r:external.append(r.url) if not r.url.startswith(url) else None)
 page.goto(url+f'?sector={sector}&version={v}');page.evaluate('document.fonts.ready')
 start=get(page);assert not start['overflow']
 if sector=='glass':assert start['photo']>0
 if sector=='seeds':assert start['focal'] is None
 if mode=='pointer':page.screenshot(path=out/f'{sector}-{v}-{w}x{h}-initial.png',animations='disabled')
 paths=[]
 for i in range(1,3 if sector=='weave' else 2):
  steps=[];key=mode=='keyboard'
  act(page,f'[data-choice="{i}"]',mode);steps.append(target(page,f'[data-choice="{i}"]','choice',key))
  selected=get(page);assert selected['selected']==str(i) and selected['description']!=start['description']
  if sector=='weave':assert selected['pattern']!=start['pattern']
  steps.append(read(page,'#detail','detail'))
  act(page,'#save',mode);steps.append(target(page,'#save','confirm',key))
  assert page.locator('#status').inner_text().startswith('Guardado localmente:')
  steps.append(read(page,'#status','feedback'))
  if mode=='pointer':page.screenshot(path=out/f'{sector}-{v}-{w}x{h}-choice{i}.png',animations='disabled')
  act(page,'#reset',mode);steps.append(target(page,'#reset','restore',key))
  restored=get(page);assert restored['selected']=='0' and restored['description']==start['description'] and restored['status']=='' and restored['pattern']==start['pattern']
  b=dict(visible_min=.98,max_travel=5000)
  if sector=='weave' and v==25:b.update(aspect=1.7 if w<=700 else 1.8,aspect_tolerance=.03)
  audit=journey_geometry([w,h],steps,['choice','detail','confirm','feedback','restore'],b)
  if v==25:assert audit['budget_met'],(sector,v,w,h,mode,i,audit)
  assert not restored['overflow']
  paths.append(dict(choice=i,audit=audit,steps=steps,selected=selected['selected'],restored=restored['selected']))
 if sector!='weave':
  assert page.locator('[data-choice="2"]').is_disabled()
  page.locator('[data-choice="2"]').evaluate('(e)=>e.click()')
  assert get(page)['selected']=='0'
 assert not errors and not external,(errors,external)
 start.pop('pattern',None)
 return dict(sector=sector,version=v,viewport=[w,h],mode=mode,initial=start,paths=paths,ok=True)
def stress(p,sector,w,h,v,percent,lang):
 p.goto(url+f'?sector={sector}&version={v}'+('&stress=de' if lang=='de' else ''));p.evaluate(f'document.documentElement.style.fontSize="{percent}%"');p.evaluate('document.fonts.ready')
 obs=[];order=[]
 for _ in range(18):
  p.keyboard.press('Tab')
  item=p.evaluate("""()=>{let e=document.activeElement,r=e.getBoundingClientRect(),x=Math.max(0,r.x),y=Math.max(0,r.y),right=Math.min(innerWidth,r.right),bottom=Math.min(innerHeight,r.bottom),hit=right>x&&bottom>y?document.elementFromPoint((right+x)/2,(bottom+y)/2):null;return {id:e.id,choice:e.dataset.choice??null,tag:e.tagName,fraction:Math.max(0,right-x)*Math.max(0,bottom-y)/(r.width*r.height||1),outline:getComputedStyle(e).outlineStyle!=='none',unobscured:!!hit&&e.contains(hit)}}""")
  if item['tag']=='BODY':break
  obs.append(item)
  if item['choice'] is not None:order.append(item['choice'])
  if item['choice']=='1':p.keyboard.press('Space');assert get(p)['selected']=='1'
  if item['id']=='save':p.keyboard.press('Space');assert get(p)['status']
  if item['id']=='reset':
   p.keyboard.press('Space');assert get(p)['selected']=='0';break
 p.keyboard.press('Shift+Tab');rev=p.evaluate('document.activeElement.id')
 overflow=get(p)['overflow']
 ok=bool(obs) and obs[-1]['id']=='reset' and rev=='save' and not overflow and order==(['0','1','2'] if sector=='weave' else ['0','1']) and all(x['fraction']>=.98 and x['outline'] and x['unobscured'] for x in obs)
 return dict(sector=sector,version=v,viewport=[w,h],percent=percent,lang=lang,observed=obs,reverse=rev,overflow=overflow,ok=ok)
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for sector in sectors:
   for v in (24,25):
    for w,h in views:
     for mode in ('pointer','keyboard','touch'):
      c=b.new_context(viewport={'width':w,'height':h},has_touch=mode=='touch',reduced_motion='reduce')
      try:rows.append(journey(c.new_page(),sector,v,w,h,mode))
      except Exception as e:fail.append([sector,v,w,h,mode,str(e)])
      finally:c.close()
     for percent in (100,200):
      for lang in ('es','de'):
       c=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
       try:
        result=stress(c.new_page(),sector,w,h,v,percent,lang);seq.append(result)
        if v==25 and not result['ok']:fail.append(['stress',sector,v,w,h,percent,lang,result])
       except Exception as e:fail.append(['stress',sector,v,w,h,percent,lang,str(e)])
       finally:c.close()
  b.close()
finally:server.shutdown()
(out/'journeys.json').write_text(json.dumps(rows,indent=2));(out/'text-focus.json').write_text(json.dumps(seq,indent=2))
# paired initial desktop LUMEN save/intro gap and unchanged footprint, aspect already tested in every candidate journey.
for w,h in [(960,600),(1023,768),(1440,900)]:
 a=[r for r in rows if r['sector']=='glass' and r['viewport']==[w,h] and r['mode']=='pointer']
 if len(a)!=2:fail.append(['missing-pair',w,h]);continue
 old,new=[x['initial'] for x in sorted(a,key=lambda r:r['version'])]
 if not new['save'][1]<=old['save'][1]+1 or new['focal'][2:]!=old['focal'][2:]:fail.append(['editorial-spacing',w,h,old,new])
(out/'failures.json').write_text(json.dumps(fail,indent=2))
print('journeys',len(rows),'paths',sum(len(r['paths']) for r in rows),'candidate stress',sum(x['ok'] for x in seq if x['version']==25),'/',sum(x['version']==25 for x in seq),'failures',len(fail))
if fail or len(rows)!=126 or len(seq)!=168:raise SystemExit(1)
