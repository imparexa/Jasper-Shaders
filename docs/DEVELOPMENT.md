# Jasper Shaders source guide

[Published packs](https://modrinth.com/shader/jasper-shaders/versions) · [Edition settings](../config/) · [Shader sources](../shaders/)

The repository contains editable shader sources. To play, download the ZIP for your edition from Modrinth and leave it compressed. The GitHub source archive contains templates and cannot be loaded directly in Minecraft.

## Source map

| Area | Start here |
| --- | --- |
| Water and ice | [Wave normals and reflections](../shaders/templates/shaders/lib/water.glsl) |
| Sky and weather | [Clouds](../shaders/templates/shaders/lib/distant_clouds.glsl) · [Atmosphere](../shaders/templates/shaders/lib/atmosphere.glsl) · [Sun rays](../shaders/templates/shaders/lib/sunrays.glsl) |
| Light and shadow | [Lighting](../shaders/templates/shaders/lib/lighting.glsl) · [Shadows](../shaders/templates/shaders/lib/shadows.glsl) |
| Anti-aliasing | [Temporal resolve](../shaders/templates/shaders/lib/taa.fsh) |
| Settings | [Defaults](../shaders/templates/shaders/lib/settings.glsl) · [Menus](../shaders/templates/shaders/shaders.properties.jpt) · [Translations](../shaders/templates/shaders/lang) · [Presets](../config/shared-presets.json) |
| Edition settings | [Iris](../config/iris.json) · [macOS](../config/macos.json) · [OptiFine](../config/optifine.json) |

## How the editions fit together

All three editions use [shared files](../shaders/shared/). The [edition settings](../config/) map each additional pack path to a source file. Entries with `"template": true` use [templates](../shaders/templates/). Other entries use [platform files](../shaders/platform/).

For example, Iris on Windows and macOS both use [iris-macos](../shaders/platform/iris-macos/). Changes to a shared template can affect more than one edition.

## Version history

| Version | Changes |
| --- | --- |
| [1.6.0](https://github.com/imparexa/Jasper-Shaders/releases/tag/v1.6.0) | Stronger reflections on bright ice. Adjust **Water & Reflections → Ice Reflection Strength**. |
| 1.5.11–1.5.12 | Reflections extended from regular and frosted ice to packed ice, blue ice and related blocks. |
| 1.5.10 | Gentle plant and leaf movement, adjustable in **Vegetation → Plant & Leaf Sway**. |
| 1.5.8–1.5.9 | Adaptive anti-aliasing followed by eight-phase temporal supersampling. |
| 1.5.7 | Resolved an Iris GLSL keyword conflict in ground mist and End effects. |
| 1.5.1–1.5.2 | End effects on macOS and OptiFine and an OptiFine packaging fix. |

<!-- Latest Modrinth release: 1.6.0 -->
