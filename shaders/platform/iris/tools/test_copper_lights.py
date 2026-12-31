"""GPU test: copper light injection must not depend on animated atlas/casing colors."""
import runpy,ctypes as C,json
from pathlib import Path
import numpy as np
from validate import ROOT,S
n=runpy.run_path(str(Path(__file__).with_name('test_colored_gi.py')))
report={'tested_in_minecraft':False,'tests':{}}
blank=np.zeros((64,64,64),np.uint32)
# All waxed/oxidized lantern IDs and the standing/wall torch share their respective palette.
properties=(S/'block.properties').read_text()
lanterns=[w+s+'copper_lantern' for w in ['','waxed_'] for s in ['','exposed_','weathered_','oxidized_']]
assert all('minecraft:'+v in properties for v in lanterns)
for id in [12018,12019]:
 words=[]
 for rgb in [(1.,.25,.05),(.02,.03,.01),(.15,.65,.5),(1.,1.,1.),(.55,.28,.12)]:
  n['reset'](blank)
  # Vary the exact texture sampled by the real shadow vertex shader.
  n['active'](0x84C0+8);n['bind'](0x0DE1,n['shadow_ids'][0])
  data=np.ones((4,4,4),np.float32);data[:,:,:3]=rgb
  n['t2'](0x0DE1,0,0x881A,4,4,0,0x1908,0x1406,data.ctypes.data)
  n['use'](n['vp']);n['enable'](0x8C89);n['at4'](n['a'],id,0,0,0)
  n['begin'](0x0007)
  for x,y in [(0,0),(1,0),(1,1),(0,1)]:
   n['at4'](n['m'],(.5-x)*64,(.5-y)*64,32,14 if id==12019 else 15);n['vertex'](x,y,0)
  n['end']();n['disable'](0x8C89);n['barrier'](0xFFFFFFFF)
  n['bind'](0x806F,n['textures'][0]);packed=np.zeros_like(blank)
  n['read'](0x806F,0,0x8D94,0x1405,packed.ctypes.data)
  assert n['err']()==0
  word=int(packed[32,32,32]);assert word>>24==64+id-12000
  words.append(word)
 assert len(set(words))==1,words
 rgb=np.array([(words[0]>>12)&63,(words[0]>>6)&63,words[0]&63])/63
 assert rgb[1]>rgb[2]>rgb[0] and rgb.max()<.65
 report['tests'][str(id)]={'five_texture_inputs_identical':True,'linear_light_rgb':rgb.tolist()}
assert report['tests']['12019']['linear_light_rgb'][1]<report['tests']['12018']['linear_light_rgb'][1]
report['tests']['eight_lantern_variants_mapped']=True
report['tests']['torch_both_placements_mapped']='minecraft:copper_wall_torch' in properties
(ROOT/'copper-light-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
