#ifndef JASPER_WATER
#define JASPER_WATER
#include "/lib/atmosphere.glsl"
#ifndef JASPER_TRACE_ONLY
@@JASPER CASE iris,macos
uniform sampler2D colortex4, depthtex1;
@@JASPER CASE optifine
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform sampler2D colortex4;
uniform sampler2D depthtex1;
@@JASPER END
// Smooth value noise with analytic horizontal derivatives. Different time
// slices interpolate continuously; no per-frame random values or sine waves.
float waterHash(vec3 cell) {
    cell=fract(cell*vec3(0.1031,0.1030,0.0973));
    cell+=dot(cell,cell.yxz+33.33);
    return fract((cell.x+cell.y)*cell.z)*2.0-1.0;
}
vec3 waterNoiseSlice(vec2 p,float slice) {
    vec2 cell=floor(p),f=fract(p);
    vec2 u=f*f*f*(f*(f*6.0-15.0)+10.0);
    vec2 du=30.0*f*f*(f-1.0)*(f-1.0);
    float a=waterHash(vec3(cell,slice));
    float b=waterHash(vec3(cell+vec2(1.0,0.0),slice));
    float c=waterHash(vec3(cell+vec2(0.0,1.0),slice));
    float d=waterHash(vec3(cell+vec2(1.0),slice));
    float crossTerm=a-b-c+d;
    return vec3(a+(b-a)*u.x+(c-a)*u.y+crossTerm*u.x*u.y,
                du.x*((b-a)+crossTerm*u.y),
                du.y*((c-a)+crossTerm*u.x));
}
vec3 waterNoise(vec2 p,float time) {
    float slice=floor(time),f=fract(time);
    float blend=f*f*f*(f*(f*6.0-15.0)+10.0);
    return mix(waterNoiseSlice(p,slice),waterNoiseSlice(p,slice+1.0),blend);
}
vec3 waveNormal(vec3 worldPos,vec3 geometricNormal) {
#if WATER_QUALITY == 0
    return geometricNormal;
#else
    vec3 surfaceNormal=worldDirection(geometricNormal);
    float level=smoothstep(0.65,0.95,abs(surfaceNormal.y));
    vec3 sideTangent=safeNormalize(cross(vec3(0.0,1.0,0.0),surfaceNormal));
    // A vertical face needs a vertical flow coordinate; xz alone freezes it
    // along its height. Advect detail downwards along the stream.
    vec2 sideUV=vec2(dot(worldPos,sideTangent),worldPos.y+frameTimeCounter*1.6);
    vec2 p=mix(sideUV,worldPos.xz,level);
    float t=frameTimeCounter;
    vec2 gradient=vec2(0.0);
    float footprint=max(length(dFdx(p)),length(dFdy(p)));
    mat2 rotation=mat2(0.8,0.6,-0.6,0.8);
    mat2 orientation=mat2(1.0);
    for(int i=0;i<WATER_QUALITY+1;i++) {
        float octave=float(i);
        float frequency=0.65*pow(2.03,octave);
        // This and all higher octaves have exactly zero filter weight.
        if(frequency*footprint>=2.5) break;
        // Rotate every octave, offset its seed, and advect at a distinct speed.
        // The third noise coordinate changes shape as well as moving the field.
        vec2 drift=vec2(0.17,-0.11)*(1.0+0.29*octave);
        vec2 q=orientation*p*frequency+drift*t+vec2(19.17,47.73)*octave;
        vec3 sampleNoise=waterNoise(q,t*(0.12+0.037*octave)+octave*13.7);
        // Small slopes preserve recognisable reflections; fine octaves add
        // ripples without creating alternating mirror and matte facets.
        float amplitude=0.055/pow(3.6,octave);
        float filterWeight=1.0-smoothstep(0.7,2.5,frequency*footprint);
        gradient+=transpose(orientation)*sampleNoise.yz*frequency*amplitude*filterWeight;
        orientation=rotation*orientation;
    }
    vec3 n=worldDirection(geometricNormal);
    // Normal/refraction animation leaves shoreline geometry and depth intact.
    vec3 lakePerturbation=vec3(-gradient.x,0.0,-gradient.y)*abs(n.y);
    vec3 streamPerturbation=(-sideTangent*gradient.x-vec3(0.0,1.0,0.0)*gradient.y)*0.4;
    n=safeNormalize(n+mix(streamPerturbation,lakePerturbation,level)*WATER_WAVES);
    return safeNormalize(mat3(gbufferModelView)*n);
#endif
}
#endif
// Transparent surfaces use the opaque copy; deferred ice reads the current
// opaque scene before the ping-pong swap. Both use identical jitter and hits.
vec3 sceneReflection(vec3 vp,vec3 n,float skyAccess,sampler2D sceneColor,sampler2D sceneDepth) {
    vec3 ray=reflect(safeNormalize(vp),n);
    // An off-screen reflection is not evidence of open sky. Use the
    // surface skylight to suppress the sky fallback inside caves/rooms.
    // Actual screen-space hits retain their own lighting, including torches.
    vec3 fallback=atmosphere(worldDirection(ray))*skyAccess;
    // Use the rendered sky (including clouds) where its direction is visible.
    // Project a direction, not a point on the surface or a marching position.
    vec4 skyClip=gbufferProjection*vec4(ray,0.0);
    if(skyClip.w>0.0) {
        vec2 skyUV=skyClip.xy/skyClip.w*0.5+0.5+taaShift();
        if(all(greaterThan(skyUV,vec2(0.001))) && all(lessThan(skyUV,vec2(0.999)))) {
            if(texture(sceneDepth,skyUV).r>=0.999999) {
                float edge=min(min(skyUV.x,skyUV.y),min(1.0-skyUV.x,1.0-skyUV.y));
                fallback=mix(fallback,texture(sceneColor,skyUV).rgb*skyAccess,smoothstep(0.0,0.08,edge));
            }
        }
    }
#if REFLECTION_QUALITY > 0
@@JASPER CASE iris,optifine
@@JASPER CASE macos
    #if REFLECTION_STEP_LIMIT > 0
    const int steps=min(REFLECTION_QUALITY*32,REFLECTION_STEP_LIMIT);
#else
@@JASPER END
    const int steps=REFLECTION_QUALITY*32;
@@JASPER CASE iris,optifine
@@JASPER CASE macos
#endif
@@JASPER END
    vec3 start=vp+n*0.04;
    float previousDelta=-1.0;
    float previousTravel=0.0;
    for(int i=0;i<steps;i++) {
        float fraction=float(i+1)/float(steps);
        float travel=0.08+80.0*fraction*fraction;
        vec3 q=start+ray*travel;
        vec4 clip=gbufferProjection*vec4(q,1.0);
        if(clip.w<=0.0) break;
        vec2 uv=clip.xy/clip.w*0.5+0.5+taaShift();
        if(any(lessThan(uv,vec2(0.001)))||any(greaterThan(uv,vec2(0.999)))) break;
        float d=texelFetch(sceneDepth,ivec2(uv*vec2(viewWidth,viewHeight)),0).r;
        vec3 scene=viewPosition(uv,d);
        float delta=scene.z-q.z;
        if(d<0.999999 && delta>0.0 && previousDelta<0.0) {
            // Refine every front-to-back crossing before testing thickness.
            // Testing the coarse overshoot first discarded real hits and left
            // bright sky-shaped holes in dark reflected trees and hills.
            float lo=previousTravel,hi=travel;
            for(int j=0;j<8;j++) {
                float mid=(lo+hi)*0.5;
                vec3 r=start+ray*mid;
                vec4 rc=gbufferProjection*vec4(r,1.0);
                vec2 ru=rc.xy/rc.w*0.5+0.5+taaShift();
                float rz=viewPosition(ru,texelFetch(sceneDepth,ivec2(clamp(ru,vec2(0.0),vec2(0.999999))*vec2(viewWidth,viewHeight)),0).r).z;
                if(rz>r.z) hi=mid; else lo=mid;
            }
            vec4 hit=gbufferProjection*vec4(start+ray*((lo+hi)*0.5),1.0);
            vec2 hu=hit.xy/hit.w*0.5+0.5+taaShift();
            // Reject discontinuity crossings at silhouettes instead of reflecting a
            // distant block through a foreground edge.
            vec3 hitRay=start+ray*((lo+hi)*0.5);
            float hitDepth=texelFetch(sceneDepth,ivec2(clamp(hu,vec2(0.0),vec2(0.999999))*vec2(viewWidth,viewHeight)),0).r;
            float hitError=abs(viewPosition(hu,hitDepth).z-hitRay.z);
            if(hitDepth>=0.999999 || hitError>0.12+travel*0.008) {
                previousDelta=delta; previousTravel=travel;
                continue;
            }
            float border=min(min(hu.x,hu.y),min(1.0-hu.x,1.0-hu.y));
            float weight=smoothstep(0.0,0.06,border)*(1.0-smoothstep(40.0,100.0,travel));
            return mix(fallback,texture(sceneColor,hu).rgb,weight);
        }
        previousDelta=delta;previousTravel=travel;
    }
#endif
    return fallback;
}
#ifndef JASPER_TRACE_ONLY
vec3 waterReflection(vec3 vp,vec3 n,float skyAccess) {
    return sceneReflection(vp,n,skyAccess,colortex4,depthtex1);
}
#endif
#endif
