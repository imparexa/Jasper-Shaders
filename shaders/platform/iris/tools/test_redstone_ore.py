"""Render the actual redstone emission mask on GPU; verify neutral pixels stay unlit."""
import runpy,re,ctypes as C,json
from pathlib import Path
import numpy as np
from validate import ROOT,S
n=runpy.run_path(str(Path(__file__).with_name('test_cave_lighting_regression.py')))
g=n['n'];i=g['i']
body=(S/'lib/geometry.fsh').read_text().split('    float emission=blockEmission;')[1].split('    bool receiveShadow=true;')[0]
palette=(S/'lib/light_palette.glsl').read_text().split('vec3 glassColor')[0]+'\n#endif\n'
fs='#version 330 compatibility\n'+palette+'''\nuniform vec3 testBase;
layout(location=0) out vec4 outputColor;
void main(){vec3 base=testBase;int material=12020;float emission=9.0/15.0;
'''+body+'''\noutputColor=vec4(sourceColor(material),emission);}\n'''
p=g['cp']()
for src,kind in [(n['vs'],0x8B31),(fs,0x8B30)]:
 sh=g['cs'](kind);data=C.c_char_p(src.encode());g['ss'](sh,1,C.byref(data),None);g['cc'](sh);ok=i();g['get'](sh,0x8B81,C.byref(ok))
 assert ok.value,'Shader compilation failed'
 g['attach'](p,sh)
g['link'](p);ok=i();g['gp'](p,0x8B82,C.byref(ok));assert ok.value
g['use'](p)
results={}
for name,rgb in [('stone',(.5,.5,.5)),('deepslate',(.15,.15,.15)),('white',(1.,1.,1.)),('red',(.9,.05,.03)),('dark_red',(.35,.02,.01))]:
 g['u3f'](g['loc'](p,b'testBase'),*rgb);g['begin'](0x0007)
 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:g['vertex'](x,y,0)
 g['end']();out=np.zeros((4,4,4),np.float32);n['read'](0,0,4,4,0x1908,0x1406,out.ctypes.data)
 assert g['err']()==0
 results[name]=out[2,2].tolist()
 assert abs(results[name][0]-.20)<.001
 assert (results[name][3]==0) if name in ['stone','deepslate','white'] else (.26<results[name][3]<.28)
props=(S/'block.properties').read_text()
assert 'block.12020 = minecraft:redstone_ore:lit=true minecraft:deepslate_redstone_ore:lit=true' in props
report={'tested_in_minecraft':False,'pixels_source_rgb_and_emission':results,'ore_source_radiance_reduction':0.8}
(ROOT/'redstone-ore-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
