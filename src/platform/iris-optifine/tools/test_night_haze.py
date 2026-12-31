"""GPU checks for continuous distance haze, daylight and underwater bypass."""
import numpy as np
import render_smoke as gl
from validate import S,expand
original=gl.source
body=expand(S/'lib/atmosphere.glsl')
def source(path,opts):
 if path.name=='final.fsh':
  b=body.replace('#define NIGHT_HAZE 1.0','#define NIGHT_HAZE '+opts.get('NIGHT_HAZE','1.0'))
  return '#version 330 compatibility\n#define OVERWORLD\n'+b+'''\nuniform float probeDistance;
layout(location=0) out vec4 result;
void main(){result=vec4(applyFog(vec3(0.0),vec3(0.0,0.0,-probeDistance),1.0),1.0);}
'''
 return original(path,opts)
gl.source=source
on=gl.program('final',{});off=gl.program('final',{'NIGHT_HAZE':'0.0'})
gl.source=original
def probe(p,d,**extra):
 settings={'probeDistance':float(d),'sunPosition':(0.,-80.,20.),'far':512.,'isEyeInWater':0,'cameraPosition':(0.,100.,0.)}
 settings.update(extra)
 return gl.draw(p,{},settings)[0][:,:,:3]
values=[probe(on,d).mean() for d in [5,20,60,120,200]]
assert all(b>a for a,b in zip(values,values[1:])),values
assert probe(on,100).mean()>probe(off,100).mean()*2
assert np.array_equal(probe(on,100,sunPosition=(0.,80.,20.)),probe(off,100,sunPosition=(0.,80.,20.)))
assert probe(on,100,isEyeInWater=1).max()==0
assert np.array_equal(probe(on,100,eyeBrightnessSmooth=(0,0)),probe(on,100))
assert probe(on,100,cameraPosition=(0.,180.,0.)).mean()>probe(on,100).mean()*.7
print('PASS: smooth distance buildup, stronger night haze, daytime unchanged, cave-camera invariance, underwater bypass, hilltop haze retained.')
