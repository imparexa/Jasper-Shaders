"""Run from master with numpy, glfw, PyOpenGL and a compatibility GL context.
Pass a previous Iris ZIP for the baseline, and optionally a screenshot for timing.
"""
import sys, re, zipfile, pathlib
import numpy as np
import glfw
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram, compileShader

assert glfw.init()
glfw.window_hint(glfw.VISIBLE,0)
window=glfw.create_window(64,64,'AA audit',None,None)
glfw.make_context_current(window)
print(glGetString(GL_RENDERER))
def program(z,path,off=False):
    def expand(path):
        return re.sub(r'#include "([^"]+)"',lambda m:expand('shaders'+m[1]),z.read(path).decode())
    fs=expand(path)
    if off: fs=fs.replace('#define TAA 1','#define TAA 0')
    vs='#version 330 compatibility\nout vec2 texcoord;void main(){gl_Position=gl_Vertex;texcoord=gl_Vertex.xy*.5+.5;}'
    return compileProgram(compileShader(vs,GL_VERTEX_SHADER),compileShader(fs,GL_FRAGMENT_SHADER))

programs=[]
for file in sorted(pathlib.Path('dist').glob('*1.5.9-*.zip')):
    with zipfile.ZipFile(file) as z:
        paths=[p for p in z.namelist() if re.search(r'/composite\d+.fsh$',p) and b'/lib/taa.fsh' in z.read(p)]
        assert len(paths)==3
        for path in paths:
            for off in [False,True]:
                shader=program(z,path,off)
                if 'Iris' in file.name and path.count('/')==1: programs.append(shader)
        print(file.name,'compiled 3 dimensions x on/off')
new,off=programs
old=program(zipfile.ZipFile(sys.argv[1] if len(sys.argv)>1 else 'dist/Jasper-Shaders-v1.5.8-Iris.zip'),'shaders/composite4.fsh')
def setup(w,h):
    global W,H,tex
    W,H=w,h
    glViewport(0,0,w,h)
    glBindFramebuffer(GL_FRAMEBUFFER,glGenFramebuffers(1))
    tex=glGenTextures(7)
    for i,t in enumerate(tex):
        glActiveTexture(GL_TEXTURE0+i)
        glBindTexture(GL_TEXTURE_2D,t)
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST)
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST)
        data=np.zeros((h,w,4),np.float32)
        if i==1:data[:]=.25
        if i in (4,6):data[:]=[.5,2,w,h]
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA32F if i in (4,6) else GL_RGBA16F,w,h,0,GL_RGBA,GL_FLOAT,data)
    glDrawBuffers(3,[GL_COLOR_ATTACHMENT0+i for i in range(3)])
    for p in (new,old,off):
        glUseProgram(p)
        for name,val in [('viewWidth',w),('viewHeight',h)]:glUniform1f(glGetUniformLocation(p,name),val)
        for name in ['gbufferModelViewInverse','gbufferPreviousModelView','gbufferProjectionInverse','gbufferPreviousProjection']:
            glUniformMatrix4fv(glGetUniformLocation(p,name),1,False,np.eye(4,dtype=np.float32))
        for name,i in [('colortex0',0),('depthtex0',1),('depthtex1',1),('depthtex2',1)]:
            glUniform1i(glGetUniformLocation(p,name),i)
def upload(a,i=1):
    glActiveTexture(GL_TEXTURE0+i)
    glTexSubImage2D(GL_TEXTURE_2D,0,0,0,W,H,GL_RED,GL_FLOAT,np.ascontiguousarray(a,np.float32))
def scene(a,i=0):
    glActiveTexture(GL_TEXTURE0+i)
    glTexSubImage2D(GL_TEXTURE_2D,0,0,0,W,H,GL_RGB,GL_FLOAT,np.ascontiguousarray(a,np.float32))
