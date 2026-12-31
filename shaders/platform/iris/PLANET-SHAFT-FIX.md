# End world-space volumetric rays

## Thin, subtle, slowly drifting shafts update

- Replaces the repeating sine lattice with two scales of smooth, irregular
  value noise. A tighter 12-block fine field makes narrower light patches.
- Fine patches drift at about 0.26 blocks/second; the broad field drifts in a
  different direction so shapes gradually evolve rather than translate rigidly.
- Changes scattering coefficient from 0.010 to 0.0045 (55% lower). The existing
  Planet Light Shafts strength slider and default 1.0 remain unchanged.
- Retains 24 samples, half-resolution rendering, existing shadow cache, and
  terrain occlusion. Adds no texture fetches or passes. Extra work is arithmetic
  noise evaluation; actual Minecraft FPS is not measured here.
- Aurora code and all other shader files are unchanged from the previous build.
- Synthetic frame-to-frame continuity and 60-second animation checks pass,
  along with the existing visibility, occlusion, depth-edge and compilation tests.

This replaces both previous shaft fixes, including the radial sky effect.

Implementation:
- Integrates scattered light along the camera ray through 3D world-space air,
  stopping at scene depth, following the approach used by sunRays.glsl.
- Columns follow the actual planet direction; their intensity varies in a
  world-anchored plane perpendicular to the light, like underwater wave focus.
  There is no angular/radial sky mask and no screen-space light-source image.
- Terrain casts light occlusion using a directional depth cache generated from
  the existing material voxels. This includes off-screen roofs and pillars.
- Generates the cache once per End frame, in shadowcomp6, rather than tracing
  through voxel blocks for every screen pixel. Up to three cascades reuse the
  existing material volume, with smooth handover. Cache storage is 192 KiB.
- Integrates 24 samples at half width and half height, then performs a
  depth-aware four-tap reconstruction. Existing TAA follows the resolve.
  The Overworld uses 32 samples at full resolution.
- Setting Planet Light Shafts to 0 skips both added passes.
- Aurora functions and the Overworld/underwater ray implementation are unchanged.

Limits:
- Block classification and spatial detail follow the existing voxel system.
  This is approximate block occlusion, not triangle-accurate ray tracing.
- Maximum integration distance is 88 blocks (24/48 on one/two voxel cascades).
  Distant occluders outside the cached voxel region are not represented.
- Extra memory includes the half-resolution RGBA16F buffer as well as the cache.
- Minecraft/Iris appearance and FPS have not been measured in-game here.
  Software-renderer timings are synthetic checks, not FPS predictions.

Validation:
- 1,825 render-program links and 3,650 stage compilations across 25 variants.
- New compute and ray programs compile across all 25 variants.
- Actual compute/fragment tests: off-screen roof blocks light, enclosed volume
  stays dark, pillar changes the light, nearby scene depth stops integration,
  submerged view and strength=0 suppress rays, camera movement changes the
  world-space field, and upscaling does not leak across a hard depth edge.
- Existing colored-light/GI compute, Overworld and underwater ray tests pass.
- Aurora source is byte-for-byte identical to the original uploaded pack.

Install: place this ZIP in shaderpacks and select the end-world-rays version.
Start with Planet Light Shafts = 1.0. The existing strength control is retained.

Current evidence: end-volume-cache-test-results.json, validation-results.json,
colored-gi-test-results.json, sun-rays-test-results.json, and
 test-evidence/end-land-volume-off-on.png (synthetic land fixture, off/on).
The land preview is rendered using the actual shaders on synthetic boxes;
it is not a Minecraft screenshot. Earlier volume reports are historical.
