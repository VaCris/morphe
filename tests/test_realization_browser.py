"""Offline selector tests and opt-in local synthetic DOM tests (no LENS delivery)."""
import copy
import os
import unittest
from lab import realization_browser as browser
from test_realization import fixture


def mapping():
    return {'schema':browser.SCHEMA,'nav':'.links','primary':'.action',
            'header':'.masthead','heading':'#destination-title',
            'composition':{'wrapper':'.opening .frame','copy':'.words','media':'.illustration'}}


class SelectorTests(unittest.TestCase):
    def test_explicit_roles_are_preserved(self):
        c,_=fixture();s=mapping();before=copy.deepcopy(s)
        self.assertEqual(browser.validate_selectors(c,s),before)
        self.assertEqual(s,before)

    def test_selector_extensions_refused(self):
        c,_=fixture()
        for value in ('a,button','a[href]','a:has-text("Go")','xpath=//a','*','a >> text=Go','a\n.nav','.x '*50):
            s=mapping();s['primary']=value
            with self.subTest(value=value),self.assertRaises(ValueError):browser.validate_selectors(c,s)

    def test_duplicate_roles_and_extra_fields_refused(self):
        c,_=fixture();s=mapping();s['primary']=s['nav']
        with self.assertRaises(ValueError):browser.validate_selectors(c,s)
        s=mapping();s['target']='https://example.invalid'
        with self.assertRaises(ValueError):browser.validate_selectors(c,s)

    def test_composition_must_match_contract(self):
        c,_=fixture();s=mapping();s['composition']=None
        with self.assertRaises(ValueError):browser.validate_selectors(c,s)
        c['composition']=None
        self.assertEqual(browser.validate_selectors(c,s),s)


HTML='''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><style>
*{box-sizing:border-box}body{margin:0;font:16px sans-serif} .masthead{position:sticky;top:0;background:white;height:60px;z-index:2}.links{display:flex;gap:20px;height:60px;align-items:center;padding:0 20px}.links a{display:inline-flex;align-items:center;height:48px;color:#222}.frame{margin:20px;display:flex;gap:20px}.words,.illustration{flex:1;min-width:0;padding:12px}.illustration{background:#ddd;min-height:140px}.action{display:inline-block;padding:12px}.opening{min-height:700px}#contact{scroll-margin-top:80px;min-height:700px;padding:20px}h2{margin:0}.hidden{visibility:hidden}</style>
<header class="masthead"><nav class="links"><a href="#contact">Contact</a></nav></header>
<main><section class="opening"><div class="frame"><div class="words"><h1>Supply chain</h1><a class="action" href="#contact">Start inquiry</a></div><div class="illustration">Diagram</div></div></section><section id="contact"><h2 id="destination-title">Contact details</h2></section></main>'''


@unittest.skipUnless(os.environ.get('MORPHE_REALIZATION_DOM_TESTS')=='1','Opt-in trusted synthetic DOM tests')
class DOMTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright
        cls.p=sync_playwright().start()
        try:cls.b=cls.p.chromium.launch(executable_path=os.environ.get('MORPHE_CHROMIUM') or None,headless=True)
        except BaseException:cls.p.stop();raise

    @classmethod
    def tearDownClass(cls):
        cls.b.close();cls.p.stop()

    def setUp(self):
        self.ctx=self.b.new_context(viewport={'width':800,'height':600},offline=True,service_workers='block',accept_downloads=False,reduced_motion='reduce')
        self.ctx.route('**/*',lambda r:r.abort());self.ctx.route_web_socket('**/*',lambda ws:ws.close())
        self.page=self.ctx.new_page();self.page.set_default_timeout(3000)
        self.c,_=fixture();self.s=mapping()
        self.page.set_content(HTML)

    def tearDown(self):self.ctx.close()

    def measure(self):return browser.observe(self.page,self.c,self.s)

    def test_real_roles_and_native_activation(self):
        o=self.measure();self.assertEqual(o['visual_height'],600)
        self.assertTrue(o['role_checks']['parentage']);self.assertTrue(o['role_checks']['links_visible'])
        a,t,d=browser.activate(self.page,self.c,self.s,o)
        self.assertTrue(a['focused'] and a['stable']);self.assertTrue(d['fragment_reached']);self.assertTrue(d['heading_hit_and_visible'])
        self.assertGreaterEqual(t['top'],t['header_bottom']-1)

    def test_unrelated_wrapper_is_not_parentage(self):
        self.page.evaluate("()=>{document.querySelector('.frame').after(document.querySelector('.illustration'))}")
        o=self.measure();self.assertEqual(o['observations']['split']['wrapper']['count'],1)
        self.assertFalse(o['role_checks']['parentage'])

    def test_hidden_role_is_not_visible(self):
        self.page.evaluate("()=>{document.querySelector('.illustration').style.visibility='hidden';document.querySelector('.links a').style.opacity='0'}")
        o=self.measure();self.assertEqual(o['observations']['split']['media']['display'],'none');self.assertFalse(o['role_checks']['links_visible'])

    def test_wrong_target_never_activated(self):
        for attr in ('href','target','download'):
            self.page.set_content(HTML)
            self.page.evaluate("([a,v])=>document.querySelector('.action').setAttribute(a,v)",[attr, 'https://example.invalid' if attr=='href' else '_blank' if attr=='target' else 'file'])
            o=self.measure();self.assertFalse(o['role_checks']['activation_eligible']);before=self.page.url
            a,t,d=browser.activate(self.page,self.c,self.s,o)
            self.assertFalse(a['focused']);self.assertIsNone(t);self.assertFalse(d['fragment_reached']);self.assertEqual(self.page.url,before)

    def test_ambiguous_primary_refused(self):
        self.page.evaluate("()=>document.querySelector('.words').append(document.querySelector('.action').cloneNode(true))")
        with self.assertRaisesRegex(Exception,'exactly one'):self.measure()

    def test_occluded_heading_is_not_a_hit(self):
        self.page.evaluate("()=>{const cover=document.createElement('div');cover.style.cssText='position:fixed;inset:0;z-index:10;background:white';document.body.append(cover)}")
        o=self.measure();self.assertFalse(o['observations']['primary']['center_hit'])
        a,t,d=browser.activate(self.page,self.c,self.s,o)
        self.assertTrue(d['fragment_reached']);self.assertFalse(d['heading_hit_and_visible'])

if __name__=='__main__':unittest.main()
