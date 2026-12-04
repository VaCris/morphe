import unittest
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'core'))
sys.path.insert(0, str(REPO / 'experimental/morphe-alpha/scripts'))
import source_evidence as e
import source_contract as c

ROOT = Path('/synthetic')

class EvidenceTests(unittest.TestCase):
    def inspect(self, html, css='', scripts=()):
        return e.inspect(ROOT, 'index.html', html, scripts, {ROOT/'site.css':css})

    def codes(self, result):
        return {x['code'] for x in result['findings']}

    def test_features_present(self):
        r = self.inspect('', '@container (width > 30rem) {.x {display:grid}} @media (max-width: 30rem) {.x {display:block}}')
        self.assertEqual({x['feature'] for x in r['source_features']}, set(c.FEATURES))

    def test_comments_strings_and_custom_property_not_features(self):
        r = self.inspect('', '/* @container (width > 1px) {} */ .x {content:"@media (a) {display:grid}"; --display:grid; display:flex;}')
        self.assertEqual(r['source_features'], [])

    def test_direct_and_inherited_contrast(self):
        r = self.inspect('<section class="hero"><form class="form"><label>Time</label></form></section>', ':root {--accent:#e07a5f;} .hero {color:#fff;} .form {background:#fff;} .cta {color:white; background-color:var(--accent);}')
        self.assertEqual(self.codes(r), {'low_contrast_candidate','inherited_label_contrast_candidate'})
        self.assertEqual({x['ratio'] for x in r['findings']}, {1.0,2.95})
        self.assertTrue(all(x['severity']=='warning' for x in r['findings']))

    def test_explicit_form_color_repair(self):
        r = self.inspect('<section class="hero"><form class="form"><label>Time</label></form></section>', '.hero {color:#fff;} .form {background:#fff; color:#222;}')
        self.assertNotIn('inherited_label_contrast_candidate', self.codes(r))

    def test_repeated_unconditional_selector_and_conditional_override(self):
        html = '<section class="hero"><form class="form"><label>Time</label></form></section>'
        css = '.hero {color:#fff;} .form {background-color:rgba(255,255,255,.9);} .form {background-color:#fff;} @media (max-width:600px) {.form {color:#222;}}'
        self.assertIn('inherited_label_contrast_candidate', self.codes(self.inspect(html, css)))

    def test_unknown_gradient_is_not_color_pair(self):
        r = self.inspect('', '.hero {color:#fff; background:linear-gradient(white,black);}')
        self.assertNotIn('low_contrast_candidate', self.codes(r))

    def test_button_candidate_excludes_native_controls_and_direct_references(self):
        html = '<button id="missing">Open</button><button id="present">Open</button><button id="native" popovertarget="popup">Open</button><form><button id="submit">Submit</button></form>'
        r = self.inspect(html, scripts=['document.getElementById("present")'])
        self.assertEqual(len(r['findings']),1)
        self.assertIn('#missing',r['findings'][0]['detail'])

    def test_font_warning_and_local_face(self):
        r = self.inspect('', ':root {--heading:"Custom Serif", serif;} h1 {font-family:var(--heading);} p {font-family:Arial,sans-serif;}')
        self.assertEqual(self.codes(r),{'font_source_unverified'})
        r = self.inspect('', '@font-face {font-family:"Custom Serif";src:url(font.woff2);} h1 {font-family:"Custom Serif", serif;}')
        self.assertEqual(r['findings'],[])

    def test_contract_matches_exact_file_and_feature(self):
        items = c.validate([{'file':'site.css','feature':'css-grid'}],['site.css'])
        self.assertEqual(c.evaluate(items, [{'file':'other.css','feature':'css-grid','line':1}])[0]['status'],'not_observed')
        self.assertEqual(c.evaluate(items, [{'file':'site.css','feature':'css-grid','line':9}])[0]['line'],9)

    def test_contract_rejects_undeclared_and_duplicate(self):
        item={'file':'site.css','feature':'css-grid'}
        for items,files in [([item],[]),([item,item],['site.css']),([{'file':'site.css','feature':'magic'}],['site.css'])]:
            with self.assertRaises(ValueError): c.validate(items,files)

    def test_review_prose_remains_self_reported(self):
        result=c.review_evidence({'composition':'Container queries not tested.'},[])
        self.assertEqual(result['unstructured_feature_mentions'],['container-query'])
        self.assertEqual(result['prose_status'],'self_reported')
        self.assertEqual(result['technical_claims'],[])

if __name__=='__main__': unittest.main()
