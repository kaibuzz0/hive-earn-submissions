import json
from pathlib import Path
import cv2 as cv
from fixtures import generate
from qc import evaluate

p = generate("samples")
data = json.loads(p.read_text())
a = cv.imread("samples/a.png")
for y in range(68,115,12):
    cv.rectangle(a,(24,y),(103,y+5),(240,240,240),-1)
cv.imwrite("samples/pattern.png",a)
data["frames"].append({
    "file":"pattern.png","expected":"A","label":"flag"
})
p.write_text(json.dumps(data,indent=2))
labels = {r["file"]:r["label"] for r in data["frames"]}
results = []
for t in [70,80,85,90,95,99]:
    rows = evaluate(p,t)
    fp = sum(r["verdict"]=="pass" and labels[r["file"]]=="flag" for r in rows)
    fn = sum(r["verdict"]=="flag" and labels[r["file"]]=="pass" for r in rows)
    results.append(dict(threshold=t,accuracy=100*(len(rows)-fp-fn)/len(rows),false_pass=fp,false_flag=fn,samples=len(rows)))
Path("calibration.json").write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
