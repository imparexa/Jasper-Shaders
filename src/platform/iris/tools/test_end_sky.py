"""Full-sphere End background regression; synthetic OpenGL, not Minecraft."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT
p=gl.program('deferred',{'AO_SAMPLES':'0'},'world1')
inputs={'colortex0':gl.zero,'depthtex0':gl.ones,'depthtex1':gl.ones,'depthtex2':gl.ones}
checks=[]
for label,forward,up in [('north',(0,0,-1),(0,1,0)),('south',(0,0,1),(0,1,0)),('east',(1,0,0),(0,1,0)),('west',(-1,0,0),(0,1,0)),('up',(0,1,0),(0,0,1)),('down',(0,-1,0),(0,0,-1))]:
 f=np.array(forward,dtype=np.float32);u=np.array(up,dtype=np.float32)
 inv=np.eye(4,dtype=np.float32);inv[:3,0]=np.cross(f,u);inv[:3,1]=u;inv[:3,2]=-f
 image,_=gl.draw(p,inputs,{'gbufferModelViewInverse':inv},outputs=2)
 assert np.isfinite(image).all() and image[:,:,:3].min()>=0.0
 # Ring and planet silhouettes legitimately introduce sharp sky edges.
 assert image[:,:,:3].max()<4.0
 copy=np.zeros_like(image);gl.ReadBuffer(0x8CE1);gl.Read(0,0,gl.W,gl.H,0x1908,0x1406,copy.ctypes.data)
 assert np.array_equal(image,copy)
 checks.append({'direction':label,'minimum_channel':float(image[:,:,:3].min()),'finite_directional_render':True,'reflection_copy_matches':True})
image,_=gl.draw(p,{**inputs,'depthtex1':gl.depthTex},outputs=2)
assert image[:,:,:3].max()==0, 'Must not overwrite dark geometry'
# The new sky must also remain visible after actual final tone mapping.
image,tex=gl.draw(p,inputs,outputs=2)
final,_=gl.draw(gl.program('final',{},'world1'),{'colortex0':tex[0],'colortex2':gl.zero,'depthtex0':gl.ones})
assert final[:,:,:3].max()>0.02
blind,_=gl.draw(gl.program('final',{},'world1'),{'colortex0':tex[0],'colortex2':gl.zero,'depthtex0':gl.ones},{'blindness':1.0})
assert blind[:,:,:3].max()==0
report={'checks':checks,'dark_geometry_preserved':True,'tone_mapping_passed':True,'blindness_passed':True,'tested_in_minecraft':False}
(ROOT/'end-sky-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
