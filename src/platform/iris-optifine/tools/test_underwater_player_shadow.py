"""Synthetic GPU check of the actual shadow fragment shader; not Minecraft."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT
report={}
for dimension in ['', 'world-1', 'world1']:
    p=gl.program('shadow',{},dimension)
    def draw(water,entity,material=0):
        return gl.draw(p,{'gtexture':gl.ones},{'isEyeInWater':water,'entityId':entity},material=material)[0][:,:,:3]
    terrain=draw(1,0)
    assert terrain.max()>0.9
    assert np.array_equal(terrain,draw(0,0))
    assert np.array_equal(terrain,draw(1,65535))
    assert np.array_equal(terrain,draw(0,11001))
    player=draw(1,11001)
    if dimension:
        assert np.array_equal(terrain,player)
    else:
        assert player.max()==0.0
    assert draw(1,0,10001).max()==0.0
    report[dimension or 'overworld']='PASS: underwater player exclusion, terrain and other entity retention, above-water retention, water exclusion'
(ROOT/'underwater-player-shadow-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
