"""Matched authored fixtures, browser measurements; not independent model runs."""
import json,os,sys,threading,functools,traceback
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from quantitative_semantics import point_gap,topology_gap,proximity_gap
root=Path(__file__).resolve().parent;out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)));threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/f429-fixtures/'
widths=[(320,700),(390,844),(600,960),(768,1024),(960,600),(1023,768),(1440,900)]
ids=['a','b','c'];labels={'axis':['1 Pa','10 Pa','1000 Pa'],'topology':['Recepción','Remiendo','Refuerzo'],'none':['Algodón','Lino','Reciclado']}
contracts={'axis':dict(kind='points',ids=ids,labels=dict(zip(ids,labels['axis'])),unit='Pa',frame='Presión de referencia',direction_label='Aumenta de izquierda a derecha',rationale='measured points',transform='log10',raw=dict(zip(ids,[1,10,1000])),segments=[dict(domain=[1,1000],range=[0,1])],directions=['right']),'topology':dict(kind='topology',ids=ids,labels=dict(zip(ids,labels['topology'])),frame='Origen común: recepción',edges=[['a','b'],['a','c']])}
def settle(p):p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
def snap(p,s):
 return p.evaluate(r"""s=>{let R=e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]},P=(e,x,y)=>{let p=new DOMPoint(x,y).matrixTransform(e.getScreenCTM());return [p.x,p.y]},T=(e,x)=>e?.querySelector(x)?.textContent??null;let sel=document.querySelector('[data-choice][aria-pressed=true]'),chosen=['a','b','c'][Number(sel.dataset.choice)],marked=document.querySelector('.axis-node.active,.map-node.active'),track=document.querySelector('.track'),heading=document.querySelector('h1'),rr=document.createRange();rr.selectNodeContents(heading);let textRect=rr.getBoundingClientRect();let routes=[...document.querySelectorAll('.route')],nodes=[...document.querySelectorAll('.axis-node,.map-node')].map(e=>{let circ=e.querySelector('circle'),r=e.querySelector('rect'),pt=circ?P(circ,+circ.getAttribute('cx'),+circ.getAttribute('cy')):null;return {id:e.dataset.id,label:T(e,'text'),accessible_label:e.getAttribute('aria-label'),visible:getComputedStyle(e).visibility==='visible'&&R(e)[2]>0,raw:e.dataset.raw===undefined?null:Number(e.dataset.raw),center:pt,rect:r?R(r):null}});let f=document.querySelector('#direction'),rt=document.querySelector('#routes');return {selected:chosen,result:document.querySelector('#result').textContent===sel.textContent.split(' — ')[0]?chosen:null,marked:marked?.dataset.id,non_color_cue:!!marked&&getComputedStyle(marked.querySelector('text')).textDecorationLine.includes('underline'),nodes,frame:document.querySelector('.visual h2')?.textContent,unit:document.querySelector('#scale')?.textContent.includes('Pa')?'Pa':null,transform:document.querySelector('#scale')?.textContent.includes('log₁₀')?'log10':'ordinal',direction:'right',direction_label:f?.textContent,direction_visible:!!f&&R(f)[3]>0,start:track?P(track,+track.getAttribute('x1'),+track.getAttribute('y1')):null,end:track?P(track,+track.getAttribute('x2'),+track.getAttribute('y2')):null,breaks:[],paths:routes.map(e=>{let length=e.getTotalLength(),points=Array.from({length:41},(_,i)=>{let q=e.getPointAtLength(length*i/40);return P(e,q.x,q.y)});let marker=document.querySelector('#arrow'),path=marker?.querySelector('path');return {edge:e.dataset.edge.split(','),points,marker_end_visible:e.getAttribute('marker-end')==='url(#arrow)'&&!!path&&path.getBBox().width>0&&getComputedStyle(path).fill!=='none',marker_start:e.hasAttribute('marker-start'),orient:marker?.getAttribute('orient')}}),text_edges:rt?.innerText==='Recepción → Remiendo\nRecepción → Refuerzo'?[['a','b'],['a','c']]:[],selector:R(document.querySelector('.choices')),visual:R(document.querySelector('.visual')),confirm:R(document.querySelector('#save')),editorial_preserved:s==='none'&&document.querySelector('#paper-sample')?.textContent===document.querySelector('#result').textContent,overflow:document.documentElement.scrollWidth>innerWidth,status:document.querySelector('#status').textContent,visible_heading:heading.innerText.trim().length>0&&textRect.width>0&&textRect.height>0&&getComputedStyle(heading).visibility==='visible',fonts:window.fontStatus,backup:window.backupStatus??null,photo:!!document.querySelector('img'),scroll:scrollY}}""",s)
