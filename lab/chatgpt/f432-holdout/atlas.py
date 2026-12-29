import pathlib,json,hashlib,zipfile,re,sys,tempfile
from decimal import Decimal
root=pathlib.Path(__file__).resolve().parent.parent
for v in [430,431,432]:sys.path.insert(0,str(root/f'f{v}/new/lab/chatgpt/browser-plugin-update'))
from localized_continuity import parse_quantity,scoped_review
from complex_region_evidence import parse_complex,directed_route,polygon_valid,project_polygon,evidence_review,route_review
cases={
'radio':dict(sector='radioastronomy',page='spectral-window-review',intent='compare spectral windows',topics=['table','dashboard','typography'],cats=['ux-product','ui-components','typography']),
'loan':dict(sector='museum collections',page='loan-review',intent='review loan renewal and return',topics=['flow','component','table'],cats=['ux-product','ui-components']),
'paper':dict(sector='map conservation',page='condition-record',intent='annotate damage region',topics=['gallery','editorial','typography'],cats=['inspiration-moodboards','ux-product','typography'])}
def routing(p):
 text=p.read_text();ranks={};cats={};aliases={}
 for line in text.splitlines():
  if not line.startswith('| '):continue
  cols=[x.strip() for x in line.strip('|').split('|')]
  if len(cols)!=2:continue
  k,s=cols
  if re.search('SRC-\\d+:\\d+',s):ranks[k]={x:int(y) for x,y in re.findall('(SRC-\\d+):(\\d+)',s)}
  elif re.search('SRC-\\d+',s):cats[k]=re.findall('SRC-\\d+',s)
  elif k not in ['Alias','Route','Category','Topic','---'] and not k.startswith('---'):aliases[k]=[x.strip() for x in s.split(',')]
 return ranks,cats,aliases
def route(ref,c):
 ranks,cats,aliases=routing(ref)
 explicit=c['topics'];selected=c['cats'];intent=aliases.get(c['intent'],[])
 section=[] # role-specific topics explicitly recorded above; no implicit unknown section mapping
 whole=['product-page'] if c['page'] in ['operations-dashboard','product-detail'] else ['sector'] if c['page']=='product-listing' else []
 context=[intent,section,[],whole]
 allids=set(); reasons={}
 for tier,items in [('explicit',explicit),('intent',intent),('whole-page',whole)]:
  for i,t in enumerate(items):
   for id,rank in ranks.get(t,{}).items():allids.add(id);reasons.setdefault(id,[]).append({'tier':tier,'topic':t,'priority':rank,'position':i})
 for j,cat in enumerate(selected):
  for id in cats[cat]:allids.add(id);reasons.setdefault(id,[]).append({'tier':'category','category':cat,'position':j})
 def key(id):
  ce=[j for j,cat in enumerate(selected) if id in cats[cat]]
  catpos=min(ce) if ce else 0
  ex=[(r['priority'],r['position']) for r in reasons[id] if r['tier']=='explicit']
  if ex:return (0,*min(ex),not ce,catpos,id)
  ct=[]
  for t,items in enumerate(context):
   hit=[(ranks[x][id],i) for i,x in enumerate(items) if id in ranks.get(x,{})]
   if hit:ct.append((t,*min(hit)))
  if ce:return (1,*(min(ct) if ct else (5,0,0)),catpos,id)
  t,p,i=min(ct);return (2+t,p,i,id)
 return [dict(id=id,rank_reasons=reasons[id]) for id in sorted(allids,key=key)]

out={'kind':'matched synthetic holdout; active 32 vs reconstructed 31','archives':{},'catalog_parity':{},'routes':{},'numeric':[],'scope':[],'graph':[],'polygons':[]}
archives={31:root/'f431/retest/f431.zip',32:root/'f432/out/f432.zip'}
with tempfile.TemporaryDirectory() as tmp:
 for v,z in archives.items():
  with zipfile.ZipFile(z) as a:
   assert a.testzip() is None
   a.extractall(pathlib.Path(tmp)/str(v))
   out['archives'][v]={'sha256':hashlib.sha256(z.read_bytes()).hexdigest(),'entries':len(a.namelist())}
 for name in ['ATLAS-CATALOG.md','ATLAS-DISCOVERY.md','ATLAS-ROUTING.md','ATLAS-SECTION-RESEARCH.md','ATLAS-TRANSFERS.md']:
  a,b=[pathlib.Path(tmp)/str(v)/'skills/morphe/references'/name for v in [31,32]]
  assert a.read_bytes()==b.read_bytes()
  out['catalog_parity'][name]=hashlib.sha256(a.read_bytes()).hexdigest()
 for k,c in cases.items():
  q=[route(pathlib.Path(tmp)/str(v)/'skills/morphe/references/ATLAS-ROUTING.md',c) for v in [31,32]]
  assert q[0]==q[1]
  out['routes'][k]={**c,'queue':q[1],'count':len(q[1]),'top6':[r['id'] for r in q[1][:6]],'exact_catalog_matches':0}
