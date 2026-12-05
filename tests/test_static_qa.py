import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

QA = Path(__file__).resolve().parents[1] / 'experimental/morphe-alpha/scripts/qa.py'


class StaticQATests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')

    def run_qa(self, *args):
        result = subprocess.run([sys.executable, str(QA), '--project', str(self.root), *args],
                                capture_output=True, text=True, timeout=5)
        self.assertTrue(result.stdout, result.stderr)
        return result.returncode, json.loads(result.stdout)

    def codes(self, report):
        return {item['code'] for item in report['findings']}

    def test_installed_qa_and_guides_are_self_contained(self):
        repo = QA.parents[3]
        result = subprocess.run(['node', str(repo / 'scripts/morphe-alpha.mjs'),
                                 'install', '--project', str(self.root)],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        skill = self.root / '.agents/skills/morphe-alpha'
        for name in ('scripts/qa.py', 'scripts/critic.py', 'references/DESIGN-CONTRACT.md', 'references/VISUAL-QA.md'):
            self.assertTrue((skill / name).is_file(), name)
            self.assertEqual((skill / name).read_bytes(), (QA.parents[1] / name).read_bytes())
        self.write('index.html', '<main>Prototype</main>')
        result = subprocess.run([sys.executable, str(skill / 'scripts/qa.py'), '--project', str(self.root)],
                                cwd=self.root, capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('visual_render', json.loads(result.stdout)['pending'])

    def test_missing_deliverables(self):
        code, report = self.run_qa('--require', 'style.css', '--require', 'script.js')
        self.assertEqual(code, 1)
        self.assertEqual(report['status'], 'issues_found')
        self.assertEqual({item['file'] for item in report['findings']},
                         {'index.html', 'style.css', 'script.js'})

    def test_valid_fixture_is_not_visual_approval(self):
        self.write('index.html', '<main id="menu"><a href="#menu">Menu</a>'
                   '<label for="guest">Guest</label><input id="guest">'
                   '<label>Time <input type="time"></label>'
                   '<span id="party-label">Party</span><input aria-labelledby="party-label">'
                   '<input type="hidden"><img src="photo.svg" alt="Dish"></main>')
        self.write('photo.svg', '<svg xmlns="http://www.w3.org/2000/svg"/>')
        code, report = self.run_qa()
        self.assertEqual(code, 0)
        self.assertEqual(report['findings'], [])
        self.assertEqual(report['status'], 'no_static_errors')
        self.assertIn('visual_render', report['pending'])
        self.assertIn('functional_behavior', report['pending'])

    def test_missing_fragment_and_duplicate_id(self):
        self.write('index.html', '<main id="x"><a href="#absent">Go</a><div id="x"></div></main>')
        code, report = self.run_qa()
        self.assertEqual(code, 1)
        self.assertTrue({'missing_fragment', 'duplicate_id'} <= self.codes(report))

    def test_controls_without_labels(self):
        self.write('index.html', '<main><input placeholder="Name"><input type="date">'
                   '<textarea aria-labelledby="missing"></textarea><select aria-label="Choice"></select></main>')
        code, report = self.run_qa()
        self.assertEqual(code, 1)
        self.assertEqual(sum(item['code'] == 'missing_label' for item in report['findings']), 3)

    def test_local_and_external_asset_references(self):
        self.write('index.html', '<link rel="stylesheet" href="css/site.css"><main>'
                   '<img src="missing.png" alt="Dish"><script src="app.js"></script></main>')
        self.write('css/site.css', '/* url(ignored.png) */\n.hero { background: url("https://example.org/photo.jpg"); }\n'
                   '.detail {background: url(../missing.svg)}')
        code, report = self.run_qa()
        self.assertEqual(code, 1)
        self.assertEqual(sum(item['code'] == 'missing_asset' for item in report['findings']), 3)
        self.assertIn('external_asset_unverified', self.codes(report))
        self.assertFalse(any('ignored.png' in item['detail'] for item in report['findings']))

    def test_external_only_remains_unverified(self):
        self.write('index.html', '<main><img src="https://example.org/hero.jpg" alt="Hero"></main>')
        code, report = self.run_qa()
        self.assertEqual(code, 0)
        self.assertEqual(self.codes(report), {'external_asset_unverified'})
        self.assertIn('external_assets', report['pending'])

    def test_no_project_escape_or_symlink_read(self):
        with tempfile.TemporaryDirectory() as outside:
            secret = Path(outside) / 'secret.css'
            secret.write_text('url(SECRET_VALUE)', encoding='utf-8')
            (self.root / 'linked.css').symlink_to(secret)
            self.write('index.html', '<link rel="stylesheet" href="linked.css"><main></main>')
            code, report = self.run_qa()
            self.assertEqual(code, 1)
            self.assertIn('outside_project', self.codes(report))
            self.assertNotIn('SECRET_VALUE', json.dumps(report))

    def test_base_href_blocks_relative_url_assumptions(self):
        self.write('index.html', '<base href="https://example.org/"><main><img src="photo.jpg" alt=""></main>')
        code, report = self.run_qa()
        self.assertEqual(code, 1)
        self.assertIn('unsupported_base', self.codes(report))
        self.assertNotIn('missing_asset', self.codes(report))

    def test_linked_script_syntax_and_repair(self):
        self.write('index.html', '<main><script src="app.js"></script></main>')
        self.write('app.js', 'document.addEventListener("click", () => {')
        code, report = self.run_qa()
        self.assertEqual(code, 1)
        self.assertIn('javascript_syntax_error', self.codes(report))
        self.write('app.js', 'document.addEventListener("click", () => {});')
        code, report = self.run_qa()
        self.assertEqual(code, 0)
        self.assertIn('functional_behavior', report['pending'])

    def test_declared_unlinked_script_is_checked(self):
        self.write('index.html', '<main>Demo</main>')
        self.write('app.js', 'const value =')
        code, report = self.run_qa('--require', 'app.js')
        self.assertEqual(code, 1)
        self.assertIn('javascript_syntax_error', self.codes(report))

    def test_module_link_uses_module_parser(self):
        self.write('index.html', '<script type="module" src="app.js"></script>')
        self.write('app.js', 'export const x = 1;')
        code, report = self.run_qa('--require', 'app.js')
        self.assertEqual(code, 0)
        self.assertEqual(report['critic_checks'][0]['mode'], 'module')

    def test_explicit_content_contract_and_media_warning(self):
        self.write('index.html', '<link rel="stylesheet" href="site.css"><section class="hero"><img src="photo.svg"></section>')
        self.write('site.css', '.hero { background: url(photo.svg); }')
        self.write('photo.svg', '<svg/>')
        code, report = self.run_qa('--require-text', 'Required sentence')
        self.assertEqual(code, 1)
        self.assertTrue({'required_text_missing', 'duplicate_component_media'} <= self.codes(report))
        code, report = self.run_qa()
        self.assertEqual(code, 0)
        self.assertEqual(self.codes(report), {'duplicate_component_media'})

    def test_source_inventory_and_contrast_are_not_rendered_validation(self):
        self.write('index.html', '<link rel="stylesheet" href="site.css"><main class="hero"><form class="form"><label for="x">Date</label><input id="x"></form></main>')
        self.write('site.css', '.hero {display:grid; color:#fff;} .form {background:#fff;}')
        code, report = self.run_qa()
        self.assertEqual(code, 0)
        self.assertIn('inherited_label_contrast_candidate', self.codes(report))
        self.assertEqual(report['source_features'][0]['feature'], 'css-grid')
        self.assertIn('contrast', report['pending'])

    def test_pulse_serialization_and_missing_entry_link(self):
        self.write('index.html', r'<!DOCTYPE html>\n<html>\n<head><link rel="stylesheet" href="style.css"></head>\n<body><main>Demo</main>\n</body></html>')
        self.write('style.css', r'body {\n color: black;\n margin: 0;\n padding: 1rem;\n}')
        self.write('script.js', 'const value = 1;')
        args = ('--require', 'style.css', '--require', 'script.js', '--require-linked', 'style.css', '--require-linked', 'script.js')
        code, report = self.run_qa(*args)
        self.assertEqual(code, 1)
        self.assertTrue({'literal_newline_markup', 'literal_newline_stylesheet', 'required_entry_link_missing'} <= self.codes(report))
        self.write('index.html', '<link rel="stylesheet" href="style.css"><main>Demo</main><script src="script.js"></script>')
        self.write('style.css', 'body {color:black;margin:0;padding:1rem}')
        code, report = self.run_qa(*args)
        self.assertEqual(code, 0)
        self.assertIn('functional_behavior', report['pending'])

    def test_non_executable_script_does_not_satisfy_link_contract(self):
        self.write('index.html', '<script type="application/json" src="script.js"></script>')
        self.write('script.js', 'const value = 1;')
        code, report = self.run_qa('--require', 'script.js', '--require-linked', 'script.js')
        self.assertEqual(code, 1)
        self.assertIn('required_entry_link_missing', self.codes(report))

    def test_wrong_entry_resource_kind_does_not_satisfy_contract(self):
        self.write('index.html', '<link rel="stylesheet" href="script.js">')
        self.write('script.js', 'const value = 1;')
        code, report = self.run_qa('--require', 'script.js', '--require-linked', 'script.js')
        self.assertEqual(code, 1)
        self.assertIn('required_entry_link_missing', self.codes(report))


if __name__ == '__main__':
    unittest.main()
