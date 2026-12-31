#!/usr/bin/env python3
"""Nether fog and untouched-background regression checks; synthetic GL only."""
import json
import numpy as np
import render_smoke as gl
from validate import expand,ROOT,S

checks=[]
inputs={'colortex0':gl.zero,'depthtex0':gl.ones,'depthtex1':gl.ones,'depthtex2':gl.ones}
# Other dimensions have their own procedural backgrounds and dedicated tests.
for dim in ['world-1']:
    image,targets=gl.draw(gl.program('deferred',{'AO_SAMPLES':'0'},dim),inputs,{'fogColor':(0.,0.,0.)},outputs=2)
    mean=float(image[:,:,:3].mean())
    if dim=='world-1':
        assert mean>0.01,mean
        copy=np.zeros_like(image)
        gl.ReadBuffer(0x8CE1);gl.Read(0,0,gl.W,gl.H,0x1908,0x1406,copy.ctypes.data)
        assert np.max(np.abs(copy-image))==0.,'Scene snapshot must have the same background'
        checks.append({'test':'Empty Nether pixels and opaque snapshot receive matching fog color','mean_rgb':mean})
# Loaded dark geometry must not be mistaken for empty background.
image,_=gl.draw(gl.program('deferred',{'AO_SAMPLES':'0'},'world-1'),{**inputs,'depthtex0':gl.depthTex,'depthtex1':gl.depthTex},outputs=2)
assert float(image[:,:,:3].max())==0.
checks.append({'test':'Loaded black geometry is not replaced with background','passed':True})

old_source=gl.source
fragment='''#version 330 compatibility
#define NETHER
'''+expand(S/'lib/atmosphere.glsl')+'''
uniform float testDistance;
layout(location=0) out vec4 result;
void main() {
    vec3 color=applyFog(vec3(1.0),vec3(0.0,0.0,-testDistance),1.0);
    result=vec4(vec3((1.0-color.r)/0.96),1.0);
}
'''
gl.source=lambda path,options:fragment if path.name=='final.fsh' else old_source(path,options)
p=gl.program('final',{})
gl.source=old_source
amounts={}
for distance in [4.,10.,20.,64.,100.,128.]:
    image,_=gl.draw(p,{}, {'testDistance':distance,'fogColor':(0.,0.,0.),'far':128.})
    amount=float(image[0,0,0]);amounts[distance]=amount
    checks.append({'test':'Nether fog curve','distance_blocks':distance,'fog_fraction':amount})
assert amounts[4.]<0.001 and amounts[10.]<0.001
assert amounts[20.]<0.12
assert amounts[100.]>0.94 and amounts[128.]>0.999
assert all(a<=b for a,b in zip(amounts.values(),list(amounts.values())[1:]))
report={'description':'Controlled OpenGL tests of actual atmosphere function and deferred pass; not Minecraft runtime testing.','checks':checks}
(ROOT/'nether-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
