"""Mathematical regression properties; not a substitute for GPU image comparisons."""
import math
import random
import unittest
from fractions import Fraction

class OptimizationMathTests(unittest.TestCase):
    def test_shadow_short_circuits_preserve_binary_visibility(self):
        rng=random.Random(4070)
        for front in [0.0,1.0]:
            for opaque in [0.0,1.0]:
                for _ in range(1000):
                    tint=[rng.random()*4 for _ in range(3)]
                    before=[t*opaque*(1-front)+front for t in tint]
                    after=[1.0]*3 if front else ([0.0]*3 if not opaque else tint)
                    self.assertEqual(before,after)

    def test_cloud_bound_cannot_discard_positive_density(self):
        rng=random.Random(13900)
        rejected=0
        for _ in range(50000):
            a,b,c=[rng.random() for _ in range(3)]
            coverage=rng.uniform(0.1,0.61)
            if a*0.60+0.40<=coverage:
                rejected+=1
                self.assertLessEqual(a*0.60+b*0.28+c*0.12,coverage+1e-15)
        self.assertGreater(rejected,100)

    def test_water_zero_weight_exit_preserves_all_later_octaves(self):
        rng=random.Random(32)
        for _ in range(10000):
            footprint=10**rng.uniform(-4,4)
            stopped=False
            for octave in range(5):
                x=0.65*2.03**octave*footprint
                if x>=2.5: stopped=True
                t=min(max((x-0.7)/(2.5-0.7),0),1)
                weight=1-t*t*(3-2*t)
                if stopped:self.assertEqual(weight,0)

    def test_taa_integer_neighbors_equal_bilinear_at_pixel_centers(self):
        # Exact arithmetic proves the grid identity, including clamped borders.
        # GPU normalized-coordinate roundoff is not represented by this test.
        rng=random.Random(1440)
        for size in [1,7,720,1080,1440,2560,3840]:
            for _ in range(100):
                p=rng.randrange(size)
                for offset in [-1,0,1]:
                    uv=Fraction(2*p+1,2*size)+Fraction(offset,size)
                    q=uv*size-Fraction(1,2)
                    self.assertEqual(q.denominator,1)
                    self.assertEqual(max(0,min(size-1,math.floor(q))),max(0,min(size-1,p+offset)))

if __name__=='__main__':unittest.main()
