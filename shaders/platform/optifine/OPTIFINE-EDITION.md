# Jasper-shaders v1.4 — OptiFine Edition

Target: Minecraft 1.21.1 with OptiFine. This is a separate OptiFine-targeted
edition; it no longer retains alternate Iris uniform-declaration branches.

Changes:
- Write explicit ZIP directory entries, including shaders/world-1/ and
  shaders/world1/. Previous archives contained files under those paths but no
  folder entries. This corrects an archive-layout compatibility risk that can
  prevent loaders from discovering dimension programs. In-game confirmation is
  still needed to establish whether this caused the reported wrong-dimension
  effects on the user's OptiFine build.
- Exclude sun-ray functions and calls from the Nether composite program.
- Keep Nether exposure independent of sun position.
- Stronger biome-colored Nether haze, plus a radial distance fade that reaches
  full fog at 70% of the far distance, capped at 96 blocks. This hides distant
  ceilings and floors as well as horizontal chunk edges. Nearby detail remains.
- Apply a final distant-surface veil, including black surfaces with valid depth,
  while preserving hands and immersion handling. Keep the live-depth empty-gap
  fill from the previous patch.
- Retain separate uniform declarations for OptiFine resource detection, including
  depth textures used by clouds, water and other effects.

Installation: place Jasper-shaders-v1.4-OptiFine-Edition.zip directly in
.minecraft/shaderpacks, then SELECT THIS NEW NAME in the shader menu. Older ZIPs
are separate entries. Reload the shader or leave/re-enter the Nether after
switching. No need to unzip it.

Validation: 936 program link checks, existing Nether fog tests, 24 background
and stale-depth cases, and 12 distance cases. Confirmed that the active Nether
composite contains no sun-ray or shadow sampler code and that Nether composite
and final output are sun-position independent in synthetic OpenGL tests.
Final archive checks verify explicit dimension entries and complete programs.

These are code/packaging and synthetic GL checks, not Minecraft runtime tests.
If artifacts remain, send latest.log after loading this exact ZIP and the full
OptiFine version. Custom server dimensions may need separate identification.
Older reports in this source archive are historical; this document describes
validation for this edition. Previous Iris parity claims do not apply here.
