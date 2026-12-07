"""Opt-in LENS browser regressions, original minimal synthetic fixtures."""
import os
import tempfile
import unittest
from pathlib import Path

from lab import lens

CONTRACT = {'initial': 'All', 'states': {'All': ['Case A', 'Case B'],
                                        'Identity': ['Case A'], 'Editorial': ['Case B']}}


def fixture(css='', stale=False):
    html = '''<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
    <link rel="stylesheet" href="style.css"></head><body>
    <nav aria-label="Filters"><button aria-pressed="true">All</button>
    <button aria-pressed="false">Identity</button><button aria-pressed="false">Editorial</button></nav>
    <section class="card" data-category="Identity"><figure><img src="assets/work.svg" alt="Synthetic artwork"></figure><h2>Case A</h2></section>
    <section class="card" data-category="Editorial"><h2>Case B</h2></section>
    <div class="scroll" tabindex="0" aria-label="Scrollable records"><div class="wide">Records</div></div>
    <script src="script.js"></script></body></html>'''
    style = '''body{margin:0} .card{width:280px;max-width:100%;overflow:hidden}
    figure{margin:0;width:100%} img{display:block;width:100%;height:auto}
    .scroll{max-width:100%;overflow-x:auto} .wide{width:900px}''' + css
    js = '''document.querySelectorAll('button').forEach(button=>{
    button.addEventListener('click',()=>{
    document.querySelectorAll('button').forEach(item=>item.setAttribute(ATTRIBUTE,String(item===button)));
    document.querySelectorAll('[data-category]').forEach(item=>{
      item.hidden=button.textContent!=='All' && button.textContent!==item.dataset.category;
    });
    });});'''.replace('ATTRIBUTE', "'aria-selected'" if stale else "'aria-pressed'")
    return {'index.html': html.encode(), 'style.css': style.encode(), 'script.js': js.encode(),
            'assets/work.svg': b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 640"><rect width="800" height="640" fill="navy"/></svg>'}


class LensBrowserTests(unittest.TestCase):
    def evaluate(self, data, capture=None):
        return lens.evaluate(data, CONTRACT, os.environ.get('MORPHE_CHROMIUM'), capture)

    def test_local_assets_and_intentional_internal_scroll_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            report = self.evaluate(fixture(), output)
            self.assertEqual(report['outcome'], 'pass', report['checks'])
            self.assertEqual(len(report['measurements']), 12)
            self.assertEqual(len(report['screenshots']), 12)
            for screenshot in report['screenshots']:
                self.assertEqual(lens.digest((output / screenshot['file']).read_bytes()),
                                 screenshot['sha256'])
            initial = report['measurements'][4]['geometry']
            self.assertEqual(initial['broken_images'], 0)
            self.assertGreater(initial['scroll_region_count'], 0)
            self.assertEqual(initial['clipping_count'], 0)

    def test_c01_internal_figure_clip_is_candidate_not_false_pass_of_geometry(self):
        report = self.evaluate(fixture('figure{margin:1em 40px}'))
        initial = report['measurements'][0]['geometry']
        self.assertGreater(initial['clipping_count'], 0)
        self.assertTrue(any(x['element']['tag'] == 'img' and x['x']
                            for x in initial['clipping_candidates']))
        self.assertEqual(report['outcome'], 'pass')
        self.assertIn('Clipping candidates require inspection; internal scrolling is not failure.',
                      report['limits'])

    def test_c01_stale_pressed_state_fails_despite_correct_content(self):
        report = self.evaluate(fixture(stale=True))
        self.assertEqual(report['outcome'], 'fail')
        self.assertTrue(all(x['status'] == 'pass' for x in report['checks']
                            if x['id'].endswith('.items')))
        self.assertTrue(any(x['status'] == 'fail' and x['id'].endswith('.selection')
                            for x in report['checks']))

    def test_o01_document_overflow_fails(self):
        report = self.evaluate(fixture('@media(max-width:640px){.scroll{max-width:none;width:calc(100% + 16px)}}'))
        self.assertEqual(report['outcome'], 'fail')
        self.assertTrue(any(x['status'] == 'fail' and x['id'].startswith('320.')
                            and x['id'].endswith('.overflow') for x in report['checks']))
