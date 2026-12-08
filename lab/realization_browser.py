"""Maintainer-only browser collector for explicit static realization contracts.

Use a LENS-checked bundle, not arbitrary sites or unreviewed code. The caller
owns snapshot provenance and pre/post integrity. No writes to source or RUN.
"""
import re
from pathlib import Path
from urllib.parse import quote
from importlib.metadata import version

from lab import realization

SCHEMA = 'MORPHE-realization-selectors-v1'
# Narrow, deliberately not the full CSS selector language. No pseudo-selectors,
# attribute selectors, lists, XPath, shadow traversal or Playwright extensions.
ATOM = r'(?:[A-Za-z][A-Za-z0-9_-]*|[.#][A-Za-z_][A-Za-z0-9_-]*)'
SELECTOR = re.compile(ATOM + r'(?: ' + ATOM + r'){0,3}')


def validate_selectors(contract, selectors):
    realization.validate_contract(contract)
    realization.exact(selectors, 'schema nav primary header heading composition', 'Selectors')
    realization.require(selectors['schema'] == SCHEMA, 'Unsupported selectors schema')
    names = [selectors[k] for k in ('nav', 'primary', 'header', 'heading')]
    composition = selectors['composition']
    realization.require((composition is None) == (contract['composition'] is None),
                        'Composition role mapping must match contract')
    if composition is not None:
        realization.exact(composition, 'wrapper copy media', 'Composition selectors')
        names.extend(composition[k] for k in ('wrapper', 'copy', 'media'))
    realization.require(all(isinstance(s, str) and 1 <= len(s) <= 160 and SELECTOR.fullmatch(s)
                            for s in names), 'Unsupported role selector')
    realization.require(len(set(names)) == len(names), 'Roles require distinct selectors')
    return selectors


OBSERVE = r'''({selectors:s, target}) => {
    const one = selector => {const all=document.querySelectorAll(selector); return all.length===1?all[0]:null};
    const rect = el => {const r=el.getBoundingClientRect();return {left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:r.width,height:r.height}};
    const visible = el => {
        if (!el || el.getBoundingClientRect().width<=0 || el.getBoundingClientRect().height<=0) return false;
        const own=getComputedStyle(el);
        if (own.visibility!=='visible') return false;
        for(let e=el;e;e=e.parentElement){const c=getComputedStyle(e);if(c.display==='none'||Number(c.opacity)===0||c.contentVisibility==='hidden')return false;}
        return true;
    };
    const box = selector => {
        const all=document.querySelectorAll(selector), el=all[0];
        return el?{rect:rect(el),display:visible(el)?getComputedStyle(el).display:'none',count:all.length}:null;
    };
    const nav=one(s.nav), a=one(s.primary), header=one(s.header), v=visualViewport;
    if(!nav||!a||!header||!v) throw Error('Navigation, primary and header roles must each match exactly one element');
    if(nav.tagName!=='NAV' || a.tagName!=='A') throw Error('Static NAV and A roles required');
    const navRect=rect(nav), links=[];
    const anchors=nav.querySelectorAll('a[href]');
    if(anchors.length>128) throw Error('Navigation inventory exceeds limit');
    for(const el of anchors){const r=rect(el);links.push({label:el.innerText.slice(0,200),href:el.getAttribute('href'),rect:r,within:visible(el)&&r.left>=Math.max(navRect.left,0)-1&&r.right<=Math.min(navRect.right,v.width)+1&&r.top>=Math.max(navRect.top,0)-1&&r.bottom<=Math.min(navRect.bottom,v.height)+1});}
    const r=rect(a), inView=visible(a)&&r.left>=-1&&r.top>=-1&&r.right<=v.width+1&&r.bottom<=v.height+1;
    const hit=inView?document.elementFromPoint(r.left+r.width/2,r.top+r.height/2):null;
    const t=one(target), heading=one(s.heading);
    const composition=s.composition;
    const split=composition?Object.fromEntries(Object.entries(composition).map(([k,sel])=>[k,box(sel)])):null;
    let parentage=null;
    if(composition){const w=one(composition.wrapper),c=one(composition.copy),m=one(composition.media);parentage=!!(w&&c&&m&&w!==c&&w!==m&&c!==m&&w.contains(c)&&w.contains(m)&&!c.contains(m)&&!m.contains(c));}
    const eligible=visible(a)&&a.getAttribute('href')===target&&!!t&&!!heading&&t.contains(heading)&&heading!==t&&/^H[1-6]$/.test(heading.tagName)&&!a.hasAttribute('download')&&(!a.getAttribute('target')||a.getAttribute('target')==='_self');
    return {visual_height:v.height,observations:{nav:navRect,links,primary:{rect:r,href:a.getAttribute('href')||'',fully_visible:inView,center_hit:!!hit&&a.contains(hit)},target_count:document.querySelectorAll(target).length,scroll_behavior:getComputedStyle(document.documentElement).scrollBehavior,reduced:matchMedia('(prefers-reduced-motion: reduce)').matches,split},role_checks:{nav_visible:visible(nav),header_visible:visible(header),links_visible:[...anchors].every(visible),parentage,activation_eligible:eligible}};
}'''

