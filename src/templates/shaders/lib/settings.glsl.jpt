#ifndef JASPER_SETTINGS
#define JASPER_SETTINGS
@@JASPER CASE iris
#define SHADOW_DISTANCE_CHUNKS 8 // [2 4 8 16 32] Requested shadow radius in chunks.
#define COLORED_LIGHT_CHUNKS 8 // [2 4 8 16 32] Colored light and GI radius in chunks.
#define ORE_COLORED_LIGHT_STRENGTH 0.10 // [0.0 0.05 0.10 0.15 0.25 0.35 0.5 0.75 1.0] Faint light around glowing ores, excluding coal.
#define COLORED_LIGHTING 1 // [0 1] World-space colored block light.
#define VOXEL_GI 1 // [0 1] Diffuse bounce lighting.
#define COLORED_LIGHT_STRENGTH 1.0 // [0.5 0.75 1.0 1.25 1.5 2.0]
#define GI_STRENGTH 1.0 // [0.0 0.5 0.75 1.0 1.5 2.0]
#define GLASS_COLOR_STRENGTH 0.9 // [0.0 0.5 0.75 0.9 1.0]
#define LIGHT_PROPAGATION 4 // [2 4 6] Updates per frame; higher settles faster.
#define SHADOW_FILTER_MODE 1 // [0 1 2] Full reference, temporal tent, or diagnostic surface shadows off.
@@JASPER CASE optifine
@@JASPER CASE macos
#define GLASS_COLOR_STRENGTH 0.9 // [0.0 0.5 0.75 0.9 1.0]
#define SHADOW_DISTANCE_CHUNKS 8 // [2 4 8 16 32] Requested shadow radius in chunks.
@@JASPER END
#define PLANT_SWAY 1 // [0 1]
#define TAA 1 // [0 1]
#define TAA_EDGE_STRENGTH 0.75 // [0.0 0.25 0.5 0.75 1.0]
#define TAA_BLEND 0.85 // [0.65 0.75 0.85 0.90 0.95]
#define TAA_CLAMP 1.0 // [0.75 1.0 1.25 1.5]
#define TAA_SHARPNESS 0.15 // [0.0 0.1 0.15 0.25 0.35]
@@JASPER CASE iris
#define VOLUMETRIC_RESOLUTION 2 // [1 2] Native or depth-aware reconstructed volumes.
@@JASPER CASE optifine
@@JASPER CASE macos
#define VOLUMETRIC_RESOLUTION 2 // [1 2 4] Native, half, or quarter width/height.
#define SUNRAY_STEPS 32 // [12 16 24 32] Air and underwater integration samples.
#define REFLECTION_STEP_LIMIT 0 // [0 16 24 32] 0 follows reflection quality; otherwise limits ray steps.
@@JASPER END
#define SKY_STYLE 1 // [0 1] Cartoony or realistic sky and clouds.
#define END_VOLUME_STEPS 32 // [16 24 32 48] World-space aurora integration quality.
#define END_AURORA_STRENGTH 1.0 // [0.0 0.5 0.75 1.0 1.25 1.5]
@@JASPER CASE iris
#define END_SHAFT_STRENGTH 1.0 // [0.0 0.5 0.75 1.0 1.5 2.0]
@@JASPER CASE optifine,macos
@@JASPER END
#define CLOUD_STEPS 32 // [16 24 32 48] Maximum cloud sampling quality.
#define CLOUD_THICKNESS 88.0 // [32.0 48.0 64.0 88.0 120.0 160.0] Vertical depth in blocks.
#define CLOUD_HEIGHT 192.0 // [128.0 160.0 192.0 224.0 256.0 320.0] Base altitude.
#define CLOUD_COVERAGE 0.5 // [0.0 0.25 0.5 0.75 1.0] Clear sky to overcast.
#define CLOUD_DENSITY 1.0 // [0.25 0.5 0.75 1.0 1.5 2.0] Opacity multiplier.
#define CLOUD_SCALE 150.0 // [75.0 100.0 150.0 200.0 300.0] Horizontal cloud size.
#define CLOUD_SPEED 1.0 // [0.0 0.25 0.5 1.0 1.5 2.0] Wind speed multiplier.
@@JASPER CASE iris,macos
#define CLOUD_DISTANCE 4000.0 // [2000.0 3000.0 4000.0 6000.0] Independent cloud range.
@@JASPER CASE optifine
#define CLOUD_DISTANCE 6000.0 // [2000.0 3000.0 4000.0 6000.0] Independent cloud range.
@@JASPER END
#define CLOUD_SHADOW_QUALITY 1 // [0 1 2] Cheap, balanced or detailed self-shadowing.
@@JASPER CASE iris,optifine
#define SHADOW_SAMPLES 12 // [1 4 8 12 20] Shadow filter taps.
@@JASPER CASE macos
#define SHADOW_SOFTNESS 1.0 // [0.0 0.5 1.0 1.5 2.0] Temporal soft edges for every shadow preset.
#define SHADOW_SAMPLES 12 // [1 2 4 8 12 20] Shadow filter taps.
@@JASPER END
#define CORNER_CURVE 1.8 // [1.0 1.3 1.6 1.8 2.0 2.5] Corner occlusion response.
#define CORNER_SUN_SHADING 0.65 // [0.0 0.35 0.55 0.65 0.75 0.85] Sunlight occlusion in terrain corners.
#define SKY_AMBIENT 0.85 // [0.5 0.65 0.75 0.85 1.0 1.15] Overworld ambient skylight brightness.
#define CORNER_SHADING 1.25 // [0.0 0.5 0.75 1.0 1.25 1.5] Terrain corner shading strength.
#define WATER_BLUE 0.35 // [0.0 0.2 0.35 0.5 0.75 1.0] Blue tint amount.
#define WATER_CLARITY 0.75 // [0.0 0.25 0.5 0.75 1.0] Higher is more transparent.
#define ICE_REFLECTION 1.0 // [0.0 0.25 0.5 0.75 1.0 1.25 1.5 2.0]
#define WATER_REFLECTION 1.4 // [0.0 0.5 1.0 1.4 1.8 2.2] Fresnel reflection strength.
#define WATER_WAVES 0.65 // [0.0 0.25 0.5 0.65 0.85 1.0 1.5] Wave normal strength.
#define WATER_CAVE_BRIGHTNESS 1.0 // [0.0 0.5 0.75 1.0 1.25 1.5] Local-light scattering multiplier in sheltered water.
#define WATER_QUALITY 2 // [0 1 2 3] Number of procedural wave octaves.
#define REFLECTION_QUALITY 2 // [0 1 2 3] Water SSR: sky only, 32, 64, or 96 steps.
#define RAINBOW_BLOCK_OUTLINE 0 // [0 1] Subtle rainbow selected-block outline.
#define ORE_GLOW_STRENGTH 0.25 // [0.0 0.15 0.25 0.4 0.6] Subtle mineral surface glow. Zero disables it.
#define LIGHT_SOURCE_STRENGTH 0.75 // [0.5 0.65 0.75 0.85 1.0] Lamp emission; surrounding light dims more gently.
#define BLOOM_STRENGTH 0.12 // [0.0 0.06 0.12 0.18 0.25 0.4]
#define FOG_DENSITY 1.0 // [0.0 0.5 0.75 1.0 1.25 1.5 2.0]
#define NIGHT_SATURATION 0.85 // [0.4 0.55 0.7 0.85 1.0] Night colour multiplier; bright lights retain their colour.
#define NIGHT_HAZE 1.0 // [0.0 0.5 0.75 1.0 1.25 1.5 2.0] Overall nighttime atmospheric fog.
#define NIGHT_FOG_STRENGTH 1.0 // [0.0 0.35 0.7 1.0 1.5] Subtle lowland mist after sunset.
#define GROUND_MIST_DEPTH 3.0 // [1.0 2.0 3.0 4.0 6.0] Mist depth above visible surfaces in blocks.
#define SATURATION 1.05 // [0.0 0.5 0.8 1.0 1.05 1.1 1.2 1.4]
#define CONTRAST 1.0 // [0.8 0.9 1.0 1.1 1.2]
#define EXPOSURE 1.0 // [0.5 0.7 0.85 1.0 1.15 1.3 1.5 2.0]
#define VIGNETTE 0.12 // [0.0 0.08 0.12 0.2 0.3]
#define MOTION_BLUR 0 // [0 1] Camera motion blur. No object motion vectors.
#define DOF 0 // [0 1] Center-focused depth of field.
#define DOF_STRENGTH 0.6 // [0.25 0.4 0.6 0.8 1.0]
#define WET_SURFACES 1 // [0 1]
const int shadowMapResolution = 2048; // [512 1024 2048 4096]
@@JASPER CASE iris
// Iris reads literal shadowDistance constants after preprocessing.
#if (COLORED_LIGHTING == 1 || VOXEL_GI == 1) && COLORED_LIGHT_CHUNKS > SHADOW_DISTANCE_CHUNKS
#define DISTANCE_CONFLICT 1
#define EFFECTIVE_SHADOW_CHUNKS COLORED_LIGHT_CHUNKS
#else
#define DISTANCE_CONFLICT 0
#define EFFECTIVE_SHADOW_CHUNKS SHADOW_DISTANCE_CHUNKS
#endif
#if EFFECTIVE_SHADOW_CHUNKS == 2
const float shadowDistance = 32.0;
#elif EFFECTIVE_SHADOW_CHUNKS == 4
const float shadowDistance = 64.0;
#elif EFFECTIVE_SHADOW_CHUNKS == 8
const float shadowDistance = 128.0;
#elif EFFECTIVE_SHADOW_CHUNKS == 16
const float shadowDistance = 256.0;
#else
const float shadowDistance = 512.0;
#endif
#if COLORED_LIGHT_CHUNKS == 2
#define LIGHT_CASCADES 1
#elif COLORED_LIGHT_CHUNKS == 4
#define LIGHT_CASCADES 2
#elif COLORED_LIGHT_CHUNKS == 8
#define LIGHT_CASCADES 3
#elif COLORED_LIGHT_CHUNKS == 16
#define LIGHT_CASCADES 4
#else
#define LIGHT_CASCADES 5
#endif
@@JASPER CASE optifine
const float shadowDistance = 96.0; // [32.0 48.0 64.0 96.0 128.0 160.0]
@@JASPER CASE macos
// Iris reads literal shadowDistance constants after preprocessing.
#define DISTANCE_CONFLICT 0
#define EFFECTIVE_SHADOW_CHUNKS SHADOW_DISTANCE_CHUNKS
#if EFFECTIVE_SHADOW_CHUNKS == 2
const float shadowDistance = 32.0;
#elif EFFECTIVE_SHADOW_CHUNKS == 4
const float shadowDistance = 64.0;
#elif EFFECTIVE_SHADOW_CHUNKS == 8
const float shadowDistance = 128.0;
#elif EFFECTIVE_SHADOW_CHUNKS == 16
const float shadowDistance = 256.0;
#else
const float shadowDistance = 512.0;
#endif
@@JASPER END
const float sunPathRotation = -25.0;
const float shadowIntervalSize = 2.0;
const float ambientOcclusionLevel = 1.0;
const float wetnessHalflife = 80.0;
const float drynessHalflife = 160.0;
const float centerDepthHalflife = 0.5;
const bool shadowHardwareFiltering = false;
@@JASPER CASE iris,macos
// Compare real depth samples before filtering; interpolated depths leak at hills.
const bool shadowtex0Nearest = true;
const bool shadowtex1Nearest = true;
const bool shadowcolor0Nearest = true;
@@JASPER CASE optifine
@@JASPER END
#endif
