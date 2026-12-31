# Jasper Shaders

Minecraft shaders for Iris on Windows and macOS, and for OptiFine.

## Install v1.6.0

Download the ZIP for your setup from [Releases](https://github.com/imparexa/Jasper-Shaders/releases/tag/v1.6.0) and place it in Minecraft’s `shaderpacks` folder. Leave it zipped, then select Jasper Shaders in the shader menu.

| Setup | Shader pack |
| --- | --- |
| Iris on Windows | `Jasper-Shaders-v1.6.0-Iris.zip` |
| Iris on macOS | `Jasper-Shaders-v1.6.0-macOS.zip` |
| OptiFine | `Jasper-Shaders-v1.6.0-OptiFine.zip` |

## Explore the source

Start with the [shared shaders](src/shared/shaders), [templates](src/templates/shaders) and [platform-specific files](src/platform). The [build settings](config) define the three editions.

The [Jasper Shaders Personal Use Licence](src/shared/LICENCE) allows private modifications for personal use and restricts redistribution.

## Version history

**Jasper Shaders v1.6.0** increases the visibility of scenery on bright ice using the same reflection traces. Adjust Ice Reflection Strength under Water & Reflections. A value of zero disables the effect.

**Jasper Shaders v1.5.12** extends scenery reflections to packed ice, chiseled packed ice, packed ice bricks, slabs, stairs, walls, blue ice, brittle ice and ice crystals. Use Water & Reflections → Ice Reflection Strength. Water & Ice Reflection Quality controls screen-space tracing.

**Jasper Shaders v1.5.11** adds reflections on regular and frosted ice, with softer sky reflections on packed and blue ice. Adjust Water & Reflections → Ice Reflection Strength. The default is 1.0 and zero disables it.

**Jasper Shaders v1.5.10** adds gentle wind and underwater movement to all three editions. Disable it in Shader Settings → Vegetation → Plant & Leaf Sway. Motion fades between 32 and 80 blocks to limit distant shimmer.

**Jasper Shaders v1.5.9** uses eight-phase temporal supersampling on all three platforms. TAA is enabled by default. See [test results and limitations](reports/AA-1.5.9.md).

**Jasper Shaders v1.5.8** adds adaptive temporal anti-aliasing to Windows Iris, macOS Iris and OptiFine. Start with default settings. See [motion tests and GPU timings](reports/AA-1.5.8.md).

Previous release **Jasper Shaders v1.5.7 for Iris on Minecraft 26.4 and 26.4.1** uses `patchWeight` in the ground mist and End effects to avoid the Iris 1.12 GLSL keyword conflict. Rebuild just these two packs with `py build.py --variant iris --variant macos --release` on Windows. The OptiFine package is unchanged.

Previous update: **softer snow and desert highlights on all three editions**. Snow, snow layers, powder snow, sand and sandstone receive a modest brightness reduction that fades out in dim lighting. Existing ore glow, subtle Iris ore lighting, rainbow outline and plant-shadow fixes are preserved. See [terrain notes](reports/SOFT-TERRAIN.md).

Previous candidate: **perf3 — Iris temporal surface-shadow test**. Read [changes and the three-mode test](reports/PERF3-NOTES.md) and [validation](reports/PERF3-VALIDATION.json). The Shadows menu has Temporal, Full (perf2 Reference), and Diagnostic: Shadows Off. Temporal is the test default; Full preserves the known-good filter. Minecraft FPS and moving-edge quality still need user testing. OptiFine/macOS remain at perf2 and are byte-identical to the previous builds. Older PERF2/PERFORMANCE reports describe earlier candidates.

Previous update: **OptiFine 1.5.2 ZIP packaging fix**, retaining the macOS 1.5.1 End port. See [packaging fix details](reports/OPTIFINE-PACKAGING-FIX.md). Planet, rings, halo and aurora are now shared with Iris; voxel-shadowed planet shafts remain Iris-only. See [End port details](reports/END-PORT.md).

One source project, three platform builds. Python 3.9 or newer; no pip packages needed.

## First build

1. Extract this entire ZIP into a normal folder. Do not run from inside the ZIP viewer.
2. On Windows, double-click **build.bat**. Alternatively open a terminal here and run:

   ```sh
   python build.py --release
   ```
3. Find the three Minecraft-ready shaderpack ZIPs in `dist/`:

   - `Jasper-Shaders-v1.6.0-Iris.zip`
   - `Jasper-Shaders-v1.6.0-OptiFine.zip`
   - `Jasper-Shaders-v1.6.0-macOS.zip`

4. Put the appropriate ZIP in Minecraft's `shaderpacks` folder. Do not install this development ZIP as a shaderpack.

The build runs from any working directory and only writes its own `dist/` directory. Rebuilding replaces generated ZIPs with the same filename; it never reads or overwrites your uploaded ZIPs. Your original uploads are not required to build this project.

The request occasionally said four variants, but supplied and defined three. This project intentionally builds those three; no unspecified fourth platform was invented.

## Where to edit

| Location | Purpose |
| --- | --- |
| `src/shared/` | Identical files shared by all three platforms. New files here automatically ship in all three builds. |
| `src/templates/` | One editable source for similar shaders, settings, translations and pass wrappers. Platform differences use explicit build-time cases. `.jpt` files never ship in the pack. |
| `src/platform/` | Unique files, substantially separate resources, and files shared by only a subset. Each config explicitly maps these to output paths. |
| `config/iris.json`, `optifine.json`, `macos.json` | Versions, editions, capability contracts, and output-file selections. |
| `config/shared-presets.json` | 63 preset tokens that have exactly matching values across the relevant original versions. Edit once to update every applicable profile. |
| `baseline/` | Original per-file SHA-256 hashes and original upload hashes. Keep these immutable as the migration reference. |
| `reports/` | Full file comparison, original shader diffs, structure listings and current QA evidence. |
| `dist/` | Generated packs and per-platform validation reports. Do not edit generated files. |

`src/platform/iris-macos/` means a file is shared by those two platforms. It is stored once and referenced by both configurations. Shared files cannot silently override platform mappings: collisions fail the build.

## Make a shared change once

**Water:** edit `src/templates/shaders/lib/water.glsl.jpt`. For example, `waterNoise`, `waveNormal`, and the common reflection calculation live here once. A normal line outside a CASE group reaches all versions using that template. The macOS early exit and reflection step cap remain in macOS cases.

**Clouds:** edit `src/templates/shaders/lib/distant_clouds.glsl.jpt`. Shared density/noise code propagates to all builds. Keep the macOS layer-return implementation and its separate resolve passes intact.

**Fog/atmosphere:** edit `src/templates/shaders/lib/atmosphere.glsl.jpt`. The OptiFine Nether closure and Iris celestial integration remain explicit platform choices.

**Lighting/shadows:** edit the corresponding `lighting.glsl.jpt` and `shadows.glsl.jpt` files. Common expressions are shared; changing voxel logic requires the Iris branch. Changing a shared function's interface also requires updating callers in the platform branches that use it.

**Settings:** edit `src/templates/shaders/lib/settings.glsl.jpt`. Shared defaults affect all three packs. Presets can override defaults, so update `config/shared-presets.json` for common preset values too. Platform-only preset values remain in `shaders.properties.jpt`.

Run `python build.py` after editing and review `dist/*-validation.json`. Baseline differences are reported, not rejected during normal development.

## Template syntax

These are build-time directives, not GLSL directives. Put each marker on its own line, with no indentation. CASE groups are flat; do not nest them.

```text
// Shared GLSL goes here.
@@JASPER CASE iris
// Iris implementation here.
@@JASPER CASE optifine,macos
// Fallback implementation here.
@@JASPER END
// Shared GLSL resumes here.
```

Only the chosen platform's text is emitted. Existing `#if`, `#ifdef`, option comments, uniform declarations, and `#version` lines remain exactly as written. Include an empty CASE when a platform intentionally needs no code. End every authored line with a newline, including the line before a marker.

Profile placeholders look like `{{JASPER:HIGH.SHADOW_SAMPLES}}`. The corresponding shared-presets value is the complete token `SHADOW_SAMPLES:12`. Preserve its option name when changing the value.

A feature with several implementations can use a CASE group at the call site, plus platform-specific module files mapped to the same output path in each platform's config. There is no runtime platform-detection overhead. The builder does not translate unsupported GLSL into compatible GLSL automatically.

## Add a new feature

1. For compatible shared code, create `src/shared/shaders/lib/my_effect.glsl`.
2. Include it and call it from the relevant shared/template source. Adding a file alone does not activate an effect.
3. Add settings, menu entries, translations and preset values as needed.
4. If it depends on compute, voxel images or Iris-specific attributes, select the Iris implementation with CASE directives. Supply a compatible fallback only if you have implemented one.
5. For a platform-only file, put it under `src/platform/<platform>/shaders/lib/` and add a mapping in that platform's `files` object, for example:

   ```json
   "shaders/lib/my_effect.glsl": {
     "source": "src/platform/iris/shaders/lib/my_effect.glsl",
     "template": false
   }
   ```

6. If adding a new shared template, add its output mapping to each intended config and set `template` to `true`.
7. If moving a shared file into a template, remove the old `src/shared` copy; duplicate output paths are rejected.
8. Build, inspect diffs, run tests, and test the effect on each actual loader/platform before release.

Platform capabilities are enforced contracts, not switches that synthesize missing implementations. Flipping `compute` or `voxel_lighting` in a fallback config fails validation.

## Commands and releases

```sh
python build.py                         # all three; reports changes from migration baseline
python build.py --variant iris          # only Iris
python build.py --check-baseline        # exact original reconstruction; fails after intentional edits
python -m unittest -v test_build test_optimization_math        # migration and builder regression tests
python build.py --release               # regenerate SHA256SUMS after intentional edits
python tools/validate_gl.py             # optional Linux Mesa/EGL compile/link checks
```

The original migration hashes remain immutable. The regression suite compares against fingerprints of the uploaded master in `reports/performance-input-hashes.json` and permits only the reviewed performance files, while retaining End-port and platform checks. `--check-baseline` intentionally fails on all three edited variants. Review future deltas and update scoped tests rather than replacing the migration hashes.

For a release:

1. Edit `version` in the applicable `config/*.json` files. Versions are independent.
2. Update release documentation/changelogs. The builder does not globally search-and-replace version numbers inside historical documents.
3. Run tests, build with `--release`, and inspect the generated validation reports and changed-file list.
4. Test inside Minecraft using the checklist below.
5. Publish the appropriate ZIP from `dist/` on Modrinth/CurseForge. Keep the master project in version control or backed up between updates.

Legacy README files, tools and validation JSON remain preserved for provenance. Current performance evidence is listed in `reports/PERFORMANCE-VALIDATION.json`. The End ports have refreshed SHA256SUMS; Iris retains its original files. Those legacy reports describe past checks, not this build. After edits, `--release` updates SHA256SUMS; current build evidence lives beside the ZIPs and in this project's `reports/`. Legacy prose, file trees and test records need editorial updates before presenting them as current release documentation.

OptiFine's uploaded filename says **v1.4**. It was imported as **v1.5** per your instruction; this End update advances the OptiFine build to **v1.5.1**. Historical internal version text was preserved; no missing v1.5 changes were invented.

## Testing in Minecraft

Static and Mesa checks do not establish in-game compatibility, visual equivalence or FPS. Check each pack against its uploaded original under the same world, time, weather, resolution and preset:

- All shipped presets and Overworld, Nether and End; reload and switch dimensions.
- Clouds at multiple altitudes, water above/below the surface, reflections, shadows, fog, TAA, bloom, DOF and motion blur.
- Iris: colored block lighting, voxel GI, distance/cascade transitions, portals/gateways, handheld lighting, End aurora and planet shafts.
- OptiFine: fallback lighting, uniform/resource detection, Nether boundaries, and shader error logs.
- macOS on Apple Silicon: colored handheld light, colored shadows, volume reconstruction, MACOS preset, reflection limits and actual Apple driver compilation.
- Compare FPS/frame times under controlled conditions. This migration does not claim an FPS improvement.

The End planet artwork and aurora are now shared by all three platforms. Only the voxel-shadowed planet shafts remain Iris-only; see `reports/END-PORT.md` for the exact dependency and validation limits.