profiles=[('1,23,456.125 Hz',dict(decimal='.',group=',',primary=3,secondary=2),'123456.125'),('98 7654.2500 Hz',dict(decimal='.',group=' ',primary=4,secondary=4),'987654.2500'),('250.125 50 Hz',dict(decimal='.',group=' ',primary=3,secondary=3,fraction_group_size=3),'250.12550'),('125000.00 Hz',dict(decimal='.',group=',',primary=3,secondary=3),'125000.00')]
for label,p,expect in profiles:
 for sign in ['','−','+']:
  value=sign+label
  a,b=parse_quantity(value,'Hz',dict(p,group_size=3)),parse_complex(value,'Hz',p)
  assert b==Decimal(('-' if sign=='−' else '')+expect)
  out['numeric'].append(dict(label=value,profile=p,expected=expect,old=str(a) if a is not None else None,new=str(b),valid=True))
 for bad in ['1,2.3 Hz','1e4 Hz','−-1 Hz','1\u202e Hz','1.2 kHz','1..2 Hz']:
  a,b=parse_quantity(bad,'Hz',dict(p,group_size=3)),parse_complex(bad,'Hz',p)
  assert b is None
  out['numeric'].append(dict(label=bad,profile=p,old=str(a) if a is not None else None,new=None,valid=False))
nodes=['in','show','review','out'];edges=[dict(id=i,**{'from':a,'to':b}) for i,a,b in [('i','in','show'),('s','show','review'),('r','review','show'),('o','review','out')]]
for seq in [['i','s','o'],['i','s','r','s','o'],['i','s','r','s','r','s','o'],['i','o'],['s','s'],['unknown']]:
 r=directed_route(nodes,edges,seq);assert (r is not None)==(seq[0]=='i' and seq[-1]=='o' and len(seq)>=3)
 out['graph'].append({'sequence':seq,'route':r})
for points in [[[.1,.1],[.25,.15],[.2,.3],[.1,.25]],[[.3,.3],[.6,.35],[.7,.5],[.4,.6],[.3,.45]],[[.1,.1],[.8,.8],[.1,.8],[.8,.1]],[[.2,.2],[.2,.2],[.5,.5]]]:
 ok=polygon_valid(points);assert ok==(len(out['polygons'])<2)
 out['polygons'].append({'points':points,'valid':ok,'projected':project_polygon([10,20,400,320],[1152,768],[.2,.8],points)})
for k,c in cases.items():
 for lane,evidence in [('fact','text'),('visual','rendered'),('interaction','interaction')]:
  q=dict(sector=c['sector'],object='synthetic object',audience='specialist',region='task region',task='select',state='selected',lane=lane,query_id=k+'-'+lane,claim_id=k+'-claim',viewport=[390,900])
  p=dict(q,url='https://example.invalid/primary',source_type='sector-primary',access='direct',inspected=True,locator='section-3',locator_kind='section',source_provenance='synthetic primary',evidence=evidence,observation_id='sample',observed_region=q['region'],trigger='select',before='a',after='b',restored='a',state_locators={'before':'#a','after':'#b','restored':'#a','trigger':'#button'})
  mutations=[('claim_id','other'),('locator_kind','homepage'),('source_provenance',''),('observation_id','')]
  if lane!='fact':mutations.append(('observed_region','other'))
  if lane=='interaction':mutations.append(('state_locators',{'before':'x'}))
  for field,bad in mutations:
   leads=[dict(p,**{field:bad}),dict(p,url='https://example.invalid/other'),dict(p,url='https://example.invalid/other?utm_source=x')]
   a,b=scoped_review(q,leads),evidence_review(q,leads)
   assert a['qualified'] in (1,2) and b['qualified']==1 and [x['rank'] for x in b['ranks']]==[1,2,3],(k,lane,field,a,b)
   out['scope'].append({'sector':k,'lane':lane,'mutation':field,'old':a,'new':b})
out['live_research']=[
 {'sector':'radio','url':'https://almascience.nao.ac.jp/documents-and-tools/cycle12/science-archive-manual-1/%40%40download/file/ALMA_Science_Archive_Manual-2.pdf#page=27','locator':'lines 677–684, Frequency Support','claim':'frequency range and spectral resolution are separate fields','evidence':'direct PDF text','visual':'unverified','interaction':'unverified'},
 {'sector':'loan','url':'https://collectionstrust.org.uk/spectrum/primary-procedures/loans-in-spectrum-5-0-primary-procedures/','locator':'scope, lines 61–65','claim':'fixed end date and renewal or return','evidence':'direct page text','visual':'unverified','interaction':'unverified'},
 {'sector':'paper','url':'https://www.nedcc.org/assets/media/documents/Pres101/2_wks_con_maps_art.pdf#page=1','locator':'condition worksheet, lines 4–20','claim':'map condition records distinguish physical damage and water damage','evidence':'direct PDF text','visual':'unverified','interaction':'unverified'}]
out['limits']=['Manual ranked queue reproduction; no CORE or live ranker executed.','Source text is fact evidence only; no external visual or state claims.','No independent beta.3.31 generation; no human aesthetic approval.']
(root/'holdout432/atlas-result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({'queues':{k:{'count':v['count'],'top6':v['top6']} for k,v in out['routes'].items()},'valid_old':sum(x['valid'] and x['old'] is not None for x in out['numeric']),'valid_new':sum(x['valid'] and x['new'] is not None for x in out['numeric']),'negative':sum(not x['valid'] for x in out['numeric']),'scope':len(out['scope']),'graph':len(out['graph']),'polygons':len(out['polygons'])},indent=2))
