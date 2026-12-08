"""Optional rendered diagnostic observations; no mutations or causal verdicts."""
# Re-observe the current state, including intermediate ancestors. Do not use a
# guessed selector to relocate a clipping candidate from a historical report.
DIAGNOSTICS = """({width, overflow, clipping}) => {
    const properties = ['display','position','boxSizing','width','minWidth','maxWidth',
        'height','marginLeft','marginRight','marginTop','marginBottom','paddingLeft',
        'paddingRight','overflowX','overflowY','objectFit','aspectRatio','transform',
        'flexShrink','gridTemplateColumns','containerType'];
    const describe = el => {
        const r = el.getBoundingClientRect(), s = getComputedStyle(el);
        return {tag:el.tagName.toLowerCase(), id:el.id.slice(0,120),
            class_name:(el.getAttribute('class') || '').slice(0,160),
            rect:{left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:r.width,height:r.height},
            client_width:el.clientWidth,scroll_width:el.scrollWidth,
            style:Object.fromEntries(properties.map(k=>[k,String(s[k]).slice(0,160)]))};
    };
    const chain = (el, stop=null) => {
        const entries = [];
        let p = el;
        while (p && entries.length < 8) {
            entries.push(describe(p));
            if (p===stop) return {entries,truncated:false};
            p=p.parentElement;
        }
        return {entries,truncated:!!p};
    };
    const nodes = document.querySelectorAll('body *');
    const clips = [], edges = [];
    let clipCount=0, edgeCount=0;
    for(let i=0;i<Math.min(nodes.length,5000);i++) {
        const el=nodes[i], r=el.getBoundingClientRect(), s=getComputedStyle(el);
        if(!r.width || !r.height || ['hidden','collapse'].includes(s.visibility)) continue;
        if(clipping && el.matches('img,svg,button,input,select,textarea,a,td,th,h1,h2,h3,p,span')) {
            for(let p=el.parentElement;p;p=p.parentElement) {
                const ps=getComputedStyle(p), pr=p.getBoundingClientRect();
                const left=pr.left+p.clientLeft, top=pr.top+p.clientTop;
                const right=left+p.clientWidth, bottom=top+p.clientHeight;
                const x=['hidden','clip'].includes(ps.overflowX) &&
                    (r.left<left-1 || r.right>right+1);
                const y=['hidden','clip'].includes(ps.overflowY) &&
                    (r.top<top-1 || r.bottom>bottom+1);
                if(x || y) {
                    clipCount++;
                    if(clips.length<8) clips.push({element:describe(el), clipping_ancestor:describe(p),
                        ancestor_chain:chain(el,p), outside_px:{
                            left:Math.max(0,left-r.left),right:Math.max(0,r.right-right),
                            top:Math.max(0,top-r.top),bottom:Math.max(0,r.bottom-bottom)}, x,y});
                    break;
                }
            }
        }
        if(overflow && (r.left < -1 || r.right > width+1)) {
            // Suppress descendants contained by an internal scroll/clip boundary.
            // Its own box is considered independently if it crosses the viewport.
            let contained=false;
            for(let p=el.parentElement;p;p=p.parentElement) {
                if(p===document.body || p===document.documentElement) continue;
                const ps=getComputedStyle(p), pr=p.getBoundingClientRect();
                if(['auto','scroll','hidden','clip'].includes(ps.overflowX) &&
                   pr.left>=-1 && pr.right<=width+1) {contained=true;break;}
            }
            if(!contained) {
                edgeCount++;
                if(edges.length<8) edges.push({element:describe(el),ancestor_chain:chain(el),
                    outside_px:{left:Math.max(0,-r.left),right:Math.max(0,r.right-width)}});
            }
        }
    }
    return {nodes:nodes.length,scanned:Math.min(nodes.length,5000),
        root:describe(document.documentElement),body:describe(document.body),
        clipping_count:clipCount,clipping_samples:clips,
        edge_count:edgeCount,edge_samples:edges,
        requested_width:width,layout_width:innerWidth,document_width:document.documentElement.scrollWidth};
}"""


def selection_issues(check):
    """Explain the exact exclusive native button contract, not all ARIA patterns."""
    if check is None or check['status'] != 'fail':
        return []
    issues = []
    for label, observed in check['observed'].items():
        expected = 'true' if label == check['expected'] else 'false'
        if observed is None:
            issues.append({'control': label, 'issue': 'missing_duplicate_or_hidden'})
            continue
        if not observed['native']:
            issues.append({'control': label, 'issue': 'not_native_button'})
        if observed['pressed'] != expected:
            issues.append({'control': label, 'issue': 'pressed_mismatch',
                           'observed': observed['pressed'], 'expected': expected})
        if observed['selected'] is not None:
            issues.append({'control': label, 'issue': 'unexpected_aria_selected',
                           'observed': observed['selected'], 'expected': None})
    return issues


def collect(page, width, geometry, checks, prefix):
    selected = next((x for x in checks if x['id'] == prefix + '.selection'), None)
    overflow = any(x['id'] in (prefix + '.overflow', prefix + '.viewport')
                   and x['status'] == 'fail' for x in checks)
    clipping = geometry['clipping_count'] > 0
    result = {'schema': 'LENS-diagnosis-v1', 'selection_issues': selection_issues(selected),
              'geometry': None, 'causal_status': 'not_established',
              'limits': ['Computed styles and rectangles are observations, not matched CSS declarations.',
                         'Edge and clipping samples are bounded candidates, not proven causes.',
                         'No counterfactual style changes or source writes were performed.']}
    if overflow or clipping:
        result['geometry'] = page.evaluate(DIAGNOSTICS,
                                           {'width': width, 'overflow': overflow, 'clipping': clipping})
    return result
