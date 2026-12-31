# Shadow flicker patch (v1.5.2)

Changes from the supplied v1.5.1 archive:
- Bound receiver-plane depth correction to 0.125 world units in either direction. The former unlimited correction could incorrectly clear an opaque shadow when the receiving face was steep relative to the light.
- Reject soft-filter taps outside the valid inverse radial-warp disk, rather than extrapolating through its singularity.
- Increase the small receiver depth bias from 0.015 to 0.025 world units to provide additional numerical tolerance.
- Retain the existing continuous soft-shadow kernel and sample counts on all profiles. No lighting effects or profile options removed.

Validation:
- Original shader fails the new GPU regression: a fully blocked test returns 0.4553 visibility with steep receiver-plane correction.
- Patched shader passes 686 moving-receiver checks per kernel size, testing fully blocked and fully clear shadow maps.
- Existing soft-edge, hill-shadow and nested cave/lighting GPU checks pass.
- 1,800 OpenGL program links and 3,600 shader stage compilations pass across the validator variants and dimensions.
- Tests run on Mesa software OpenGL. Minecraft/Iris and the recorded scene are not available here; visual confirmation and FPS measurement in game remain necessary.

The regression tests are synthetic checks, not proof that every source of flicker in the supplied recording is eliminated.
