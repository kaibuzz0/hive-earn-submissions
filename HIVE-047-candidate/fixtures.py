import cv2 as cv
import numpy as np
import json
from pathlib import Path

def generate(root):
    root=Path(root);root.mkdir(exist_ok=True,parents=True)
    def draw(name,face,coat,shift=0):
        a=np.full((128,128,3),30,np.uint8)
        cv.rectangle(a,(24,8),(103,63),face,-1)
        cv.rectangle(a,(24,64),(103,119),coat,-1)
        for x in (44,80):cv.circle(a,(x+shift,30),5,(10,10,10),-1)
        cv.line(a,(48,49),(80,49),(10,10,10),2)
        cv.imwrite(str(root/(name+'.png')),a)
    A=(40,170,230); B=(220,80,40); C=(200,40,30); D=(30,220,180)
    draw('a',A,C);draw('b',B,D);draw('pose',A,C,3);draw('wrong_coat',A,D);draw('wrong_face',B,C)
    data={'references':{'A':['a.png'],'B':['b.png']},'frames':[{'file':n+'.png','expected':'A','label':l} for n,l in [('a','pass'),('pose','pass'),('b','flag'),('wrong_coat','flag'),('wrong_face','flag')]]}
    p=root/'manifest.json';p.write_text(json.dumps(data,indent=2));return p
if __name__=='__main__':generate('samples')
