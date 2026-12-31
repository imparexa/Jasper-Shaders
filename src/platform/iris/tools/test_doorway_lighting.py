"""GPU regression: occluded colored light must not brighten back into a halo."""
import runpy,json
from pathlib import Path
import numpy as np
from validate import ROOT
n=runpy.run_path(str(Path(__file__).with_name('test_cave_lighting_regression.py')))
g=n['n']
blank=np.zeros((64,64,64,4),np.float32)
g['upload'](3,blank)
values=[]
for intensity in np.linspace(0.,.12,49):
 volume=blank.copy();volume[:,:,:,:3]=np.array([1.,.48,.12])*intensity
 g['upload'](1,volume)
 values.append(n['render'](1.,0,.7))
assert np.isfinite(values).all()
assert np.diff(values).min()>-1e-5,values
# Previous blend reconstructed at the same light levels: it reverses falloff.
x=np.linspace(0.,.12,49)
t=np.clip((x-.002)/(.035-.002),0,1);weight=t*t*(3-2*t)
vanilla=1.35*((.7-.03125)/.9375)**2.2
old=vanilla*(1-weight)+x*weight
assert np.diff(old).min()<-.01
report={'tested_in_minecraft':False,'gpu_surface_luminance':values,'minimum_step':float(np.diff(values).min()),'previous_blend_minimum_step':float(np.diff(old).min()),'monotonic_falloff':True}
(ROOT/'doorway-lighting-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
