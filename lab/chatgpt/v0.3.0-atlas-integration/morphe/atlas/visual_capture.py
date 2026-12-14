"""Collect trusted local HTML geometry and actual platform fonts in Chromium. No remote loads."""
import argparse
import hashlib
import json
from pathlib import Path

JS=r'''()=>{const root=document.querySelector('main')||document.body;
const box=e=>{const r=e.getBoundingClientRect();return {x:r.x+scrollX,y:r.y+scrollY,w:r.width,h:r.height}};
const visible=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&e.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})&&!e.closest('[hidden]')};
const text=e=>e.innerText.trim().replace(/\s+/g,' ');
const headings=[...document.querySelectorAll('h1,h2,h3')].filter(visible).map(e=>{const s=getComputedStyle(e);return {tag:e.tagName.toLowerCase(),text:text(e),...box(e),size:parseFloat(s.fontSize),weight:s.fontWeight,family:s.fontFamily,align:s.textAlign,color:s.color,lineHeight:s.lineHeight}});
const sections=[...root.children].filter(e=>visible(e)&&!['SCRIPT','STYLE','DIALOG'].includes(e.tagName)).map(e=>{const q=e.querySelector('h1,h2,h3');return {id:e.id,tag:e.tagName.toLowerCase(),heading:q?text(q):'',...box(e),bg:getComputedStyle(e).backgroundColor,words:text(e).split(/\s+/).filter(Boolean).length}});
const images=[...document.images].filter(visible).map(e=>({alt:e.alt,...box(e),loaded:e.complete&&e.naturalWidth>0,natural:[e.naturalWidth,e.naturalHeight]}));
const backgrounds=[...root.querySelectorAll('*')].filter(visible).filter(e=>getComputedStyle(e).backgroundImage.includes('url(')).map(e=>({tag:e.tagName.toLowerCase(),id:e.id,...box(e)}));
return {viewport:[innerWidth,innerHeight],page:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],headings,sections,images,background_image_boxes:backgrounds,body_font:getComputedStyle(document.body).fontFamily,words:text(document.body).split(/\s+/).filter(Boolean).length}}'''

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def run(paths,out,chromium=None,widths=(1440,390)):
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True,exist_ok=True);results=[]
    if len({p.name for p in paths})!=len(paths): raise ValueError('distinct filenames required')
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=chromium,headless=True)
        for path in paths:
            raw=path.read_bytes();h=hashlib.sha256(raw).hexdigest()
            for width in widths:
                page=browser.new_page(viewport={'width':width,'height':900 if width>=1000 else 844},reduced_motion='reduce',device_scale_factor=1)
                blocked=[];errors=[]
                def route(r):
                    if r.request.url.startswith(('data:','blob:','about:')): r.continue_()
                    else: blocked.append(r.request.url);r.abort()
                page.route('**/*',route);page.on('pageerror',lambda e:errors.append(str(e)))
                page.set_content(raw.decode('utf-8'),wait_until='load',timeout=20000)
                page.evaluate("async()=>{for(const i of document.images)i.loading='eager';await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));}")
                details=page.evaluate(JS)
                cdp=page.context.new_cdp_session(page);cdp.send('DOM.enable');cdp.send('CSS.enable')
                root=cdp.send('DOM.getDocument')['root']['nodeId'];fonts={}
                for selector in ('h1','h2','p'):
                    fonts[selector]=[cdp.send('CSS.getPlatformFontsForNode',{'nodeId':n})['fonts'] for n in cdp.send('DOM.querySelectorAll',{'nodeId':root,'selector':selector})['nodeIds']]
                details.update(platform_fonts=fonts,blocked_remote_urls=sorted(set(blocked)),js_errors=errors)
                capture=out/f'{path.stem}-{width}.png';page.screenshot(path=str(capture),full_page=True,animations='disabled')
                results.append({'file':path.name,'sha256':h,'width':width,'capture':capture.name,'capture_sha256':sha(capture),'details':details,'overflow':details['page'][0]>width})
                page.close()
        version=browser.version;browser.close()
    data={'schema':'morphe.visual-analysis/0.1','browser':version,'conditions':'Trusted standalone HTML; all remote and file requests blocked, reduced motion, initial state. Geometry is not perceptual salience. Font records are observed CDP glyph usage; check fallback.','results':results}
    (out/'visual.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    return data

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('html',nargs='+',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--chromium');p.add_argument('--width',action='append',type=int)
    a=p.parse_args();run(a.html,a.output,a.chromium,tuple(a.width or (1440,390)))
