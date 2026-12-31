"""Regression properties for the perf3 surface-shadow method."""
import json
import random
import unittest
from tools import build

class TemporalShadowTests(unittest.TestCase):
    def test_group_expectation_is_original_tent(self):
        rng=random.Random(105)
        for radius in [3,4]:
            for _ in range(100):
                px,py=rng.random(),rng.random();full=0.0;expected=0.0;normalization=0.0
                for y in range(radius):
                    oy=1-radius+2*y;wy=[max(0,radius-abs(oy+j-py)) for j in [0,1]]
                    for x in range(radius):
                        ox=1-radius+2*x;wx=[max(0,radius-abs(ox+i-px)) for i in [0,1]]
                        group=sum(wx)*sum(wy);normalization+=group
                        for j in [0,1]:
                            for i in [0,1]:
                                value=rng.random();full+=value*wx[i]*wy[j]
                                expected+=value*group*(wx[i]/sum(wx))*(wy[j]/sum(wy))
                self.assertAlmostEqual(normalization,radius**4,places=10)
                self.assertAlmostEqual(full,expected,places=10)

    def test_stage_guards_and_reference_fallback_present(self):
        p=build.assemble(build.ROOT,json.loads((build.ROOT/'config/iris.json').read_text()))
        shader=p['shaders/lib/shadows.glsl']
        self.assertIn(b'TAA == 1 && !defined JASPER_SHADOW_VERTEX && !defined JASPER_SHADOW_COMPUTE',shader)
        self.assertIn(b'if(frameCounter>1) return temporalShadowFilter',shader)
        self.assertIn(b'return fullShadowFilter(uv,depth,receiver,slope);',shader)
        self.assertIn(b'#define JASPER_SHADOW_VERTEX',p['shaders/lib/shadow.vsh'])
        self.assertIn(b'#define JASPER_SHADOW_COMPUTE',p['shaders/lib/light_propagate.glsl'])
        self.assertNotIn(b'temporalShadowFilter',p['shaders/lib/light_propagate.glsl'])
        self.assertIn(b'filteredShadowTap(q.xy,q.z,vec2(0.0),vec2(0.0))',p['shaders/lib/light_propagate.glsl'])

    def test_no_temporal_shadow_option_leaks_to_other_platforms(self):
        for v in ['optifine','macos']:
            p=build.assemble(build.ROOT,json.loads((build.ROOT/'config'/f'{v}.json').read_text()))
            for name,data in p.items():
                if name.startswith('shaders/'):
                    self.assertNotIn(b'SHADOW_FILTER_MODE',data,name)

if __name__=='__main__':unittest.main()
