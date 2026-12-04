import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'experimental/morphe-alpha/scripts'))
import critic


class CriticTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def inspect(self, html='', scripts=None, styles=None, required=()):
        return critic.inspect(self.root, 'index.html', html, scripts or {}, styles or {}, required)

    def script(self, source, mode='commonjs'):
        path = self.root / 'script.js'
        path.write_text(source, encoding='utf-8')
        return self.inspect(scripts={path: {mode}})

    @unittest.skipUnless(shutil.which('node'), 'Node required')
    def test_unclosed_handler_is_blocking(self):
        report = self.script("document.addEventListener('click', () => {\n console.log('demo');\n")
        finding = report['findings'][0]
        self.assertEqual(finding['code'], 'javascript_syntax_error')
        self.assertEqual(finding['severity'], 'error')
        self.assertEqual(finding['file'], 'script.js')
        self.assertEqual(finding['rule'], 'CR-001')

    @unittest.skipUnless(shutil.which('node'), 'Node required')
    def test_valid_source_is_parsed_not_executed(self):
        report = self.script("throw new Error('must not run');\n")
        self.assertEqual(report['findings'], [])
        self.assertEqual(report['checks'][0]['status'], 'passed')

    @unittest.skipUnless(shutil.which('node'), 'Node required')
    def test_module_syntax_is_supported(self):
        self.assertEqual(self.script('export const x = 1;', 'module')['findings'], [])

    def test_missing_node_is_not_a_pass(self):
        path = self.root / 'script.js'
        path.write_text('const x = 1;')
        with patch.dict(os.environ, {'PATH': ''}):
            report = self.inspect(scripts={path: {'commonjs'}})
        self.assertEqual(report['findings'][0]['code'], 'javascript_check_unavailable')
        self.assertEqual(report['checks'][0]['status'], 'unavailable')

    def test_same_asset_in_component_background_and_image_warns(self):
        html = '<section class="opening">\n<img src="assets/hero.jpg">\n</section>'
        styles = {self.root/'site.css': '.opening { background: url(assets/hero.jpg) center/cover; }'}
        report = self.inspect(html, styles=styles)
        finding = report['findings'][0]
        self.assertEqual(finding['code'], 'duplicate_component_media')
        self.assertEqual(finding['severity'], 'warning')
        self.assertEqual(finding['line'], 2)
        self.assertEqual(finding['related']['file'], 'site.css')

    def test_same_image_in_unrelated_component_does_not_warn(self):
        html = '<section class="opening"></section><aside><img src="assets/hero.jpg"></aside>'
        styles = {self.root/'site.css': '.opening { background-image: url(assets/hero.jpg); }'}
        self.assertEqual(self.inspect(html, styles=styles)['findings'], [])

    def test_commented_background_is_not_evidence(self):
        html = '<section class="opening"><img src="hero.jpg"></section>'
        styles = {self.root/'site.css': '/* .opening { background: url(hero.jpg); } */'}
        self.assertEqual(self.inspect(html, styles=styles)['findings'], [])

    def test_required_text_matches_across_inline_markup(self):
        html = '<main>Una <strong>cocina</strong> contemporánea.</main>'
        self.assertEqual(self.inspect(html, required=['Una cocina contemporánea.'])['findings'], [])

    def test_required_text_in_script_or_hidden_markup_is_not_evidence(self):
        html = '<head><title>Reserva local</title></head><main><script>"Reserva local"</script><p hidden>Reserva local</p></main>'
        report = self.inspect(html, required=['Reserva local'])
        self.assertEqual(report['findings'][0]['code'], 'required_text_missing')
        self.assertEqual(report['findings'][0]['severity'], 'error')

    def test_no_required_content_is_not_assumed(self):
        report = self.inspect('<main>Dashboard</main>')
        self.assertEqual(report['findings'], [])
        self.assertIn('semantic_plan_alignment', report['pending'])


if __name__ == '__main__':
    unittest.main()
