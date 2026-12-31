#version 430 compatibility
#define END
#include "/lib/common.glsl"
#include "/lib/end_planet_shadow.glsl"
// One small directional depth cache for all screen pixels, rebuilt after
// voxelization. No screen-size-dependent block traversal or lighting history.
layout(local_size_x=8,local_size_y=8,local_size_z=1) in;
const ivec3 workGroups=ivec3(16,48,1);
layout(r32ui) readonly uniform uimage3D voxelMaterial;
layout(r32f) writeonly uniform image2D endPlanetDepth;
void main() {
    ivec2 pixel=ivec2(gl_GlobalInvocationID.xy);
    int cascade=pixel.y/128;
    float blocker=-64.0;
    if(cascade<END_SHADOW_CASCADES && END_SHAFT_STRENGTH>0.0) {
        vec2 uv=(vec2(pixel.x,pixel.y-cascade*128)+0.5)/128.0;
        vec3 origin=endLightRight()*((uv.x-0.5)*112.0)
                   +endLightUp()*((uv.y-0.5)*112.0)+endLight*56.0;
        vec3 direction=-endLight;
        // Intersect this light ray with the actual cube before traversing it.
        vec3 a=(-vec3(32.0)-origin)/direction;
        vec3 b=( vec3(32.0)-origin)/direction;
        vec3 lo=min(a,b),hi=max(a,b);
        float begin=max(0.0,max(lo.x,max(lo.y,lo.z)));
        float finish=min(hi.x,min(hi.y,hi.z));
        if(finish>begin) {
            float travel=begin+0.0001;
            vec3 p=origin+direction*travel+vec3(32.0);
            ivec3 cell=clamp(ivec3(floor(p)),ivec3(0),ivec3(63));
            ivec3 stepCell=ivec3(-1,-1,1);
            vec3 boundary=vec3(cell)+vec3(0.0,0.0,1.0);
            vec3 next=travel+(boundary-p)/direction;
            vec3 delta=1.0/abs(direction);
            // A straight ray crosses at most 190 cells in a 64-cube.
            for(int i=0;i<192;i++) {
                if(travel>=finish || any(lessThan(cell,ivec3(0))) || any(greaterThanEqual(cell,ivec3(64)))) break;
                uint kind=imageLoad(voxelMaterial,cell+ivec3(0,0,cascade*64)).r>>24u;
                if(kind==1u || kind==96u) {blocker=56.0-travel;break;}
                if(next.x<next.y && next.x<next.z) {travel=next.x;cell.x-=1;next.x+=delta.x;}
                else if(next.y<next.z) {travel=next.y;cell.y-=1;next.y+=delta.y;}
                else {travel=next.z;cell.z+=1;next.z+=delta.z;}
            }
        }
    }
    imageStore(endPlanetDepth,pixel,vec4(blocker));
}
