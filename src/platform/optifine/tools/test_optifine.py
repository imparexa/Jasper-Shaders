"""Compatibility regression: preprocessing and synthetic GL, NOT Minecraft."""
import json, re, subprocess, sys, zipfile
import numpy as np
import validate
import render_smoke as gl

original = zipfile.ZipFile(sys.argv[1]) if len(sys.argv)>1 else None

def preprocess(s, iris=False):
    s=re.sub(r'^#version.*$', '', s, flags=re.M)
    args=['cpp','-P','-undef']+(['-DIS_IRIS=1'] if iris else [])
    return subprocess.run(args,input=s,text=True,capture_output=True,check=True).stdout

def expand_original(name):
    s=original.read(name).decode()
    return re.sub(r'^\s*#include\s+"([^"]+)"\s*$',lambda m:expand_original('shaders/'+m[1].lstrip('/')),s,flags=re.M)

programs=[p for p in validate.S.rglob('*.vsh') if p.parent.name!='lib']
compared=0
for v in programs:
    for path in [v,v.with_suffix('.fsh')]:
        s=validate.expand(path)
        opt=preprocess(s)
        assert not re.search(r'^uniform\s+\w+\s+[^;\n]*,',opt,re.M),path
        if original:
            old=expand_original(str(path.relative_to(validate.ROOT)))
            assert preprocess(s,True)==preprocess(old,True),path
            compared+=1
# Model a line-oriented loader scan: only the first declared name is visible.
scan=lambda s:set(re.findall(r'^uniform\s+\w+\s+(\w+)',s,re.M))
new=scan(preprocess(validate.expand(validate.S/'deferred.fsh')))
assert {'depthtex0','depthtex1','depthtex2'}<=new
if original:
    before=scan(preprocess(expand_original('shaders/deferred.fsh')))
    assert 'depthtex1' not in before

a=np.radians(25);inv=np.eye(4,dtype=np.float32)
inv[1,1]=np.cos(a);inv[1,2]=-np.sin(a);inv[2,1]=np.sin(a);inv[2,2]=np.cos(a)
extra={'gbufferModelViewInverse':inv,'cameraPosition':(200.,70.,300.),'far':64.}
inputs={'colortex0':gl.zero,'depthtex0':gl.ones,'depthtex1':gl.ones,'depthtex2':gl.ones}
base_source=gl.source
report=[]
for style in ['0','1']:
    results=[]
    for iris in [False,True]:
        def loader_source(path,opts):
            s=base_source(path,opts)
            return s.replace('#version 330 compatibility','#version 330 compatibility\n#define IS_IRIS 1',1) if iris else s
        gl.source=loader_source
        p=gl.program('deferred',{'SKY_STYLE':style})
        pic,_=gl.draw(p,inputs,extra,outputs=2)
        blocked,_=gl.draw(p,{**inputs,'depthtex1':gl.zero},extra,outputs=2)
        assert pic[:,:,:3].max()>0.1
        assert blocked[:,:,:3].max()==0
        results.append(pic)
    assert np.array_equal(*results)
    report.append({'style':style,'visible_clouds':True,'foreground_occlusion':True,'iris_optifine_pixels_equal':True})
result={'tested_in_minecraft':False,'iris_stages_identical_to_original':compared,'line_scanner_depth_detection':True,'cloud_tests':report}
(validate.ROOT/'optifine-test-results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
