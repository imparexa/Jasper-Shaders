"""Execute actual GLSL compute shaders on headless OpenGL; synthetic voxel scenes, not Minecraft."""
import ctypes as C
import json, os
import numpy as np
from validate import context,glfunc,source,S,ROOT
TEST_CHUNKS=int(os.environ.get("LIGHT_TEST_CHUNKS","2"))
CASCADE_COUNT={2:1,4:2,8:3,16:4,32:5}[TEST_CHUNKS]
G=context(); u=C.c_uint;i=C.c_int;f=C.c_float;ptr=C.c_void_p
def fn(n,r,*a):return glfunc(G,n,r,*a)
cs=fn('glCreateShader',u,u);ss=fn('glShaderSource',None,u,i,C.POINTER(C.c_char_p),ptr);cc=fn('glCompileShader',None,u);get=fn('glGetShaderiv',None,u,u,C.POINTER(i));log=fn('glGetShaderInfoLog',None,u,i,ptr,C.c_char_p)
cp=fn('glCreateProgram',u);attach=fn('glAttachShader',None,u,u);link=fn('glLinkProgram',None,u);gp=fn('glGetProgramiv',None,u,u,C.POINTER(i));pl=fn('glGetProgramInfoLog',None,u,i,ptr,C.c_char_p)
use=fn('glUseProgram',None,u);loc=fn('glGetUniformLocation',i,u,C.c_char_p);u1i=fn('glUniform1i',None,i,i);u3f=fn('glUniform3f',None,i,f,f,f);u1f=fn('glUniform1f',None,i,f);um=fn('glUniformMatrix4fv',None,i,i,C.c_ubyte,ptr)
gen=fn('glGenTextures',None,i,C.POINTER(u));bind=fn('glBindTexture',None,u,u);tex=fn('glTexImage3D',None,u,i,i,i,i,i,i,u,u,ptr);param=fn('glTexParameteri',None,u,u,i);active=fn('glActiveTexture',None,u);read=fn('glGetTexImage',None,u,i,u,u,ptr)
image=fn('glBindImageTexture',None,u,u,i,C.c_ubyte,i,u,u);dispatch=fn('glDispatchCompute',None,u,u,u);barrier=fn('glMemoryBarrier',None,u);err=fn('glGetError',u)
def program(path,opts={}):
 sh=cs(0x91B9);data=C.c_char_p(source(path,{**opts,"COLORED_LIGHT_CHUNKS":str(TEST_CHUNKS)}).encode());ss(sh,1,C.byref(data),None);cc(sh);ok=i();get(sh,0x8B81,C.byref(ok))
 if not ok.value:
  buf=C.create_string_buffer(65536);log(sh,len(buf),None,buf);raise AssertionError(str(path)+' '+buf.value.decode())
 p=cp();attach(p,sh);link(p);gp(p,0x8B82,C.byref(ok))
 if not ok.value:
  buf=C.create_string_buffer(65536);pl(p,len(buf),None,buf);raise AssertionError(buf.value.decode())
 return p
compiled=0
for opts in [{},{'VOXEL_GI':'0'},{'COLORED_LIGHTING':'0','VOXEL_GI':'0'}]:
 for path in sorted(S.rglob('*.csh')):
  program(path,opts);compiled+=1
print('Compiled and linked',compiled,'compute programs',flush=True)
textures=[]
for j in range(5):
 t=u();gen(1,C.byref(t));textures.append(t.value)
def upload(j,a):
 bind(0x806F,textures[j]);a=np.ascontiguousarray(a)
 tex(0x806F,0,0x8236 if j==0 else 0x881A,64,64,64*CASCADE_COUNT,0,0x8D94 if j==0 else 0x1908,0x1405 if j==0 else 0x1406,a.ctypes.data)
 for k,v in [(0x2801,0x2601 if j else 0x2600),(0x2800,0x2601 if j else 0x2600),(0x2802,0x812F),(0x2803,0x812F),(0x8072,0x812F)]:param(0x806F,k,v)
 image(j,textures[j],0,1,0,0x88BA,0x8236 if j==0 else 0x881A)
def reset(vox):
 upload(0,vox)
 for j in range(1,5):upload(j,np.zeros((64*CASCADE_COUNT,64,64,4),np.float32))
def result(j):
 bind(0x806F,textures[j]);a=np.zeros((64*CASCADE_COUNT,64,64,4),np.float32);read(0x806F,0,0x1908,0x1406,a.ctypes.data);assert np.isfinite(a).all();assert err()==0;return a
