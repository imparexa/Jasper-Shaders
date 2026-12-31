"""Execute cache compute + volumetric composite on synthetic block scenes."""
import ctypes as C,json,time,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
import render_smoke as g
from validate import ROOT,S,source,variants
tex3=g.fn('glTexImage3D',None,g.ui,g.i,g.i,g.i,g.i,g.i,g.i,g.ui,g.ui,g.ptr)
bindImage=g.fn('glBindImageTexture',None,g.ui,g.ui,g.i,C.c_ubyte,g.i,g.ui,g.ui)
dispatch=g.fn('glDispatchCompute',None,g.ui,g.ui,g.ui)
barrier=g.fn('glMemoryBarrier',None,g.ui)
readTex=g.fn('glGetTexImage',None,g.ui,g.i,g.ui,g.ui,g.ptr)
finish=g.fn('glFinish',None)
getShader=g.fn('glGetShaderiv',None,g.ui,g.ui,C.POINTER(g.i))
shaderLog=g.fn('glGetShaderInfoLog',None,g.ui,g.i,g.ptr,C.c_char_p)
def compute(opts):
 sh=g.cs(0x91B9);data=C.c_char_p(source(S/'world1/shadowcomp6.csh',opts).encode());g.ss(sh,1,C.byref(data),None);g.cc(sh)
 ok=g.i();getShader(sh,0x8B81,C.byref(ok))
 if not ok.value:
  buf=C.create_string_buffer(65536);shaderLog(sh,len(buf),None,buf);raise AssertionError(buf.value.decode())
 p=g.cp();g.as_(p,sh);g.ll(p);g.gp(p,0x8B82,C.byref(ok));assert ok.value
 return p
opts={'COLORED_LIGHT_CHUNKS':'2','DOF':'0','MOTION_BLUR':'0'}
p=g.program('composite',opts,'world1');pc=compute(opts)
material=g.ui();g.GenTex(1,C.byref(material))
depthmap=g.ui();g.GenTex(1,C.byref(depthmap));g.Active(0x84C0+12);g.BindTex(0x0DE1,depthmap.value)
g.TexImage(0x0DE1,0,0x822E,128,384,0,0x1903,0x1406,None)
for k in [0x2800,0x2801]:g.TexParam(0x0DE1,k,0x2600)
bindImage(1,depthmap.value,0,0,0,0x88B9,0x822E)
def upload(v):
 g.Active(0x84C0+13);g.BindTex(0x806F,material.value)
 tex3(0x806F,0,0x8236,64,64,v.shape[0],0,0x8D94,0x1405,v.ctypes.data)
 for k in [0x2800,0x2801]:g.TexParam(0x806F,k,0x2600)
 bindImage(0,material.value,0,1,0,0x88B8,0x8236)
def build(program=pc):
 g.Use(program);g.uniform(program,'voxelMaterial',0);g.uniform(program,'endPlanetDepth',1)
 dispatch(16,48,1);barrier(0xFFFFFFFF)
def render(extra={},depth=None,program=p):
 g.Active(0x84C0+12);g.BindTex(0x0DE1,depthmap.value)
 d=g.ones if depth is None else depth
 return g.draw(program,{'colortex0':g.zero,'depthtex0':d,'depthtex1':d,'depthtex2':d,'endPlanetDepthSampler':depthmap.value},{'cameraPosition':(0.,70.,0.),'isEyeInWater':0,**extra})[0][:,:,:3]
