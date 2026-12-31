#include "/lib/common.glsl"
in vec4 mc_Entity;
#if PLANT_SWAY == 1 && (defined TERRAIN || defined WATER)
in vec2 mc_midTexCoord;
#include "/lib/plant_sway.glsl"
#endif
@@JASPER CASE iris,macos
in vec4 at_midBlock;
flat out float blockEmission;
@@JASPER CASE optifine
@@JASPER END
out vec2 texcoord,lmcoord;
out vec4 tint;
out vec3 viewPos,viewNormal;
flat out int material;
void main() {
    vec4 p=gl_ModelViewMatrix*gl_Vertex;
#if PLANT_SWAY == 1 && (defined TERRAIN || defined WATER)
    int windId=int(mc_Entity.x+0.5);
    if(windMaterial(windId)) {
        vec3 rel=(gbufferModelViewInverse*p).xyz;
        p.xyz+=mat3(gbufferModelView)*plantSway(windId,rel,gl_MultiTexCoord0.y<mc_midTexCoord.y);
    }
#endif
@@JASPER CASE optifine
#ifdef BASIC
    // Keep the compatibility transform recognizable to OptiFine's line patcher.
    // Split matrix multiplication bypasses its screen-space line expansion.
    gl_Position=ftransform();
#else
    gl_Position=gl_ProjectionMatrix*p;
#endif
@@JASPER CASE iris,macos
    gl_Position=gl_ProjectionMatrix*p;
@@JASPER END
    gl_Position.xy+=2.0*taaShift()*gl_Position.w;
    viewPos=p.xyz;
    viewNormal=gl_NormalMatrix*gl_Normal;
    texcoord=(gl_TextureMatrix[0]*gl_MultiTexCoord0).xy;
    lmcoord=(gl_TextureMatrix[1]*gl_MultiTexCoord1).xy;
    tint=gl_Color;
    material=0;
@@JASPER CASE iris,macos
    blockEmission=0.0;
@@JASPER CASE optifine
@@JASPER END
#if defined TERRAIN || defined WATER
    material=int(mc_Entity.x+0.5);
@@JASPER CASE iris,macos
    blockEmission=at_midBlock.w/15.0;
@@JASPER CASE optifine
@@JASPER END
#endif
}
