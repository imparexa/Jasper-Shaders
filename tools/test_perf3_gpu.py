#!/usr/bin/env python3
"""Synthetic GLSL checks for the temporal tent. No Minecraft/TAA-motion emulation."""
import ctypes as C
import importlib.util
import json
from pathlib import Path
import re
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('pixel_backend',ROOT/'tools/test_perf2_gpu.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
build=b.build

def render_frames(fragment,inputs,frames,w=32,h=32):
 p=b.program(fragment);b.use(p)
 output=b.texture(np.zeros((h,w,4),dtype=np.float32));b.bindfb(0x8D40,b.FBO);b.fbtex(0x8D40,0x8CE0,0x0DE1,output,0);assert b.checkfb(0x8D40)==0x8CD5
 ts=[]
 for unit,(name,data) in enumerate(inputs.items()):
  b.active(0x84C0+unit);t=b.texture(data);ts.append(t);b.ui(b.loc(p,name.encode()),unit)
 b.uf(b.loc(p,b'viewWidth'),w);b.uf(b.loc(p,b'viewHeight'),h)
 mat=np.eye(4,dtype=np.float32);b.um(b.loc(p,b'shadowProjection'),1,False,mat.ctypes.data_as(C.POINTER(b.f)))
 b.viewport(0,0,w,h);outputs=[]
 for frame in frames:
  b.ui(b.loc(p,b'frameCounter'),int(frame));b.draw(0x0004,0,3)
  result=np.empty((h,w,4),dtype=np.float32);b.read(0,0,w,h,0x1908,0x1406,result.ctypes.data_as(b.v));assert np.isfinite(result).all();outputs.append(result)
 for t in ts+[output]:b.deletet(1,C.byref(t))
 b.deletep(p);return np.array(outputs)

MAIN='''\nlayout(location=0) out vec4 outputColor;
void main(){vec2 uv=gl_FragCoord.xy/vec2(viewWidth,viewHeight);vec2 warped=uv*2.0-1.0;
vec2 receiver=warped*0.18/max(1.0-0.82*length(warped),0.001);
vec2 slope=vec2(sin(gl_FragCoord.x),cos(gl_FragCoord.y))*0.1;
outputColor=vec4(softShadowFilter(uv,0.5,receiver,slope),1.0);}'''
def shader(files,samples,mode=None,taa=1):
 s=b.expand(files,'shaders/lib/shadows.glsl')
 for name,value in [('SHADOW_SAMPLES',samples),('TAA',taa),('SHADOW_FILTER_MODE',mode)]:
  if value is not None:s=re.sub(r'(#define '+name+r' )\d+',r'\g<1>'+str(value),s)
 return '#version 330 compatibility\n'+s+MAIN

def run(oldroot):
 oldroot=Path(oldroot);old=build.assemble(oldroot,json.loads((oldroot/'config/iris.json').read_text()));new=build.assemble(ROOT,json.loads((ROOT/'config/iris.json').read_text()))
 size=64;rng=np.random.default_rng(105)
 randomFront=rng.random((size,size,4),dtype=np.float32);randomOpaque=np.maximum(randomFront,rng.random(randomFront.shape,dtype=np.float32));tint=rng.random(randomFront.shape,dtype=np.float32)
 inputs={'shadowtex0':randomFront,'shadowtex1':randomOpaque,'shadowcolor0':tint};checks=[]
 for samples in [4,12]:
  reference=render_frames(shader(old,samples),inputs,[10])[0]
  full=render_frames(shader(new,samples,0),inputs,[10])[0]
  taaOff=render_frames(shader(new,samples,1,taa=0),inputs,[10])[0]
  start=render_frames(shader(new,samples,1),inputs,[0,1])
  for label,values in [('reference_mode',full),('taa_off_fallback',taaOff),('startup_reference',start)]:
   error=float(np.abs(values-reference).max());assert error<1e-6,(label,error)
   checks.append({'test':label,'shadow_samples':samples,'max_absolute_error':error})
  diagnostic=render_frames(shader(new,samples,2),inputs,[10])[0]
  assert np.max(np.abs(diagnostic-1))==0;checks.append({'test':'diagnostic_returns_unshadowed','shadow_samples':samples,'status':'passed'})
  temporal=render_frames(shader(new,samples,1),inputs,range(2,1026))
  mean=temporal.mean(axis=0);error=np.abs(mean-reference);maximum=float(error[:,:,:3].max());rmse=float(np.sqrt(np.mean(error[:,:,:3]**2)))
  assert maximum<0.015,(samples,maximum)
  checks.append({'test':'temporal_mean_matches_tent','shadow_samples':samples,'frames':1024,'pixels':1024,'max_absolute_error':maximum,'rmse':rmse})
 # Fully clear and opaque regions must not acquire stochastic shimmer.
 # Keep UV inside the radial warp's valid disk by cropping the corners in checks.
 interior=np.s_[8:24,8:24,:3]
 for label,depth in [('clear',1.0),('opaque',0.0)]:
  data=np.ones((size,size,4),dtype=np.float32)*depth
  output=render_frames(shader(new,12,1),{'shadowtex0':data,'shadowtex1':data,'shadowcolor0':tint},range(2,66))
  err=float(np.abs(output[(slice(None),)+interior]-depth).max());assert err<1e-6,(label,err)
  checks.append({'test':'stable_'+label+'_interior','frames':64,'max_absolute_error':err})
 # A long-running session's sequence wrap must stay finite and in range.
 output=render_frames(shader(new,12,1),inputs,[4095,4096,4097,10000000]);assert output.min()>=0 and output.max()<=1.00001
 checks.append({'test':'sequence_wrap_and_long_session','status':'passed'})
 result={'status':'passed','renderer':b.getstr(0x1F01).decode(),'minecraft_tested':False,'taa_motion_tested':False,'checks':checks}
 (ROOT/'docs/reports/perf3-gpu-tests.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':run(sys.argv[1])
