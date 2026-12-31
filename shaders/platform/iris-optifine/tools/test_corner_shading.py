"""Actual lighting shader tests for corner shading with SSAO absent."""
import json
import numpy as np
import render_smoke as gl
from validate import ROOT,S,expand
original=gl.source
results=[]
for dimension in ['OVERWORLD','NETHER','END']:
 for strength in ['0.0','1.0','1.5']:
  fragment='#version 330 compatibility\n#define '+dimension+'\n#define TERRAIN\n'+expand(S/'lib/lighting.glsl')+'''
uniform float testAO,testDistance,testEmission;
layout(location=0) out vec4 result;
void main(){
 vec3 c=lightSurface(vec3(0.5),vec3(0,1,0),vec3(0,0,-testDistance),vec2(0.03125,0.96875),testAO,testEmission,false);
 result=vec4(c,1);
}
'''
  fragment=fragment.replace('#define CORNER_SHADING 1.25','#define CORNER_SHADING '+strength)
  gl.source=lambda path,opts:fragment if path.name=='final.fsh' else original(path,opts)
  p=gl.program('final',{});gl.source=original
  for distance in [4.,160.]:
   means=[]
   for ao in [1.,0.8,0.5,0.2]:
    pic,_=gl.draw(p,{}, {'testAO':ao,'testDistance':distance,'testEmission':0.0})
    assert np.isfinite(pic).all();means.append(float(pic[:,:,:3].mean()))
   if strength=='0.0':assert np.allclose(means,means[0])
   else:
    assert all(a>=b for a,b in zip(means,means[1:])) and means[0]>means[-1], (dimension,strength,means)
    assert 0.08<means[-1]/means[0]<0.7
   # Emission added independently of occlusion.
   emissive,_=gl.draw(p,{}, {'testAO':0.2,'testDistance':distance,'testEmission':1.0})
   assert abs(float(emissive[:,:,:3].mean())-means[-1]-1.5)<0.005
   results.append({'dimension':dimension,'strength':strength,'distance':distance,'open_to_corner':means})
(ROOT/'corner-shading-test-results.json').write_text(json.dumps(results,indent=2)+'\n')
print('Passed',len(results),'lighting cases; monotonic corners, off switch, distance and emission checks.')
