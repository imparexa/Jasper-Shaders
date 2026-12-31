#include "/lib/common.glsl"
#include "/lib/atmosphere.glsl"
#include "/lib/distant_clouds.glsl"
uniform sampler2D depthtex1;
in vec2 texcoord;
/*
const int colortex3Format = RGBA16F;
*/
/* RENDERTARGETS: 3 */
layout(location=0) out vec4 volume;
void main() {
    volume=vec4(0.0,0.0,0.0,1.0);
#if defined OVERWORLD && SKY_STYLE == 1
    vec2 size=vec2(viewWidth,viewHeight);
    vec2 uv=(floor(texcoord*size)+0.5)/size;
    volume=realisticCloudLayer(uv,texelFetch(depthtex1,ivec2(uv*size),0).r);
#endif
}
