#ifndef JASPER_SUNRAYS
#define JASPER_SUNRAYS
#include "/lib/shadows.glsl"

// Volumetric visibility is conservative: outside the shadow map is unknown,
// not sunlit. Unlike surface lighting, never fade missing shadows to white.
float raySunVisibility(vec4 clip,float distanceToCamera) {
    if(distanceToCamera>=shadowDistance*0.94) return 0.0;
    vec3 q=distortShadow(clip.xyz/clip.w)*0.5+0.5;
    if(any(lessThanEqual(q,vec3(0.003))) || any(greaterThanEqual(q,vec3(0.997)))) return 0.0;
@@JASPER CASE iris
    // No positive depth bias in air: scattering must not cross solid terrain.
    ivec2 size=textureSize(shadowtex0,0);
    ivec2 pixel=ivec2(floor(q.xy*vec2(size)-0.5));
    float visible=1.0;
    for(int i=0;i<4;i++) {
        ivec2 tap=pixel+ivec2(i&1,i>>1);
        if(any(lessThan(tap,ivec2(0))) || any(greaterThanEqual(tap,size))) return 0.0;
        visible=min(visible,step(q.z,texelFetch(shadowtex0,tap,0).r));
        if(visible==0.0) return 0.0;
    }
@@JASPER CASE optifine
    float visible=step(q.z-0.000035,texture(shadowtex0,q.xy).r);
@@JASPER CASE macos
    // No positive depth bias in air: scattering must not cross solid terrain.
    ivec2 size=textureSize(shadowtex0,0);
    ivec2 pixel=ivec2(floor(q.xy*vec2(size)-0.5));
    float visible=1.0;
    for(int i=0;i<4;i++) {
        ivec2 tap=pixel+ivec2(i&1,i>>1);
        if(any(lessThan(tap,ivec2(0))) || any(greaterThanEqual(tap,size))) return 0.0;
        visible=min(visible,step(q.z,texelFetch(shadowtex0,tap,0).r));
        if(visible==0.0) return 0.0;
    }
@@JASPER END
    return visible*(1.0-smoothstep(shadowDistance*0.76,shadowDistance*0.94,distanceToCamera));
}

vec3 sunRays(vec3 endpoint,vec2 screenPixel,float localSky) {
@@JASPER CASE iris,macos
#ifndef OVERWORLD
@@JASPER CASE optifine
#if !defined OVERWORLD || defined NETHER || defined END
@@JASPER END
    return vec3(0.0);
#else
    float daylightGate=smoothstep(0.02,0.14,sunDirection().y);
    daylightGate*=1.0-rainStrength*0.90;
    if(daylightGate<=0.0 || isEyeInWater>1) return vec3(0.0);
    bool underwater=isEyeInWater==1;
    // No solar shafts in enclosed, unlit underwater caves. Block/torch light
    // must not turn this gate on. Above water, map occlusion allows cave entrances.
    float waterAccess=underwater?smoothstep(0.01,0.35,localSky):1.0;
    if(waterAccess<=0.0) return vec3(0.0);
    float rayLength=min(length(endpoint),min(shadowDistance*0.90,underwater?24.0:48.0));
    if(rayLength<0.05) return vec3(0.0);
    vec3 direction=safeNormalize(endpoint);
    vec3 worldRay=worldDirection(direction);
    vec3 origin=gbufferModelViewInverse[3].xyz;
    float towardSun=max(dot(worldRay,sunDirection()),0.0);
    float phase=underwater?(0.35+0.65*pow(towardSun,6.0)):(0.22+0.78*pow(towardSun,8.0));
    // Static pixel stratification avoids frame-to-frame flicker. Existing TAA
    // smooths the fine sampling grain without adding projection jitter.
@@JASPER CASE iris,optifine
    const int raySteps=32;
@@JASPER CASE macos
    const int raySteps=SUNRAY_STEPS;
@@JASPER END
    float jitter=hash12(screenPixel+vec2(17.0,43.0));
    vec3 sum=vec3(0.0);
    // Transform the ray once; linearity preserves every world-space sample.
    vec4 shadowOrigin=shadowProjection*shadowModelView*vec4(origin,1.0);
    vec4 shadowRay=shadowProjection*shadowModelView*vec4(worldRay,0.0);
    vec3 light=sunDirection();
    for(int i=0;i<raySteps;i++) {
        float a=float(i)/float(raySteps);
        float b=float(i+1)/float(raySteps);
        float start=a*a*rayLength;
        float end=b*b*rayLength;
        float travel=mix(start,end,jitter);
        vec3 relative=origin+worldRay*travel;
        float visible=raySunVisibility(shadowOrigin+shadowRay*travel,length(relative));
        if(visible==0.0) continue;
        vec3 attenuation=vec3(exp(-travel*0.012));
        float density=0.00085;
        if(underwater) {
            // Absorb warm wavelengths faster along the view path. A restrained
            // world-space wave focus varies gently across the sun's direction,
            // so even open water has faint moving light columns.
            vec3 world=relative+cameraPosition;
            vec2 column=world.xz-light.xz*(world.y/max(light.y,0.15));
            float ripple=sin(dot(column,vec2(0.72,0.48))+frameTimeCounter*0.65)
                        *sin(dot(column,vec2(-0.35,0.83))-frameTimeCounter*0.48);
            float focus=0.70+0.30*pow(ripple*0.5+0.5,3.0);
            attenuation=exp(-travel*vec3(0.20,0.10,0.065));
            density=0.012*focus;
        }
        sum+=attenuation*visible*density*(end-start);
    }
    return sum*directColor()*phase*daylightGate*waterAccess;
#endif
}
#endif
