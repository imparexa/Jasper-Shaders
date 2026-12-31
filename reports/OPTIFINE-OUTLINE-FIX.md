# OptiFine outline fix, revision 2

Revision 1 did not restore the outline in the user's OptiFine game. Its synthetic fragment tests covered alpha but not duplicated line geometry; passing those tests was insufficient.

Revision 2 replaces the dedicated gbuffers_line program with native OptiFine inputs (vaPosition, vaNormal, vaColor, modelViewMatrix, projectionMatrix, colorModulator). It explicitly expands each duplicated endpoint to a two-pixel screen-space ribbon. It does not rely on ftransform rewriting. A small vanilla-style view-space shrink keeps coplanar edges visible without disabling depth testing. The fragment shader retains the rainbow setting, stage gating, native colour/alpha and fog. Basic fallback alpha protection remains.

Validation: 19 build tests; nine Mesa compile/link variants of 75 programs each. Actual native vertex/fragment programs were drawn with indexed duplicated endpoints at two resolutions in all dimensions. Tests cover horizontal, vertical, diagonal and reversed lines, two-pixel width, rainbow on/off, unchanged non-outline colours, coplanar visibility and occlusion by nearer geometry. Removing expansion reproduced invisible zero-area geometry. See optifine-outline-lines-gpu.json. Basic alpha regression also passes. Iris/macOS shader bytes are unchanged.

These tests are synthetic OpenGL tests, not an actual Minecraft/OptiFine session. User runtime confirmation is still needed. Intended OptiFine target: Minecraft 1.21.1 (native input interface introduced in 1.17).

Install the OptiFine ZIP directly in shaderpacks and select the revision-2 filename. Rainbow is Off by default; enable Camera & Color > Rainbow Block Outline for the coloured effect. Off retains the normal black selection outline.
