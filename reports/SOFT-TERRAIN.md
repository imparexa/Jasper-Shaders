# Softer snow and desert highlights

Shared material-local adjustment for all three platforms, in the Overworld terrain pass. Snow/layers/powder snow and yellow sand/sandstone variants are classified by block IDs. After surface lighting and before fog, bright surfaces fade smoothly toward a 35% linear-radiance reduction for snow and 30% for sand. The displayed brightness reduction is smaller after tone mapping. RGB scales uniformly to retain hue; dim pixels below luminance 0.15 are unchanged, reaching full reduction at 0.85. The mapping remains monotonic to preserve texture contrast.

No global exposure or biome-entry switching, extra render passes or texture fetches. Sky, foliage, ordinary blocks, entities, ore glow, ore lighting, Nether and End are unaffected by the surface adjustment. Material IDs remain opaque to the existing voxel system. Final fog can still brighten distant surfaces.

Build/static validation and shader compile/link checks are run for all three editions. This is not a Minecraft visual test; the exact on-screen reduction still needs user review.
