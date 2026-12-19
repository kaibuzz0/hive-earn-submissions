import unittest,json,copy,subprocess,sys,tempfile
from pathlib import Path
from compiler import validate,compile_pack
class Tests(unittest.TestCase):
 def setUp(self): self.p=json.loads(Path('clean.json').read_text())
 def test_clean(self): self.assertEqual(validate(self.p),[])
 def test_stable(self): self.assertEqual(compile_pack(self.p),Path('compiled.txt').read_text())
 def test_broken(self):
  e='\n'.join(validate(json.loads(Path('broken.json').read_text())))
  for msg in ['invalid duration','appearance drift','costume conflict','unknown camera','unknown speaker','subtitle too long','missing negative']: self.assertIn(msg,e)
 def test_limit(self):
  self.p['character_limit']=0; self.assertIn('character limit exceeded',' '.join(validate(self.p)))
 def test_unknown(self):
  self.p['shots'][0]['characters'][0]['id']='unknown'; self.assertIn('unknown character',' '.join(validate(self.p)))
 def test_malformed(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'bad.json';p.write_text('{');r=subprocess.run([sys.executable,'compiler.py',str(p)],capture_output=True,text=True);self.assertEqual(r.returncode,1);self.assertIn('Invalid pack',r.stderr)
 def test_wrong_types(self):
  for value in [None, [], {"library":None,"shots":[]}, {"library":{},"shots":[None]}]:
   with self.subTest(value=value): self.assertTrue(validate(value))
 def test_duration_boundaries(self):
  for value in [0, -1, 10.01, True, float('nan'), float('inf')]:
   self.p['shots'][0]['duration']=value
   with self.subTest(value=value): self.assertTrue(validate(self.p))
  self.p['shots'][0]['duration']=10
  self.assertEqual(validate(self.p),[])
 def test_costume_change(self):
  c=self.p['shots'][1]['characters'][0]; c['costume']='formal'
  self.assertIn('costume conflict',' '.join(validate(self.p)))
  c['costume_change']=True
  self.p['shots'][2]['characters'][0]['costume_change']=True
  self.assertEqual(validate(self.p),[])
 def test_duplicate_character(self):
  self.p['shots'][0]['characters']*=2
  self.assertIn('duplicate character',' '.join(validate(self.p)))
 def test_duplicate_shot(self):
  self.p['shots'][1]['id']=self.p['shots'][0]['id']
  self.assertIn('duplicate shot id',' '.join(validate(self.p)))
 def test_missing_speaker(self):
  self.p['shots'][0]['dialogue']=[{'text':'Hello'}]
  self.assertIn('speaker',' '.join(validate(self.p)))
 def test_unknown_costume(self):
  self.p['shots'][0]['characters'][0]['costume']='unknown'
  self.assertIn('unknown costume',' '.join(validate(self.p)))
 def test_unknown_setting(self):
  self.p['shots'][0]['setting']='unknown'
  self.assertIn('unknown setting',' '.join(validate(self.p)))
 def test_missing_action(self):
  del self.p['shots'][0]['action']['end']
  self.assertIn('missing end',' '.join(validate(self.p)))
if __name__=='__main__': unittest.main()
