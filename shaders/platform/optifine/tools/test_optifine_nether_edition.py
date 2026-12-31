"""Synthetic OptiFine-edition fog and zero-sun regression; not an in-game test."""
import json,re,subprocess
import numpy as np
import render_smoke as gl
from validate import ROOT,S,expand

# Inspect active GLSL: the Nether composite must not even include ray marching.
s=expand(S/'world-1/composite.fsh')
s=re.sub(r'^#version.*$','',s,flags=re.M)
active=subprocess.run(['cpp','-P','-undef'],input=s,text=True,capture_output=True,check=True).stdout
assert 'sunRays' not in active and 'raySunVisibility' not in active
assert 'shadowtex0' not in active

# A rasterized black far surface has depth <1 and must still blend into fog.
checks=[]
for far in (32.,64.,128.,256.):
 for distance in (4.,20.,min(far*0.70,96.)):
  clip=gl.proj@np.array([0.,0.,-distance,1.],np.float32)
  depth=float(clip[2]/clip[3]*0.5+0.5)
  depth_data=np.full((gl.H,gl.W,4),depth,np.float32)
  dt=gl.texture(depth_data)
  # Depth needs full float precision; the color-fixture helper uses RGBA16F.
  gl.BindTex(0x0DE1,dt)
  gl.TexImage(0x0DE1,0,0x8814,gl.W,gl.H,0,0x1908,0x1406,depth_data.ctypes.data)
  inputs={'colortex0':gl.zero,'depthtex0':dt,'depthtex1':dt,'depthtex2':dt}
  outputs=[]
  for sun in ((30.,80.,35.),(-30.,-80.,-35.)):
   p=gl.program('composite',{},'world-1')
   pic,_=gl.draw(p,inputs,{'far':far,'fogColor':(0.2,0.06,0.03),'sunPosition':sun,'shadowLightPosition':sun})
   outputs.append(pic)
  assert np.array_equal(*outputs),'Sun must have no effect on Nether composite'
  center=outputs[0][gl.H//2,gl.W//2,:3]
  if distance==4.:assert np.max(center)==0.,'Nearby dark terrain changed'
  if distance==min(far*0.70,96.):assert np.allclose(center,[0.04,0.008,0.004],atol=0.0001),'Far surface not fully fogged'
  checks.append({'far':far,'distance':distance,'center_rgb':center.tolist(),'sun_independent':True})
# Final exposure must also ignore sun motion.
p=gl.program('final',{},'world-1')
inputs={'colortex0':gl.texture(np.full((gl.H,gl.W,4),0.2,np.float32)),'colortex2':gl.zero,'depthtex0':gl.ones}
a,_=gl.draw(p,inputs,{'sunPosition':(0.,80.,0.)})
b,_=gl.draw(p,inputs,{'sunPosition':(0.,-80.,0.)})
assert np.array_equal(a,b)
report={'tested_in_minecraft':False,'nether_ray_code_excluded':True,'nether_exposure_sun_independent':True,'distance_tests':checks}
(ROOT/'optifine-nether-edition-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS: no Nether sun-ray code; 12 distance cases; stable Nether exposure.')
