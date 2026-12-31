"""Synthetic dropped-object depth discontinuity: no screen-space shadow copies."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT,variants
h,w=gl.H,gl.W
scene=np.ones((h,w,4),np.float32);scene[:,:,:3]=0.4
scene[h//2-6:h//2+6,w//2-6:w//2+6,:3]=[0.7,0.4,0.1]
def depth(z):
 p=gl.proj@np.array([0,0,-z,1]);return float(p[2]/p[3]*0.5+0.5)
d=np.ones((h,w,4),np.float32)*depth(5.)
d[h//2-6:h//2+6,w//2-6:w//2+6]=depth(4.75)
inputs={'colortex0':gl.texture(scene),'depthtex0':gl.texture(d),'depthtex1':gl.texture(d),'depthtex2':gl.texture(d)}
checks=[]
for dim in ['', 'world-1','world1']:
 for name in ['LOW','MEDIUM','HIGH','ULTRA']:
  pic,_=gl.draw(gl.program('deferred',variants()[name],dim),inputs,outputs=2)
  error=float(np.max(abs(pic[:,:,:3]-scene[:,:,:3])))
  assert error<0.001,(dim,name,error)
  checks.append({'dimension':dim or 'overworld','profile':name,'max_scene_error':error})
(ROOT/'no-ssao-ghosts-test-results.json').write_text(json.dumps(checks,indent=2)+'\n')
print('Passed 12 profile/dimension tests: no dark silhouette copies around object depth edges.')
