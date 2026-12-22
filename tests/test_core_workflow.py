import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / 'core/workflow.py'


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.project = base / 'project'
        self.project.mkdir()
        self.run = base / 'run'
        self.run.mkdir(mode=0o700)
        (self.project / 'assets').mkdir()
        (self.project / 'assets/photo.txt').write_text('original')

    def call(self, *args, data=None, ok=True, core=CORE):
        result = subprocess.run([sys.executable, str(core), '--run-dir', str(self.run), *args],
                                input=json.dumps(data) if data is not None else None,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def prepare(self, *, page='marketing-homepage', intent='reserve', core=CORE, required_text=(), synthesis=False, required_links=()):
        return self.call('prepare', '--project', str(self.project), '--sector', 'hospitality',
                         '--page-type', page, '--intent', intent, '--section', 'hero',
                         '--section', 'forms', '--brief', 'Fictional test page; local demo only.',
                         '--require', 'style.css', '--require', 'script.js', '--protect', 'assets',
                         *['--require-text=' + value for value in required_text], *['--require-linked=' + name for name in required_links], *(['--synthesis'] if synthesis else []), core=core)

    def plan(self, *, decisions=None, ok=True, core=CORE, commitments=()):
        if decisions is None:
            decisions = {'PAT-001': {'use': True, 'reason': 'Suitable image'},
                         'PAT-002': {'use': False, 'reason': 'Different pacing'}}
        return self.call('plan', data={**{k: 'Concrete proposed decision' for k in
                         ('direction', 'layout', 'media', 'typography', 'components', 'responsive', 'content')},
                         'pattern_decisions': decisions, 'technical_commitments': list(commitments)}, ok=ok, core=core)

    def build(self, broken=False):
        (self.project / 'index.html').write_text('<main id="reserve"><a href="#' +
            ('missing' if broken else 'reserve') + '">Reserve</a></main>', encoding='utf-8')
        (self.project / 'style.css').write_text('main { max-width: 100%; }')
        (self.project / 'script.js').write_text('"use strict";')

    def review(self, blockers=None, ok=True, claims=(), composition='Source review only'):
        return self.call('review', data={'composition': composition, 'content': 'Compared brief',
                         'assets': 'Compared supplied files', 'interaction': 'Browser pending',
                         'blocking_findings': blockers or [], 'technical_claims': list(claims)}, ok=ok)

    def test_prepare_retrieves_real_candidates_and_guides(self):
        result = self.prepare()
        self.assertEqual(result['state'], 'prepared')
        self.assertEqual([p['id'] for p in result['packet']['patterns']['hero']['patterns']],
                         ['PAT-001', 'PAT-002'])
        self.assertEqual(result['packet']['patterns']['forms']['status'], 'no_matches')
        self.assertEqual({s['reference_id'] for s in result['packet']['context']['sources']}, {'REF-001','REF-002'})
        self.assertIn('DESIGN-SYSTEM.md', result['packet']['guides'])
        discovery = self.call('packet', '--part', 'discovery')['data']
        self.assertEqual(discovery['source_count'], 59)
        self.assertEqual(discovery['sections']['hero']['sources'][0]['id'], 'SRC-013')
        self.assertTrue(all(r['status']=='discovery_lead' for r in discovery['sections']['hero']['sources']))
        self.assertEqual(discovery, result['packet']['discovery'])

        self.assertFalse(result['completion_allowed'])
        self.assertEqual((self.run/'state.json').stat().st_mode & 0o777, 0o600)

    def test_prepare_explicit_discovery_routes_and_legacy_packet(self):
        result = self.call('prepare', '--project', str(self.project), '--sector', 'software',
                           '--page-type', 'operations-dashboard', '--intent', 'compare-locations',
                           '--section', 'dashboard', '--brief', 'Synthetic dashboard.',
                           '--category', 'ux-product', '--topic', 'app-prototyping')
        discovery = result['packet']['discovery']
        self.assertEqual(discovery['topics']['app-prototyping']['sources'][0]['id'], 'SRC-059')
        self.assertIn('SRC-059', {r['id'] for r in discovery['categories']['ux-product']['sources']})
        queue = discovery['research_queue']
        self.assertEqual(queue['recommended_ids'][0], 'SRC-059')
        self.assertEqual(len(queue['sources']), len({r['id'] for r in queue['sources']}))
        self.assertEqual(self.call('packet', '--part', 'discovery')['data'], discovery)
        self.assertEqual(result['packet']['patterns']['dashboard']['patterns'], [])
        state_path = self.run / 'state.json'
        state = json.loads(state_path.read_text())
        # Prepared beta.2 packets have discovery groups but no research queue.
        del state['packet']['discovery']['research_queue']
        state_path.write_text(json.dumps(state))
        before = state_path.read_bytes()
        self.assertEqual(self.call('packet', '--part', 'discovery')['data'], state['packet']['discovery'])
        self.assertEqual(state_path.read_bytes(), before)
        del state['packet']['discovery']
        state_path.write_text(json.dumps(state))
        before = state_path.read_bytes()
        self.assertEqual(self.call('packet', '--part', 'discovery')['data']['status'], 'not_prepared')
        self.assertEqual(state_path.read_bytes(), before)

    def test_no_fallback_on_dashboard(self):
        result = self.prepare(page='operations-dashboard', intent='compare-locations')
        self.assertEqual(result['packet']['patterns']['hero']['patterns'], [])
        self.plan(decisions={})

    def test_no_skipping_plan_or_review(self):
        self.prepare()
        self.call('check', ok=False)
        self.call('finish', ok=False)
        self.plan()
        self.build()
        self.call('check')
        self.call('finish', ok=False)

    def test_plan_rejects_unknown_or_missing_pattern_decisions(self):
        self.prepare()
        self.plan(decisions={}, ok=False)
        self.plan(decisions={'PAT-999': {'use': True, 'reason': 'Invented'}}, ok=False)
        self.plan()

    def test_preplan_write_is_detected(self):
        self.prepare()
        self.build()
        self.plan(ok=False)

    def test_missing_files_and_broken_fragment_require_repair(self):
        self.prepare(); self.plan()
        result = self.call('check', ok=False)
        self.assertEqual(result['state'], 'repair_required')
        self.assertIn('missing_deliverable', {x['code'] for x in result['qa']['findings']})
        self.build(broken=True)
        result = self.call('check', ok=False)
        self.assertIn('missing_fragment', {x['code'] for x in result['qa']['findings']})
        self.build()
        self.assertEqual(self.call('check')['state'], 'checked')

    def test_protected_asset_modification_blocks(self):
        self.prepare(); self.plan(); self.build()
        (self.project/'assets/photo.txt').write_text('modified')
        result = self.call('check', ok=False)
        self.assertIn('protected_files_changed', result['blockers'])

    def test_stale_review_requires_new_check(self):
        self.prepare(); self.plan(); self.build(); self.call('check'); self.review()
        (self.project/'style.css').write_text('main { color: red; }')
        self.assertEqual(self.call('status', ok=False)['state'], 'stale')
        self.call('finish', ok=False)
        self.call('check'); self.call('finish', ok=False)
        self.review()
        self.assertEqual(self.call('finish')['state'], 'candidate_pending_external_review')

    def test_reported_critical_findings_block_finish(self):
        self.prepare(); self.plan(); self.build(); self.call('check')
        self.review(['Overlay covers booking action'])
        self.call('finish', ok=False)

    def test_finish_never_claims_external_validation(self):
        self.prepare(); self.plan(); self.build(); self.call('check'); self.review()
        result = self.call('finish')
        self.assertEqual(result['state'], 'candidate_pending_external_review')
        self.assertFalse(result['completion_allowed'])
        self.assertIn('visual_render', result['pending'])
        self.assertIn('functional_behavior', result['pending'])
        self.assertEqual(result['review_evidence'], 'self_reported')
        (self.project/'assets/new.txt').write_text('unexpected')
        self.assertEqual(self.call('status', ok=False)['state'], 'stale')

    def test_run_directory_must_be_external_and_private(self):
        self.run = self.project/'run'
        self.run.mkdir(mode=0o700)
        self.call('prepare', '--project', str(self.project), '--sector', 'hospitality',
                  '--page-type', 'marketing-homepage', '--intent', 'reserve', '--section', 'hero',
                  '--brief', 'test', ok=False)
        self.assertFalse((self.run/'state.json').exists())
        self.run = self.project.parent/'public'
        self.run.mkdir(mode=0o755)
        # mkdir is filtered by umask; make the non-private fixture explicit.
        self.run.chmod(0o755)
        self.assertEqual(self.run.stat().st_mode & 0o777, 0o755)
        self.call('prepare', '--project', str(self.project), '--sector', 'hospitality',
                  '--page-type', 'marketing-homepage', '--intent', 'reserve', '--section', 'hero',
                  '--brief', 'test', ok=False)
        self.assertFalse((self.run/'state.json').exists())

    def test_declared_path_cannot_escape_project(self):
        self.call('prepare', '--project', str(self.project), '--sector', 'hospitality',
                  '--page-type', 'marketing-homepage', '--intent', 'reserve', '--section', 'hero',
                  '--brief', 'test', '--require', '../escape', ok=False)
        self.assertFalse((self.run/'state.json').exists())

    def test_installed_core_runs_outside_checkout(self):
        result = subprocess.run(['node', str(ROOT/'scripts/morphe-alpha.mjs'), 'install',
                                 '--project', str(self.project)], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        installed = self.project/'.agents/skills/morphe-alpha/core/workflow.py'
        self.assertTrue(installed.is_file())
        result = self.prepare(core=installed)
        self.assertEqual(result['state'], 'prepared')
        self.plan(core=installed)
        self.build()
        self.assertEqual(self.call('check', core=installed)['state'], 'checked')

    def test_critic_blocks_review_until_syntax_and_literal_contract_repaired(self):
        self.prepare(required_text=('Required sentence',))
        self.plan()
        self.build()
        (self.project/'script.js').write_text('document.addEventListener("click", () => {')
        report = self.call('check', ok=False)
        self.assertEqual(report['state'], 'repair_required')
        codes = {x['code'] for x in report['qa']['findings']}
        self.assertTrue({'javascript_syntax_error', 'required_text_missing'} <= codes)
        self.review(ok=False)
        self.call('finish', ok=False)
        (self.project/'script.js').write_text('document.addEventListener("click", () => {});')
        (self.project/'index.html').write_text('<main>Required sentence</main>')
        self.assertEqual(self.call('check')['state'], 'checked')
        self.review()
        self.assertEqual(self.call('finish')['state'], 'candidate_pending_external_review')

    def test_source_commitment_and_review_claim_use_real_linked_css(self):
        grid = {'file':'style.css','feature':'css-grid'}
        container = {'file':'style.css','feature':'container-query'}
        self.prepare()
        self.plan(commitments=[grid])
        self.build()
        (self.project/'index.html').write_text('<link rel="stylesheet" href="style.css"><main>Demo</main>')
        (self.project/'style.css').write_text('main {display:flex;}')
        failed = self.call('check', ok=False)
        self.assertEqual(failed['state'], 'repair_required')
        self.assertIn('technical_commitment_not_observed', {x['code'] for x in failed['qa']['findings']})
        (self.project/'style.css').write_text('main {display:grid;}')
        checked = self.call('check')
        self.assertEqual(checked['qa']['plan_source_evidence'][0]['status'], 'source_observed')
        self.assertIn('CR-004', self.review(claims=[container], ok=False))
        self.assertEqual(self.call('status')['state'], 'checked')
        reviewed = self.review(claims=[grid])
        self.assertEqual(reviewed['review_source_evidence']['technical_claims'][0]['status'], 'source_observed')
        self.assertEqual(self.call('finish')['state'], 'candidate_pending_external_review')

    def test_undeclared_commitment_rejected_and_prose_not_promoted(self):
        self.prepare()
        self.plan(commitments=[{'file':'unknown.css','feature':'css-grid'}], ok=False)
        self.plan()
        self.build()
        self.call('check')
        result = self.review(composition='Container queries not verified.')
        self.assertEqual(result['review_source_evidence']['unstructured_feature_mentions'], ['container-query'])
        self.assertEqual(result['review_evidence'], 'self_reported')
        self.assertIn('review_evidence_validation', result['pending'])

    def test_synthesis_required_blocks_direct_plan_and_registers_blueprint_atomically(self):
        self.prepare(synthesis=True)
        self.assertIn('SYNTHESIS required', self.plan(ok=False))
        packet = self.call('packet', '--part', 'synthesis-template')['data']
        self.assertEqual(packet['candidate_ids'], ['PAT-001','PAT-002'])
        self.assertEqual(packet['sections_without_matches'], ['forms'])
        data = packet['template']
        data['alternatives'] = [
            dict(name='Editorial', layout='Text beside image', benefit='Explain offering', tradeoff='Less immersive'),
            dict(name='Immersive', layout='Image above copy', benefit='Set atmosphere', tradeoff='More scrolling')]
        data['selected'] = 'Editorial'
        data['selection_reason'] = 'Explains the offering before booking'
        data['blueprint'] = {k:'Synthetic concrete '+k for k in data['blueprint']}
        data['pattern_decisions'] = {k:{'use':False,'reason':'Not used'} for k in packet['candidate_ids']}
        original = (self.run/'state.json').read_bytes()
        self.assertIn('CR-006', self.call('synthesize', data=data, ok=False))
        self.assertEqual((self.run/'state.json').read_bytes(), original)
        for v in data['pattern_decisions'].values():
            v['reason'] = 'The supplied fixture does not require this photographic composition'
        result = self.call('synthesize', data=data)
        self.assertTrue(result['synthesis_recorded'])
        self.assertEqual([h['state'] for h in result['history']], ['prepared','synthesized','planned'])
        self.assertEqual(self.call('packet','--part','blueprint')['data'], data)
        self.call('synthesize', data=data, ok=False)
        self.build()
        self.call('check')
        self.review()
        self.assertEqual(self.call('finish')['state'], 'candidate_pending_external_review')

    def test_synthesis_cannot_be_enabled_by_agent_or_after_preplan_write(self):
        self.prepare()
        self.assertIn('not enabled', self.call('synthesize', data={}, ok=False))

    def test_synthesis_detects_preplan_file_change(self):
        self.prepare(synthesis=True)
        self.build()
        self.assertIn('Declared files changed', self.call('synthesize', data={}, ok=False))

    def test_explicit_entry_link_contract_blocks_check_and_finish(self):
        self.prepare(required_links=('script.js','style.css'))
        self.plan(); self.build()
        report = self.call('check', ok=False)
        self.assertIn('required_entry_link_missing', {x['code'] for x in report['qa']['findings']})
        self.call('finish', ok=False)
        (self.project/'index.html').write_text('<link rel="stylesheet" href="style.css"><main>Demo</main><script src="script.js"></script>')
        self.assertEqual(self.call('check')['state'], 'checked')
        self.review()
        self.assertEqual(self.call('finish')['state'], 'candidate_pending_external_review')


if __name__ == '__main__':
    unittest.main()
