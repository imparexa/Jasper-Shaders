#ifndef JASPER_VOXEL_SAMPLE
#define JASPER_VOXEL_SAMPLE
#include "/lib/light_palette.glsl"
uniform sampler3D lightVolume;
uniform sampler3D bounceVolume;
uniform int heldItemId,heldItemId2;
// Sample one layer without bleeding into the neighbouring packed layer.
vec4 cascadeSample(sampler3D volume,vec3 p,int cascade) {
    vec3 uv=clamp(p,vec3(0.5),vec3(63.5))/64.0;
    uv.z=(uv.z+float(cascade))/float(LIGHT_CASCADES);
    return texture(volume,uv);
}
void voxelLighting(vec3 vp,vec3 worldN,float localSky,out vec3 lamps,out vec3 bounce,out float coverage) {
    vec3 rel=(gbufferModelViewInverse*vec4(vp,1.0)).xyz;
    float radius=float(COLORED_LIGHT_CHUNKS)*16.0;
    float radialFade=1.0-smoothstep(radius*0.84,radius,length(rel));
    lamps=vec3(0.0); bounce=vec3(0.0); coverage=0.0;
    if(radialFade<=0.0) return;
    // Blend in camera-relative world space, not the snapped texture coordinates.
    // A camera crossing a voxel boundary must not change the cascade weights.
    // Inner grids need a transport halo: the old 2..7-cell band sampled light
    // already truncated by the grid boundary, causing a dark dip then recovery.
    float remaining=1.0;
    for(int cascade=0;cascade<LIGHT_CASCADES;cascade++) {
        float cellSize=exp2(float(cascade));
        vec3 p=rel/cellSize+fract(cameraPosition/cellSize)+vec3(32.0)+worldN*0.65;
        vec3 distanceInCells=abs(rel/cellSize);
        float edge=32.0-max(max(distanceInCells.x,distanceInCells.y),distanceInCells.z);
        // Reserve twelve cells for incoming light before handing off completely.
        // The outermost grid has no successor; retain its full configured range
        // and blend to the ordinary lightmap only at that final boundary.
        float blend=(cascade==LIGHT_CASCADES-1)
            ? smoothstep(2.0,7.0,edge) : smoothstep(12.0,20.0,edge);
        float weight=remaining*blend;
        if(weight>0.0) {
#if COLORED_LIGHTING == 1
            lamps+=cascadeSample(lightVolume,p,cascade).rgb*weight*COLORED_LIGHT_STRENGTH;
#endif
#if VOXEL_GI == 1
            vec4 gi=cascadeSample(bounceVolume,p,cascade);
            // Coarse distant cells can straddle a cave roof. Reject their solar
            // component on skyless cave surfaces without suppressing lamp bounce.
            float solarFraction=clamp(gi.a/max(luma(gi.rgb),0.00001),0.0,1.0);
            float solarAccess=smoothstep(0.0,0.25,localSky);
            bounce+=gi.rgb*(1.0-solarFraction*(1.0-solarAccess))*weight*GI_STRENGTH;
#endif
            coverage+=weight;
            remaining-=weight;
        }
        if(remaining<0.001) break;
    }
    if(coverage>0.0) lamps/=coverage;
    coverage*=radialFade;
    bounce*=radialFade;
}
#endif
