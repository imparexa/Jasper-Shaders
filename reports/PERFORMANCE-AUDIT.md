# Jasper Shaders: performance audit and implemented optimizations

Date: 1 November 2026. Input: the two ZIPs attached to this request. These are conservative performance candidates, not Minecraft-benchmarked releases. All three builds retain their original defaults, presets, resolutions, ray/sample budgets, features, and platform capability contracts. Visual equivalence still needs in-game A/B testing; no FPS improvement is claimed.

## What explains the gap?

Your measurements correspond to 12.50 ms/frame at 80 FPS, 11.11 ms at 90 FPS, and 5.56 ms at 180 FPS. Turning colored lighting off saved approximately 1.39 ms in that test. GI off afterward saved no observed frame time. That does not identify individual GPU pass times, but it clearly does not support blaming the entire approximately 6.94 ms gap on colored lighting.

The supplied packs' High presets are different rendering workloads. Complementary High explicitly sets COLORED_LIGHTING=0. More importantly, its surface shadows, cloud integration, reflection path and buffer layout differ substantially. Having similarly named effects does not mean equally expensive implementations. Below are source-derived costs and profiling candidates, not measured attribution of those milliseconds.

| Area | Jasper source finding | Reference comparison / action |
|---|---|---|
| Surface shadows | Iris High has SHADOW_SAMPLES=12, but softShadowFilter uses radius=4 for every value above 4: 16 bilinear footprints × 4 manual comparisons = 64 texels. Each previously fetched front depth, opaque depth and tint unconditionally: up to 192 texture fetches per lighting lookup, plus receiver-plane correction. | Complementary High uses SHADOW_QUALITY=2, usually 2 paired samples (4 SampleShadow calls), with extra samples for certain materials/entities. It uses shadow2D comparison sampling and conditional tint reads. Retained Jasper's entire filter, biases and receiver-plane correction; skipped unnecessary tint/depth reads and zero-contribution surface lookups. Do not compare 64 manual taps with 4 filtered calls as identical quality or exact GPU cost. |
| Shadow geometry | Iris uses reversed culling and voxelizes geometry across the configured volume. High uses 128-block shadow/colored-light ranges and a 2048 shadow map. A 32-chunk view can also be CPU/draw-call limited. | Complementary High requests a 192-block shadow distance. Distance alone does not explain its advantage. Preserved Jasper's culling, resolution and distances. Profile shadow rendering separately from shadow sampling. |
| Clouds | Iris/OptiFine integrate at full screen resolution. High CLOUD_STEPS=32 means a maximum of 128 steps because marchSteps=CLOUD_STEPS*4. Active count adapts to path length; dense rays already stop early. Each three-octave density evaluation can call 24 sine-based hashes; High adds one density evaluation for self-shadowing on occupied samples. | Complementary Unbound High uses CLOUD_QUALITY=2, a different noise implementation and a nominal 32-block integration spacing in deferred1. No claim that every reference ray is cheaper. Ported the exact first-octave empty-density rejection already present on macOS. No new opacity cutoff or lower step count. |
| Water / SSR | High SSR has up to 64 coarse steps, 8 binary-refinement iterations per crossing, and silhouette rejection; multiple crossings may be refined. Water also performs noisy normal construction, lighting, fog and a separate specular shadow lookup. | Complementary's reflection function uses different step/refinement logic (30/38 sample branches), and its default REFLECTION_RES is 0.5 for configured reflection buffers. Those are architectural differences, not a drop-in replacement. Preserved Jasper SSR steps, hit tests, depth reconstruction and resolution. Removed an overwritten initial water-lighting calculation; skip SSR when final Fresnel contribution is zero. |
| AO | Jasper's contact shading is interpolated vertex AO in lightSurface, not a hidden full-screen SSAO pass. | Complementary includes SSAO. Removing AO is neither necessary nor part of this optimization. |
| TAA | Non-jittered full-resolution TAA was using four-fetch manual bilinear sampling for integer-offset current-frame neighbors. Four diagonal probes plus the nine-pixel history-clamp neighborhood used up to 52 fetches where 13 suffice on this grid. | Reused the existing macOS clamped texel-fetch implementation for Iris/OptiFine. Fractional edge-direction filtering and reprojected history interpolation remain unchanged. Up to 39 source-level fetches removed per valid-history pixel; cache/compiler behavior determines the real saving. Float rounding can differ minutely from normalized-coordinate interpolation. |
| Overworld light shafts | Iris performs 32 integration steps per eligible full-resolution pixel, with up to four conservative depth checks at each step. Underwater samples also calculate animated focusing and attenuation. | Preserved all steps and positions. Stop the conservative 2×2 visibility test as soon as a blocked texel establishes zero visibility; skip attenuation/focusing for fully blocked integration samples. macOS already had these exits. |
| End | Aurora remains full-resolution with the original END_VOLUME_STEPS. Iris shafts use 24 samples at half width/height plus a 128×384 directional cache traced through voxel material. | Aurora, planet, rings, colors, movement and shaft sample counts are unchanged. Skip the shaft visibility lookup only where the existing focus function is exactly zero. Lighting propagation is not a dependency of the directional cache. |
| Voxel compute | High has three 64³ cascades and four requested propagation passes: 3,145,728 voxel invocations/frame if the loader honors the configured count. The two lamp and two GI RGBA16F volumes plus R32UI material occupy 27 MiB at High, not the stale 9 MiB comment's one-cascade figure. Interior all-on transport can nominally read/write about 348 MiB/frame before material-neighbor/shadow reads, ignoring cache reuse and boundaries. | Both-off now compiles out propagation memory accesses; GI-off no longer writes unused GI images; opaque lamp-only cells avoid all six neighbor reads. Lamp transport remains enabled when GI alone is enabled because bounced lamp light depends on it. No propagation quality reduction. |
| Targets / bandwidth | Scene, opaque copy, bloom and TAA color use RGBA16F; TAA metadata uses RGBA32F. Its full-resolution three-output pass writes 32 bytes/pixel (112.5 MiB at 1440p), before reads and other passes. Bloom is already half width/height. | Complementary uses R11F_G11F_B10F for main color and several compact normalized targets. Simply changing Jasper's formats can lose HDR precision, signed depth or frame stamps; retained every format and size. The opaque copy is needed for water reflections, and TAA history/metadata are live consumers. |
| Other post effects | Bloom uses two 13-sample half-resolution passes. High already disables DOF and motion blur. Final grading used a depth reconstruction for blindness/darkness even when neither applied. | Kept bloom and post pipeline. Ported macOS's uniform status-effect branch. No new whole-pass removals: pass removal/flip changes require loader and history validation beyond this audit. |