ps=[program(S/'world-1'/('shadowcomp'+(str(j) if j else '')+'.csh')) for j in range(4)]
def run(n=12,shift=(0.,0.,0.)):
 for k in range(n):
  p=ps[k%4];use(p)
  for j,name in enumerate(['voxelMaterial','lampA','lampB','giA','giB']):u1i(loc(p,name.encode()),j)
  u1i(loc(p,b'frameCounter'),1)
  u3f(loc(p,b'cameraPosition'),*shift);u3f(loc(p,b'previousCameraPosition'),*( (0.,0.,0.) if k==0 else shift))
  dispatch(16,16,16*CASCADE_COUNT);barrier(0xFFFFFFFF)
 return result(1)
def word(kind,rgb=(1,1,1),level=0):
 c=[round(v*63) for v in rgb];return np.uint32((kind<<24)|(level<<20)|(c[0]<<12)|(c[1]<<6)|c[2])
report={'tested_in_minecraft':False,'compute_program_links':compiled,'tests':{}}
# Layout is numpy z,y,x; source center, probe four blocks to its right.
for name,rgb in [('soul',(0.08,.7,1)),('redstone',(1,.025,.008)),('torch',(1,.48,.12))]:
 v=np.zeros((64*CASCADE_COUNT,64,64),np.uint32);v[32,32,30]=word(64,rgb,15);reset(v);a=run();c=a[32,32,34,:3]
 assert c.max()>.2,(name,c)
 if name=='soul':assert c[2]>c[0]*8
 if name=='redstone':assert c[0]>c[1]*20
 if name=='torch':assert c[0]>c[1]>c[2]
 report['tests'][name]=c.tolist()
# Solid plane prevents direct transmission, not merely dims it.
v=np.zeros((64*CASCADE_COUNT,64,64),np.uint32);v[:,:,32]=word(1);v[32,32,30]=word(64,level=15);reset(v);a=run(20)
assert a[32,32,35,:3].max()<1e-6
report['tests']['opaque_wall_blocked']=True
# Red and blue glass filter neutral light. Full plane avoids routes around it.
for name,idx,channel in [('red',14,0),('blue',11,2)]:
 v[:,:,32]=word(32+idx);reset(v);a=run(20);c=a[32,32,35,:3]
 assert c[channel]>.1 and c[channel]>max(c[(channel+1)%3],c[(channel+2)%3])*4,c
 report['tests'][name+'_glass']=c.tolist()