def draw(p,frame,speed,repeat=1):
    glUseProgram(p)
    glUniform3f(glGetUniformLocation(p,'cameraPosition'),2*speed/W,0,0)
    glUniform1i(glGetUniformLocation(p,'frameCounter'),frame)
    i=3+2*(frame%2)
    for name,j in [('colortex5',i),('colortex6',i+1)]:glUniform1i(glGetUniformLocation(p,name),j)
    for k,j in enumerate([2,8-i,9-i]):
        glFramebufferTexture2D(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0+k,GL_TEXTURE_2D,tex[j],0)
    assert glCheckFramebufferStatus(GL_FRAMEBUFFER)==GL_FRAMEBUFFER_COMPLETE
    for _ in range(repeat):glRectf(-1,-1,1,1)
    if repeat==1:
        return np.frombuffer(glReadPixels(0,0,W,H,GL_RED,GL_FLOAT),np.float32).reshape(H,W)
setup(256,128)
y,x=np.mgrid[:H,:W]
def pattern(x,y):
    return .05+.85*np.where(y<64,(y-.47*x)%14<6,((x+.38*y)%6<2.1)&((y-.22*x)%5<3.6))
def rgb(a):return np.repeat(a[:,:,None],3,axis=2)
scene(rgb(pattern(x,y)))
assert np.max(abs(draw(off,1,0)-pattern(x,y)))<.001
sequence=np.array([(1,-3),(-1,3),(3,7),(-3,-7),(5,1),(-5,-1),(7,-5),(-7,5)])/16
for speed in (0,.35,3.6,12.25):
    errors=[[],[]]
    refs={}
    for k,p in enumerate([old,new]):
        for frame in range(1,33):
            xx=x+frame*speed
            dx,dy=sequence[frame%8]*k
            scene(rgb(pattern(xx-dx,y-dy)))
            result=draw(p,frame,speed)
            if frame>8:
                if k==0:refs[frame]=sum(pattern(xx+u,y+v) for u in np.arange(-.4375,.5,.125) for v in np.arange(-.4375,.5,.125))/64
                errors[k].append((result-refs[frame])[4:-4,16:-16])
    print(speed,'px/frame, RMS error vs 8x8 coverage, old/new',*[round(float(np.mean(np.square(e))**.5),5) for e in errors])
    print('Frame-to-frame RMS change in error, old/new',*[round(float(np.mean(np.diff(e,axis=0)**2)**.5),5) for e in errors])
scene(rgb((x>=128)*.85+.05))
assert np.max(abs(draw(new,1,0)[:,130:]-.9))<.001
for f in range(1,9):draw(new,f,0)
scene(rgb(pattern(x,y)))
stale=draw(new,12,0)
fresh=draw(new,20,0)
assert np.max(abs(stale-fresh))<.001
draw(new,1,0)
scene(rgb(pattern(x+.8,y)))
assert np.max(abs(draw(new,2,0)-draw(new,10,0)))>.01
draw(new,1,0)
scene(rgb(pattern(x,y)))
upload(np.full(x.shape,.125))
assert np.max(abs(draw(new,2,0)-draw(new,10,0)))<.001
print('Off, straight edge, stale history and depth mismatch passed')
for f in range(1,9):draw(new,f,0)
scene(rgb(np.full(x.shape,.2)))
assert np.max(abs(draw(new,9,0)-.2))<.001
setup(1920,1080)
y,x=np.mgrid[:H,:W]
if len(sys.argv)>2:
    from PIL import Image
    image=np.asarray(Image.open(sys.argv[2]).convert('RGB'))/255.
    source=np.tile(image,((H+image.shape[0]-1)//image.shape[0],(W+image.shape[1]-1)//image.shape[1],1))[:H,:W]**2.2
else:source=rgb(pattern(x,y%128))
scene(source)
q=int(glGenQueries(1)[0])
for speed in (0,3.6):
    scene(np.roll(source,round(speed),axis=1),3)
    times={old:[],new:[]}
    for trial in range(18):
        for p in ([old,new] if trial%2 else [new,old]):
            glBeginQuery(GL_TIME_ELAPSED,q)
            draw(p,2,speed,30)
            glEndQuery(GL_TIME_ELAPSED)
            times[p].append(glGetQueryObjectuiv(q,GL_QUERY_RESULT)/30e6)
    print(speed,'px/frame, 1080p GPU ms old/new',*[round(float(np.median(times[p][6:])),4) for p in (old,new)])
glfw.terminate()
