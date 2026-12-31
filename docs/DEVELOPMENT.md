# Building Jasper Shaders

[Downloads](../README.md) · [Source map](#source-map) · [Testing](#testing) · [Version history](#version-history)

Compare the [Modrinth versions](https://modrinth.com/shader/jasper-shaders/versions) with the [GitHub releases](https://github.com/imparexa/Jasper-Shaders/releases) when choosing a build to reproduce.

The three editions share one source tree. Changes to a template can affect every edition that uses it. Build all three before comparing results.

## First build

Use Python 3.9 or newer. The builder needs only the standard library. Run these commands from the repository root.

| Platform | Build all three ZIPs | Run the regression tests |
| --- | --- | --- |
| Windows | `py tools/build.py --release` | `py -m unittest` |
| macOS or Linux | `python3 tools/build.py --release` | `python3 -m unittest` |

On Windows you can also double-click [tools/build.bat](../tools/build.bat). The builder replaces same-named ZIPs in `dist/` and writes a validation report for each edition. Put the appropriate ZIP in Minecraft’s `shaderpacks` folder. Keep the ZIP compressed.

## Source map

| Area | Start here |
| --- | --- |
| Water and ice | [Wave normals and reflections](../shaders/templates/shaders/lib/water.glsl) |
| Sky and weather | [Clouds](../shaders/templates/shaders/lib/distant_clouds.glsl) · [Atmosphere](../shaders/templates/shaders/lib/atmosphere.glsl) · [Sun rays](../shaders/templates/shaders/lib/sunrays.glsl) |
| Light and shadow | [Lighting](../shaders/templates/shaders/lib/lighting.glsl) · [Shadows](../shaders/templates/shaders/lib/shadows.glsl) |
| Anti-aliasing | [Temporal resolve](../shaders/templates/shaders/lib/taa.fsh) |
| Settings | [Defaults](../shaders/templates/shaders/lib/settings.glsl) · [Menus](../shaders/templates/shaders/shaders.properties.jpt) · [Translations](../shaders/templates/shaders/lang) · [Presets](../config/shared-presets.json) |
| Edition settings | [Iris](../config/iris.json) · [macOS](../config/macos.json) · [OptiFine](../config/optifine.json) |

Files in [shaders/shared](../shaders/shared) ship in every pack. Shader templates use normal shader extensions. A mapping with `"template": true` tells the builder to process the directives before packaging. The builder expands [templates](../shaders/templates) and copies [platform files](../shaders/platform) according to each edition’s configuration. Each output path must have a single source. For example, the Iris and macOS configurations both reference files from [iris-macos](../shaders/platform/iris-macos).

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

1. For compatible shared code, create `shaders/shared/shaders/lib/my_effect.glsl`.
2. Include it and call it from the relevant shared/template source. Adding a file alone does not activate an effect.
3. Add settings, menu entries, translations and preset values as needed.
4. If it depends on compute, voxel images or Iris-specific attributes, select the Iris implementation with CASE directives. Supply a compatible fallback only if you have implemented one.
5. For a platform-only file, put it under `shaders/platform/<platform>/shaders/lib/` and add a mapping in that platform's `files` object, for example:

   ```json
   {
     "shaders/lib/my_effect.glsl": {
       "source": "shaders/platform/iris/shaders/lib/my_effect.glsl",
       "template": false
     }
   }
   ```

6. If adding a new shared template, add its output mapping to each intended config and set `template` to `true`.
7. If moving a shared file into a template, remove the old `shaders/shared` copy; duplicate output paths are rejected.
8. Build, inspect diffs, run tests, and test the effect on each actual loader/platform before release.

Platform capabilities are enforced contracts, not switches that synthesize missing implementations. Flipping `compute` or `voxel_lighting` in a fallback config fails validation.

## Testing

Run the regression suite above, then check the JSON reports in `dist/`. For a quicker iteration, run `python3 tools/build.py --variant iris`, replacing `iris` with `macos` or `optifine` as needed.

- [Baseline hashes](../tests/baseline) describe the original migration. The current shaders have intentional changes, so `--check-baseline` is expected to flag differences.
- [Historical reports](reports) document earlier builds. The optional [Mesa validator](../tools/validate_gl.py) checks shader compilation and linking on Linux with Mesa and EGL.
- For a release, update the version in each affected configuration, run the tests, build with `--release` to refresh checksums and inspect the changed files.

### In Minecraft

Use the same world, camera, time, weather, resolution and preset for each comparison. Static checks cannot establish frame rate or visual quality.

- All shipped presets and Overworld, Nether and End; reload and switch dimensions.
- Clouds at multiple altitudes, water above/below the surface, reflections, shadows, fog, TAA, bloom, DOF and motion blur.
- Iris: colored block lighting, voxel GI, distance/cascade transitions, portals/gateways, handheld lighting, End aurora and planet shafts.
- OptiFine: fallback lighting, uniform/resource detection, Nether boundaries, and shader error logs.
- macOS on Apple Silicon: colored handheld light, colored shadows, volume reconstruction, MACOS preset, reflection limits and actual Apple driver compilation.
- Compare FPS/frame times under controlled conditions.

The End planet artwork and aurora are now shared by all three platforms. Only the voxel-shadowed planet shafts remain Iris-only; see `docs/reports/END-PORT.md` for the exact dependency and validation limits.

## Version history

| Version | Changes |
| --- | --- |
| [1.6.0](https://github.com/imparexa/Jasper-Shaders/releases/tag/v1.6.0) | Stronger reflections on bright ice. Adjust **Water & Reflections → Ice Reflection Strength**. |
| 1.5.11–1.5.12 | Reflections extended from regular and frosted ice to packed ice, blue ice and related blocks. |
| 1.5.10 | Gentle plant and leaf movement, adjustable in **Vegetation → Plant & Leaf Sway**. |
| 1.5.8–1.5.9 | [Adaptive anti-aliasing](reports/AA-1.5.8.md) followed by [eight-phase temporal supersampling](reports/AA-1.5.9.md). |
| 1.5.7 | Resolved an Iris GLSL keyword conflict in ground mist and End effects. |
| 1.5.1–1.5.2 | [End effects on macOS and OptiFine](reports/END-PORT.md) and an [OptiFine packaging fix](reports/OPTIFINE-PACKAGING-FIX.md). |

Earlier development notes cover [terrain highlights](reports/SOFT-TERRAIN.md) and [temporal shadows](reports/PERF3-NOTES.md).
