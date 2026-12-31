# Terrain shadow alpha correction

The preceding hill-filter update did not resolve the user's reported flicker.
This update fixes a separate shadow-caster bug: with separateAo enabled, terrain
vertex alpha stores corner occlusion. The shadow fragment shader multiplied it
by texture alpha, then discarded fragments below 0.5. Dark terrain corners could
therefore stop writing shadow depth, allowing sunlight, solar GI and rays through.

Opaque terrain now always casts an opaque shadow. Cutout/translucent terrain
tests texture alpha independently of vertex AO. Non-terrain geometry retains
its vertex transparency. Existing special handling for water, stained glass,
clear glass and underwater player shadows is preserved.

No extra passes, samples or allocations. Previous profiles and fixes are retained.

Validation: a GPU test of the actual shadow fragment shader reproduces the old
discard at AO 0.4 and verifies opaque coverage at seven AO values for all four
terrain stages. Transparent texture holes and entity alpha still behave correctly.
All 1,800 graphics variants compile/link; the reused cave/colored-light tests pass.
The supplied Minecraft world cannot be replayed here, so in-game confirmation
of the reported scene remains necessary.
