"""Synthetic GPU test of real shadow fragments, not Minecraft. Pass platform name."""
import ctypes as C,json,sys,tempfile,zipfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];platform=sys.argv[1]
c=json.loads((ROOT/'config'/f'{platform}.json').read_text())
with tempfile.TemporaryDirectory() as tmp:
 with zipfile.ZipFile(ROOT/'dist'/f"Jasper-Shaders-v{c['version']}-{c['edition']}.zip") as z:z.extractall(tmp)
 sys.path.insert(0,str(ROOT/'shaders/platform/iris-optifine/tools'))
 sys.path.insert(0,str(Path(tmp)/'tools'))
 import render_smoke as g
 import validate as v
 vs='''#version 330 compatibility
uniform float testAO; uniform int testMaterial;
out vec2 texcoord; out vec4 tint; flat out int material;
void main(){gl_Position=gl_Vertex;texcoord=gl_MultiTexCoord0.xy;tint=vec4(1,1,1,testAO);material=testMaterial;}
'''
 get=g.fn('glGetShaderiv',None,g.ui,g.ui,C.POINTER(g.i));log=g.fn('glGetShaderInfoLog',None,g.ui,g.i,C.POINTER(g.i),C.c_char_p)
 def program(fs):
  p=g.cp()
  for txt,kind in [(vs,0x8B31),(fs,0x8B30)]:
   sh=g.cs(kind);data=C.c_char_p(txt.encode());g.ss(sh,1,C.byref(data),None);g.cc(sh);ok=g.i();get(sh,0x8B81,C.byref(ok))
   if not ok.value:
    b=C.create_string_buffer(65536);log(sh,len(b),None,b);raise AssertionError(b.value.decode())
   g.as_(p,sh)
  g.ll(p);ok=g.i();g.gp(p,0x8B82,C.byref(ok));assert ok.value
  return p
 clear=g.ClearColor;g.ClearColor=lambda *a:clear(.3,.4,.5,0.)
 y,x=np.mgrid[:16,:16]
 plant=((abs(x-8)<=1)&(y<14))|((abs(y-(x//2+4))<=1)&(x<9))|((abs(y-(-x//2+14))<=1)&(x>=8))
 lily=((x-8)**2+(y-8)**2<49)&~((x>8)&(abs(y-8)<2))
 masks={'plant':plant,'lily':lily,'opaque':np.ones((16,16),bool)};textures={}
 for name,mask in masks.items():
  a=np.ones((16,16,4),np.float32);a[:,:,3]=mask;textures[name]=g.texture(a)
  g.TexParam(0x0DE1,0x2801,0x2600);g.TexParam(0x0DE1,0x2800,0x2600)
 def draw(p,tex,stage,ao=1.,material=0,water=0,entity=0):
  a,_=g.draw(p,{'gtexture':textures[tex]},{'renderStage':stage,'testAO':ao,'testMaterial':material,'isEyeInWater':water,'entityId':entity},size=(16,16))
  return a[:,:,3]>.5
 results=[]
 for dim in ['', 'world-1','world1']:
  fs=v.source(v.S/dim/'shadow.fsh',{})
  if platform=='optifine':fs=fs.replace('#version 330 compatibility','#version 330 compatibility\n#define MC_RENDER_STAGE_TERRAIN_SOLID 8\n#define MC_RENDER_STAGE_TERRAIN_CUTOUT_MIPPED 9\n#define MC_RENDER_STAGE_TERRAIN_CUTOUT 10\n#define MC_RENDER_STAGE_TERRAIN_TRANSLUCENT 12',1)
  p=program(fs)
  for stage in [8,9,10,12]:
   for ao in [0.,.2,1.]:
    for name,mask in masks.items():assert np.array_equal(draw(p,name,stage,ao),mask),(dim,stage,ao,name)
  assert not draw(p,'opaque',16,.2).any()
  assert draw(p,'opaque',16).all()
  assert not draw(p,'opaque',8,material=10001).any()
  assert draw(p,'opaque',8,water=1,entity=11001).any()==bool(dim)
  if platform!='optifine':
   old=program(fs.replace('if(opacity<0.5) discard;','if(!solidTerrain && opacity<0.5) discard;'))
   assert draw(old,'plant',8).all(),'Old rectangle not reproduced'
   assert draw(p,'plant',8,material=12101).all(),'Glass regression'
  results.append({'dimension':dim or 'overworld','plant_lily_opaque_masks_exact':True,'ao_entity_water_player_checks':True})
 report={'platform':platform,'minecraft_tested':False,'checks':results,'old_solid_stage_rectangle_reproduced':platform!='optifine'}
 (ROOT/'docs/reports'/f'{platform}-plant-shadows.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
