"""Controlled browser comparison, not independent model generations."""
import json,sys,threading,functools,traceback
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from spatial_semantics import observation_gap
root=Path(__file__).resolve().parent;out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)));threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/f428-fixtures/'
widths=[(320,700),(390,844),(600,960),(768,1024),(960,600),(1023,768),(1440,900)]
rows=[];failure=[]
def snap(p,sector,w):
 raw=p.evaluate("""()=>{const rect=e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};const nodes=[...document.querySelectorAll('.node')].map(e=>({id:e.dataset.id,label:e.innerText,accessible_label:e.getAttribute('aria-label'),visible:e.getBoundingClientRect().width>0&&getComputedStyle(e).visibility==='visible',rect:rect(e)}));const active=document.querySelector('[data-choice][aria-pressed=true]');const label=active.innerText.split(' · ')[0];const marked=document.querySelector('.node[aria-current=true]');return {nodes,selected:active.dataset.choice,marked:marked?.dataset.id??null,result:document.querySelector('#detail').innerText.startsWith(label+' ·')?active.dataset.choice:null,non_color_cue:!!marked&&getComputedStyle(marked).textDecorationLine.includes('underline'),frame:document.querySelector('#frame')?.innerText??null,frame_visible:!!document.querySelector('#frame'),direction_text:document.querySelector('#direction')?.innerText??'',edges:[...document.querySelectorAll('[data-edge]')].map(e=>e.dataset.edge.split(',')),route_text:[...document.querySelectorAll('[data-edge]')].map(e=>e.innerText),overflow:document.documentElement.scrollWidth>innerWidth,scroll:scrollY,status:document.querySelector('#status').innerText,focus:document.activeElement?.id,rects:{selector:rect(document.querySelector('.options')),result:rect(document.querySelector('.detail')),action:rect(document.querySelector('#save'))}}}""")
 if sector=='axis':
  raw.update(direction='down' if w>=850 else 'right',direction_visible='creciente' in raw['direction_text'],unit='cm',bounds=[0,20,50,100])
 if sector=='topology':
  expected=['Acceso → Helechos','Acceso → Orquídeas']
  raw.update(text_edges=raw['edges'] if raw['route_text']==expected else [],connections_reviewed=p.evaluate('''()=>{const paths=[...document.querySelectorAll('.map svg path')];return paths.length===2&&paths.every(path=>{const end=(id,len)=>{const pt=path.getPointAtLength(len).matrixTransform(path.getScreenCTM()),r=[...document.querySelectorAll('.node')].find(n=>n.dataset.id===id).getBoundingClientRect();return Math.abs(pt.x-r.x-r.width/2)<2&&Math.abs(pt.y-r.y-r.height/2)<2};return end(path.dataset.from,0)&&end(path.dataset.to,path.getTotalLength())})}'''))
 return raw
def run(p,s,v,w,h,mode,percent):
 errs=[];p.on('pageerror',lambda e:errs.append(str(e)));p.goto(url+f'?sector={s}&v={v}');p.evaluate(f'document.documentElement.style.fontSize="{percent}%"');p.evaluate('document.fonts.ready');p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
 labels={'axis':['0–20 cm','20–50 cm','50–100 cm'],'topology':['Acceso','Helechos','Orquídeas']} 
 contract=dict(kind=s,rationale='domain contract',ids=['a','b','c'],labels=dict(zip(['a','b','c'],labels.get(s,[]))),frame={'axis':'Profundidad desde la superficie','topology':'Entrada común · Norte arriba'}.get(s),unit='cm',bounds=[0,20,50,100],directions=['down','right'],metric=True,edges=[['a','b'],['a','c']])
 def act(selector):
  e=p.locator(selector)
  if mode=='keyboard':e.focus();e.press('Space')
  elif mode=='touch':e.tap()
  else:e.click()
  p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))))')
  r=e.bounding_box();assert r and r['x']>=-1 and r['x']+r['width']<=w+1,(selector,r,w)
  assert e.evaluate('''e=>{const r=e.getBoundingClientRect();return r.top>=-1&&r.bottom<=innerHeight+1&&e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}'''),(selector,r,h,p.evaluate('scrollY'))
 def record(state,expected):
  a=snap(p,s,w);assert not a['overflow'] and a['selected']==expected and a['result']==expected,(state,expected,a)
  a['state']=state;a['gap']=observation_gap(contract,a,expected) if s!='none' else None
  return a
 observations=[record('initial','a')]
 if mode=='pointer' and percent==100:p.screenshot(path=str(out/f'{s}-{v}-{w}-initial.png'),animations='disabled')
 for i in ['b','c']:
  act(f'[data-choice="{i}"]');observations.append(record('selected',i))
  act('#save');a=record('confirmed',i);assert a['status'].startswith('Guardado localmente:');observations.append(a)
  if mode=='pointer' and percent==100:p.screenshot(path=str(out/f'{s}-{v}-{w}-{i}.png'),animations='disabled')
  act('#reset');observations.append(record('restored','a'))
 assert not errs and p.locator('button:disabled').count()==1
 reflow=None
 if v==28:
  assert all(not x['gap'] for x in observations),[(x['state'],x['gap']) for x in observations]
  if s=='axis' and mode=='pointer' and percent==100:
   act('[data-choice="b"]');before=snap(p,s,w);nw,nh=(390,844) if w>=850 else (960,600)
   p.set_viewport_size({'width':nw,'height':nh});p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
   after=snap(p,s,nw);assert after['selected']==after['result']=='b' and not after['overflow'] and observation_gap(contract,after,'b') is None
   reflow=dict(before=before,after=after,viewport=[nw,nh])
 audit=p.evaluate('window.settledActionFocus');assert all(e['active'] and (e['before']==e['after'] if e['decision']=='none' else abs(e['after']-e['before']-(e['top'] if e['top']<0 else max(0,e['bottom']-h)))<=2) for e in audit)
 return dict(sector=s,version=v,viewport=[w,h],mode=mode,percent=percent,observations=observations,reflow=reflow,focus_audit=audit)
with sync_playwright() as pw:
 browser=pw.chromium.launch()
 for s in ['axis','topology','none']:
  for v in [27,28]:
   for w,h in widths:
    for mode,percent in [('pointer',100),('keyboard',100),('touch',100),('keyboard',200)]:
     c=browser.new_context(viewport={'width':w,'height':h},has_touch=mode=='touch')
     try:rows.append(run(c.new_page(),s,v,w,h,mode,percent))
     except Exception as e:failure.append(dict(sector=s,version=v,viewport=[w,h],mode=mode,percent=percent,error=str(e),trace=traceback.format_exc()))
     finally:c.close()
 browser.close()
(out/'journeys.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));(out/'failures.json').write_text(json.dumps(failure,indent=2))
print('F4.28 rows',len(rows),'states',sum(len(r['observations']) for r in rows),'failures',len(failure),flush=True)
assert len(rows)==168 and not failure
