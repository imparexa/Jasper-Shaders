"""Compare old and corrected cloud integration near layer boundaries."""
import json
import numpy as np
from PIL import Image
import render_smoke as gl
from validate import ROOT
old_source=gl.source
old_cloud=(ROOT/'tools/fixtures/clouds-before-banding-fix.glsl').read_text()
new_cloud=(ROOT/'shaders/lib/distant_clouds.glsl').read_text()
def baseline(path,options):
 return old_source(path,options).replace(new_cloud,old_cloud)
gl.source=baseline
old=gl.program('deferred',{'AO_SAMPLES':'0','SKY_STYLE':'1','CLOUD_STEPS':'32'})
gl.source=old_source
new=gl.program('deferred',{'AO_SAMPLES':'0','SKY_STYLE':'1','CLOUD_STEPS':'32'})
base=gl.texture(np.full((gl.H,gl.W,4),0.4,np.float32))
inputs={'colortex0':base,'depthtex0':gl.ones,'depthtex1':gl.ones,'depthtex2':gl.ones}
checks=[]
for height in [190.,191.9,192.1,200.,230.,279.9,280.1]:
 images=[];scores=[]
 for p in [old,new]:
  pic,_=gl.draw(p,inputs,{'cameraPosition':(200.,height,300.)},outputs=2)
  assert np.isfinite(pic).all()
  images.append(pic)
  # Coherent changes in row brightness near the horizon expose slicing bands.
  rows=pic[gl.H//2-16:gl.H//2+16,:,:3].mean(axis=(1,2))
  scores.append(float(np.abs(np.diff(rows,n=2)).mean()))
 checks.append({'height':height,'before_row_curvature':scores[0],'after_row_curvature':scores[1]})
 if height==200.:
  rgb=np.concatenate([x[:,:,:3] for x in images],axis=1)
  rgb=(rgb*(2.51*rgb+0.03))/(rgb*(2.43*rgb+0.59)+0.14)
  Image.fromarray((np.clip(rgb,0,1)**(1/2.2)*255).astype('uint8')[::-1]).save(ROOT/'test-evidence/cloud-banding-before-after.png')
assert sum(c['after_row_curvature'] for c in checks)<sum(c['before_row_curvature'] for c in checks)
(ROOT/'cloud-banding-test-results.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(checks,indent=2))
