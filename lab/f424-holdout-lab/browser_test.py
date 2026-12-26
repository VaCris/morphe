import functools,http.server,threading,json,sys,math
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parent;out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=base));threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
sizes=[(320,700),(390,844),(600,960),(768,1024),(960,600),(1023,768),(1440,900)]
results=[];seq=[];fail=[]
def state(p):
 return p.evaluate("""()=>{const rect=s=>{let e=document.querySelector(s);if(!e)return null;let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]},vis=r=>r?Math.max(0,Math.min(innerWidth,r[0]+r[2])-Math.max(0,r[0]))*Math.max(0,Math.min(innerHeight,r[1]+r[3])-Math.max(0,r[1])):0;let c=rect('[aria-pressed=true]'),f=rect('#focal'),a=rect('[data-choice="0"]'), dist=f?Math.hypot(Math.max(0,c[0]-f[0]-f[2],f[0]-c[0]-c[2]),Math.max(0,c[1]-f[1]-f[3],f[1]-c[1]-c[3])):null;return {control:c,first:a,focal:f,control_fraction:vis(c)/(c[2]*c[3]),first_fraction:vis(a)/(a[2]*a[3]),focal_area:vis(f),focal_fraction:f?vis(f)/(f[2]*f[3]):null,distance:dist,overflow:document.documentElement.scrollWidth>innerWidth,scrollY,selection:document.querySelector('[aria-pressed=true]').dataset.choice,detail:document.querySelector('#detail').textContent,pattern:document.querySelector('#focal')?.innerHTML??null,photoLoaded:document.querySelector('img')?.naturalWidth??null}}""")
def fonts(p):
 c=p.context.new_cdp_session(p);c.send('DOM.enable');c.send('CSS.enable');node=c.send('DOM.getDocument')['root']['nodeId'];res={}
 for s in ['h1','.lede','.choice-main','.choice-detail']:
  id=c.send('DOM.querySelector',{'nodeId':node,'selector':s})['nodeId'];res[s]=c.send('CSS.getPlatformFontsForNode',{'nodeId':id})['fonts']
 c.detach();return res
def invoke(p,loc,mode):
 el=p.locator(loc)
 if mode=='keyboard':el.focus();el.press('Space')
 elif mode=='touch':el.tap()
 else:el.click()
def record(p,sector,v,w,h,mode):
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(url+f'?sector={sector}&version={v}');p.evaluate('document.fonts.ready')
 r={'sector':sector,'version':v,'viewport':[w,h],'input':mode,'states':{},'errors':errors}
 p.evaluate('scrollTo(0,0)');r['states']['initial']=state(p)
 if mode=='pointer':
  r['fonts']=fonts(p);p.screenshot(path=out/f'{sector}-{v}-{w}x{h}-initial.png')
 invoke(p,'[data-choice="1"]',mode);p.evaluate('scrollTo(0,0)');r['states']['selected']=state(p)
 if mode=='pointer':p.screenshot(path=out/f'{sector}-{v}-{w}x{h}-selected.png')
 if sector!='weave':
  assert p.locator('[data-choice="2"]').is_disabled()
  p.locator('[data-choice="2"]').evaluate('(e)=>e.click()')
  assert p.locator('[aria-pressed=true]').get_attribute('data-choice')=='1'
 invoke(p,'#save',mode);assert 'Guardado localmente' in p.locator('#status').inner_text()
 invoke(p,'#reset',mode);p.evaluate('scrollTo(0,0)');r['states']['restored']=state(p)
 assert r['states']['initial']['selection']=='0' and r['states']['selected']['selection']=='1' and r['states']['restored']['selection']=='0'
 assert r['states']['initial']['detail']==r['states']['restored']['detail'] and r['states']['selected']['detail']!=r['states']['initial']['detail']
 if sector=='weave':assert r['states']['initial']['pattern']==r['states']['restored']['pattern'] and r['states']['selected']['pattern']!=r['states']['initial']['pattern']
 if sector=='glass':assert r['states']['initial']['photoLoaded']>0
 assert not errors and not any(s['overflow'] for s in r['states'].values())
 r['ok']=True
 for st in r['states'].values():st.pop('pattern',None)
 return r
with sync_playwright() as p:
 b=p.chromium.launch()
 for sector in ['weave','glass','seeds']:
  for v in [23,24]:
   for w,h in sizes:
    for mode in ['pointer','keyboard','touch']:
     ctx=b.new_context(viewport={'width':w,'height':h},has_touch=mode=='touch')
     page=ctx.new_page()
     try:results.append(record(page,sector,v,w,h,mode))
     except Exception as e:fail.append([sector,v,w,h,mode,str(e)])
     finally:ctx.close()
    if v==24:
     for percent in [100,200]:
      page=b.new_page(viewport={'width':w,'height':h});page.goto(url+f'?sector={sector}&version={v}');page.evaluate(f'document.documentElement.style.fontSize="{percent}%"');page.evaluate('document.fonts.ready')
      observed=[]
      for _ in range(12):
       page.keyboard.press('Tab')
       f=page.evaluate("""()=>{let e=document.activeElement,r=e.getBoundingClientRect(),s=getComputedStyle(e);return {id:e.id,choice:e.dataset.choice??null,tag:e.tagName,visible:r.top>=-1&&r.bottom<=innerHeight+1&&r.left>=-1&&r.right<=innerWidth+1,outline:s.outlineStyle!=='none',unobscured:r.width>0&&r.height>0&&e.contains(document.elementFromPoint(Math.max(0,Math.min(innerWidth-1,r.x+r.width/2)),Math.max(0,Math.min(innerHeight-1,r.y+r.height/2))))}}""")
       if f['tag']=='BODY':break
       observed.append(f)
       if f['id']=='reset':break
      page.keyboard.press('Shift+Tab');reverse=page.evaluate('document.activeElement.id')
      overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth')
      seq.append(dict(sector=sector,viewport=[w,h],percent=percent,observed=observed,reverse=reverse,overflow=overflow,ok=bool(observed) and observed[-1]['id']=='reset' and reverse=='save' and not overflow and all(x['visible'] and x['outline'] and x['unobscured'] for x in observed)))
      page.close()
 b.close()
(out/'results.json').write_text(json.dumps(results,indent=2));(out/'sequential.json').write_text(json.dumps(seq,indent=2));(out/'failures.json').write_text(json.dumps(fail,indent=2));print('journeys',len(results),'fail',len(fail),'sequential',sum(x['ok'] for x in seq),'/',len(seq));print(fail[:4])
if fail:raise SystemExit(1)
