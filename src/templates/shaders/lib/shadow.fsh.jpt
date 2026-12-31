@@JASPER CASE iris,macos
#include "/lib/settings.glsl"
#include "/lib/light_palette.glsl"
@@JASPER CASE optifine
@@JASPER END
uniform sampler2D gtexture;
uniform int entityId;
uniform int isEyeInWater;
uniform int renderStage;
in vec2 texcoord;
in vec4 tint;
flat in int material;
/* RENDERTARGETS: 0 */
layout(location=0) out vec4 shadowOut;
void main() {
#ifdef OVERWORLD
    // The camera player's shadow otherwise cuts a large fan through the
    // underwater scattering. Keep terrain occlusion, but omit player casters
    // while submerged. Above-water player shadows are unchanged.
    if(isEyeInWater==1 && entityId==11001) discard;
#endif
@@JASPER CASE iris,macos
    vec4 texel=texture(gtexture,texcoord);
    // With separateAo, terrain vertex alpha is occlusion, NOT transparency.
    // Multiplying texture alpha by it punched holes in shaded hill corners.
    bool solidTerrain=renderStage==MC_RENDER_STAGE_TERRAIN_SOLID;
    bool terrain=solidTerrain || renderStage==MC_RENDER_STAGE_TERRAIN_CUTOUT
        || renderStage==MC_RENDER_STAGE_TERRAIN_CUTOUT_MIPPED
        || renderStage==MC_RENDER_STAGE_TERRAIN_TRANSLUCENT;
    float opacity=texel.a*(terrain?1.0:tint.a);
    if(material==10001) discard;
    if(isColoredGlass(material)) {
        shadowOut=vec4(glassColor(material-12100),1.0);
        return;
    }
    if(material==12200 || material==12402) { shadowOut=vec4(vec3(0.94),1.0); return; }
    // Shadow submissions can group cutout meshes under the solid stage.
    // Always test sampled alpha; opaque stone still has alpha 1 regardless of AO.
    if(opacity<0.5) discard;
    shadowOut=vec4(0.0,0.0,0.0,1.0);
@@JASPER CASE optifine
    vec4 texel=texture(gtexture,texcoord);
    // Terrain vertex alpha carries AO, not cutout transparency (separateAo=true).
    bool terrain=renderStage==MC_RENDER_STAGE_TERRAIN_SOLID
        || renderStage==MC_RENDER_STAGE_TERRAIN_CUTOUT
        || renderStage==MC_RENDER_STAGE_TERRAIN_CUTOUT_MIPPED
        || renderStage==MC_RENDER_STAGE_TERRAIN_TRANSLUCENT;
    float opacity=texel.a*(terrain?1.0:tint.a);
    if(material==10001 || opacity<0.5) discard;
    shadowOut=vec4(1.0);
@@JASPER END
}
