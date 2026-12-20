import unittest
import tempfile
import json
from pathlib import Path
import cv2 as cv
from fixtures import generate
from qc import evaluate

class Expanded(unittest.TestCase):
    def test_patterns_and_references(self):
        with tempfile.TemporaryDirectory() as d:
            p = generate(d)
            root = Path(d)
            data = json.loads(p.read_text())
            a = cv.imread(str(root/"a.png"))
            pattern = a.copy()
            for y in range(68,115,12):
                cv.rectangle(pattern,(24,y),(103,y+5),(240,240,240),-1)
            cv.imwrite(str(root/"pattern.png"),pattern)
            data["references"]["A"].append("pose.png")
            data["frames"].append({
                "file":"pattern.png",
                "expected":"A",
                "label":"flag"
            })
            p.write_text(json.dumps(data))
            rows = evaluate(p)
            labels = {r["file"]:r["label"] for r in data["frames"]}
            for r in rows:
                with self.subTest(file=r["file"]):
                    print(r)
                    self.assertEqual(r["verdict"],labels[r["file"]])
