#!/usr/bin/env python3
"""Near-black output and HDR-vs-8-bit quantization regression fixtures."""
import json,re
import numpy as np
import render_smoke as gl
from validate import ROOT,S
fmt=(S/'lib/deferred.fsh').read_text()
assert not re.search(r'#define\s+RGBA16F',fmt)
for index in (0,1,2,4):assert f'const int colortex{index}Format = RGBA16F;' in fmt
p=gl.program('final',{'VIGNETTE':'0.0','SATURATION':'1.0','CONTRAST':'1.0','BLOOM_STRENGTH':'0.0'})
black,_=gl.draw(p,{'colortex0':gl.zero,'colortex2':gl.zero})
assert np.max(black[:,:,:3])==0.,'Dithering must not lift absolute black'
ramp=np.ones((gl.H,gl.W,4),np.float32)
ramp[:,:,:3]=np.linspace(0.,0.03,gl.W)[None,:,None]
hdr,_=gl.draw(p,{'colortex0':gl.texture(ramp),'colortex2':gl.zero})
legacy=np.round(ramp*255.)/255.
low,_=gl.draw(p,{'colortex0':gl.texture(legacy),'colortex2':gl.zero})
assert np.max(np.abs(hdr[:,:,0]-hdr[:,:,1]))==0.
assert np.max(np.abs(hdr[:,:,1]-hdr[:,:,2]))==0.
means=hdr[:,:,0].mean(axis=0)
lowmeans=low[:,:,0].mean(axis=0)
levels=len(np.unique(np.round(means,3)))
lowlevels=len(np.unique(np.round(lowmeans,3)))
assert levels>50 and levels>lowlevels*3,(levels,lowlevels)
assert np.diff(means).min()>-0.0005
report={'description':'Synthetic OpenGL dark ramp. The 8-bit fixture models premature scene quantization; it does not measure actual Iris allocation on the user GPU.', 'symbolic_format_declarations_checked':True,'absolute_black_preserved':True,'neutral_shadows_remain_neutral':True,'smooth_dark_ramp_levels':levels,'simulated_8bit_dark_ramp_levels':lowlevels,'monotonic_within_dither_tolerance':True}
(ROOT/'dark-color-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
