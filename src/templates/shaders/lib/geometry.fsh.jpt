#include "/lib/lighting.glsl"
#include "/lib/atmosphere.glsl"
#ifdef TERRAIN
#include "/lib/ore_glow.glsl"
#endif
#if defined OVERWORLD && defined TERRAIN
#include "/lib/ground_mist.glsl"
#endif
#ifdef WATER
#include "/lib/water.glsl"
#endif
uniform sampler2D gtexture;
uniform float alphaTestRef;
#if defined BASIC && RAINBOW_BLOCK_OUTLINE == 1
uniform int renderStage;
#endif
#ifdef ENTITY
uniform vec4 entityColor;
#endif
in vec2 texcoord,lmcoord;
in vec4 tint;
in vec3 viewPos,viewNormal;
flat in int material;
@@JASPER CASE iris,macos
flat in float blockEmission;
@@JASPER CASE optifine
@@JASPER END
/* RENDERTARGETS: 0 */
layout(location=0) out vec4 sceneOut;
#if defined TERRAIN || defined WATER
vec3 iceSurface(vec3 lit,vec3 n,vec3 vp,float sky,int id) {
    vec3 incoming=safeNormalize(vp);
    vec3 ray=reflect(incoming,n);
    float grazing=1.0-sat(-dot(incoming,n));
    // Keep the atlas detail clear at normal incidence. The smooth face
    // picks up more of the environment when viewed along the surface.
    float polish=id==12403?0.85:1.0;
    float amount=ICE_REFLECTION*polish;
    float weight=amount*iceWeight(grazing);
    float access=sky*sky;
    vec3 result=lit;
#ifdef WATER
    vec3 reflected=waterReflection(vp,n,access);
    result=iceBlend(lit,reflected,access,weight);
#endif
#ifdef OVERWORLD
    vec3 light=safeNormalize(shadowLightPosition);
    float shine=pow(sat(dot(ray,light)),48.0)*sat(dot(n,light))*access;
    if(shine>0.001)
        result+=directColor()*(0.12*amount*shine*shadowVisibility(vp,n));
#endif
    return result;
}
#endif
void main() {
#ifdef BASIC
    vec4 base=tint;
#if RAINBOW_BLOCK_OUTLINE == 1
    // gbuffers_line falls back to BASIC. Stage gating excludes fishing/debug lines.
    if(renderStage==MC_RENDER_STAGE_OUTLINE) {
        vec3 worldPos=(gbufferModelViewInverse*vec4(viewPos,1.0)).xyz+cameraPosition;
        float hue=dot(worldPos,vec3(0.17,0.23,0.13))+frameTimeCounter*0.0625;
        vec3 rainbow=clamp(abs(fract(hue+vec3(0.0,0.6666667,0.3333333))*6.0-3.0)-1.0,0.0,1.0);
        // Muted colours and original alpha/width keep the outline unobtrusive.
        base.rgb=mix(vec3(0.38),vec3(0.78),rainbow);
    }
#endif
#else
    vec4 atlasSample=texture(gtexture,texcoord);
    vec4 base=atlasSample*tint;
#endif
@@JASPER CASE optifine
#ifdef BASIC
    // Selection lines have translucent alpha; terrain cutout thresholds erase them.
    if(base.a<=0.0) discard;
#else
@@JASPER CASE iris,macos
@@JASPER END
#ifdef TERRAIN
    if(atlasSample.a<max(alphaTestRef,0.001)) discard;
#else
    if(base.a<max(alphaTestRef,0.001)) discard;
#endif
@@JASPER CASE optifine
#endif
@@JASPER CASE iris,macos
@@JASPER END
#ifdef ENTITY
    base.rgb=mix(base.rgb,entityColor.rgb,entityColor.a);
#endif
    vec3 albedo=linearColor(base.rgb);
    vec3 n=safeNormalize(viewNormal);
    if(!gl_FrontFacing) n=-n;
    float ao=1.0;
#ifdef TERRAIN
    // separateAo moves terrain AO from RGB to alpha. Alpha is not translucency here.
    ao=tint.a;
    base.a=atlasSample.a;
#endif
@@JASPER CASE iris,macos
    float emission=blockEmission;
    if(material==12020) {
        // Only red mineral flecks glow. Neutral stone retains normal shading/AO.
        float redFlecks=smoothstep(0.04,0.20,base.r-max(base.g,base.b));
        emission*=redFlecks*0.45;
    }
    if(material==12018 || material==12019) {
        // Only the green light/flame and its bright core glow, not copper casing.
        float greenGlow=smoothstep(0.02,0.14,base.g-max(base.r,base.b*0.92));
        float brightCore=smoothstep(0.72,0.95,min(base.r,min(base.g,base.b)));
        emission*=max(greenGlow,brightCore)*(material==12019?0.32:0.40);
    }
@@JASPER CASE optifine
    float emission=material==10002?1.0:0.0;
@@JASPER END
#ifdef TERRAIN
    // Replace the existing lit-redstone surface emission only when ore glow is on.
    // Vanilla block lighting and the Iris voxel source remain unchanged.
    if(ORE_GLOW_STRENGTH>0.0 && material==12020) emission=0.0;
#endif
    bool receiveShadow=true;
#ifdef HAND
    receiveShadow=false;
#endif
    vec3 color;
#ifdef WATER
    if(material==10001) {
        vec3 wp=(gbufferModelViewInverse*vec4(viewPos,1.0)).xyz+cameraPosition;
        vec3 geometricNormal=n;
        // Falling water sides are turbulent curtains, not flat lake mirrors.
        float levelSurface=smoothstep(0.65,0.95,abs(worldDirection(geometricNormal).y));
        n=waveNormal(wp,geometricNormal);
        vec2 pixel=1.0/vec2(viewWidth,viewHeight);
        vec2 screen=gl_FragCoord.xy*pixel;
        float opaqueDepth=texture(depthtex1,screen).r;
        vec3 behind=viewPosition(screen,opaqueDepth);
        float thickness=opaqueDepth>=0.999999?32.0:clamp(length(behind)-length(viewPos),0.0,48.0);
        // Opaque terrain distance is not the thickness of a free-falling stream.
        thickness=mix(min(thickness,1.5),thickness,levelSurface);
        // Use the broad surface orientation for most of the Fresnel weight.
        // Waves still distort reflections, without switching their visibility
        // sharply on and off on adjacent slopes.
        vec3 fresnelNormal=safeNormalize(mix(geometricNormal,n,0.25));
        float fresnel=0.055+0.945*pow(1.0-sat(dot(fresnelNormal,-safeNormalize(viewPos))),4.5);
        vec3 absorption=exp(-mix(vec3(0.13,0.095,0.075),vec3(0.28,0.085,0.045),WATER_BLUE)*thickness*mix(1.25,0.45,WATER_CLARITY));
        // Underwater absorption is applied once in the composite pass.
        // Do not apply an extra deep-water layer when looking out of the water.
        if(isEyeInWater==1) absorption=vec3(1.0);
        // Minecraft animates the atlas sprite; sample its original, tile-safe UV.
        float spriteDetail=clamp(luma(atlasSample.rgb)*1.6+0.55,0.65,1.3);
        // Retain animated texture on falling curtains, not opaque-looking
        // atlas patches on a level pool.
        float surfaceDetail=mix(spriteDetail,1.0,levelSurface);
        vec3 biomeTint=linearColor(tint.rgb);
        biomeTint/=max(max(biomeTint.r,biomeTint.g),max(biomeTint.b,0.001));
        vec3 tintBase=mix(vec3(0.065,0.105,0.11),vec3(0.018,0.12,0.15),WATER_BLUE);
        vec3 mutedBiome=mix(vec3(luma(biomeTint)),biomeTint,0.35+0.65*WATER_BLUE);
        vec3 waterTint=mix(tintBase,mutedBiome*0.15,0.18)*surfaceDetail;
        // Composite over the live framebuffer, never replace it with an earlier
        // terrain snapshot: late-rendered players/skin layers must remain visible.
        float skyAccess=pow(sat((lmcoord.y-0.03125)/0.9375),2.0);
        float sheltered=1.0-smoothstep(0.0,0.7,skyAccess);
        // Sheltered water gets its colour from the same local light as terrain.
        // Desaturate the scattering tint underground before lighting, so warm
        // lamps stay warm. Never impose an unlit colour/brightness floor.
        waterTint=mix(waterTint,vec3(luma(waterTint)),sheltered*0.85);
        vec3 scatter=lightSurface(waterTint,n,viewPos,lmcoord,1.0,0.0,true);
        scatter*=mix(1.0,WATER_CAVE_BRIGHTNESS,sheltered);
        fresnel=min(fresnel*WATER_REFLECTION,mix(0.45,0.85,1.0-sheltered))*levelSurface;
        // A modest scattering veil makes thin streams readable from both sides.
        // This contributes lit water colour, not extra mirror reflection.
        float transmission=clamp(luma(absorption)*(1.0-fresnel)*mix(0.82,0.96,WATER_CLARITY),mix(0.12,0.30,sheltered),0.92);
        transmission*=mix(mix(0.68,0.82,WATER_CLARITY),1.0,levelSurface);
        float waterAlpha=1.0-transmission;
        fresnel=min(fresnel,waterAlpha);
        vec3 reflection=vec3(0.0);
        if(fresnel>0.0) reflection=waterReflection(viewPos,n,skyAccess);
        // The intervening air is independent of the viewer's light level.
        // Match terrain fog on shaded water without a cave-entry switch.
        float airAccess=skyAccess;
#ifdef OVERWORLD
        airAccess=1.0;
#endif
        vec3 foggedScatter=mix(scatter,applyFog(scatter,viewPos,skyAccess),airAccess);
        vec3 foggedReflection=mix(reflection,applyFog(reflection,viewPos,skyAccess),airAccess);
        vec3 surface=foggedScatter*(waterAlpha-fresnel);
        surface+=foggedReflection*fresnel;
        color=surface;
#ifndef NETHER
#ifndef END
        vec3 halfway=safeNormalize(safeNormalize(shadowLightPosition)-safeNormalize(viewPos));
@@JASPER CASE iris,optifine
        color+=directColor()*pow(max(dot(n,halfway),0.0),280.0)*0.65*shadowVisibility(viewPos,n)*pow(skyAccess,3.0)*levelSurface;
@@JASPER CASE macos
        float highlight=pow(max(dot(n,halfway),0.0),280.0)*0.65*pow(skyAccess,3.0)*levelSurface;
        if(highlight>0.0) color+=directColor()*highlight*shadowVisibility(viewPos,n);
@@JASPER END
#endif
#endif
        // Straight alpha: blend multiplies this source by waterAlpha once.
        sceneOut=vec4(max(color,vec3(0.0))/max(waterAlpha,0.001),waterAlpha);
        return;
    }
#endif
#ifdef UNLIT
    color=albedo;
#else
    color=lightSurface(albedo,n,viewPos,lmcoord,ao,emission,receiveShadow);
#endif
#ifdef TERRAIN
    if(ORE_GLOW_STRENGTH>0.0 && ((material>=12300 && material<=12308) || material==12020))
        color+=oreGlow(atlasSample.rgb,material)*ORE_GLOW_STRENGTH;
#endif
#if defined OVERWORLD && defined TERRAIN
    // Ease bright snow/desert surfaces while preserving dim/shadowed detail.
    // Material-local and hue-preserving: no camera-biome exposure changes.
    if(material==12400 || material==12401) {
        float highlight=smoothstep(0.15,0.85,luma(color));
        float reduction=material==12400?0.35:0.30;
        color*=1.0-reduction*highlight;
    }
#endif
#if defined TERRAIN || defined WATER
    if(ICE_REFLECTION>0.0 && material>=12402 && material<=12405)
        color=iceSurface(color,n,viewPos,sat((lmcoord.y-0.03125)/0.9375),material);
#endif
#ifndef HAND
    color=applyFog(color,viewPos,sat((lmcoord.y-0.03125)/0.9375));
#endif
#if defined OVERWORLD && defined TERRAIN
    color=groundSurfaceMist(color,viewPos,n,sat((lmcoord.y-0.03125)/0.9375),emission);
#endif
    sceneOut=vec4(max(color,vec3(0.0)),base.a);
#ifdef TERRAIN
    // Opaque RGBA16F alpha is free until deferred shading. Encode the face
    // axis and skylight without allocating another full-screen buffer.
    if(ICE_REFLECTION>0.0 && material>=12402 && material<=12405) {
        vec3 wn=worldDirection(n);
        float axis=abs(wn.x)>0.9?0.0:(abs(wn.y)>0.9?1.0:2.0);
        if(material==12405) {
            if(abs(wn.y)<0.2) axis=wn.x*wn.z>0.0?3.0:4.0;
            else if(abs(wn.x)<0.2) axis=wn.y*wn.z>0.0?5.0:6.0;
            else axis=wn.x*wn.y>0.0?7.0:8.0;
        }
        sceneOut.a=2.0+axis+0.5*sat((lmcoord.y-0.03125)/0.9375);
    }
#endif
}
