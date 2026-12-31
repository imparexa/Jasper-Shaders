"""GPU regression: actual shadow-vertex writes under face-boundary roundoff."""
import ctypes as C,json
import numpy as np
import render_smoke as g
from validate import ROOT,S
opts={'COLORED_LIGHT_CHUNKS':'8'}
new=g.program('shadow',opts)
writer=S/'lib/voxel_write.glsl';current=writer.read_text()
try:
 writer.write_text((ROOT/'tools/fixtures/voxel-write-before-portal-stability.glsl').read_text())
 old=g.program('shadow',opts)
finally:writer.write_text(current)
tex3=g.fn('glTexImage3D',None,g.ui,g.i,g.i,g.i,g.i,g.i,g.i,g.ui,g.ui,g.ptr)
bindImage=g.fn('glBindImageTexture',None,g.ui,g.ui,g.i,C.c_ubyte,g.i,g.ui,g.ui)
barrier=g.fn('glMemoryBarrier',None,g.ui)
read=g.fn('glGetTexImage',None,g.ui,g.i,g.ui,g.ui,g.ptr)
t=g.ui();g.GenTex(1,C.byref(t))
fbo=g.ui();g.GenFBO(1,C.byref(fbo));g.BindFBO(0x8D40,fbo.value)
g.Attach(0x8D40,0x8CE0,0x0DE1,g.zero,0)
portal=[[(0,.75,0),(1,.75,0),(1,.75,1),(0,.75,1)]]
gateway=[[(0,0,0),(1,0,0),(1,1,0),(0,1,0)],[(0,0,1),(1,0,1),(1,1,1),(0,1,1)],[(0,0,0),(0,0,1),(0,1,1),(0,1,0)],[(1,0,0),(1,0,1),(1,1,1),(1,1,0)],[(0,0,0),(1,0,0),(1,0,1),(0,0,1)],[(0,1,0),(1,1,0),(1,1,1),(0,1,1)]]
def render(p,mesh,jitter,cam,normal=(0,0,0),id=None,stage=13):
 v=np.zeros((192,64,64),np.uint32)
 g.Active(0x84C0+12);g.BindTex(0x806F,t.value)
 tex3(0x806F,0,0x8236,64,64,192,0,0x8D94,0x1405,v.ctypes.data)
 bindImage(0,t.value,0,1,0,0x88BA,0x8236)
 g.Use(p)
 g.uniform(p,'voxelMaterial',0);g.uniform(p,'renderStage',stage);g.uniform(p,'blockEntityId',(12021 if p==new else 12013) if id is None else id)
 g.uniform(p,'cameraPosition',tuple(cam));g.uniform(p,'shadowModelViewInverse',g.I)
 g.MatrixMode(0x1700);g.Load(g.I.ctypes.data_as(C.POINTER(g.f)))
 g.MatrixMode(0x1701);g.Load(g.I.ctypes.data_as(C.POINTER(g.f)))
 for name,values in [('mc_Entity',(0,0,0,0)),('at_midBlock',(0,0,0,0)),('mc_midTexCoord',(.5,.5,0,0))]:
  loc=g.AttribLoc(p,name.encode())
  if loc>=0:g.Attrib(loc,*values)
 g.Normal(*normal);g.Enable(0x8C89)
 for face in mesh:
  g.Begin(0x0007)
  for vertex in face:g.Vertex(*(np.array(vertex)-np.array(cam)+jitter))
  g.End()
 g.Disable(0x8C89);barrier(0xFFFFFFFF)
 g.BindTex(0x806F,t.value);read(0x806F,0,0x8D94,0x1405,v.ctypes.data)
 assert g.GetError()==0
 return v
report={'tested_in_minecraft':False,'tests':{}}
for name,mesh in [('end_portal_and_exit_portal',portal),('end_gateway',gateway)]:
 frames=[];oldframes=[]
 for j in range(12):
  cam=(.25+j*.000017,.6+j*.000013,-.4+j*.000019)
  jitter=(1 if j%2 else -1)*0.00002
  frames.append(render(new,mesh,jitter,cam,normal=(0,0,0) if j%2 else (0,1,0)))
  oldframes.append(render(old,mesh,jitter,cam))
 assert all(np.array_equal(frames[0],v) for v in frames[1:]),name
 assert any(not np.array_equal(oldframes[0],v) for v in oldframes[1:]),'Fixture must reproduce old flicker'
 sources=frames[0][frames[0]>0]
 assert np.all(sources>>24==85) and np.all((sources>>20)&15==15)
 # The established cyan palette is retained, not disabled or sampled from animation.
 assert np.all((sources&63)==round(.8*63))
 report['tests'][name]={'old_boundary_flicker_reproduced':True,'new_frames_identical':True,'source_count_by_cascade':[int(np.count_nonzero(frames[0][c*64:(c+1)*64])) for c in range(3)]}
# Existing sculk and other block entity emitters retain the same behavior.
for id in [12004,12013,12014,12017]:
 a=render(old,portal,0.,(.25,.6,-.4),normal=(0,1,0),id=id)
 b=render(new,portal,0.,(.25,.6,-.4),normal=(0,1,0),id=id)
 assert np.array_equal(a,b),id
report['other_emitter_voxels_unchanged']=True
(ROOT/'portal-stability-test-results.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
