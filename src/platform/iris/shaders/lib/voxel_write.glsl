#include "/lib/light_palette.glsl"
layout(r32ui) uniform uimage3D voxelMaterial;
uniform mat4 shadowModelViewInverse;
uniform sampler2D gtexture;
uniform int renderStage,blockEntityId;
in vec4 at_midBlock;
in vec2 mc_midTexCoord;
// One atomic word per block: material, actual light level and 6-bit RGB.
// Atomic max avoids undefined writes when several vertices share one cell.
void writeLightVoxel(int id) {
#if COLORED_LIGHTING == 1 || VOXEL_GI == 1 || defined END
#if COLORED_LIGHTING == 0 && VOXEL_GI == 0 && defined END
    if(END_SHAFT_STRENGTH<=0.0) return;
#endif
    bool terrain=renderStage==MC_RENDER_STAGE_TERRAIN_SOLID
        || renderStage==MC_RENDER_STAGE_TERRAIN_CUTOUT
        || renderStage==MC_RENDER_STAGE_TERRAIN_CUTOUT_MIPPED
        || renderStage==MC_RENDER_STAGE_TERRAIN_TRANSLUCENT;
    bool emitterEntity=renderStage==MC_RENDER_STAGE_BLOCK_ENTITIES
        && (blockEntityId==12004 || blockEntityId==12013 || blockEntityId==12014 || blockEntityId==12017 || blockEntityId==12021);
    if(!terrain && !emitterEntity) return;
    if(emitterEntity) id=blockEntityId;
    // The true emission attribute remains authoritative (e.g. emissive plants).
    int level=int(clamp(at_midBlock.w,0.0,15.0)+0.5);
    if(emitterEntity) level=(id==12014)?1:15;
    // Sparse geometry is still drawn and casts textured shadows; it simply
    // cannot replace a solid voxel or become a fictitious six-face GI source.
    // Retain the original voxel classes independently of visual wind motion.
    if(id>=12204 && id<=12211) id=12201;
    if((id>=12212 && id<=12217) || id==12224) id=12202;
    if(id==12202 && level==0) return;
    vec3 rel=(shadowModelViewInverse*gl_ModelViewMatrix*gl_Vertex).xyz;
    vec3 center=rel+at_midBlock.xyz/64.0;
    if(emitterEntity) center=rel-safeNormalize(mat3(shadowModelViewInverse)*gl_NormalMatrix*gl_Normal)*0.02;
    if(id==12021) {
        // Portal renderers supply face-corner positions, not terrain mid-block
        // offsets. Their boundary vertices must not switch voxels when matrix
        // roundoff changes sign. Quantize in camera-fraction-compensated space,
        // then place the source at the selected voxel's center for ALL cascades.
        // Do not use portal texture layers, vertex normals or at_midBlock here.
        vec3 grid=rel+fract(cameraPosition);
        vec3 stableCell=floor(floor(grid*256.0+0.5)/256.0);
        center=stableCell+0.5-fract(cameraPosition);
        level=15;
    }
    uint kind=1u;
    if(id==10001 || id==12200 || id==12402 || id==12201) kind=2u;
    if(isColoredGlass(id)) kind=uint(32+id-12100);
    vec3 color=textureLod(gtexture,mc_midTexCoord,0.0).rgb*gl_Color.rgb;
    if(level>0) {
        kind=uint((id>=12000 && id<12022)?64+id-12000:95);
        color=(kind==95u)?max(color,vec3(0.08)):sourceColor(id);
    }
#if COLORED_LIGHTING == 1
    if(ORE_GLOW_STRENGTH>0.0 && ORE_COLORED_LIGHT_STRENGTH>0.0
        && ((id>=12301 && id<=12308) || id==12020)) {
        // Solid emissive ore: weak source, independent of vanilla block-light level.
        // Same source in both redstone states avoids a colour/strength jump on contact.
        kind=96u;
        level=8;
        color=oreLightColor(id);
    }
#endif
    uvec3 rgb=uvec3(clamp(color,0.0,1.0)*63.0+0.5);
    // Opaque voxels reuse the emission nibble for actual terrain skylight.
    // A missing/unstable shadow texel must never turn enclosed stone into a sun source.
    vec2 lightmap=(gl_TextureMatrix[1]*gl_MultiTexCoord1).xy;
    uint skyLevel=uint(clamp((lightmap.y-0.03125)/0.9375,0.0,1.0)*15.0+0.5);
    uint lightData=(kind==1u)?skyLevel:uint(level);
    // Bit 18 is unused by the 6-bit RGB payload. Retain leaf occlusion while
    // marking its solar injection invalid: leaf texels are not opaque cubes.
    uint foliage=(id==12203 && kind==1u)?(1u<<18u):0u;
    uint word=foliage|(kind<<24u)|(lightData<<20u)|(rgb.r<<12u)|(rgb.g<<6u)|rgb.b;
    for(int cascade=0;cascade<LIGHT_CASCADES;cascade++) {
        float cellSize=exp2(float(cascade));
        ivec3 cell=ivec3(floor(center/cellSize+fract(cameraPosition/cellSize)))+ivec3(32);
        if(any(lessThan(cell,ivec3(0))) || any(greaterThanEqual(cell,ivec3(64)))) continue;
        imageAtomicMax(voxelMaterial,cell+ivec3(0,0,cascade*64),word);
    }
#endif
}
