import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'experimental/morphe-alpha/scripts'))
import execution_evidence as e


class ExecutionEvidenceTests(unittest.TestCase):
    def test_serialized_html_blocks(self):
        self.assertEqual(e.html_escape(r'<!DOCTYPE html>\n<html>\n<body>\n<main>Demo</main>\n</body></html>')[0], 4)

    def test_normal_html_and_code_examples(self):
        self.assertEqual(e.html_escape('<main>\n<p>Demo</p>\n</main>'), (0, None))
        self.assertEqual(e.html_escape(r'<pre>\n\n\n</pre><code>\n\n\n</code><script>"\n\n\n"</script><p>Use \n in a string.</p><!-- \n\n\n -->'), (0, None))

    def test_serialized_css_blocks(self):
        self.assertEqual(e.css_escape(r'body {\n color: black;\n margin: 0;\n padding: 1rem;\n}')[0], 3)

    def test_valid_minified_css_and_strings(self):
        self.assertEqual(e.css_escape('body {color:black;margin:0;padding:1rem}'), (0, None))
        self.assertEqual(e.css_escape(r'.a:before{content:"{\n color: a;\n margin: b;\n padding: c"}/* {\n color:a;\n margin:b;\n padding:c */'), (0, None))

    def test_explicit_entry_contract(self):
        root = Path('/synthetic')
        findings = e.inspect(root, 'index.html', '<main>Demo</main>', {}, ['script.js', 'style.css'], {'style.css'})
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]['code'], 'required_entry_link_missing')
        self.assertIn('script.js', findings[0]['detail'])

    def test_no_implicit_link_requirement(self):
        self.assertEqual(e.inspect(Path('/synthetic'), 'index.html', '<main>Demo</main>', {}, [], set()), [])


if __name__ == '__main__':
    unittest.main()
