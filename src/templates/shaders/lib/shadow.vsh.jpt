@@JASPER CASE optifine
@@JASPER CASE iris,macos
#define JASPER_SHADOW_VERTEX
@@JASPER END
#include "/lib/shadows.glsl"
in vec4 mc_Entity;
@@JASPER CASE iris
#include "/lib/voxel_write.glsl"
@@JASPER CASE optifine,macos
#if PLANT_SWAY == 1
uniform mat4 shadowModelViewInverse;
in vec2 mc_midTexCoord;
#endif
@@JASPER END
#if PLANT_SWAY == 1
#include "/lib/plant_sway.glsl"
#endif
out vec2 texcoord;
out vec4 tint;
flat out int material;
void main() {
    gl_Position=ftransform();
#if PLANT_SWAY == 1
    int windId=int(mc_Entity.x+0.5);
    if(windMaterial(windId)) {
        vec3 rel=(shadowModelViewInverse*(gl_ModelViewMatrix*gl_Vertex)).xyz;
        vec3 offset=plantSway(windId,rel,gl_MultiTexCoord0.y<mc_midTexCoord.y);
        gl_Position+=gl_ProjectionMatrix*vec4(mat3(shadowModelView)*offset,0.0);
    }
#endif
    gl_Position.xyz=distortShadow(gl_Position.xyz/gl_Position.w)*gl_Position.w;
    texcoord=(gl_TextureMatrix[0]*gl_MultiTexCoord0).xy;
    tint=gl_Color;
    material=int(mc_Entity.x+0.5);
@@JASPER CASE iris
    writeLightVoxel(material);
@@JASPER CASE optifine,macos
@@JASPER END
}
