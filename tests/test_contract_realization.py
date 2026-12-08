"""SC02 real CORE + LENS integration; browser controls are opt-in."""
import copy
import json
import os
import shutil
from pathlib import Path
from unittest import TestCase, mock, skipUnless
import test_contract_review_cli as cli_fixture
from lab import contract_realization as bridge, lens, realization_browser

HTML='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SC02 demo</title><link rel="stylesheet" href="style.css"></head><body><header><nav><a href="#contact">Contact</a></nav></header><main><section class="hero"><div class="wrapper"><div class="copy"><h1>Operations</h1><p>Connect tasks.</p><a class="cta" href="#contact">Contact</a></div><figure class="media"><img src="assets/diagram.svg" alt="Two connected boxes"></figure></div></section><section id="contact"><h2>Contact</h2><p>Discuss your operation.</p></section></main><script src="script.js"></script></body></html>'''
CSS='''*{box-sizing:border-box}html{scroll-behavior:auto}body{margin:0;font-family:system-ui;color:#172b26;background:#fff}header{padding:0 24px}nav a,.cta{display:inline-flex;align-items:center;min-height:44px;color:#173d34}h1,p{margin:0 0 12px}.wrapper{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:24px;align-items:center}.media{margin:0}.media img{display:block;width:100%;height:auto}#contact{padding:24px;min-height:100vh}#contact h2{margin:0}@media(max-width:719px){.wrapper{grid-template-columns:1fr}}'''
FLEX='''*{box-sizing:border-box}html{scroll-behavior:auto}body{margin:0;font-family:system-ui;color:#172b26;background:#fff}header{padding:0 24px}nav a,.cta{display:inline-flex;align-items:center;min-height:44px;color:#173d34}h1,p{margin:0 0 12px}.wrapper{display:flex;gap:16px;padding:24px;align-items:center}.copy,.media{flex:1;min-width:0}.media{margin:0}.media img{display:block;width:100%;height:auto}#contact{padding:24px;min-height:100vh}#contact h2{margin:0}@media(max-width:719px){.wrapper{flex-direction:column;align-items:stretch}.copy,.media{flex:auto}}'''
SVG='<svg xmlns="http://www.w3.org/2000/svg" width="240" height="80" viewBox="0 0 240 80"><rect x="10" y="10" width="80" height="60" fill="#38594e"/><path d="M90 40H150" stroke="#38594e" stroke-width="4"/><rect x="150" y="10" width="80" height="60" fill="#38594e"/></svg>'

