import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'atlas'))
from visual_rhythm import analyze, profile

def fixture():
    return {'file':'example.html','sha256':'0'*64,'details':{'page':[1000,2000],'viewport':[1000,500],
        'sections':[{'id':'a','heading':'One','x':0,'y':0,'w':1000,'h':500,'bg':'rgb(255, 255, 255)','words':40}, {'id':'b','heading':'Two','x':0,'y':600,'w':1000,'h':1000,'bg':'rgb(0, 0, 0)','words':100}],
        'headings':[{'tag':'h2','x':100,'y':100,'w':300,'h':40,'size':40,'align':'left'}, {'tag':'h2','x':600,'y':700,'w':300,'h':50,'size':50,'align':'right'}],
        'images':[{'x':0,'y':20,'w':100,'h':100,'loaded':True},{'x':0,'y':800,'w':200,'h':200,'loaded':False}]}}

class RhythmTests(unittest.TestCase):
    def test_normalization(self):
        r=profile(fixture());self.assertEqual([s['height_vh'] for s in r['regions']],[1,2]);self.assertEqual([s['words_per_vh'] for s in r['regions']],[40,50])
    def test_gap(self): self.assertEqual(profile(fixture())['regions'][0]['gap_after_vh'],.2)
    def test_anchor_delta(self): self.assertEqual(profile(fixture())['transitions'][0]['heading_anchor_delta'],.5)
    def test_image_filter(self): self.assertEqual([s['loaded_large_images'] for s in profile(fixture())['regions']],[1,0])
    def test_height_ratio(self): self.assertEqual(profile(fixture())['transitions'][0]['height_ratio'],2)
    def test_missing_heading(self):
        f=fixture();f['details']['headings']=[];self.assertIsNone(profile(f)['transitions'][0]['heading_anchor_delta'])
    def test_no_sections(self):
        f=fixture();f['details']['sections']=[];self.assertIsNone(profile(f)['height_cv'])
    def test_equal_heights(self):
        f=fixture();f['details']['sections'][1]['h']=500;self.assertEqual(profile(f)['height_cv'],0)
    def test_invalid_dimensions(self):
        f=fixture();f['details']['viewport']=[0,500]
        with self.assertRaises(ValueError): profile(f)
    def test_schema(self):
        with self.assertRaises(ValueError): analyze({'schema':'bad'})
    def test_overlap_preserved(self):
        f=fixture();f['details']['sections'][1]['y']=400;self.assertEqual(profile(f)['regions'][0]['gap_after_vh'],-.2)
    def test_background_change(self): self.assertTrue(profile(fixture())['transitions'][0]['css_background_changed'])

if __name__=='__main__': unittest.main()
