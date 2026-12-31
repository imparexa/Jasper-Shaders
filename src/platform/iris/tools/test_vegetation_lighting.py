"""Actual vertex voxel writes and compute propagation for non-emissive plants."""
import runpy,json,re
from pathlib import Path
import numpy as np
from validate import ROOT,S
n=runpy.run_path(str(Path(__file__).with_name('test_colored_gi.py')))
mapping={}
for ident,blocks in re.findall(r'^block\.(\d+)\s*=\s*(.*)$',(S/'block.properties').read_text(),re.M):
 for b in blocks.split():mapping[b]=int(ident)
def voxelize(name,level=0):
 n['reset'](np.zeros_like(n['v']));n['use'](n['vp'])
 n['u1i'](n['loc'](n['vp'],b'renderStage'),9)
 n['fn']('glMultiTexCoord2f',None,n['u'],n['f'],n['f'])(0x84C1,.03125,.96875)
 n['at4'](n['a'],mapping.get('minecraft:'+name,0),0,0,0)
 n['enable'](0x8C89);n['begin'](0x0007)
 for x,y in [(0,0),(1,0),(1,1),(0,1)]:
  n['at4'](n['m'],(.5-x)*64,(.5-y)*64,32,level);n['vertex'](x,y,0)
 n['end']();n['disable'](0x8C89);n['barrier'](0xFFFFFFFF)
 n['bind'](0x806F,n['textures'][0]);v=np.zeros_like(n['v'])
 n['read'](0x806F,0,0x8D94,0x1405,v.ctypes.data)
 assert n['err']()==0
 return v
report={'tested_in_minecraft':False,'plants':{}}
for name in ['pink_petals','wildflowers','dead_bush','poppy','oak_leaves','cherry_leaves','pale_oak_leaves']:
 v=voxelize(name)
 oldKind=int(v[32,32,32]>>24)
 peaks=[]
 for frame in range(8):
  for j in range(2):
   n['active'](0x84C0+8+j);n['bind'](0x0DE1,n['shadow_ids'][j])
   pixels=np.full((4,4,4),float(frame%2),np.float32)
   n['t2'](0x0DE1,0,0x881A,4,4,0,0x1908,0x1406,pixels.ctypes.data)
  n['run'](4)
  peaks.append(float(n['result'](3)[:,:,:,:3].max()))
 assert max(peaks)==0.,(name,oldKind,peaks)
 assert n['result'](1)[:,:,:,:3].max()==0.
 if name.endswith('leaves'):
  assert oldKind==1 and (v[32,32,32]&(1<<18))!=0
 else:assert not v.any()
 report['plants'][name]={'max_false_bounce':max(peaks),'retains_leaf_occlusion':name.endswith('leaves')}
# A truly emissive plant remains a light source; do not replace emission with a whitelist.
v=voxelize('wildflowers',10)
assert int(v[32,32,32]>>24)==95
assert int((v[32,32,32]>>20)&15)==10
# Real lamp identity/emission remain intact.
v=voxelize('soul_torch',14)
assert int(v[32,32,32]>>24)==65
assert int((v[32,32,32]>>20)&15)==14
report['actual_emission_preserved']=True
(ROOT/'vegetation-lighting-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
