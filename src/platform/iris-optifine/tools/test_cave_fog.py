"""Outdoor fog must remain visible from enclosed cameras (updated regression)."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT
p=gl.program('gbuffers_terrain',{})
inputs={'gtexture':gl.atlas,'shadowtex0':gl.ones}
for sun in [(0.,80.,20.),(0.,-80.,20.)]:
    a=gl.draw(p,inputs,{'sunPosition':sun,'eyeBrightnessSmooth':(0,0)},geometry=True)[0]
    b=gl.draw(p,inputs,{'sunPosition':sun,'eyeBrightnessSmooth':(0,240)},geometry=True)[0]
    assert np.array_equal(a,b)
report={'tested_in_minecraft':False,'air_fog_and_terrain_independent_of_camera_light':True,'supersedes':'camera-driven cave fog suppression'}
(ROOT/'cave-fog-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
