"""Verify all menu combinations using the real preprocessed shader constants."""
from pathlib import Path
import re,json,subprocess
from validate import S,ROOT
settings=(S/'lib/settings.glsl').read_text();props=(S/'shaders.properties').read_text()
rows=[]
def preprocess(s):
 return subprocess.run(['cpp','-P','-'],input=s,text=True,capture_output=True,check=True).stdout
for shadows in [2,4,8,16,32]:
 for color in [2,4,8,16,32]:
  text=re.sub(r'(#define SHADOW_DISTANCE_CHUNKS )\d+',r'\g<1>'+str(shadows),settings)
  text=re.sub(r'(#define COLORED_LIGHT_CHUNKS )\d+',r'\g<1>'+str(color),text)
  output=preprocess(text+'\nGUARD DISTANCE_CONFLICT\nLAYERS LIGHT_CASCADES\n')
  dist=float(re.search(r'const float shadowDistance = ([\d.]+)',output)[1]);flag=int(re.search(r'GUARD (\d)',output)[1]);layers=int(re.search(r'LAYERS (\d)',output)[1])
  assert dist==16*max(shadows,color) and dist>=16*color
  assert flag==int(color>shadows)
  clean='\n'.join(l for l in props.splitlines() if not l.startswith('#') or re.match(r'#(if|elif|else|endif)\b',l))
  config=preprocess(f'#define COLORED_LIGHT_CHUNKS {color}\n'+clean)
  images=[l for l in config.splitlines() if l.startswith('image.')]
  assert len(images)==5 and all(int(l.split()[-1])==64*layers for l in images)
  rows.append({'shadow_chunks_requested':shadows,'colored_chunks':color,'effective_shadow_blocks':dist,'warning':bool(flag),'cascades':layers})
(ROOT/'distance-options-test-results.json').write_text(json.dumps({'combinations':rows,'all_passed':True},indent=2)+'\n')
print('All 25 distance combinations: guard, warning, and image dimensions passed.')
# Render actual final shader with warning on/off, then inspect difference bounds.
fixture=Path(__file__).with_name('render_smoke.py').read_text().split('# Smooth color ramp')[0]
fixture=fixture.replace('W,H=256,144','W,H=1000,400')
ns={'__file__':str(Path(__file__).with_name('render_smoke.py'))};exec(compile(fixture,'fixture','exec'),ns)
import numpy as np
from PIL import Image
texture,program,draw=ns['texture'],ns['program'],ns['draw']
base=np.full((400,1000,4),.12,np.float32);base[:,:,3]=1
inputs={'colortex0':texture(base),'colortex2':texture(base*0),'depthtex0':texture(np.ones_like(base)),'distanceWarning':texture(np.array(Image.open(S/'textures/distance-warning.png')).astype(np.float32)/255)}
extra={'viewWidth':1000.,'viewHeight':400.}
on,_=draw(program('final',{'SHADOW_DISTANCE_CHUNKS':'2','COLORED_LIGHT_CHUNKS':'8'}),inputs,extra,size=(1000,400))
off,_=draw(program('final',{'SHADOW_DISTANCE_CHUNKS':'8','COLORED_LIGHT_CHUNKS':'8'}),inputs,extra,size=(1000,400))
difference=np.max(np.abs(on-off),axis=2);ys,xs=np.where(difference>.01)
assert len(ys)>10000 and ys.min()>300 and ys.max()<390
out=ROOT/'test-evidence/distance-warning.png';Image.fromarray(np.uint8(np.clip(on[::-1,:,:3],0,1)*255)).save(out)
print('Actual final-pass warning rendered only in the top banner; valid settings show no banner.')
