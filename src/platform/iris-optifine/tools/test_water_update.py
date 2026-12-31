"""Headless regression checks; synthetic buffers, not Minecraft screenshots."""
import json
import numpy as np
import render_smoke as gl
from validate import S, ROOT
inputs={'gtexture':gl.atlas,'shadowtex0':gl.ones,'colortex4':gl.zero,'depthtex1':gl.ones}
d=np.ones((gl.H,gl.W,4),np.float32)
clip=gl.proj@np.array([0,0,-4,1]);d[:,:,:3]=clip[2]/clip[3]*0.5+0.5
inputs['depthtex1']=gl.texture(d)
p=gl.program('gbuffers_water',{})
report={}
for name,normal in [('stream',(0,0,1)),('pool',(0,1,0))]:
 a,_=gl.draw(p,inputs,geometry=True,material=10001,normal=normal)
 q=gl.program('gbuffers_water',{'WATER_CLARITY':'0.0'})
 b,_=gl.draw(q,inputs,geometry=True,material=10001,normal=normal)
 assert a[:,:,3].mean()<b[:,:,3].mean()
 assert a[:,:,3].min()>0.05
 report[name]={'mean_opacity':float(a[:,:,3].mean()),'lower_clarity_opacity':float(b[:,:,3].mean())}
# Exercise the actual SSR function against a known opaque depth plane.
v=S/'water_test.vsh';f=S/'water_test.fsh'
v.write_text('#version 330 compatibility\n#include "/lib/fullscreen.vsh"\n')
f.write_text('''#version 330 compatibility
#define OVERWORLD
#include "/lib/water.glsl"
in vec2 texcoord;
layout(location=0) out vec4 result;
void main(){
vec3 p=viewPosition(texcoord,0.5);
p*=3.0/(-p.z);
result=vec4(waterReflection(p,vec3(0,1,0),0.0),1.0);
}
''')
try:
 d=np.ones((gl.H,gl.W,4),np.float32)
 clip=gl.proj@np.array([0,0,-6,1]);d[:,:,:3]=clip[2]/clip[3]*0.5+0.5
 depth=gl.texture(d)
 red=np.zeros_like(d);red[:,:,0]=0.8;red[:,:,3]=1
 scene=gl.texture(red)
 for distance in [6,30,60]:
  clip=gl.proj@np.array([0,0,-distance,1]);d[:,:,:3]=clip[2]/clip[3]*0.5+0.5
  depth=gl.texture(d)
  for quality in ['1','2','3']:
   test=gl.program('water_test',{'REFLECTION_QUALITY':quality})
   a,_=gl.draw(test,{'colortex4':scene,'depthtex1':depth})
   centre=a[gl.H//3:2*gl.H//3,gl.W//3:2*gl.W//3,0]
   assert centre.min()>0.7,(quality,distance,float(centre.min()))
   assert a[:,:,:3].max()<=0.81
   empty,_=gl.draw(test,{'colortex4':scene,'depthtex1':gl.ones})
   assert empty[:,:,:3].max()==0,'No sky reflection allowed with zero skylight'
   report['SSR_'+quality+'_'+str(distance)]={'minimum_central_red':float(centre.min()),'empty_depth_no_hit':True}

finally:
 v.unlink();f.unlink()
(ROOT/'water-update-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