# Reflection from a red wall should produce red diffuse bounce.
v=np.zeros((64*CASCADE_COUNT,64,64),np.uint32);v[:,:,35]=word(1,(1,.05,.02));v[32,32,30]=word(64,level=15);reset(v);a=run(20);b=result(3)[32,32,34,:3]
assert b[0]>.001 and b[0]>b[1]*20,b
report['tests']['red_wall_bounce']=b.tolist()
# Moving the camera one block reprojects history instead of dragging light.
v=np.zeros((64*CASCADE_COUNT,64,64),np.uint32);v[32,32,30]=word(64,(.08,.7,1),15);reset(v);a=run(20)
v=np.roll(v,-1,axis=2);upload(0,v);a=run(4,(1.,0.,0.));peak=int(np.argmax(a[32,32,:,2]));assert peak==29,peak
report['tests']['camera_reprojection_peak']=peak
# Removal must clear old light quickly.
upload(0,np.zeros_like(v));a=run(32,(1.,0.,0.));assert a[:,:,:,:3].max()<.002
report['tests']['removed_light_max']=float(a[:,:,:,:3].max())
(ROOT/('colored-gi-test-results.json' if TEST_CHUNKS==2 else 'distance-'+str(TEST_CHUNKS)+'-gpu-results.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
# Sunlit red surface: verifies GI is driven by direct sun, not just lamps.
t2=fn('glTexImage2D',None,u,i,i,i,i,i,u,u,ptr)
shadow_ids=[]
for j in range(3):
 t=u();gen(1,C.byref(t));shadow_ids.append(t.value);active(0x84C0+8+j);bind(0x0DE1,t.value)
 pixels=np.ones((4,4,4),np.float32);t2(0x0DE1,0,0x881A,4,4,0,0x1908,0x1406,pixels.ctypes.data)
 param(0x0DE1,0x2801,0x2600);param(0x0DE1,0x2800,0x2600)
ps=[program(S/('shadowcomp'+(str(j) if j else '')+'.csh')) for j in range(4)]
for p in ps:
 use(p)
 for j,key in enumerate(['shadowtex0','shadowtex1','shadowcolor0']):u1i(loc(p,key.encode()),8+j)
 eye=np.eye(4,dtype=np.float32)
 for key in ['shadowProjection','shadowModelView','gbufferModelViewInverse']:
  # Keep the synthetic sunlit surface inside the complete PCF footprint.
  matrix=np.diag([.1,.1,.1,1.]).astype(np.float32) if key=='shadowProjection' else eye
  um(loc(p,key.encode()),1,0,matrix.ctypes.data)
 u3f(loc(p,b'sunPosition'),0,100,0);u3f(loc(p,b'shadowLightPosition'),0,100,0)
v=np.zeros((64*CASCADE_COUNT,64,64),np.uint32);v[31,31,31]=word(1,(1,.05,.02),15);reset(v);run(16);b=result(3)[31,32,31,:3]
assert b[0]>.1 and b[0]>b[1]*20,b
report['tests']['sunlit_red_wall_bounce']=b.tolist()
# Exercise the actual shadow vertex voxel writer with a quad centred in cell 32.
vertex=fn('glVertex3f',None,f,f,f);begin=fn('glBegin',None,u);end=fn('glEnd',None)
atloc=fn('glGetAttribLocation',i,u,C.c_char_p);at4=fn('glVertexAttrib4f',None,u,f,f,f,f)
enable=fn('glEnable',None,u);disable=fn('glDisable',None,u);vp=cp()
for path,kind in [(S/'shadow.vsh',0x8B31),(S/'shadow.fsh',0x8B30)]:
 sh=cs(kind);data=C.c_char_p(source(path,{"COLORED_LIGHT_CHUNKS":str(TEST_CHUNKS)}).encode());ss(sh,1,C.byref(data),None);cc(sh);attach(vp,sh)
link(vp);ok=i();gp(vp,0x8B82,C.byref(ok));assert ok.value
reset(np.zeros_like(v));use(vp)
u1i(loc(vp,b'voxelMaterial'),0);u1i(loc(vp,b'renderStage'),8);u1i(loc(vp,b'gtexture'),8)
um(loc(vp,b'shadowModelViewInverse'),1,0,eye.ctypes.data);u3f(loc(vp,b'cameraPosition'),0,0,0)
# Supply a complete framebuffer even with rasterization discarded.
fbo=u();fn('glGenFramebuffers',None,i,C.POINTER(u))(1,C.byref(fbo))
fn('glBindFramebuffer',None,u,u)(0x8D40,fbo.value)
fn('glFramebufferTexture2D',None,u,u,u,u,i)(0x8D40,0x8CE0,0x0DE1,shadow_ids[0],0)
# Rasterizer discard retains vertex image writes and doesn't require pixels.
enable(0x8C89)
a=atloc(vp,b'mc_Entity');m=atloc(vp,b'at_midBlock');uv=atloc(vp,b'mc_midTexCoord')
at4(a,12001,0,0,0);at4(uv,.5,.5,0,0)
begin(0x0007)
for x,y in [(0,0),(1,0),(1,1),(0,1)]:
 at4(m,(.5-x)*64,(.5-y)*64,32,10);vertex(x,y,0)
end();disable(0x8C89);barrier(0xFFFFFFFF)
bind(0x806F,textures[0]);packed=np.zeros((64*CASCADE_COUNT,64,64),np.uint32);read(0x806F,0,0x8D94,0x1405,packed.ctypes.data)
error=err();assert error==0,hex(error)
assert packed[32,32,32]>>24==65,hex(int(packed[32,32,32]))
assert (packed[32,32,32]>>20)&15==10
report['tests']['shadow_vertex_voxelization']=True
(ROOT/('colored-gi-test-results.json' if TEST_CHUNKS==2 else 'distance-'+str(TEST_CHUNKS)+'-gpu-results.json')).write_text(json.dumps(report,indent=2)+'\n');print('Sunlight GI and shadow vertex voxelization passed',flush=True)

if CASCADE_COUNT==5:
    # Real vertex source 300 blocks away: only outer layers should contain it.
    reset(np.zeros_like(v));use(vp);enable(0x8C89)
    at4(a,12001,0,0,0);begin(0x0007)
    for x,y in [(300,0),(301,0),(301,1),(300,1)]:
        at4(m,(300.5-x)*64,(.5-y)*64,32,10);vertex(x,y,0)
    end();disable(0x8C89);barrier(0xFFFFFFFF)
    bind(0x806F,textures[0]);packed=np.zeros((320,64,64),np.uint32);read(0x806F,0,0x8D94,0x1405,packed.ctypes.data)
    assert packed[288,32,50]>>24==65
    assert not packed[:64].any()
    # Use Nether transport to isolate the lamp from sunlight.
    ps=[program(S/'world-1'/('shadowcomp'+(str(j) if j else '')+'.csh')) for j in range(4)]
    lit=run(8)[288,32,50,:3]
    assert lit[2]>.9 and lit[2]>lit[0]*8,lit
    report['tests']['source_300_blocks_away']=lit.tolist()
    (ROOT/'distance-32-gpu-results.json').write_text(json.dumps(report,indent=2)+'\n')
    print('32-chunk far-cascade writer and propagation passed')
