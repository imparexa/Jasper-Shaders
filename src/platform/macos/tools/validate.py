#!/usr/bin/env python3
"""Structural checks and real Mesa OpenGL compile/link checks via surfaceless EGL.
Uses only Python's standard library and system libEGL/libGL on Linux.
Does not emulate Iris patching or replace Minecraft runtime validation.
"""
import ctypes as C
import json, os, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=ROOT/'shaders'

def expand(path, stack=()):
    if path in stack: raise ValueError(f'Include cycle: {path}')
    text=path.read_text()
    def inc(m):
        p=S/m[1].lstrip('/') if m[1].startswith('/') else path.parent/m[1]
        assert p.is_file(),f'Missing include {p}'
        return expand(p,stack+(path,))
    return re.sub(r'^\s*#include\s+"([^"]+)"\s*$',inc,text,flags=re.M)

def variants():
    result={'DEFAULT':{}, 'LIGHTS_OFF':{'COLORED_LIGHTING':'0','VOXEL_GI':'0'}, 'GI_OFF':{'VOXEL_GI':'0'}, 'LIGHTS_ONLY_GI':{'COLORED_LIGHTING':'0'}, 'LIGHT_FAST':{'LIGHT_PROPAGATION':'2'}, 'LIGHT_RESPONSIVE':{'LIGHT_PROPAGATION':'6'}}
    for name,line in re.findall(r'^profile\.(\w+)=(.*)$',(S/'shaders.properties').read_text(),re.M):
        result[name]=dict(token.split(':') for token in line.split())
    for distance in [2,4,8,16,32]:
        result['DISTANCE_'+str(distance)]={'SHADOW_DISTANCE_CHUNKS':'2','COLORED_LIGHT_CHUNKS':str(distance)}
    result['DISTANCE_DISABLED']={'SHADOW_DISTANCE_CHUNKS':'2','COLORED_LIGHT_CHUNKS':'32','COLORED_LIGHTING':'0','VOXEL_GI':'0'}
    result['TAA_EDGE_OFF']={'TAA_EDGE_STRENGTH':'0.0'}
    result['TAA_EDGE_MAX']={'TAA_EDGE_STRENGTH':'1.0'}
    result['TAA_OFF']={'TAA':'0'}
    result['TAA_STRONG']={'TAA_BLEND':'0.95','TAA_CLAMP':'1.5','TAA_SHARPNESS':'0.35'}
    result['CAMERA_EFFECTS']={**result['ULTRA'],'DOF':'1','MOTION_BLUR':'1'}
    result['FLAT_WATER']={**result['LOW'],'WATER_QUALITY':'0'}
    result['MID_REFLECTIONS']={**result['HIGH'],'REFLECTION_QUALITY':'2'}
    result["CARTOONY_SKY"]={"SKY_STYLE":"0"}
    removed={'GLASS_COLOR_STRENGTH', 'COLORED_LIGHT_CHUNKS', 'COLORED_LIGHT_STRENGTH', 'GI_STRENGTH', 'COLORED_LIGHTING', 'LIGHT_PROPAGATION', 'VOXEL_GI'}
    return {name:{k:v for k,v in values.items() if k not in removed} for name,values in result.items()}

def source(path,options):
    s=expand(path)
    for key,value in options.items():
        s=re.sub(r'(#define\s+'+re.escape(key)+r'\s+)\S+',lambda m:m[1]+value,s,count=1)
        s=re.sub(r'(const\s+(?:int|float)\s+'+re.escape(key)+r'\s*=\s*)[^;]+',lambda m:m[1]+value,s,count=1)
    # Iris injects stage constants. Here only the referenced STARS token is needed.
    macros='\n#define MC_RENDER_STAGE_STARS 4\n#define MC_RENDER_STAGE_TERRAIN_SOLID 8\n#define MC_RENDER_STAGE_TERRAIN_CUTOUT_MIPPED 9\n#define MC_RENDER_STAGE_TERRAIN_CUTOUT 10\n#define MC_RENDER_STAGE_TERRAIN_TRANSLUCENT 12\n#define MC_RENDER_STAGE_BLOCK_ENTITIES 13\n'
    s=re.sub(r'(#version [^\n]+)',lambda m:m[1]+macros,s,count=1)
    return s

def context():
    os.environ.setdefault('EGL_PLATFORM','surfaceless')
    egl=C.CDLL('libEGL.so.1'); gl=C.CDLL('libGL.so.1')
    def e(name,restype,args):
        f=getattr(egl,name);f.restype=restype;f.argtypes=args;return f
    display=e('eglGetDisplay',C.c_void_p,[C.c_void_p])(None)
    major=C.c_int();minor=C.c_int()
    assert e('eglInitialize',C.c_uint,[C.c_void_p,C.POINTER(C.c_int),C.POINTER(C.c_int)])(display,C.byref(major),C.byref(minor)), 'EGL init failed'
    assert e('eglBindAPI',C.c_uint,[C.c_uint])(0x30A2)
    attrs=(C.c_int*13)(0x3033,1,0x3040,8,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3038)
    config=C.c_void_p();n=C.c_int()
    assert e('eglChooseConfig',C.c_uint,[C.c_void_p,C.POINTER(C.c_int),C.POINTER(C.c_void_p),C.c_int,C.POINTER(C.c_int)])(display,attrs,C.byref(config),1,C.byref(n)) and n.value
    ca=(C.c_int*7)(0x3098,4,0x30FB,3,0x30FD,2,0x3038)
    ctx=e('eglCreateContext',C.c_void_p,[C.c_void_p,C.c_void_p,C.c_void_p,C.POINTER(C.c_int)])(display,config,None,ca)
    assert ctx,'Compatibility context unavailable'
    assert e('eglMakeCurrent',C.c_uint,[C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p])(display,None,None,ctx)
    return gl

