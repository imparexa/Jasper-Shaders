#include "/lib/atmosphere.glsl"
uniform sampler2D gtexture;
uniform int renderStage;
in vec4 tint;
in vec2 texcoord;
/* RENDERTARGETS: 0 */
layout(location=0) out vec4 sceneOut;
void main() {
#ifdef SKY_TEXTURED
    vec4 c=texture(gtexture,texcoord)*tint;
    if(c.a<0.001) discard;
    sceneOut=vec4(linearColor(c.rgb)*2.2,c.a);
#else
    vec2 uv=gl_FragCoord.xy/vec2(viewWidth,viewHeight);
    vec3 direction=worldDirection(viewPosition(uv,1.0));
    vec3 c=atmosphere(direction);
    // Iris supplies these stage macros; star quads keep vanilla placement.
    if(renderStage==MC_RENDER_STAGE_STARS) c=linearColor(tint.rgb)*1.7;
    sceneOut=vec4(c,tint.a);
#endif
}
