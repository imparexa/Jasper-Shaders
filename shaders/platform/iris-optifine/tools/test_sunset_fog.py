"""Render actual fog/sky functions on Mesa; not an in-game screenshot test."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT,S,expand
original=gl.source
body=expand(S/'lib/atmosphere.glsl')
oldbody=(ROOT/'tools/fixtures/atmosphere-before-sunset-fog-fix.glsl').read_text().replace('#include "/lib/common.glsl"',expand(S/'lib/common.glsl'))
probe_shader='''
uniform vec3 probePosition;
uniform float probeSky;
uniform int probeMode;
layout(location=0) out vec4 result;
void main(){
 vec3 c=probeMode==0?applyFog(vec3(0.0),probePosition,probeSky):atmosphere(normalize(probePosition));
 result=vec4(c,1.0);
}
'''
def make(body):
 gl.source=lambda path,opts: '#version 330 compatibility\n#define OVERWORLD\n'+body+probe_shader if path.name=='final.fsh' else original(path,opts)
 p=gl.program('final',{})
 gl.source=original
 return p
new,old=make(body),make(oldbody)
def draw(p=new,**extra):
 args={'probePosition':(0.,0.,-100.),'probeSky':1.,'probeMode':0,'sunPosition':(0.,-0.04,-1.),'eyeBrightnessSmooth':(0,240),'cameraPosition':(0.,70.,0.),'far':512.,'isEyeInWater':0}
 args.update(extra)
 return gl.draw(p,{},args)[0][:,:,:3]
# A black cave opening viewed from outdoors must receive the same intervening
# air as a lit cliff at the same distance, including at dusk and midnight.
for sun in [(0.,0.04,-1.),(0.,-0.04,-1.),(0.,-1.,0.)]:
 a=draw(sunPosition=sun,probeSky=0.)
 b=draw(sunPosition=sun,probeSky=1.)
 assert np.array_equal(a,b)
 assert a.mean()>0.001
# Fog has no directional sun aureole that can be painted over an opaque ridge.
front=draw();back=draw(probePosition=(0.,0.,100.))
assert np.array_equal(front,back)
oldfront=draw(old);oldback=draw(old,probePosition=(0.,0.,100.))
assert oldfront.mean()>oldback.mean()*1.5
assert front.mean()<oldfront.mean()*0.6
# The real sky retains a softer, directional sunset, fading into night.
sky=draw(probeMode=1);oldsky=draw(old,probeMode=1)
assert sky.mean()<oldsky.mean()*0.65
assert sky.mean()>draw(probeMode=1,probePosition=(0.,0.,100.)).mean()
assert draw(probeMode=1,sunPosition=(0.,-1.,0.)).mean()<sky.mean()*0.25
# Exterior haze remains visible from a cave; underwater air fog is bypassed.
assert np.array_equal(draw(eyeBrightnessSmooth=(0,0)),front)
assert draw(isEyeInWater=1).max()==0
values=[float(draw(probePosition=(0.,0.,-d)).mean()) for d in [1.,10.,30.,60.,120.,200.]]
assert all(a<b for a,b in zip(values,values[1:]))
# Smooth transition as the camera walks through a cave entrance.
entrance=[float(draw(eyeBrightnessSmooth=(0,x)).mean()) for x in range(0,241,5)]
assert all(a<=b+1e-6 for a,b in zip(entrance,entrance[1:]))
assert max(abs(a-b) for a,b in zip(entrance,entrance[1:]))<front.mean()*0.08
report={'tested_in_minecraft':False,'dark_and_lit_endpoint_fog_identical':True,'fog_solar_aureole_removed':True,'sunset_sky_mean_before':float(oldsky.mean()),'sunset_sky_mean_after':float(sky.mean()),'sunward_fog_mean_before':float(oldfront.mean()),'sunward_fog_mean_after':float(front.mean()),'cave_camera_preserves_exterior_fog':True,'underwater_bypassed':True,'distance_haze_means':values,'camera_transition_continuous':True}
(ROOT/'sunset-fog-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
