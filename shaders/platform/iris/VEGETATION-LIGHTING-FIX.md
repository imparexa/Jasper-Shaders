# v1.5.3 — vegetation lighting fix

The v1.5.2 shadow correction did not address the reported vegetation glow.
The affected non-emissive plants had no material classification, so the voxel
lighting system treated their whole block as an opaque six-face reflector.
Solar injection sampled positions on this imaginary cube, outside the actual
petal/flower/leaf geometry. Changes in the shadow samples therefore created
false colored bounced light nearby.

Changes:
- Explicitly classify petals, wildflowers, dead bushes and other sparse plants.
  Non-emissive sparse plants no longer occupy a full lighting voxel or inject
  solar bounce. Their visible geometry and textured shadows remain intact.
- Classify leaves separately. Keep their previous voxel light blocking and
  lamp-reflection behavior, but suppress solar injection from imaginary cube
  faces. Use spare bit 18 of the packed voxel; RGB and emission are unchanged.
- Real emission still takes precedence, including emissive plants and modded
  sources reporting a nonzero actual emission attribute.
- Solar GI sampling now blends four depth comparisons continuously instead of
  selecting the darkest of the four. Depth itself is never interpolated.
  The four-comparison sampling budget is unchanged; FPS was not measured.
- Existing presets, direct soft shadows, lamps, glass and solid-block GI remain.

Validation (headless Mesa OpenGL, not an in-game Minecraft test):
- Actual shadow vertex and compute shaders reproduced false bounce for the old
  pink-petal classification, varying between about 0.132 and 0.496 after startup
  in a synthetic alternating-shadow test.
- Patched pink petals, wildflowers, dead bushes, poppies and oak/cherry/pale-oak
  leaves all produce zero spurious solar bounce in that same isolated test.
- Actual vertex writes preserve leaf opacity, genuine plant emission and soul
  torch emission. Existing colored lamp, glass, solid-wall and bounce tests pass.
- Cave-lighting regression checks pass.
- All 1,800 program links and 3,600 stage compilations pass in the existing
  validator across profiles, dimensions and option variants.

Reload/select this ZIP in Iris to rebuild the voxel lighting volumes.
Visual confirmation in the user's world is still required. These synthetic
checks demonstrate the corrected defect, not proof that every possible source
of flicker is eliminated. Unknown modded vegetation needs its own classification.
