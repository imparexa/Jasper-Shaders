#!/usr/bin/env python3
"""Headless synthetic rendering, not Minecraft. Requires numpy and Pillow.
Renders the actual shaders with controlled depth/color inputs and geometry.
Checks finite outputs, GL errors, setting responses, and writes test evidence.
"""
import ctypes as C
import json
from pathlib import Path
import numpy as np
from PIL import Image
from validate import ROOT,S,context,glfunc,source
W,H=256,144
gl=context()
def fn(name,ret,*args):return glfunc(gl,name,ret,*args)
ui=C.c_uint; i=C.c_int; f=C.c_float; ptr=C.c_void_p
GenTex=fn('glGenTextures',None,i,C.POINTER(ui)); BindTex=fn('glBindTexture',None,ui,ui)
TexImage=fn('glTexImage2D',None,ui,i,i,i,i,i,ui,ui,ptr)
TexParam=fn('glTexParameteri',None,ui,ui,i);Active=fn('glActiveTexture',None,ui)
GenFBO=fn('glGenFramebuffers',None,i,C.POINTER(ui));BindFBO=fn('glBindFramebuffer',None,ui,ui)
Attach=fn('glFramebufferTexture2D',None,ui,ui,ui,ui,i)
DrawBuffers=fn('glDrawBuffers',None,i,C.POINTER(ui));Check=fn('glCheckFramebufferStatus',ui,ui)
Viewport=fn('glViewport',None,i,i,i,i);ClearColor=fn('glClearColor',None,f,f,f,f);Clear=fn('glClear',None,ui)
ReadBuffer=fn('glReadBuffer',None,ui);Read=fn('glReadPixels',None,i,i,i,i,ui,ui,ptr)
Use=fn('glUseProgram',None,ui);Loc=fn('glGetUniformLocation',i,ui,C.c_char_p)
U1i=fn('glUniform1i',None,i,i);U1f=fn('glUniform1f',None,i,f);U2i=fn('glUniform2i',None,i,i,i);U3f=fn('glUniform3f',None,i,f,f,f)
UM=fn('glUniformMatrix4fv',None,i,i,C.c_ubyte,C.POINTER(f))
MatrixMode=fn('glMatrixMode',None,ui);Load=fn('glLoadMatrixf',None,C.POINTER(f))
Begin=fn('glBegin',None,ui);End=fn('glEnd',None);Vertex=fn('glVertex3f',None,f,f,f);UV=fn('glMultiTexCoord2f',None,ui,f,f)
Color=fn('glColor4f',None,f,f,f,f);Normal=fn('glNormal3f',None,f,f,f)
AttribLoc=fn('glGetAttribLocation',i,ui,C.c_char_p);Attrib=fn('glVertexAttrib4f',None,ui,f,f,f,f)
Enable=fn('glEnable',None,ui);Disable=fn('glDisable',None,ui);GetError=fn('glGetError',ui)
cp=fn('glCreateProgram',ui);cs=fn('glCreateShader',ui,ui);ss=fn('glShaderSource',None,ui,i,C.POINTER(C.c_char_p),C.POINTER(i));cc=fn('glCompileShader',None,ui)
as_=fn('glAttachShader',None,ui,ui);ll=fn('glLinkProgram',None,ui);gp=fn('glGetProgramiv',None,ui,ui,C.POINTER(i))

def texture(data):
    data=np.ascontiguousarray(data,dtype=np.float32)
    tex=ui();GenTex(1,C.byref(tex));BindTex(0x0DE1,tex)
    TexImage(0x0DE1,0,0x881A,data.shape[1],data.shape[0],0,0x1908,0x1406,data.ctypes.data)
    for pname,val in [(0x2801,0x2601),(0x2800,0x2601),(0x2802,0x812F),(0x2803,0x812F)]:TexParam(0x0DE1,pname,val)
    return tex.value

def program(name,opts,dimension=''):
    p=cp()
    for suffix,kind in [('vsh',0x8B31),('fsh',0x8B30)]:
        data=C.c_char_p(source(S/dimension/(name+'.'+suffix),opts).encode());sh=cs(kind);ss(sh,1,C.byref(data),None);cc(sh);as_(p,sh)
    ll(p);ok=i();gp(p,0x8B82,C.byref(ok));assert ok.value,name
    return p

