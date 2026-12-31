#!/usr/bin/env python3
"""Synthetic Mesa pixel tests. Requires numpy + libEGL/libGL; not Minecraft QA."""
import ctypes as C
import importlib.util
import json
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import build
spec=importlib.util.spec_from_file_location('backend',ROOT/'shaders/platform/iris/tools/validate.py')
backend=importlib.util.module_from_spec(spec);spec.loader.exec_module(backend)
gl=backend.context()
def fn(n,r,*a):return backend.glfunc(gl,n,r,*a)
u=C.c_uint;i=C.c_int;f=C.c_float;v=C.c_void_p
create=fn('glCreateShader',u,u);source=fn('glShaderSource',None,u,i,C.POINTER(C.c_char_p),C.POINTER(i));compile_=fn('glCompileShader',None,u)
get=fn('glGetShaderiv',None,u,u,C.POINTER(i));log=fn('glGetShaderInfoLog',None,u,i,C.POINTER(i),C.c_char_p)
cp=fn('glCreateProgram',u);attach=fn('glAttachShader',None,u,u);link=fn('glLinkProgram',None,u);gp=fn('glGetProgramiv',None,u,u,C.POINTER(i));lp=fn('glGetProgramInfoLog',None,u,i,C.POINTER(i),C.c_char_p)
use=fn('glUseProgram',None,u);loc=fn('glGetUniformLocation',i,u,C.c_char_p);ui=fn('glUniform1i',None,i,i);uf=fn('glUniform1f',None,i,f);um=fn('glUniformMatrix4fv',None,i,i,C.c_ubyte,C.POINTER(f))
gen=fn('glGenTextures',None,i,C.POINTER(u));bind=fn('glBindTexture',None,u,u);param=fn('glTexParameteri',None,u,u,i);teximage=fn('glTexImage2D',None,u,i,i,i,i,i,u,u,v);active=fn('glActiveTexture',None,u)
genfb=fn('glGenFramebuffers',None,i,C.POINTER(u));bindfb=fn('glBindFramebuffer',None,u,u);fbtex=fn('glFramebufferTexture2D',None,u,u,u,u,i);checkfb=fn('glCheckFramebufferStatus',u,u)
viewport=fn('glViewport',None,i,i,i,i);draw=fn('glDrawArrays',None,u,i,i);read=fn('glReadPixels',None,i,i,i,i,u,u,v)
deletet=fn('glDeleteTextures',None,i,C.POINTER(u));deletep=fn('glDeleteProgram',None,u);deletes=fn('glDeleteShader',None,u)
getstr=fn('glGetString',C.c_char_p,u)
VERT='''#version 330 compatibility
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.0-1.0,0,1);}'''
def program(fragment):
 p=cp()
 for kind,txt in [(0x8B31,VERT),(0x8B30,fragment)]:
  sh=create(kind);ptr=C.c_char_p(txt.encode());source(sh,1,C.byref(ptr),None);compile_(sh);status=i();get(sh,0x8B81,C.byref(status))
  if not status.value:
   buf=C.create_string_buffer(32768);log(sh,len(buf),None,buf);raise RuntimeError(buf.value.decode())
  attach(p,sh);deletes(sh)
 link(p);status=i();gp(p,0x8B82,C.byref(status))
 if not status.value:
  buf=C.create_string_buffer(32768);lp(p,len(buf),None,buf);raise RuntimeError(buf.value.decode())
 return p
def texture(data):
 data=np.ascontiguousarray(data,dtype=np.float32);h,w,c=data.shape
 t=u();gen(1,C.byref(t));bind(0x0DE1,t)
 for k,value in [(0x2801,0x2600),(0x2800,0x2600),(0x2802,0x812F),(0x2803,0x812F)]:param(0x0DE1,k,value)
 teximage(0x0DE1,0,0x8814,w,h,0,0x1908,0x1406,data.ctypes.data_as(v));return t
