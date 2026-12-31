"""Synthetic multi-frame TAA history tests; not an Iris/Minecraft runtime test."""
import json
import numpy as np
import render_smoke as g
from validate import ROOT
def taa_pass(dim=''):
    folder=ROOT/'shaders'/dim
    return next(f.stem for f in folder.glob('composite*.fsh') if '/lib/taa.fsh' in f.read_text())

h,w=g.H,g.W
base=np.ones((h,w,4),np.float32);base[:,:,:3]=.2
base[:,w//2:,:3]=.8
p=g.proj@np.array([0,0,-5,1]);d=np.ones_like(base)*(p[2]/p[3]*.5+.5)
zero=g.texture(np.zeros_like(base))
inputs={'colortex0':g.texture(base),'colortex5':zero,'colortex6':zero,'depthtex0':g.texture(d),'depthtex1':g.texture(d),'depthtex2':g.texture(d)}
checks=[]
for dim in ['', 'world-1','world1']:
 prog=g.program(taa_pass(dim),{},dim)
 pic,tex=g.draw(prog,inputs,{'frameCounter':1},outputs=3)
 assert np.isfinite(pic).all()
 g.ReadBuffer(0x8CE2); a=np.zeros_like(base); g.Read(0,0,w,h,0x1908,0x1406,a.ctypes.data)
 # Store a valid previous frame with a different edge colour.
 previous=base.copy();previous[:,w//2-1:w//2+1,:3]=.45
 info=np.ones_like(base);info[:,:,0]=a[h//2,w//2,0];info[:,:,1]=2;info[:,:,2]=w;info[:,:,3]=h
 active={**inputs,'colortex5':g.texture(previous),'colortex6':g.texture(info)}
 blended,_=g.draw(prog,active,{'frameCounter':2},outputs=3)
 reference,_=g.draw(prog,inputs,{"frameCounter":2},outputs=3)
 assert np.max(abs(blended[:,:,:3]-reference[:,:,:3]))>.01
 for label,extra,meta in [('stale frame',{'frameCounter':7},info),('teleport',{'frameCounter':2,'cameraPosition':(30.,70.,0.)},info),('water transition',{'frameCounter':2,'isEyeInWater':1},info),('resize',{'frameCounter':2},info.copy()),('disocclusion',{'frameCounter':2},info.copy())]:
  if label=='resize':meta[:,:,2]=w-1
  if label=='disocclusion':meta[:,:,0]=2
  out,_=g.draw(prog,{**active,'colortex6':g.texture(meta)},extra,outputs=3)
  reference,_=g.draw(prog,inputs,extra,outputs=3)
  assert np.max(abs(out[:,:,:3]-reference[:,:,:3]))<.001,label
  checks.append(dim+': '+label)
 off,_=g.draw(g.program(taa_pass(dim),{'TAA':'0'},dim),active,{'frameCounter':2},outputs=3)
 assert np.max(abs(off[:,:,:3]-base[:,:,:3]))<.001
 # Removed objects cannot leave a silhouette on a now-uniform surface.
 plain=base.copy();plain[:,:,:3]=.2
 out,_=g.draw(prog,{**active,'colortex0':g.texture(plain)},{'frameCounter':2},outputs=3)
 assert np.max(abs(out[:,:,:3]-.2))<.001
 checks.extend([dim+': history contributes',dim+': off bypass',dim+': neighbourhood rejects silhouette'])
# Real feedback across 24 frames with noisy edge coverage: temporal variance should fall.
prog=g.program(taa_pass(),{})
seq=np.array([[.5,1/3],[.25,2/3],[.75,1/9],[.125,4/9],[.625,7/9],[.375,2/9],[.875,5/9],[.0625,8/9]])-[.4453125,.5]
raw=[];filtered=[];prev=zero;meta=zero
for frame in range(1,25):
 scene=base.copy();scene[:,w//2,:3]=.2+.6*(.5-seq[frame&7,0])
 pic,tex=g.draw(prog,{**inputs,'colortex0':g.texture(scene),'colortex5':prev,'colortex6':meta},{'frameCounter':frame},outputs=3)
 prev,meta=tex[1:]
 raw.append(float(scene[h//2,w//2,0]));filtered.append(float(pic[h//2,w//2,0]))
assert np.std(filtered[8:])<np.std(raw[8:]),(raw,filtered)
report={'checks':checks,'raw_edge_std':float(np.std(raw[8:])),'taa_edge_std':float(np.std(filtered[8:])),'minecraft_tested':False}
(ROOT/'taa-test-results.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
