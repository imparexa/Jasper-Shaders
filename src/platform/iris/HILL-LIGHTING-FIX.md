# Hill lighting fix

- Compare exact shadow-map depths before filtering visibility. Never interpolate
  opaque terrain depths with clear sky depths. Nearest sampler flags are explicit.
- Cap normal bias at 0.08 blocks, and express depth bias in world units rather
  than a fixed fraction of the shadow volume. Use receiver-plane correction for
  surface PCF taps so the smaller bias does not create slope self-shadowing.
- Require the full 2x2 footprint to be visible before injecting solar GI or
  rendering volumetric sunlight. Shadow-map borders are conservatively blocked.
- Reduce solar injection in coarse voxel cells by inverse cell area; these cells
  can merge opposite sides of a hill. Near-field solar GI and block-light transport
  are preserved. Distant solar bounce is deliberately softer.

No extra render passes, voxel allocations, or higher preset resolutions were added.
Surface and GI sample counts are unchanged. Sun-ray depth checks use four samples
instead of one. Performance has not been benchmarked in Minecraft.

Validation: all profile shader variants compile/link under headless Mesa OpenGL.
The GPU regression fixture reproduces false sunlight at a depth discontinuity
with interpolated depths and verifies the corrected path remains blocked through
24 sub-texel positions. It also checks clear/blocked maps and volumetric visibility.
Existing cave, colored-light transport, redstone, and copper tests are rerun.

These are synthetic GPU checks, not an in-game replay of the supplied video.
Terrain missing from the shadow map and distant voxel approximations remain
limitations of this renderer. Check the same hill in Minecraft after installation.
