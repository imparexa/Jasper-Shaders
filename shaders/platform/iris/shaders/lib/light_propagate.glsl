#define JASPER_SHADOW_COMPUTE
#include "/lib/shadows.glsl"
#include "/lib/light_palette.glsl"
layout(local_size_x=4,local_size_y=4,local_size_z=4) in;
#if COLORED_LIGHTING == 0 && VOXEL_GI == 0
const ivec3 workGroups=ivec3(1,1,1);
#elif LIGHT_CASCADES == 1
const ivec3 workGroups=ivec3(16,16,16);
#elif LIGHT_CASCADES == 2
const ivec3 workGroups=ivec3(16,16,32);
#elif LIGHT_CASCADES == 3
const ivec3 workGroups=ivec3(16,16,48);
#elif LIGHT_CASCADES == 4
const ivec3 workGroups=ivec3(16,16,64);
#else
const ivec3 workGroups=ivec3(16,16,80);
#endif
layout(r32ui) readonly uniform uimage3D voxelMaterial;
#ifdef EVEN_PASS
layout(rgba16f) readonly uniform image3D lampA;
layout(rgba16f) readonly uniform image3D giA;
layout(rgba16f) writeonly uniform image3D lampB;
layout(rgba16f) writeonly uniform image3D giB;
#define READ_LAMP lampA
#define READ_GI giA
#define WRITE_LAMP lampB
#define WRITE_GI giB
#else
layout(rgba16f) readonly uniform image3D lampB;
layout(rgba16f) readonly uniform image3D giB;
layout(rgba16f) writeonly uniform image3D lampA;
layout(rgba16f) writeonly uniform image3D giA;
#define READ_LAMP lampB
#define READ_GI giB
#define WRITE_LAMP lampA
#define WRITE_GI giA
#endif
uniform vec3 previousCameraPosition;
bool inGrid(ivec3 p) {return all(greaterThanEqual(p,ivec3(0))) && all(lessThan(p,ivec3(64)));}
vec3 voxelRGB(uint word) {return vec3((word>>12u)&63u,(word>>6u)&63u,word&63u)/63.0;}
vec3 sunlightAt(vec3 rel,vec3 normal) {
#ifdef OVERWORLD
    vec4 clip=shadowProjection*shadowModelView*vec4(rel+normal*0.56,1.0);
    vec3 q=clip.xyz/clip.w;
    q.xy/=0.18+0.82*length(q.xy); q.z*=0.5; q=q*0.5+0.5;
    if(any(lessThanEqual(q,vec3(0.002)))||any(greaterThanEqual(q,vec3(0.998))))return vec3(0.0);
    q.z-=shadowDepthBias(0.015);
    // Bilinear *visibility*, never interpolated depth: same four comparisons,
    // but subtexel movement of cutout shadows no longer flips a whole GI source.
    vec3 transmission=filteredShadowTap(q.xy,q.z,vec2(0.0),vec2(0.0));
    vec3 L=worldDirection(shadowLightPosition);
    return transmission*directColor()*max(dot(normal,L),0.0)
        *smoothstep(0.015,0.10,abs(sunDirection().y));
#else
    return vec3(0.0);
#endif
}
void main() {
#if COLORED_LIGHTING == 1 || VOXEL_GI == 1
    ivec3 packedCell=ivec3(gl_GlobalInvocationID);
    int cascade=packedCell.z/64;
    ivec3 offset=ivec3(0,0,cascade*64);
    ivec3 p=packedCell-offset;
    float cellSize=exp2(float(cascade));
    uint word=imageLoad(voxelMaterial,packedCell).r;
    uint kind=word>>24u;
    if(kind==96u) {
        // Ore emits its own faint light but never relays incoming light through stone.
        float level=float((word>>20u)&15u)/15.0;
        vec3 source=voxelRGB(word)*(2.2*level*level*ORE_COLORED_LIGHT_STRENGTH);
        imageStore(WRITE_LAMP,packedCell,vec4(source,1.0));
#if VOXEL_GI == 1
        imageStore(WRITE_GI,packedCell,vec4(0.0));
#endif
        return;
    }
#if VOXEL_GI == 0
    // Opaque cells discard all transported lamps; GI has no consumer.
    if(kind==1u) {
        imageStore(WRITE_LAMP,packedCell,vec4(0.0,0.0,0.0,1.0));
        return;
    }
#endif
    vec3 albedo=voxelRGB(word);
    vec3 lamps=vec3(0.0),bounce=vec3(0.0),incident=vec3(0.0);
    float solarBounce=0.0;
    ivec3 shift=ivec3(0);
#ifdef FIRST_PASS
    shift=ivec3(floor(cameraPosition/cellSize)-floor(previousCameraPosition/cellSize));
#endif
    bool validHistory=frameCounter>0 && all(lessThan(abs(shift),ivec3(32)));
    const ivec3 dirs[6]=ivec3[6](ivec3(1,0,0),ivec3(-1,0,0),ivec3(0,1,0),ivec3(0,-1,0),ivec3(0,0,1),ivec3(0,0,-1));
    for(int i=0;i<6;i++) {
        ivec3 q=p+dirs[i]+shift;
        if(inGrid(q) && validHistory) {
            vec3 a=imageLoad(READ_LAMP,q+offset).rgb;
            lamps=max(lamps,a);
#if VOXEL_GI == 1
            vec4 incomingGI=imageLoad(READ_GI,q+offset);
            bounce=max(bounce,incomingGI.rgb);
            solarBounce=max(solarBounce,incomingGI.a);
            incident+=a/6.0;
#endif
        }
    }
    // Max transport preserves small lamps; an energy-losing reflection term
    // provides diffuse GI. This is a voxel approximation, not path tracing.
    lamps=max(lamps*pow(0.78,cellSize)-vec3(0.001),vec3(0.0));
    bounce=max(bounce*pow(0.72,cellSize)-vec3(0.0003),vec3(0.0));
    solarBounce=max(solarBounce*pow(0.72,cellSize)-0.0003,0.0);
    if(kind==1u) {
        lamps=vec3(0.0); // Opaque cells never transmit direct block light.
#if VOXEL_GI == 1
        vec3 sun=vec3(0.0);
        vec3 rel=(vec3(p)-vec3(32.0)+vec3(0.5)-fract(cameraPosition/cellSize))*cellSize;
#ifdef OVERWORLD
        float voxelSky=float((word>>20u)&15u)/15.0;
        // Large cells merge unrelated faces across hill crests. Their solar
        // injection is less trustworthy than their block-light transport.
        float solarAccess=pow(smoothstep(0.10,0.75,voxelSky),2.0)/(cellSize*cellSize);
        // No shadow-map sun injection at all inside skyless caves. This also
        // applies to moonlight, which was the weaker nighttime version of the bug.
        if(solarAccess>0.0 && (word&(1u<<18u))==0u) {
        vec3 L=worldDirection(shadowLightPosition);
        for(int i=0;i<6;i++) {
            ivec3 q=p+dirs[i];
            if(dot(vec3(dirs[i]),L)<=0.0 || !inGrid(q)) continue;
            uint neighbour=imageLoad(voxelMaterial,q+offset).r>>24u;
            if(neighbour!=1u && neighbour!=96u) sun+=sunlightAt(rel+vec3(dirs[i])*(cellSize-1.0)*0.5,vec3(dirs[i]))*solarAccess;
        }
        }
#endif
        vec3 reflectance=pow(albedo,vec3(2.2));
        float previousSolarFraction=clamp(solarBounce/max(luma(bounce),0.00001),0.0,1.0);
        solarBounce=luma((sun*0.16+bounce*0.20*previousSolarFraction)*reflectance);
        bounce=(sun*0.16+incident*0.22+bounce*0.20)*reflectance;
#else
        bounce=vec3(0.0);
#endif
    } else if(kind>=32u && kind<48u) {
        vec3 filterColor=glassColor(int(kind)-32);
        lamps*=filterColor;
        solarBounce*=luma(bounce*filterColor)/max(luma(bounce),0.00001);
        bounce*=filterColor;
    } else if(kind==2u) {
        lamps*=0.96; bounce*=0.96; solarBounce*=0.96;
    }
    if(kind>=64u) {
        float level=float((word>>20u)&15u)/15.0;
        vec3 source=albedo*(2.2*level*level);
        lamps=max(lamps,source);
    }
    imageStore(WRITE_LAMP,packedCell,vec4(clamp(lamps,0.0,8.0),1.0));
#if VOXEL_GI == 1
    imageStore(WRITE_GI,packedCell,vec4(clamp(bounce,0.0,4.0),clamp(solarBounce,0.0,4.0)));
#endif
#endif
}
