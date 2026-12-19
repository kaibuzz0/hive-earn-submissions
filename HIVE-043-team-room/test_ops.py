import unittest,json
from pathlib import Path
from ops import analyze,digest,stamp
class Tests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads(Path('sample.json').read_text()); self.now=stamp('2026-12-19T13:00:00Z'); self.r=analyze(self.data['messages'],self.now,members=self.data['members'])
    def test_latest(self): self.assertEqual(self.r[1]['episode'][-1][2],'RESUMED')
    def test_history(self): self.assertEqual([x[2] for x in self.r[1]['episode']],['PARKED','RESUMED'])
    def test_silence(self): self.assertEqual(set(self.r[3]),{'Bo','Cy'})
    def test_gate(self): self.assertIn('waiting 2.00 hours',digest(self.r,self.now))
    def test_verdict(self): self.assertEqual(self.r[2]['episode','cut2']['verdict'],'PASS WITH NOTES')
    def test_warning(self): self.assertEqual(self.r[4],1)
    def test_order(self): self.assertEqual(analyze(list(reversed(self.data['messages'])),self.now)[1],self.r[1])
    def test_outside(self): self.assertEqual(analyze(self.data['messages'],self.now,start=14,end=18)[3],[])
    def test_citation(self): self.assertIn('#3',digest(self.r,self.now))
    def test_status(self): self.assertEqual(self.r[0]['Bo']['status'],'STATUS: draft')
if __name__=='__main__': unittest.main()
