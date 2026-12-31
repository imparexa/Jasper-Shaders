# v1.5.4 — Purple End sky

Adds to the End, on all existing profiles:
- Two slowly moving purple aurora ribbons built from six translucent layers,
  with fine curtain structure and softer upper glow.
- A large distant violet gas giant with atmospheric rim light, shaded cloud
  bands and tilted rings. Ray/sphere and ray/plane intersections correctly
  place the rings in front of and behind the planet. The planet casts a soft
  shadow on its rings.
- Restrained purple halo and faint radial shafts around the planet.

The planet sits toward positive X / negative Z, about 26 degrees above the
horizon. Look around/up if it is behind you. It remains fixed in world direction
as you move. The aurora moves slowly over time.

Implementation: procedural GLSL, no external textures. Sky artwork is excluded
from fog color and voxel lighting so it cannot project through islands or create
new terrain light sources. Background depth testing preserves islands and
entities; later translucent passes remain available. Existing fog, profiles,
soft shadows and the v1.5.3 vegetation fix are retained. Ring detail is attenuated
at subpixel scales. Actual in-game FPS has not been measured.

Validation: all 1,800 program links / 3,600 stage compilations passed on Mesa.
Actual shader rendering passed six viewing directions, finite color, opaque
geometry occlusion, reflection-copy consistency, tone mapping and blindness.
Additional checks passed world-fixed positioning and smooth aurora animation
(maximum synthetic 16 ms frame difference about 0.00037 in linear output).
The old blanket sky-gradient check was updated because a planet silhouette is
intentionally sharper than the previous featureless sky.

`test-evidence/end-celestial-preview.png` is a 960x540 render of the actual
shader against synthetic empty depth, not a Minecraft screenshot. Minecraft
and Iris runtime testing remain necessary on the user's machine.