TARGET = r'''({selectors:s,target})=>{
    const all=document.querySelectorAll(s.heading), targets=document.querySelectorAll(target), headers=document.querySelectorAll(s.header);
    if(all.length!==1||targets.length!==1||headers.length!==1||!targets[0].contains(all[0]))return null;
    const e=all[0],r=e.getBoundingClientRect(),v=visualViewport;
    const b=Math.max(0,headers[0].getBoundingClientRect().bottom);
    const hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
    let shown=getComputedStyle(e).visibility==='visible';
    for(let a=e;a;a=a.parentElement){const c=getComputedStyle(a);if(c.display==='none'||Number(c.opacity)===0||c.contentVisibility==='hidden')shown=false;}
    return {top:r.top,bottom:r.bottom,left:r.left,right:r.right,header_bottom:b,visible_height:v.height,visible_width:v.width,scroll_y:scrollY,heading_visible:r.width>0&&r.height>0&&shown&&!!hit&&e.contains(hit)&&r.top>=b-1&&r.bottom<=v.height+1&&r.left>=-1&&r.right<=v.width+1};
}'''


def observe(page, contract, selectors):
    validate_selectors(contract, selectors)
    return page.evaluate(OBSERVE, {'selectors': selectors, 'target': contract['target']})


def activate(page, contract, selectors, initial):
    """Native same-document anchor only. No submissions or external links."""
    result = {'focused': False, 'stable': False}
    detail = {'eligible': initial['role_checks']['activation_eligible'], 'fragment_reached': False,
              'heading_hit_and_visible': False, 'reason': None}
    if not detail['eligible']:
        detail['reason'] = 'Internal anchor or heading mapping not eligible'
        return result, None, detail
    start = page.url
    a = page.locator(selectors['primary'])
    if a.count() != 1:
        detail['reason'] = 'Primary role changed before activation'
        return result, None, detail
    a.focus(timeout=3000)
    result['focused'] = a.evaluate('el=>el===document.activeElement')
    if not result['focused'] or page.url != start or not observe(page, contract, selectors)['role_checks']['activation_eligible']:
        detail['reason'] = 'Primary focus or mapping changed'
        return result, None, detail
    a.press('Enter', timeout=3000)
    page.wait_for_timeout(700)
    last, stable = None, 0
    for _ in range(12):
        value = page.evaluate('()=>[scrollX,scrollY]')
        stable = stable+1 if value == last else 0
        last = value
        if stable >= 3:
            break
        page.wait_for_timeout(100)
    result['stable'] = stable >= 3
    detail['fragment_reached'] = page.url == start + contract['target']
    target = page.evaluate(TARGET, {'selectors': selectors, 'target': contract['target']})
    detail['heading_hit_and_visible'] = bool(target and target['heading_visible'])
    return result, target, detail


