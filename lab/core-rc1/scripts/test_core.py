import unittest, copy, tempfile
from pathlib import Path
from audit import inspect_html, compare, audit
from decision import decision, REQUIRED
ROOT=Path(__file__).resolve().parents[1]
BASE='<html lang="es"><main><h1>Formas</h1><section><button id="b" aria-controls="p">Abrir</button><article id="p"><figure><svg><path/></svg></figure><a href="x">Detalle</a></article></section></main></html>'
class Structure(unittest.TestCase):
 def test_s04(self):
  r=audit(ROOT/'fixtures/s04',['t/index.html','u/index.html','v/index.html']);self.assertEqual([x['status'] for x in r['pairs']],['exact-semantic-match']*3)
 def test_s05(self):
  r=audit(ROOT/'fixtures/s05',['w.html','x.html','y.html']);self.assertTrue(all(x['status']=='different-signatures' for x in r['pairs']))
 def test_s06(self):
  r=audit(ROOT/'fixtures/s06',['z.html','aa.html','ab.html']);self.assertTrue(all(x['status']=='different-signatures' for x in r['pairs']))
 def test_cosmetic(self):
  for changed in [BASE.replace('Formas','Otro título'),BASE.replace('<section>','<section class="radical" style="color:red">'),BASE.replace('<path/>','<circle/><ellipse/>'),BASE.replace('<section>','<section><div><div>').replace('</section>','</div></div></section>'),BASE.replace('id="p"','id="other"').replace('aria-controls="p"','aria-controls="other"')]:
   with self.subTest(changed=changed):self.assertEqual(compare(inspect_html(BASE),inspect_html(changed))['status'],'exact-semantic-match')
 def test_near(self):self.assertEqual(compare(inspect_html(BASE),inspect_html(BASE.replace('</section>','<button>Extra</button></section>')))['status'],'review-near-match')
 def test_broken_ref(self):self.assertIn('Broken aria-controls: p',inspect_html(BASE.replace('id="p"','id="q"'))['issues'])
 def test_dup_id(self):self.assertIn('Duplicate IDs',inspect_html(BASE.replace('id="p"','id="b"'))['issues'])
 def test_unnamed(self):self.assertIn('Potentially unnamed control',inspect_html(BASE.replace('>Abrir<','><'))['warnings'])
 def test_native_warning(self):self.assertTrue(any('native controls' in x for x in inspect_html(BASE.replace('</main>','<select aria-label="Color"></select></main>'))['warnings']))
 def test_meta(self):self.assertTrue(any('metanarrative' in x for x in inspect_html(BASE.replace('Formas','Modo de prueba'))['warnings']))
 def test_empty(self):self.assertEqual(compare(inspect_html('<main/>'),inspect_html(BASE))['status'],'insufficient')
 def test_traversal(self):
  with self.assertRaises(ValueError):audit(ROOT/'fixtures/s06',['z.html','../../SKILL.md'])
 def test_repeated_entry(self):
  with self.assertRaises(ValueError):audit(ROOT/'fixtures/s06',['z.html','z.html'])
class Decision(unittest.TestCase):
 def setUp(self):self.ready={'checks':{k:{'status':'pass','evidence':'test fixture'} for k in REQUIRED},'human':{'decision':'approved','reviewer':'synthetic tester','scope':'unit test','record':'test fixture'}}
 def test_ready(self):self.assertEqual(decision(self.ready)['state'],'eligible-for-manual-promotion');self.assertFalse(decision(self.ready)['auto_promote'])
 def test_no_human(self):self.ready.pop('human');self.assertEqual(decision(self.ready)['state'],'candidate')
 def test_fail(self):self.ready['checks']['keyboard']['status']='fail';self.assertEqual(decision(self.ready)['state'],'blocked')
 def test_missing(self):self.ready['checks'].pop('performance');self.assertIn('performance',decision(self.ready)['missing'])
 def test_empty_evidence(self):self.ready['checks']['visual_review']['evidence']=' ';self.assertEqual(decision(self.ready)['state'],'candidate')
 def test_pending(self):self.ready['checks']['real_navigation']['status']='pending';self.assertEqual(decision(self.ready)['state'],'candidate')
 def test_reject(self):self.ready['human']['decision']='rejected';self.assertEqual(decision(self.ready)['state'],'blocked')
 def test_partial_human(self):self.ready['human'].pop('scope');self.assertEqual(decision(self.ready)['state'],'candidate')
 def test_invalid_checks(self):self.assertEqual(decision({'checks':[]})['state'],'candidate')
if __name__=='__main__':unittest.main(verbosity=2)
