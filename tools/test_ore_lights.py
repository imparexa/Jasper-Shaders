"""Exercise actual ore voxel writes and propagation on Mesa; not Minecraft."""
import ctypes as C,json,sys,tempfile,zipfile,runpy
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];cfg=json.loads((ROOT/'config/iris.json').read_text())
with tempfile.TemporaryDirectory() as tmp:
 with zipfile.ZipFile(ROOT/'dist'/f"Jasper-Shaders-v{cfg['version']}-Iris.zip") as z:z.extractall(tmp)
 sys.path.insert(0,str(Path(tmp)/'tools'))
 import render_smoke as g
 from validate import S
 tex3=g.fn('glTexImage3D',None,g.ui,g.i,g.i,g.i,g.i,g.i,g.i,g.ui,g.ui,g.ptr)
 image=g.fn('glBindImageTexture',None,g.ui,g.ui,g.i,C.c_ubyte,g.i,g.ui,g.ui)
 barrier=g.fn('glMemoryBarrier',None,g.ui);read=g.fn('glGetTexImage',None,g.ui,g.i,g.ui,g.ui,g.ptr)
 t=g.ui();g.GenTex(1,C.byref(t));fb=g.ui();g.GenFBO(1,C.byref(fb));g.BindFBO(0x8D40,fb.value);g.Attach(0x8D40,0x8CE0,0x0DE1,g.zero,0)
 def write(p,id,level=0):
  v=np.zeros((64,64,64),np.uint32);g.Active(0x84C0+12);g.BindTex(0x806F,t.value)
  tex3(0x806F,0,0x8236,64,64,64,0,0x8D94,0x1405,v.ctypes.data);image(0,t.value,0,1,0,0x88BA,0x8236)
  g.setup(p,{'gtexture':g.ones},{'renderStage':8,'voxelMaterial':0,'cameraPosition':(0.,0.,0.),'shadowModelViewInverse':g.I})
  for mode in [0x1700,0x1701]:g.MatrixMode(mode);g.Load(g.I.ctypes.data_as(C.POINTER(g.f)))
  for name,values in [('mc_Entity',(id,0,0,0)),('at_midBlock',(0,0,0,level)),('mc_midTexCoord',(.5,.5,0,0))]:
   loc=g.AttribLoc(p,name.encode())
   if loc>=0:g.Attrib(loc,*values)
  g.Color(1,1,1,1);g.Enable(0x8C89);g.Begin(0);g.Vertex(0,0,0);g.End();g.Disable(0x8C89);barrier(0xFFFFFFFF)
  g.Active(0x84C0+12);g.BindTex(0x806F,t.value);read(0x806F,0,0x8D94,0x1405,v.ctypes.data);assert g.GetError()==0
  return int(v[32,32,32])
 p=g.program('shadow',{'COLORED_LIGHT_CHUNKS':'2'})
 words={id:write(p,id,9 if id==12020 else 0) for id in list(range(12300,12309))+[12020,12000]}
 assert words[12300]>>24==1,'Coal must not emit'
 for id in range(12301,12309):assert words[id]>>24==96 and (words[id]>>20)&15==8,id
 assert words[12020]==words[12307],'Redstone states differ'
 assert write(p,12000,15)>>24==64,'Torch changed'
 for opts in [{'ORE_COLORED_LIGHT_STRENGTH':'0.0'},{'ORE_GLOW_STRENGTH':'0.0'},{'COLORED_LIGHTING':'0'}]:
  off=g.program('shadow',{'COLORED_LIGHT_CHUNKS':'2',**opts});assert write(off,12305)>>24==1,opts
 print('Ore voxel writes, coal exclusion, redstone states, off settings: PASS',flush=True)
 # Run existing compute transport regressions, then extend with actual ore words.
 n=runpy.run_path(str(Path(tmp)/'tools/test_colored_gi.py'))
 env=n['run'].__globals__;env['ps']=[n['program'](S/'world-1'/('shadowcomp'+(str(j) if j else '')+'.csh')) for j in range(4)]
 probes={}
 for id in range(12301,12309):
  vox=np.zeros((64,64,64),np.uint32);vox[32,32,32]=words[id];n['reset'](vox);a=n['run'](20)
  src=a[32,32,32,:3];near=a[32,32,33,:3];far=a[32,32,36,:3]
  assert 0.055<src.max()<.07,(id,src)
  assert 0<far.max()<near.max()<src.max(),(id,src,near,far)
  rgb=np.array([(words[id]>>12)&63,(words[id]>>6)&63,words[id]&63])/63
  assert np.argmax(src)==np.argmax(rgb),(id,src)
  probes[str(id)]={'source':src.tolist(),'one_block':near.tolist(),'four_blocks':far.tolist()}
 # Incoming bright white light may not cross an ore voxel or boost its source.
 vox=np.zeros((64,64,64),np.uint32);vox[:,:,32]=n['word'](1);vox[32,32,32]=words[12305];vox[32,32,30]=n['word'](64,level=15)
 n['reset'](vox);a=n['run'](24);with_torch=a[32,32,33,:3].copy()
 vox[32,32,30]=0;n['reset'](vox);a=n['run'](24)
 assert np.max(abs(with_torch-a[32,32,33,:3]))<.0001,'Ore transmits unrelated light'
 # Coal and ore removal produce no source / no persistent ghost light.
 vox=np.zeros((64,64,64),np.uint32);vox[32,32,32]=words[12300];n['reset'](vox);a=n['run'](20);assert a[:,:,:,:3].max()==0
 vox[32,32,32]=words[12305];n['reset'](vox);n['run'](20);n['upload'](0,np.zeros_like(vox));a=n['run'](40);assert a[:,:,:,:3].max()<.002
 report={'minecraft_tested':False,'actual_voxel_writer_tested':True,'coal_excluded':True,'redstone_states_identical':True,'disable_controls_pass':True,'ore_blocks_transmission':True,'removal_clears_light':True,'probes':probes}
 (ROOT/'docs/reports/ORE-LIGHT-GPU.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
