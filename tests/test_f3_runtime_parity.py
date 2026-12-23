"""F3 static guides, read-only portable runtime, and immutable ZIP smoke.

A second interpreter parses the actual Markdown lookup tables. These tests
measure deterministic data/decision parity, not independent model behavior.
"""
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'lab/chatgpt/v0.3.0-atlas-integration/morphe/atlas'
BUILDER = ROOT / 'lab/chatgpt/browser-plugin-update/build_f3.py'
sys.path.insert(0, str(BUILDER.parent))
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location('f3_builder', BUILDER)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
from source_router import route, load_sources, TOPICS, CATEGORIES
from query import load_records, load_visual_records
from context import assemble
from patterns import load_patterns, retrieve
from core import synthesis

def table(md, heading):
    body = md.split('## ' + heading + '\n', 1)[1].split('\n## ', 1)[0]
    return [line.strip('|').strip().split(' | ') for line in body.splitlines()
            if line.startswith('| ')][2:]

def normalized(value):
    return ' '.join(re.findall('[a-z0-9]+', ''.join(c for c in unicodedata.normalize('NFKD',value.casefold())
                                                       if not unicodedata.combining(c))))
def values(text):
    return [] if text == '-' else text.split(', ')

class StaticRouting:
    def __init__(self, guide):
        self.topics = {t: dict((i,int(rank)) for i,rank in (v.split(':') for v in ids.split(', ')))
                       for t,ids in table(guide,'Topic ranks')}
        self.cats = {c: values(ids) for c,ids in table(guide,'Category IDs')}
        self.aliases = {a: values(ts) for a,ts in table(guide,'Intent aliases')}
        self.hints = {(s,p): values(ts) for s,p,ts in table(guide,'Sector/page hints')}
        self.pages = {p: name for name,ps in table(guide,'Page classifications') for p in values(ps)}

    def queue(self, query):
        # Independently reconstruct routing from printed ranks and taxonomy.
        explicit, sections, categories = [list(dict.fromkeys(query.get(k,[])))
                                          for k in ('topics','sections','categories')]
        intent = normalized(query['intent'])
        task = self.aliases.get(intent, [t for t in self.topics if normalized(t) == intent])
        hints = self.hints.get((normalized(query['sector']),query['page_type']), [])
        page = [self.pages[query['page_type']]] if query['page_type'] in self.pages else []
        stages = [explicit, task, sections, hints, page]
        keys = ['explicit_topic','intent_topic','section','sector_hint','whole_page']
        signals = {}
        for tier, topics in enumerate(stages):
            for position,topic in enumerate(topics):
                for ident,rank in self.topics[topic].items():
                    signals.setdefault(ident,[]).append((tier, rank, position, keys[tier], topic))
        cat_idx = {ident: j for j,cat in enumerate(categories) for ident in self.cats[cat]}
        queue = []
        for ident in set(signals) | set(cat_idx):
            found = sorted(signals.get(ident, []))
            has_cat = ident in cat_idx
            if found and found[0][0] == 0:
                key = (0, *found[0][1:3], not has_cat, cat_idx.get(ident,0))
            elif has_cat:
                first = found[0] if found else (6,0,0)
                key = (1, first[0]-1, *first[1:3], cat_idx[ident])
            else:
                key = (found[0][0]+1,*found[0][1:3])
            matches = {(kind,topic,rank) for _,rank,_,kind,topic in found}
            if has_cat:
                matches.add(('category',categories[cat_idx[ident]],None))
            queue.append(((*key,ident), ident, matches))
        return [(ident,matches) for _,ident,matches in sorted(queue)]

