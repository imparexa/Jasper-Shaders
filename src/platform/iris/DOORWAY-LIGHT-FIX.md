# Doorway lighting correction

The old blend switched from colored light back to full vanilla light whenever
local colored radiance dropped below 0.035. Around an obstruction, this could
make a darker voxel brighter than a nearby illuminated voxel, producing a rim.

The replacement uses geometric volume coverage to transition to vanilla lighting.
Inside the volume, colored light has a fixed, subdued vanilla floor (12%) for
untracked sources. This is monotonic: reducing colored light cannot increase
illumination. Fully occluded areas may consequently be darker than with the
incorrect full-strength fallback. Outside the volume, vanilla lighting remains.

No additional samples, buffers or passes. AO/corner shading, held-light behavior,
source colors, profiles and previous shadow fixes are retained.

Validation: real surface GLSL rendered against 49 decreasing/increasing light
levels has no inverted falloff. The old blend's inverted falloff is reproduced
numerically. Cave regressions and all 1,800 shader program links pass.
These are synthetic checks; the supplied scene has not been tested in Minecraft.
