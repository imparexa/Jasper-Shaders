#include "/lib/common.glsl"
@@JASPER CASE iris,macos
uniform sampler2D colortex0,depthtex0,depthtex1,depthtex2;
uniform mat4 gbufferPreviousModelView,gbufferPreviousProjection;
@@JASPER CASE optifine
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform sampler2D colortex0;
uniform sampler2D depthtex0;
uniform sampler2D depthtex1;
uniform sampler2D depthtex2;
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform mat4 gbufferPreviousModelView;
uniform mat4 gbufferPreviousProjection;
@@JASPER END
uniform vec3 previousCameraPosition;
@@JASPER CASE iris,macos
uniform float centerDepthSmooth,frameTime;
@@JASPER CASE optifine
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform float centerDepthSmooth;
uniform float frameTime;
#ifndef NETHER
@@JASPER END
uniform ivec2 eyeBrightnessSmooth;
@@JASPER CASE iris,macos
@@JASPER CASE optifine
#endif
#ifdef OVERWORLD
@@JASPER END
#include "/lib/sunrays.glsl"
@@JASPER CASE iris
#ifdef OVERWORLD
#include "/lib/volume_resolve.glsl"
#endif
#ifdef END
#include "/lib/end_ray_resolve.glsl"
#endif
@@JASPER CASE optifine
#endif
#ifdef NETHER
#include "/lib/atmosphere.glsl"
#endif
@@JASPER CASE macos
#include "/lib/volume_resolve.glsl"
@@JASPER END

