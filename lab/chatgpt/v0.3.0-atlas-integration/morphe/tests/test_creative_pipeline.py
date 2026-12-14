import copy
import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'atlas'))
import chromatic_lab as color
import art_direction as art
import creative_trial as trial

def long(s): return s+' — fixture with explicit design rationale.'
def plan():
    ids=['intro','proof','action'];directions=[]
    for i,path in enumerate([ids, ['proof','intro','action'],['intro','action','proof']]):
        d={k:long(k) for k in ('concept','task_mechanism','media_function','typography_rationale','color_rationale','tradeoff','mobile_reflow','motion_rationale','reduced_motion','rejection_risk','primary_action','fallback_action')}
        d.update(id=str(i),dispositions={x:'retain' for x in ids},reading_path=path,focal_content=path[0],relations=[[path[0],'sequence',path[1]]],decisions={k:{'observation':long('observation'),'application':long('application'),'limit':long('limit'),'evidence_ids':['fixture']} for k in ('opening','evidence','close')})
        directions.append(d)
    return {'schema':'morphe.art-direction/1',**{k:long(k) for k in ('audience','task','business_goal','question')},'content':[{'id':x,'required':True,'purpose':long(x)} for x in ids],'directions':directions,'pair_reviews':{k:{'visible_difference':long('difference'),'protected_commonality':long('same facts')} for k in ('0|1','0|2','1|2')},'selection':{'id':'1','reason':long('reason'),'counterargument':long('risk')}}

class Colors(unittest.TestCase):
    def test_extremes(self): self.assertAlmostEqual(color.contrast('#000000','#FFFFFF'),21)
    def test_symmetry(self): self.assertEqual(color.contrast('#001050','#FFFFFF'),color.contrast('#FFFFFF','#001050'))
    def test_same(self): self.assertEqual(color.contrast('#0060C0','#0060C0'),1)
    def test_invalid(self):
        with self.assertRaises(ValueError):color.rgb('#fff')
    def test_roles(self):
        a=color.evaluate_roles({'ink':'#FFFFFF','surface':'#00A8FF'},[{'foreground':'ink','background':'surface','kind':'text'}])
        self.assertEqual(a[0]['status'],'below_pair_threshold')
    def test_unresolved(self):
        self.assertEqual(color.evaluate_roles({'a':'#FFFFFF'},[{'foreground':'a','background':'a','kind':'unresolved'}])[0]['status'],'manual_review')
    def test_large_threshold(self):
        a=color.evaluate_roles({'a':'#FFFFFF','b':'#777777'},[{'foreground':'a','background':'b','kind':'large_text'}]);self.assertEqual(a[0]['threshold'],3)
    def test_near_threshold_not_rounded_up(self):
        a=color.evaluate_roles({'a':'#FFFFFF','b':'#777777'},[{'foreground':'a','background':'b','kind':'text'}]);self.assertEqual(a[0]['status'],'below_pair_threshold')

class Grammar(unittest.TestCase):
    def test_plan(self): self.assertEqual(art.review(plan())['status'],'plan_ready_for_render')
    def test_required_omission(self):
        p=plan();p['directions'][0]['dispositions']['proof']='omit';self.assertIn('0: required content omitted',art.review(p)['errors'])
    def test_missing_media_rationale(self):
        p=plan();p['directions'][0]['media_function']='';self.assertEqual(art.review(p)['status'],'blocked')
    def test_invalid_relation(self):
        p=plan();p['directions'][0]['relations']=[['intro','overlap','missing']];self.assertIn('0: invalid relationship',art.review(p)['errors'])
    def test_missing_mobile(self):
        p=plan();p['directions'][0]['mobile_reflow']='';self.assertEqual(art.review(p)['status'],'blocked')
    def test_same_grammar_warns(self):
        p=plan();d=copy.deepcopy(p['directions'][0]);d['id']='1';p['directions'][1]=d;self.assertTrue(art.review(p)['warnings'])
    def test_no_selection_reason(self):
        p=plan();p['selection']['counterargument']='';self.assertEqual(art.review(p)['status'],'blocked')
    def test_missing_evidence_application(self):
        p=plan();p['directions'][2]['decisions']['close']['application']='';self.assertEqual(art.review(p)['status'],'blocked')

class Trial(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        conditions={k:'0'*64 if k.endswith('sha256') else 'same' for k in trial.CONDITIONS}
        self.p={'schema':'morphe.creative-trial/1','question':long('compare independent directions'),'primary':['originality','composition'],'arms':[]}
        for name,role in [('A','control'),('B','treatment')]:
            f=self.root/f'{name}.html';f.write_text(name)
            self.p['arms'].append({'id':name,'role':role,'conditions':dict(conditions),'intervention':long(role),'artifact':{'path':f.name,'sha256':trial.digest(f)}})
    def test_await_human(self): self.assertEqual(trial.review(self.root,self.p)['status'],'awaiting_human')
    def test_unmatched(self):
        self.p['arms'][1]['conditions']['budget']='different';self.assertEqual(trial.review(self.root,self.p)['status'],'unmatched')
    def test_no_artifact(self):
        self.p['arms'][0].pop('artifact');self.assertEqual(trial.review(self.root,self.p)['status'],'awaiting_artifacts')
    def test_identical_artifact(self):
        self.p['arms'][1]['artifact']=self.p['arms'][0]['artifact']
        with self.assertRaises(ValueError):trial.review(self.root,self.p)
    def test_tampered_artifact(self):
        (self.root/'A.html').write_text('changed')
        with self.assertRaises(ValueError):trial.review(self.root,self.p)
    def feedback(self):
        return {'protocol_sha256':'1'*64,'ratings':{x['id']:{'artifact_sha256':x['artifact']['sha256'],'scores':{'originality':i}} for i,x in enumerate(self.p['arms'])}}
    def test_partial(self):
        r=trial.review(self.root,self.p,self.feedback(),'1'*64);self.assertEqual(r['delta'],{'originality':1});self.assertEqual(r['scope'],'partial');self.assertEqual(r['primary_missing'],['composition'])
    def test_invalid_score(self):
        f=self.feedback();f['ratings']['A']['scores']['originality']=float('nan')
        with self.assertRaises(ValueError):trial.review(self.root,self.p,f,'1'*64)
    def test_feedback_hash(self):
        with self.assertRaises(ValueError):trial.review(self.root,self.p,self.feedback(),'2'*64)

@unittest.skipUnless(os.environ.get('MORPHE_BROWSER_TEST')=='1','browser test opt-in')
class Render(unittest.TestCase):
    def test_real_browser_color_geometry_rhythm(self):
        import visual_capture
        import visual_rhythm
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);f=p/'fixture.html'
            f.write_text('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0;background:#fff;color:#001050}section{padding:24px}h1{font:700 32px Arial}</style><main><section id="a"><h1>Fictional fixture</h1><p>Content</p></section><section id="b"><h2>Proof</h2></section></main>')
            report=visual_capture.run([f],p/'out')
            self.assertEqual(len(report['results']),2)
            for row in report['results']:
                self.assertFalse(row['overflow']);self.assertTrue(row['details']['platform_fonts']['h1'][0])
                self.assertFalse(row['details']['js_errors'])
                raster=color.distribution(p/'out'/row['capture'],{'paper':'#FFFFFF','ink':'#001050'})
                self.assertGreater(raster['shares']['paper'],.5)
            self.assertEqual(len(visual_rhythm.analyze(report)['results']),2)

if __name__=='__main__': unittest.main()
