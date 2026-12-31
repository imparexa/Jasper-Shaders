"""GPU regression: depth discontinuities may not create phantom sunlight."""
import runpy,ctypes as C,json
from pathlib import Path
import numpy as np
from validate import ROOT,S,expand
n=runpy.run_path(str(Path(__file__).with_name('test_cave_lighting_regression.py')))
g=n['n'];i=g['i']
fs='#version 330 compatibility\n#define OVERWORLD\n'+expand(S/'lib/sunrays.glsl')+'''
uniform vec3 testQ;
uniform vec3 testSlope;
layout(location=0) out vec4 outputColor;
void main(){
 vec2 w=testQ.xy*2.0-1.0;
 vec2 receiver=w*0.18/max(1.0-0.82*length(w),0.001);
 vec3 filtered=softShadowFilter(testQ.xy,testQ.z,receiver,testSlope.xy);
 outputColor=vec4(filtered,1.0);
}
'''
import os
fs=fs.replace('#define SHADOW_SAMPLES 12', '#define SHADOW_SAMPLES '+os.environ.get('TEST_SHADOW_SAMPLES','12'))
p=g['cp']()
for src,kind in [(n['vs'],0x8B31),(fs,0x8B30)]:
 sh=g['cs'](kind);data=C.c_char_p(src.encode());g['ss'](sh,1,C.byref(data),None);g['cc'](sh);ok=i();g['get'](sh,0x8B81,C.byref(ok))
 if not ok.value:
  buf=C.create_string_buffer(65536);g['log'](sh,len(buf),None,buf);raise AssertionError(buf.value.decode())
 g['attach'](p,sh)
g['link'](p);ok=i();g['gp'](p,0x8B82,C.byref(ok));assert ok.value
g['use'](p)
eye=np.eye(4,dtype=np.float32)
for key in ['shadowProjection','shadowModelView']:g['um'](g['loc'](p,key.encode()),1,0,eye.ctypes.data)
for j,key in enumerate(['shadowtex0','shadowtex1','shadowcolor0']):g['u1i'](g['loc'](p,key.encode()),8+j)
def upload(depths,color=(1.,1.,1.)):
 for j in range(3):
  g['active'](0x84C0+8+j);g['bind'](0x0DE1,g['shadow_ids'][j])
  a=np.ones((32,32,4),np.float32)
  if j<2:a[:,:,:3]=np.repeat(np.asarray(depths),8)[None,:,None]
  else:a[:,:,:3]=color
  g['t2'](0x0DE1,0,0x881A,32,32,0,0x1908,0x1406,a.ctypes.data)
  # Intentionally use linear sampler state: exact fetches must still be safe.
  g['param'](0x0DE1,0x2801,0x2601);g['param'](0x0DE1,0x2800,0x2601)
def render(x):
 g['u3f'](g['loc'](p,b'testQ'),x,.5,.5)
 g['begin'](0x0007)
 for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:g['vertex'](a,b,0)
 g['end']();out=np.zeros((4,4,4),np.float32);n['read'](0,0,4,4,0x1908,0x1406,out.ctypes.data)
 assert g['err']()==0
 return out[2,2].tolist()
upload([.4,.4,1.,1.])
values=[render(float(x))[0] for x in np.linspace(.375,.625,33)]
assert values[0]==0.0 and values[-1]==1.0,values
assert all(a<=b for a,b in zip(values,values[1:])),values
assert len(set(values))>=21,values
radius=3 if int(os.environ.get('TEST_SHADOW_SAMPLES','12'))<=4 else 4
for x,actual in zip(np.linspace(.375,.625,33),values):
 texel=x*32.0-0.5
 expected=sum(max(0.0,radius-abs(pixel-texel)) for pixel in range(16,32))/(radius*radius)
 assert abs(actual-expected)<0.001,(x,actual,expected)
assert 0.0<values[8]<0.5 and 0.5<values[24]<1.0,values
upload([1.,1.,1.,1.]);assert render(.5)==[1.,1.,1.,1.]
upload([.4,.4,.4,.4]);assert render(.5)==[0.,0.,0.,1.]
# Front translucent depth blocks, opaque depth clears: preserve glass color.
for j in [1]:
 g['active'](0x84C0+8+j);g['bind'](0x0DE1,g['shadow_ids'][j])
 a=np.ones((32,32,4),np.float32)
 g['t2'](0x0DE1,0,0x881A,32,32,0,0x1908,0x1406,a.ctypes.data)
assert render(.5)==[1.,1.,1.,1.]
# Sweep moving receivers and steep surface planes over fully blocked/lit maps.
# This reproduced false sunlight with the original unbounded correction.
checks=0
for mapDepth,expected in [(0.4,0.0),(0.6,1.0)]:
 upload([mapDepth]*4)
 for slope in [-20.,-4.,-1.,0.,1.,4.,20.]:
  g['u3f'](g['loc'](p,b'testSlope'),slope,slope*0.7,0.)
  for x in np.linspace(.2,.8,49):
   value=render(float(x))[0]
   assert abs(value-expected)<0.001,(mapDepth,slope,x,value)
   checks+=1
report={'tested_in_minecraft':False,'moving_receiver_checks':checks,'unoccluded_and_occluded_stable':True,'smooth_edge_levels':len(set(values))}
(ROOT/'shadow-flicker-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
