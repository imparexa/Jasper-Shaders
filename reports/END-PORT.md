# End update port — OptiFine/macOS 1.5.1

## Delivered

- The ringed planet, atmospheric halo, procedural bands, ring overlap and ring shadows now use the same `src/shared/shaders/lib/end_celestial.glsl` on all three builds.
- The moving world-space volumetric aurora now uses the common portion of `src/templates/shaders/lib/end_volumetrics.glsl.jpt` on all three builds. It retains Iris's density, colors, altitude, animation, depth bounds and integration algorithm.
- End sky composition and aurora application are shared in the atmosphere/deferred templates. Terrain fog continues to exclude celestial artwork. The macOS aurora is applied in its existing full-resolution deferred1 resolve stage, without changing cloud/ray pass scheduling or resolution.
- Both ports gain the End Atmosphere menu, Aurora Brightness and Aurora Volume Quality controls and translations.
- LOW/MEDIUM/HIGH/ULTRA use 16/24/32/48 aurora samples; macOS EXTREME uses 48, MACOS uses 16. The preset tokens are stored once in `config/shared-presets.json`.
- OptiFine and macOS versions advance from 1.5 to 1.5.1. Iris stays at 1.5.3, with all its packaged files byte-identical to the uploaded master build.
- Existing lighting restrictions, Nether fixes, water effects, shadows and macOS optimizations remain unchanged.

## Skipped as requested: terrain-shadowed planet shafts

Iris's implementation is not a standalone sky effect. It uses voxel occupancy, light cascades, a compute-generated planet-aligned depth cache, a custom image sampler, and a separate scattering/resolve path. Those dependencies are not available in these two fallback pack implementations. The port does not ship these dependencies, expose a nonfunctional shaft control, or replace them with an unshadowed imitation.

A different raster-based shaft implementation would be separate feature development and would need its own occlusion, visual and performance validation. This is a limitation of directly porting the existing implementation, not a claim that no form of shafts could ever run on either platform.

## Validation performed

- 15 Python regression tests passed. Tests enforce unchanged Iris contents, the exact approved fallback file set, identical shared planet/aurora code, correct macOS pass integration, no leaked voxel/compute resources, and the prior build-system safeguards.
- Each port adds only `shaders/lib/end_celestial.glsl` and `shaders/lib/end_volumetrics.glsl`. It changes five shader/configuration files: atmosphere, deferred, settings, shader properties and English translations. SHA256SUMS is also refreshed. All other original files retain their original bytes.
- ZIP CRC, read-back, required programs, includes, shader conditional balance, texture/program references, menu/profile options and platform guards pass.
- Mesa llvmpipe compiled and linked the default settings, all named presets, aurora disabled, and maximum aurora strength/quality. Detailed results are in `*-mesa-validation.json`; the current log is `end-port-mesa.log`.
- No in-game screenshots, loader integration test, real NVIDIA/Apple GPU execution or FPS benchmark was performed. The OpenGL context is Mesa compatibility mode, not Apple's driver.

## In-game checks before publishing

Compare against Iris's End look at the same time/location. View the planet and rings while rotating; walk behind islands/obsidian to check occlusion. Fly below, through and above the aurora layer (Y136–248), and test the 0 brightness option and every preset. Check water/transparent surfaces, held items, sky transitions, respawn and dimension switching. Confirm no shader errors and measure frame time on each target platform.

The newly enabled aurora adds rendering work in the End; unchanged performance is not promised. The MACOS profile uses 16 samples, and users can reduce quality or set Aurora Brightness to 0 if needed. Existing Overworld/macOS cloud resolution controls are unchanged and do not change aurora resolution.

## Future edits

Edit the shared planet source or the common aurora template once; builds propagate those edits automatically. The lower Iris-only CASE in `end_volumetrics.glsl.jpt` continues to own planet shafts. Build with `python build.py` or `build.bat`.

Original migration hashes in `baseline/` are retained. `--check-baseline` still intentionally detects the ports' changes; `--check-baseline --variant iris` passes. The regular test suite now permits only the reviewed End-port changes instead of expecting no changes at all.

Historical input documentation, original validators and older migration reports are retained for provenance; they are not current feature/test evidence. Use this report, `end-port-tests.log`, `end-port-mesa.log`, and current `dist/*-validation.json` for this update.
