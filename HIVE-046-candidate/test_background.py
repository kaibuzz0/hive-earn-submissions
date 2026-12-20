import unittest
import cv2 as cv
import numpy as np
from checker import compare
from test_checker import fixture

class Background(unittest.TestCase):
    def test_uniform(self):
        ref = fixture("background_ref.png")
        a = cv.imread(str(ref),-1)
        for bg in [255,220,0]:
            with self.subTest(background=bg):
                image = np.where(a[:,:,3:4]>127,a[:,:,:3],bg).astype(np.uint8)
                path = ref.parent/f"background_{bg}.png"
                cv.imwrite(str(path),image)
                result = compare(ref,path)
                print(bg,result)
                self.assertEqual(result["verdict"],"pass")