I=np.eye(4,dtype=np.float32)
proj=np.zeros((4,4),np.float32);near=0.05;far=256.0
proj[0,0]=1.6*H/W;proj[1,1]=1.6;proj[2,2]=-(far+near)/(far-near);proj[2,3]=-2*far*near/(far-near);proj[3,2]=-1

def uniform(p,key,value):
    loc=Loc(p,key.encode())
    if loc<0:return
    if isinstance(value,np.ndarray):
        a=np.ascontiguousarray(value.T,dtype=np.float32);UM(loc,1,0,a.ctypes.data_as(C.POINTER(f)))
    elif isinstance(value,tuple):
        if len(value)==2:U2i(loc,*value)
        else:U3f(loc,*value)
    elif isinstance(value,int):U1i(loc,value)
    else:U1f(loc,float(value))

def setup(p,inputs,extra={}):
    Use(p)
    values={'gbufferModelView':I,'gbufferModelViewInverse':I,'gbufferProjection':proj,'gbufferProjectionInverse':np.linalg.inv(proj),'gbufferPreviousModelView':I,'gbufferPreviousProjection':proj,'shadowModelView':I,'shadowProjection':I,'viewWidth':float(W),'viewHeight':float(H),'near':0.05,'far':128.0,'sunPosition':(30.,80.,35.),'shadowLightPosition':(30.,80.,35.),'cameraPosition':(0.,70.,0.),'previousCameraPosition':(0.,70.,0.),'fogColor':(0.5,0.65,0.8),'eyeBrightnessSmooth':(0,240),'centerDepthSmooth':0.99,'alphaTestRef':0.1,'frameTime':1/60,'frameTimeCounter':1.0}
    values.update(extra)
    for k,v in values.items():uniform(p,k,v)
    for unit,(key,tex) in enumerate(inputs.items()):
        Active(0x84C0+unit);BindTex(0x0DE1,tex);uniform(p,key,unit)
    Active(0x84C0)

def draw(p,inputs,extra={},geometry=False,material=0,outputs=1,size=(W,H),normal=(0,0,1)):
    rw,rh=size
    result=[texture(np.zeros((rh,rw,4),np.float32)) for _ in range(outputs)]
    framebuffer=ui();GenFBO(1,C.byref(framebuffer));BindFBO(0x8D40,framebuffer)
    for j,t in enumerate(result):Attach(0x8D40,0x8CE0+j,0x0DE1,t,0)
    bufs=(ui*outputs)(*[0x8CE0+j for j in range(outputs)]);DrawBuffers(outputs,bufs)
    assert Check(0x8D40)==0x8CD5
    Viewport(0,0,rw,rh);Disable(0x0B71);Disable(0x0BE2);Disable(0x0B44)
    ClearColor(0,0,0,1);Clear(0x4000)
    setup(p,inputs,extra)
    MatrixMode(0x1701);a=np.ascontiguousarray((proj if geometry else I).T);Load(a.ctypes.data_as(C.POINTER(f)))
    MatrixMode(0x1700);Load(I.ctypes.data_as(C.POINTER(f)))
    # gl_TextureMatrix 0/1 defaults to identity in this fixture.
    loc=AttribLoc(p,b'mc_Entity')
    if loc>=0:Attrib(loc,float(material),0,0,0)
    Color(1,1,1,1);Normal(*normal)
    Begin(0x0007)
    for x,y,u,v in [(-1,-1,0,0),(1,-1,1,0),(1,1,1,1),(-1,1,0,1)]:
        UV(0x84C0,u,v);UV(0x84C1,0.3,0.97)
        Vertex(x*4 if geometry else x,y*2.3 if geometry else y,-3 if geometry else 0)
    End()
    pixels=np.zeros((rh,rw,4),np.float32);ReadBuffer(0x8CE0);Read(0,0,rw,rh,0x1908,0x1406,pixels.ctypes.data)
    assert GetError()==0,'OpenGL error'
    assert np.isfinite(pixels).all(),'Nonfinite pixels'
    return pixels,result

