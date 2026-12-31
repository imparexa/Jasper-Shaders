#ifndef JASPER_COMMON
#define JASPER_COMMON
#include "/lib/settings.glsl"
@@JASPER CASE iris,macos
uniform mat4 gbufferModelView, gbufferModelViewInverse;
uniform mat4 gbufferProjection, gbufferProjectionInverse;
uniform mat4 shadowModelView, shadowProjection;
uniform vec3 cameraPosition, sunPosition, shadowLightPosition;
uniform vec3 fogColor, skyColor;
uniform float rainStrength, wetness, frameTimeCounter;
uniform float viewWidth, viewHeight, near, far;
@@JASPER CASE optifine
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform mat4 gbufferModelView;
uniform mat4 gbufferModelViewInverse;
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform mat4 gbufferProjection;
uniform mat4 gbufferProjectionInverse;
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform mat4 shadowModelView;
uniform mat4 shadowProjection;
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform vec3 cameraPosition;
uniform vec3 sunPosition;
uniform vec3 shadowLightPosition;
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform vec3 fogColor;
uniform vec3 skyColor;
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform float rainStrength;
uniform float wetness;
uniform float frameTimeCounter;
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform float viewWidth;
uniform float viewHeight;
uniform float near;
uniform float far;
@@JASPER END
uniform int isEyeInWater;
uniform int frameCounter;
@@JASPER CASE iris,macos
uniform float nightVision, blindness;
@@JASPER CASE optifine
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform float nightVision;
uniform float blindness;
@@JASPER END
const float PI = 3.14159265359;
float sat(float x) { return clamp(x, 0.0, 1.0); }
vec3 safeNormalize(vec3 v) { return v * inversesqrt(max(dot(v,v), 1e-12)); }
// Bright ice washes out dark reflected objects in a linear mix.
// Use a perceptual blend outdoors, retaining local light on sheltered misses.
float iceWeight(float grazing) {
    return 0.115+0.45*grazing*grazing;
}
vec3 iceBlend(vec3 lit,vec3 reflected,float access,float weight) {
    float w=min(weight,0.70);
    vec3 surface=sqrt(max(lit,vec3(0.0)));
    vec3 mirror=sqrt(max(reflected,vec3(0.0)));
    vec3 blended=mix(surface,mirror,w);
    return mix(lit+w*reflected,blended*blended,access);
}
vec3 linearColor(vec3 c) { return pow(max(c, vec3(0.0)), vec3(2.2)); }
float luma(vec3 c) { return dot(c, vec3(0.2126,0.7152,0.0722)); }
// Interleaved opposite pairs give each axis eight different strata.
// Offset is the raster shift in UV units. A pixel samples the opposite offset.
vec2 taaShift() {
#if TAA == 1
    const vec2 sequence[8]=vec2[8](
        vec2(1,-3),vec2(-1,3),vec2(3,7),vec2(-3,-7),
        vec2(5,1),vec2(-5,-1),vec2(7,-5),vec2(-7,5));
    return sequence[frameCounter & 7]/(16.0*max(vec2(viewWidth,viewHeight),vec2(1.0)));
#else
    return vec2(0.0);
#endif
}
vec3 stableViewPosition(vec2 uv, float d) {
    vec4 p = gbufferProjectionInverse * vec4(uv*2.0-1.0, d*2.0-1.0, 1.0);
    return p.xyz / p.w;
}
vec3 viewPosition(vec2 uv,float d) {
    return stableViewPosition(uv-taaShift(),d);
}
vec3 worldDirection(vec3 v) { return safeNormalize(mat3(gbufferModelViewInverse)*v); }
vec3 sunDirection() { return worldDirection(sunPosition); }
float daylight() { return smoothstep(-0.12,0.18,sunDirection().y); }
// Zero in daylight; smoothly reaches full strength below the horizon.
float nightAmount() { return 1.0-smoothstep(-0.12,0.10,sunDirection().y); }
vec3 directColor() {
    float elevation=abs(sunDirection().y);
    vec3 sun=mix(vec3(2.7,1.00,0.37),vec3(2.8,2.55,2.15),smoothstep(0.03,0.4,elevation));
    return mix(vec3(0.075,0.115,0.21),sun,daylight())*(1.0-rainStrength*0.80);
}
float hash12(vec2 p) { return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
#endif
