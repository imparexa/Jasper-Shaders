#include "/lib/common.glsl"
#include "/lib/sunrays.glsl"
uniform sampler2D depthtex0;
uniform ivec2 eyeBrightnessSmooth;
in vec2 texcoord;
/* RENDERTARGETS: 3 */
layout(location=0) out vec4 volume;
void main() {
    vec2 size=vec2(viewWidth,viewHeight);
    vec2 uv=(floor(texcoord*size)+0.5)/size;
    float d=texelFetch(depthtex0,ivec2(uv*size),0).r;
    volume=vec4(sunRays(viewPosition(uv,d),gl_FragCoord.xy,
                      sat(float(eyeBrightnessSmooth.y)/240.0)),1.0);
}
