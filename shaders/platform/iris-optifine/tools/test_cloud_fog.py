"""GPU checks for cloud aerial perspective and foreground occlusion."""
import numpy as np
import render_smoke as gl
from validate import S,expand
original=gl.source
body=expand(S/'lib/atmosphere.glsl')+expand(S/'lib/distant_clouds.glsl')
def source(path,opts):
 if path.name=='final.fsh':
  b=body.replace('#define FOG_DENSITY 1.0','#define FOG_DENSITY '+opts.get('FOG_DENSITY','1.0'))
  return '#version 330 compatibility\n#define OVERWORLD\n'+b+'''\nuniform vec3 probeRay; uniform float probeTravel;
layout(location=0) out vec4 result;
void main(){result=vec4(vec3(cloudAtmosphericFog(normalize(probeRay),probeTravel)),1.0);}
'''
 return original(path,opts)
gl.source=source
on=gl.program('final',{});off=gl.program('final',{'FOG_DENSITY':'0.0'})
gl.source=original
base={'sunPosition':(0.,-80.,20.),'cameraPosition':(0.,70.,0.),'probeRay':(0.,.1,-1.),'probeTravel':200.,'isEyeInWater':0}
def probe(p=on,**extra):return gl.draw(p,{},dict(base,**extra))[0][:,:,:3].mean()
assert 0<probe(probeTravel=50.)<probe(probeTravel=200.)<probe(probeTravel=1000.)<1.0001
assert probe(probeRay=(0.,1.,0.),probeTravel=150.)<probe(probeTravel=1500.)
assert probe(off)==0
assert probe()>probe(sunPosition=(0.,80.,20.))
assert probe(rainStrength=1.)>probe(rainStrength=0.)
# Both actual render paths respond, and keep foreground geometry untouched.
a=np.radians(35);inv=np.eye(4,dtype=np.float32)
inv[1,1]=np.cos(a);inv[1,2]=-np.sin(a);inv[2,1]=np.sin(a);inv[2,2]=np.cos(a)
extra={'gbufferModelViewInverse':inv,'cameraPosition':(200.,70.,300.),'sunPosition':(0.,-80.,20.)}
inputs={'colortex0':gl.sceneTex,'depthtex0':gl.ones,'depthtex1':gl.ones,'depthtex2':gl.ones}
for style in ['0','1']:
 p=gl.program('deferred',{'SKY_STYLE':style});q=gl.program('deferred',{'SKY_STYLE':style,'FOG_DENSITY':'0.0'})
 a=gl.draw(p,inputs,extra,outputs=2)[0];b=gl.draw(q,inputs,extra,outputs=2)[0]
 assert np.isfinite(a).all() and np.max(abs(a-b))>1e-4,style
 blocked=dict(inputs,depthtex0=gl.depthTex,depthtex1=gl.depthTex,depthtex2=gl.depthTex)
 a=gl.draw(p,blocked,extra,outputs=2)[0];b=gl.draw(q,blocked,extra,outputs=2)[0]
 assert np.array_equal(a,b),style
print('PASS: cloud fog increases with distance/rain/night, clears with fog disabled, both cloud styles respond, foreground occlusion preserved.')
