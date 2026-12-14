"""Controlled typography specimen: real Chromium; same copy, size, weight and container."""
import argparse
import hashlib
import html
import json
from pathlib import Path

FAMILIES = ['Inter Display','Noto Sans Display Condensed','Cabin','Liberation Serif']
COPY = ['A new way to build digital products.', 'Software designed around your work.', 'We design and develop systems that connect processes, people and decisions.']


def specimen(family, copy):
    safe_family = family.replace('"','').replace('<','').replace('>','')
    if not safe_family or any(c in safe_family for c in (';', '{', '}', '\\')):
        raise ValueError('invalid font family')
    title, heading, body = (html.escape(s) for s in copy)
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Typography specimen</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#fff;color:#001050;font:16px/1.55 Inter,Arial,sans-serif}}main{{max-width:1040px;margin:auto;padding:clamp(24px,5vw,72px)}}h1,h2{{font-family:"{safe_family}",Arial,sans-serif;font-weight:700;letter-spacing:-.025em;overflow-wrap:normal;margin:0;line-height:1.05}}h1{{font-size:clamp(40px,6vw,86px)}}h2{{font-size:clamp(29px,3.5vw,50px)}}p{{max-width:52ch;margin:18px 0 0}}section{{border-top:1px solid #ccd2df;padding:28px 0;margin-top:34px}}small{{display:block;color:#506080;margin-bottom:18px}} </style><main><small>{html.escape(family)} · 700 / Inter 400</small><h1>{title}</h1><section><h2>{heading}</h2><p>{body}</p></section></main></html>'''


JS = r'''()=>{const selectors=['h1','h2','p'];return selectors.map(s=>{const e=document.querySelector(s),b=e.getBoundingClientRect(),c=getComputedStyle(e),r=document.createRange();r.selectNodeContents(e);const rects=[...r.getClientRects()].filter(x=>x.width>0&&x.height>0);const lines=[];for(const a of rects){let row=lines.find(x=>Math.abs(x.y-a.y)<1);if(!row){row={y:a.y,left:a.left,right:a.right};lines.push(row)}else{row.left=Math.min(row.left,a.left);row.right=Math.max(row.right,a.right)}}return {selector:s,text:e.textContent,font_size:parseFloat(c.fontSize),weight:c.fontWeight,box_width:b.width,box_height:b.height,line_count:lines.length,line_widths:lines.map(x=>+(x.right-x.left).toFixed(2)),overflow:rects.some(x=>x.left<b.left-1||x.right>b.right+1)}})}'''


def run(out, chromium=None, families=FAMILIES, copy=COPY):
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True,exist_ok=True)
    results=[]
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=chromium,headless=True)
        for i,family in enumerate(families,1):
            source=specimen(family,copy)
            source_path=out/f'TYPE-{i}.html'
            source_path.write_text(source,encoding='utf-8')
            for width in (1440,390):
                page=b.new_page(viewport={'width':width,'height':900 if width==1440 else 844},reduced_motion='reduce',device_scale_factor=1)
                page.route('**/*',lambda r:r.abort() if r.request.url.startswith(('http:','https:')) else r.continue_())
                page.set_content(source)
                page.evaluate('document.fonts.ready')
                metrics=page.evaluate(JS)
                cdp=page.context.new_cdp_session(page)
                cdp.send('DOM.enable');cdp.send('CSS.enable')
                root=cdp.send('DOM.getDocument')['root']['nodeId']
                for m in metrics:
                    node=cdp.send('DOM.querySelector',{'nodeId':root,'selector':m['selector']})['nodeId']
                    m['platform_fonts']=cdp.send('CSS.getPlatformFontsForNode',{'nodeId':node})['fonts']
                path=out/f'TYPE-{i}-{width}.png'
                page.screenshot(path=str(path),full_page=True,animations='disabled')
                results.append({'family_requested':family,'viewport':width,'html':source_path.name,'html_sha256':hashlib.sha256(source_path.read_bytes()).hexdigest(),'capture':path.name,'capture_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'metrics':metrics,'page_overflow':page.evaluate('document.documentElement.scrollWidth>innerWidth')})
                page.close()
        version=b.version
        b.close()
    report={'schema':'morphe.typography-lab/1','browser':version,'conditions':'Local platform fonts only; inspect CDP font usage for fallback. Fixed CSS and copy per viewport. No aesthetic winner.','results':results}
    (out/'typography.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',required=True,type=Path);p.add_argument('--chromium')
    p.add_argument('--family',action='append')
    p.add_argument('--copy-json',type=Path,help='Private JSON array of title, heading and body strings')
    a=p.parse_args()
    copy=json.loads(a.copy_json.read_text()) if a.copy_json else COPY
    if not isinstance(copy,list) or len(copy)!=3 or not all(isinstance(x,str) and x.strip() for x in copy):
        p.error('copy must contain three nonempty strings')
    run(a.output,a.chromium,a.family or FAMILIES,copy)
