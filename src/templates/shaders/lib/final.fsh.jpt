#include "/lib/common.glsl"
@@JASPER CASE iris,macos
uniform sampler2D colortex0,colortex2,depthtex0;
@@JASPER CASE optifine
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform sampler2D colortex0;
uniform sampler2D colortex2;
uniform sampler2D depthtex0;
@@JASPER END
uniform ivec2 eyeBrightnessSmooth;
uniform float darknessFactor;
in vec2 texcoord;
@@JASPER CASE iris
#if DISTANCE_CONFLICT == 1
uniform sampler2D distanceWarning;
#endif
@@JASPER CASE optifine,macos
@@JASPER END
layout(location=0) out vec4 finalOut;
// Smooth rational filmic shoulder, preserving bright emission without hard clipping.
vec3 filmic(vec3 x) {
    return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.0,1.0);
}
vec3 encodeSRGB(vec3 linearRGB) {
    vec3 c=max(linearRGB,vec3(0.0));
    return mix(12.92*c,1.055*pow(c,vec3(1.0/2.4))-0.055,
               step(vec3(0.0031308),c));
}
void main() {
    vec3 c=texture(colortex0,texcoord).rgb;
#if TAA == 1
    vec2 px=1.0/vec2(viewWidth,viewHeight);
    vec3 north=texture(colortex0,clamp(texcoord+vec2(0,px.y),px*0.5,1.0-px*0.5)).rgb;
    vec3 south=texture(colortex0,clamp(texcoord-vec2(0,px.y),px*0.5,1.0-px*0.5)).rgb;
    vec3 east=texture(colortex0,clamp(texcoord+vec2(px.x,0),px*0.5,1.0-px*0.5)).rgb;
    vec3 west=texture(colortex0,clamp(texcoord-vec2(px.x,0),px*0.5,1.0-px*0.5)).rgb;
    vec3 lo=min(c,min(min(north,south),min(east,west)));
    vec3 hi=max(c,max(max(north,south),max(east,west)));
    c=clamp(c+(c-(north+south+east+west)*0.25)*TAA_SHARPNESS/(1.0+2.0*luma(hi-lo)),lo,hi);
#endif
    float bloomScale=LIGHT_SOURCE_STRENGTH;
#ifdef OVERWORLD
    bloomScale*=mix(1.0,0.65,nightAmount());
#endif
    c+=texture(colortex2,clamp(texcoord,vec2(0.0),vec2(1.0))).rgb*BLOOM_STRENGTH*bloomScale;
#ifdef OVERWORLD
    // Keep exposure/colour grading fixed for a given time of day. Local cave
    // visibility is handled before fog in lightSurface, not over the full view.
    float adaptation=mix(1.15,0.85,daylight());
@@JASPER CASE iris,macos
@@JASPER CASE optifine
#elif defined NETHER
    // The Nether has no daylight cycle. Keep its exposure independent of sun uniforms.
    float adaptation=1.0;
@@JASPER END
#else
    float sky=sat(float(eyeBrightnessSmooth.y)/240.0);
    float adaptation=mix(1.15,0.85,sky*daylight());
#endif
    c*=EXPOSURE*adaptation;
    c=filmic(c);
#ifdef OVERWORLD
    // Gently tame the displayed peaks too: filmic mapping alone can keep
    // strong emitters almost white even after reducing their radiance.
    c*=1.0-0.12*nightAmount()*smoothstep(0.40,0.90,max(c.r,max(c.g,c.b)));
#endif
    float saturation=SATURATION;
#ifdef OVERWORLD
    // Reduce dark moonlit chroma after the filmic curve; protect luminous
    // lamps/lava and preserve the exact daytime grading.
    float nightGrade=nightAmount()*(1.0-smoothstep(0.12,0.55,luma(c)));
    saturation*=mix(1.0,NIGHT_SATURATION,nightGrade);
#endif
    c=mix(vec3(luma(c)),c,saturation);
    c=clamp((c-0.5)*CONTRAST+0.5,0.0,1.0);
    vec2 p=texcoord*2.0-1.0;
    c*=1.0-VIGNETTE*sat(dot(p,p)*0.55);
    // Apply both status effects after bloom and tone mapping so the whole
    // sky, clouds and bright emission are covered. Darkness uses the stable
    // effect strength (including fade-in/out), not only the lightmap pulse.
    // Like Blindness, retain nearby visibility and hide the distant scene.
    float obscuredVision=max(sat(blindness),sat(darknessFactor));
    if(obscuredVision>0.0) {
    float sceneDepth=texture(depthtex0,clamp(texcoord,vec2(0.0),vec2(1.0))).r;
    float sceneDistance=sceneDepth>=1.0?1e6:length(viewPosition(texcoord,sceneDepth));
    float statusFog=obscuredVision*smoothstep(2.0,7.0,sceneDistance);
    c*=1.0-statusFog;
    }
    c=encodeSRGB(c);
    // Shared RGB noise avoids chromatic speckles; exact black stays black.
    float ditherWeight=smoothstep(0.0,2.0/255.0,luma(c));
    c+=(hash12(gl_FragCoord.xy)-0.5)*ditherWeight/255.0;
@@JASPER CASE iris
#if DISTANCE_CONFLICT == 1
    // In-world warning, visible after tone mapping. Iris cannot mutate another
    // menu selection: enforce the effective distance and explain the override.
    float bannerWidth=min(viewWidth*0.94,1000.0);
    vec2 bannerSize=vec2(bannerWidth,bannerWidth*0.084);
    vec2 pixel=vec2(gl_FragCoord.x,viewHeight-gl_FragCoord.y);
    vec2 origin=vec2((viewWidth-bannerSize.x)*0.5,12.0);
    vec2 warningUV=(pixel-origin)/bannerSize;
    if(all(greaterThanEqual(warningUV,vec2(0.0))) && all(lessThan(warningUV,vec2(1.0)))) {
        vec4 warning=texture(distanceWarning,warningUV);
        c=mix(c,warning.rgb,warning.a);
    }
#endif
@@JASPER CASE optifine,macos
@@JASPER END
    finalOut=vec4(clamp(c,0.0,1.0),1.0);
}