in vec2 texcoord;
/* RENDERTARGETS: 0 */
layout(location=0) out vec4 sceneOut;
void main() {
    vec2 pixel=1.0/vec2(viewWidth,viewHeight);
    float d=texture(depthtex0,texcoord).r;
    vec3 color=texture(colortex0,texcoord).rgb;
@@JASPER CASE iris,macos
@@JASPER CASE optifine
#ifdef NETHER
    // Resolve untouched background from the final live depth after translucency.
    // Chunk gaps must match distant terrain fog even if an earlier depth copy
    // or background draw did not describe the current frame. Never infer gaps
    // from black RGB: nearby unlit terrain must remain dark.
    if(d>=1.0) {
        vec3 ray=safeNormalize(viewPosition(texcoord,1.0));
        color=applyFog(atmosphere(worldDirection(ray)),ray*far,0.0);
    }
#endif
@@JASPER END
    // Only depthtex1 versus depthtex2 isolates opaque hand geometry.
    // depthtex0 also contains water: comparing it to depthtex2 incorrectly
    // classified nearby stream/pool faces as hands and cut holes in water fog.
    float opaqueDepth=texture(depthtex1,texcoord).r;
    float noHandDepth=texture(depthtex2,texcoord).r;
    bool hand=noHandDepth>opaqueDepth+0.00001 && abs(d-opaqueDepth)<0.00001;
#if DOF == 1
    if(!hand) {
        float z=-viewPosition(texcoord,d).z;
        float focus=max(-viewPosition(vec2(0.5),centerDepthSmooth).z,0.3);
        float coc=clamp(abs(z-focus)/max(z,0.1)*DOF_STRENGTH*12.0,0.0,10.0);
        vec3 sum=color;float total=1.0;
        for(int i=0;i<16;i++) {
            float a=float(i)*2.39996323;
            vec2 q=clamp(texcoord+vec2(cos(a),sin(a))*sqrt((float(i)+0.5)/16.0)*coc*pixel,pixel,1.0-pixel);
            float sampleZ=-viewPosition(q,texture(depthtex0,q).r).z;
            float w=exp(-abs(sampleZ-z)/max(z*0.2,0.5));
            sum+=texture(colortex0,q).rgb*w;total+=w;
        }
        color=sum/total;
    }
#endif
#if MOTION_BLUR == 1
    if(!hand && d<0.999999) {
        vec3 p=(gbufferModelViewInverse*vec4(viewPosition(texcoord,d),1.0)).xyz;
        p+=cameraPosition-previousCameraPosition;
        vec4 prev=gbufferPreviousProjection*gbufferPreviousModelView*vec4(p,1.0);
        if(prev.w>0.0) {
            vec2 velocity=texcoord-taaShift()-(prev.xy/prev.w*0.5+0.5);
            velocity*=clamp(0.00833/max(frameTime,0.001),0.0,1.0);
            velocity*=min(1.0,0.035/max(length(velocity),0.00001));
            vec3 sum=color;float total=1.0;
            for(int i=1;i<8;i++) {
                vec2 uv=clamp(texcoord-velocity*float(i)/7.0,pixel,1.0-pixel);
                float zd=-viewPosition(uv,texture(depthtex0,uv).r).z;
                float z=-viewPosition(texcoord,d).z;
                float w=exp(-abs(zd-z)/max(0.5,z*0.15));
                sum+=texture(colortex0,uv).rgb*w;total+=w;
            }
            color=sum/total;
        }
    }
#endif
    if(isEyeInWater==1 && !hand) {
        // depthtex0 includes the water surface; depthtex1 would incorrectly
        // measure all the way to terrain outside the water.
        float waterTravel=min(length(viewPosition(texcoord,d)),far);
        // Clearer cave water, with the normal absorption retained outdoors.
        float caveWaterFogScale=1.0;
#ifdef OVERWORLD
        caveWaterFogScale=mix(0.65,1.0,smoothstep(0.05,0.50,
                             sat(float(eyeBrightnessSmooth.y)/240.0)));
#endif
        vec3 transmission=exp(-waterTravel*caveWaterFogScale*mix(vec3(0.12,0.085,0.065),vec3(0.22,0.065,0.035),WATER_BLUE)*mix(1.30,0.55,WATER_CLARITY));
        // Local skylight/block light prevent daytime fog glowing in caves.
        float skyLight=pow(sat(float(eyeBrightnessSmooth.y)/240.0),2.0);
        float blockLight=pow(sat(float(eyeBrightnessSmooth.x)/240.0),2.0);
        float waterLight=clamp(0.045+0.955*skyLight*mix(0.025,1.0,daylight())
                               +0.35*blockLight,0.045,1.0);
        waterLight=mix(waterLight,1.0,sat(nightVision));
        vec3 scatter=mix(vec3(0.055,0.10,0.11),vec3(0.015,0.115,0.15),WATER_BLUE)*waterLight;
        color=color*transmission+scatter*(1.0-transmission);
    }
    // Integrate only to the first visible surface. depthtex0 stops at water
    // when submerged, so shafts never continue into the air beyond that surface.
@@JASPER CASE iris
#if defined OVERWORLD && VOLUMETRIC_RESOLUTION > 1
    if(!hand && isEyeInWater<=1 && sunDirection().y>0.02) {
        float weight;
        vec3 rays=resolveVolume(depthtex0,texcoord,d,weight).rgb;
        // Re-evaluate fine silhouettes with no matching integration endpoint.
        if(weight<0.01) rays=sunRays(viewPosition(texcoord,d),gl_FragCoord.xy,
                                  sat(float(eyeBrightnessSmooth.y)/240.0));
        color+=rays;
    }
#else
    if(!hand) color+=sunRays(viewPosition(texcoord,d),gl_FragCoord.xy,
                            sat(float(eyeBrightnessSmooth.y)/240.0));
#endif
#ifdef END
    if(!hand) color+=endResolveShafts(texcoord,d);
@@JASPER CASE optifine
#if defined OVERWORLD && !defined NETHER && !defined END
    if(!hand) color+=sunRays(viewPosition(texcoord,d),gl_FragCoord.xy,
                            sat(float(eyeBrightnessSmooth.y)/240.0));
#endif
#ifdef NETHER
    // Final distance veil catches far dark surfaces as well as empty pixels.
    // No dependence on skylight or sun direction; preserve held items/immersion.
    if(!hand && d<1.0 && isEyeInWater==0) {
        vec3 vp=viewPosition(texcoord,d);
        color=mix(color,atmosphericFogColor(worldDirection(vp)),
                  netherBoundaryFog(length(vp)));
    }
@@JASPER CASE macos
    #ifdef OVERWORLD
    if(!hand && isEyeInWater<=1 && sunDirection().y>0.02) {
        float weight;
        vec3 rays=resolveVolume(depthtex0,texcoord,d,weight).rgb;
        if(weight<0.01) rays=sunRays(viewPosition(texcoord,d),gl_FragCoord.xy,
                                  sat(float(eyeBrightnessSmooth.y)/240.0));
        color+=rays;
    }
@@JASPER END
#endif
    sceneOut=vec4(color,1.0);
}
