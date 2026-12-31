"""Cloud option response and bounded synthetic timing, not a hardware FPS test."""
import json,time
import numpy as np
import render_smoke as gl
from validate import ROOT
inputs={'colortex0':gl.zero,'depthtex0':gl.ones,'depthtex1':gl.ones,'depthtex2':gl.ones}
a=np.radians(35);inv=np.eye(4,dtype=np.float32);inv[1,1]=np.cos(a);inv[1,2]=-np.sin(a);inv[2,1]=np.sin(a);inv[2,2]=np.cos(a)
extra={'gbufferModelViewInverse':inv,'cameraPosition':(200.,70.,300.)}
def render(opts,extra=extra):
 p=gl.program('deferred',{'AO_SAMPLES':'0',**opts});return gl.draw(p,inputs,extra,outputs=2)[0]
base=render({});checks={}
for key,values in {'CLOUD_THICKNESS':['32.0','160.0'],'CLOUD_HEIGHT':['128.0','320.0'],'CLOUD_COVERAGE':['0.0','1.0'],'CLOUD_DENSITY':['0.25','2.0'],'CLOUD_SCALE':['75.0','300.0'],'CLOUD_DISTANCE':['2000.0','6000.0'],'CLOUD_SHADOW_QUALITY':['0','2'],'CLOUD_STEPS':['24']}.items():
 means=[]
 for v in values:
  pic=render({key:v});assert np.isfinite(pic).all();means.append(float(pic[:,:,:3].mean()))
  if key!='CLOUD_STEPS' and not (key=='CLOUD_DISTANCE' and v=='6000.0'): assert np.max(abs(pic-base))>1e-5,(key,v)
 checks[key]=means
still=render({'CLOUD_SPEED':'0.0'},{**extra,'frameTimeCounter':1.0})
still2=render({'CLOUD_SPEED':'0.0'},{**extra,'frameTimeCounter':100.0})
assert np.array_equal(still,still2)
moving=render({'CLOUD_SPEED':'2.0'},{**extra,'frameTimeCounter':100.0});assert np.max(abs(moving-still))>0.01
# Compare the previous dense integrator with current defaults on the same fixture.
original=gl.source;old=(ROOT/'tools/fixtures/clouds-before-optimization.glsl').read_text();new=(ROOT/'shaders/lib/distant_clouds.glsl').read_text()
gl.source=lambda path,opts:original(path,opts).replace(new,old)
pold=gl.program('deferred',{'AO_SAMPLES':'0'})
gl.source=original;pnew=gl.program('deferred',{'AO_SAMPLES':'0'})
timing={}
for name,p in [('before',pold),('after',pnew)]:
 gl.draw(p,inputs,extra,outputs=2)
 samples=[]
 for _ in range(3):
  start=time.perf_counter();gl.draw(p,inputs,extra,outputs=2);samples.append(time.perf_counter()-start)
 timing[name]=float(np.median(samples))
report={'option_means':checks,'frozen_wind':True,'moving_wind':True,'software_renderer_seconds':timing,'hardware_fps_test':False}
(ROOT/'cloud-controls-test-results.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
