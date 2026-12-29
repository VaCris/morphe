"""Bounded real Chromium test; source image identity reviewed separately in lab."""
import json,sys,threading,functools,traceback
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from contextual_linkage import axis_gap,branch_gap,photo_gap,action_gap
ROOT=Path(__file__).resolve().parent/'f430-fixtures'
WIDTHS=(320,390,600,768,960,1023,1440)
CASES={'aeris':['zero','one','two','peak'],'semilla':['reserve','distribute','review'],'caliza':['cream','green','clay']}
AX=dict(unit='granos/m³',notation={'decimal':',','group':'.','group_size':3},transform='linear',direction_label='Escala lineal discontinua · aumenta de izquierda a derecha',break_label='Tramo no representado: 5–100 granos/m³. Números sobre las marcas: observaciones.',segments=[dict(domain=[0,5],range=[0,.55]),dict(domain=[100,1000],range=[.65,1])],items=[dict(id=i,name=i,raw=v,label=l+' granos/m³') for i,v,l in [('zero',0,'0'),('one',1.5,'1,5'),('two',1.5,'1,5'),('peak',1000,'1.000')]])
NODES={'origin':'Origen','intake':'Ingreso','reserve':'Resguardo','distribute':'Distribución','review':'Revisión'}
EDGES=[['origin','intake'],['intake','reserve'],['intake','distribute'],['intake','review']]
BR=dict(nodes=NODES,edges=EDGES,routes={i:['origin','intake',i] for i in CASES['semilla']})
PH=dict(natural=[1000,667],subjects={'cream':[.052,.267,.27,.43],'green':[.367,.267,.27,.43],'clay':[.683,.267,.27,.43]})
OBS="""() => {
const q=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)], rect=e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]}, visible=e=>!!e&&e.getClientRects().length>0&&getComputedStyle(e).visibility!=='hidden', center=e=>{let r=rect(e);return [r[0]+r[2]/2,r[1]+r[3]/2]};
const selected=q('.choice[aria-pressed=true]'), id=selected?.dataset.id||null, status=q('#status').textContent, confirmed=status.startsWith('Guardado:')?id:null;
let out={id,confirmed,status,detail:q('#detail').textContent,confirm:q('#confirm').disabled,reset:q('#reset').disabled,overflow:document.documentElement.scrollWidth>innerWidth+1,focus:document.activeElement?.dataset.id||document.activeElement?.id||null,action:[rect(q('#detail')),rect(q('#confirm'))],cueText:selected?getComputedStyle(selected.querySelector('.code'),'::after').content:null};
if(q('.track')){let t=rect(q('.track')), a=rect(q('[data-segment="0"]')),b=rect(q('[data-segment="1"]'));out.axis={direction:'right',direction_label:q('#direction').textContent,direction_visible:visible(q('#direction')),unit:q('.visual h2').textContent,transform:q('#direction').textContent.includes('lineal')?'linear':'unknown',start:[a[0],a[1]+1],end:[b[0]+b[2],b[1]+1],breaks:[{start:[a[0]+a[2],a[1]+1],end:[b[0],b[1]+1],label:q('#break').textContent,visible:visible(q('#break'))&&visible(q('.gap-symbol'))}],marks:all('.mark').map((m,i)=>({ids:m.dataset.ids.split(','),center:center(m),label:all('.tick')[i].textContent+' granos/m³',count:Number(all('.count')[i].textContent),count_visible:visible(all('.count')[i]),active:m.classList.contains('active')})),selected:id,result:id,non_color_cue:!!selected&&out.cueText.includes('✓'),selectable_ids:all('.choice').map(e=>e.dataset.id)}}
if(q('.diagram')){let labels=Object.fromEntries(all('[data-node]').map(e=>[e.dataset.node,e.querySelector('text').textContent])), reverse=Object.fromEntries(Object.entries(labels).map(([k,v])=>[v,k])), rt=q('#route-text').textContent, paths=all('[data-edge]');let geometry=paths.every(p=>{let [a,b]=p.dataset.edge.split(','), nodes=all('[data-node]').map(e=>[e.dataset.node,e.querySelector('rect').getBBox()]),length=p.getTotalLength();if(!length||p.getAttribute('marker-end')!=='url(#arrow)'||q('#arrow').getAttribute('orient')!=='auto')return false;let inside=(pt,r,eps)=>pt.x>r.x+eps&&pt.x<r.x+r.width-eps&&pt.y>r.y+eps&&pt.y<r.y+r.height-eps;let boundary=(pt,r)=>pt.x>=r.x-.1&&pt.x<=r.x+r.width+.1&&pt.y>=r.y-.1&&pt.y<=r.y+r.height+.1&&!inside(pt,r,.1);if(!boundary(p.getPointAtLength(0),nodes.find(n=>n[0]===a)[1])||!boundary(p.getPointAtLength(length),nodes.find(n=>n[0]===b)[1]))return false;for(let t=1;t<40;t++)if(nodes.some(n=>inside(p.getPointAtLength(length*t/40),n[1],.5)))return false;return true});out.geometry=geometry;out.branch={selected:id,confirmed,edges:paths.map(e=>e.dataset.edge.split(',')),text_edges:q('.diagram').getAttribute('aria-label')==='Origen a ingreso; ingreso a resguardo, distribución o revisión'?[['origin','intake'],['intake','reserve'],['intake','distribute'],['intake','review']]:[],labels,highlighted:paths.filter(e=>e.classList.contains('active')).map(e=>e.dataset.edge.split(',')),route_text:id?rt.split(' → ').map(v=>reverse[v]):[],preview_explicit:rt.includes('ninguna seleccionada'),non_color_cue:!!selected&&out.cueText.includes('✓')} }
if(q('.photo')){let img=q('.photo'),f=rect(q('.photo-stage')),r=rect(img),n=[img.naturalWidth,img.naturalHeight],s=Math.min(r[2]/n[0],r[3]/n[1]),w=n[0]*s,h=n[1]*s,cue=q('.cue');out.photo={frame:f,painted:[r[0]+(r[2]-w)/2,r[1]+(r[3]-h)/2,w,h],natural:n,fit:getComputedStyle(img).objectFit,decoded:img.complete&&n[0]>0,identity_reviewed:img.getAttribute('alt')==='Tres muestras de izquierda a derecha: crema, verde y arcilla',visible_subjects:q('figcaption').textContent==='Crema · Verde · Arcilla'?['cream','green','clay']:[],selected:id,cue:cue.hidden?null:rect(cue),cue_id:cue.dataset.id||null,non_color_cue:!cue.hidden&&getComputedStyle(cue,'::after').content.includes('✓')};out.mediaError=visible(q('.media-error'))}
return out;
}"""
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def check(p,case,state,i):
    o=p.evaluate(OBS)
    assert not o['overflow'],('overflow',case,state,i)
    assert o['id']==i and o['confirmed']==(i if state=='confirmed' else None),('state',o)
    assert o['confirm']==(i is None or state=='confirmed') and o['reset']==(i is None),('controls',o)
    if i:
        choice=p.locator('[data-id="'+i+'"]')
        assert choice.locator('span').first.inner_text().split(' — ')[0] in o['detail']
        assert choice.locator('.code').inner_text() in o['detail']
        assert o['status'].startswith('Guardado:' if state=='confirmed' else 'Seleccionado:')
        assert o['cueText'] and '✓' in o['cueText']
    else:assert o['status']=='Sin selección'
    if case=='aeris':
        if i:assert not axis_gap(AX,o['axis'],i),('axis',axis_gap(AX,o['axis'],i),o)
        else:assert not any(m['active'] for m in o['axis']['marks'])
    elif case=='semilla':
        assert o['geometry'],('geometry',o)
        o['branch']['state']=state
        assert not branch_gap(BR,o['branch'],state,i),('branch',o)
    else:
        assert not photo_gap(PH,o['photo'],i),('photo',photo_gap(PH,o['photo'],i),o)
        if i:
            assert not action_gap({'max_detail_action':64},dict(detail=o['action'][0],action=o['action'][1],focus_preserved=state=='confirmed' or o['focus']==i,context_preserved=o['id']==i)),('action',o)
    return o
