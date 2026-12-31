"""Synthetic current-depth/stale-copy regression for Nether gaps; not Minecraft."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT
base_source=gl.source
checks=[]
# Half the screen is loaded dark geometry; half is untouched background.
data=np.ones((gl.H,gl.W,4),np.float32)
data[:,:gl.W//2]=0.5
live=gl.texture(data)
for iris in (False,True):
 def source(path,opts):
  s=base_source(path,opts)
  return s.replace('#version 330 compatibility','#version 330 compatibility\n#define IS_IRIS 1',1) if iris else s
 gl.source=source
 for fog in [(0.,0.,0.),(0.2,0.06,0.03),(0.1,0.2,0.25)]:
  for density in ('0.0','1.0'):
   for stage in ('deferred','composite'):
    p=gl.program(stage,{'FOG_DENSITY':density},'world-1')
    # A copied depth texture wrongly says geometry everywhere (previous frame).
    inputs={'colortex0':gl.zero,'depthtex0':live,'depthtex1':gl.zero,'depthtex2':gl.zero}
    pic,_=gl.draw(p,inputs,{'fogColor':fog},outputs=2 if stage=='deferred' else 1)
    assert np.all(pic[:,gl.W//2:,:3]>0),'Unloaded pixels must receive atmosphere'
    assert np.max(pic[:,:gl.W//2,:3])==0,'Loaded black geometry must remain intact'
    # A stale copy wrongly says background everywhere: no foreground overwrite.
    other,_=gl.draw(p,{**inputs,'depthtex1':gl.ones}, {'fogColor':fog},outputs=2 if stage=='deferred' else 1)
    assert np.array_equal(pic,other),'Copied depth must not control gap fill'
    checks.append({'iris':iris,'stage':stage,'fog_color':fog,'fog_density':density,'passed':True})
report={'tested_in_minecraft':False,'checks':checks}
(ROOT/'nether-gap-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print('Passed',len(checks),'Nether gap cases, including stale depth copies and loaded black terrain.')
