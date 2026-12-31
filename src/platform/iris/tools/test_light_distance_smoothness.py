"""Execute the actual sampler while sweeping camera position across grid snaps.
Synthetic volume fixtures isolate handover weights and truncated transport halos.
This is headless OpenGL validation, not a Minecraft playtest.
"""
from pathlib import Path
import ctypes as C
import json
import numpy as np
from validate import S, ROOT, expand
fixture=Path(__file__).with_name('render_smoke.py').read_text().split('# Smooth color ramp')[0]
g={'__file__':str(Path(__file__).with_name('render_smoke.py'))}
exec(compile(fixture,'fixture','exec'),g)
gl=g['gl']; fn=g['fn']; ui=g['ui']; i=g['i']; ptr=g['ptr']
tex3=fn('glTexImage3D',None,ui,i,i,i,i,i,i,ui,ui,ptr)
base=expand(S/'lib/common.glsl')
new=expand(S/'lib/voxel_sample.glsl')
old=Path(__file__).with_name('fixtures').joinpath('voxel-sample-before-distance-fix.glsl').read_text().replace('#include "/lib/light_palette.glsl"',expand(S/'lib/light_palette.glsl'))

def program(sampler,layers):
    text=base.replace('#define COLORED_LIGHT_CHUNKS 8',f'#define COLORED_LIGHT_CHUNKS {2**layers}')
    # Each output pixel is a distinct camera position; rel is a fixed world point.
    frag='''#version 430 compatibility
'''+text+'\n'+sampler.replace('cameraPosition','testCamera')
    frag=frag.replace('#ifndef JASPER_VOXEL_SAMPLE','vec3 testCamera;\n#ifndef JASPER_VOXEL_SAMPLE')
    frag+='''
uniform float sweepStart,sweepLength;
void main() {
 float c=sweepStart+(gl_FragCoord.x/4096.0)*sweepLength;
 testCamera=vec3(c,0,0);
 vec3 lamps,bounce; float coverage;
 voxelLighting(-testCamera,vec3(0,1,0),0.0,lamps,bounce,coverage);
 gl_FragColor=vec4(lamps,coverage);
}
'''
    p=g['cp']()
    for kind,src in [(0x8B31,'#version 430 compatibility\nvoid main(){gl_Position=gl_Vertex;}'),(0x8B30,frag)]:
        sh=g['cs'](kind); data=C.c_char_p(src.encode());g['ss'](sh,1,C.byref(data),None);g['cc'](sh);g['as_'](p,sh)
    g['ll'](p);ok=i();g['gp'](p,0x8B82,C.byref(ok));assert ok.value,'sampler link failed'
    return p

def volume(layers,halo=False):
    a=np.zeros((layers*64,64,64,4),np.float32)
    for k in range(layers):
        a[k*64:(k+1)*64,:,:,:3]=1.0 if halo else (.2+.3*k)
        if halo and k<layers-1:
            a[k*64:(k+1)*64,:,:10,:3]=0
            a[k*64:(k+1)*64,:,54:,:3]=0
    t=ui();g['GenTex'](1,C.byref(t));g['Active'](0x84C0+8);g['BindTex'](0x806F,t)
    tex3(0x806F,0,0x881A,64,64,layers*64,0,0x1908,0x1406,a.ctypes.data)
    for key,value in [(0x2801,0x2601),(0x2800,0x2601),(0x2802,0x812F),(0x2803,0x812F),(0x8072,0x812F)]:g['TexParam'](0x806F,key,value)
    g['Active'](0x84C0)
    return t

def sweep(p,start,length):
    pixels,_=g['draw'](p,{}, {'lightVolume':8,'bounceVolume':8,'sweepStart':float(start),'sweepLength':float(length)},size=(4096,1))
    return pixels[0]

report={'tested_in_minecraft':False,'tests':[]}
for layers in range(1,6):
    p=program(new,layers);before=program(old,layers);volume(layers)
    # A tiny camera movement across a snapped-grid origin must not jump weights.
    max_new=0.;max_old=0.
    for boundary in ([26,27,28] if layers==1 else [14,15,16,26,27,28]):
        a=sweep(p,boundary-.0005,.001);b=sweep(before,boundary-.0005,.001)
        max_new=max(max_new,float(np.max(np.abs(a[-1]-a[0]))))
        max_old=max(max_old,float(np.max(np.abs(b[-1]-b[0]))))
    assert max_new<.002,(layers,max_new)
    if layers>1:
        assert max_old>.02,(layers,max_old)
        volume(layers,True)
        a=sweep(p,0,24*2**(layers-1));b=sweep(before,0,24*2**(layers-1))
        assert a[:,:3].min()>.995,(layers,float(a[:,:3].min()))
        assert b[:,:3].min()<.8
    report['tests'].append({'chunks':2**layers,'new_max_snap_change':max_new,'old_max_snap_change':max_old,'transport_halo_dip_removed':layers>1})
(ROOT/'light-distance-smoothness-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
