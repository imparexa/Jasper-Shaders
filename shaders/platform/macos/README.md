# Jasper shaders v1.5 — Soft Shadows — All Presets

A second performance pass on the Mac-only shaderpack. Intended for macOS/Iris,
including Apple Silicon. No compute shaders, custom images, or required advanced
features have been added.


## Soft-shadow update

Every preset now softens its existing shadow filter using the existing
TAA history. Shadow samples are distributed across a wider footprint over time
instead of repeatedly sampling fixed offsets. This targets the
blocky shadow edges in the supplied screenshot, not Minecraft's block textures.

No extra shadow samples, blur passes, buffers, or higher shadow-map resolution
are added. The MacOS preset values and the colored profile names are unchanged.
There is a small amount of additional sampling arithmetic; preserving exactly
35 FPS cannot be guaranteed without a test on the user's Mac.

Shadows > Shadow softness: default 1.0; 0 restores the previous filter.
Keep TAA enabled for smoothing. This filter applies to MacOS, Low, Medium, High, Ultra and Extreme, using each
preset's original sample count. Low may show more edge grain with its single tap.
Fine edge grain can be visible during motion, and newly exposed edges need a
few frames to settle. Full-screen blur and texture blur are not applied.

A synthetic edge test checks the two-tap budget and compares stationary temporal
smoothing against the previous filter. It uses the pack's shadow GLSL and a CPU
approximation of its history clamp, not an in-game or Apple GPU test. Separate
compilation checks cover MacOS with TAA disabled and softness set to zero.

## Install and select the new profile

Put Jasper-shaders-v1.5-Mac-Soft-Shadows-All-Presets.zip in your instance's shaderpacks folder.
Select that ZIP in Iris, open Shader Pack Settings, and cycle the profile button
to the BLUE MacOS profile. Apply the settings. The default remains unchanged;
selecting the ZIP alone does not automatically select MacOS.

Profiles: MacOS (blue), Low (green), Medium (yellow), High (orange/gold),
Ultra (red), Extreme (purple). Low through Extreme keep their existing quality
values. Switching back to them also restores the original sampling budgets for
the new performance controls, so MacOS settings cannot leak into another preset.

## MacOS profile

This prioritizes FPS while retaining every effect enabled by Medium. It does not
remove clouds, sun rays, bloom, TAA, water waves, reflections, rain sheen, fog,
corner shading, or shadow tint. Depth of field and motion blur remain off, as in
Medium; they can still be enabled manually.

| Setting | Medium | MacOS |
| --- | --- | --- |
| Cloud/ray buffer width and height | 1/2 | 1/4 |
| Maximum cloud integration samples | 96 | 64 |
| Air/underwater sun-ray samples | 32 | 16 |
| Shadow filtering samples | 4 | 2 |
| Water reflection march samples | 32 | 24 |
| Shadow map | 1024 | 1024 |
| Shadow radius | 4 chunks | 4 chunks |
| Cloud distance | 3000 blocks | 3000 blocks |
| Cloud self-shadowing | Balanced | Balanced |
| Bloom strength | 0.06 | 0.06 |
| TAA and rain surface sheen | On | On |

World geometry, water rendering and TAA stay at full display resolution. The
MacOS volume buffer has one-quarter as many pixels as the previous Medium volume
buffer. This is not an overall FPS multiplier: geometry, post-processing,
reconstruction, and edge fallback still have a cost.

Tradeoffs: clouds and shafts have softer fine detail; fewer shadow taps may look
less smooth, and fewer reflection samples may miss small features. Effects are
retained, but output is not pixel-identical. Performance > Volumetric rendering
can be changed to Optimized (half-size) or Native (full-size) if preferred.

## Further optimizations applied to every profile

- Skip full-screen cloud reconstruction where the visible terrain and camera
  lie on the same side of the cloud layer, making any cloud intersection impossible.
- Transform a sun ray's origin and direction into shadow space once rather than
  repeating matrix transforms for every integration step.
- Keep the conservative 2x2 shadow test, but stop reading when one sample proves
  the ray is blocked; skip scattering calculations for that blocked sample.
- Skip sun-ray reconstruction when the sun is below its existing activation
  threshold or the camera is in lava/powder snow.
- Avoid the unused terrain-lighting calculation for water, which computes its
  own surface lighting later in the shader.
- Skip wave noise octaves whose existing distance filter removes them entirely.
- Skip water-highlight shadow reads when the highlight contribution is zero.
- Skip depth sampling for blindness/darkness when neither status effect is active.

The first optimization pass's depth-aware volume reconstruction, exact fallback
at unmatched foreground edges, TAA sample savings, and shadow-read early exits
are retained. Original license and block/item mappings are unchanged.

## Validation and performance limits

78 programs compile and link in each of 11 configurations: defaults, all six
profiles, cartoon sky, camera effects, TAA disabled, and flat water. Total:
858 program links and 1716 stage compilations, covering Overworld, Nether and End.
Driver: Mesa software OpenGL constrained to OpenGL 4.1 / GLSL 410.

Synthetic rendering tests exercise cloud rendering/reconstruction and air and
underwater sun rays, check finite output/framebuffer completeness, and verify a
one-pixel foreground silhouette does not inherit background clouds. Both Medium
and MacOS configurations were checked. These scenes are not Minecraft gameplay.
All six profile color codes were decoded and checked with Java Properties.
Preset values, allowed option values, reset behavior, ZIP CRC and includes are
also checked. Validation reports are included.

The previous version produced about 24 FPS on the user's M2 at Medium. Reaching
35 FPS would require about 31% less frame time. This version is designed to
reduce the expensive work further, but 35 FPS is a target, not a measured result.
No Minecraft run, Apple GPU benchmark, or in-game menu screenshot was available.
Compare the same location, view, render distance, resolution, weather and time.

Technical references:
https://shaders.properties/current/reference/shadersproperties/shader_settings/
https://shaders.properties/current/reference/shadersproperties/rendering/
https://shaders.properties/current/reference/programs/deferred/

Copyright and distribution restrictions remain in LICENCE, unchanged.
