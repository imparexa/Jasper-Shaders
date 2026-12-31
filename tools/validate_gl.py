#!/usr/bin/env python3
"""Optional Linux Mesa/EGL compile/link audit. Run python3 tools/build.py first.
Reuses each pack's original include-expansion, macro injection and EGL helpers.
Discovers programs instead of relying on legacy hard-coded program counts.
Does not emulate Minecraft loaders or test images, performance or Apple drivers.
"""
import ctypes as C
import importlib.util
import json
from pathlib import Path
import re
import sys
import tempfile
import zipfile
ROOT=Path(__file__).resolve().parents[1]

def audit(platform):
    config=json.loads((ROOT/'config'/f'{platform}.json').read_text())
    archive=ROOT/'dist'/('Jasper-Shaders-v'+config['version']+'-'+config['edition']+'.zip')
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(archive) as z:z.extractall(tmp)
        root=Path(tmp)
        spec=importlib.util.spec_from_file_location('legacy_validator',root/'tools/validate.py')
        backend=importlib.util.module_from_spec(spec);spec.loader.exec_module(backend)
        gl=backend.context();fn=backend.glfunc
        getstr=fn(gl,'glGetString',C.c_char_p,C.c_uint)
        create=fn(gl,'glCreateShader',C.c_uint,C.c_uint)
        source=fn(gl,'glShaderSource',None,C.c_uint,C.c_int,C.POINTER(C.c_char_p),C.POINTER(C.c_int))
        compile_=fn(gl,'glCompileShader',None,C.c_uint)
        get=fn(gl,'glGetShaderiv',None,C.c_uint,C.c_uint,C.POINTER(C.c_int))
        log=fn(gl,'glGetShaderInfoLog',None,C.c_uint,C.c_int,C.POINTER(C.c_int),C.c_char_p)
        cp=fn(gl,'glCreateProgram',C.c_uint)
        attach=fn(gl,'glAttachShader',None,C.c_uint,C.c_uint)
        link=fn(gl,'glLinkProgram',None,C.c_uint)
        gp=fn(gl,'glGetProgramiv',None,C.c_uint,C.c_uint,C.POINTER(C.c_int))
        lp=fn(gl,'glGetProgramInfoLog',None,C.c_uint,C.c_int,C.POINTER(C.c_int),C.c_char_p)
        active=fn(gl,'glGetActiveUniform',None,C.c_uint,C.c_uint,C.c_int,C.POINTER(C.c_int),C.POINTER(C.c_int),C.POINTER(C.c_uint),C.c_char_p)
        ds=fn(gl,'glDeleteShader',None,C.c_uint);dp=fn(gl,'glDeleteProgram',None,C.c_uint)
        props=(root/'shaders/shaders.properties').read_text()
        variants={'DEFAULT':{},'RAINBOW_OUTLINE_ON':{'RAINBOW_BLOCK_OUTLINE':'1'}}
        variants.update({name:dict(token.split(':',1) for token in values.split()) for name,values in re.findall(r'^profile\.(\w+)=(.*)$',props,re.M)})
        if platform == 'iris':
            variants['ORE_LIGHT_OFF']={'ORE_COLORED_LIGHT_STRENGTH':'0.0'}
            variants['ORE_GLOW_OFF']={'ORE_GLOW_STRENGTH':'0.0'}
            variants['LIGHTING_OFF']={'COLORED_LIGHTING':'0','VOXEL_GI':'0'}
            variants['GI_ONLY']={'COLORED_LIGHTING':'0','VOXEL_GI':'1'}
            variants['LAMPS_ONLY']={'COLORED_LIGHTING':'1','VOXEL_GI':'0'}
            variants['ALL_VOXEL_CONSUMERS_OFF']={'COLORED_LIGHTING':'0','VOXEL_GI':'0','END_SHAFT_STRENGTH':'0.0'}
        if platform == 'iris':
            variants['SHADOW_REFERENCE']={'SHADOW_FILTER_MODE':'0'}
            variants['SHADOW_DIAGNOSTIC']={'SHADOW_FILTER_MODE':'2'}
            variants['SHADOW_TEMPORAL_TAA_OFF']={'SHADOW_FILTER_MODE':'1','TAA':'0'}
            variants['VOLUMES_NATIVE']={'VOLUMETRIC_RESOLUTION':'1'}
            variants['VOLUMES_CARTOON']={'VOLUMETRIC_RESOLUTION':'2','SKY_STYLE':'0'}
        variants['POST_OFF']={'TAA':'0','BLOOM_STRENGTH':'0.0','REFLECTION_QUALITY':'0','WATER_QUALITY':'0'}
        variants['END_AURORA_OFF']={'END_AURORA_STRENGTH':'0.0'}
        variants['END_AURORA_MAX']={'END_AURORA_STRENGTH':'1.5','END_VOLUME_STEPS':'48'}
        programs=[[(p,0x8B31),(p.with_suffix('.fsh'),0x8B30)] for p in sorted((root/'shaders').rglob('*.vsh')) if p.parent.name!='lib']
        programs += [[(p,0x91B9)] for p in sorted((root/'shaders').rglob('*.csh')) if p.parent.name!='lib']
        report={'platform':platform,'driver':getstr(0x1F02).decode(),'renderer':getstr(0x1F01).decode(),'minecraft_tested':False,'checks':[],'disabled_compute_checks':[]}
        for name,opts in variants.items():
            stages=0
            for group in programs:
                handles=[];program=cp()
                try:
                    for path,kind in group:
                        sh=create(kind);handles.append(sh)
                        expanded=backend.source(path,opts)
                        expanded=expanded.replace('#version 330 compatibility','#version 330 compatibility\n#define MC_RENDER_STAGE_OUTLINE 19',1)
                        if platform=='optifine':
                            expanded=expanded.replace('#version 330 compatibility','#version 330 compatibility\n#define MC_RENDER_STAGE_TERRAIN_SOLID 8\n#define MC_RENDER_STAGE_TERRAIN_CUTOUT_MIPPED 9\n#define MC_RENDER_STAGE_TERRAIN_CUTOUT 10\n#define MC_RENDER_STAGE_TERRAIN_TRANSLUCENT 12',1)
                        data=expanded.encode();ptr=C.c_char_p(data)
                        source(sh,1,C.byref(ptr),None);compile_(sh)
                        status=C.c_int();get(sh,0x8B81,C.byref(status))
                        if not status.value:
                            buf=C.create_string_buffer(32768);log(sh,len(buf),None,buf)
                            raise RuntimeError(str(path.relative_to(root))+': '+buf.value.decode())
                        attach(program,sh);stages+=1
                    link(program);status=C.c_int();gp(program,0x8B82,C.byref(status))
                    if not status.value:
                        buf=C.create_string_buffer(32768);lp(program,len(buf),None,buf)
                        raise RuntimeError(str(group[0][0].relative_to(root))+': '+buf.value.decode())
                    path=group[0][0]
                    if platform=='iris' and path.suffix=='.csh' and path.stem.startswith('shadowcomp') and path.stem!='shadowcomp6':
                        if name in ('LIGHTING_OFF','ALL_VOXEL_CONSUMERS_OFF','LAMPS_ONLY'):
                            count=C.c_int();gp(program,0x8B86,C.byref(count))
                            uniforms=[]
                            for index in range(count.value):
                                buf=C.create_string_buffer(1024);length=C.c_int();size=C.c_int();kind=C.c_uint()
                                active(program,index,len(buf),C.byref(length),C.byref(size),C.byref(kind),buf)
                                uniforms.append(buf.value.decode())
                            if name=='LAMPS_ONLY':
                                assert not {'giA','giB'} & set(uniforms), (path,uniforms)
                            else:
                                assert not uniforms, (path,uniforms)
                            report['disabled_compute_checks'].append({'profile':name,'program':str(path.relative_to(root)),
                                'active_uniforms':uniforms,'status':'passed'})
                finally:
                    for sh in handles:ds(sh)
                    dp(program)
            report['checks'].append({'profile':name,'linked_programs':len(programs),'compiled_stages':stages})
            print(platform,name,len(programs),'programs passed',flush=True)
        (ROOT/'docs/reports'/f'{platform}-mesa-validation.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    for variant in sys.argv[1:] or ['iris','optifine','macos']:audit(variant)