class StaticTransfers:
    def __init__(self, guide):
        self.records = {}
        for ident,sector,page,intents,kind,uses,views,section,linked,urls in table(guide,'Exact applicability rows'):
            self.records[ident] = dict(id=ident,sector=sector,page_type=page,intents=values(intents),
                kind=kind,allowed_uses=values(uses),recorded_viewports=values(views),
                section=None if section=='-' else section,linked=values(linked),source_urls=values(urls))
    def exact(self, ctx, sections):
        return {k:r for k,r in self.records.items() if r['sector']==ctx['sector'] and r['page_type']==ctx['page_type']
                and ctx['intent'] in r['intents'] and (r['section'] is None or r['section'] in sections)}
    def admits(self, ctx, sections, decisions, rows):
        inventory = self.exact(ctx, sections)
        selected = {k for k,d in decisions.items() if d['use']}
        cited = set()
        if len(rows)!=len(sections) or {r['section'] for r in rows}!=set(sections):
            return False
        for row in rows:
            refs = row['evidence']
            if len({r['id'] for r in refs}) != len(refs):
                return False
            local = set()
            for citation in refs:
                rec = inventory.get(citation['id'])
                if not rec or citation['use_as'] not in rec['allowed_uses']:
                    return False
                if rec['kind']=='candidate_pattern':
                    if rec['section'] != row['section'] or rec['id'] not in selected:
                        return False
                    local.add(rec['id'])
            if row['approach']=='candidate_pattern':
                if not local: return False
            elif row['approach']=='contextual_hypothesis':
                if not refs or local: return False
            elif row['approach'] in ('original_hypothesis','research_pending'):
                if refs: return False
            else:
                return False
            cited.update(local)
        return cited==selected

# Prospective, synthetic independent tasks (classified explicitly, not model outputs).
PROMPTS = [
    ('Prototipa una app de reservas; prioriza flujos móviles.',dict(sector='hospitality',page_type='onboarding',intent='prototipado de apps',sections=[],topics=['app-prototyping'],categories=['ux-product']), 'SRC-059'),
    ('Crea capturas para la ficha de una app bancaria.',dict(sector='banking',page_type='unknown-page',intent='capturas de app store',topics=['store-assets'],categories=['product-assets']), 'SRC-047'),
    ('Comparar una interfaz operativa en modo oscuro.',dict(sector='commerce-operations',page_type='operations-table',intent='modo oscuro',sections=['table'],topics=['dark-mode']), 'SRC-056'),
    ('Define un sistema de diseño, aunque la categoría elegida sea motion.',dict(sector='software',page_type='settings',intent='sistema de diseño',topics=['design-system'],categories=['motion']), 'SRC-041'),
    ('Research a new, unclassified sector without a specified task.',dict(sector='unknown',page_type='unknown-page',intent='unclassified'), None),
]

