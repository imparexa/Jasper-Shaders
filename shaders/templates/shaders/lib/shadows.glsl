#ifndef JASPER_SHADOWS
#define JASPER_SHADOWS
#include "/lib/common.glsl"
@@JASPER CASE iris
uniform sampler2D shadowtex0,shadowtex1,shadowcolor0;
vec3 shadowTexelTransmission(ivec2 pixel,float depth) {
    ivec2 size=textureSize(shadowtex0,0);
    if(any(lessThan(pixel,ivec2(0))) || any(greaterThanEqual(pixel,size))) return vec3(0.0);
    float front=step(depth,texelFetch(shadowtex0,pixel,0).r);
    if(front==1.0) return vec3(1.0);
    float opaque=step(depth,texelFetch(shadowtex1,pixel,0).r);
    if(opaque==0.0) return vec3(0.0);
    vec3 tint=texelFetch(shadowcolor0,pixel,0).rgb;
    return mix(tint*opaque,vec3(1.0),front);
}
// Rays and GI must not amplify a single clear texel beside an opaque silhouette.
// Keep the whole 2x2 footprint occluded when any of its samples is blocked.
vec3 conservativeShadowTransmission(vec3 q) {
    ivec2 pixel=ivec2(floor(q.xy*vec2(textureSize(shadowtex0,0))-0.5));
    vec3 result=vec3(1.0);
    for(int i=0;i<4;i++)
        result=min(result,shadowTexelTransmission(pixel+ivec2(i&1,i>>1),q.z));
    return result;
}
float shadowDepthBias(float worldBias) {
    // Projection z is compressed by 0.5 and remapped from NDC to [0,1].
    return abs(shadowProjection[2][2])*0.25*worldBias;
}
@@JASPER CASE optifine
uniform sampler2D shadowtex0;
@@JASPER CASE macos
uniform sampler2D shadowtex0,shadowtex1,shadowcolor0;
vec3 shadowTexelTransmission(ivec2 pixel,float depth) {
    ivec2 size=textureSize(shadowtex0,0);
    if(any(lessThan(pixel,ivec2(0))) || any(greaterThanEqual(pixel,size))) return vec3(0.0);
    float front=step(depth,texelFetch(shadowtex0,pixel,0).r);
    if(front==1.0) return vec3(1.0);
    float opaque=step(depth,texelFetch(shadowtex1,pixel,0).r);
    if(opaque==0.0) return vec3(0.0);
    vec3 tint=texelFetch(shadowcolor0,pixel,0).rgb;
    return mix(tint*opaque,vec3(1.0),front);
}
// Rays and GI must not amplify a single clear texel beside an opaque silhouette.
// Keep the whole 2x2 footprint occluded when any of its samples is blocked.
vec3 conservativeShadowTransmission(vec3 q) {
    ivec2 pixel=ivec2(floor(q.xy*vec2(textureSize(shadowtex0,0))-0.5));
    vec3 result=vec3(1.0);
    for(int i=0;i<4;i++)
        result=min(result,shadowTexelTransmission(pixel+ivec2(i&1,i>>1),q.z));
    return result;
}
float shadowDepthBias(float worldBias) {
    // Projection z is compressed by 0.5 and remapped from NDC to [0,1].
    return abs(shadowProjection[2][2])*0.25*worldBias;
}
@@JASPER END
// The same radial warp is used by both shadow rasterization and lookup.
vec3 distortShadow(vec3 p) {
    p.xy/=0.18+0.82*length(p.xy);
    p.z*=0.5;
    return p;
}
@@JASPER CASE iris
// Compare each depth before blending visibility: interpolating depth itself
// leaks sunlight across hills. Correct every texel to the receiver plane.
vec3 filteredShadowTap(vec2 uv, float depth, vec2 receiver, vec2 slope) {
    vec2 size=vec2(textureSize(shadowtex0,0));
    vec2 texel=uv*size-0.5;
    ivec2 base=ivec2(floor(texel));
    vec2 f=fract(texel);
    vec3 sum=vec3(0.0);
    for(int j=0;j<4;j++) {
        ivec2 corner=ivec2(j&1,j>>1);
        ivec2 pixel=base+corner;
        vec2 warped=(vec2(pixel)+0.5)/size*2.0-1.0;
        // The inverse radial warp has a singularity outside its valid disk.
        // Do not let border taps extrapolate a receiver plane across the map.
        float inverseWarp=1.0-0.82*length(warped);
        if(inverseWarp<=0.001) continue;
        vec2 unwarped=warped*0.18/inverseWarp;
        // A receiver plane is only local. Unbounded correction can move a
        // comparison through a nearby caster, especially on grazing tree faces
        // and low-resolution terrain. Bound both directions in world units.
        float correctionLimit=shadowDepthBias(0.125);
        float correction=clamp(dot(slope,unwarped-receiver),
            -correctionLimit,correctionLimit);
        float tapDepth=depth+correction;
        vec2 weight=mix(vec2(1.0)-f,f,vec2(corner));
        sum+=shadowTexelTransmission(pixel,tapDepth)*weight.x*weight.y;
    }
    return sum;
}
// Evaluate the same separable tent directly on integer texels. This removes
// the normalized-UV packing, divisions and four-corner unpacking per footprint.
// GI retains filteredShadowTap above; surface footprint and plane bias are unchanged.
vec3 fullShadowFilter(vec2 uv, float depth, vec2 receiver, vec2 slope) {
#if SHADOW_SAMPLES <= 4
    const int radius=3;
#else
    const int radius=4;
#endif
    vec2 size=vec2(textureSize(shadowtex0,0));
    vec2 texel=uv*size-0.5;
    ivec2 base=ivec2(floor(texel));
    vec2 phase=fract(texel);
    vec2 invSize=1.0/size;
    float correctionLimit=shadowDepthBias(0.125);
    vec3 sum=vec3(0.0);
    for(int y=1-radius;y<=radius;y++) {
        float wy=max(0.0,float(radius)-abs(float(y)-phase.y));
        for(int x=1-radius;x<=radius;x++) {
            float wx=max(0.0,float(radius)-abs(float(x)-phase.x));
            if(wx*wy==0.0) continue;
            ivec2 pixel=base+ivec2(x,y);
            vec2 warped=(vec2(pixel)+0.5)*invSize*2.0-1.0;
            float inverseWarp=1.0-0.82*length(warped);
            if(inverseWarp<=0.001) continue;
            vec2 unwarped=warped*0.18/inverseWarp;
            float correction=clamp(dot(slope,unwarped-receiver),
                -correctionLimit,correctionLimit);
            sum+=shadowTexelTransmission(pixel,depth+correction)*(wx*wy);
        }
    }
    return sum/float(radius*radius*radius*radius);
}
// A single unbiased texel choice from each 2x2 group of the SAME tent.
// The existing TAA accumulates changing choices; no history images or passes added.
#if SHADOW_FILTER_MODE == 1 && TAA == 1 && !defined JASPER_SHADOW_VERTEX && !defined JASPER_SHADOW_COMPUTE
vec2 shadowSampleSequence(ivec2 group) {
    // Per-pixel/per-group scrambling with a low-discrepancy frame sequence.
    // Avoid sine hashes and keep the frame conversion bounded for long sessions.
    vec3 p=fract(vec3(gl_FragCoord.xy+vec2(group)*vec2(17.0,31.0),
                     gl_FragCoord.x+gl_FragCoord.y)*vec3(0.1031,0.1030,0.0973));
    p+=dot(p,p.yzx+33.33);
    vec2 seed=fract((p.xx+p.yz)*p.zy);
    float frame=float(frameCounter%4096);
    return fract(seed+frame*vec2(0.754877666,0.569840296));
}
vec3 temporalShadowFilter(vec2 uv, float depth, vec2 receiver, vec2 slope) {
#if SHADOW_SAMPLES <= 4
    const int radius=3;
#else
    const int radius=4;
#endif
    vec2 size=vec2(textureSize(shadowtex0,0));
    vec2 texel=uv*size-0.5;
    ivec2 base=ivec2(floor(texel));
    vec2 phase=fract(texel);
    vec2 invSize=1.0/size;
    float correctionLimit=shadowDepthBias(0.125);
    vec3 sum=vec3(0.0);
    for(int y=0;y<radius;y++) {
        int oy=1-radius+2*y;
        float wy0=max(0.0,float(radius)-abs(float(oy)-phase.y));
        float wy1=max(0.0,float(radius)-abs(float(oy+1)-phase.y));
        float wy=wy0+wy1;
        for(int x=0;x<radius;x++) {
            int ox=1-radius+2*x;
            float wx0=max(0.0,float(radius)-abs(float(ox)-phase.x));
            float wx1=max(0.0,float(radius)-abs(float(ox+1)-phase.x));
            float wx=wx0+wx1;
            vec2 sequence=shadowSampleSequence(ivec2(x,y));
            // Sampling by weight makes E[group result] equal the full 2x2 sum.
            ivec2 corner=ivec2(sequence.x<wx1/wx?1:0,sequence.y<wy1/wy?1:0);
            ivec2 pixel=base+ivec2(ox,oy)+corner;
            vec2 warped=(vec2(pixel)+0.5)*invSize*2.0-1.0;
            float inverseWarp=1.0-0.82*length(warped);
            if(inverseWarp<=0.001) continue;
            vec2 unwarped=warped*0.18/inverseWarp;
            float correction=clamp(dot(slope,unwarped-receiver),
                -correctionLimit,correctionLimit);
            sum+=shadowTexelTransmission(pixel,depth+correction)*(wx*wy);
        }
    }
    return sum/float(radius*radius*radius*radius);
}
#endif
vec3 softShadowFilter(vec2 uv, float depth, vec2 receiver, vec2 slope) {
#if SHADOW_FILTER_MODE == 2
    // Diagnosis only: surface visibility is white. Shadow maps, GI and shafts
    // still run, so this measures surface filtering rather than all shadow work.
    return vec3(1.0);
#elif SHADOW_FILTER_MODE == 1 && TAA == 1 && !defined JASPER_SHADOW_VERTEX && !defined JASPER_SHADOW_COMPUTE
    if(frameCounter>1) return temporalShadowFilter(uv,depth,receiver,slope);
#endif
    // First frames, TAA off, vertex and compute consumers keep the reference path.
    return fullShadowFilter(uv,depth,receiver,slope);
}
vec3 shadowTransmission(vec3 viewPos, vec3 normal) {
@@JASPER CASE optifine
float shadowVisibility(vec3 viewPos, vec3 normal) {
@@JASPER CASE macos
vec3 shadowTransmission(vec3 viewPos, vec3 normal) {
@@JASPER END
#if defined NETHER || defined END
@@JASPER CASE iris,macos
    return vec3(1.0);
@@JASPER CASE optifine
    return 1.0;
@@JASPER END
#else
    vec3 relative=(gbufferModelViewInverse*vec4(viewPos,1.0)).xyz;
    float range=length(relative);
@@JASPER CASE iris,macos
    if(range>=shadowDistance) return vec3(1.0);
@@JASPER CASE optifine
    if(range>=shadowDistance) return 1.0;
@@JASPER END
    vec3 nw=worldDirection(normal);
    // Normal offset scales with texel footprint instead of fixed depth bias.
    float footprint=2.0*shadowDistance/float(shadowMapResolution);
@@JASPER CASE iris,macos
    // A large render distance must not push the receiver through a block edge.
    vec3 biased=relative+nw*min(footprint*0.35,0.08);
@@JASPER CASE optifine
    vec3 biased=relative+nw*footprint*0.45;
@@JASPER END
    vec4 clip=shadowProjection*shadowModelView*vec4(biased,1.0);
    vec3 q=distortShadow(clip.xyz/clip.w)*0.5+0.5;
@@JASPER CASE iris
    if(any(lessThanEqual(q,vec3(0.002))) || any(greaterThanEqual(q,vec3(0.998)))) return vec3(1.0);
    q.z-=shadowDepthBias(0.025);
    vec3 lightNormal=mat3(shadowModelView)*nw;
    // Receiver-plane correction keeps PCF taps on the same sloping surface.
    // This avoids needing a large bias that also erases shadows at block edges.
    float nz=lightNormal.z;
    nz=(nz<0.0?-1.0:1.0)*max(abs(nz),0.05);
    vec2 depthSlope=-lightNormal.xy/nz*shadowProjection[2][2]
        /vec2(shadowProjection[0][0],shadowProjection[1][1])*0.25;
    vec3 result=softShadowFilter(q.xy,q.z,clip.xy/clip.w,depthSlope);
    return mix(result,vec3(1.0),smoothstep(shadowDistance*0.78,shadowDistance,range));
@@JASPER CASE optifine
    if(any(lessThanEqual(q,vec3(0.002))) || any(greaterThanEqual(q,vec3(0.998)))) return 1.0;
    q.z-=0.00012;
    float result=0.0;
    for(int i=0;i<SHADOW_SAMPLES;i++) {
        float angle=float(i)*2.39996323;
        float radius=sqrt((float(i)+0.5)/float(SHADOW_SAMPLES))*1.7;
#if SHADOW_SAMPLES == 1
        radius=0.0;
#endif
        vec2 tap=q.xy+vec2(cos(angle),sin(angle))*radius/float(shadowMapResolution);
        result+=step(q.z,texture(shadowtex0,tap).r);
    }
    result/=float(SHADOW_SAMPLES);
    return mix(result,1.0,smoothstep(shadowDistance*0.78,shadowDistance,range));
@@JASPER CASE macos
    if(any(lessThanEqual(q,vec3(0.002))) || any(greaterThanEqual(q,vec3(0.998)))) return vec3(1.0);
    q.z-=shadowDepthBias(0.015);
    vec3 lightNormal=mat3(shadowModelView)*nw;
    // Receiver-plane correction keeps PCF taps on the same sloping surface.
    // This avoids needing a large bias that also erases shadows at block edges.
    float nz=lightNormal.z;
    nz=(nz<0.0?-1.0:1.0)*max(abs(nz),0.05);
    vec2 depthSlope=-lightNormal.xy/nz*shadowProjection[2][2]
        /vec2(shadowProjection[0][0],shadowProjection[1][1])*0.25;
    vec3 result=vec3(0.0);
#if TAA == 1 && !defined JASPER_SHADOW_VERTEX
    // Interleaved-gradient sampling distributes the existing shadow taps over
    // a soft footprint. Existing TAA accumulates them; no extra shadow reads,
    // render targets, fullscreen passes, or shadow-map resolution increase.
    float sequence=float(frameCounter%64);
    vec2 seed=gl_FragCoord.xy+vec2(5.588238,5.588238)*sequence;
    float angleSeed=fract(52.9829189*fract(dot(seed,vec2(0.06711056,0.00583715))));
    float radiusSeed=fract(52.9829189*fract(dot(seed+vec2(31.0,17.0),vec2(0.06711056,0.00583715))));
#endif
    for(int i=0;i<SHADOW_SAMPLES;i++) {
        float angle=float(i)*2.39996323;
        float radius=sqrt((float(i)+0.5)/float(SHADOW_SAMPLES))*1.7;
#if SHADOW_SAMPLES == 1
        radius=0.0;
#endif
#if TAA == 1 && !defined JASPER_SHADOW_VERTEX
        if(SHADOW_SOFTNESS>0.0) {
            angle=angleSeed*(2.0*PI)+float(i)*(2.0*PI/float(SHADOW_SAMPLES));
            radius=sqrt((float(i)+radiusSeed)/float(SHADOW_SAMPLES))*(1.2+SHADOW_SOFTNESS*1.3);
        }
#endif
        vec2 tap=q.xy+vec2(cos(angle),sin(angle))*radius/float(shadowMapResolution);
        vec2 size=vec2(textureSize(shadowtex0,0));
        ivec2 pixel=ivec2(floor(tap*size));
        vec2 warped=((vec2(pixel)+0.5)/size)*2.0-1.0;
        vec2 unwarped=warped*0.18/max(1.0-0.82*length(warped),0.001);
        float tapDepth=q.z+dot(depthSlope,unwarped-clip.xy/clip.w);
        result+=shadowTexelTransmission(pixel,tapDepth);
    }
    result/=float(SHADOW_SAMPLES);
    return mix(result,vec3(1.0),smoothstep(shadowDistance*0.78,shadowDistance,range));
@@JASPER END
#endif
}
@@JASPER CASE iris,macos
float shadowVisibility(vec3 vp,vec3 n) { return luma(shadowTransmission(vp,n)); }
@@JASPER CASE optifine
@@JASPER END
#endif
