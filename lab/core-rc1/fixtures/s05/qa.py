from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os
root=Path(__file__).resolve().parent
results=[]
def ck(name,ok):results.append({'check':name,'pass':bool(ok)})
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for d in 'wxy':
  for w in [1440,390,320]:
   for reduced in ['reduce','no-preference']:
    c=b.new_context(viewport={'width':w,'height':900 if w==1440 else 800},reduced_motion=reduced);page=c.new_page();page.set_default_timeout(3500);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));l=f'{d}/{w}/{reduced}'
    page.set_content((root/f'{d}.html').read_text());page.wait_for_timeout(100)
    ck(l+'/h1',page.locator('h1').count()==1);ck(l+'/width',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    ck(l+'/buttons width',page.evaluate("[...document.querySelectorAll('button')].filter(e=>e.getClientRects().length).every(e=>{const r=e.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1})"))
    if reduced=='reduce' and w in [1440,390]:page.screenshot(path=str(root/'evidence'/f'{d}-{w}.png'),full_page=True,animations='disabled')
    try:
     if d=='w':
      page.locator('[data-save="Órbita"]').click();ck(l+'/save',page.locator('[data-count]').inner_text()=='1');page.locator('[data-save="Órbita"]').click();ck(l+'/unique',page.locator('[data-count]').inner_text()=='1');page.locator('.remove').click();ck(l+'/remove',page.locator('.empty').is_visible())
     elif d=='x':
      page.locator('[data-node="1"]').click();ck(l+'/choose',page.locator('#detail-title').inner_text()=='Estrato');page.keyboard.press('ArrowRight');ck(l+'/keyboard',page.locator('#detail-title').inner_text()=='Órbita');page.locator('.save').click();page.locator('.save').click();ck(l+'/unique',page.locator('[data-count]').inner_text()=='1');page.locator('#open').click();ck(l+'/dialog',page.locator('dialog').is_visible());page.keyboard.press('Escape');ck(l+'/escape',not page.locator('dialog').is_visible() and page.locator('#open:focus').count()==1);page.locator('#open').click();page.locator('.remove').click();ck(l+'/remove',page.locator('.empty').is_visible());page.locator('.close').click()
     else:
      ck(l+'/initial bound',page.locator('#prev').is_disabled());page.locator('#next').click();ck(l+'/next',page.locator('#title').inner_text()=='Estrato.');page.locator('[data-frame="3"]').click();ck(l+'/last bound',page.locator('#next').is_disabled());page.keyboard.press('ArrowLeft');ck(l+'/keyboard',page.locator('#title').inner_text()=='Órbita.');page.locator('.save').click();page.locator('.save').click();ck(l+'/unique',page.locator('[data-count]').inner_text()=='1');page.locator('#archive').click();ck(l+'/drawer',page.locator('#collection').is_visible());page.locator('.remove').click();ck(l+'/remove',page.locator('.empty').is_visible());page.keyboard.press('Escape');ck(l+'/escape',not page.locator('#collection').is_visible() and page.locator('#archive:focus').count()==1)
    except Exception as e:ck(l+'/interaction '+str(e)[:250],False)
    ck(l+'/no exceptions',not errors)
    if reduced=='reduce':ck(l+'/reduced motion',page.evaluate("[...document.querySelectorAll('.art')].every(e=>getComputedStyle(e).animationName==='none'&&getComputedStyle(e).transform==='none')"))
    ck(l+'/storage fallback',page.locator('[role=status]').inner_text().endswith('Solo en esta sesión.'));c.close()
 b.close()
(root/'evidence'/'qa.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('PASS',sum(r['pass'] for r in results),'/',len(results));print('FAIL',[r['check'] for r in results if not r['pass']])
