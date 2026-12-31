#include "/lib/atmosphere.glsl"
uniform int renderStage;
in vec3 lineViewPos;
in vec4 lineTint;
/* RENDERTARGETS: 0 */
layout(location=0) out vec4 outColor0;
void main() {
    vec4 base=lineTint;
    if(base.a<=0.0) discard;
#if RAINBOW_BLOCK_OUTLINE == 1
    if(renderStage==MC_RENDER_STAGE_OUTLINE) {
        vec3 worldPos=(gbufferModelViewInverse*vec4(lineViewPos,1.0)).xyz+cameraPosition;
        float hue=dot(worldPos,vec3(0.17,0.23,0.13))+frameTimeCounter*0.0625;
        vec3 rainbow=clamp(abs(fract(hue+vec3(0.0,0.6666667,0.3333333))*6.0-3.0)-1.0,0.0,1.0);
        base.rgb=mix(vec3(0.38),vec3(0.78),rainbow);
    }
#endif
    vec3 color=applyFog(linearColor(base.rgb),lineViewPos,0.0);
    outColor0=vec4(max(color,vec3(0.0)),base.a);
}