class F3ParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        atlas = ROOT/'atlas'
        cls.sources = load_sources(atlas/'sources.jsonl')
        cls.refs = load_records(atlas/'references.jsonl')
        cls.visuals = load_visual_records(atlas/'visual-observations.jsonl',cls.refs)
        cls.patterns = load_patterns(atlas/'patterns.jsonl',cls.visuals)
        cls.routing_text = builder.routing_guide(cls.sources)
        cls.transfer_text = builder.transfer_guide(cls.refs,cls.visuals,cls.patterns)
        cls.static_routes = StaticRouting(cls.routing_text)
        cls.static_transfers = StaticTransfers(cls.transfer_text)
        cls.f1 = json.loads((ROOT/'tests/fixtures/atlas-research-cases.json').read_text())['cases']
        cls.f2 = json.loads((ROOT/'tests/fixtures/contextual-transfer-cases.json').read_text())['cases']
    def state(self,ctx,sections):
        groups = {s:retrieve(self.patterns,**ctx,section=s) for s in sections}
        return dict(packet=dict(context=assemble(self.refs,self.visuals,**ctx),patterns=groups),
                    candidates=sorted({r['id'] for group in groups.values() for r in group['patterns']}))
    def cli(self,ctx,sections,*extra,ok=True):
        args = [sys.executable,'-B',str(LAB/'packet.py'),'--sector',ctx['sector'],'--page-type',ctx['page_type'],'--intent',ctx['intent']]
        for s in sections: args += ['--section',s]
        r = subprocess.run([*args,*extra],capture_output=True,text=True,timeout=15)
        self.assertEqual(r.returncode==0,ok,r.stderr)
        return json.loads(r.stdout) if ok else r.stderr
    def test_static_full_route_parity(self):
        for query in [c['query'] for c in self.f1]+[x[1] for x in PROMPTS]:
            with self.subTest(query=query):
                expected = route(self.sources,**query)['research_queue']
                actual = self.static_routes.queue(query)
                self.assertEqual([i for i,_ in actual],[r['id'] for r in expected['sources']])
                self.assertEqual([i for i,_ in actual[:6]],expected['recommended_ids'])
                self.assertEqual({i:m for i,m in actual},{r['id']:{(x['kind'],x['key'],x.get('priority')) for x in r['matches']}
                                                         for r in expected['sources']})
    def test_new_prompt_specialists_and_unknown(self):
        for prompt,query,expected in PROMPTS:
            with self.subTest(prompt=prompt):
                found = self.static_routes.queue(query)
                self.assertEqual(found[0][0] if found else None,expected)
    def test_new_prompt_portable_cli_matches_core(self):
        for prompt,query,_ in PROMPTS:
            with self.subTest(prompt=prompt):
                args=[sys.executable,'-B',str(LAB/'source_router.py'),'--sector',query['sector'],
                      '--page-type',query['page_type'],'--intent',query['intent']]
                for field,flag in (('sections','--section'),('topics','--topic'),('categories','--category')):
                    for value in query.get(field,[]): args += [flag,value]
                r=subprocess.run(args,capture_output=True,text=True,timeout=15)
                self.assertEqual(r.returncode,0,r.stderr)
                self.assertEqual(json.loads(r.stdout),route(self.sources,**query))

    def test_complete_static_catalogue_and_ranks(self):
        self.assertEqual(set(self.static_routes.topics),set(TOPICS))
        self.assertEqual(set(self.static_routes.cats),set(CATEGORIES))
        self.assertEqual(len({i for ids in self.static_routes.cats.values() for i in ids}),59)
        for r in self.sources:
            self.assertEqual({t: ranks[r['id']] for t,ranks in self.static_routes.topics.items() if r['id'] in ranks},r['topics'])
        self.assertEqual(len(self.static_transfers.records),45)
        self.assertNotIn('SRC-001',self.static_transfers.records)
    def test_manual_exact_inventory_matches_core(self):
        queries = [(c['context'],c['sections']) for c in self.f2]
        # Enumerate every valid REF/VIS/PAT intent, all possible sections, and one unknown.
        queries += [(dict(sector=r['sector'],page_type=r['page_type'],intent=i),
                     list(synthesis_section_names())) for r in self.static_transfers.records.values() for i in r['intents']]
        for ctx,sections in queries:
            with self.subTest(ctx=ctx,sections=sections):
                canonical = synthesis.transfer_inventory(self.state(ctx,sections))['records']
                manual = self.static_transfers.exact(ctx,sections)
                self.assertEqual(set(manual),set(canonical))
                for ident,record in canonical.items():
                    for field in ('kind','section','allowed_uses','recorded_viewports','source_urls'):
                        self.assertEqual(manual[ident][field],record[field],(ident,field))
    def test_matched_transfer_manual_and_portable(self):
        accepted = refused = 0
        for case in self.f2:
            with self.subTest(case=case['id']):
                ctx,sections = case['context'],case['sections']
                proposal = {**case['baseline']['submission'],'evidence_transfers':case['transfers']}
                self.assertEqual(self.static_transfers.admits(ctx,sections,proposal['pattern_decisions'],case['transfers']),
                                 case['expected_allowed'])
                with tempfile.TemporaryDirectory() as d:
                    f = Path(d)/'proposal.json'; f.write_text(json.dumps(proposal))
                    before=f.read_bytes()
                    out = self.cli(ctx,sections,'--contextual-transfers','--transfer-proposal',str(f),ok=case['expected_allowed'])
                    self.assertEqual(f.read_bytes(),before)
                if case['expected_allowed']:
                    receipt=synthesis.validate_contextual_transfers(self.state(ctx,sections),proposal['pattern_decisions'],case['transfers'])
                    self.assertEqual(out['contextual_transfer_review'],receipt)
                    self.assertEqual(out['contextual_transfer_contract'],synthesis.transfer_inventory(self.state(ctx,sections)))
                    accepted+=1
                else:
                    self.assertIn(case['error_contains'],out)
                    refused+=1
        self.assertEqual((accepted,refused),(9,9))
    def test_portable_contract_opt_in_and_independent_visual_intent(self):
        ctx=dict(sector='hospitality',page_type='product-feature',intent='request-demo')
        default=self.cli(ctx,['hero'])
        self.assertNotIn('contextual_transfer_contract',default)
        optin=self.cli(ctx,['hero'],'--contextual-transfers')
        self.assertEqual(set(optin.pop('contextual_transfer_contract')['records']),{'PAT-003','VIS-005','VIS-006'})
        self.assertEqual(default,optin)
        self.assertEqual(set(self.static_transfers.exact(ctx,['hero'])),{'PAT-003','VIS-005','VIS-006'})
        self.assertIn('requires --contextual-transfers',self.cli(ctx,['hero'],'--transfer-proposal','/no/such/file',ok=False))
    def test_canonical_mirrors_and_rollback_guard(self):
        for f in ('source_router.py','query.py','context.py','patterns.py','sources.jsonl','references.jsonl',
                  'visual-observations.jsonl','patterns.jsonl'):
            self.assertEqual((ROOT/'atlas'/f).read_bytes(),(LAB/f).read_bytes(),f)
        self.assertEqual((ROOT/'core/synthesis.py').read_bytes(),(LAB/'contextual_synthesis.py').read_bytes())
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)/'bad.zip'; base.write_bytes(b'wrong base')
            out=Path(d)/'candidate.zip'
            with self.assertRaisesRegex(ValueError,'checksum'):
                builder.build(base,out)
            self.assertFalse(out.exists())
            out.write_bytes(b'keep')
            with self.assertRaisesRegex(ValueError,'new path'):
                builder.build(base,out)
            self.assertEqual(out.read_bytes(),b'keep')
    def test_candidate_archive_deterministic_and_safe(self):
        files={'z.md':b'one','a.md':b'two'}
        self.assertEqual(builder.archive(files),builder.archive(dict(reversed(list(files.items())))))
        self.assertNotIn('PYTHON',self.routing_text)
        self.assertIn('not an executed router',self.routing_text)
        self.assertIn('Do not emit a CORE structural receipt',self.transfer_text)

