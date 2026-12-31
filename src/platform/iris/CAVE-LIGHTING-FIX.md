# Jasper shaders 1.5.2 — Cave Flicker & Held-Light Fix

## Cave-light stability

Inspected the supplied 8-second video using frame contact sheets across its full
duration. Bright wall patches switch on/off with very little camera motion.
Two paths in the new GI could admit false solar illumination: shadow-map-only
sun injection into skyless cave blocks, and coarse cells straddling a cave roof.

Opaque voxel data now carries actual terrain skylight. Sun/moon GI injection is
zero in skyless blocks; valid outdoor sources use a fixed four-tap shadow filter.
The GI alpha channel tracks solar energy so receiving skyless cave surfaces can
reject the solar portion of coarse-grid leakage while retaining block-light GI.
No extra 3D textures were added. Solar GI fades in near skylit cave entrances.
This is conservative: indirect solar illumination deep around cave corners is
reduced to avoid phantom sunlight from coarse geometry.

## Held light

Cave visibility compensation now accounts for held-light intensity, matching the
placed-light path instead of lifting dark corners again when a torch is held.
The held source has a small hand-position offset, surface-facing diffuse response,
and smooth distance falloff. It still uses the same terrain corner AO. This is
not full ray-traced held-item shadowing through walls.

## Validation

Actual shader compilation/linking: 1,728 graphics program variants. Real compute
and surface GPU fixtures verify zero injected light in a skyless cave while the
shadow map alternates between lit and blocked, including moonlight; rejection of
coarse solar GI on cave surfaces; preserved torch bounce; matching held/placed
corner response; directional held light; and the outer 32-chunk lighting layer.
See cave-lighting-regression-results.json, colored-gi-test-results.json,
distance-32-gpu-results.json and validation-results.json.

These are synthetic GPU tests. This scene was not replayed in Minecraft, so
in-game visual verification is still needed. Chunk-distance controls, their
warning banner, existing cave ambient brightness and fog settings are retained.