v=np.zeros((64,64,64),np.uint32);upload(v);build();clear=render()
assert clear.max()>0.006,float(clear.max())
v[:,36:38,:]=1<<24;upload(v);build();roof=render()
# A roof blocks the center rays without changing the scene depth: true light
# occlusion, not a sky decoration, depth edge extrusion, or screen-space blur.
assert roof[g.H//2,g.W//2].max()<clear[g.H//2,g.W//2].max()*0.05,(roof[g.H//2,g.W//2],clear[g.H//2,g.W//2])
v[:]=1<<24;upload(v);build();closed=render();assert closed.max()==0.,closed.max()
v[:]=0;v[8:57,26:58,35:39]=1<<24;upload(v);build();pillar=render()
assert pillar.mean()<clear.mean()*0.95
assert pillar.max()>0.002
Image.fromarray((np.clip(np.concatenate([clear,pillar],axis=1)[::-1]*4,0,1)*255).astype('uint8')).save(ROOT/'test-evidence/end-real-volume-clear-pillar.png')
# Different distances integrate different amounts; near surfaces exclude air.
near=g.texture(np.full((g.H,g.W,4),0.5,np.float32));assert render(depth=near).max()<0.001
poff=g.program('composite',{**opts,'END_SHAFT_STRENGTH':'0.0'},'world1')
assert render(program=poff).max()==0
assert render({'isEyeInWater':1}).max()==0.0
# Camera translation changes actual 3D sampled positions.
v[:]=0;upload(v);build();moved=render({'cameraPosition':(16.,70.,0.)})
assert np.mean(abs(moved-clear))>0.001
# Default (three cascades) and every preset compute must compile too.
for options in variants().values():compute(options);g.program('composite',options,'world1')
pc3=compute({});p3=g.program('composite',{'DOF':'0','MOTION_BLUR':'0'},'world1')
v3=np.zeros((192,64,64),np.uint32);upload(v3);build(pc3)
peaks=[]
for x in [-96.,-48.,0.,48.,96.]:
 a=render({'cameraPosition':(x,70.,0.)},program=p3);assert np.isfinite(a).all();peaks.append(float(a.max()))
assert min(peaks)>0.015 and max(peaks)<0.30,peaks
# Measure the entire new cache + draw/readback, including empty-grid worst case.
timings=[]
for j in range(6):
 begin=time.perf_counter();build(pc3);render(program=p3);finish()
 if j:timings.append((time.perf_counter()-begin)*1000)
report={'tested_in_minecraft':False,'roof_shadow_ratio':float(roof[g.H//2,g.W//2].max()/clear[g.H//2,g.W//2].max()),'enclosed_max':float(closed.max()),'pillar_mean_ratio':float(pillar.mean()/clear.mean()),'default_world_position_peaks':peaks,'ray_samples':24,'cached_depth_taps_per_sample':4,'cache_bytes':128*384*4,'cache_and_composite_median_ms_software_256x144':float(np.median(timings)),'compute_and_composite_variants':len(variants())}
(ROOT/'end-volume-cache-test-results.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
# Test the shipping half-resolution pass followed by its full-size resolve.
resolve=g.program('composite1',{},'world1')
base=g.program('composite1',{'END_SHAFT_STRENGTH':'0.0'},'world1')
def pipeline(program=resolve,depth=None,scene=None,extra={},size=(g.W,g.H)):
 d=g.ones if depth is None else depth;scene=g.zero if scene is None else scene
 ins={'depthtex0':d,'endPlanetDepthSampler':depthmap.value}
 a,t=g.draw(p3,ins,{'isEyeInWater':0,'cameraPosition':(0.,70.,0.),**extra},size=(size[0]//2,size[1]//2))
 a,t=g.draw(program,{'colortex0':scene,'depthtex0':d,'depthtex1':d,'depthtex2':d,'colortex7':t[0]},{'isEyeInWater':0,**extra},size=size)
 return a,t
upload(v3);build(pc3)
a,_=pipeline();assert a[:,:,:3].max()>0.02
# Hard foreground edge: no visible shaft contamination on close geometry.
d=np.ones((g.H,g.W,4),np.float32);d[:,:g.W//2,:]=0.5
a,_=pipeline(depth=g.texture(d));assert a[:,:g.W//2,:3].max()<0.001
# The compute cost is included. Baseline is the same composite with shafts off.
speed={}
for label in ['base','volume']:
 vals=[]
 for n in range(7):
  begin=time.perf_counter()
  if label=='volume':build(pc3);pipeline()
  else:g.draw(base,{'colortex0':g.zero,'depthtex0':g.ones,'depthtex1':g.ones,'depthtex2':g.ones})
  finish()
  if n:vals.append((time.perf_counter()-begin)*1000)
 speed[label]=float(np.median(vals))
report['half_resolution_pipeline_ms_software_256x144']=speed
report['depth_edge_no_leak']=True
# Render a synthetic land scene with real volume integration and opaque depth.
w,h=640,360;cam=np.array([0.,74.,12.],np.float32)
f=np.array([0.,-.13,-1.],np.float32);f/=np.linalg.norm(f)
r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f)
inv=g.I.copy();inv[:3,0]=r;inv[:3,1]=u;inv[:3,2]=-f
xx,yy=np.meshgrid((np.arange(w)+.5)/w*2-1,(np.arange(h)+.5)/h*2-1)
view=np.stack([xx/g.proj[0,0],yy/g.proj[1,1],-np.ones_like(xx)],axis=-1)
view/=np.linalg.norm(view,axis=-1,keepdims=True)
rays=view@inv[:3,:3].T
boxes=[(np.array([-60.,58.,-90.]),np.array([60.,64.,40.])),(np.array([-13.,64.,-29.]),np.array([-9.,96.,-25.])),(np.array([7.,64.,-39.]),np.array([11.,102.,-35.])),(np.array([19.,64.,-55.]),np.array([23.,95.,-51.]))]
travel=np.full((h,w),1e5);idx=np.full((h,w),-1)
for k,(lo,hi) in enumerate(boxes):
 t1=(lo-cam)/rays;t2=(hi-cam)/rays
 enter=np.max(np.minimum(t1,t2),axis=-1);leave=np.min(np.maximum(t1,t2),axis=-1)
 hit=(leave>np.maximum(enter,0))&(enter<travel)&(enter>0)
 travel=np.where(hit,enter,travel);idx=np.where(hit,k,idx)
vp=view*travel[:,:,None];clip=vp[:,:,2]*g.proj[2,2]+g.proj[2,3];dep=clip/(-vp[:,:,2])*.5+.5;dep[idx<0]=1
scene=np.zeros((h,w,4),np.float32);scene[:,:,3]=1
scene[idx==0,:3]=[.16,.12,.21];scene[idx>0,:3]=[.018,.009,.035]
dt=g.texture(np.repeat(dep[:,:,None],4,axis=-1));st=g.texture(scene)
v3[:]=0
zz,yy,xx=np.indices((64,64,64));cells=np.stack([xx,yy,zz],axis=-1)
for c in range(3):
 scale=2**c;world=(cells-32+.5)*scale+np.floor(cam/scale)*scale
 mask=np.zeros((64,64,64),bool)
 for lo,hi in boxes:mask|=np.all((world>=lo)&(world<=hi),axis=-1)
 v3[c*64:(c+1)*64][mask]=1<<24
upload(v3);build(pc3)
extra={'cameraPosition':tuple(float(x) for x in cam),'gbufferModelViewInverse':inv,'frameTimeCounter':30.,'viewWidth':float(w),'viewHeight':float(h)}
sky=g.program('deferred',{},'world1');a,t=g.draw(sky,{'colortex0':st,'depthtex1':dt},extra,outputs=2,size=(w,h))
images=[]
for prog in [base,resolve]:
 a,t2=pipeline(prog,depth=dt,scene=t[0],extra=extra,size=(w,h))
 a,_=g.draw(g.program('final',{},'world1'),{'colortex0':t2[0],'colortex2':g.zero,'depthtex0':dt},extra,size=(w,h))
 images.append(a[:,:,:3])
Image.fromarray((np.clip(np.concatenate(images,axis=1)[::-1],0,1)*255).astype('uint8')).save(ROOT/'test-evidence/end-land-volume-off-on.png')
report['land_scene_tone_mapped_difference']=float(np.mean(abs(images[1]-images[0])))
assert report['land_scene_tone_mapped_difference']>0.002
(ROOT/'end-volume-cache-test-results.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
# The moving shaft field must change over seconds, not flicker frame to frame.
v3[:]=0;upload(v3);build(pc3)
at=render({'frameTimeCounter':20.0},program=p3)
next_frame=render({'frameTimeCounter':20.0+1.0/60.0},program=p3)
later=render({'frameTimeCounter':80.0},program=p3)
frame_delta=float(np.max(abs(at-next_frame)))
long_delta=float(np.mean(abs(at-later)))
assert frame_delta<0.001,frame_delta
assert long_delta>0.001,long_delta
report['slow_drift_frame_delta']=frame_delta
report['slow_drift_60_second_mean_delta']=long_delta
(ROOT/'end-volume-cache-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print('Slow drift: frame delta',frame_delta,'60 second mean change',long_delta)
