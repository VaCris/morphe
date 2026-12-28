import pathlib,json,hashlib,re,zipfile
root=pathlib.Path(__file__).resolve().parent.parent
cases={
 'aeris':dict(sector='aerobiology',page='operations-dashboard',intent='compare pollen readings',topics=['dashboard','table','component','typography'],cats=['ux-product','ui-components','typography'],sections=['metrics','choice','confirmation'],first_party=['https://education.aaaai.org/sites/default/files/Establish%20Sampling%20Station%20Handout-1.pdf#page=6','https://d3js.org/d3-scale/log']),
 'semilla':dict(sector='seed genebank conservation',page='product-detail',intent='review accession provenance',topics=['flow','component','table','typography'],cats=['ux-product','ui-components','typography'],sections=['detail','choice','confirmation'],first_party=['https://ggce.genesys-pgr.org/docs/manual/accession/passport/']),
 'caliza':dict(sector='architectural surface materials',page='product-listing',intent='compare products',topics=['catalog','gallery','editorial','fonts'],cats=['inspiration-moodboards','ux-product','typography'],sections=['catalog','choice','confirmation'],first_party=['https://terrazzoltd.com/aggregate-series/','https://rossello.com.pe/wp-content/uploads/TERRAZO2025-flyer.pdf#page=7'])
}
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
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
out={'archives':{},'diff':{},'cases':{}}
for v in ['28','29']:
 z=root/'inputs'/f'MORPHE-ChatGPT-v0.1.0-beta.3.{v}.zip'
 with zipfile.ZipFile(z) as f:
  assert f.testzip() is None
  out['archives'][v]={'sha256':hashfile(z),'entries':len(f.namelist()),'manifest':'.codex-plugin/plugin.json' in f.namelist(),'skill':'skills/morphe/SKILL.md' in f.namelist()}
paths=['ATLAS-CATALOG.md','ATLAS-DISCOVERY.md','ATLAS-ROUTING.md','ATLAS-SECTION-RESEARCH.md','ATLAS-TRANSFERS.md']
for p in paths:
 a=root/'v28/skills/morphe/references'/p;b=root/'v29/skills/morphe/references'/p
 out['diff'][p]={'equal':a.read_bytes()==b.read_bytes(),'sha256':hashfile(b)}
 assert out['diff'][p]['equal']
for id,c in cases.items():
 q={v:route(root/f'v{v}/skills/morphe/references/ATLAS-ROUTING.md',c) for v in ['28','29']}
 assert q['28']==q['29']
 out['cases'][id]={**c,'queue':q['29'],'count':len(q['29']),'top6':[r['id'] for r in q['29'][:6]],'parity':True,'exact_REF_VIS_PAT_qualified':0,'source_kind':'document/text only; exact interface not inspected'}
(root/'holdout/atlas-result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({id:{'count':c['count'],'top6':c['top6']} for id,c in out['cases'].items()},indent=2))