def observe(p,s,v,w,h,i,confirmed=False):
 a=snap(p,s);assert a['selected']==ids[i] and a['result']==ids[i] and bool(a['status'])==confirmed and not a['overflow'] and a['visible_heading'],a
 if s=='axis':a['semantic']=point_gap(contracts[s],a,ids[i])
 elif s=='topology':a['semantic']=topology_gap(contracts[s],a,ids[i])
 else:assert a['editorial_preserved'] and not a['nodes'] and not a['paths'];a['semantic']=None
 pc=dict(media_role='editorial',rationale='material samples') if s=='none' else dict(media_role='task-linked',max_gap=100)
 a['proximity']=proximity_gap(pc,a,[w,h])
 if v==29:assert a['semantic'] is None and a['proximity'] is None,(s,w,a['semantic'],a['proximity'],a)
 if v==28 and s in ('axis','topology'):assert a['semantic'] is not None
 return a
def act(p,sel,mode):
 e=p.locator(sel)
 if mode=='keyboard':e.focus();e.press('Space')
 elif mode=='touch':e.tap()
 else:e.click()
 settle(p)
def tab_review(p):
 n=p.locator('button:not([disabled])').count();seen=[]
 for direction in ['Tab']*n+['Shift+Tab']*(n-1):
  p.keyboard.press(direction);settle(p)
  q=p.evaluate("""()=>{let e=document.activeElement,r=e.getBoundingClientRect(),cs=getComputedStyle(e);return {id:e.id||e.dataset.choice,visible:r.top>=-1&&r.bottom<=innerHeight+1&&r.left>=-1&&r.right<=innerWidth+1,hit:e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)),outline:cs.outlineStyle!=='none',overflow:document.documentElement.scrollWidth>innerWidth}}""")
  seen.append(q)
 expected=['0','1','2','save','2','1','0'];assert [r['id'] for r in seen]==expected,seen
 assert all(x['visible'] and x['hit'] and x['outline'] and not x['overflow'] for x in seen),seen
 return seen
def journey(p,s,v,w,h,mode,percent,failfont=False):
 errors=[];external=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if not r.url.startswith(f'http://127.0.0.1:{srv.server_port}/') else None)
 p.goto(url+f'?sector={s}&v={v}&long={int(percent==200)}&failfont={int(failfont)}')
 p.evaluate(f'document.documentElement.style.fontSize="{percent}%"');p.evaluate('window.labReady');settle(p)
 a=observe(p,s,v,w,h,0);assert all(x==('fallback' if failfont else 'loaded') for x in a['fonts'].values()),a['fonts']
 if failfont:assert a['backup']=='loaded'
 tab=tab_review(p) if mode=='keyboard' else None
 if mode=='pointer' and not failfont:p.screenshot(path=str(out/f'{s}-{v}-{w}-initial.png'),full_page=True)
 states=[a]
 for i in [1,2]:
  act(p,f'[data-choice="{i}"]',mode);states.append(observe(p,s,v,w,h,i))
  act(p,'#save',mode);states.append(observe(p,s,v,w,h,i,True));assert p.locator('#save').is_disabled()
  if mode=='pointer' and not failfont:p.screenshot(path=str(out/f'{s}-{v}-{w}-choice{i}.png'),full_page=True)
  act(p,'#reset',mode);states.append(observe(p,s,v,w,h,0));assert p.locator('#reset').is_disabled()
 assert not errors and not external,(errors,external)
 return dict(sector=s,version=v,viewport=[w,h],mode=mode,percent=percent,states=states,tab=tab,failfont=failfont)