FBO=u();genfb(1,C.byref(FBO))
def render(fragment,inputs,w=64,h=64):
 p=program(fragment);use(p)
 output=texture(np.zeros((h,w,4),dtype=np.float32));bindfb(0x8D40,FBO);fbtex(0x8D40,0x8CE0,0x0DE1,output,0);assert checkfb(0x8D40)==0x8CD5
 ts=[]
 for unit,(name,data) in enumerate(inputs.items()):
  active(0x84C0+unit);t=texture(data);ts.append(t);ui(loc(p,name.encode()),unit)
 uf(loc(p,b'viewWidth'),w);uf(loc(p,b'viewHeight'),h)
 mat=np.eye(4,dtype=np.float32);um(loc(p,b'shadowProjection'),1,False,mat.ctypes.data_as(C.POINTER(f)))
 viewport(0,0,w,h);draw(0x0004,0,3)
 result=np.empty((h,w,4),dtype=np.float32);read(0,0,w,h,0x1908,0x1406,result.ctypes.data_as(v))
 for t in ts+[output]:deletet(1,C.byref(t))
 deletep(p);return result

def expand(files,path):
 import re
 return re.sub(r'^\s*#include\s+"([^"]+)"\s*$',lambda m:expand(files,'shaders/'+m[1].lstrip('/')),files[path].decode(),flags=re.M)

def run(oldroot):
 import re
 oldroot=Path(oldroot)
 old=build.assemble(oldroot,json.loads((oldroot/'config/iris.json').read_text()))
 new=build.assemble(ROOT,json.loads((ROOT/'config/iris.json').read_text()))
 rng=np.random.default_rng(4070);checks=[]
 for size in [64,137,512]:
  front=rng.random((size,size,4),dtype=np.float32);opaque=np.maximum(front,rng.random(front.shape,dtype=np.float32));tint=rng.random(front.shape,dtype=np.float32)
  for samples in [4,12]:
   results=[]
   for files in [old,new]:
    text=expand(files,'shaders/lib/shadows.glsl')
    text=re.sub(r'(#define SHADOW_SAMPLES )\d+',r'\g<1>'+str(samples),text)
    frag='#version 330 compatibility\n'+text+'''\nlayout(location=0) out vec4 outputColor;
void main(){vec2 uv=gl_FragCoord.xy/vec2(viewWidth,viewHeight);vec2 warped=uv*2.0-1.0;
vec2 receiver=warped*0.18/max(1.0-0.82*length(warped),0.001);
vec2 slope=vec2(sin(gl_FragCoord.x),cos(gl_FragCoord.y))*0.1;
outputColor=vec4(softShadowFilter(uv,0.5,receiver,slope),1.0);}'''
    results.append(render(frag,{'shadowtex0':front,'shadowtex1':opaque,'shadowcolor0':tint}))
   error=np.abs(results[0]-results[1]);maximum=float(error.max());assert maximum<0.001,(size,samples,maximum)
   checks.append({'kind':'old_vs_new_shadow_pixels','texture_size':size,'shadow_samples':samples,'pixels':4096,'max_absolute_error':maximum,'mean_absolute_error':float(error.mean())})
 # Test real resolve code with known constant layers and incompatible depths.
 resolver=new['shaders/lib/volume_resolve.glsl'].decode()
 frag='''#version 330 compatibility
uniform float viewWidth,viewHeight;uniform sampler2D testDepth;
vec3 viewPosition(vec2 uv,float d){return vec3(uv,-d*100.0);}
'''+resolver+'''\nlayout(location=0) out vec4 outputColor;
void main(){vec2 uv=gl_FragCoord.xy/vec2(viewWidth,viewHeight);float d=texelFetch(testDepth,ivec2(gl_FragCoord.xy),0).r;
float weight;vec4 value=resolveVolume(testDepth,uv,d,weight);outputColor=vec4(value.rgb,weight);}'''
 layer=np.ones((32,32,4),dtype=np.float32)*np.array([0.2,0.4,0.6,1],dtype=np.float32)
 depth=np.ones((64,64,4),dtype=np.float32)*0.5
 result=render(frag,{'colortex3':layer,'testDepth':depth});err=float(np.abs(result[:,:,:3]-layer[0,0,:3]).max());assert err<1e-6
 checks.append({'kind':'constant_volume_preserved','pixels':4096,'max_absolute_error':err})
 # A one-pixel foreground strip has no corresponding coarse depth sample (odd centers).
 depth[:,30,:]=0.1
 result=render(frag,{'colortex3':layer,'testDepth':depth});assert np.max(result[:,30,3])==0
 checks.append({'kind':'thin_foreground_requests_full_resolution_fallback','pixels':64,'maximum_weight':float(np.max(result[:,30,3]))})
 report={'renderer':getstr(0x1F01).decode(),'minecraft_tested':False,'checks':checks,'status':'passed'}
 (ROOT/'docs/reports/perf2-gpu-pixel-tests.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':run(sys.argv[1])
