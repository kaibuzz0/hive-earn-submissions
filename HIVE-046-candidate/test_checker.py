import unittest,cv2 as cv,numpy as np
from pathlib import Path
from checker import compare
P=Path('samples');P.mkdir(exist_ok=True)
def fixture(name,change=None):
    a=np.zeros((320,320,4),np.uint8);cv.rectangle(a,(60,80),(260,240),(170,80,30,255),-1)
    cv.putText(a,'NOVA',(85,145),cv.FONT_HERSHEY_SIMPLEX,1,(255,255,255,255),2)
    cv.rectangle(a,(140,210),(180,225),(20,20,20,255),-1)
    if change: change(a)
    cv.imwrite(str(P/name),a);return P/name
class Tests(unittest.TestCase):
    def test_pairs(self):
        ref=fixture('reference.png')
        cases={'same':(None,'pass'),'shift':(lambda a:a.__setitem__(slice(None),np.roll(a,12,axis=0)),'pass'),'color':(lambda a:a.__setitem__((slice(80,241),slice(60,261),0),40),'flag'),'text':(lambda a:cv.rectangle(a,(85,115),(190,150),(170,80,30,255),-1),'flag'),'port':(lambda a:cv.rectangle(a,(140,210),(180,225),(170,80,30,255),-1),'flag'),'extra':(lambda a:cv.rectangle(a,(260,130),(290,170),(170,80,30,255),-1),'flag'),'pattern':(lambda a:cv.line(a,(70,180),(250,180),(255,255,255,255),8),'flag')}
        for name,(change,expected) in cases.items():
            with self.subTest(name=name):
                result=compare(ref,fixture(name+'.png',change));self.assertEqual(result['verdict'],expected,result)
    def test_missing(self):
        with self.assertRaises(ValueError):compare(P/'missing.png',P/'reference.png')
if __name__=='__main__':unittest.main()
