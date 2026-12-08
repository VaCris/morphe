"""SC01 real CLI integration (no model or browser). Run only in candidate checkout."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from test_contract_review import floor, selectors

ROOT=Path(__file__).resolve().parents[1]
CORE=ROOT/'core/workflow.py'

class ContractReviewCLI(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='morphe-sc01-');self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve();self.project=self.root/'project';self.project.mkdir()
        self.run=self.root/'run';self.run.mkdir(mode=0o700)
        self.assets=self.project/'assets';self.assets.mkdir();(self.assets/'credit.txt').write_text('Synthetic asset')
        self.floor=self.root/'floor.json';self.floor.write_text(json.dumps(floor()))
        self.env={**os.environ,'XDG_STATE_HOME':str(self.root/'state'),'PYTHONDONTWRITEBYTECODE':'1'}
        self.state=self.run/'state.json'

    def cli(self,*args,payload=None,ok=True,unchanged=False,script=CORE):
        before=self.state.read_bytes() if self.state.exists() else None
        p=subprocess.run([sys.executable,'-B',str(script),'--run-dir',str(self.run),*args],cwd=self.project,env=self.env,input=None if payload is None else json.dumps(payload),text=True,capture_output=True,timeout=30)
        self.assertEqual(p.returncode==0,ok,p.stdout+'\n'+p.stderr)
        if unchanged:self.assertEqual(self.state.read_bytes() if self.state.exists() else None,before)
        return json.loads(p.stdout) if ok else p.stderr

    def prepare(self,*extra,contract=True,ok=True,page='marketing-homepage',bind=True,synthesis=True):
        args=['prepare','--project',str(self.project),'--mode','implementation','--compact','--sector','technology-consulting','--page-type',page,'--intent','evaluate-services','--section','hero','--brief','Synthetic reviewed static marketing page with contact anchor.','--require','style.css','--require','script.js','--require-linked','style.css','--require-linked','script.js','--protect','assets','--require-text','Contact']
        if bind:args+=['--bind']
        if synthesis:args+=['--synthesis']
        if contract:args+=['--contract-floor',str(self.floor)]
        return self.cli(*args,*extra,ok=ok)

    def proposal(self,contract=True):
        packet=self.cli('packet','--part','synthesis-template')['data']
        data=packet['template'];data['alternatives']=[{'name':'Editorial','layout':'Single column copy before media','benefit':'Direct task order','tradeoff':'More vertical scrolling'},{'name':'Split','layout':'Two columns on wide screens','benefit':'Adjacent contextual evidence','tradeoff':'More horizontal space needed'}]
        data.update(selected='Editorial',selection_reason='The static task benefits from a clear contact path and compact reading order.')
        data['blueprint']={k:'Specific decision for '+k for k in data['blueprint']}
        data['pattern_decisions']={ident:{'use':False,'reason':'Synthetic fixture does not require this pattern'} for ident in packet['candidate_ids']}
        if contract:data.update(contract=floor(),selectors=selectors())
        return data

    def pending(self):
        self.prepare();data=self.proposal();r=self.cli('synthesize',payload=data)
        self.assertEqual(r['state'],'synthesized_pending_contract_review');self.assertEqual(r['allowed_operations'],['status','packet']);self.assertIsNone(json.loads(self.state.read_bytes())['plan'])
        return self.cli('packet','--part','contract-review')['data']['approval_digest']

    def test_v6_legacy_synthesis_unchanged(self):
        self.prepare(contract=False);r=self.cli('synthesize',payload=self.proposal(False));self.assertEqual(r['state'],'planned');self.assertEqual(json.loads(self.state.read_bytes())['version'],6)
        self.cli('authorize-write','--path','index.html');self.cli('contract-approve','--digest','0'*64,ok=False,unchanged=True)

    def test_opt_in_requires_binding_and_synthesis(self):
        self.prepare(bind=False,ok=False);self.assertFalse(self.state.exists())
        self.prepare(synthesis=False,ok=False);self.assertFalse(self.state.exists())

    def test_pending_denies_all_implementation_operations(self):
        self.pending()
        for args in [('authorize-write','--path','index.html'),('check',),('review',),('finish',),('plan',),('synthesize',)]:
            self.assertIn('contract review pending',self.cli(*args,ok=False,unchanged=True))
        self.assertFalse((self.project/'index.html').exists())
        install=subprocess.run(['node',str(ROOT/'scripts/morphe-alpha.mjs'),'install','--project',str(self.project)],cwd=self.project,env=self.env,text=True,capture_output=True,timeout=30)
        self.assertEqual(install.returncode,0,install.stderr)
        installed=self.project/'.agents/skills/morphe-alpha/core/workflow.py'
        self.assertIn('Unsupported protocol version',self.cli('status',ok=False,unchanged=True,script=installed))

    def test_wrong_digest_and_stale_assets_rejected(self):
        d=self.pending();self.cli('contract-approve','--digest','0'*64,ok=False,unchanged=True)
        (self.assets/'credit.txt').write_text('Changed protected input')
        self.assertIn('baseline changed',self.cli('contract-approve','--digest',d,ok=False,unchanged=True))

    def test_preplan_write_and_weakened_floor_rejected(self):
        self.prepare();p=self.proposal();p['contract']['initial_cta_widths']=[]
        self.cli('synthesize',payload=p,ok=False,unchanged=True)
        p['contract']=floor();(self.project/'index.html').write_text('Unexpected preplan write')
        self.assertIn('changed before plan',self.cli('synthesize',payload=p,ok=False,unchanged=True))

    def test_approval_lifecycle_and_no_replacement(self):
        d=self.pending();r=self.cli('contract-approve','--digest',d);self.assertEqual(r['state'],'planned');self.assertEqual(r['protocol_version'],7)
        self.cli('authorize-write','--path','index.html')
        self.cli('authorize-write','--path','assets/credit.txt',ok=False,unchanged=True)
        self.cli('contract-approve','--digest',d,ok=False,unchanged=True)
        self.cli('synthesize',ok=False,unchanged=True)
        (self.project/'index.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Demo</title><link rel="stylesheet" href="style.css"></head><body><header><nav><a href="#contact">Contact</a></nav></header><main><a class="cta" href="#contact">Contact</a><section id="contact"><h2>Contact</h2></section></main><script src="script.js"></script></body></html>')
        (self.project/'style.css').write_text('html {scroll-behavior:auto;} nav a {display:inline-flex;min-height:44px;}')
        (self.project/'script.js').write_text('"use strict";\n')
        r=self.cli('check');self.assertEqual(r['state'],'checked')
        self.cli('review',payload=dict(composition='Static fixture',content='Contact present',assets='Preserved',interaction='Browser pending',blocking_findings=[],technical_claims=[]))
        r=self.cli('finish');self.assertEqual(r['state'],'candidate_pending_external_review');self.assertFalse(r['completion_allowed'])
        self.assertEqual(self.cli('packet','--part','contract-review')['data']['approval']['digest'],d)

    def test_tampered_approved_state_refused(self):
        d=self.pending();self.cli('contract-approve','--digest',d)
        original=json.loads(self.state.read_bytes());changed=copy.deepcopy(original);changed['contract_review']['proposal']['selectors']['primary']='.other';self.state.write_text(json.dumps(changed))
        self.assertIn('approved contract or plan changed',self.cli('authorize-write','--path','index.html',ok=False,unchanged=True))

    def test_wrong_run_binding_refused(self):
        digest=self.pending()
        original=self.run
        original_bytes=self.state.read_bytes()
        other=self.root/'other';other.mkdir(mode=0o700)
        copied=other/'state.json'
        self.run=other
        try:
            # Empty RUN is refused before the binding lookup.
            self.assertIn('Private run state is missing',self.cli('status',ok=False,unchanged=True))
            self.assertFalse(copied.exists())
            # A structurally valid copied state must reach the actual binding gate.
            fd=os.open(copied,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,'wb') as handle:
                handle.write(original_bytes)
            for args in [('status',),('contract-approve','--digest',digest),('authorize-write','--path','index.html')]:
                error=self.cli(*args,ok=False,unchanged=True)
                self.assertIn('Use the authorized run',error)
                self.assertIn(str(original),error)
                self.assertEqual(copied.read_bytes(),original_bytes)
                self.assertEqual(self.state.read_bytes(),original_bytes)
            self.assertFalse((self.project/'index.html').exists())
        finally:
            self.run=original
        self.assertEqual(self.cli('status')['state'],'synthesized_pending_contract_review')
        self.assertEqual(self.state.read_bytes(),original_bytes)