Primary local reference paths: Jasper `shaders/lib/{shadows,lighting,distant_clouds,water,geometry,taa,sunrays,light_propagate}.glsl/.fsh`, `shaders.properties`; Complementary `shaders/lib/lighting/{shadow,mainLighting}.glsl`, `lib/atmospherics/clouds/unboundClouds.glsl`, `lib/materials/materialMethods/reflections.glsl`, `lib/antialiasing/taa.glsl`, `lib/pipelineSettings.glsl`, and `shaders.properties`. See the exact per-platform diffs beside this report. No Complementary code/assets are redistributed in the deliverables.

## Disabled-feature investigation

The uploaded master already has `(COLORED_LIGHTING == 1 || VOXEL_GI == 1)` program conditions for Overworld/Nether propagation, and for End propagation passes 1–5. However:

- The original `light_propagate.glsl` main body is not guarded by that condition. Its COLORED_LIGHTING==0 block contains only a comment. If the loader dispatches it, it still transports lamp values, even with both features off.
- End's first propagation pass is explicitly forced on. It does not build the planet occlusion cache; shadowcomp6 does, reading voxelMaterial directly.
- With GI off, GI neighbor loads are already excluded, but the original still writes every destination GI texel.
- With colored lighting off and GI on, lamp transport is necessary for reflected lamp light. Disabling that would change GI.

Implemented two levels of protection: retained the program conditions and corrected End's first condition, then surrounded propagation's body with a compile-time feature guard. Both-off uses a minimal 1×1×1 workgroup dispatch containing an empty body, rather than relying on zero-group support. If a loader still dispatches it, 64 empty invocations remain, not a whole volume's image traffic. Resource allocation, loader dispatch/barrier overhead and material clears may still exist. This is not a claim of literally zero driver overhead.

The supplied compute wrappers also depend on program conditions for optional propagation pass counts. This candidate does not change their active-feature behavior; verify actual dispatched passes in an Iris capture before changing it. The user's exact Iris version/runtime was not available here, so source configuration is not proof of actual scheduling.

Iris documentation describes compute ordering and workGroups: https://shaders.properties/current/reference/programs/overview/ and https://shaders.properties/current/reference/constants/workgroups/ . The shader-body guard makes disabled lighting's memory behavior independent of whether the loader applies the program condition to a compute-only pass.

End material voxelization remains active with both lighting options off when shafts need it. With lighting and shafts all off, the voxel-write function returns immediately. Image allocations are retained. No compute/images are added to OptiFine or macOS.

## Actual changelog

