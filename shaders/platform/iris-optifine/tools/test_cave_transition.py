"""Actual GPU regressions for camera-independent outdoor fog and grading."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT,S,expand
original=gl.source
header='#version 330 compatibility\n#define OVERWORLD\n'
body=expand(S/'lib/atmosphere.glsl')+expand(S/'lib/ground_mist.glsl')
def probe_source(path,opts):
 if path.name=='final.fsh':
  return header+body+'''
uniform float probeSky; uniform vec3 probePos;
layout(location=0) out vec4 result;
void main(){vec3 c=applyFog(vec3(0.0),probePos,probeSky);
 result=vec4(groundSurfaceMist(c,probePos,vec3(0,1,0),probeSky,0.0),1.0);}
'''
 return original(path,opts)
gl.source=probe_source
probe=gl.program('final',{})
gl.source=original
opts={'BLOOM_STRENGTH':'0.0','VIGNETTE':'0.0','TAA':'0'}
final=gl.program('final',opts)
terrain=gl.program('gbuffers_terrain',{})
water=gl.program('gbuffers_water',{})
scene=gl.texture(gl.scene*0.045)
geo={'gtexture':gl.atlas,'shadowtex0':gl.ones,'colortex4':gl.sceneTex,'depthtex1':gl.depthTex}
original_uv=gl.UV
lm=[.03125,.96875]
def uv(unit,u,v):
 if unit==0x84C1:u,v=lm
 original_uv(unit,u,v)
gl.UV=uv
checks=0
for sun in [(0.,80.,-20.),(0.,-0.04,-1.),(0.,-80.,-20.)]:
 for sky in [0.,.15,1.]:
  lm[:]=[.03125,.03125+.9375*sky]
  base={'sunPosition':sun,'probePos':(0.,-2.,-90.),'probeSky':sky,'cameraPosition':(100.,70.,100.),'far':512.}
  def captures(eye):
   extra={**base,'eyeBrightnessSmooth':eye}
   return [gl.draw(probe,{},extra)[0],
           gl.draw(final,{'colortex0':scene,'colortex2':gl.zero,'depthtex0':gl.depthTex},extra)[0],
           gl.draw(terrain,geo,extra,geometry=True)[0],
           gl.draw(water,geo,extra,geometry=True,material=10001)[0]]
  ref=captures((0,240))
  for eye in [(0,0),(0,30),(0,80),(0,160),(240,0)]:
   for a,b in zip(ref,captures(eye)):
    assert np.array_equal(a,b),(sun,sky,eye,float(np.max(abs(a-b))))
    checks+=1
# Isolate lighting to verify cave visibility without fog or screen adaptation.
lighting=expand(S/'lib/lighting.glsl')
shader='''
layout(location=0) out vec4 result;
uniform float probeSky, probeBlock, probeAlbedo;
void main(){result=vec4(lightSurface(vec3(probeAlbedo),vec3(0,0,1),vec3(0,0,-3),
 vec2(probeBlock,probeSky)*0.9375+0.03125,1.0,0.0,false),1.0);}
'''
def light_program(enabled):
 b=lighting if enabled else lighting.replace('result*=caveLift;','// local lift disabled')
 gl.source=lambda p,o:header+b+shader if p.name=='final.fsh' else original(p,o)
 p=gl.program('final',{})
 gl.source=original
 return p
on,off=light_program(True),light_program(False)
def lit(p,sky=0.,block=0.,albedo=.18,sun=(0.,-80.,-20.)):
 return gl.draw(p,{'shadowtex0':gl.ones},{'probeSky':sky,'probeBlock':block,'probeAlbedo':albedo,'sunPosition':sun})[0][:,:,:3]
a,b=lit(on),lit(off)
legacy=b*(1+1.8*np.exp(-b/.035))
ratio=float(a.mean()/legacy.mean())
assert 1.10<ratio<1.25,ratio
ad,bd=lit(on,sun=(0.,80.,-20.)),lit(off,sun=(0.,80.,-20.))
legacy_day=bd*(1+1.8*np.exp(-bd/.035))*1.15
day_ratio=float((ad*.85).mean()/legacy_day.mean())
assert 1.10<day_ratio<1.25,day_ratio
assert lit(on,albedo=0.).max()==0.
assert np.array_equal(lit(on,sky=1.),lit(off,sky=1.))
assert np.array_equal(lit(on,block=1.),lit(off,block=1.))
report={'tested_in_minecraft':False,'exact_camera_light_invariance_checks':checks,'covers':['day/dusk/night','fog and ground mist','final exposure and colour grading','terrain','water'],'unlit_neutral_surface_brightness_vs_previous_lift':ratio,'daytime_cave_exposure_compensated_ratio':day_ratio,'fully_skylit_and_torchlit_lighting_unchanged':True,'black_preserved':True}
(ROOT/'cave-transition-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
(ROOT/'cave-brightness-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
