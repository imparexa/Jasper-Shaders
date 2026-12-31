"""Actual composite GPU tests using controlled scene/depth/shadow buffers."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT

def tex(value):
 return gl.texture(np.full((gl.H,gl.W,4),value,np.float32))
def depth(distance):
 c=gl.proj@np.array([0,0,-distance,1]);return tex(c[2]/c[3]*0.5+0.5)
shadowProjection=np.diag([0.025,0.025,0.025,1.0]).astype(np.float32)
striped=np.zeros((gl.H,gl.W,4),np.float32);striped[:,gl.W//2:,:]=1
stripe=gl.texture(striped)
report={}
for dimension in ['', 'world-1', 'world1']:
 p=gl.program('composite',{},dimension)
 def render(water=0,shadow=gl.ones,distance=20,sun=(0.,80.,-35.),sky=240,hand=False,time=1.0,rain=0.0):
  d=depth(distance)
  inputs={'colortex0':gl.zero,'depthtex0':d,'depthtex1':d,'depthtex2':depth(30) if hand else d,'shadowtex0':shadow}
  return gl.draw(p,inputs,{'isEyeInWater':water,'sunPosition':sun,'shadowLightPosition':sun,'shadowProjection':shadowProjection,'eyeBrightnessSmooth':(0,sky),'frameTimeCounter':time,'rainStrength':rain})[0][:,:,:3]
 for wet in [0,1]:
  blocked=render(wet,gl.zero);lit=render(wet);delta=lit-blocked
  if dimension:
   assert np.allclose(delta,0)
   continue
  assert delta.mean()>0.001,(wet,float(delta.mean()))
  assert delta.max()<0.20,delta.max()
  stripes=render(wet,stripe)-blocked
  left=stripes[:,20:gl.W//3].mean();right=stripes[:,2*gl.W//3:-20].mean()
  assert left<right*0.05,(left,right)
  night=render(wet,sun=(0.,-80.,-35.))-render(wet,gl.zero,sun=(0.,-80.,-35.))
  assert np.allclose(night,0)
  hand=render(wet,hand=True,distance=0.2)
  assert np.allclose(hand,0)
  near=render(wet,distance=0.2)-render(wet,gl.zero,distance=0.2)
  assert near.mean()<delta.mean()*0.12
  rain=render(wet,rain=1.0)-render(wet,gl.zero,rain=1.0)
  assert rain.mean()<delta.mean()*0.1
  # Static air rays must not flicker with time; water motion remains gentle.
  later=render(wet,time=1.0167)
  assert np.max(abs(later-lit))<(0.001 if wet else 0.000001)
  if wet:
   cave=render(wet,sky=0)-render(wet,gl.zero,sky=0)
   assert np.allclose(cave,0)
  report['underwater' if wet else 'air']={'mean_added_light':float(delta.mean()),'max_added_light':float(delta.max()),'shadow_blocks_shafts':True,'night_off':True,'hand_excluded':True,'near_surface_stops_rays':True,'rain_suppresses_rays':True,'temporal_continuity':True}
 if dimension: report[dimension]='no sun rays, unchanged composite output for different solar shadow buffers'
(ROOT/'sun-rays-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
