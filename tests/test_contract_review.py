import copy
import unittest
from lab import contract_review as cr

RUN='/tmp/sc01-run'

def floor():
    return dict(schema='MORPHE-realization-contract-v1',viewports=[[1440,900],[390,844],[320,568]],target='#contact',composition=None,nav_min_height=44,initial_cta_widths=[1440,390],reduced_motion=True)

def selectors():
    return dict(schema='MORPHE-realization-selectors-v1',nav='nav',header='header',primary='.cta',heading='#contact h2',composition=None)

def state():
    s=dict(version=7,project='/tmp/sc01-project',mode='static-implementation',capability_mode='implementation',entry='index.html',files=['index.html','style.css','script.js'],protect=['assets'],brief='Synthetic task',required_text=['Contact'],required_links=['style.css','script.js'],baseline={'index.html':None,'style.css':None,'script.js':None},protected_baseline={'assets':'directory'},candidates=[],packet={'context':{'query':{'page_type':'marketing-homepage'}}},synthesis_required=True,state='prepared',plan=None,synthesis=None)
    cr.initialize(s,RUN,floor());return s

def pending():
    s=state();cr.propose(s,RUN,{'selected':'Editorial'},{'direction':'Editorial'},floor(),selectors());s['state']=cr.PENDING;return s

def now(s):return dict(files=s['baseline'],protected=s['protected_baseline'])

class ContractReviewTests(unittest.TestCase):
    def test_prepared_identity_bound_to_run(self):
        s=pending()
        with self.assertRaisesRegex(ValueError,'identity changed'):cr.proposal_view(s,'/tmp/other')
    def test_pending_never_sets_plan(self):
        s=pending();self.assertIsNone(s['plan']);self.assertFalse(cr.proposal_view(s,RUN)['write_authorized'])
    def test_floor_rejects_weakened_requirements(self):
        for k,v in [('viewports',[[1440,900],[390,844]]),('target','#other'),('nav_min_height',43),('initial_cta_widths',[1440]),('reduced_motion',False)]:
            s=state();c=floor();c[k]=v;original=copy.deepcopy(s)
            with self.assertRaises(ValueError):cr.propose(s,RUN,{}, {}, c,selectors())
            self.assertEqual(s,original)
    def test_can_add_composition_and_stronger_constraints(self):
        s=state();c=floor();c.update(nav_min_height=48,initial_cta_widths=[1440,390,320],composition={'breakpoint':720,'wide':'left-of','narrow':'above','min_gutter_px':24});sel=selectors();sel['composition']={'wrapper':'.hero .container','copy':'.copy','media':'.media'}
        cr.propose(s,RUN,{}, {}, c,sel);self.assertIsNone(s['plan'])
    def test_invalid_role_mapping_rejected(self):
        s=state();sel=selectors();sel['primary']='a:visible'
        with self.assertRaises(ValueError):cr.propose(s,RUN,{}, {},floor(),sel)
    def test_approval_digest_and_projection(self):
        s=pending();d=cr.proposal_view(s,RUN)['approval_digest'];original=copy.deepcopy(s)
        for wrong,plan in [('0'*64,{'direction':'Editorial'}),(d,{'direction':'Other'})]:
            with self.assertRaises(ValueError):cr.approve(s,RUN,wrong,now(s),plan)
            self.assertEqual(s,original)
    def test_stale_baseline_refused(self):
        s=pending();d=cr.proposal_view(s,RUN)['approval_digest'];n=copy.deepcopy(now(s));n['protected']['assets']='changed'
        with self.assertRaisesRegex(ValueError,'baseline changed'):cr.approve(s,RUN,d,n,{'direction':'Editorial'})
    def test_valid_approval_and_no_reapproval(self):
        s=pending();d=cr.proposal_view(s,RUN)['approval_digest'];cr.approve(s,RUN,d,now(s),{'direction':'Editorial'});s['state']='planned';cr.assert_approved(s,RUN)
        with self.assertRaises(ValueError):cr.approve(s,RUN,d,now(s),{'direction':'Editorial'})
    def test_approved_contract_and_plan_tampering_refused(self):
        s=pending();d=cr.proposal_view(s,RUN)['approval_digest'];cr.approve(s,RUN,d,now(s),{'direction':'Editorial'});s['state']='planned'
        for mutate in [lambda x:x['contract_review']['proposal']['selectors'].update(primary='.other'),lambda x:x['plan'].update(direction='Other'),lambda x:x['synthesis'].update(selected='Other'),lambda x:x.update(brief='Different task')]:
            copy_s=copy.deepcopy(s);mutate(copy_s)
            with self.assertRaises(ValueError):cr.assert_approved(copy_s,RUN)
    def test_unsupported_tasks_refused(self):
        s=state();s['packet']['context']['query']['page_type']='dashboard'
        with self.assertRaisesRegex(ValueError,'unsupported tasks'):cr.initialize(s,RUN,floor())
