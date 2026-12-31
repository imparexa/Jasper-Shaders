#version 430 compatibility
#include "/lib/settings.glsl"
layout(local_size_x=4,local_size_y=4,local_size_z=4) in;
#if LIGHT_CASCADES == 1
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
layout(rgba16f) uniform image3D lampA;
layout(rgba16f) uniform image3D lampB;
layout(rgba16f) uniform image3D giA;
layout(rgba16f) uniform image3D giB;
void main(){ivec3 p=ivec3(gl_GlobalInvocationID);imageStore(lampA,p,vec4(0.0));imageStore(lampB,p,vec4(0.0));imageStore(giA,p,vec4(0.0));imageStore(giB,p,vec4(0.0));}
