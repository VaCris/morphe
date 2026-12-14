import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "atlas"))
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from learning import record, load, template
from ledger_admin import inspect, change

@unittest.skipUnless(os.name=='posix','POSIX ledger')
class LedgerAdminTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'ledger.jsonl'
        self.row={**template(),'id':'A','project_key':'p','recorded_on':'2026-12-13','sector':'hospitality','page_type':'marketing-homepage','intent':'reserve','section':'forms','observation':'Synthetic observation','proposal':'Synthetic candidate','evidence':['synthetic'],'limits':'No outcomes'}
        record(self.path,'p',self.row)
    def token(self): return inspect(self.path,'p')[0]['sha256']
    def test_correct_and_forget(self):
        token=self.token()
        r=change(self.path,'p','A',token,{**self.row,'observation':'Corrected synthetic observation'})
        self.assertEqual(r['status'],'corrected')
        self.assertNotEqual(self.token(),token)
        self.assertEqual(load(self.path,'p')[0]['observation'],'Corrected synthetic observation')
        self.assertEqual(change(self.path,'p','A',self.token())['status'],'removed_from_active_ledger')
        self.assertEqual(load(self.path,'p'),[])
    def test_stale_and_wrong_project_rejected(self):
        before=self.path.read_bytes()
        with self.assertRaises(ValueError): change(self.path,'p','A','0'*64)
        with self.assertRaises(ValueError): change(self.path,'other','A',self.token())
        with self.assertRaises(ValueError): change(self.path,'p','A',self.token(),{**self.row,'status':'validated'})
        with self.assertRaises(ValueError): change(self.path,'p','A',self.token(),{**self.row,'id':'B'})
        self.assertEqual(self.path.read_bytes(),before)
    def test_lock_is_respected(self):
        lock=self.path.with_name(self.path.name+'.lock')
        lock.touch()
        with self.assertRaises(FileExistsError): change(self.path,'p','A',self.token())
        self.assertTrue(lock.exists())
        self.assertEqual(load(self.path,'p'),[self.row])
    def test_cli_null_correction_cannot_delete(self):
        args=[sys.executable,str(Path(__file__).resolve().parents[1]/'atlas/ledger_admin.py'),'correct','--ledger',str(self.path),'--project-key','p','--id','A','--expected-sha256',self.token()]
        result=subprocess.run(args,input='null',text=True,capture_output=True,timeout=5)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('correction requires a JSON object',result.stderr)
        self.assertEqual(load(self.path,'p'),[self.row])
