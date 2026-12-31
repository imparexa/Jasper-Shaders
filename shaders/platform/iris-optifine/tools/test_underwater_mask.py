"""Synthetic GPU regression for nearby water incorrectly excluded as a hand."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT

def tex(v):
    return gl.texture(np.full((gl.H,gl.W,4),v,np.float32))
def depth(z):
    p=gl.proj@np.array([0,0,-z,1])
    return float(p[2]/p[3]*0.5+0.5)
p=gl.program('composite',{})
scene=tex(0.002)
report={}
for dimension in ['', 'world-1', 'world1']:
    p=gl.program('composite',{},dimension)
    def render(z,opaque,background,eye=(0,0),wet=1):
        return gl.draw(p,{'colortex0':scene,'depthtex0':tex(depth(z)),
            'depthtex1':tex(depth(opaque)),'depthtex2':tex(depth(background))},
            {'isEyeInWater':wet,'eyeBrightnessSmooth':eye})[0][:,:,:3]
    # Near water must receive fog despite differing from the opaque background.
    near=render(0.7,10,10)
    reference=render(0.7,0.7,0.7)
    assert np.allclose(near,reference,atol=1e-6)
    # Crossing the old 1.5 m hand threshold must not switch fog on abruptly.
    a=render(1.45,10,10); b=render(1.55,10,10)
    assert np.max(abs(a-b))<0.0002
    assert near[:,:,2].mean()>0.002
    # Actual foreground opaque hand stays excluded; water in front of it doesn't.
    hand=render(0.2,0.2,10)
    assert np.allclose(hand,0.002,atol=0.00001)
    front=render(0.1,0.2,10)
    assert front[:,:,2].mean()>hand[:,:,2].mean()
    cave=render(8,10,10); day=render(8,10,10,(0,240))
    assert cave.mean()<day.mean()*0.2
    dry=render(0.7,10,10,wet=0)
    assert np.allclose(dry,0.002,atol=0.00001)
    report[dimension or 'overworld']={'near_water_matches_reference':True,'threshold_continuous':True,
        'hand_and_water_overlap_passed':True,'cave_mean':float(cave.mean()),'outdoor_mean':float(day.mean())}
(ROOT/'underwater-mask-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
