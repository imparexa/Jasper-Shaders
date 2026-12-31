# 1.5.2 update

See CAVE-LIGHTING-FIX.md: sunlight GI now requires skylight access, including
receiver protection against distant coarse-cell leakage. Block-light bounce
remains active. Held lights no longer trigger the extra cave visibility lift.

---

# 1.5.1 — Chunk distance controls

Both **Shadow Render Distance** and **Colored Lighting Render Distance** offer
**2 / 4 / 8 / 16 / 32 chunks**. These are radii from the player; one chunk is
16 blocks. The shadow control is in Shadows and also in Colored Lighting & GI.
Defaults: 8 chunks for shadows, 2 chunks for colored light/GI.

If either colored lighting or GI is enabled, the effective shadow radius is
`max(selected shadow chunks, selected colored-light chunks)`. Iris menu values
cannot be changed programmatically by the shader: the smaller selection remains
visible, but the actual shadow distance is raised. A persistent amber banner
explains the override after settings are applied. Match the shadow selection or
lower the colored-light selection to dismiss it. No override is needed when both
colored lighting and GI are disabled.

The old fixed grid is now a clipmap: one 64-cubed layer at 2 chunks, plus a
progressively coarser layer for each doubling. Cell sizes are 1, 2, 4, 8 and 16
blocks. Near lighting retains its original resolution. The layers blend smoothly
and reproject separately when the camera moves. Storage is approximately 9, 18,
27, 36 or 45 MiB. Compute and geometry costs also increase with distance.
Far-away block lighting/glass/occlusion are coarse approximations, especially
at 16–32 chunks. These options do not extend Minecraft's loaded terrain or
server render distance; distant lights require rendered source geometry.
Increasing shadow range at a fixed map resolution can soften fine shadow detail.

Validation: all 25 shadow/light combinations passed preprocessing checks;
all distance levels and an intentional mismatch compiled; actual GPU tests
verified the 32-chunk outer layer with a source 300 blocks away, and rendered
the warning banner on/off. See distance-options-test-results.json,
distance-32-gpu-results.json, and validation-results.json. Minecraft runtime
and gameplay FPS remain untested. Earlier fixed-distance notes below are historical.

---

# Jasper shaders 1.5 — Colored Lighting & GI

Install this ZIP directly in `.minecraft/shaderpacks`, select it in Iris, and let
lighting settle for a few frames. Default settings enable both colored lighting
and diffuse voxel GI. Settings: **Colored Lighting & GI**.

## New lighting

- World-space colored block lights, including warm torches/candles/lanterns,
  cyan soul fire, red redstone, orange lava, cool sea lanterns, purple amethyst
  and portals, distinct froglights, copper bulbs, and orange glow berries.
- Terrain emission uses Iris's actual per-block light level. State changes,
  candle counts, bulb oxidation and light levels affect intensity; extinguished
  terrain sources do not inject light. Unmapped emitting terrain uses its texture
  color as a fallback, including modded sources exposed by Iris.
- All 16 stained-glass colors filter voxel block light. Glass blocks and panes
  also tint sunlight/moonlight shadows. Opaque geometry blocks direct light.
- Diffuse GI picks up surface color from the block atlas and bounces sunlight
  and block light into nearby space. It works offscreen within the voxel grid.
- Existing sky, clouds, water, fog, post effects and TAA code remain in the pack.
  Water and entities receive the new lighting through the shared surface shader.
- Held-item tint uses the same palettes when Iris supplies a nonzero held light
  value; it is an inexpensive local light and does not cast glass-filtered shadows.

## Performance and quality

A fixed 64 × 64 × 64 grid uses one-block cells and about **9 MiB** of extra image
storage. Colored light is strongest within roughly 25 blocks along each axis,
then fades to existing lighting at the boundary. Default: four propagation steps
per frame, with smooth spatial sampling. Two steps cost less; six settle faster.
New lights, block changes and teleports can take several frames to settle.

Low preset: colored lights, two steps, GI off. Medium: two steps with GI.
High/default: four steps with GI. Ultra: six steps with GI.
GI Strength and Colored Light Brightness can be adjusted separately.

This is deliberately approximate diffuse voxel lighting, not path tracing.
It does not reproduce the reference screenshots exactly. Fine geometry such as
slabs, fences and stairs is approximated at block resolution. Thin walls can
show indirect-light leakage; local direct block light is blocked by occupied
opaque cells. Maximum-channel propagation approximates mixed sources rather
than physically adding their energy. Glass filtering is a diffuse grid
approximation; stacked sunlight glass layers use the foremost shadow layer.

Block entities do not expose the terrain emission attribute: portal, beacon,
brewing-stand and conduit renderers use palette fallback intensities. In
particular, conduit activation is not distinguishable here, so an inactive
rendered conduit can also glow. Invisible sources require Iris's light-block
voxelization support. Objects not submitted by Iris cannot populate the grid.

## Requirements and validation

Iris for Minecraft Java 1.21.1, with block-emission attributes, custom images,
compute shaders and reversed shadow culling; OpenGL 4.3+ GPU/driver required.
This edition is not an OptiFine or native macOS shaderpack.

Tested with a headless Mesa OpenGL compatibility context, not Minecraft.
See `colored-gi-test-results.json` and `validation-results.json` for actual
results. Tests compile/link all graphics programs across presets and feature
switches, execute real compute shaders, and exercise the shadow vertex writer.
Synthetic tests verify source colors, wall occlusion, glass filtering, sunlit
and lamp-lit red-surface bounce, camera reprojection, and removal of old lights.
Minecraft integration, visual tuning and real gameplay FPS remain unverified.
Older test reports in this archive describe earlier revisions only.

Suggested in-game check: place a soul torch, redstone torch and ordinary torch
several blocks apart in a white room; put red or blue glass between a glowstone
block and a white wall; place colored concrete beside a sunlit white floor.
Rotate, walk, remove sources, toggle GI, and compare Low/High presets.

## Implementation references

- https://shaders.properties/current/reference/attributes/at_midblock/
- https://shaders.properties/current/reference/buffers/custom_images/
- https://shaders.properties/current/reference/programs/overview/
- https://shaders.properties/current/reference/constants/voxeldistance/
- https://shaders.properties/current/reference/shadersproperties/ordering/
- https://shaders.properties/current/reference/miscellaneous/block_properties/
- https://minecraft.wiki/w/Light (source inventory; palette choices are artistic)
