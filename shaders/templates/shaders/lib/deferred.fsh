#include "/lib/common.glsl"
#include "/lib/atmosphere.glsl"
#include "/lib/distant_clouds.glsl"
#ifdef END
#include "/lib/end_volumetrics.glsl"
#endif
@@JASPER CASE iris
#define JASPER_NATIVE_VOLUME_RESOLVE
#ifdef OVERWORLD
#include "/lib/volume_resolve.glsl"
#endif
uniform sampler2D colortex0,depthtex0,depthtex1,depthtex2;
@@JASPER CASE optifine
// OptiFine scans declarations one line at a time for resource/feature setup.
uniform sampler2D colortex0;
uniform sampler2D depthtex0;
uniform sampler2D depthtex1;
uniform sampler2D depthtex2;
@@JASPER CASE macos
#include "/lib/volume_resolve.glsl"
uniform sampler2D colortex0,depthtex0,depthtex1,depthtex2;
@@JASPER END
#define JASPER_TRACE_ONLY
#include "/lib/water.glsl"
in vec2 texcoord;

vec3 opaqueIce(vec3 lit,vec2 uv,float depth,float tag) {
    int axis=int(floor(tag))-2;
    vec3 face=axis==0?vec3(1,0,0):(axis==1?vec3(0,1,0):vec3(0,0,1));
    if(axis>=3) {
        float side=(axis%2==1)?1.0:-1.0;
        face=normalize(axis<=4?vec3(1,0,side):(axis<=6?vec3(0,1,side):vec3(1,side,0)));
    }
    vec3 vp=viewPosition(uv,depth);
    vec3 n=safeNormalize(mat3(gbufferModelView)*face);
    if(dot(n,vp)>0.0) n=-n;
    float grazing=1.0-sat(-dot(safeNormalize(vp),n));
    float strength=ICE_REFLECTION*iceWeight(grazing);
    float sky=sat(fract(tag)*2.0);
    float access=sky*sky*smoothstep(-0.15,0.12,worldDirection(reflect(safeNormalize(vp),n)).y);
    vec3 reflected=sceneReflection(vp,n,access,colortex0,depthtex0);
    strength*=1.0-smoothstep(0.55*far,far,length(vp));
    return iceBlend(lit,reflected,access,strength);
}
@@JASPER CASE iris
#if COLORED_LIGHTING == 0 && VOXEL_GI == 0 && !defined END
const float voxelDistance = 0.0;
#elif COLORED_LIGHT_CHUNKS == 2
const float voxelDistance = 32.0;
#elif COLORED_LIGHT_CHUNKS == 4
const float voxelDistance = 64.0;
#elif COLORED_LIGHT_CHUNKS == 8
const float voxelDistance = 128.0;
#elif COLORED_LIGHT_CHUNKS == 16
const float voxelDistance = 256.0;
#else
const float voxelDistance = 512.0;
#endif
@@JASPER CASE optifine
@@JASPER CASE macos
const float voxelDistance = 0.0;
@@JASPER END
// Iris reads these symbolic format names from the preserved block comment.
// Never macro-expand RGBA16F into a numeric OpenGL enum before directive parsing.
/*
const int colortex0Format = RGBA16F;
const int colortex1Format = RGBA16F;
const int colortex2Format = RGBA16F;
const int colortex4Format = RGBA16F;
*/
const bool colortex0Clear = true;
const vec4 colortex0ClearColor = vec4(0.0,0.0,0.0,1.0);
/* RENDERTARGETS: 0,4 */
layout(location=0) out vec4 shaded;
layout(location=1) out vec4 opaqueCopy;
void main() {
    vec4 opaque=texelFetch(colortex0,ivec2(gl_FragCoord.xy),0);
    vec3 color=opaque.rgb;
    if(ICE_REFLECTION>0.0 && opaque.a>=2.0 && opaque.a<=10.5) {
        float iceDepth=texelFetch(depthtex0,ivec2(gl_FragCoord.xy),0).r;
        if(iceDepth<1.0) color=opaqueIce(color,texcoord,iceDepth,opaque.a);
    }
    float d=texture(depthtex1,texcoord).r;
#ifdef NETHER
    // The Nether does not reliably draw a sky behind unloaded chunks. Fill
    // untouched depth pixels with the SAME atmosphere used on distant terrain.
    // Do this before translucent geometry, retaining later particles and effects.
@@JASPER CASE iris,macos
    if(d>=1.0) {
@@JASPER CASE optifine
    // Use the live opaque depth here, not a potentially stale depth copy.
    if(texture(depthtex0,texcoord).r>=1.0) {
@@JASPER END
        vec3 ray=safeNormalize(viewPosition(texcoord,1.0));
        color=applyFog(atmosphere(worldDirection(ray)),ray*far,0.0);
    }
#endif
#ifdef END
    // Fill every background pixel independently of vanilla sky mesh coverage.
    // Depth keeps islands/obsidian/entities intact; later translucency remains.
    vec3 endRay=worldDirection(viewPosition(texcoord,1.0));
    if(d>=1.0) color=atmosphere(endRay);
    float endDistance=d>=1.0?1100.0:length(viewPosition(texcoord,d));
    color=endAuroraVolume(color,endRay,endDistance);
#endif
// Contact shading is applied on terrain in lightSurface using vertex AO.
    // Do not stamp depth-buffer silhouettes onto surrounding screen pixels.
#ifdef OVERWORLD
@@JASPER CASE optifine
    color=renderDistantClouds(color,texcoord,d);
@@JASPER CASE iris,macos
#if VOLUMETRIC_RESOLUTION == 1 && defined JASPER_NATIVE_VOLUME_RESOLVE
    color=renderDistantClouds(color,texcoord,d);
#elif SKY_STYLE == 1
    bool possibleCloud=true;
    if(d<1.0) {
        vec3 vp=viewPosition(texcoord,d);
        float endpointY=cameraPosition.y+(gbufferModelViewInverse*vec4(vp,1.0)).y;
        float top=CLOUD_HEIGHT+CLOUD_THICKNESS;
        possibleCloud=!((cameraPosition.y<=CLOUD_HEIGHT && endpointY<=CLOUD_HEIGHT)
                     || (cameraPosition.y>=top && endpointY>=top));
    }
    if(possibleCloud) {
    float weight;
    vec4 layer=resolveVolume(depthtex1,texcoord,d,weight);
    // Thin geometry without a matching low-res sample gets an exact evaluation.
    if(weight<0.01) layer=realisticCloudLayer(texcoord,d);
    color=color*layer.a+layer.rgb;
    }
#else
    color=renderCartoonClouds(color,texcoord,d);
#endif
@@JASPER END
#endif
    shaded=vec4(color,1.0);
    opaqueCopy=shaded;
}
