"""GPU regression: depth discontinuities may not create phantom sunlight."""
import runpy,ctypes as C,json
from pathlib import Path
import numpy as np
from validate import ROOT,S,expand
n=runpy.run_path(str(Path(__file__).with_name('test_cave_lighting_regression.py')))
g=n['n'];i=g['i']
fs='#version 330 compatibility\n#define OVERWORLD\n'+expand(S/'lib/sunrays.glsl')+'''
uniform vec3 testQ;
layout(location=0) out vec4 outputColor;
void main(){
 vec3 conservative=conservativeShadowTransmission(testQ);
 float exact=shadowTexelTransmission(ivec2(floor(testQ.xy*vec2(textureSize(shadowtex0,0)))),testQ.z).r;
 float oldInterpolated=step(testQ.z,texture(shadowtex0,testQ.xy).r);
 vec2 warped=testQ.xy*2.0-1.0;
 vec2 unwarped=warped*0.18/(1.0-0.82*length(warped));
 float ray=raySunVisibility(vec3(unwarped,(testQ.z-0.5)*4.0));
 outputColor=vec4(conservative.r,exact,oldInterpolated,ray);
}
'''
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
  a=np.ones((4,4,4),np.float32)
  if j<2:a[:,:,:3]=np.asarray(depths)[None,:,None]
  else:a[:,:,:3]=color
  g['t2'](0x0DE1,0,0x881A,4,4,0,0x1908,0x1406,a.ctypes.data)
  # Intentionally use linear sampler state: exact fetches must still be safe.
  g['param'](0x0DE1,0x2801,0x2601);g['param'](0x0DE1,0x2800,0x2601)
def render(x):
 g['u3f'](g['loc'](p,b'testQ'),x,.5,.5)
 g['begin'](0x0007)
 for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:g['vertex'](a,b,0)
 g['end']();out=np.zeros((4,4,4),np.float32);n['read'](0,0,4,4,0x1908,0x1406,out.ctypes.data)
 assert g['err']()==0
 return out[2,2].tolist()
upload([.4,.4,1.,1.]);edge=render(.49)
assert edge==[0.,0.,1.,0.],edge
# Sweep sub-texel positions on the hill side of a moving shadow boundary.
for x in np.linspace(.38,.499,24):assert render(float(x))[:2]==[0.,0.]
upload([1.,1.,1.,1.]);clear=render(.5);assert clear==[1.,1.,1.,1.]
upload([.4,.4,.4,.4]);blocked=render(.5);assert blocked==[0.,0.,0.,0.]
report={'tested_in_minecraft':False,'silhouette_conservative_exact_old_ray':edge,'clear':clear,'blocked':blocked,'blocked_subtexel_positions':24}
(ROOT/'hill-shadow-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