def synthesis_section_names():
    from patterns import SECTIONS
    return SECTIONS

def physical_smoke(base, out):
    original=base.read_bytes()
    first=out/'a.zip'; second=out/'b.zip'
    digest=builder.build(base,first)
    assert builder.build(base,second)==digest
    assert first.read_bytes()==second.read_bytes()
    assert base.read_bytes()==original
    before=builder.read_base(original)
    with zipfile.ZipFile(first) as z:
        assert set(z.namelist())==builder.BASE_PATHS | builder.NEW
        assert len(z.namelist())==19
        assert z.testzip() is None
        for path,data in before.items():
            if path not in builder.CHANGED:
                assert data==z.read(path),path
        expected_manifest=json.loads(before['plugin.json'])
        expected_manifest['version']=builder.CANDIDATE_VERSION
        assert json.loads(z.read('plugin.json'))==expected_manifest
        assert all(not p.endswith(('.py','.js','.mjs','.sh')) for p in z.namelist())
        assert all(p.startswith('skills/morphe/') or p in builder.BASE_PATHS for p in z.namelist())
        assert all(p.endswith(('.md','.png','.json')) or p in ('LICENSE','NOTICE') for p in z.namelist())
        skill=z.read(builder.SKILL).decode()
        for link in re.findall(r'\]\((references/[^)]+)\)',skill):
            assert 'skills/morphe/'+link in z.namelist(),link
        assert z.read(builder.ROUTING).decode()==builder.routing_guide(load_sources(ROOT/'atlas/sources.jsonl'))
        refs=load_records(ROOT/'atlas/references.jsonl')
        visuals=load_visual_records(ROOT/'atlas/visual-observations.jsonl',refs)
        pats=load_patterns(ROOT/'atlas/patterns.jsonl',visuals)
        assert z.read(builder.TRANSFERS).decode()==builder.transfer_guide(refs,visuals,pats)
        assert len(StaticTransfers(z.read(builder.TRANSFERS).decode()).records)==45
    try:
        builder.build(base,first)
    except ValueError:
        pass
    else:
        raise AssertionError('overwrote candidate')
    print(f'PASS F3 ZIP: 19 paths, deterministic SHA-256 {digest}; immutable beta.2 base {hashlib.sha256(original).hexdigest()}')

if __name__=='__main__':
    if len(sys.argv)==3:
        physical_smoke(Path(sys.argv[1]),Path(sys.argv[2]))
    else:
        unittest.main()
