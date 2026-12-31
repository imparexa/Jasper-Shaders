"""Synthetic Mesa fragment regression; does not emulate OptiFine's vertex patcher."""
import sys,json,tempfile,zipfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
c=json.loads((ROOT/'config/optifine.json').read_text())
with tempfile.TemporaryDirectory() as tmp:
 with zipfile.ZipFile(ROOT/'dist'/f"Jasper-Shaders-v{c['version']}-{c['edition']}.zip") as z:z.extractall(tmp)
 sys.path.insert(0,str(ROOT/'shaders/platform/iris-optifine/tools'));sys.path.insert(0,str(Path(tmp)/'tools'))
 import render_smoke as g
 source=g.source
 g.source=lambda p,o:source(p,o).replace('#version 330 compatibility','#version 330 compatibility\n#define MC_RENDER_STAGE_OUTLINE 19',1)
 original_color=g.Color
 g.Color=lambda *args:original_color(0,0,0,0.4)
 results=[]
 for dim in ['', 'world-1','world1']:
  on=g.program('gbuffers_basic',{'RAINBOW_BLOCK_OUTLINE':'1'},dim)
  off=g.program('gbuffers_basic',{'RAINBOW_BLOCK_OUTLINE':'0'},dim)
  options={'renderStage':19,'alphaTestRef':0.5}
  a,_=g.draw(on,{},options,geometry=True)
  b,_=g.draw(off,{},options,geometry=True)
  mask=np.abs(a[:,:,3]-.4)<.005
  assert mask.any(),dim
  assert np.abs(a[mask,:3]-b[mask,:3]).mean()>.005,dim
  other,_=g.draw(on,{},dict(options,renderStage=0),geometry=True)
  assert np.allclose(other,b,atol=.002),dim
  fs=Path(tmp)/'shaders/lib/geometry.fsh';fixed=fs.read_text()
  fs.write_text(fixed.replace('if(base.a<=0.0) discard;','if(base.a<max(alphaTestRef,0.001)) discard;'))
  old=g.program('gbuffers_basic',{'RAINBOW_BLOCK_OUTLINE':'1'},dim)
  broken,_=g.draw(old,{},options,geometry=True)
  assert not (np.abs(broken[:,:,3]-.4)<.005).any(),dim
  fs.write_text(fixed)
  results.append({'dimension':dim or 'overworld','alpha_0_4_survives_cutoff_0_5':True,'rainbow_toggle_changes_color':True,'non_outline_unchanged':True,'previous_discard_reproduced':True})
 report={'minecraft_tested':False,'checks':results}
 (ROOT/'docs/reports/optifine-outline-gpu.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report))
