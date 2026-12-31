import json
import numpy as np
import render_smoke as gl
from validate import ROOT
p=gl.program('final',{'BLOOM_STRENGTH':'1.0'})
bright=gl.texture(np.ones((gl.H,gl.W,4),np.float32)*4)
results={}
for name,d in [('sky',1.0),('distant',gl.depth_from_z(20)),('near',gl.depth_from_z(1))]:
 depth=gl.texture(np.full((gl.H,gl.W,4),d,np.float32))
 inputs={'colortex0':bright,'colortex2':bright,'depthtex0':depth}
 base,_=gl.draw(p,inputs,{'blindness':0.0})
 blind,_=gl.draw(p,inputs,{'blindness':1.0})
 assert np.isfinite(blind).all()
 if name=='near':assert np.allclose(base,blind)
 else:assert np.max(blind[:,:,:3])==0
 results[name]={'normal_max':float(base[:,:,:3].max()),'blind_max':float(blind[:,:,:3].max())}
(ROOT/'blindness-test-results.json').write_text(json.dumps(results,indent=2)+'\n')
print(results)
