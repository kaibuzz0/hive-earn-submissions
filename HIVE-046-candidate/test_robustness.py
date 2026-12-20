import unittest
import cv2 as cv
import numpy as np
from checker import compare
from test_checker import fixture

class Robustness(unittest.TestCase):
    def test_transformations(self):
        ref = fixture("robust_ref.png")
        a = cv.imread(str(ref), -1)
        light = a.copy()
        light[:,:,:3] = np.clip(a[:,:,:3].astype(float)*1.12,0,255).astype(np.uint8)
        matrix = cv.getRotationMatrix2D((160,160),5,1)
        cases = {
            "lighting": light,
            "rotation": cv.warpAffine(a,matrix,(320,320)),
            "scale": cv.resize(a,(240,240))
        }
        for name,img in cases.items():
            with self.subTest(name=name):
                path = ref.parent/(name+".png")
                cv.imwrite(str(path),img)
                result = compare(ref,path)
                print(name,result)
                self.assertEqual(result["verdict"],"pass")