1. `shadows.glsl.jpt`: Iris front-visible texels return white before opaque/tint reads; fully opaque texels return black before tint reads. Identical binary-depth visibility outcomes; same colored transmission for glass.
2. `lighting.glsl.jpt`: Iris/OptiFine skip surface shadow lookup when N·L or sky factor is zero. Mirrors the existing macOS gate; the lookup has no side effects.
3. `distant_clouds.glsl.jpt`: share the existing macOS first-octave upper-bound rejection. Remaining octave contribution is at most 0.40; samples provably below coverage have zero density.
4. `water.glsl.jpt`: share macOS's octave exit when filter weight has reached zero and all higher frequencies are also zero-weight.
5. `geometry.fsh.jpt`: reuse the initial atlas sample for terrain alpha and water sprite detail; move ordinary surface lighting after the water early return so it is not computed and then overwritten; skip reflection tracing when Fresnel is zero. Some drivers may already eliminate or merge parts of this work.
6. `taa.fsh.jpt`: share clamped direct current-frame neighbor fetches; keep the same 3×3 statistics, edge filter, history rejection, blend strength, sharpening and fractional interpolation paths.
7. `sunrays.glsl.jpt`: Iris conservative occlusion stops on zero; Iris/OptiFine skip zero-visibility scattering calculations. No new threshold.
8. `final.fsh.jpt`: evaluate status depth/fog only when blindness/darkness is active, sharing macOS behavior.
9. Iris `light_propagate.glsl`: compile out both-off work; avoid GI image stores when GI is off; skip opaque-cell lamp neighbor loads when GI is off. Preserve GI's lamp dependency and all-on equations.
10. Iris `voxel_write.glsl`: return when all End voxel consumers are off.
11. `shaders.properties.jpt`: remove the End first-propagation forced-on exception. Other program conditions and all profiles remain identical.
12. `end_volumetrics.glsl.jpt`: avoid occlusion-cache reads when the existing shaft focus is exactly zero. No changes to the shared aurora implementation.
13. Independent version suffix `-perf1`; builder behavior and original migration hashes retained. Added input fingerprints, exact generated-source diffs, regression checks and expanded compile coverage. Historical reports are retained as historical evidence; use the PERFORMANCE documents and current validation reports for this candidate.

macOS already contained many of the safe exits. Its substantive new runtime changes are atlas reuse and zero-Fresnel reflection rejection; its Apple-specific volumetric reconstruction, reflection step cap and handheld lighting remain intact. Cosmetic shared-source comments/whitespace also appear in its diff.

## What was verified

- All three archives built using the existing Python master builder, with current SHA256SUMS.
- Includes, cycles, paths, profile values, menu options, texture references, entry points, GLSL conditional balance, capability separation and explicit ZIP dimension directory entries checked.
- Original settings file bytes and all preset definitions preserved. File membership preserved; only the reviewed shader/configuration changes permitted by the regression suite.
- Mesa/EGL compilation and linking of every discovered program for all shipped presets, default, aurora extrema and post-off combinations; Iris additionally tests both lighting off, GI-only, lamps-only and all voxel consumers off.
- GPU-program reflection verifies no active uniforms in both-off propagation programs, and no GI images in lamps-only propagation. This confirms compilation removes resource use on Mesa, not just the presence of an if statement.
- Numerical property checks cover the binary shadow exit identities, cloud upper bound, monotonic zero-weight water octaves and pixel-grid TAA equivalence. These are mathematical checks, not rendered Minecraft image comparisons.

See `PERFORMANCE-VALIDATION.json`, `performance-build-tests.log`, `performance-numerical-tests.log`, `performance-mesa*.log`, and the three `*-mesa-validation.json` files for counts and results. Mesa uses a software renderer here. It does not emulate Iris/OptiFine patching, NVIDIA performance, Apple drivers or Minecraft resource binding.

## Simple in-game test plan

1. Keep your original shaderpack ZIP for comparison. Install the matching `-perf1` ZIP; the master ZIP is a development project, not an installable shaderpack. Select High in each pack, then explicitly match any custom options that High does not reset (such as sky style). Use the same Iris/mod versions, resource pack and world.
2. Use 2560×1440, 32 chunks, the same simulation distance, unlimited FPS and VSync off. Finish chunk loading first. Stand at a saved position/direction; fix time/weather if possible. Wait 30 seconds after each shader reload for compilation/history to settle.
3. Compare original and perf1 in this order: A, B, A. Record three 30-second measurements per pack; use median FPS plus frame-time/1% low data if available. Do not mix active chunk generation with steady-state measurements.
4. Repeat at: sunlit forest/buildings; sky/cloud horizon; a lake and flowing water; underwater shafts; a dark cave with colored lamps/glass; Nether; End planet/aurora/shafts. Compare screenshots and slow camera movement, especially shadow edges, foliage, water silhouettes and TAA ghosting.
5. On Iris repeat your exact three settings: all on; colored lighting off/GI on; both off. Reload after applying settings. In the End additionally test both off with shafts on, then shafts off. Verify shafts retain island occlusion and there is no light-history flash after re-enabling lighting.
6. Check OptiFine 1.21.4 for shader errors and dimension transitions. On Apple Silicon check macOS's handheld colors, water and volumetric reconstruction using both High and MACOS. Linux compile success is not a substitute for either device test.

## Remaining profiling priorities

First capture per-pass GPU times and distinguish a CPU bottleneck: shadow geometry vs terrain fragment shading; deferred clouds; composite sunrays; water SSR; TAA; propagation; End depth cache. Confirm whether requested four High propagation passes are the four actually dispatched. Check GPU utilization and whether lower resolution materially changes frame time (diagnosis only, not the shipped solution).

The largest likely structural costs remain the 64-comparison shadow filter, full-resolution raymarches and wide history buffers. Replacing them with temporal/reduced-resolution methods or compact formats can change grain, motion response, edges or precision, so this candidate deliberately does not make those substitutions. A profiler capture and matched screenshots should guide any next round. There is no defensible promise of reaching Complementary's 180 FPS from static inspection alone.
