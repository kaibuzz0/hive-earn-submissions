import cv2 as cv
import numpy as np
import json,sys
from pathlib import Path

def normalize(path):
    im=cv.imread(str(path),cv.IMREAD_UNCHANGED)
    if im is None: raise ValueError(f'Unreadable image: {path}')
    if im.ndim != 3:
        raise ValueError('Unsupported image format')
    if im.shape[2] == 3:
        border = np.concatenate([
            im[0],im[-1],im[:,0],im[:,-1]])
        bg = np.median(border,axis=0)
        if np.percentile(np.linalg.norm(border-bg,axis=1),95)>15:
            raise ValueError('Uncertain background segmentation')
        distance = np.linalg.norm(im.astype(float)-bg,axis=2)
        alpha = (distance>25).astype(np.uint8)*255
        im = np.dstack((im,alpha))
    if im.shape[2] != 4:
        raise ValueError('Unsupported channel count')
    mask=(im[:,:,3]>127).astype('uint8'); pts=cv.findNonZero(mask)
    if pts is None: raise ValueError('Empty foreground')
    rect = cv.minAreaRect(pts)
    angle = rect[2]
    if angle > 45:
        angle -= 90
    if 0.5 < abs(angle) <= 15:
        matrix = cv.getRotationMatrix2D(rect[0],angle,1)
        im = cv.warpAffine(im,matrix,(im.shape[1],im.shape[0]))
        mask = (im[:,:,3]>127).astype('uint8')
        pts = cv.findNonZero(mask)
    x,y,w,h=cv.boundingRect(pts)
    rgb=cv.resize(im[y:y+h,x:x+w,:3],(256,256)); m=cv.resize(mask[y:y+h,x:x+w],(256,256),interpolation=cv.INTER_NEAREST)
    return rgb,m,w/h

def compare(a,b,threshold=95):
    x,m,r=normalize(a); y,n,s=normalize(b)
    common=(m*n).astype(bool)
    if not common.any(): raise ValueError('No shared foreground')
    lab=lambda z: cv.cvtColor(z,cv.COLOR_BGR2LAB).astype(float)
    d=np.abs(lab(x)-lab(y)); chroma=d[:,:,1:].mean(axis=2)
    color=100*(1-np.mean(chroma[common]>8))
    shape=100*min(r/s,s/r)*np.sum(m*n)/np.sum(m|n)
    gray=lambda z: cv.cvtColor(z,cv.COLOR_BGR2GRAY)
    gx,gy=gray(x),gray(y)
    ex,ey=cv.Canny(gx,50,120)>0,cv.Canny(gy,50,120)>0
    edge=ex|ey
    kernel = np.ones((3,3),np.uint8)
    dx = cv.dilate(ex.astype(np.uint8),kernel)>0
    dy = cv.dilate(ey.astype(np.uint8),kernel)>0
    unmatched = np.sum(ex & ~dy)+np.sum(ey & ~dx)
    texture = 100*(1-unmatched/max(1,np.sum(ex)+np.sum(ey)))
    d = np.abs(lab(cv.GaussianBlur(x,(5,5),1))-lab(cv.GaussianBlur(y,(5,5),1)))
    # Local changes must not be diluted by large unchanged regions.
    local=max(float(np.mean((d[i:i+32,j:j+32].max(axis=2)>20))) for i in range(0,256,16) for j in range(0,256,16))
    detail=100*(1-local)
    scores=dict(color=round(color,2),shape=round(shape,2),texture=round(texture,2),detail=round(detail,2))
    score=min(scores.values()); return dict(score=score,subscores=scores,verdict='pass' if score>=threshold else 'flag',reason=', '.join(k for k,v in scores.items() if v<threshold) or 'No threshold breach')

def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('manifest');p.add_argument('--threshold',type=float,default=95);p.add_argument('--output',default='report.json');a=p.parse_args()
    try:
        if not 0<=a.threshold<=100: raise ValueError('Threshold must be 0–100')
        path=Path(a.manifest); rows=json.loads(path.read_text());
        if not isinstance(rows,list) or not rows: raise ValueError('Manifest must be a nonempty list')
        result=[dict(pair=row,**compare(path.parent/row['reference'],path.parent/row['render'],a.threshold)) for row in rows]
        Path(a.output).write_text(json.dumps(result,indent=2))
    except (ValueError,KeyError,TypeError,OSError) as e: p.exit(2,f'Input error: {e}\n')
if __name__=='__main__':main()
