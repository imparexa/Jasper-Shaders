#include "/lib/common.glsl"
#include "/lib/end_volumetrics.glsl"
uniform sampler2D depthtex0;
in vec2 texcoord;
/*
const int colortex7Format = RGBA16F;
*/
/* RENDERTARGETS: 7 */
layout(location=0) out vec4 rayOut;
void main() {
    float depth=texture(depthtex0,texcoord).r;
    vec3 endpoint=viewPosition(texcoord,depth);
    rayOut=vec4(endPlanetShafts(endpoint,depth),depth>=0.999999?10000.0:length(endpoint));
}
