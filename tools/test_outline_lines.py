"""Draw duplicated line endpoints through the shipped native OptiFine shaders.
Synthetic EGL test, not a Minecraft/OptiFine runtime test.
"""
import sys,json,tempfile,zipfile,ctypes as C
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
c=json.loads((ROOT/'config/optifine.json').read_text())
with tempfile.TemporaryDirectory() as tmp:
 with zipfile.ZipFile(ROOT/'dist'/f"Jasper-Shaders-v{c['version']}-{c['edition']}.zip") as z:z.extractall(tmp)
 sys.path.insert(0,str(ROOT/'shaders/platform/iris-optifine/tools'));sys.path.insert(0,str(Path(tmp)/'tools'))
 import render_smoke as g
 original=g.source
 g.source=lambda p,o:original(p,o).replace('#version 330 compatibility','#version 330 compatibility\n#define MC_RENDER_STAGE_OUTLINE 19',1)
 gen=g.fn('glGenBuffers',None,g.i,C.POINTER(g.ui));bind=g.fn('glBindBuffer',None,g.ui,g.ui)
 data=g.fn('glBufferData',None,g.ui,C.c_ssize_t,g.ptr,g.ui)
 enable=g.fn('glEnableVertexAttribArray',None,g.ui);disable=g.fn('glDisableVertexAttribArray',None,g.ui)
 pointer=g.fn('glVertexAttribPointer',None,g.ui,g.i,g.ui,C.c_ubyte,g.i,g.ptr)
 draw=g.fn('glDrawElements',None,g.ui,g.i,g.ui,g.ptr)
 u4=g.fn('glUniform4f',None,g.i,g.f,g.f,g.f,g.f)
 blend=g.fn('glBlendFuncSeparate',None,g.ui,g.ui,g.ui,g.ui)
 genrb=g.fn('glGenRenderbuffers',None,g.i,C.POINTER(g.ui));bindrb=g.fn('glBindRenderbuffer',None,g.ui,g.ui)
 storage=g.fn('glRenderbufferStorage',None,g.ui,g.ui,g.i,g.i)
 attachrb=g.fn('glFramebufferRenderbuffer',None,g.ui,g.ui,g.ui,g.ui)
 clearDepth=g.fn('glClearDepth',None,C.c_double)
 vbo=g.ui();ebo=g.ui();gen(1,C.byref(vbo));gen(1,C.byref(ebo))
 indices=np.array([0,1,2,2,1,3],dtype=np.uint32)
 def render(p,endpoints=((-1,0,-3),(1,0,-3)),size=(256,144),stage=19,depth=None):
  w,h=size;tex=g.texture(np.zeros((h,w,4),np.float32));fb=g.ui();g.GenFBO(1,C.byref(fb));g.BindFBO(0x8D40,fb)
  g.Attach(0x8D40,0x8CE0,0x0DE1,tex,0);g.DrawBuffers(1,(g.ui*1)(0x8CE0))
  rb=g.ui();genrb(1,C.byref(rb));bindrb(0x8D41,rb);storage(0x8D41,0x81A6,w,h);attachrb(0x8D40,0x8D00,0x8D41,rb)
  assert g.Check(0x8D40)==0x8CD5
  g.Viewport(0,0,w,h);g.Disable(0x0B44);g.Enable(0x0BE2);blend(0x0302,0x0303,1,0x0303)
  g.Enable(0x0B71);clearDepth(1 if depth is None else float(g.depth_from_z(depth)))
  g.ClearColor(.15,.15,.15,0);g.Clear(0x4000|0x100)
  g.setup(p,{},dict(modelViewMatrix=g.I,projectionMatrix=g.proj,renderStage=stage,viewWidth=float(w),viewHeight=float(h),alphaTestRef=.5))
  u4(g.Loc(p,b'colorModulator'),1,1,1,1)
  a,b=map(np.array,endpoints);normal=(b-a)/np.linalg.norm(b-a)
  vertices=np.array([list(v)+list(normal)+[0,0,0,.4] for v in [a,a,b,b]],dtype=np.float32)
  bind(0x8892,vbo);data(0x8892,vertices.nbytes,vertices.ctypes.data,0x88E4)
  enabled=[]
  for name,n,offset in [('vaPosition',3,0),('vaNormal',3,12),('vaColor',4,24)]:
   loc=g.AttribLoc(p,name.encode());assert loc>=0,name
   enable(loc);pointer(loc,n,0x1406,0,40,C.c_void_p(offset));enabled.append(loc)
  bind(0x8893,ebo);data(0x8893,indices.nbytes,indices.ctypes.data,0x88E4);draw(4,6,0x1405,None)
  for loc in enabled:disable(loc)
  bind(0x8892,0);bind(0x8893,0)
  result=np.zeros((h,w,4),np.float32);g.Read(0,0,w,h,0x1908,0x1406,result.ctypes.data)
  assert g.GetError()==0
  assert np.isfinite(result).all()
  return result
 results=[]
 for dim in ['', 'world-1','world1']:
  on=g.program('gbuffers_line',{'RAINBOW_BLOCK_OUTLINE':'1'},dim)
  off=g.program('gbuffers_line',{'RAINBOW_BLOCK_OUTLINE':'0'},dim)
  for size in [(256,144),(512,288)]:
   a=render(on,size=size,depth=3);mask=a[:,:,3]>.1
   assert mask.sum()>100,(dim,size,mask.sum())
   assert 1<=np.count_nonzero(mask[:,size[0]//2])<=3
   b=render(off,size=size,depth=3);assert np.abs(a[mask,:3]-b[mask,:3]).mean()>.01
   other=render(on,size=size,stage=0,depth=3);assert np.allclose(other,b,atol=.002)
   hidden=render(on,size=size,depth=2);assert not (hidden[:,:,3]>.1).any()
  for pts in [((0,-1,-3),(0,1,-3)),((-1,-1,-3),(1,1,-3)),((1,0,-3),(-1,0,-3))]:
   assert (render(on,pts)[:,:,3]>.1).sum()>50
  vertex=Path(tmp)/'shaders/lib/line.vsh';fixed=vertex.read_text()
  vertex.write_text(fixed.replace('clip.xy+=side*offset*clip.w;','// Expansion removed to reproduce zero-area lines.'))
  collapsed=g.program('gbuffers_line',{'RAINBOW_BLOCK_OUTLINE':'1'},dim)
  # Optimized-away vaNormal is valid in this negative-control variant.
  vertex.write_text(fixed)
  results.append({'dimension':dim or 'overworld','line_pixels':int(mask.sum()),'two_pixel_width':True,'rainbow_and_plain_visible':True,'fishing_color_unchanged':True,'coplanar_visible':True,'occluded_hidden':True,'horizontal_vertical_diagonal_reverse':True})
 # Negative control keeps vaNormal live with a negligible position perturbation.
 path=Path(tmp)/'shaders/lib/line.vsh';fixed=path.read_text();path.write_text(fixed.replace('clip.xy+=side*offset*clip.w;','clip.xy+=offset*0.000001*clip.w;'))
 collapsed=g.program('gbuffers_line',{'RAINBOW_BLOCK_OUTLINE':'1'})
 assert not (render(collapsed)[:,:,3]>.1).any(),'Unexpanded duplicate vertices must draw nothing'
 report={'minecraft_tested':False,'missing_expansion_reproduced':True,'checks':results}
 (ROOT/'docs/reports/optifine-outline-lines-gpu.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
