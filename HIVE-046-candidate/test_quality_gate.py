import unittest
import cv2 as cv
import numpy as np
from checker import compare
from test_checker import fixture

class QualityGate(unittest.TestCase):
    def test_negative_pairs(self):
        ref = fixture("gate_reference.png")

        def changed_logo(a):
            cv.rectangle(a,(85,115),(205,150),
                         (170,80,30,255),-1)
            cv.putText(a,"VORA",(85,145),
                       cv.FONT_HERSHEY_SIMPLEX,1,
                       (255,255,255,255),2)

        def moved_port(a):
            cv.rectangle(a,(140,210),(180,225),
                         (170,80,30,255),-1)
            cv.rectangle(a,(185,210),(225,225),
                         (20,20,20,255),-1)

        def small_mark(a):
            cv.circle(a,(220,110),5,
                      (255,255,255,255),-1)

        cases = {
            "changed_logo": changed_logo,
            "moved_port": moved_port,
            "small_mark": small_mark,
        }

        for name, change in cases.items():
            with self.subTest(name=name):
                img = fixture(name+".png",change)
                result = compare(ref,img)
                print(name,result)
                self.assertEqual(result["verdict"],"flag")
                for key in ("color","shape","texture"):
                    self.assertIn(key,result["subscores"])

if __name__ == "__main__":
    unittest.main()
