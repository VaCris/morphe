import copy
import json
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'atlas'))
from creative_gate import compare, review, digest, SCHEMA


def png(width, height, color):
    def chunk(tag, payload):
        return struct.pack('>I', len(payload)) + tag + payload + struct.pack('>I', zlib.crc32(tag + payload))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width,height,8,2,0,0,0))
            + chunk(b'IDAT', zlib.compress((b'\0' + bytes(color)*width)*height)) + chunk(b'IEND', b''))


class CreativeGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.manifest = {'schema': SCHEMA, 'task': 'A fictional studio homepage for evaluating software projects.', 'invariants': ['primary commercial routes'],
                         'atlas_packet': self.file('packet.json', json.dumps({'schema':'morphe.atlas.packet/1','exact':{'context':{}},'research_gaps':[]})),
                         'references': [], 'critical_assets': [], 'directions': [], 'pair_reviews': {}}
        for i in (1,2):
            self.manifest['references'].append({'id':str(i),'url':f'https://example{i}.com/work','kind':'visual_capture',
               'capture':self.file(f'reference{i}.png',png(1440,2,(i,0,0))), 'observation':'Fixture: visible sequence of featured content.',
               'adaptation':'Fixture: adapt hierarchy to the task.', 'limit':'Fixture: no claim of real source inspection.'})
        self.manifest['critical_assets'].append({'id':'photo','state':'verified_licensed','file':self.file('asset.png',png(4,4,(0,0,0))), 'provenance':'Synthetic test fixture; not a production photograph.'})
        for i in range(3):
            html=self.file(f'{i}.html',f'<main class="layout{i}"><h2>Intro {i}</h2><article><h3>One</h3><a href="/one">Case</a></article><h3>Two</h3><a href="/two">Case</a><h3>Three</h3><a href="/three">Case</a></main>')
            d={'id':str(i),'html':html,'concept':'Fixture: a composition based on reading order.', 'reading_path':'Fixture: read title and then the project evidence.', 'visual_mechanism':'Fixture: scale and alignment of evidence differ.', 'tradeoff':'Fixture: shared navigation constrains the order.', 'reference_ids':['1','2'],'renders':{}}
            for vp,w in [('desktop',1440),('mobile',390)]:
                d['renders'][vp]={'capture':self.file(f'{i}-{vp}.png',png(w,2,(i,1,0))), 'html_sha256':html['sha256'], 'assets_loaded':True,'fonts_loaded':True,'observation':'Synthetic test of the evidence contract.'}
            self.manifest['directions'].append(d)
        for pair in ('0|1','0|2','1|2'):
            self.manifest['pair_reviews'][pair]={'difference':'Fixture: distinct scale and placement of visual material.', 'reason_to_preserve_flow':'Fixture: the same required links remain accessible.'}

    def file(self, name, contents):
        p=self.root/name
        p.write_bytes(contents.encode() if isinstance(contents,str) else contents)
        return {'path':name,'sha256':digest(p)}

    def check(self, change, reason):
        m=copy.deepcopy(self.manifest)
        change(m)
        result=review(self.root,m)
        self.assertEqual(result['status'],'blocked')
        self.assertTrue(any(reason in e for e in result['errors']),result['errors'])

    def test_shared_sequence_detected_despite_css(self):
        r=compare([self.root/f'{i}.html' for i in range(3)])
        self.assertTrue(all(p['shared_flow_review'] and p['route_similarity']==1 for p in r['pairs']))

    def test_different_content_flow_not_automatically_flagged(self):
        p=self.file('different.html','<main><h1>Other</h1><h2>Details</h2><h3>Contact</h3><a href="/x">x</a><a href="/y">y</a><a href="/z">z</a></main>')
        r=compare([self.root/'0.html',self.root/p['path']])
        self.assertFalse(r['pairs'][0]['shared_flow_review'])

    def test_justified_shared_flow_can_pass_evidence_only(self):
        self.assertEqual(review(self.root,self.manifest)['status'],'ready_for_human_review')

    def test_missing_pair_review(self):
        self.check(lambda m:m['pair_reviews'].pop('0|1'),'requires explicit visual comparison')

    def test_placeholder_blocked(self):
        self.check(lambda m:m['critical_assets'][0].update(state='placeholder'),'unresolved or placeholder')

    def test_text_reference_blocked(self):
        self.check(lambda m:m['references'][0].update(kind='text'),'not visual evidence')

    def test_unloaded_fonts_blocked(self):
        self.check(lambda m:m['directions'][0]['renders']['mobile'].update(fonts_loaded=False),'assets or fonts unverified')

    def test_hash_mismatch_blocked(self):
        self.check(lambda m:m['directions'][0]['html'].update(sha256='0'*64),'invalid artifact/hash')

    def test_capture_binding_blocked(self):
        self.check(lambda m:m['directions'][0]['renders']['mobile'].update(html_sha256='0'*64),'render binding mismatch')

    def test_wrong_dimensions_blocked(self):
        self.check(lambda m:m['directions'][0]['renders']['mobile'].update(capture=m['directions'][0]['renders']['desktop']['capture']),'incorrect capture dimensions')

    def test_identical_render_blocked(self):
        self.check(lambda m:m['directions'][1]['renders']['mobile'].update(capture=m['directions'][0]['renders']['mobile']['capture']),'identical direction capture')

    def test_fake_png_blocked(self):
        self.check(lambda m:m['references'][0].update(capture=self.file('fake.png',b'\x89PNG\r\n\x1a\n' + b'\0'*20)),'invalid PNG capture')

    def test_path_escape_blocked(self):
        self.check(lambda m:m['critical_assets'][0].update(file={'path':'/etc/passwd','sha256':'0'*64}),'invalid artifact/hash')

    def test_same_reference_domain_blocked(self):
        self.check(lambda m:m['references'][1].update(url='https://www.example1.com/other'),'two distinct reference hosts')

    def test_missing_atlas_blocked(self):
        self.check(lambda m:m.pop('atlas_packet'),'ATLAS packet: missing')

if __name__=='__main__': unittest.main()
