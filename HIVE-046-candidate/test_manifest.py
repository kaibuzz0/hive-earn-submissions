import unittest
import tempfile
import subprocess
import sys
from pathlib import Path

class ManifestTests(unittest.TestCase):
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"invalid.json"
            for data in ["{", "[]", "{}", "[{}]"]:
                with self.subTest(data=data):
                    p.write_text(data)
                    r = subprocess.run(
                        [sys.executable,"checker.py",str(p)],
                        capture_output=True,text=True)
                    self.assertEqual(r.returncode,2)
                    self.assertIn("Input error",r.stderr)
