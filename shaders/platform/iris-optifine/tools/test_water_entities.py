#!/usr/bin/env python3
"""Actual GL blending over a late scene marker absent from the opaque copy."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT
blend=gl.fn('glBlendFuncSeparate',None,gl.ui,gl.ui,gl.ui,gl.ui)
disable=gl.Disable
clear=gl.ClearColor
background=[0.,0.,0.,1.]
def keep_blending(cap):
    if cap==0x0BE2:
        gl.Enable(cap);blend(0x0302,0x0303,1,0x0303)
    else:disable(cap)
gl.Disable=keep_blending
gl.ClearColor=lambda *args:clear(*background)
inputs={'gtexture':gl.atlas,'shadowtex0':gl.ones,'colortex4':gl.sceneTex,'depthtex1':gl.depthTex}
checks=[]
for profile in ['LOW','HIGH','ULTRA']:
    from validate import variants
    p=gl.program('gbuffers_water',variants()[profile])
    for underwater in [0,1]:
        background[:]=[1.,0.,0.,1.]
        red,_=gl.draw(p,inputs,{'isEyeInWater':underwater},geometry=True,material=10001)
        background[:]=[0.,0.,1.,1.]
        blue,_=gl.draw(p,inputs,{'isEyeInWater':underwater},geometry=True,material=10001)
        # Same opaque snapshot, different late scene contents: both must survive.
        redSignal=float((red[:,:,0]-blue[:,:,0]).mean())
        blueSignal=float((blue[:,:,2]-red[:,:,2]).mean())
        assert redSignal>0.1 and blueSignal>0.1,(profile,underwater,redSignal,blueSignal)
        checks.append({'profile':profile,'eye_underwater':bool(underwater),'late_red_visibility':redSignal,'late_blue_visibility':blueSignal})
report={'description':'Synthetic GL framebuffer blending of a late scene marker absent from the snapshot. Not an Iris multiplayer test or a test of every entity draw order.','checks':checks}
(ROOT/'water-entity-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
