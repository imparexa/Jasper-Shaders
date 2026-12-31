"""Mesa regression for the fixed TAA-off grid and eight-phase supersampling."""
import json
import numpy as np
import render_smoke as g
from validate import ROOT
def taa_pass(dim=''):
    folder=ROOT/'shaders'/dim
    return next(f.stem for f in folder.glob('composite*.fsh') if '/lib/taa.fsh' in f.read_text())

h,w=g.H,g.W
results=[]
geo={'gtexture':g.atlas,'shadowtex0':g.ones,'colortex4':g.sceneTex,'depthtex1':g.depthTex}
for dim in ['', 'world-1', 'world1']:
 for name in ['gbuffers_terrain','gbuffers_entities','gbuffers_hand','gbuffers_water','gbuffers_skybasic','gbuffers_skytextured']:
  p=g.program(name,{'TAA':'0'},dim)
  images=[]
  for frame in range(1,9):
   pic,_=g.draw(p,geo,{'frameCounter':frame,'renderStage':0},geometry=True,material=10001 if name=='gbuffers_water' else 0)
   images.append(pic)
  error=float(np.max(np.abs(np.array(images)-images[0])))
  assert error==0.0,(dim,name,error)
  results.append({'dimension':dim or 'overworld','program':name,'frame_variation':error})
# Coverage reference for a diagonal silhouette, independent of AA implementation.
y,x=np.mgrid[:h,:w]
threshold=x*.47+10.27
scene=np.ones((h,w,4),np.float32);scene[:,:,:3]=np.where(y>threshold,.8,.1)[:,:,None]
coverage=np.zeros((h,w),np.float64)
for sy in (np.arange(16)+.5)/16-.5:
 for sx in (np.arange(16)+.5)/16-.5:coverage+=(y+sy>(x+sx)*.47+10.27)/256
reference=.1+.7*coverage
tex=g.texture(scene);g.BindTex(0x0DE1,tex)
g.TexParam(0x0DE1,0x2801,0x2600);g.TexParam(0x0DE1,0x2800,0x2600)
depth=g.texture(np.ones_like(scene)*.9)
base={'colortex0':tex,'depthtex0':depth,'depthtex1':depth,'depthtex2':depth}
raw_mse=float(np.mean((scene[4:-4,4:-4,0]-reference[4:-4,4:-4])**2))
p=g.program(taa_pass(),{})
offsets=np.array([(1,-3),(-1,3),(3,7),(-3,-7),(5,1),(-5,-1),(7,-5),(-7,5)])/16
for mode in ['valid_history','missing_history','stale_history']:
 prev=g.zero;meta=g.zero;frames=[]
 for frame in range(1,49):
  dx,dy=offsets[frame%8]
  shifted=scene.copy()
  shifted[:,:,:3]=np.where(y-dy>(x-dx)*.47+10.27,.8,.1)[:,:,None]
  base['colortex0']=g.texture(shifted)
  pic,targets=g.draw(p,{**base,'colortex5':prev,'colortex6':meta if mode!='missing_history' else g.zero},{'frameCounter':frame},outputs=3)
  prev=targets[1]
  if mode!='stale_history' or frame==1:meta=targets[2]
  frames.append(pic)
 variation=float(np.max(np.abs(np.array(frames[-8:])-frames[-8])))
 assert np.isfinite(variation)
 mse=float(np.mean((frames[-1][4:-4,4:-4,0]-reference[4:-4,4:-4])**2))
 if mode=="valid_history":assert mse<raw_mse,(mode,mse,raw_mse)
 results.append({'mode':mode,'frame_variation':variation,'edge_mse':mse,'unfiltered_edge_mse':raw_mse})
assert results[-3]["frame_variation"]<results[-2]["frame_variation"]
base["colortex0"]=tex
off,_=g.draw(g.program(taa_pass(),{'TAA':'0'}),{**base,'colortex5':g.zero,'colortex6':g.zero},{'frameCounter':100},outputs=3)
assert np.max(abs(off[:,:,:3]-scene[:,:,:3]))<.001
report={'tests':results,'minecraft_tested':False,'mode':'Eight-phase temporal supersampling'}
(ROOT/'taa-stability-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
