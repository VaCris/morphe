import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "atlas"))
import unittest
from evolution import related, cautions, research_plan, conflicts, transfer_review, AXES, GATES

class EvolutionTests(unittest.TestCase):
    def setUp(self):
        self.ctx=dict(sector='hospitality',page_type='marketing-homepage',intent='reserve',section='forms')
        self.note=dict(id='SEC-001',source_context={**self.ctx,'sector':'public-service'},targets=[self.ctx],observation='Calendar input and date validation',principle='Offer keyboard access',contraindications=['Do not hide recovery'],checks=['Test focus'],source_url='https://example.org/',limits='Candidate')
        self.scope={**self.ctx}
    def search(self,q,sections=('forms',),sector='hospitality'):
        return related(q,[],[self.note],sector,'marketing-homepage','reserve',sections)
    def test_bilingual_related_and_scope(self):
        self.assertEqual(self.search('calendario fecha')[0]['id'],'SEC-001')
        self.assertEqual(self.search('validación')[0]['context_relation'],'scoped')
        self.assertEqual(self.search('fecha',sector='software')[0]['context_relation'],'outside_scope')
        self.assertEqual(self.search('unrelated'),[])
        self.assertEqual(self.search('fecha',('hero',)),[])
    def test_deterministic(self):
        self.assertEqual(self.search('calendario'),self.search('calendario'))
        with self.assertRaises(ValueError): related('',[],[], 'x','y','z',['forms'],limit=0)
    def test_cautions_are_scoped(self):
        records=cautions({'sections':{'forms':{'patterns':[]}}},{'forms':[self.note]}, {}, [])
        self.assertEqual(records[0]['kind'],'candidate_contraindications')
        self.assertEqual(records[0]['id'],'SEC-001')
        self.assertEqual(records[0]['avoid'],['Do not hide recovery'])
    def test_research_plan_not_execution(self):
        gap={'kind':'section','section':'forms','status':'no_matches'}
        source=dict(id='SRC-008',name='Example',url='https://example.org/')
        p=research_plan([gap],{'sections':{'forms':{'sources':[source]}},'whole_page':{},'query':self.ctx},['forms'])
        self.assertEqual(p['tasks'][0]['status'],'pending_research')
        self.assertEqual(p['tasks'][0]['sources'],[source])
        self.assertEqual(p['tasks'][0]['gap'],gap)
    def claim(self,identifier,stance,**changes):
        return dict(id=identifier,scope=self.scope,decision='calendar',condition='near-term',stance=stance,evidence=['SEC-001'],**changes)
    def test_conflicts_only_same_scope_and_condition(self):
        a=self.claim('a','recommend'); b=self.claim('b','avoid')
        self.assertEqual(conflicts([b,a])[0]['ids'],['a','b'])
        self.assertEqual(conflicts([a,{**b,'condition':'birth-date'}]),[])
        self.assertEqual(conflicts([a,{**b,'scope':{**self.scope,'sector':'software'}}]),[])
        with self.assertRaises(ValueError): conflicts([a,{**b,'evidence':[]}])
        with self.assertRaises(ValueError): conflicts([a,a])
    def pair(self):
        a=dict(condition='control',brief_sha256='a'*64,artifact_sha256='b'*64,environment='same-tools-model-budget',reviewer='r1',first_delivery=True,ratings={k:4 for k in AXES},gates={k:'pass' for k in GATES},retrieved=[],applied=[])
        b={**a,'condition':'treatment','artifact_sha256':'c'*64,'ratings':{k:6 for k in AXES},'retrieved':['SEC-001'],'applied':['SEC-001']}
        return a,b
    def test_transfer_descriptive_only(self):
        a,b=self.pair(); r=transfer_review(a,b)
        self.assertEqual(r['status'],'descriptive_pair_only')
        self.assertEqual(r['treatment_mean'],6)
        self.assertFalse(r['promotion_allowed'])
        self.assertEqual(set(r['delta'].values()),{2})
    def test_transfer_missing_or_failed(self):
        a,b=self.pair(); self.assertEqual(transfer_review(a,{**b,'ratings':{}})['status'],'pending_human_ratings')
        self.assertEqual(transfer_review(a,{**b,'gates':{**b['gates'],'T01':'fail'}})['status'],'blocked_gate_failure')
        self.assertEqual(transfer_review(a,{**b,'gates':{**b['gates'],'T01':'not_tested'}})['status'],'pending_gate_evidence')
        self.assertEqual(transfer_review(a,{**b,'applied':[]})['status'],'no_transfer_demonstrated')
    def test_transfer_rejects_unmatched_and_invalid(self):
        a,b=self.pair()
        for change in ({'first_delivery':False},{'reviewer':'other'},{'ratings':{'ux':float('nan')}},{'applied':['unknown']},{'artifact_sha256':a['artifact_sha256']},{'gates':{}}):
            with self.subTest(change=change), self.assertRaises(ValueError): transfer_review(a,{**b,**change})
