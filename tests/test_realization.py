import copy
import unittest
from lab.realization import SCHEMA, evaluate, compare, validate_contract


def rect(x,y,w,h):
    return {'left':x,'top':y,'right':x+w,'bottom':y+h,'width':w,'height':h}


def fixture():
    c={'schema':SCHEMA,'viewports':[[800,600]],'target':'#contact',
       'composition':{'breakpoint':600,'wide':'left-of','narrow':'above','min_gutter_px':20},
       'nav_min_height':44,'initial_cta_widths':[],'reduced_motion':True}
    b=lambda r: {'rect':r,'count':1,'display':'block'}
    row={'viewport':[800,600],'visual_height':600,
         'geometry':{'layout':800,'document':800,'visual':800,'scale':1,'nodes':20,'scanned':20,'broken_images':0,'clipping_count':0},
         'observations':{'nav':rect(0,0,800,60),'links':[{'label':'Contact','href':'#contact','rect':rect(640,5,100,50),'within':True}],
            'primary':{'rect':rect(30,190,150,45),'href':'#contact','fully_visible':True,'center_hit':True},
            'target_count':1,'scroll_behavior':'auto','reduced':True,
            'split':{'wrapper':b(rect(20,70,760,400)),'copy':b(rect(20,80,340,250)),'media':b(rect(400,80,380,250))}},
         'activation':{'focused':True,'stable':True},
         'target':{'top':70,'bottom':110,'left':20,'right':760,'header_bottom':60,'visible_height':600,'visible_width':800,'scroll_y':500,'heading_visible':True}}
    return c,[row]


def statuses(c,rows): return {i['id']:i['status'] for i in evaluate(c,rows)['checks']}


class RealizationTests(unittest.TestCase):
    def test_valid_roles_and_no_mutation(self):
        c,r=fixture();before=copy.deepcopy((c,r));result=evaluate(c,r)
        self.assertEqual(result['outcome'],'pass');self.assertEqual((c,r),before)
        self.assertFalse(result['completion_allowed']);self.assertFalse(result['write_authorized'])

    def test_missing_wrapper_not_realized(self):
        c,r=fixture();r[0]['observations']['split']['wrapper']=None
        result=statuses(c,r)
        self.assertEqual([k for k,v in result.items() if v=='fail'],['selector_applicability','planned_geometry','hero_gutters'])

    def test_duplicate_or_hidden_roles_fail(self):
        for change in ({'count':2},{'display':'none'},{'rect':rect(20,80,0,250)}):
            c,r=fixture();r[0]['observations']['split']['copy'].update(change)
            self.assertEqual(statuses(c,r)['planned_geometry'],'fail')

    def test_role_relation_is_not_fixed_style(self):
        c,r=fixture();c['composition']['wide']='right-of'
        self.assertEqual(statuses(c,r)['planned_geometry'],'fail')
        s=r[0]['observations']['split'];s['copy'],s['media']=s['media'],s['copy']
        self.assertEqual(statuses(c,r)['planned_geometry'],'pass')
        c['composition']=None;r[0]['observations']['split']=None
        self.assertNotIn('planned_geometry',statuses(c,r))

    def test_claim_flags_do_not_override_geometry(self):
        c,r=fixture();r[0]['observations']['links'][0]['rect']=rect(760,5,100,50)
        r[0]['target']['top']=20;r[0]['target']['bottom']=50
        self.assertEqual(statuses(c,r)['nav_bounds'],'fail')
        self.assertEqual(statuses(c,r)['primary_anchor'],'fail')

    def test_cta_loss_outside_contract_is_advisory(self):
        c,r=fixture();after=copy.deepcopy(r);after[0]['observations']['primary']['rect']=rect(30,590,150,45)
        result=compare(c,r,after)
        self.assertEqual(result['regressions'],[])
        self.assertEqual(result['advisory_losses'],[{'viewport':[800,600],'id':'initial_cta_visibility_lost','required':False}])
        c['initial_cta_widths']=[800];result=compare(c,r,after)
        self.assertEqual(result['regressions'],[{'viewport':[800,600],'id':'promised_initial_cta'}])
        self.assertTrue(result['advisory_losses'][0]['required'])

    def test_reduced_motion_and_anchor_are_independent(self):
        c,r=fixture();r[0]['observations']['scroll_behavior']='smooth';r[0]['observations']['primary']['href']='#elsewhere'
        result=statuses(c,r)
        self.assertEqual(result['reduced_motion'],'fail');self.assertEqual(result['primary_anchor'],'fail')
        self.assertEqual(result['planned_geometry'],'pass')

    def test_fail_closed_on_malformed_or_incomplete_geometry(self):
        for patch in ({'scanned':19},{'visual':float('nan')},{'scale':0},{'nodes':True}):
            c,r=fixture();r[0]['geometry'].update(patch)
            with self.subTest(patch=patch),self.assertRaises(ValueError):evaluate(c,r)
        c,r=fixture();r[0]['observations']['primary']['rect']['width']=3
        with self.assertRaises(ValueError):evaluate(c,r)

    def test_contract_and_coverage_are_bounded(self):
        for patch in ({'target':'https://example.com'},{'viewports':[[800,600],[800,500]]},{'initial_cta_widths':[320]},{'nav_min_height':True}):
            c,r=fixture();c.update(patch)
            with self.subTest(patch=patch),self.assertRaises(ValueError):validate_contract(c)
        c,r=fixture()
        with self.assertRaises(ValueError):evaluate(c,[])
        r[0]['viewport']=[801,600]
        with self.assertRaises(ValueError):evaluate(c,r)

    def test_clipping_increase_is_not_silent(self):
        c,r=fixture();after=copy.deepcopy(r);after[0]['geometry']['clipping_count']=1
        self.assertEqual(compare(c,r,after)['advisory_losses'],[{'viewport':[800,600],'id':'clipping_candidates_increased'}])

if __name__=='__main__':unittest.main()