def collect(data, contract, selectors, capture, executable=None):
    """Measure a reviewed in-memory LENS bundle. Caller checks source integrity."""
    validate_selectors(contract, selectors)
    from lab import lens
    from playwright.sync_api import sync_playwright
    realization.require(capture.is_dir() and not any(capture.iterdir()), 'Empty capture directory required')
    resources = {lens.ORIGIN+quote(name,safe='/'):(lens.TYPES[Path(name).suffix.lower()], value)
                 for name,value in data.items()}
    rows, extras, screenshots, errors, denied, unexpected = [], [], [], [], [], []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=executable, headless=True)
        try:
            runtime = {'chromium': browser.version, 'playwright': version('playwright'),
                       'delivery': 'intercepted_local_bundle'}
            for w,h in contract['viewports']:
                ctx = browser.new_context(viewport={'width':w,'height':h},is_mobile=w<600,has_touch=w<600,
                    device_scale_factor=1,offline=True,service_workers='block',accept_downloads=False,reduced_motion='reduce')
                try:
                    def route_request(route):
                        item=resources.get(route.request.url)
                        if route.request.method=='GET' and item:
                            route.fulfill(status=200,content_type=item[0],body=item[1],headers={'Content-Security-Policy':lens.CSP})
                        else:
                            denied.append({'method':route.request.method,'url':route.request.url});route.abort()
                    def websocket(ws):
                        denied.append({'method':'WEBSOCKET','url':ws.url});ws.close()
                    ctx.route('**/*',route_request);ctx.route_web_socket('**/*',websocket)
                    page=ctx.new_page();page.set_default_timeout(3000)
                    page.on('pageerror',lambda e:errors.append(str(e)))
                    def popup(popup_page):
                        unexpected.append('popup');popup_page.close()
                    page.on('popup',popup)
                    def dialog(d):
                        unexpected.append('dialog');d.dismiss()
                    page.on('dialog',dialog)
                    page.on('download',lambda d:unexpected.append('download'))
                    page.goto(lens.ORIGIN+'index.html',wait_until='load',timeout=5000)
                    realization.require(page.url==lens.ORIGIN+'index.html','Unexpected initial URL')
                    geometry=page.evaluate(lens.GEOMETRY)
                    initial=observe(page,contract,selectors)
                    def shot(state):
                        raw=page.screenshot(animations='disabled',timeout=5000)
                        name=f'{w}x{h}-{state}.png'
                        with (capture/name).open('xb') as f:f.write(raw)
                        screenshots.append({'file':name,'sha256':lens.digest(raw),'viewport':[w,h],'state':state})
                    shot('initial')
                    activation,target,detail=activate(page,contract,selectors,initial)
                    realization.require(page.url in (lens.ORIGIN+'index.html',lens.ORIGIN+'index.html'+contract['target']), 'Unexpected navigation')
                    shot('target')
                    rows.append({'viewport':[w,h],'geometry':geometry,'observations':initial['observations'],
                                 'target':target,'activation':activation,'visual_height':initial['visual_height']})
                    extras.append({'viewport':[w,h],**initial['role_checks'],'activation':detail})
                finally:ctx.close()
        finally:browser.close()
    evaluated=realization.evaluate(contract,rows)
    supplemental=[]
    for e in extras:
        def check(ident,ok):supplemental.append({'viewport':e['viewport'],'id':ident,'status':'pass' if ok else 'fail'})
        check('visible_navigation_inventory',e['nav_visible'] and e['header_visible'] and e['links_visible'])
        if contract['composition'] is not None:check('composition_parentage',e['parentage'])
        check('native_fragment_reached',e['activation']['eligible'] and e['activation']['fragment_reached'])
        check('target_heading_hit',e['activation']['heading_hit_and_visible'])
    passed=evaluated['outcome']=='pass' and all(c['status']=='pass' for c in supplemental) and not errors and not denied and not unexpected
    return {'schema':'MORPHE-realization-browser-v1','outcome':'pass' if passed else 'fail',
            'completion_allowed':False,'write_authorized':False,'runtime':runtime,
            'bundle_sha256':{n:lens.digest(v) for n,v in data.items()},'contract':contract,'selectors':selectors,
            'measurements':rows,'role_observations':extras,'evaluation':evaluated,'collector_checks':supplemental,
            'screenshots':screenshots,'page_errors':errors,'denied_requests':denied,'unexpected_events':unexpected,
            'limits':['Reviewed static native-anchor marketing pages only. All initial nav links are expected visible; no collapsed-menu contract.',
                      'Direct focus + Enter is not full keyboard traversal. One center hit is not a complete occlusion check.',
                      'Computed root scroll-behavior is not comprehensive reduced-motion compliance.',
                      'Trusted local bundle only. CSP and offline delivery are not an OS sandbox; caller must verify pre/post snapshot.',
                      'No creative quality or repair approval.']}


def collect_checked(project, run, contract, selectors, capture, executable=None, expected_integrity=None):
    """LENS-bound read-only entry; never treat a modified bundle as checked."""
    from lab import lens
    lens.directory(capture, private=True)
    lens.separate(capture, project)
    lens.separate(capture, run)
    lens.separate(capture, Path(__file__).resolve().parents[1])
    data, before = lens.snapshot(project, run)
    realization.require(expected_integrity is None or before == expected_integrity,
                        'Checked snapshot differs from pinned integrity')
    try:
        report = collect(data, contract, selectors, capture, executable)
    finally:
        after_data, after = lens.snapshot(project, run)
        realization.require(after == before and after_data == data,
                            'Source or RUN changed during collection')
    report.update(integrity=before, integrity_unchanged=True, evidence_scope='checked_original')
    return report