def go(p,base,case,long=False):
    p.goto(base+'/?sector='+case+('&long=1' if long else ''))
    if long:p.evaluate("document.documentElement.style.fontSize='200%'")
    p.evaluate("async()=>{await document.fonts.ready;await window.altReady;if(document.querySelector('.photo'))await document.querySelector('.photo').decode()}")
def activate(p,sel,mode):
    loc=p.locator(sel)
    if mode=='touch':loc.tap()
    elif mode=='pointer':loc.click()
    else:
        for _ in range(20):
            if loc.evaluate('(e)=>e===document.activeElement'):break
            p.keyboard.press('Tab')
        else:raise AssertionError('Keyboard cannot reach '+sel)
        p.keyboard.press('Enter')
def main(out):
    out.mkdir(parents=True,exist_ok=True);rows=[];errors=[]
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_port)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            for width in WIDTHS:
                for mode in ('pointer','keyboard','touch'):
                    for case,ids in CASES.items():
                        ctx=browser.new_context(viewport={'width':width,'height':900},has_touch=mode=='touch',reduced_motion='reduce');p=ctx.new_page()
                        try:
                            go(p,base,case);check(p,case,'initial',None)
                            for i in ids:
                                activate(p,'[data-id="'+i+'"]',mode);s=check(p,case,'selected',i)
                                if mode=='pointer' and width in (390,1440):p.screenshot(path=str(out/f'{case}-{width}-{i}.png'),full_page=True,animations='disabled')
                                activate(p,'#confirm',mode);c=check(p,case,'confirmed',i)
                                activate(p,'#reset',mode);r=check(p,case,'restored',None)
                                assert r['focus']==ids[0],('reset focus',r)
                                rows.append(dict(case=case,width=width,mode=mode,id=i,selected=s,confirmed=c,restored=r))
                        except Exception as exc:errors.append(dict(case=case,width=width,mode=mode,error=str(exc),trace=traceback.format_exc()))
                        finally:ctx.close()
            stress=[]
            for width in WIDTHS:
                for case,ids in CASES.items():
                    ctx=browser.new_context(viewport={'width':width,'height':900});p=ctx.new_page()
                    try:
                        go(p,base,case,True);check(p,case,'initial',None);activate(p,'[data-id="'+ids[-1]+'"]','keyboard');check(p,case,'selected',ids[-1]);activate(p,'#confirm','keyboard');check(p,case,'confirmed',ids[-1]);activate(p,'#reset','keyboard');check(p,case,'restored',None);stress.append([case,width])
                    except Exception as exc:errors.append(dict(case=case,width=width,mode='stress',error=str(exc),trace=traceback.format_exc()))
                    finally:ctx.close()
            reflow=[]
            for case,ids in CASES.items():
                ctx=browser.new_context(viewport={'width':1440,'height':900});p=ctx.new_page()
                try:
                    go(p,base,case);activate(p,'[data-id="'+ids[0]+'"]','pointer');check(p,case,'selected',ids[0])
                    for w in (390,1440):
                        p.set_viewport_size({'width':w,'height':900});p.wait_for_timeout(80);check(p,case,'selected',ids[0])
                    reflow.append(case)
                except Exception as exc:errors.append(dict(case=case,mode='reflow',error=str(exc),trace=traceback.format_exc()))
                finally:ctx.close()
            ctx=browser.new_context(viewport={'width':390,'height':900});p=ctx.new_page();p.route('**/terrazzo.webp',lambda r:r.abort());p.goto(base+'/?sector=caliza');p.locator('.media-error').wait_for(state='visible');activate(p,'[data-id="green"]','pointer');o=p.evaluate(OBS);assert o['mediaError'] and o['photo']['cue'] is None and o['id']=='green';activate(p,'#confirm','pointer');assert p.evaluate(OBS)['confirmed']=='green';ctx.close();browser.close()
            report=dict(rows=rows,cycles=len(rows),state_checks=3*len(rows),stress=stress,reflow=reflow,image_failure=True,errors=errors)
            (out/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
            if errors:print(json.dumps(errors[:3],ensure_ascii=False));raise SystemExit(f'FAIL {len(errors)} sessions')
            assert len(rows)==210 and len(stress)==21 and len(reflow)==3
            print('PASS F4.30 Chromium: 210 cycles, 630 states, 21 stress, 3 reflow, image failure')
    finally:server.shutdown()
if __name__=='__main__':main(Path(sys.argv[1]))
