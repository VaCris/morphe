from playwright.sync_api import sync_playwright
from pathlib import Path
import json,threading,http.server,functools
root=Path(__file__).resolve().parent; server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)));threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
results=[]
def ck(name,cond):results.append({'check':name,'pass':bool(cond)})
with sync_playwright() as p:
 b=p.chromium.launch()
 for v in 'tuv':
  for w in [1440,390,320]:
   c=b.new_context(viewport={'width':w,'height':900 if w==1440 else 800},reduced_motion='reduce');page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));prefix=f'{v}/{w}'
   for r in ['index','explorar','seleccion']:
    res=page.goto(f'{base}/{v}/{r}.html');ck(f'{prefix}/{r} HTTP',res.status==200);ck(f'{prefix}/{r} overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'));ck(f'{prefix}/{r} h1',page.locator('h1').count()==1);ck(f'{prefix}/{r} nav current',page.locator('nav a[aria-current=page]').count()==1)
    if w in [1440,390]: page.screenshot(path=str(root/'evidence'/f'{v}-{r}-{w}.png'),full_page=True)
   page.goto(f'{base}/{v}/index.html');page.locator('.hero .primary').click();page.wait_for_url('**/explorar.html');ck(prefix+'/navigate explore',page.url.endswith('/explorar.html'))
   page.locator('#choose').click();ck(prefix+'/open',page.locator('#choices').is_visible());ck(prefix+'/focus option',page.locator('#choices button:focus').count()==1);page.keyboard.press('Escape');ck(prefix+'/escape',not page.locator('#choices').is_visible() and page.locator('#choose:focus').count()==1)
   page.locator('#choose').click();page.locator('[data-choice="2"]').click();ck(prefix+'/choose',page.locator('#figure').inner_text()=='03 — 04');ck(prefix+'/pressed',page.locator('[data-choice="2"]').get_attribute('aria-pressed')=='true');ck(prefix+'/chosen overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
   page.locator('#choose').click();
   if w in [1440,390]: page.screenshot(path=str(root/'evidence'/f'{v}-menu-{w}.png'),full_page=True)
   page.keyboard.press('Escape');page.locator('#save').click();ck(prefix+'/save feedback','guardada' in page.locator('#status').inner_text());page.locator('#save').click();ck(prefix+'/no duplicates','ya está' in page.locator('#status').inner_text());page.locator('.text-link').click();page.wait_for_url('**/seleccion.html');ck(prefix+'/persist',page.locator('.saved').count()==1);page.reload();ck(prefix+'/reload',page.locator('.saved').count()==1);page.locator('.saved button').click();ck(prefix+'/remove',page.locator('.saved').count()==0 and page.locator('.empty').is_visible());ck(prefix+'/reduced motion',page.evaluate("getComputedStyle(document.querySelector('main')).animationName==='none'"));
   if w<761:
    page.locator('.nav-toggle').click();ck(prefix+'/mobile nav',page.locator('nav').is_visible());page.keyboard.press('Escape');ck(prefix+'/mobile nav escape',not page.locator('nav').is_visible())
   ck(prefix+'/no JS errors',not errors);c.close()
 b.close()
server.shutdown();(root/'evidence'/'qa.json').write_text(json.dumps(results,indent=2,ensure_ascii=False));print('PASS',sum(r['pass'] for r in results),'/',len(results));print('FAIL',[r for r in results if not r['pass']]);
