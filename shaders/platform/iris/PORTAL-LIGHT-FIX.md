# Stable End portal and gateway glow

End portals, the dragon exit portal, and End gateways now use a dedicated
material ID instead of sharing the sculk classification. Their existing cyan
emission color and level 15 emission are retained.

The portal renderer provides face-corner vertices at exact block boundaries.
The previous writer floored their transformed positions directly, with a
normal offset that does not fix tangential edges. Small matrix roundoff could
move a source between adjacent voxels and alter the propagated light each frame.

Portal vertices are now quantized on a 1/256-block grid in camera-fraction-
compensated space. The selected cells are centered before projecting into
coarser lighting cascades. Portal source placement does not depend on normals,
animated texture layers, or terrain-only mid-block attributes.

This retains the existing corner-derived source footprint; it does not add a
new portal mesh or attempt triangle-accurate light injection. No new passes,
textures, temporal smoothing, or persistent ghost light are introduced.

Validation: actual shadow-vertex GPU writes reproduce the old boundary flicker
for portal planes and gateway cube faces, then remain identical with the fix
across 12 perturbed-camera frames and three cascades. Cyan palette and source
level are checked. Beacon/sculk/faint-emitter/conduit voxel output is unchanged.
Existing lighting/GI compute tests and shader compilation checks pass.

The user's video was inspected. No Minecraft runtime was available for a direct
in-game retest; portal-stability-test-results.json records synthetic GPU tests.

The accepted thin, drifting End shafts and aurora are byte-for-byte unchanged.
