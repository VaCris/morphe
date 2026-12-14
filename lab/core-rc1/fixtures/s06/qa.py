from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os,base64
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parent
results=[]
def ck(n,v):results.append({'check':n,'pass':bool(v)})
def embedded(name):
 s=(root/name).read_text().replace('<link rel="stylesheet" href="base.css">','<style>'+(root/'base.css').read_text()+'</style>')
 for a in ['data.js','common.js']:s=s.replace('<script src="'+a+'"></script>','<script>'+(root/a).read_text()+'</script>')
 for a,m in [('orbit.png','image/png'),('orbit.webm','video/webm')]:s=s.replace('"'+a+'"','"data:'+m+';base64,'+base64.b64encode((root/a).read_bytes()).decode()+'"')
 return s
for f in root.glob('*.html'):
 soup=BeautifulSoup(f.read_text(),'html.parser');ids=[i['id'] for i in soup.select('[id]')];ck(f.name+'/ids',len(ids)==len(set(ids)))
 for a in soup.select('a[href],script[src],link[href],video[src],img[src]'):
  link=a.get('href',a.get('src'));ck(f.name+'/target/'+link,link.startswith('#') or (root/link.split('?')[0]).is_file())
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox']);print('Chromium',b.version,flush=True)
 for d in ['z','aa','ab']:
  for w in [1440,768,390,320]:
   for mode in ['reduce','no-preference']:
    l=f'{d}/{w}/{mode}';c=b.new_context(viewport={'width':w,'height':900 if w>=768 else 800},reduced_motion=mode);page=c.new_page();page.set_default_timeout(2500);errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
    try:
     page.set_content(embedded(d+'.html'));ck(l+'/h1',page.locator('h1').count()==1);ck(l+'/width',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));ck(l+'/touch target',page.evaluate("[...document.querySelectorAll('button')].filter(e=>e.getClientRects().length).every(e=>e.getBoundingClientRect().height>=43.5)"))
     if d=='z':
      page.locator('.toggle').nth(0).focus();page.keyboard.press('Enter');ck(l+'/accordion',page.locator('#panel0').is_visible());page.locator('.toggle').nth(2).click();ck(l+'/exclusive',not page.locator('#panel0').is_visible() and page.locator('#panel2').is_visible());ck(l+'/detail link',page.locator('#panel2 a').get_attribute('href')=='trama-2.html');save=page.locator('#panel2 [data-save]')
     elif d=='aa':
      ck(l+'/no autoplay',page.locator('#film').evaluate('v=>v.paused'));ck(l+'/motion preference',page.locator('#poster').is_visible()==(mode=='reduce'))
      if mode=='no-preference':
       page.locator('#play').click();page.wait_for_function('document.querySelector("#film").currentTime>0.05',timeout=3500);ck(l+'/media decoded',page.locator('#film').evaluate('v=>v.videoWidth===640'));page.locator('#play').click();ck(l+'/pause',page.locator('#film').evaluate('v=>v.paused'))
      page.locator('[data-node="1"]').click();ck(l+'/change',page.locator('#title').inner_text()=='Estrato');page.locator('[data-node="2"]').click();ck(l+'/return',page.locator('#title').inner_text()=='Órbita');save=page.locator('#save')
     else:
      page.locator('[data-side="a"][data-choice="1"]').focus();page.keyboard.press('Enter');ck(l+'/choose A',page.locator('#title-a').inner_text()=='Estrato');page.locator('[data-side="b"][data-choice="3"]').click();ck(l+'/choose B',page.locator('#title-b').inner_text()=='Corte');page.locator('#swap').click();ck(l+'/swap',page.locator('#title-a').inner_text()=='Corte' and page.locator('#title-b').inner_text()=='Estrato');save=page.locator('#save-a')
     if mode=='reduce' and w in (1440,390):page.screenshot(path=str(root/'evidence'/f'{d}-{w}.png'),full_page=True,animations='disabled')
     save.click();save.click();ck(l+'/dedupe',page.locator('[data-count]').inner_text()=='1');ck(l+'/fallback',page.locator('.status').inner_text().endswith('Solo en esta sesión.'));page.locator('#archive').click();ck(l+'/dialog',page.locator('dialog').is_visible());page.keyboard.press('Escape');ck(l+'/escape focus',not page.locator('dialog').is_visible() and page.locator('#archive:focus').count()==1);page.locator('#archive').click();page.locator('.saved button').click();ck(l+'/empty',page.locator('.empty').is_visible());page.locator('#close').click();ck(l+'/no horizontal overflow after',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
     if mode=='reduce':ck(l+'/motion off',page.evaluate("[...document.querySelectorAll('.motion,.figure')].filter(e=>e.getClientRects().length).every(e=>getComputedStyle(e).transform==='none')"))
    except Exception as e:ck(l+'/exception '+str(e)[:220],False)
    ck(l+'/no page error',not errs);c.close()
  print(d,'done',flush=True)
 for i in range(4):
  page=b.new_page(viewport={'width':390,'height':800},reduced_motion='reduce');page.set_content(embedded(f'trama-{i}.html'));ck(f'detail {i}/heading',page.locator('h1').inner_text()==['Pliegue','Estrato','Órbita','Corte'][i]);page.locator('[data-save]').click();ck(f'detail {i}/save',page.locator('[data-count]').inner_text()=='1');ck(f'detail {i}/width',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.close()
 b.close()
(root/'evidence'/'qa.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('PASS',sum(r['pass'] for r in results),'/',len(results));print('FAIL',[r['check'] for r in results if not r['pass']])
