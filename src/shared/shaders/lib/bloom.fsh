#include "/lib/common.glsl"
in vec2 texcoord;
#ifdef BLOOM_HORIZONTAL
uniform sampler2D colortex0;
/* RENDERTARGETS: 1 */
#else
uniform sampler2D colortex1;
/* RENDERTARGETS: 2 */
#endif
layout(location=0) out vec4 bloomOut;
void main() {
    vec3 result=vec3(0.0);
    if(BLOOM_STRENGTH>0.0) {
        float total=0.0;
        for(int i=-6;i<=6;i++) {
            float w=exp(-float(i*i)/15.0);
#ifdef BLOOM_HORIZONTAL
            vec2 uv=clamp(texcoord+vec2(float(i)*3.0/viewWidth,0.0),vec2(0.001),vec2(0.999));
            vec3 c=texture(colortex0,uv).rgb;
            c*=max(luma(c)-0.85,0.0)/max(luma(c),0.0001);
#else
            vec2 uv=clamp(texcoord+vec2(0.0,float(i)*3.0/viewHeight),vec2(0.001),vec2(0.999));
            vec3 c=texture(colortex1,uv).rgb;
#endif
            result+=c*w;total+=w;
        }
        result/=total;
    }
    bloomOut=vec4(result,1.0);
}
