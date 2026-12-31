# Colored lighting distance smoothing — v1.5.3

Based on the supplied Jasper-shaders-v1.5.2 pack.

The cascade blend previously used texture coordinates containing the fractional
camera origin. Its weights jumped when the origin wrapped to the next voxel.
The 2–7-cell inner blend band also allowed sampling truncated transport near a
volume edge, producing a dip before the coarser cascade restored the light.

The sampler now calculates weights from continuous camera-relative distance.
Inner cascades blend over a wider 12–20-cell band, reserving space for incoming
light. The last cascade retains its existing edge band and radial range fade.
The same continuous weights apply to diffuse GI. No extra volumes, compute
passes, or shader settings were added. Earlier handover can soften fine lighting
detail in the overlap region; coarse-grid approximation remains at distance.

Validation: 1,825 graphics programs linked (3,650 stage compilations), existing
GPU colored-light transport and doorway falloff regressions passed. The new
headless GPU sampler test covers all five range options. In constant-layer
fixtures, a 0.001-block camera sweep across a grid boundary changed the new
output by at most 0.000489 versus up to 0.259766 previously. Synthetic truncated
halo fixtures no longer dip during internal handovers. These tests isolate the
sampler; they do not establish visual perfection in a Minecraft world.

Install the ZIP in shaderpacks and select it in-game. Check the same cave while
walking backward and forward with the same settings as the recording.
Minecraft/Iris runtime, real-world FPS, and the recorded world were not tested.