def glfunc(gl,name,restype,*args):
    f=getattr(gl,name);f.restype=restype;f.argtypes=list(args);return f

def main():
    gl=context()
    getstr=glfunc(gl,'glGetString',C.c_char_p,C.c_uint)
    report={'driver':getstr(0x1F02).decode(),'renderer':getstr(0x1F01).decode(),'tested_in_minecraft':False,'iris_gbuffers_sampler_policy_checked':True,'checks':[]}
    create=glfunc(gl,'glCreateShader',C.c_uint,C.c_uint)
    src=glfunc(gl,'glShaderSource',None,C.c_uint,C.c_int,C.POINTER(C.c_char_p),C.POINTER(C.c_int))
    compile_=glfunc(gl,'glCompileShader',None,C.c_uint)
    get=glfunc(gl,'glGetShaderiv',None,C.c_uint,C.c_uint,C.POINTER(C.c_int))
    log=glfunc(gl,'glGetShaderInfoLog',None,C.c_uint,C.c_int,C.POINTER(C.c_int),C.c_char_p)
    cp=glfunc(gl,'glCreateProgram',C.c_uint)
    attach=glfunc(gl,'glAttachShader',None,C.c_uint,C.c_uint)
    link=glfunc(gl,'glLinkProgram',None,C.c_uint)
    gp=glfunc(gl,'glGetProgramiv',None,C.c_uint,C.c_uint,C.POINTER(C.c_int))
    lp=glfunc(gl,'glGetProgramInfoLog',None,C.c_uint,C.c_int,C.POINTER(C.c_int),C.c_char_p)
    uniform_location=glfunc(gl,'glGetUniformLocation',C.c_int,C.c_uint,C.c_char_p)
    ds=glfunc(gl,'glDeleteShader',None,C.c_uint)
    dp=glfunc(gl,'glDeleteProgram',None,C.c_uint)
    programs=sorted(p for p in S.rglob('*.vsh') if p.parent.name!='lib')
    assert len(programs)==72
    for f in S.rglob('*.fsh'):
        if f.parent.name!='lib': assert f.with_suffix('.vsh').is_file()
    for v in programs:assert v.with_suffix('.fsh').is_file()
    settings=(S/'lib/settings.glsl').read_text()
    allowed={k:vals.split() for k,_,vals in re.findall(r'#define\s+(\w+)\s+(\S+)\s*//\s*\[([^\]]+)\]',settings)}
    allowed.update({k:vals.split() for k,vals in re.findall(r'const (?:int|float) (\w+) = [^;]+; // \[([^\]]+)\]',settings)})
    props=(S/'shaders.properties').read_text()
    for screen in re.findall(r'^screen(?:\.\w+)?=(.*)',props,re.M):
        for token in screen.split():
            if not token.startswith(('<','[')):assert token in allowed,token
    for name,opts in variants().items():
        for k,v in opts.items():assert v in allowed[k],(k,v)
        count=0
        for v in programs:
            p=cp();shaders=[]
            for path,kind in [(v,0x8B31),(v.with_suffix('.fsh'),0x8B30)]:
                data=source(path,opts).encode();ptr=C.c_char_p(data)
                sh=create(kind);src(sh,1,C.byref(ptr),None);compile_(sh)
                ok=C.c_int();get(sh,0x8B81,C.byref(ok))
                if not ok.value:
                    out=C.create_string_buffer(65536);log(sh,len(out),None,out)
                    raise RuntimeError(f'{name} {path.relative_to(ROOT)}\n{out.value.decode()}')
                attach(p,sh);shaders.append(sh)
            link(p);ok=C.c_int();gp(p,0x8B82,C.byref(ok))
            if not ok.value:
                out=C.create_string_buffer(65536);lp(p,len(out),None,out)
                raise RuntimeError(f'LINK {name} {v.relative_to(ROOT)}\n{out.value.decode()}')
            # Iris binds colortex0..3 to atlas data in gbuffers. A desktop GL
            # compiler alone cannot detect this integration error.
            if v.stem.startswith('gbuffers_'):
                for index in range(4):
                    assert uniform_location(p,('colortex'+str(index)).encode())<0, f'Forbidden Iris gbuffers scene sampler: {v}: colortex{index}'
            for sh in shaders:ds(sh)
            dp(p);count+=1
        report['checks'].append({'variant':name,'linked_programs':count,'compiled_stages':count*2})
        print(name,count,'programs compiled and linked',flush=True)
    report['total_program_links']=sum(x['linked_programs'] for x in report['checks'])
    report['total_stage_compilations']=report['total_program_links']*2
    (ROOT/os.environ.get('JASPER_VALIDATION_REPORT','validation-results.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
