"""Synthetic sky renders and depth/range regressions for both cloud modes."""
import json
import numpy as np
from PIL import Image
import render_smoke as gl
from validate import ROOT
# Tilt camera up 25 degrees to include cloud layer and horizon.
a=np.radians(25); inv=np.eye(4,dtype=np.float32)
inv[1,1]=np.cos(a);inv[1,2]=-np.sin(a);inv[2,1]=np.sin(a);inv[2,2]=np.cos(a)
inputs={'colortex0':gl.zero,'depthtex0':gl.ones,'depthtex1':gl.ones,'depthtex2':gl.ones}
report=[]
for style in ['0','1']:
 for steps in ['16','32','48']:
  p=gl.program('deferred',{'AO_SAMPLES':'0','SKY_STYLE':style,'CLOUD_STEPS':steps})
  extra={'gbufferModelViewInverse':inv,'cameraPosition':(200.,70.,300.),'far':64.}
  pic,_=gl.draw(p,inputs,extra,outputs=2)
  assert np.isfinite(pic).all() and pic[:,:,:3].max()>0.1
  farpic,_=gl.draw(p,inputs,{**extra,'far':256.},outputs=2)
  assert np.allclose(pic,farpic,atol=1e-6)
  blocked,_=gl.draw(p,{**inputs,'depthtex1':gl.zero},extra,outputs=2)
  assert blocked[:,:,:3].max()==0
  night,_=gl.draw(p,inputs,{**extra,'sunPosition':(30.,-80.,35.),'shadowLightPosition':(-30.,80.,-35.)},outputs=2)
  assert night[:,:,:3].mean()<pic[:,:,:3].mean()
  for y in [230.,320.]:
   inside,_=gl.draw(p,inputs,{**extra,'cameraPosition':(200.,y,300.)},outputs=2)
   assert np.isfinite(inside).all()
  report.append({'style':style,'steps':steps,'cloud_mean':float(pic[:,:,:3].mean()),'terrain_occlusion':True,'far_independent':True,'night_and_altitudes':True})
  if steps=='32':
   rgb=pic[:,:,:3];rgb=(rgb*(2.51*rgb+0.03))/(rgb*(2.43*rgb+0.59)+0.14)
   Image.fromarray((np.clip(rgb,0,1)**(1/2.2)*255).astype('uint8')[::-1]).save(ROOT/'test-evidence'/('cloud-style-'+style+'.png'))
(ROOT/'cloud-style-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