class ContractRealizationTests(TestCase):
    def setUp(self):
        f=cli_fixture.ContractReviewCLI('test_approval_lifecycle_and_no_replacement')
        f.setUp();self.addCleanup(f.doCleanups);self.f=f
        (f.assets/'credit.txt').unlink();(f.assets/'diagram.svg').write_text(SVG)
        self.cap=f.root/'capture';self.cap.mkdir(mode=0o700)
        env=mock.patch.dict(os.environ,{'XDG_STATE_HOME':f.env['XDG_STATE_HOME']});env.start();self.addCleanup(env.stop)

    def pending(self):
        f=self.f;f.prepare();p=f.proposal();p['contract']['composition']={'breakpoint':720,'wide':'left-of','narrow':'above','min_gutter_px':24};p['contract']['initial_cta_widths']=[1440,390,320]
        p['selectors']['composition']={'wrapper':'.wrapper','copy':'.copy','media':'.media'}
        f.cli('synthesize',payload=p)
        return f.cli('packet','--part','contract-review')['data']['approval_digest']

    def checked(self,html=HTML,css=CSS,legacy=False):
        f=self.f
        if legacy:
            f.prepare(contract=False);f.cli('synthesize',payload=f.proposal(False));d='0'*64
        else:
            d=self.pending();f.cli('contract-approve','--digest',d)
        for n,v in [('index.html',html),('style.css',css),('script.js','"use strict";\n')]:
            f.cli('authorize-write','--path',n);(f.project/n).write_text(v)
        self.assertEqual(f.cli('check')['state'],'checked')
        return d

    def collect(self,d):
        return bridge.collect_approved(self.f.project,self.f.run,self.cap,d)

    @staticmethod
    def fake(data,contract,selectors,capture,executable):
        return {'schema':'MORPHE-realization-browser-v1','outcome':'fail','contract':copy.deepcopy(contract),'selectors':copy.deepcopy(selectors),
                'bundle_sha256':{n:lens.digest(v) for n,v in data.items()},'completion_allowed':False,'write_authorized':False}

    def test_pending_and_planned_refused_before_browser(self):
        d=self.pending()
        with mock.patch.object(realization_browser,'collect') as run:
            for approved in [False,True]:
                if approved:self.f.cli('contract-approve','--digest',d)
                before=self.f.state.read_bytes()
                with self.assertRaisesRegex(ValueError,'Checked implementation'):self.collect(d)
                self.assertEqual(self.f.state.read_bytes(),before)
            run.assert_not_called()

    def test_exact_approved_contract_is_used(self):
        d=self.checked();before=self.f.state.read_bytes();state=json.loads(before)
        with mock.patch.object(realization_browser,'collect',side_effect=self.fake) as run:
            r=self.collect(d);run.assert_called_once()
        self.assertEqual(r['contract'],state['contract_review']['proposal']['contract']);self.assertEqual(r['selectors'],state['contract_review']['proposal']['selectors'])
        self.assertEqual(r['approval_digest'],d);self.assertTrue(r['integrity_unchanged']);self.assertEqual(r['integrity']['protocol_version'],7);self.assertEqual(self.f.state.read_bytes(),before)

    def test_wrong_pin_and_default_v6_collector_refused(self):
        d=self.checked()
        with mock.patch.object(realization_browser,'collect') as run:
            with self.assertRaisesRegex(ValueError,'digest mismatch'):self.collect('0'*64)
            with self.assertRaisesRegex(ValueError,'Unsupported CORE'):lens.snapshot(self.f.project,self.f.run)
            run.assert_not_called()

    def test_legacy_snapshot_still_works_but_not_approved_bridge(self):
        d=self.checked(legacy=True);_,i=lens.snapshot(self.f.project,self.f.run);self.assertNotIn('approval_digest',i)
        with mock.patch.object(realization_browser,'collect') as run:
            with self.assertRaisesRegex(ValueError,'Unsupported CORE'):self.collect(d)
            run.assert_not_called()

    def test_tamper_approved_selector_refused(self):
        d=self.checked();s=json.loads(self.f.state.read_bytes());s['contract_review']['proposal']['selectors']['primary']='.other';self.f.state.write_text(json.dumps(s))
        with mock.patch.object(realization_browser,'collect') as run:
            with self.assertRaisesRegex(ValueError,'approved contract or plan changed'):self.collect(d)
            run.assert_not_called()

    def test_stale_source_and_protected_image_refused(self):
        d=self.checked()
        with mock.patch.object(realization_browser,'collect') as run:
            for path in (self.f.project/'style.css',self.f.assets/'diagram.svg'):
                raw=path.read_bytes();path.write_bytes(raw+b'\n')
                with self.assertRaisesRegex(ValueError,'checked fingerprints'):self.collect(d)
                path.write_bytes(raw)
            run.assert_not_called()

    def test_wrong_run_refused(self):
        d=self.checked();other=self.f.root/'other';other.mkdir(mode=0o700);(other/'state.json').write_bytes(self.f.state.read_bytes());(other/'state.json').chmod(0o600)
        with mock.patch.object(realization_browser,'collect') as run:
            with self.assertRaisesRegex(ValueError,'Exact authorized RUN'):bridge.collect_approved(self.f.project,other,self.cap,d)
            run.assert_not_called()

    def test_changes_during_collection_refused(self):
        d=self.checked()
        def changed(*args):
            (self.f.project/'script.js').write_text('"changed";');return self.fake(*args)
        with mock.patch.object(realization_browser,'collect',side_effect=changed):
            with self.assertRaisesRegex(ValueError,'checked fingerprints'):self.collect(d)

    def record_browser(self,name,report):
        self.assertEqual(report['page_errors'],[]);self.assertEqual(report['denied_requests'],[]);self.assertEqual(report['unexpected_events'],[])
        self.assertTrue(report['integrity_unchanged']);self.assertEqual(len(report['screenshots']),6)
        self.assertFalse(report['completion_allowed']);self.assertFalse(report['write_authorized'])
        if os.environ.get('MORPHE_SC02_EVIDENCE'):
            root=Path(os.environ['MORPHE_SC02_EVIDENCE']);lens.directory(root,private=True)
            out=root/name;out.mkdir(mode=0o700)
            shutil.copytree(self.cap,out/'captures')
            (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
            (out/'state.json').write_bytes(self.f.state.read_bytes())
            for path in ('index.html','style.css','script.js','assets/diagram.svg'):
                dst=out/'source'/path;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((self.f.project/path).read_bytes())

    @skipUnless(os.environ.get('MORPHE_REALIZATION_DOM_TESTS')=='1','Opt-in browser integration')
    def test_grid_realizes_approved_contract(self):
        d=self.checked();r=self.collect(d);self.record_browser('grid',r)
        self.assertEqual(r['outcome'],'pass',json.dumps(r['evaluation']['checks']))

    @skipUnless(os.environ.get('MORPHE_REALIZATION_DOM_TESTS')=='1','Opt-in browser integration')
    def test_flex_realizes_same_contract(self):
        d=self.checked(css=FLEX);r=self.collect(d);self.record_browser('flex',r)
        self.assertEqual(r['outcome'],'pass',json.dumps(r['evaluation']['checks']))

    @skipUnless(os.environ.get('MORPHE_REALIZATION_DOM_TESTS')=='1','Opt-in browser integration')
    def test_missing_wrapper_despite_grid_token_fails(self):
        d=self.checked(html=HTML.replace('class="wrapper"','class="different"'));r=self.collect(d);self.record_browser('missing-wrapper',r)
        self.assertEqual(r['outcome'],'fail');self.assertEqual(sum(c['status']=='fail' and c['id']=='composition_parentage' for c in r['collector_checks']),3)
        self.assertEqual(sum(c['status']=='fail' and c['id']=='selector_applicability' for c in r['evaluation']['checks']),3)

    @skipUnless(os.environ.get('MORPHE_REALIZATION_DOM_TESTS')=='1','Opt-in browser integration')
    def test_hidden_required_cta_fails(self):
        d=self.checked(css=CSS+'\n@media(max-width: 400px){.cta{visibility:hidden}}');r=self.collect(d);self.record_browser('hidden-cta',r)
        self.assertEqual(r['outcome'],'fail');failed={(c['viewport'][0],c['id']) for c in r['evaluation']['checks'] if c['status']=='fail'};self.assertIn((320,'promised_initial_cta'),failed);self.assertIn((390,'promised_initial_cta'),failed)
