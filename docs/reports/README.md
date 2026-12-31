# Jasper Shaders test reports

These notes cover individual builds and experiments. For the current packs, see [Releases](https://github.com/imparexa/Jasper-Shaders/releases). For build commands and the in-game checklist, see the [development guide](../DEVELOPMENT.md).

Older reports use the directory names from the build they describe. The former `src/`, `baseline/` and `reports/` directories now live in `shaders/`, `tests/baseline/` and `docs/reports/`.

## Rendering

| Area | Reports |
| --- | --- |
| Anti-aliasing | [Adaptive TAA](AA-1.5.8.md) · [Temporal supersampling](AA-1.5.9.md) |
| Lighting | [Glowing ores](GLOWING-ORES.md) · [Ore lighting](ORE-LIGHTING.md) · [Terrain highlights](SOFT-TERRAIN.md) |
| Shadows and outlines | [Plant shadows](PLANT-SHADOWS.md) · [Rainbow outline](RAINBOW-OUTLINE.md) · [OptiFine outline](OPTIFINE-OUTLINE-FIX.md) |
| Platform differences | [End effects](END-PORT.md) · [OptiFine ZIP structure](OPTIFINE-PACKAGING-FIX.md) |

## Performance

Start with the [performance audit](PERFORMANCE-AUDIT.md), then compare the [perf2 rendering changes](PERF2-NOTES.md) and [perf3 shadow filter experiment](PERF3-NOTES.md). Frame rates in these notes apply to the setups described in each report. Synthetic tests isolate specific effects and cannot predict frame rates in a Minecraft world.

## Build history

The [migration report](ANALYSIS.md) compares the original packs with the first shared build. The [baseline hashes](../../tests/baseline) refer to those original files. Later builds intentionally differ.
