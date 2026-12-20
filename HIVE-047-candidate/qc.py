"""Offline QC for fictional character sheets with fixed face/costume regions."""
import argparse,csv,json
from pathlib import Path
import cv2 as cv
import numpy as np

def features(path):
    im=cv.imread(str(path))
    if im is None: raise ValueError(f'Unreadable image: {path}')
    im=cv.resize(im,(128,128))
    return [cv.resize(im[a:b,24:104],(32,32),interpolation=cv.INTER_AREA).astype(float) for a,b in [(8,64),(64,120)]]

def similarity(a,b):
    scores = []
    for dy in range(-2,3):
        for dx in range(-2,3):
            shifted = np.roll(b,(dy,dx),axis=(0,1))
            d = np.abs(a[2:-2,2:-2]-shifted[2:-2,2:-2])
            global_score = 100-100*np.mean(d)/255
            local_error = max(
                np.mean(d[y:y+8,x:x+8])
                for y in range(0,21,4)
                for x in range(0,21,4)
            )
            local_score = 100-100*local_error/255
            scores.append(min(global_score,local_score))
    return round(max(0,max(scores)),2)

def evaluate(manifest,threshold=90):
    p=Path(manifest); data=json.loads(p.read_text()); root=p.parent
    refs={k:[features(root/x) for x in v] for k,v in data['references'].items()}
    if not refs or any(not v for v in refs.values()): raise ValueError('Missing reference images')
    rows=[]
    for item in data['frames']:
        expected=item['expected']; f=features(root/item['file'])
        if expected not in refs: raise ValueError('Unknown expected character')
        scores={k:max([(similarity(f[0],r[0]),similarity(f[1],r[1])) for r in v],key=lambda x:min(x)) for k,v in refs.items()}
        best=max(scores,key=lambda k:min(scores[k])); face,costume=scores[expected]; score=min(face,costume)
        reason=[]
        if best!=expected: reason.append('different character')
        if face<threshold: reason.append('face appearance mismatch')
        if costume<threshold: reason.append('costume mismatch')
        if sum(min(v)==min(scores[best]) for v in scores.values())>1: reason.append('ambiguous match')
        rows.append(dict(file=item['file'],expected=expected,best=best,face=face,costume=costume,score=score,verdict='flag' if reason else 'pass',reason='; '.join(reason)))
    return sorted(rows,key=lambda r:r['score'])

def main():
    p=argparse.ArgumentParser();p.add_argument('manifest');p.add_argument('--threshold',type=float,default=90);p.add_argument('--output',default='report.json');a=p.parse_args()
    try:
        if not 0<=a.threshold<=100: raise ValueError('Threshold out of range')
        rows=evaluate(a.manifest,a.threshold); out=Path(a.output)
        if out.suffix=='.csv':
            with out.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=['file','expected','best','face','costume','score','verdict','reason']);w.writeheader();w.writerows(rows)
        else: out.write_text(json.dumps(rows,indent=2))
    except (ValueError,KeyError,TypeError,OSError) as e: p.exit(2,f'Input error: {e}\n')
if __name__=='__main__':main()