rows=[];fallback=[];mutants=[];resizes=[];fail=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'),args=['--disable-dev-shm-usage'])
 print('F4.29 Chromium',browser.version,flush=True)
 for s in labels:
  for v in [28,29]:
   for w,h in widths:
    for mode,percent in [('pointer',100),('keyboard',100),('touch',100),('keyboard',200)]:
     c=browser.new_context(viewport={'width':w,'height':h},has_touch=mode=='touch')
     try:rows.append(journey(c.new_page(),s,v,w,h,mode,percent))
     except Exception as e:fail.append(dict(sector=s,version=v,viewport=[w,h],mode=mode,percent=percent,error=str(e),trace=traceback.format_exc()))
     finally:c.close()
  for w,h in [(320,700),(1440,900)]:
   c=browser.new_context(viewport={'width':w,'height':h})
   try:fallback.append(journey(c.new_page(),s,29,w,h,'keyboard',200,True))
   except Exception as e:fail.append(dict(sector=s,viewport=[w,h],fallback=True,error=str(e),trace=traceback.format_exc()))
   finally:c.close()
 # Mutate actual DOM/SVG in a separate context; clean fixture is never altered.
 for w,h in [(390,844),(1440,900)]:
  for s in ['axis','topology']:
   cases=([('equalized-center',"[...document.querySelectorAll('.axis-node')][1].querySelector('circle').setAttribute('cx','160')"),('wrong-raw',"[...document.querySelectorAll('.axis-node')][1].setAttribute('data-raw','99')")] if s=='axis' else [('reversed-edge',"document.querySelector('.route').setAttribute('d','M70 137V85H140V55')"),('lost-arrow',"document.querySelector('.route').removeAttribute('marker-end')"),('wrong-endpoint',"document.querySelector('.route').setAttribute('d','M140 55V85H80V120')")])
   for name,js in cases:
    c=browser.new_context(viewport={'width':w,'height':h});p=c.new_page()
    try:
     p.goto(url+f'?sector={s}&v=29');p.evaluate('window.labReady');p.locator('[data-choice="1"]').click();settle(p);observe(p,s,29,w,h,1)
     p.evaluate('()=>{'+js+'}');settle(p);a=snap(p,s);gap=point_gap(contracts[s],a,'b') if s=='axis' else topology_gap(contracts[s],a,'b')
     assert gap is not None,(name,a);mutants.append(dict(sector=s,viewport=[w,h],mutation=name,rejected=gap))
    except Exception as e:fail.append(dict(mutation=name,sector=s,viewport=[w,h],error=str(e)))
    finally:c.close()
   c=browser.new_context(viewport={'width':w,'height':h});p=c.new_page()
   try:
    p.goto(url+f'?sector={s}&v=29');p.evaluate('window.labReady');p.locator('[data-choice="1"]').click();settle(p);before=observe(p,s,29,w,h,1);nw,nh=(1440,900) if w<850 else (390,844);p.set_viewport_size({'width':nw,'height':nh});settle(p);after=observe(p,s,29,nw,nh,1);resizes.append(dict(sector=s,before=[w,h],after=[nw,nh],state_preserved=True))
   except Exception as e:fail.append(dict(resize=True,sector=s,viewport=[w,h],error=str(e)))
   finally:c.close()
 browser.close()
for name,value in [('journeys',rows),('font-fallback',fallback),('rendered-mutants',mutants),('resizes',resizes),('failures',fail)]: (out/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2))
print('F4.29 sessions',len(rows),'states',sum(len(r['states']) for r in rows),'fallback',len(fallback),'failures',len(fail),flush=True)
assert len(rows)==168 and len(fallback)==6 and len(mutants)==10 and len(resizes)==4 and not fail
