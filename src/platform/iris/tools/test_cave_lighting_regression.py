"""GPU regression tests for shadow-driven cave flashes and held-light corner lift."""
import runpy,sys,json
from pathlib import Path
import numpy as np
import ctypes as C
from validate import ROOT,S,expand
# Reuse the actual transport fixture, including its GL context and bound images.
n=runpy.run_path(str(Path(__file__).with_name('test_colored_gi.py')))
report={'tested_in_minecraft':False,'tests':{}}
v=np.zeros((64,64,64),np.uint32);v[31,31,31]=n['word'](1,(1.,.5,.25),0)
n['reset'](v)
values=[]
for frame in range(12):
    # Simulate a bad shadow map alternating between clear and fully occluded.
    for j in range(2):
        n['active'](0x84C0+8+j);n['bind'](0x0DE1,n['shadow_ids'][j])
        depth=np.full((4,4,4),float(frame%2),np.float32)
        n['t2'](0x0DE1,0,0x881A,4,4,0,0x1908,0x1406,depth.ctypes.data)
    # run() executes functions in its original globals dictionary.
    n['run'](4)
    values.append(float(n['result'](3)[31,32,31,:3].max()))
assert max(values)==0.0,values
report['tests']['skyless_cave_alternating_shadow_max']=max(values)
# Same test with moonlight: no artificial interior source either.
for p in n['ps']:
    n['use'](p);n['u3f'](n['loc'](p,b'sunPosition'),0,-100,0)
n['reset'](v);n['run'](8);assert n['result'](3)[:,:,:,:3].max()==0
report['tests']['skyless_cave_moonlight_max']=0.0
# Independently render the actual surface-lighting function into a 4-pixel fixture.
g=n['G'];fn=n['fn'];u=n['u'];i=n['i'];f=n['f'];ptr=n['ptr']
vs='#version 330 compatibility\nvoid main(){gl_Position=gl_Vertex;}\n'
fs='#version 330 compatibility\n#define OVERWORLD\n#define TERRAIN\n'+expand(S/'lib/lighting.glsl')+'''
layout(location=0) out vec4 outputColor;
uniform float testAO;
uniform float testBlock;
uniform vec3 testNormal;
void main(){outputColor=vec4(lightSurface(vec3(0.35),testNormal,vec3(0,0,-4),vec2(testBlock,0.03125),testAO,0.0,false),1.0);}
'''
p=n['cp']()
for src,kind in [(vs,0x8B31),(fs,0x8B30)]:
 sh=n['cs'](kind);data=C.c_char_p(src.encode());n['ss'](sh,1,C.byref(data),None);n['cc'](sh);ok=i();n['get'](sh,0x8B81,C.byref(ok))
 if not ok.value:
  buf=C.create_string_buffer(65536);n['log'](sh,len(buf),None,buf);raise AssertionError(buf.value.decode())
 n['attach'](p,sh)
n['link'](p);ok=i();n['gp'](p,0x8B82,C.byref(ok));assert ok.value
# Existing shadow IDs stay at 8/9/10; light and bounce volumes bind at 12/13.
for unit,texid in [(12,n['textures'][1]),(13,n['textures'][3])]:
 n['active'](0x84C0+unit);n['bind'](0x806F,texid)
n['use'](p)
for key,val in [('shadowtex0',8),('shadowtex1',9),('shadowcolor0',10),('lightVolume',12),('bounceVolume',13),('heldItemId',12000)]:n['u1i'](n['loc'](p,key.encode()),val)
eye=np.eye(4,dtype=np.float32)
for key in ['gbufferModelViewInverse','gbufferModelView','shadowProjection','shadowModelView']:n['um'](n['loc'](p,key.encode()),1,0,eye.ctypes.data)
n['u3f'](n['loc'](p,b'sunPosition'),0,100,0);n['u3f'](n['loc'](p,b'shadowLightPosition'),0,100,0)
# A dedicated RGBA16F framebuffer.
target=u();n['gen'](1,C.byref(target));n['active'](0x84C0);n['bind'](0x0DE1,target.value)
blank=np.zeros((4,4,4),np.float32);n['t2'](0x0DE1,0,0x881A,4,4,0,0x1908,0x1406,blank.ctypes.data)
fbo=u();fn('glGenFramebuffers',None,i,C.POINTER(u))(1,C.byref(fbo));fn('glBindFramebuffer',None,u,u)(0x8D40,fbo.value)
fn('glFramebufferTexture2D',None,u,u,u,u,i)(0x8D40,0x8CE0,0x0DE1,target.value,0)
fn('glViewport',None,i,i,i,i)(0,0,4,4)
read=fn('glReadPixels',None,i,i,i,i,u,u,ptr)
def render(ao,held,block,normal=(0.,0.,1.)):
 n['u1f'](n['loc'](p,b'testAO'),ao);n['u1f'](n['loc'](p,b'testBlock'),block)
 n['u1i'](n['loc'](p,b'heldBlockLightValue'),held);n['u3f'](n['loc'](p,b'testNormal'),*normal)
 n['begin'](0x0007)
 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:n['vertex'](x,y,0)
 n['end']();a=np.zeros((4,4,4),np.float32);read(0,0,4,4,0x1908,0x1406,a.ctypes.data)
 assert n['err']()==0 and np.isfinite(a).all()
 return float(a[2,2,:3]@np.array([.2126,.7152,.0722]))
hand_open=render(1.,14,.03125);hand_corner=render(.65,14,.03125)
placed_open=render(1.,0,.7);placed_corner=render(.65,0,.7)
hand_ratio=hand_corner/hand_open;placed_ratio=placed_corner/placed_open
assert abs(hand_ratio-placed_ratio)<.035,(hand_ratio,placed_ratio)
back=render(1.,14,.03125,(0.,0.,-1.));assert back<hand_open*.35,(back,hand_open)
report['tests']['held_corner_to_open']=hand_ratio
report['tests']['placed_corner_to_open']=placed_ratio
report['tests']['held_back_face_to_front']=back/hand_open
# Coarse cells carrying sunlight must not relight a skyless receiving surface.
baseline=render(1.,0,.03125)
volume=np.zeros((64,64,64,4),np.float32);volume[:,:,:,:3]=(.2,.1,.05)
volume[:,:,:,3]=.2*.2126+.1*.7152+.05*.0722
n['upload'](3,volume)
solar_cave=render(1.,0,.03125)
assert abs(solar_cave-baseline)<.0001,(solar_cave,baseline)
volume[:,:,:,3]=0.0;n['upload'](3,volume)
lamp_cave=render(1.,0,.03125)
assert lamp_cave>baseline*2,(lamp_cave,baseline)
report['tests']['coarse_solar_leak_rejected']=True
report['tests']['block_light_bounce_preserved']=True
(ROOT/'cave-lighting-regression-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
