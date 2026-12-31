"""GPU regression checks for local ground haze without ghost silhouettes."""
import numpy as np
import render_smoke as gl
from validate import S,expand
original=gl.source
body=expand(S/'lib/ground_mist.glsl')
assert 'texture(' not in body and 'depthtex' not in body and 'colortex' not in body
composite=(S/'lib/composite.fsh').read_text()
assert 'terrainMist(' not in composite and 'ground_mist.glsl' not in composite
header='#version 330 compatibility\n#define OVERWORLD\n'+expand(S/'lib/common.glsl')+'\nuniform ivec2 eyeBrightnessSmooth;\n'
def source(path,opts):
 if path.name=='final.fsh':
  return header+body+'''\nuniform vec3 probePos, probeNormal; uniform float probeSky, probeEmission;
layout(location=0) out vec4 result;
void main(){result=vec4(groundSurfaceMist(vec3(0.0),probePos,probeNormal,probeSky,probeEmission),1.0);}
'''
 return original(path,opts)
gl.source=source
program=gl.program('final',{})
gl.source=original
base={'isEyeInWater':0,'probePos':(0.,-2.,-40.),'probeNormal':(0.,1.,0.),'probeSky':1.,'probeEmission':0.,'cameraPosition':(100.,70.,100.),'sunPosition':(0.,-80.,20.)}
def probe(inputs={},**extra):
 return gl.draw(program,inputs,dict(base,**extra))[0][:,:,:3]
a=probe(); assert a.mean()>0
assert np.array_equal(a,probe(eyeBrightnessSmooth=(0,0)))
assert np.isfinite(a).all() and a.max()<=.06*.18
for change in [dict(probeNormal=(1.,0.,0.)),dict(probeNormal=(0.,-1.,0.)),dict(probeSky=0.),dict(probeEmission=1.),dict(isEyeInWater=1),dict(sunPosition=(0.,80.,20.)),dict(probePos=(0.,-.2,-.5))]:
 assert probe(**change).max()==0,change
# Changing surrounding object/depth images cannot affect local mist.
noise=gl.texture(np.random.default_rng(7).random((gl.H,gl.W,4),dtype=np.float32))
assert np.array_equal(a,probe({'depthtex0':noise,'depthtex1':noise,'depthtex2':noise,'colortex0':noise}))
assert np.array_equal(a,probe(cameraPosition=(100.,170.,100.)))
assert np.array_equal(a,probe(frameTimeCounter=100.))
print('PASS: no neighbour-image sampling, no ghost response to scene/depth changes, no fixed altitude band, walls/plants/emission/day/caves/underwater suppressed.')

opts={'TAA':'0','BLOOM_STRENGTH':'0.0','VIGNETTE':'0.0'}
inputs={'colortex0':gl.texture(gl.scene*0.04),'colortex2':gl.zero,'depthtex0':gl.depthTex}
for dimension in ['', 'world-1','world1']:
    new=gl.program('final',opts,dimension)
    old=gl.program('final',dict(opts,NIGHT_SATURATION='1.0'),dimension)
    for sun in [(0.,80.,20.),(0.,-80.,20.)]:
        extra={'sunPosition':sun}
        n=gl.draw(new,inputs,extra)[0][:,:,:3]
        o=gl.draw(old,inputs,extra)[0][:,:,:3]
        if dimension or sun[1]>0: assert np.array_equal(n,o)
        else:
            assert np.mean(np.ptp(n,axis=2))<np.mean(np.ptp(o,axis=2))*0.9
            reduction=1-float(np.mean(np.ptp(n,axis=2))/np.mean(np.ptp(o,axis=2)))

print("PASS: night colour grading; daytime and other dimensions retain their grading.")
