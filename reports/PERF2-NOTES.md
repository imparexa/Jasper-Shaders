# Jasper Shaders perf2 — clouds, sunrays and shadow-filter work

This candidate follows the perf1 build that improved your result by about 5 FPS. It targets expensive rendering work, primarily on Iris. It is not benchmarked in Minecraft and does not promise a particular FPS increase.

## Install and compare

Use `Jasper-Shaders-v1.5.3-perf2-Iris.zip` on your RTX 4070 Ti. Select High and compare with perf1 in the same loaded world, position, time, weather, resolution and render distance. Let each reload settle for 30 seconds.

The new option is under **Clouds → Cloud / Sunray Rendering**:

- **Depth-Aware Reconstruction** (default): evaluate Overworld cloud and sunray radiance at half width and height, then reconstruct it at full screen resolution using scene depth.
- **Full Resolution**: use direct full-resolution cloud/sunray evaluation for comparison. The additional evaluation passes are disabled. Other perf2 improvements remain active.

Compare a cloudy horizon, a sunlit forest, underwater shafts and thin geometry such as fences/leaves. Check movement as well as a still screenshot. Record both FPS and whether you notice softness or edge artifacts. Test Nether and End dimension transitions too.

## What actually changed

**Iris Overworld volumetrics:** two small evaluation passes plus full-resolution depth-aware resolves replace repeated full-resolution integration. At 2560×1440, each evaluation pass processes 921,600 pixels instead of 3,686,400 before any full-resolution fallbacks. This reduces the base pixel count of those expensive integrations by 75%; it does not imply a 75% reduction in total frame time. Extra resolve work, extra passes and fallback frequency count against the saving.

Cloud density, colors, self-shadowing, movement, maximum ray steps and sunray integration counts remain the same. The resolve rejects samples from incompatible depths or sky/geometry categories. When a pixel has no suitable coarse sample, it performs the original full-resolution integration. Terrain, entities, water, SSR, TAA and final output remain full resolution. The existing macOS implementation provided the foundation; its modules are now shared through the master build system rather than duplicated.

**Visual tradeoff:** reconstruction is an approximation, unlike the mostly equivalent perf1 edits. Fine cloud detail and shaft noise may look slightly softer or different. Depth checks and fallback protect silhouettes but do not establish perfect image equivalence. No new temporal history is added. Use Full Resolution to isolate the effect of this change. End aurora and planet shafts keep their existing independent pipeline.

**Iris shadow filter:** the same six/eight-texel-wide separable tent is evaluated directly at integer texels. The old implementation packed weights into normalized bilinear sample coordinates and immediately unpacked them into manual texel comparisons. Removing that detour avoids divisions, coordinate reconstruction and interpolation bookkeeping. The footprint, receiver-plane correction, shadow resolution and configured softness remain unchanged. High still evaluates up to 64 texels; this is not a replacement with noisy lower-sample temporal shadows, and the remaining shadow cost may still be significant.

**Sunray transforms on Iris/OptiFine:** transform the ray origin and direction once outside the loop, then construct each sample's shadow position by an affine combination. This is the method already used on macOS. It removes repeated matrix transforms without changing ray positions mathematically; small floating-point differences are possible at visibility boundaries.

**macOS:** keeps the existing reconstruction, native cloud path and handheld-lighting features. Most major savings in this candidate are specific to Iris, because macOS already had reduced-resolution volumetrics.

No features, ray-step budgets, shadow resolutions, reflection settings, colored-lighting quality or existing preset definitions were removed or lowered. There is one new Iris rendering-method option, enabled by default. The implementation's internal volumetric resolution has changed explicitly as described above.

## Pipeline and compatibility

Iris Overworld: deferred = cloud evaluation → deferred1 = full-resolution cloud resolve and opaque copy → translucent geometry → composite = sunray evaluation → composite1 = main composite and ray resolve → composite2/3 = horizontal/vertical bloom → composite4 = TAA. `colortex3` is reused for cloud and sunray radiance at different stages; the scene and opaque-copy targets retain their existing formats. The additional half-resolution RGBA16F target uses about 7 MiB per backing image at 1440p.

Iris Nether and End wrappers keep their previous ordering. OptiFine gains no compute/images, and macOS remains within its existing GLSL capability ceiling. The original Python build system still creates all three packs, including explicit dimension directories required by OptiFine.

## Verification

- 23 unit/property/pipeline tests passed.
- 2,811 program-link checks and 5,292 shader-stage compilations passed on Mesa llvmpipe, covering all profiles, disabled-feature combinations and the new Iris native/cartoon modes.
- Synthetic rendered comparisons of old/new shadow filters covered 24,576 pixels across two kernel sizes and three texture sizes. Largest absolute linear-channel difference: 0.00000656. This is a mathematical/rendering regression check, not a Minecraft screenshot comparison.
- Synthetic volume tests preserve constant radiance and correctly request full-resolution fallback for a one-pixel foreground strip with no matching coarse depth sample.
- Include paths, GLSL conditionals, resources, platform constraints, ZIP structure and checksums validated by the builder.
- Exact changes relative to perf1 are in `reports/perf2-iris.diff`, `perf2-optifine.diff`, `perf2-macos.diff`. Machine-readable evidence is in `PERF2-VALIDATION.json`, `perf2-gpu-pixel-tests.json`, `perf2-unit-tests.log` and `perf2-mesa.log`.

Still required: actual Iris/NVIDIA, OptiFine 1.21.4 and Apple Silicon runtime tests; Minecraft visual comparison; FPS/frame-time measurements. A GPU capture is still needed to determine whether shadows, clouds, rays, CPU draw submission or another pass dominates your particular scene. No NVIDIA timing is inferred from the software renderer.
