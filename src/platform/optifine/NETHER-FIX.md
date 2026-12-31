# Nether chunk-gap fix

Includes the previous OptiFine compatibility patch.

The Nether background now uses live depthtex0 in deferred, avoiding a dependency
on copied depth for identifying empty pixels. A Nether-only fallback in composite
fills remaining untouched pixels after transparent geometry with the same
biome-sensitive atmosphere used by distant terrain. It respects immersion fog.
Loaded dark geometry is not repainted. Terrain fog and other dimensions are unchanged.

Validation: 936 program links; existing Nether fog tests; 24 synthetic gap cases
across Iris/non-Iris, both passes, three fog colors, and fog enabled/disabled.
Cases include mismatched copied depth and preservation of black foreground.
All 192 non-Nether stage/loader preprocessing comparisons match the prior patch.

Not tested in Minecraft. The screenshot cannot prove every black patch is empty
background; this fix targets untouched-depth chunk gaps. If black shapes remain,
provide latest.log, the exact loader build, and whether the shapes disappear
when nearby chunks finish loading.

Install this ZIP directly in .minecraft/shaderpacks and select it.