# Smooth color ramp with a bright emissive island and a stepped depth edge.
y,x=np.mgrid[0:H,0:W];uvx=x/W;uvy=y/H
scene=np.stack([uvx,uvy,np.full_like(uvx,0.3),np.ones_like(uvx)],axis=-1).astype(np.float32)
scene[(x-W*.65)**2+(y-H*.55)**2<110,:3]=5.0
sceneTex=texture(scene)
z=np.where(x<W*.5,4.0,8.0)
def depth_from_z(z):return (proj[2,2]*(-z)+proj[2,3])/z*.5+.5
depth=np.ones_like(scene);depth[:,:,:3]=depth_from_z(z)[:,:,None]
depthTex=texture(depth);ones=texture(np.ones_like(scene));zero=texture(np.zeros_like(scene))
checker=np.ones_like(scene);checker[:,:,:3]=np.where(((x//16+y//16)%2)[:,:,None],np.array([.35,.6,.25]),np.array([.65,.45,.25]))
atlas=texture(checker)
records=[]
def record(name,a,b=None):
    result={'test':name,'finite':bool(np.isfinite(a).all()),'mean_rgb':float(a[:,:,:3].mean()),'max_rgb':float(a[:,:,:3].max())}
    if b is not None:
        delta=float(np.abs(a[:,:,:3]-b[:,:,:3]).mean());assert delta>1e-6,(name,delta);result['mean_absolute_change']=delta
    records.append(result)

def run():
    inputs={'colortex0':sceneTex,'depthtex0':depthTex,'depthtex1':depthTex,'depthtex2':depthTex}
    ao,_=draw(program('deferred',{}),inputs,outputs=2)
    noao,_=draw(program('deferred',{'AO_SAMPLES':'0'}),inputs,outputs=2)
    record('SSAO changes depth-edge fixture',ao,noao)
    hb,ht=draw(program('composite1',{}),{'colortex0':sceneTex},size=(W//2,H//2))
    vb,vt=draw(program('composite2',{}),{'colortex1':ht[0]},size=(W//2,H//2))
    record('Separable bloom produces finite positive highlights',vb);assert vb[:,:,:3].max()>0.1
    final,ft=draw(program('final',{}),{'colortex0':sceneTex,'colortex2':vt[0]})
    darker,_=draw(program('final',{'EXPOSURE':'0.5'}),{'colortex0':sceneTex,'colortex2':vt[0]})
    record('Exposure changes tone-mapped output',final,darker)
    assert final.min()>=0 and final.max()<=1.001
    dof,_=draw(program('composite',{'DOF':'1'}),inputs)
    record('Depth of field changes focused-depth fixture',dof,scene)
    motion,_=draw(program('composite',{'MOTION_BLUR':'1'}),inputs,{'previousCameraPosition':(-0.15,70.,0.)})
    record('Camera reprojection changes moving-camera fixture',motion,scene)
    geo={'gtexture':atlas,'shadowtex0':ones,'colortex4':sceneTex,'depthtex1':depthTex}
    day,_=draw(program('gbuffers_terrain',{}),geo,geometry=True)
    record('Overworld terrain daytime',day);assert day[:,:,:3].mean()>0.01
    shadowProj=np.diag([0.05,0.05,0.05,1.0]).astype(np.float32)
    lit,_=draw(program('gbuffers_terrain',{}),geo,{'shadowProjection':shadowProj},geometry=True)
    occluded,_=draw(program('gbuffers_terrain',{}),{**geo,'shadowtex0':zero},{'shadowProjection':shadowProj},geometry=True)
    record('Shadow depth comparison darkens occluded surface',occluded,lit)
    assert occluded[:,:,:3].mean()<lit[:,:,:3].mean()
    night,_=draw(program('gbuffers_terrain',{}),geo,{'sunPosition':(30.,-80.,35.)},geometry=True)
    record('Day and night differ',night,day)
    rain,_=draw(program('gbuffers_terrain',{}),geo,{'rainStrength':1.0,'wetness':1.0},geometry=True)
    record('Rain lighting differs',rain,day)
    underwater,_=draw(program('gbuffers_terrain',{}),geo,{'isEyeInWater':1},geometry=True)
    record('Underwater absorption differs',underwater,day)
    for dim in ['world-1','world1']:
        a,_=draw(program('gbuffers_terrain',{},dim),geo,geometry=True);record(dim+' terrain',a);assert a[:,:,:3].mean()>0.001
    emissive,_=draw(program('gbuffers_terrain',{}),geo,geometry=True,material=10002)
    record('Emissive mapped material differs',emissive,day)
    waterProgram=program('gbuffers_water',{'REFLECTION_QUALITY':'0'})
    assert Loc(waterProgram,b'colortex4')<0, 'Sky-only water must not read the stale scene snapshot'
    for forbidden in ['colortex0','colortex1','colortex2','colortex3']:
        assert Loc(waterProgram,forbidden.encode())<0, 'Iris would bind the atlas: '+forbidden
    water,_=draw(waterProgram,geo,geometry=True,material=10001)
    # Simulate Iris: forbidden scene samplers are never supplied by this harness.
    # Only the supported scene sampler receives our controlled opaque scene.
    assert water[:,:,3].min()>0.0 and water[:,:,3].max()<1.0
    record('Water outputs translucent surface instead of replacing entities',water)
    flat,_=draw(program('gbuffers_water',{'WATER_QUALITY':'0','REFLECTION_QUALITY':'0'}),geo,geometry=True,material=10001,normal=(0,1,0))
    rippled,_=draw(waterProgram,geo,geometry=True,material=10001,normal=(0,1,0))
    record('Wave quality changes surface shading',rippled,flat)
    waves1,_=draw(program('gbuffers_water',{}),geo,{'frameTimeCounter':1.0},geometry=True,material=10001,normal=(0,1,0))
    waves2,_=draw(program('gbuffers_water',{}),geo,{'frameTimeCounter':7.0},geometry=True,material=10001,normal=(0,1,0))
    record('Water wave normals animate',waves2,waves1)
    nearby,_=draw(program('gbuffers_water',{}),geo,{'frameTimeCounter':1.016},geometry=True,material=10001,normal=(0,1,0))
    shortChange=float(np.abs(nearby[:,:,:3]-waves1[:,:,:3]).mean())
    longChange=float(np.abs(waves2[:,:,:3]-waves1[:,:,:3]).mean())
    assert shortChange<longChange*0.25, 'Water evolution is discontinuous'
    record('Noise waves evolve smoothly between nearby frames',nearby,waves1)
    glass,_=draw(program('gbuffers_water',{}),geo,geometry=True,material=0)
    record('Water ID uses different shading from glass',water,glass)
    # Changing just the water sprite must affect surface detail, independently
    # from changing the opaque scene. This guards against dropping the atlas UVs.
    textureDark=np.ones_like(scene);textureDark[:,:,:3]=0.15
    textureBright=np.ones_like(scene);textureBright[:,:,:3]=0.8
    detail1,_=draw(waterProgram,{**geo,'gtexture':texture(textureDark)},geometry=True,material=10001)
    detail2,_=draw(waterProgram,{**geo,'gtexture':texture(textureBright)},geometry=True,material=10001)
    record('Animated atlas sprite contributes surface detail',detail2,detail1)
    for name in ['gbuffers_entities','gbuffers_block','gbuffers_hand','gbuffers_weather','shadow']:
        a,_=draw(program(name,{}),geo,geometry=True);record(name+' draw',a)
    a,_=draw(program('gbuffers_skybasic',{}),geo,{'renderStage':0});record('Analytic sky draw',a)
    out=ROOT/'test-evidence';out.mkdir(exist_ok=True)
    Image.fromarray((np.flipud(final[:,:,:3])*255).clip(0,255).astype('uint8')).save(out/'synthetic-postprocess.png')
    report={'description':'Controlled synthetic OpenGL fixtures, NOT Minecraft screenshots or Iris runtime tests. Bloom attachments rendered at half resolution. Iris allocation/patching is not emulated.','tests':records}
    (ROOT/'render-test-results.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':run()
