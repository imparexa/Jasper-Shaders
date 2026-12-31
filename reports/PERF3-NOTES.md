# Jasper Shaders perf3 — temporal surface-shadow test

This is an Iris test candidate built on your visually approved perf2 version (about 105 FPS in your test). It targets surface-shadow filtering. It has not been benchmarked in Minecraft; the amount of this cost on your machine is still unmeasured.

## What to install

Install `Jasper-Shaders-v1.5.3-perf3-Iris.zip`. Keep perf2 for comparison. Select High, then open **Shadows → Surface Shadow Filter**.

| Mode | Purpose |
|---|---|
| Temporal (Test) — default | Samples the existing soft-shadow footprint over multiple frames using the existing TAA. High uses 16 texel samples per lookup instead of 64. |
| Full (perf2 Reference) | Uses the complete deterministic perf2 filter. This is the visual reference and immediate fallback. |
| Diagnostic: Shadows Off | Returns unshadowed surface visibility. This is visibly incorrect on purpose, to estimate the cost of surface filtering. Do not use it as the finished look. |

The diagnostic does **not** disable shadow-map rendering, voxelization, GI shadow injection, or sunray/planet occlusion. The FPS difference isolates the surface-visibility path and its downstream compiler effects; it is not the total cost of everything related to shadows.

## Changes

- Retained the same tent-shaped shadow footprint, shadow-map resolution, range, normal bias, bounded receiver-plane correction, colored transmission, and distance fade.
- Split the full footprint into 2×2 groups. Each group chooses one texel with probability proportional to its original tent weight and contributes the group's total weight. The expected result equals the original four weighted texels, without changing the intended blur width.
- Changed the choices each frame with a per-pixel/per-group scrambled low-discrepancy sequence. Existing TAA combines the resulting frames; no new pass, history texture, buffer, or compute shader was introduced.
- High/Ultra/Extreme use 16 samples instead of 64; Low/Medium use 9 instead of 36. These counts concern this surface filter, not every shader pass or every texture fetch: colored shadow texels may require more than one texture read.
- TAA off automatically restores Full mode when Temporal is selected. The first two frameCounter values also use Full while history initializes.
- Vertex and compute shaders are explicitly excluded from fragment-only temporal sampling. GI's deterministic four-corner filteredShadowTap remains unchanged.
- Retained all perf2 cloud/sunray reconstruction and all colored-lighting features. End aurora, planet and shaft algorithms were not edited.

**This changes the sampling method and is not pixel-identical frame by frame.** Grain, shimmer, TAA clamp bias, or ghosting can occur around moving shadows and newly revealed surfaces. Matching the expected tent filter does not guarantee that a finite, clamped TAA history matches the reference. These are the main in-game acceptance checks. If objectionable, choose Full; no code editing is needed.

OptiFine and macOS are unchanged: their rebuilt ZIPs are byte-for-byte identical to the perf2 archives. They remain in the complete master project's `dist/` folder. Only the Iris release advances to perf3.

## Simple test

1. Use the same loaded world/position/direction, High, 1440p and 32 chunks. Keep colored lighting and GI settings the same. Wait about 30 seconds after applying each mode.
2. Record steady FPS in **Full → Temporal → Full** order. Use a sunlit scene with buildings, tree shadows and colored glass. Keep time/weather fixed if practical.
3. Briefly record **Diagnostic: Shadows Off**, then return to Temporal. If disabling surface shadows barely changes FPS, this path is not the main remaining limit in that scene. Do not attribute that small gain to the whole shadow pipeline.
4. In Temporal, move slowly and turn quickly. Inspect fences, leaves, moving entities, water highlights and colored-glass shadows, including morning/evening. Compare noise and ghosting against Full.
5. Test entering/exiting caves, switching dimensions, and TAA off. The latter should use the full filter, not leave static random shadow samples.

Please compare the modes within this same ZIP first; that keeps the rest of the rendering pipeline matched. The requested feedback is the Full / Temporal / Diagnostic FPS figures and whether Temporal's moving edges look acceptable.

## Validation and limits

- All three packs rebuilt with the existing master builder; paths, includes, configuration values, entry points, platform restrictions and explicit ZIP dimension folders validated.
- 26 unit/property/pipeline checks passed, including the mathematical expectation of each weighted 2×2 group.
- Iris: every program compiled and linked on Mesa llvmpipe for the existing test matrix plus Full, Diagnostic and Temporal-with-TAA-off modes. See `PERF3-VALIDATION.json` for counts.
- Synthetic rendered tests verify Full matches perf2, TAA-off and startup select the reference, Diagnostic returns white visibility, clear/opaque interior regions remain stable, and large frame counters stay finite.
- Over 1,024 synthetic frames, the temporal average approaches the original tent with High RMSE about 0.000456 in linear channels. This long average is a statistical correctness test, **not** a claim that Minecraft's short TAA history achieves that error or is free of shimmer.
- Exact source changes are in `reports/perf3-iris.diff`. Current results are `perf3-unit-tests.log`, `perf3-mesa.log`, and `perf3-gpu-tests.json`.

Still required: your NVIDIA/Iris FPS measurement and Minecraft motion/visual checks. No RTX performance estimate is inferred from software-renderer results. This addresses one suspected bottleneck; it does not establish why every remaining millisecond differs from Complementary.
