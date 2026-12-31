"""Actual GLSL synthetic renders: cave pools, waterfalls and local light response."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT
original_uv=gl.UV
light=[0.03125,0.03125]
def uv(unit,u,v):
    if unit==0x84C1: u,v=light
    original_uv(unit,u,v)
gl.UV=uv
inputs={'gtexture':gl.atlas,'shadowtex0':gl.ones,'colortex4':gl.zero,'depthtex1':gl.ones}
report={'tested_in_minecraft':False,'cases':[]}
for quality in ['0','1','2','3']:
    p=gl.program('gbuffers_water',{'REFLECTION_QUALITY':quality})
    for name,normal in [('pool',(0,1,0)),('waterfall',(0,0,1))]:
        def render(block,sky,extra={}):
            light[:]=[block,sky]
            image,_=gl.draw(p,inputs,{"heldBlockLightValue":0,"nightVision":0.0,"eyeBrightnessSmooth":(0,240 if sky>0.5 else 0),**extra},geometry=True,material=10001,normal=normal)
            assert np.isfinite(image).all()
            assert (image[:,:,3]>0).all() and (image[:,:,3]<1).all()
            return image[:,:,:3].mean(axis=(0,1))
        cave=render(0.03125,0.03125)
        outside=render(0.03125,0.96875)
        torch=render(0.96875,0.03125)
        held=render(0.03125,0.03125,{'heldBlockLightValue':15})
        nightvision=render(0.03125,0.03125,{'nightVision':1.0})
        assert 0<float(cave.mean())<0.006,cave
        assert cave.max()/cave.min()<1.4,cave
        assert cave.mean()<outside.mean()*0.1,(cave,outside)
        assert torch[0]>torch[1]>torch[2],torch
        assert torch.mean()>cave.mean()*10
        assert held.mean()>cave.mean()*2
        assert nightvision.mean()>cave.mean()*10
        report['cases'].append({'quality':quality,'surface':name,'cave_rgb':cave.tolist(),'outdoor_mean':float(outside.mean()),'torch_rgb':torch.tolist(),'held_mean':float(held.mean())})
(ROOT/'cave-water-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
