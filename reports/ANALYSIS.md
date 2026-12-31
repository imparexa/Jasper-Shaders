> Historical report: the original zero-change migration. For the current End port, read END-PORT.md.

# Migration analysis and validation

## Scope and preservation

The three supplied archives were extracted and compared by output path, SHA-256 content, and line similarity. No similarly named file was substituted based on its name. All original files—including resources, licenses, documentation, settings, presets and legacy tools—are reconstructed.

| Input | Release label requested | Files | Uncompressed bytes |
| --- | --- | ---: | ---: |
| Jasper-shaders-v1.5.3(2).zip | Iris 1.5.3 | 319 | 541,393 |
| Jasper-shaders-v1.4-OptiFine-Edition.zip | OptiFine 1.5 | 246 | 443,942 |
| Jasper-shaders-v1.5-MacOS-Optimized.zip | macOS 1.5 | 198 | 146,184 |

There are 351 distinct output paths. Of these, 127 exist identically in all three packs, 54 exist identically in two, 113 exist in only one, and 57 have differing contents across platforms. Of the differing paths, 44 shader/configuration files are represented as unified templates; non-shader historical documents and tools remain separate. `file-inventory.json` records every path, platform presence, exact hashes, classification and pairwise line similarity. Values near zero indicate different content; one indicates identical line sequences (hashes additionally distinguish byte differences). `original-shader-differences.diff` contains the complete shader differences, not a selected sample.

## Decisions grounded in source

| Area | Preserved distinctions |
| --- | --- |
| Iris lighting | voxel sampling/writes, light propagation compute passes, custom images, emission attributes, cascade distance settings, colored handheld lights and GI |
| OptiFine lighting | scalar shadow visibility, ordinary warm lightmap/held-light fallback, emission material mapping; no voxel modules or colored-light palette |
| OptiFine loader | individual uniform declarations retained where its scanner expects them; no Iris resource requirements |
| macOS lighting | source-color handheld lighting without voxel sampling; colored glass transmission retained as a separate shadow feature |
| macOS volumes | separate cloud/ray volume passes and depth-aware reconstruction; colortex3 scale selected by VOLUMETRIC_RESOLUTION; stage order differs |
| macOS performance | cloud density early rejection, water octave cutoff, reflection-step cap, precomputed shadow-ray transforms, skipped fully occluded ray work, conditional shadow/highlight work, direct texel sampling in TAA, temporal shadow softness |
| Shadows | Iris receiver-plane/tent transmission filtering, OptiFine scalar spiral PCF and macOS temporal soft filtering remain distinct |
| Nether | OptiFine boundary fog helper and final distance veil remain intact |
| End | newer celestial/aurora/planet depth-cache/ray passes exist only in Iris; fallback packs retain their original End atmosphere |
| Presets | platform-specific LOW/MEDIUM/HIGH/ULTRA values, Iris/macOS EXTREME, and macOS MACOS preset retained; 57 exactly common tokens centralized |

The template system shares exact common sections, not guessed semantic equivalences. It deliberately preserves different algorithms even where their names match. This yields a reliable zero-change starting point; later interface changes still need review of each caller and implementation.

## Validation results

- Release-mode checksum regeneration and running from a different working directory with spaces passed. Original upload hashes remain unchanged.
- Every one of the 763 output file instances matches the corresponding uploaded file byte-for-byte. ZIP metadata/compression differs; archive-byte identity is not claimed.
- All ZIPs pass CRC and exact read-back checks. No duplicate names, case collisions, unsafe paths or unexpected parent folder.
- Required dimension entry points, fragment/vertex partners, includes, cycles, conditional nesting, texture and configured-program references, profile option names and platform capability contracts pass.
- 13 builder regression tests pass, including a single water edit propagated to all platforms, every shared preset token propagated to applicable profiles, isolated macOS edits, incompatible compute rejection, missing includes, cycles, malformed templates, output collisions, path traversal and deterministic ZIP reproduction.
- Optional Mesa llvmpipe checks compile and link all discovered graphics and compute programs under the default settings and every named preset. Iris: 570 program links / 1,008 stage compilations. OptiFine: 360 / 720. macOS: 546 / 1,092. Total: 1,476 links / 2,820 stages. See the three `*-mesa-validation.json` reports.
- The supplied original Iris validator additionally passed 1,825 graphics links / 3,650 stages; the OptiFine validator passed 936 / 1,872. Their logs are retained as supplementary evidence.
- The original macOS validator aborts on a stale assertion requiring 72 graphics programs; the actual pack has 78. The new optional runner discovers programs and passes all 78 across all seven configurations. The original validator is retained unchanged for byte preservation.

No Minecraft runtime, real NVIDIA/Apple GPU, Apple OpenGL driver, loader patching, screenshots, visual comparison or performance benchmark was tested. Mesa results do not prove those. Static checks cover explicit includes/resources and known forbidden platform features, not every possible GLSL semantic or future extension. The Windows batch launcher was inspected but not executed on Windows.
