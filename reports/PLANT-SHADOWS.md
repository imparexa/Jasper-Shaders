# Plant shadow cutouts

Iris/macOS skipped the shadow texture alpha test for the solid terrain render stage. If cutout geometry is submitted in that stage, every pixel of its quad writes shadow depth. Removed this bypass: all ordinary casters now test texture alpha. Terrain AO remains separate from opacity, so shaded solid blocks do not develop holes. Existing glass transmission, water and underwater-player exclusions are preserved.

OptiFine already tested texture alpha but multiplied it by terrain AO. It now uses texture alpha alone for terrain and retains vertex alpha for entities, matching the other variants.

No shadow-resolution, filter-softness, TAA, voxel-lighting or other visual settings were changed. Ores and the rainbow outline are preserved. No new texture fetch, render pass or higher shadow resolution is introduced.

Validation: 19 build tests; shader compilation/linking across all three editions and profiles; synthetic GPU tests of the actual shadow fragment shaders in all three dimensions. Plant and notched lily-pad masks exactly match texture alpha for solid and cutout render stages, including zero terrain AO. Tests reproduce the old full-rectangle output for solid-stage plants on Iris/macOS and verify the corrected output. Opaque terrain, entity transparency, water, glass and underwater-player handling are checked. Synthetic results do not prove the user's exact in-game render stage: actual Minecraft and Apple-driver visual testing remains necessary.
