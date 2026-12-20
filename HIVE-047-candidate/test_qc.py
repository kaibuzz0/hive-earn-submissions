import unittest,tempfile,json
from pathlib import Path
from fixtures import generate
from qc import evaluate
class Tests(unittest.TestCase):
    def test_classifications(self):
        with tempfile.TemporaryDirectory() as d:
            p=generate(d); labels={r['file']:r['label'] for r in json.loads(p.read_text())['frames']}
            rows=evaluate(p)
            self.assertEqual(len(rows),5)
            for r in rows:self.assertEqual(r['verdict'],labels[r['file']])
            self.assertEqual([r['score'] for r in rows],sorted(r['score'] for r in rows))
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            p=generate(d);(Path(d)/'a.png').unlink()
            with self.assertRaises(ValueError):evaluate(p)
