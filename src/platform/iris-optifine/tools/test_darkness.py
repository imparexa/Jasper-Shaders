"""GPU test: Darkness must cover the complete composed image like Blindness."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT
bright=gl.texture(gl.scene*8.0)
bloom=gl.texture(np.ones((gl.H,gl.W,4),np.float32)*4.0)
records=[]
for dimension in ['', 'world-1','world1']:
    p=gl.program('final',{'BLOOM_STRENGTH':'1.0'},dimension)
    for label,d in [('sky',1.),('far',float(gl.depth_from_z(20))),('transition',float(gl.depth_from_z(4))),('near',float(gl.depth_from_z(.5)))]:
        depth=gl.texture(np.full((gl.H,gl.W,4),d,np.float32))
        inputs={'colortex0':bright,'colortex2':bloom,'depthtex0':depth}
        def render(dark,blind=0.,vision=0.):
            return gl.draw(p,inputs,{'darknessFactor':dark,'blindness':blind,'nightVision':vision})[0][:,:,:3]
        base=render(0.)
        means=[]
        for strength in [0.,.25,.5,.75,1.]:
            dark=render(strength)
            blind=render(0.,strength)
            assert np.array_equal(dark,blind),(dimension,label,strength)
            assert np.isfinite(dark).all()
            means.append(float(dark.mean()))
        assert all(a>=b for a,b in zip(means,means[1:])),means
        full=render(1.)
        if label in ['sky','far']:
            assert full.max()==0.
            assert render(1.,vision=1.).max()==0.
        if label=='near': assert np.array_equal(full,base)
        assert np.array_equal(render(1.,1.),full)
        assert np.array_equal(render(.25,.75),render(.75))
        assert np.array_equal(render(0.),base)
        records.append({'dimension':dimension or 'overworld','depth':label,'matches_blindness':True,'mean_at_strengths':means})
report={'tested_in_minecraft':False,'checks':records,'fade_monotonic':True,'no_double_stacking':True,'clears_after_effect':True}
(ROOT/'darkness-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS: Darkness matches Blindness in all three dimensions; whole sky and distant bloom reach black, nearby visibility preserved, fades and combined effects verified.')
