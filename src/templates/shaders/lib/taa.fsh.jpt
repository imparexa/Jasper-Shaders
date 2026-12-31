#include "/lib/common.glsl"
@@JASPER CASE iris,macos
uniform sampler2D colortex0,colortex5,colortex6,depthtex0,depthtex1,depthtex2;
uniform mat4 gbufferPreviousModelView,gbufferPreviousProjection;
@@JASPER CASE optifine
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform sampler2D colortex0;
uniform sampler2D colortex5;
uniform sampler2D colortex6;
uniform sampler2D depthtex0;
uniform sampler2D depthtex1;
uniform sampler2D depthtex2;
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform mat4 gbufferPreviousModelView;
uniform mat4 gbufferPreviousProjection;
@@JASPER END
uniform vec3 previousCameraPosition;
in vec2 texcoord;
/*
const int colortex5Format = RGBA16F;
const int colortex6Format = RGBA32F;
*/
const bool colortex5Clear = false;
const bool colortex6Clear = false;
/* RENDERTARGETS: 0,5,6 */
layout(location=0) out vec4 resolved;
layout(location=1) out vec4 history;
layout(location=2) out vec4 historyInfo;
// Cubic history avoids accumulating bilinear blur during a slow pan.
// Fetch explicitly because loader filtering differs between renderers.
vec4 cubicWeights(float t) {
    float a=0.46*t*(1.0-t);
    return vec4(-a*(1.0-t),1.0-t+a*(2.0-3.0*t),t+a*(3.0*t-1.0),-a*t);
}
vec3 readHistory(vec2 uv) {
    vec2 p=uv*vec2(viewWidth,viewHeight)-0.5;
    ivec2 q=ivec2(floor(p));
    vec2 f=fract(p);
    ivec2 hi=textureSize(colortex5,0)-1;
    vec4 wx=cubicWeights(f.x),wy=cubicWeights(f.y);
    vec3 sum=vec3(0.0);
    float total=0.0;
    for(int y=0;y<4;y++) for(int x=0;x<4;x++) {
        if((x==0 || x==3) && (y==0 || y==3)) continue;
        float w=wx[x]*wy[y];
        sum+=w*texelFetch(colortex5,clamp(q+ivec2(x-1,y-1),ivec2(0),hi),0).rgb;
        total+=w;
    }
    return sum/total;
}
// Compress highlights before filtering so a single bright texel cannot
// dominate the entire footprint. Invert once, before writing linear history.
vec3 compressAA(vec3 c) {
    c=max(c,vec3(0.0));
    return c/(1.0+0.15*luma(c));
}
vec3 currentPixel(ivec2 p) {
    return compressAA(texelFetch(colortex0,clamp(p,ivec2(0),textureSize(colortex0,0)-1),0).rgb);
}
vec3 reconstruct(ivec2 p,vec2 shift,out vec3 lo,out vec3 hi,out float detail) {
    vec3 c=currentPixel(p);
    vec3 n=currentPixel(p+ivec2(0,1)),s=currentPixel(p-ivec2(0,1));
    vec3 e=currentPixel(p+ivec2(1,0)),w=currentPixel(p-ivec2(1,0));
    vec3 ne=currentPixel(p+ivec2(1,1)),sw=currentPixel(p-ivec2(1,1));
    vec3 nw=currentPixel(p+ivec2(-1,1)),se=currentPixel(p-ivec2(-1,1));
    vec3 avg=(n+s+e+w)*0.25;
    vec3 mean=(avg*4.0+c+ne+nw+se+sw)/9.0;
    vec3 second=(n*n+s*s+e*e+w*w+c*c+ne*ne+nw*nw+se*se+sw*sw)/9.0;
    vec3 sigma=sqrt(max(second-mean*mean,vec3(0.0)));
    // Include diagonals so a narrow snow band crossing a corner survives
    // until the next sample. Uniform patches still clip history exactly.
    vec3 radius=1.55*TAA_CLAMP*sigma;
    vec3 lower=min(min(ne,sw),min(nw,se));
    vec3 upper=max(max(ne,sw),max(nw,se));
    lo=max(mean-radius,min(lower,min(c,min(min(n,s),min(e,w)))));
    hi=min(mean+radius,max(upper,max(c,max(max(n,s),max(e,w)))));
    detail=smoothstep(0.07,0.42,luma(sigma)/max(luma(mean),0.025));
    // Reconstruct toward the unshifted pixel centre. Only the current
    // colour moves. History always lives on a fixed output grid.
    vec2 f=abs(shift)*0.48;
    vec3 horizontal=shift.x>0.0?e:w;
    vec3 vertical=shift.y>0.0?n:s;
    vec3 diagonal=shift.x>0.0?(shift.y>0.0?ne:se):(shift.y>0.0?nw:sw);
    vec3 filtered=mix(mix(c,horizontal,f.x),mix(vertical,diagonal,f.x),f.y);
    float isolated=smoothstep(0.32,0.90,abs(luma(c-avg))/max(luma(hi-lo),0.015));
    return mix(filtered,avg,TAA_EDGE_STRENGTH*isolated*0.38);
}
void main() {
    vec2 size=vec2(viewWidth,viewHeight);
    vec2 pixel=1.0/size;
    float d=texture(depthtex0,texcoord).r;
    bool sky=d>=1.0;
    float opaque=texture(depthtex1,texcoord).r;
    bool hand=texture(depthtex2,texcoord).r>opaque+0.00001 && abs(d-opaque)<0.00001;
    vec3 vp=stableViewPosition(texcoord,d);
    float z=sky?0.0:max(-vp.z,0.0001);
    float storedZ=hand?-z:z;
#if TAA == 1
    vec3 lo,hi;
    float detail;
    vec3 current=reconstruct(ivec2(gl_FragCoord.xy),taaShift()*size,lo,hi,detail);
    lo=min(lo,current);hi=max(hi,current);
    vec3 result=current;
    vec4 oldView;
    if(sky) oldView=gbufferPreviousModelView*vec4(mat3(gbufferModelViewInverse)*vp,0.0);
    else oldView=gbufferPreviousModelView*vec4((gbufferModelViewInverse*vec4(vp,1.0)).xyz+(cameraPosition-previousCameraPosition),1.0);
    vec4 oldClip=gbufferPreviousProjection*oldView;
    vec2 oldUV=oldClip.xy/max(oldClip.w,0.00001)*0.5+0.5;
    // Held items are camera relative; world reprojection would smear them.
    if(hand) oldUV=texcoord;
    // History is already on the stable grid: never add previous jitter here.
    bool valid=frameCounter>1 && oldClip.w>0.0
        && all(greaterThanEqual(oldUV,pixel*0.5)) && all(lessThanEqual(oldUV,1.0-pixel*0.5))
        && length(cameraPosition-previousCameraPosition)<8.0;
    ivec2 coord=clamp(ivec2(oldUV*vec2(viewWidth,viewHeight)),ivec2(0),textureSize(colortex6,0)-1);
    vec4 info=texelFetch(colortex6,coord,0);
    // Frame stamp, dimensions and immersion state invalidate stale/uninitialised history.
    valid=valid && info.y==float(frameCounter) && info.z==viewWidth+float(isEyeInWater)*0.25 && info.w==viewHeight;
    float expected=sky?0.0:(hand?-z:max(-oldView.z,0.0001));
    float motion=length((oldUV-texcoord)*size);
    bool depthMatch=(sky && info.x==0.0) || (!sky && info.x*expected>0.0
        && abs(info.x-expected)<max(0.04,abs(expected)*0.025));
    // On thin silhouettes successive samples can legitimately land on
    // different layers. Only keep bounded colour for distant mixed pixels.
    bool mixedEdge=!hand && info.x>=0.0 && (sky || z>3.0)
        && (info.x==0.0 || info.x>3.0) && length(cameraPosition-previousCameraPosition)<0.75;
    if(valid && (depthMatch || mixedEdge)) {
        vec3 previous=motion<0.015?texelFetch(colortex5,coord,0).rgb:readHistory(oldUV);
        vec3 old=compressAA(previous);
        float stillness=1.0-smoothstep(0.02,0.65,motion);
        // Soften the clamp at stationary contrast edges. A hard clamp
        // amplifies small changes in the set of visible leaf texels.
        vec3 bounded=clamp(old,lo,hi);
        old=mix(bounded,old,0.78*detail*stillness);
        float weight=mix(TAA_BLEND*0.96,0.97,stillness);
        weight*=1.0-0.075*sat(motion/32.0);
        if(!depthMatch) weight*=mix(0.88,1.0,stillness);
        if(hand) weight=min(weight,0.65);
        result=mix(current,old,weight);
    }
    result/=max(1.0-0.15*luma(result),0.0001);
#else
    vec3 result=texture(colortex0,texcoord).rgb;
#endif
    resolved=vec4(max(result,vec3(0.0)),1.0);
    history=resolved;
    historyInfo=vec4(storedZ,float(frameCounter+1),viewWidth+float(isEyeInWater)*0.25,viewHeight);
}
