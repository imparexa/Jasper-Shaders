"""Render the actual End shaders; synthetic sky view, not a Minecraft screenshot."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
import render_smoke as gl
from validate import ROOT
p=gl.program('deferred',{},'world1')
inputs={'colortex0':gl.zero,'depthtex0':gl.ones,'depthtex1':gl.ones,'depthtex2':gl.ones}
def camera(forward):
 f=np.array(forward,dtype=np.float32);f/=np.linalg.norm(f)
 r=np.cross(f,np.array([0,1,0]));r/=np.linalg.norm(r);u=np.cross(r,f)
 inv=np.eye(4,dtype=np.float32);inv[:3,0]=r;inv[:3,1]=u;inv[:3,2]=-f
 return inv
inv=camera((0.12,0.32,-1.0))
extra={'gbufferModelViewInverse':inv,'frameTimeCounter':30.0,'viewWidth':960.,'viewHeight':540.}
a,tex=gl.draw(p,inputs,extra,outputs=2,size=(960,540))
assert np.isfinite(a).all() and a[:,:,:3].min()>0
final,_=gl.draw(gl.program('final',{},'world1'),{'colortex0':tex[0],'colortex2':gl.zero,'depthtex0':gl.ones},extra,size=(960,540))
Image.fromarray((np.clip(final[::-1,:,:3],0,1)*255).astype('uint8')).save(ROOT/'test-evidence/end-celestial-preview.png')
b,_=gl.draw(p,inputs,{**extra,'frameTimeCounter':30.016},outputs=2,size=(960,540))
assert np.max(np.abs(a-b))<0.02
later,_=gl.draw(p,inputs,{**extra,'frameTimeCounter':60.0},outputs=2,size=(960,540))
assert np.mean(abs(a-later))>0.00001
translated,_=gl.draw(p,inputs,{**extra,'cameraPosition':(100.,20.,-80.)},outputs=2,size=(960,540))
assert np.mean(abs(a-translated))>0.001,'Aurora must have positional parallax'
blocked,_=gl.draw(p,{**inputs,'depthtex1':gl.depthTex},extra,outputs=2)
assert blocked[:,:,:3].max()==0,'Sky overwrote opaque geometry'
blind,_=gl.draw(gl.program('final',{},'world1'),{'colortex0':tex[0],'colortex2':gl.zero,'depthtex0':gl.ones},{**extra,'blindness':1.0},size=(960,540))
assert blind[:,:,:3].max()==0
for f in [(0,0,-1),(0,0,1),(1,0,0),(-1,0,0),(0,.99,-.01),(0,-.99,-.01)]:
 image,_=gl.draw(p,inputs,{'gbufferModelViewInverse':camera(f)},outputs=2)
 assert np.isfinite(image).all() and image[:,:,:3].min()>0
report={'tested_in_minecraft':False,'geometry_occlusion':True,'blindness':True,'six_directions_finite':True,'world_space_aurora_parallax':True,'animated_aurora':True,'frame_delta_max':float(np.max(abs(a-b)))}
(ROOT/'end-celestial-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
