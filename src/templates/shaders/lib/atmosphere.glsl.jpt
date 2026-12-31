#ifndef JASPER_ATMOSPHERE
#define JASPER_ATMOSPHERE
#include "/lib/common.glsl"
#ifdef END
#include "/lib/end_celestial.glsl"
#endif
uniform ivec2 eyeBrightnessSmooth;
// Analytic art-directed sky, not a multi-scattering atmospheric solver.
vec3 atmosphereColor(vec3 direction,float solarGlow) {
#ifdef NETHER
    return max(linearColor(fogColor),vec3(0.04,0.008,0.004));
#elif defined END
    // Continuous full-sphere colour: no cube-face UVs or hemisphere cutoff.
    vec3 d=safeNormalize(direction);
    float horizon=exp(-d.y*d.y*3.5);
    vec3 c=mix(vec3(0.022,0.012,0.045),vec3(0.055,0.025,0.085),horizon);
    // Broad, stationary violet nebula, evaluated in world direction so it
    // stays fixed as the camera turns and joins smoothly across the horizon.
    float belt=dot(d,safeNormalize(vec3(0.25,0.85,-0.46)));
    float wisps=sin(dot(d,vec3(7.0,3.0,5.0))
                  +0.7*sin(dot(d,vec3(-11.0,8.0,4.0))));
    float nebula=exp(-belt*belt*12.0)*(0.55+0.25*wisps);
    c+=vec3(0.032,0.012,0.052)*nebula;
    // Keep celestial shapes out of terrain fog: they belong behind geometry.
    if(solarGlow>0.5) c=endCelestial(c,d);
    return c;
#else
    vec3 sun=sunDirection();
    float day=daylight();
    float horizon=pow(1.0-sat(direction.y),3.0);
    vec3 zenith=mix(vec3(0.003,0.007,0.022),vec3(0.13,0.34,0.72),day);
    vec3 rim=mix(vec3(0.018,0.026,0.055),vec3(0.60,0.78,1.00),day);
#if SKY_STYLE == 1
    // Softer blue zenith and a pale, desaturated atmospheric horizon.
    zenith=mix(vec3(0.002,0.004,0.012),vec3(0.075,0.20,0.43),day);
    rim=mix(vec3(0.009,0.014,0.028),vec3(0.52,0.62,0.73),day);
    horizon=exp(-max(direction.y,0.0)*4.0);
#endif
    // Match the nighttime fog horizon with a restrained blue-grey scatter.
    rim=mix(rim,vec3(0.018,0.025,0.037),nightAmount()*sat(NIGHT_HAZE));
    vec3 c=mix(zenith,rim,horizon);
    // A soft dusk band fades after sunset instead of staying orange at night.
    float twilight=exp(-abs(sun.y)*9.0)*smoothstep(-0.20,0.02,sun.y);
    float alignment=pow(sat(dot(direction,sun)*0.5+0.5),6.0);
    // Diffuse twilight belongs in the air; the directional aureole belongs
    // only in the sky. Reusing it as terrain fog made mountains glow through.
    c+=vec3(0.028,0.012,0.006)*twilight*horizon;
    c+=vec3(0.28,0.085,0.032)*twilight*horizon*alignment*solarGlow;
    c+=vec3(0.18,0.13,0.08)*pow(sat(dot(direction,sun)),64.0)
       *smoothstep(0.0,0.12,sun.y)*day*solarGlow;
    vec3 storm=mix(vec3(0.015,0.021,0.035),vec3(0.24,0.28,0.33),day);
    return mix(c,storm,rainStrength*0.78);
#endif
}
vec3 atmosphere(vec3 direction) {
    return atmosphereColor(direction,1.0);
}
vec3 atmosphericFogColor(vec3 direction) {
    return atmosphereColor(direction,0.0);
}
// Shared optical density for terrain and cloud aerial perspective.
float atmosphericFogDensity(float height,float localSky) {
    float density=mix(0.0015,0.006,rainStrength)*exp(-max(height-64.0,0.0)*0.008);
    // Atmospheric air must not disappear across the whole view when the
    // camera enters shade. Neither eye light nor endpoint light controls it.
    density+=0.0060*nightAmount()*NIGHT_HAZE
             *exp(-max(height-80.0,0.0)*0.002);
    return density;
}
@@JASPER CASE iris,macos
@@JASPER CASE optifine
#ifdef NETHER
// Distance-based closure also hides dark chunk edges that contain depth.
// Use radial distance so distant ceilings/floors fade like horizontal walls.
float netherBoundaryFog(float distanceToEye) {
    float endDistance=max(12.0,min(far*0.70,96.0));
    return smoothstep(endDistance*0.48,endDistance,distanceToEye);
}
#endif
@@JASPER END
vec3 applyFog(vec3 c,vec3 viewPos,float localSky) {
    float distanceToEye=length(viewPos);
    vec3 direction=worldDirection(viewPos);
    if(isEyeInWater==1) {
        // Applied once after translucent water has written its surface depth.
        // Geometry beyond that surface must not accumulate underwater fog.
        return c;
    }
    if(isEyeInWater==2) return mix(c,vec3(0.8,0.12,0.008),1.0-exp(-distanceToEye*2.0));
    if(isEyeInWater==3) return mix(c,vec3(0.7,0.8,0.9),1.0-exp(-distanceToEye*0.7));
#ifdef NETHER
    // Leave nearby detail clear, then build thick haze toward the horizon.
    // Scale by render distance, with caps to keep low/high distances usable.
@@JASPER CASE iris,macos
    float fogRange=clamp(far*0.55,48.0,96.0);
@@JASPER CASE optifine
    float fogRange=clamp(far*0.40,28.0,64.0);
@@JASPER END
    float fogTravel=max(distanceToEye-10.0,0.0)/fogRange;
@@JASPER CASE iris,macos
    float haze=1.0-exp(-fogTravel*fogTravel*1.8*FOG_DENSITY);
@@JASPER CASE optifine
    float haze=1.0-exp(-fogTravel*fogTravel*2.2*FOG_DENSITY);
@@JASPER END
#elif defined END
    float density=0.005;
#else
    float height=cameraPosition.y+(gbufferModelViewInverse*vec4(viewPos,1.0)).y*0.5;
    float density=atmosphericFogDensity(height,localSky);
#endif
#ifndef NETHER
    float fogTravel=distanceToEye;
#ifdef OVERWORLD
    // Keep nearby cave detail clear without a camera-dependent cave switch.
    // This continuous near-field fade applies equally on both sides of an entrance.
    fogTravel*=smoothstep(4.0,32.0,distanceToEye);
#endif
    float haze=1.0-exp(-fogTravel*density*FOG_DENSITY);
#endif
    // Hide the loaded-chunk boundary even with artistic fog disabled.
#ifdef NETHER
@@JASPER CASE iris,macos
    float edge=smoothstep(far*0.55,far*0.90,length((gbufferModelViewInverse*vec4(viewPos,1.0)).xz));
@@JASPER CASE optifine
    float edge=netherBoundaryFog(distanceToEye);
@@JASPER END
#else
    float edge=smoothstep(far*0.72,far*0.99,length((gbufferModelViewInverse*vec4(viewPos,1.0)).xz));
#endif
    c=mix(c,atmosphericFogColor(direction),max(haze,edge));
    // Blindness is applied to the complete scene in final, including the sky.
    return c;
}
#endif
