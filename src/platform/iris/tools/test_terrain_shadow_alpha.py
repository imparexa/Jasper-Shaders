"""Render the real shadow fragment shader: terrain AO must never create holes."""
import runpy,ctypes as C,json
from pathlib import Path
import numpy as np
from validate import ROOT,S,source
n=runpy.run_path(str(Path(__file__).with_name('test_cave_lighting_regression.py')))
g=n['n'];i=g['i']
vs='''#version 330 compatibility
uniform float testAO;
uniform int testMaterial;
out vec2 texcoord;
out vec4 tint;
flat out int material;
void main(){gl_Position=gl_Vertex;texcoord=vec2(.5);tint=vec4(1,1,1,testAO);material=testMaterial;}
'''
fs=source(S/'shadow.fsh',{})
# Reproduce the old alpha path using the same compiled shader and GL state.
old=fs.replace('if(opacity<0.5) discard;','if(texel.a*tint.a<0.5) discard;')
def program(fragment):
 p=g['cp']()
 for src,kind in [(vs,0x8B31),(fragment,0x8B30)]:
  sh=g['cs'](kind);data=C.c_char_p(src.encode());g['ss'](sh,1,C.byref(data),None);g['cc'](sh);ok=i();g['get'](sh,0x8B81,C.byref(ok))
  if not ok.value:
   buf=C.create_string_buffer(65536);g['log'](sh,len(buf),None,buf);raise AssertionError(buf.value.decode())
  g['attach'](p,sh)
 g['link'](p);ok=i();g['gp'](p,0x8B82,C.byref(ok));assert ok.value
 return p
fixed,previous=program(fs),program(old)
clearColor=g['fn']('glClearColor',None,g['f'],g['f'],g['f'],g['f'])
clear=g['fn']('glClear',None,g['u'])
def render(p,stage,ao,alpha=1.,material=0):
 g['use'](p)
 for key,val in [('gtexture',8),('renderStage',stage),('testMaterial',material)]:g['u1i'](g['loc'](p,key.encode()),val)
 g['u1f'](g['loc'](p,b'testAO'),ao)
 g['active'](0x84C0+8);g['bind'](0x0DE1,g['shadow_ids'][0])
 texture=np.ones((4,4,4),np.float32);texture[:,:,3]=alpha
 g['t2'](0x0DE1,0,0x881A,4,4,0,0x1908,0x1406,texture.ctypes.data)
 clearColor(1,1,1,1);clear(0x4000)
 g['begin'](0x0007)
 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:g['vertex'](x,y,0)
 g['end']();out=np.zeros((4,4,4),np.float32);n['read'](0,0,4,4,0x1908,0x1406,out.ctypes.data)
 assert g['err']()==0
 return bool(out[2,2,0]<.01)
assert not render(previous,8,.4),'Old bug did not reproduce'
results={}
for stage in [8,9,10,12]:
 for ao in [0.,.2,.4,.49,.5,.6,1.]:assert render(fixed,stage,ao),(stage,ao)
 results[str(stage)]='solid at every tested AO'
for stage in [8,9,10,12]:assert not render(fixed,stage,.4,0.),stage
assert not render(fixed,16,.2),'Entity alpha was lost'
assert render(fixed,16,1.),'Opaque entity shadow missing'
report={'tested_in_minecraft':False,'old_shadow_hole_reproduced':True,'terrain_stages':results,'cutout_holes_preserved':True,'entity_alpha_preserved':True}
(ROOT/'terrain-shadow-alpha-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
