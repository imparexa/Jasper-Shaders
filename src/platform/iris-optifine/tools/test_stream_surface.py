"""Synthetic GPU checks for non-mirrored falling-water faces."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT
report=[]
for quality in ['0','1','3']:
 p=gl.program('gbuffers_water',{'REFLECTION_QUALITY':quality})
 for wet in [0,1]:
  inputs={'gtexture':gl.atlas,'shadowtex0':gl.ones,'colortex4':gl.zero,'depthtex1':gl.ones}
  a,_=gl.draw(p,inputs,{'isEyeInWater':wet},geometry=True,material=10001)
  inputs['colortex4']=gl.ones
  b,_=gl.draw(p,inputs,{'isEyeInWater':wet},geometry=True,material=10001)
  assert np.isfinite(a).all()
  assert np.allclose(a,b,atol=1e-6), 'Vertical stream reflected scene snapshot'
  assert float(a[:,:,3].min())>=0.20
  report.append({'reflection_quality':quality,'underwater':bool(wet),'snapshot_independent':True,'minimum_opacity':float(a[:,:,3].min())})
(ROOT/'stream-surface-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
