#!/usr/bin/env python3
"""Compile the Mac fallback on Mesa 4.1, not an Apple hardware certification."""
import os,re,json
os.environ['MESA_GL_VERSION_OVERRIDE']='4.1COMPAT'
os.environ['MESA_GLSL_VERSION_OVERRIDE']='410'
os.environ['JASPER_VALIDATION_REPORT']='macos-validation-results.json'
import validate as v
original_source=v.source
original_context=v.context
def source(path,options):
    s=original_source(path,options)
    return re.sub(r'(#version [^\n]+)',r'\1\n#define MC_OS_MAC 1',s,count=1)
v.source=source
# The shared validator requests 4.3; request 4.1 for this path.
import inspect
code=inspect.getsource(original_context).replace('0x30FB,3','0x30FB,1')
exec(code,v.__dict__)
v.main()
p=v.ROOT/'macos-validation-results.json'
r=json.loads(p.read_text());r['platform_path']='MC_OS_MAC';r['tested_on_apple_hardware']=False
(v.ROOT/'macos-validation-results.json').write_text(json.dumps(r,indent=2)+'\n')
