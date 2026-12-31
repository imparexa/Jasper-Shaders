# Copper lantern and torch fix

Added explicit block/item palette mappings for copper lanterns in all four
oxidation stages, waxed and unwaxed (eight variants), and copper torches in
standing and wall-mounted forms. They no longer use the generic emissive atlas
sample, which could alternate between the copper housing and the green core.
Their source hue is now fixed mint green and independent of casing/animation.
Lanterns use linear RGB (0.50, 1.0, 0.72) × 0.62; torches use the same hue × 0.50.
Actual engine emission levels still control source strength. Held lights use
the same palette. Copper bulbs retain their existing separate warm palette.

Visible self-emission is reduced to 40% for lanterns and 32% for torches, with
a green/bright-core mask so the copper housing is not treated as a glowing
surface. The resource-pack texture itself is not replaced or recolored.

Inspected the supplied video: the light alternates between greenish and orange.
The actual GPU shadow-vertex test verifies identical injected light for five
very different atlas colors, for both copper source IDs. All eight lantern
mappings and both torch placements were checked. All 1,800 graphics program
variants compiled/linked. Existing synthetic transport tests also passed.
See copper-light-test-results.json and validation-results.json.
No Minecraft runtime or FPS test was performed; visual brightness may still
need tuning against the user's resource pack and scene.

Low/Medium/High/Ultra/Extreme presets and the previous cave fixes are retained.
