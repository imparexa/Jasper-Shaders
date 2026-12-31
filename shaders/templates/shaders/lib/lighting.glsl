#ifndef JASPER_LIGHTING
#define JASPER_LIGHTING
#include "/lib/shadows.glsl"
@@JASPER CASE iris
#include "/lib/voxel_sample.glsl"
uniform int heldBlockLightValue, heldBlockLightValue2;
@@JASPER CASE optifine
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform int heldBlockLightValue;
uniform int heldBlockLightValue2;
@@JASPER CASE macos
#include "/lib/light_palette.glsl"
uniform int heldItemId,heldItemId2;
uniform int heldBlockLightValue, heldBlockLightValue2;
@@JASPER END
vec3 lightSurface(vec3 albedo,vec3 normal,vec3 vp,vec2 lm,float vertexAO,float emission,bool receiveShadow) {
    normal=safeNormalize(normal);
    vec3 worldN=worldDirection(normal);
    float block=pow(sat((lm.x-0.03125)/0.9375),2.2);
    float sky=pow(sat((lm.y-0.03125)/0.9375),2.0);
    float held=float(max(heldBlockLightValue,heldBlockLightValue2))/15.0;
@@JASPER CASE iris,macos
    // A held source is a nearby point light, not omnidirectional ambient fill.
    // Keep the unoccluded intensity for cave adaptation so dark corners cannot
    // trigger a second brightness boost just because the source is held.
    vec3 toHand=vec3(0.25,-0.30,-0.15)-vp;
    float handDistance=length(toHand);
    float heldLight=held*held/(1.0+dot(toHand,toHand)*0.10);
    heldLight*=1.0-smoothstep(10.0,16.0,handDistance);
    float handDiffuse=0.12+0.88*max(dot(normal,safeNormalize(toHand)),0.0);
@@JASPER CASE optifine
    block=max(block,held*held/(1.0+dot(vp,vp)*0.10));
@@JASPER END
    vec3 ambient;
    vec3 direct=vec3(0.0);
#ifdef NETHER
    ambient=vec3(0.12,0.065,0.047)*(0.75+0.25*worldN.y);
#elif defined END
    ambient=vec3(0.16,0.12,0.23)*(0.8+0.2*worldN.y);
#else
    ambient=mix(vec3(0.028,0.044,0.078),vec3(0.22,0.29,0.40),daylight());
    ambient*=SKY_AMBIENT*sky*(0.65+0.35*sat(worldN.y*0.5+0.5));
    vec3 L=safeNormalize(shadowLightPosition);
    float ndl=max(dot(normal,L),0.0);
@@JASPER CASE iris
    vec3 visibility=vec3(1.0);
    // Zero direct-light factors make shadow visibility irrelevant.
    if(receiveShadow && ndl>0.0 && sky>0.0) visibility=shadowTransmission(vp,normal);
@@JASPER CASE optifine
    float visibility=1.0;
    if(receiveShadow && ndl>0.0 && sky>0.0) visibility=shadowVisibility(vp,normal);
@@JASPER CASE macos
    vec3 visibility=vec3(1.0);
    if(receiveShadow && ndl>0.0 && sky>0.0) visibility=shadowTransmission(vp,normal);
@@JASPER END
    // Skylight prevents unshadowed chunks/caves outside the map receiving sunlight.
    float horizon=smoothstep(0.015,0.10,abs(sunDirection().y));
    direct=directColor()*ndl*visibility*pow(sky,3.0)*horizon;
#endif
    vec3 lampColor=vec3(1.35,0.66,0.23);
#ifdef OVERWORLD
    // Slightly warmer nighttime pools, with approximately preserved luminance.
    lampColor*=mix(vec3(1.0),vec3(1.06,0.98,0.88),nightAmount());
#endif
@@JASPER CASE iris
    vec3 colored,bounced; float volumeCoverage;
    voxelLighting(vp,worldN,sqrt(sky),colored,bounced,volumeCoverage);
    vec3 blockLighting=lampColor*block;
#if COLORED_LIGHTING == 1
    // Fade by geometric volume coverage, never by local light intensity.
    // An intensity-based fallback brightened occluded texels again, creating
    // luminous rings around doorways. A small floor preserves untracked lights
    // without reversing the light falloff at an obstruction.
    vec3 localLighting=max(colored,blockLighting*0.12);
    blockLighting=mix(blockLighting,localLighting,volumeCoverage);
    vec3 handColor=sourceColor(heldBlockLightValue>=heldBlockLightValue2?heldItemId:heldItemId2);
    blockLighting=max(blockLighting,handColor*heldLight*handDiffuse*1.35);
#else
    blockLighting=max(blockLighting,lampColor*heldLight*handDiffuse);
#endif
    ambient+=vec3(0.009)+blockLighting*sqrt(LIGHT_SOURCE_STRENGTH)+bounced;
@@JASPER CASE optifine
    ambient+=vec3(0.009)+lampColor*block*sqrt(LIGHT_SOURCE_STRENGTH);
@@JASPER CASE macos
    vec3 blockLighting=lampColor*block;
    vec3 handColor=sourceColor(heldBlockLightValue>=heldBlockLightValue2?heldItemId:heldItemId2);
    blockLighting=max(blockLighting,handColor*heldLight*handDiffuse*1.35);
    ambient+=vec3(0.009)+blockLighting*sqrt(LIGHT_SOURCE_STRENGTH);
@@JASPER END
    ambient=mix(ambient,max(ambient,vec3(0.75)),nightVision);
    float ambientOcclusion=mix(0.35,1.0,sat(vertexAO));
    float contactLight=1.0;
#ifdef TERRAIN
    // Iris separateAo supplies interpolated block-corner occlusion in alpha.
    // Apply local contact shading before fog, emission and post processing.
    // No screen offsets/history: this cannot stamp displaced item silhouettes.
    float corner=pow(max(sat(vertexAO),0.001),CORNER_CURVE);
    float amount=clamp((1.0-corner)*CORNER_SHADING,0.0,0.90);
    ambientOcclusion=1.0-amount;
    // Artistic micro-occlusion also softens direct light in tight creases;
    // Bound the attenuation to avoid fully black seams.
    contactLight=1.0-amount*CORNER_SUN_SHADING;
#endif
    vec3 result=albedo*(ambient*ambientOcclusion+direct*contactLight);
#ifdef OVERWORLD
    // Surface-local visibility: cave walls brighten from either side of an
    // entrance. Outdoor pixels, fog and sky never inherit camera adaptation.
    float localDark=(1.0-smoothstep(0.05,0.45,sqrt(sky)))
@@JASPER CASE iris,macos
                   *(1.0-smoothstep(0.15,0.65,pow(max(block,heldLight),1.0/2.2)));
@@JASPER CASE optifine
                   *(1.0-smoothstep(0.15,0.65,pow(block,1.0/2.2)));
@@JASPER END
    // Compensate locally for fixed daytime exposure as well.
    float caveLift=1.0+mix(2.3,3.5,daylight())*localDark*exp(-max(luma(result),0.0)/0.035);
    result*=caveLift;
#endif
    result+=albedo*emission*3.0*LIGHT_SOURCE_STRENGTH;
#if WET_SURFACES == 1 && !defined NETHER && !defined END
    float wet=wetness*sky*sat(worldN.y)*0.65;
    vec3 H=safeNormalize(safeNormalize(shadowLightPosition)-safeNormalize(vp));
    float spec=pow(max(dot(normal,H),0.0),100.0)*1.8;
    result=result*(1.0-wet*0.2)+direct*spec*wet;
#endif
    return result;
}
#endif
