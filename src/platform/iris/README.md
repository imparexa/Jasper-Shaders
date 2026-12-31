# v1.5.3 — smoother colored-light distance transitions

See `LIGHT-DISTANCE-FIX.md` for changes, validation, and limitations.

# End portal / gateway light stability fix

Stabilizes the existing blue portal glow against voxel-boundary flicker.
Thin drifting End shafts and aurora are unchanged. See `PORTAL-LIGHT-FIX.md`.

# Thin, subtle, slowly drifting End shafts

Narrower irregular light patches, lower intensity and slow continuous motion.
Aurora, terrain occlusion and the half-resolution rendering budget are unchanged.
See `PLANET-SHAFT-FIX.md`.

# End world-space rays update

Planet shafts now use terrain-occluded volume integration at half resolution,
with a cached planet-direction shadow field. Aurora is unchanged.
See `PLANET-SHAFT-FIX.md` for the current implementation and validation limits.
The release notes below describe earlier versions.

# v1.5.5 — Volumetric End atmosphere

World-space aurora curtains and locally shadowed planet light shafts replace the v1.5.4 sky overlays. Settings: End Atmosphere. See `END-VOLUMETRICS.md`.

# v1.5.4 — Purple End sky

Animated violet aurora, a distant ringed gas giant, and subtle purple celestial rays. See `END-CELESTIAL.md`.

# v1.5.3 vegetation lighting fix

See `VEGETATION-LIGHTING-FIX.md` for the vegetation GI correction and testing limits.

# v1.5.2 shadow stability patch

See `SHADOW-FLICKER-FIX.md` for changes and validation limits.

> Soft-shadow update: see SOFT-SHADOWS.md for filtering changes and validation limits.

# Jasper shaders — Doorway Light Fix

Removes the intensity-based vanilla-light fallback that could form bright rings
around occluded doorways. Colored lighting now fades monotonically into shadow.
Corner shading and previous fixes are retained. See DOORWAY-LIGHT-FIX.md.

---

# Jasper shaders — Terrain Shadow Fix

Fixes terrain corner occlusion being mistaken for transparency in the shadow
pass. Solid hill faces now remain opaque regardless of their vertex AO. Cutout
texture holes and entity transparency are retained. See TERRAIN-SHADOW-FIX.md.

---

# Jasper shaders — Hill Lighting Fix

Corrects shadow depth filtering at terrain edges, bounds shadow bias, and uses
conservative sunlight tests for GI and rays. See HILL-LIGHTING-FIX.md.
All previous profiles and copper/redstone fixes are retained.

---

# Jasper shaders — Redstone Ore Fix

Activated normal and deepslate redstone ore now glow only on red flecks, with
softer surface emission and 80% less colored source radiance. Neutral stone keeps
normal shading. Inactive ore, redstone torches, copper fixes and presets are preserved.
Validated with shader compilation and synthetic GPU checks; not tested in Minecraft.

---

# Jasper shaders — Copper Light Fix

Stable mint-green copper lanterns and torches, with softer self-emission.
All eight lantern variants and both torch placements are mapped explicitly.
See COPPER-LIGHT-FIX.md for changes and test limits.

---

# Jasper shaders — Updated Profiles & Extreme

See PROFILE-UPDATE.md for the five quality presets. Default/reset is High, with
8-chunk colored lighting. Extreme uses the requested maximum quality settings.

---

# Jasper shaders 1.5.2 — Cave Flicker & Held-Light Fix

Corrects false sunlight/moonlight GI in caves and the extra cave-brightness boost
when holding a light. Held light now responds to surface direction and preserves
corner contrast. See CAVE-LIGHTING-FIX.md for details and validation limits.

---

# Jasper shaders 1.5.1 — Chunk Distance Options

Shadow and colored-light distances now use 2, 4, 8, 16 or 32 chunks.
The effective shadow distance is automatically raised to cover colored lighting
and GI, with an on-screen warning for mismatched active settings.
Larger colored-light ranges add coarser distant layers while preserving detail
near the player. See COLORED-LIGHTING-GI.md for cost, limits and validation.

---

# Jasper shaders 1.5 — Colored Lighting & GI

This edition adds Iris-only voxel colored lighting, stained-glass filtering and
diffuse global illumination. Both lighting features are enabled by default.
Open **Colored Lighting & GI** in shader settings for brightness and performance.
Requires OpenGL 4.3+. See [COLORED-LIGHTING-GI.md](COLORED-LIGHTING-GI.md) for
installation, requirements, scope, limitations and validation.

The following documentation is retained from the supplied v1.4 archive;
compatibility and lighting details above supersede historical claims below.

---

## Darkness status-effect fix — 2026-10-28

Darkness now uses the same final-pass distance treatment as Blindness. At full
strength, the sky and scenery beyond seven blocks reach black; objects within
two blocks retain visibility, with a smooth distance fade between. Applied after
bloom and tone mapping, so clouds, sun, fog and bright glow cannot bypass it.
The maximum of the two status strengths avoids double stacking. Uses
Iris/OptiFine darknessFactor, which fades as the effect starts/ends; deliberately
does not rely on darknessLightFactor's pulse for sky coverage.
Uniform reference: https://shaders.properties/current/reference/uniforms/status/

GPU validation: matching Darkness/Blindness output at five strengths, four depth
cases, and all three dimensions; full sky and distant bloom reach exact black;
nearby visibility, fade monotonicity, combined effects, night-vision interaction,
and return to normal are checked. Existing Blindness checks pass. All 936 program
links / 1872 shader stages compile. Not tested inside Minecraft/Iris.
All previous cave-transition, fog, water and sunset edits are included.

Install Jasper-shaders-v1.3.1-darkness-fix.zip in shaderpacks and select it.
Earlier sections below describe the preceding updates.

## Cave/outdoor transition fix — 2026-10-28

Built on the previous sunset/fog and cave-water fixes.

- Removed eye-light gating from atmospheric fog and outdoor ground mist.
  Looking out of a cave no longer disables outdoor haze as eye light changes.
- Fixed Overworld final-pass exposure to time of day and removed the global
  eye-triggered shadow boost. Outside colours and saturation no longer change
  just because the camera steps under a roof or into a cave.
- Added surface-local cave visibility before fog and emission. Uses interpolated
  block/skylight, including held light; fully skylit and strongly torchlit
  surfaces do not receive the boost. A neutral unlit test surface is about
  18% brighter than the old cave lift, accounting for daytime exposure.
- Atmospheric haze fades in smoothly from 4 to 32 blocks, equally in all views,
  to preserve nearby cave detail without hiding the outdoor haze. Water and
  clouds share the stable air treatment. This is a distance-haze approximation,
  not a spatial simulation of air volumes: distant enclosed caves can also
  receive haze. There is no whole-view cave switch.
- Retained the muted cave-water tint, softened sunset and separation of solar
  sky glow from terrain fog. Underwater volumetric treatment and other-world
  exposure remain separate and retain their previous camera-light behavior.

Validation: 936 program links / 1872 compiled stages. 180 exact GPU comparisons
show camera-light invariance for fog/mist, colour grading, terrain and water
at day, dusk and night. Additional checks cover daytime/nighttime cave lighting,
black preservation, skylit/torchlit lighting, cave water, cloud fog, sunset fog,
night haze, ground mist, underwater masking and late entity visibility.
The brightness figure is a controlled linear-light fixture, not a claim that
all displayed cave pixels brighten by that percentage. GPU tests use Mesa;
Minecraft/Iris runtime appearance has NOT been verified.

Install Jasper-shaders-v1.3.1-cave-transition-fix.zip directly in shaderpacks
and select it in the shader menu. No extraction is required.

Earlier sections and legacy test records below describe previous versions;
this section and cave-transition-test-results.json supersede their claims
about eye-triggered cave fog suppression and global shadow adaptation.

## Sunset and distance-fog fix — 2026-10-28

Built on the cave-water lighting fix below.

- Separates directional sky glow from diffuse fog colour. The sunset aureole
  is no longer mixed over opaque terrain or used as cloud aerial-perspective
  colour. Existing shadow-tested solar shafts are retained.
- Reduces sunset saturation/brightness and the narrow solar halo, with a smooth
  fade into night. This is an artistic analytic atmosphere, not a physical
  atmospheric simulation.
- Removes endpoint block-skylight gating from distance haze: outdoor air in
  front of a dark cave opening now receives the same haze as air in front of
  a lit wall at the same distance. Smoothed camera skylight still suppresses
  additional nighttime haze when the viewer enters an enclosed cave.
- Applies outdoor aerial perspective to shaded water as well; the previous
  cave-water tint/scattering fix and cave-camera protection remain in place.
  Nether and End water gating retain their previous behavior.

Validation: 936 linked programs / 1872 compiled shader stages across all three
worlds and 13 variants. Actual GLSL synthetic tests cover equal fog for dark
and lit endpoints, removal of the directional fog glow, softer sunset sky,
monotonic distance haze, smooth camera-light transitions, cloud foreground
occlusion, cave suppression, shadow-blocked shafts, cave water, underwater
masking, falling-water transparency and late entity blending. See
sunset-fog-test-results.json and tools/test_sunset_fog.py for the new regression.
These checks use Mesa OpenGL; Minecraft/Iris runtime appearance has NOT been
verified. The screenshot supplied by the user was not modified or used as
fabricated after-image evidence. Earlier validation sections below are history.

Install: put Jasper-shaders-v1.3.1-sunset-fog-fix.zip directly in Minecraft's
shaderpacks folder and select it in the shader menu. No extraction is needed.

## Cave water lighting fix — 2026-10-28

Removes the artificial blue minimum from water scattering and reflections.
Sheltered scattering colour is 85% desaturated before local lighting, preserving
warm torch/held-light response. Cave Water Brightness now scales lit scattering
(default 1.0), rather than adding an unlit glow. Fully skylit water is unchanged.

Validation for this patch: 936 program links / 1872 shader-stage compilations;
synthetic pool and waterfall tests at four reflection qualities with darkness,
torches, held lights and night vision; water/entity blending, falling-water and
underwater-mask regressions. Outdoor pool and waterfall fixtures rendered
pixel-identically to the input version. These are Mesa OpenGL fixtures, not
Minecraft/Iris runtime screenshots. Older validation sections below are history.

# Clouds respond to atmospheric fog

Both realistic and cartoon clouds now use the same altitude-, weather-, and time-dependent atmospheric density as terrain. Their light blends toward the shared sky/fog colour according to the distance to each cloud sample. Distant/horizon cloud contrast fades most strongly; nearby overhead clouds retain more shape. Dusk cloud haze inherits sunset colour. Night atmospheric fog and Fog density controls affect clouds too. Terrain fog and the ground-mist ghosting fix are unchanged. Clouds keep their independent range; no terrain chunk-edge cutoff is applied.

Validated with shader compile/link and synthetic GPU checks; not yet verified inside Minecraft.

# Overall nighttime fog update

Adds a dedicated Lighting > Night atmospheric fog slider, default 1.0. Outdoor night haze now builds more strongly with distance, including at hilltop elevations, while close objects remain readable. The horizon uses a matching muted blue-grey scatter. The new haze fades in at dusk, is suppressed indoors/underwater, and does not use displaced depth or scene-colour sampling. Daytime values and the previous mist ghosting fix are retained.

The generated image is an illustrative preview, not an actual Minecraft render. Compilation and synthetic checks are provided; in-game appearance still needs checking.

# Balanced night colour update

Night saturation default increased from 0.55 to 0.85. Moonlit ambient illumination is gently lifted, with a restrained blue tint, and nighttime lamp illumination is slightly warmer at approximately the same luminance. Daytime lighting values, softened source brightness, bloom and the local ground haze ghosting fix are retained.

If Minecraft retains settings from a previous installation, set Post > Night saturation to 0.85. This implements the direction of the approved image preview; the preview is not an exact render of this code. In-game visual validation is still needed.

# Ground mist ghosting fix

Removed the screen-space ground reconstruction and composite ray march. These displaced depth samples could stretch plants, mobs and block edges into ghost silhouettes. Ground haze is now evaluated directly on upward-facing terrain, using only its own position, normal, skylight and world-anchored noise. No neighbouring scene colour or depth is sampled. Mobs, vertical plant quads, hands, sky and emissive blocks do not generate this ground haze.

This intentionally trades the previous free-air volume for subtle terrain surface haze. It follows rendered ground without an absolute world-height band. The normal dusk distance haze and softer night colours/lights are retained. Ground mist depth now controls optical thickness. Synthetic checks and compilation do not replace Minecraft visual testing.

Earlier release notes below describe superseded implementations.

# Ground-contact mist update

Replaces the previous absolute-height fog banks with depth-reconstructed mist above visible terrain. Density is greatest at the surface and fades continuously over 3 blocks by default. Lighting > Ground mist depth adjusts this thickness, not world altitude. Old Night fog height settings no longer apply. Night colour and light-source adjustments are retained.

This is screen-space terrain reconstruction: hidden/offscreen ground is unavailable, and mist fades where no reliable support is found. It can settle over visible foliage and water as well as solid terrain. Compile/link and synthetic GPU terrain tests passed; Minecraft visual/performance validation remains necessary.

Earlier release notes follow; altitude-layer descriptions below describe superseded versions.

# Jasper Shaders v1.4.2 — higher default night mist

Install `Jasper-shaders-v1.4.2.zip` in your shaderpacks folder and select this new pack.

Raised the default Ground mist top from Y=80 to Y=112 so the existing scattered banks appear on higher terrain without a manual adjustment. The bank shape, subtle strength, night-only timing, and night colour grading are unchanged. This moves the existing altitude band upward by 32 blocks; it remains world-height-based, not automatic terrain-following fog. The maximum possible range is now Y=76–112.

Validation: the existing synthetic GPU mist and grading checks pass at the new altitude, and shader program compilation passes. No Minecraft runtime test. Prior version notes below describe previous defaults.

---

# Jasper Shaders v1.4.1 — scattered night mist

Install `Jasper-shaders-v1.4.1.zip` in your shaderpacks folder and select it.

Night mist now forms irregular, world-anchored banks separated by clear areas. Smooth procedural noise varies coverage and bank height, removing the uniform layer. The upper edge varies by up to 12 blocks below the configured maximum (default Y=80), and each bank fades softly over its height. The overall possible range is Y=44–80 at default settings; this remains lowland mist, not terrain-following fog. Daytime appearance and v1.4 night colour grading are unchanged.

The mist uses 12 samples per visible surface ray within its altitude range. This costs more than the old uniform layer; performance has not been benchmarked in Minecraft. Strength and maximum height remain under Shader Options > Lighting. No frame-random noise or camera-relative patch positions are used.

Validation: all 936 program links across 13 variants passed, plus synthetic GPU tests for scattered coverage, smooth spatial transitions, daytime/underwater/shelter exclusion and preserved colour grading. About half the sampled horizontal test area has zero density. Not tested in Minecraft. Historical v1.4 notes below describe the previous uniform mist implementation.

---

# Jasper Shaders v1.4 — softer nights and lowland mist

Install: place `Jasper-shaders-v1.4.zip` directly in Minecraft's `shaderpacks` folder, then select it in Iris/OptiFine.

This update retains daytime grading and adds:
- Night saturation multiplier of 0.70, smoothly introduced near sunset. Applied after tone mapping to reduce exaggerated dark colours; bright lamps and lava are protected by luminance.
- Subtle silver-blue lowland mist at dusk/night, capped at 20% opacity. The default soft layer occupies world Y=56–80 and is strongest around Y=68. It is altitude-based, not a terrain-following volume; hilltops above the layer remain clear. It does not drift with camera altitude.
- No new mist in daylight, underwater, Nether or End. Local and camera skylight suppress it in sheltered areas. Hands and sky are excluded.

Controls: Shader Options > Post > Night saturation (1.0 restores the previous grading). Shader Options > Lighting > Night ground mist (0 disables it), and Ground mist top (world Y). Raise the latter for higher valleys; the layer remains 24 blocks thick.

Validation for this update: 936 OpenGL program links / 1,872 stages across 13 variants, synthetic GPU night/mist regression checks, and cave fog regression. The inherited general smoke suite stops on an obsolete SSAO assertion; the unmodified v1.3 archive fails that same assertion. Not tested in Minecraft or the Iris patching runtime. Older documentation and historical tests follow below; their historical claims are not new in-game validation.

---

## Sun rays addition

Subtle, shadow-mapped volumetric sunlight now appears through openings between
leaves and blocks in the Overworld. When submerged, sunlight creates somewhat
stronger shafts with restrained moving water-focus modulation and wavelength-
dependent distance attenuation. This is an artistic single-scattering effect,
not a simulation of refracted sunlight or water surface depth.

The march stops at the first visible surface (including the water surface when
looking out from underwater), excludes held items, fades within shadow-map
coverage, and switches off at night, in lava/powder snow, and outside the
Overworld. Underwater skylight suppresses it in enclosed dark caves. Rain reduces
its strength. It uses 32 shadow samples per affected pixel. The water material,
reflections, settings and all other effects are unchanged by this addition.

936 program links / 1,872 stage compilations and controlled GPU sun-ray tests
passed. Actual Minecraft appearance and frame rate have not been tested here.

## Smooth-reflection revision

This revision reduces steep wave slopes and fine ripple noise, keeps Fresnel
reflection strength steady across ripples, removes atlas-colour patching from
level water, and reduces sharp sun glitter. Reflected scenery still distorts
with the waves. The SSR tracer now refines all front-to-back crossings before
rejecting depth mismatches, preventing coarse steps from dropping valid hits.
It uses exact depth texels at silhouettes and eight refinement steps. Visible
sky directions can sample the rendered sky and clouds; hidden/off-screen scenery
still cannot be reflected. Cave skylight suppression and stream transparency
remain intact. Existing Water settings are retained.

Compile/link checks and the five water regression suites were rerun. SSR plane
fixtures at 6, 30 and 60 blocks pass on all three reflection quality levels.
These synthetic checks do not establish an exact visual match to a reference
shader, and this build has not been run inside Minecraft.

## Water update — 27 October 2026

Water now defaults to a softer, less blue tint and greater clarity, with calmer
waves and stronger angle-dependent reflections. Open Shader Pack Settings >
Water for Blue Tint, Clarity, Reflection Strength / Quality, Wave Strength /
Quality, and Cave Water Visibility. Medium and High profiles enable geometry
reflections; Low still uses sky fallback only. Reflection quality 1/2/3 uses
32/64/96 ray steps, so higher settings cost more GPU time.

Reflections use visible opaque scene geometry (including trees and blocks).
Off-screen or hidden objects cannot be reflected; screen edges fade to a sky
fallback suppressed by local skylight in caves. Water remains alpha-blended
over the live scene to preserve objects behind it. Falling stream faces retain
a visible translucent veil and do not behave like flat mirrors. Underwater fog
shares the colour and clarity controls. No shoreline geometry is displaced.

Validation: 936 program links / 1,872 shader compilations on Mesa; synthetic GPU
checks for actual reflection hits, empty-depth rejection, transparency, cave /
torch lighting, falling streams, underwater masking and entity blending.
These are not in-game screenshots or an Iris runtime test. Test reports below
from earlier updates are historical unless regenerated for this update.

# Current AA implementation: no projection jitter

The previous two TAA builds still shook in the user's Minecraft session. Their
synthetic tests did not validate that runtime behaviour. This version removes the
Halton sequence and ALL TAA offsets from geometry, sky, reflection lookup,
view-position reconstruction, bloom, final output and motion-blur reprojection.

The TAA menu now controls fixed spatial edge smoothing plus reprojected temporal
history. This is a deliberate change of technique, not conventional jittered TAA.
It retains anti-aliasing and temporal stabilisation, but cannot gather new subpixel
samples from a stationary camera. It may be softer than a well-integrated jittered
TAA implementation. No claim is made that the prior Iris-specific failure has been
reproduced or that this build has been visually tested in Minecraft.

Settings > TAA:
- Stable Temporal Anti-Aliasing: on by default; off bypasses edge/history/sharpening.
- Edge Smoothing: 0.75 default; 0 disables the spatial filter.
- History Strength: 0.85 default; lower reduces persistence/trails.
- History Clamp Range: 1.0 default; lower rejects old colour more aggressively.
- Sharpening: 0.15 default.

Frame/depth rejection, camera reprojection, resize/immersion reset, bounded
sharpening and existing lighting remain. AA settings persist across profiles.

Validation: 936 program links / 1872 stages across 13 variants passed on Mesa.
Actual geometry renders for terrain, entities, hand, water and both sky programs
across all three dimensions showed zero variation when only frameCounter changed.
A diagonal-edge fixture improved coverage error from 0.000307 to about 0.000115.
Missing/stale-history runs had zero frame variation; valid-history settling was
below 0.0002. All 24 history checks, 12 no-SSAO-outline cases and 18 corner-lighting
cases passed. These are synthetic GL tests, not Minecraft/Iris runtime tests.

Older revision notes below are historical and superseded by this section.

# TAA screen-shake fix

The resolve now samples the jittered current image onto a stationary display grid,
then stores and reprojects history on that same stationary grid. It no longer adds
previous-frame jitter to already resolved history. Explicit bilinear reconstruction
works with nearest-filtered Iris scene textures as well. Bloom and final depth lookup
are aligned with the corrected output. Existing settings and stronger corners remain.

Validation: all 792 program links passed. The 24 history/rejection checks passed.
A new stationary-pattern regression across 32 jittered frames reproduces the old
movement and verifies the fix with history active AND history rejected. Mean pixel
standard deviation: old 0.00721 vs fixed 0.00000193 with history; old 0.00729 vs fixed
0.000181 when history is rejected. These are synthetic Mesa tests, not Minecraft
screenshots or in-game validation. The original history test alone missed this bug.

Previous revision notes follow.

# TAA update

Temporal anti-aliasing is enabled by default. Open Shader Pack Settings > TAA.

- Temporal Anti-Aliasing: On/Off. Off also disables projection jitter and sharpening.
- History Strength: default 0.85. Higher values improve stability but may increase softness/trails.
- History Clamp Range: default 1.0. Lower values reject old colour more aggressively.
- Sharpening: default 0.15. Set to 0 for the softest image.

All profiles preserve these choices. Existing stronger block-corner lighting is unchanged.
Eight subpixel samples, camera reprojection, bilinear history sampling, depth rejection,
local variance colour clipping and conservative hand blending are included. History resets
on invalid frames, resizing, immersion changes and large camera jumps. Reflections and
view-position reconstruction compensate for jitter. Persistent history uses full-resolution
colortex5 (RGBA16F) and colortex6 (RGBA32F); composite3 resolves before final tone mapping.
Sharpening is bounded and does not feed back into history. Shadow maps are not jittered.

This adds GPU work and history memory. Moving entities do not provide per-object motion
vectors in this pack; rapid item motion, waving textures, water and clouds can still show
some temporal softness/trailing. Lower History Strength/Clamp Range if needed.

Validation: 792 program links / 1584 shader stages passed on Mesa OpenGL, including all
profiles, dimensions, TAA off and stronger settings. Synthetic history tests cover stale
frames, teleports, resizing, immersion changes, disocclusion, removed-object silhouettes,
and multi-frame edge stability (edge intensity standard deviation 0.165 -> 0.102 in the
controlled fixture). Existing no-SSAO silhouette and corner-lighting tests passed.
This is not an in-game Minecraft/Iris visual or performance test.

The older notes below describe previous revisions.

## Stronger corner shading and lighting controls — 27 October 2026

Lighting & Atmosphere now offers Block corner shading (default 1.25, previously
1.0), Corner contrast (1.8, previously fixed 1.6), Corner sunlight shading (0.65,
previously fixed 0.55), and Ambient sky brightness (0.85, previously fixed 1.0).
The default gives deeper creases and less washed-out outdoor shade. Ambient sky
brightness scales only Overworld skylight, before torch light/night vision are
added. It also affects other surfaces using ambient skylight, including water.
No new render passes or screen-space AO were added. This does not reproduce
Complementary's full lighting system. Minecraft Smooth Lighting must be enabled.

If retaining settings from an older version, set the four values above manually.
For the old look use 1.0 / 1.6 / 0.55 / 1.0 respectively. Other fixes retained.
Validation: 621 shader links, 18 corner-lighting cases and 12 no-ghost depth-edge
cases passed. Not tested visually in Minecraft; in-game tuning remains needed.

## Remove SSAO ghost silhouettes — 27 October 2026

Removed the faulty screen-space ambient occlusion pass that stamped repeated
object-shaped shadows onto surrounding surfaces. Its SSAO samples/strength menu
entries and profile overrides are removed too, so higher profiles cannot bring
it back. Existing saved SSAO settings no longer have shader options to affect.

The recent terrain Block corner shading remains active and adjustable under
Lighting & Atmosphere. Enable Minecraft Smooth Lighting for vertex corner AO.
Sun/moon shadow maps are retained. This is removal of the defective SSAO effect,
not a newly filtered SSAO implementation: dropped objects no longer get its
extra screen-space contact darkening. Corner lighting, clouds, water and all
other existing effects are retained. Removing its depth sampling reduces work.

Validation: 621 shader program links passed. A synthetic object depth-edge fixture
passed all 12 profile/dimension combinations without adding dark copies around
the object. All 18 corner-lighting cases passed, retaining corner shading and
emission. Minecraft runtime appearance has not been tested here. Earlier notes
below describing SSAO controls are historical and superseded by this patch.

## Block-corner lighting patch — 27 October 2026

Built from the ZIP attached with the mountain comparison screenshots.
Terrain vertex ambient occlusion now shapes both ambient lighting and a bounded
portion of direct sunlight. Previously sunlight bypassed corner occlusion,
washing out block joints and ledges. The new curve adds local depth while leaving
fully exposed surfaces unchanged. Emissive contribution is added afterward.
This is artistic contact shading, not Complementary's lighting implementation.

Use Shader Pack Settings > Lighting & Atmosphere > Block corner shading.
Default 1.0; range 0.0–1.5. Minecraft Smooth Lighting must be enabled, because
Iris supplies block-corner occlusion through the vertex alpha channel with
separateAo=true. The effect works with SSAO samples set to 0 and beyond the
shadow-map range on rendered terrain. It adds no screen-space sample passes.

The older SSAO algorithm is unchanged in this patch. Leave SSAO samples at 0
if its previously reported ghost outlines bother you; those settings may reset
when selecting a newly named ZIP. The new corner shading has no screen-space
silhouette sampling. It does not add long-distance cast shadows outside the
configured shadow-map range. Other water, sky and cloud changes from the input
archive remain intact.

Validation: 621 compile/link cases passed. Eighteen synthetic lighting cases
covered the three dimensions, off/default/strong corner shading and near/far
positions; checked monotonic corner darkening, retained direct light and emission.
Existing cave-water and water/entity blending regressions passed. Not tested
inside Minecraft/Iris; please compare the same mountain with Smooth Lighting on.

Reference: https://shaders.properties/current/reference/attributes/gl_color/

## Cloud quality profiles — 27 October 2026

Main quality presets now also select volumetric cloud sampling, shading and range:

| Profile | Cloud quality | Shading | Cloud distance |
| --- | --- | --- | --- |
| Low | Low (16 quality units) | Fast | 2000 blocks |
| Medium | Medium (24) | Balanced | 3000 blocks |
| High | High (32) | Balanced | 4000 blocks |
| Ultra | Ultra (48) | Detailed | 6000 blocks |

Ultra uses the maximum currently supported sampling, shading and distance.
These are balanced presets, not hardware-benchmarked optimal settings. Style,
thickness, height, coverage, density, size and speed retain your choices when
switching profiles. Cloud quality settings affect Realistic mode. All earlier
fixes remain included. Validation: all nine compile/link variants passed (621
program links), including the updated four presets. No Minecraft FPS benchmark.

## Customizable and optimized volumetric clouds — 27 October 2026

Shader Pack Settings > clouds now contains Sky style, Cloud quality, Cloud
thickness, Cloud base height, Cloud coverage, Cloud density, Cloud size, Cloud
speed, Cloud distance and Cloud shading. The extra shape/motion/range/shading
controls apply to Realistic mode; Cartoony retains its original appearance.
Thickness changes vertical depth; density changes opacity. Speed zero freezes
wind. Range stays independent of terrain distance. Defaults preserve the earlier
88-block depth and 192-block base; shading defaults to Balanced.

Optimization: adaptive integration uses at least 16 steps for short paths and
retains the selected 64–192 maximum for long grazing paths, with quadratic spacing
and stable stratification. Empty density regions skip the final noise octave
using a conservative upper bound. Atmosphere colour is computed once per ray.
Balanced shading uses one sunward density lookup versus two for Detailed; Fast
uses local density. Lower Cloud quality and Fast shading offer further savings.

Validation: 621 program links passed. Option-extreme renders, frozen/moving wind,
terrain occlusion, range independence, night/altitude and cloud-banding tests
passed. On one 256x144 synthetic Mesa SOFTWARE fixture, median draw/readback time
fell from 0.091s to 0.029s (three measured draws after warmup). This is not an
in-game GPU benchmark or an expected FPS multiplier. Real performance and final
appearance still need Minecraft/Iris testing. All earlier fixes remain included.

## Cloud approach banding patch — 27 October 2026

Realistic cloud integration now uses four substeps per quality unit, quadratic
spacing to resolve near-camera density, and fixed per-pixel stratification to
break up coherent horizontal sample slices. The early opacity cutoff is tighter.
Cloud quality labels and the Cartoony/Realistic switch remain available. This
increases worst-case cloud sampling cost; GPU performance is not benchmarked.
The numeric quality values now correspond to 64/96/128/192 maximum integration
steps, with early termination in dense cloud, rather than 16/24/32/48.

Validation: 621 program links passed. Both cloud styles passed the existing
synthetic depth, range, day/night and altitude checks. Before/after tests at seven
heights around the layer boundaries and inside it reduced coherent row banding;
the cloud-approach comparison image was visually inspected. The test includes
the previous integration source as a fixture for reproducibility. These are
synthetic GL tests, not Minecraft/Iris runtime verification. All earlier fixes
remain included.

## Selectable realistic sky and clouds — 27 October 2026

Open Shader Pack Settings > clouds > Sky style. Choose Cartoony for the original
block-cloud plane and sky colours, or Realistic (default) for a soft full-volume
cloud layer and more natural sky gradient. Cloud quality controls 16/24/32/48
raymarch samples; default High is 32. Realistic mode costs more GPU time; lower
Cloud quality if needed. The style is independent of the main quality presets.

The realistic layer spans heights 192–280, uses continuous 3D density, sunward
self-shadow samples, weather response, and day/night lighting. Clouds remain
independent of terrain render distance, clip against foreground terrain, and
support viewing from below, inside or above the layer. This is an artistic
volumetric approximation, not a physical weather simulation. Overworld only;
the previous End sky and all water fixes remain included.

Validation: 621 program links across nine variants including Cartoony passed.
Synthetic cloud tests passed for both styles at 16/32/48 steps: nonzero cloud
coverage, finite output at multiple camera heights, terrain occlusion, day/night
response and independence from the far uniform. Synthetic cloud-only previews
were inspected. No Minecraft/Iris runtime test or GPU performance benchmark was
available. Iris settings syntax checked against:
https://shaders.properties/current/reference/shadersproperties/shader_settings/

## End sky patch — 27 October 2026

The End now fills all empty-depth background pixels in deferred, independently
of vanilla sky mesh coverage. A continuous world-direction purple atmosphere
with a broad violet nebula replaces the uneven background. Terrain fog and water
reflection fallback use this same atmosphere. Opaque terrain is not overwritten.
Previous water fixes remain included.

Validation: 552 program links passed. Synthetic End renders in six directions
passed nonblack coverage, continuity, reflection-copy matching, dark geometry
preservation, final tone mapping and blindness checks. Nether-specific background
and fog regressions passed. The old Nether test's blank-other-dimensions assertion
was stale after procedural sky/cloud additions; dimension coverage is now tested
separately. No Minecraft/Iris runtime visual test was available.

## Falling-stream surface patch — 27 October 2026

Vertical water faces now use a coloured, translucent curtain with downward-moving
normal detail rather than lake-style mirror reflections and sharp sun highlights.
Flat water retains reflections. Side-face transmission is reduced, and estimated
side thickness is capped at 1.5 blocks so distant terrain is not treated as a deep
column of falling water. Reflection contribution is bounded by surface opacity.
Previous underwater masking and cave-lighting fixes remain included.

Validation: all 552 program links passed; underwater-mask, cave-water,
water/entity blending and stream-surface GPU fixtures passed. The stream fixture
checks both camera medium states and reflection qualities 0, 1 and 3. This is
synthetic OpenGL validation, not an in-game Minecraft/Iris visual test.

## Water fog tuning — 27 October 2026

Increased underwater extinction density by 30% and above-water absorption by
25%. Added a modest coloured surface veil (maximum transmission 80%, previously
96%) so thin streams look less like clear glass, including when viewed from
inside. Cave blue and local-light response are preserved. Previous hand-mask
fix remains included.

All 552 program links and the underwater-mask, cave-water and water/entity
synthetic GPU checks passed after this adjustment. In-game visual tuning still
requires user testing.


## Underwater tint patch — 27 October 2026

Corrected the composite hand mask: compare depthtex1 (opaque plus hand) against
 depthtex2 (opaque without hand), then check that the hand is in front of water.
The old depthtex0/depthtex2 comparison classified nearby translucent water as a
hand, abruptly disabling underwater fog at 1.5 metres. Water fog now uses local
smoothed sky/block lighting with a faint blue floor for caves.

Validation: 552 Mesa OpenGL program links / 1,104 stage compilations passed.
Synthetic GPU regressions passed for near-water fog, continuity across the old
cutoff, hand/water overlap, dry-camera output and cave/outdoor brightness in all
three dimensions. Existing cave-water and water/entity tests passed.
Not tested inside Minecraft/Iris. Older validation entries below describe prior
work; they are not claims of new in-game testing.

Manual check: enter a one-block waterfall and a cave pool; rotate and move near
water faces. Confirm no abrupt clear/blue split, then check daylight water and
the first-person hand. Physical tint differences across a real water boundary
are expected.

References: https://shaders.properties/current/reference/buffers/depthtex/
and https://shaders.properties/current/reference/uniforms/camera/

# Jasper-shaders 1.0 — water/player visibility update

An original, source-included Minecraft Java shaderpack targeting **Minecraft 1.21.1 with Iris 1.8.8**, using GLSL 330 compatibility shaders. Designed for an atmospheric, restrained Minecraft look with warm sunlight, blue evening ambience, soft shadows and reflective water.

**Status:** compiled, linked and exercised with synthetic OpenGL rendering tests. **Not tested inside Minecraft/Iris.** This is an installable shaderpack build, not a claim of confirmed in-game compatibility or visual quality. See `VALIDATION.md` for exact evidence and outstanding checks.

## Water/player visibility update

Water now uses ordinary alpha blending over the live scene, preserving players and other entities drawn after the opaque snapshot. The wave animation, native water texture and reflections remain. Snapshot-based refraction is removed; absorption uses scalar transmission rather than per-channel scene-color replacement. Water transmission has a visibility floor, so deep water and grazing reflections do not completely erase objects already drawn behind it. Multiplayer confirmation is still needed.

This release includes Jasper's requested restrictive `LICENCE`, replacing the previous MIT licence. The build script now checks the new filename.

## Dark-color update

HDR format directives now use Iris's documented block-comment form, preserving the symbolic RGBA16F names instead of macro-expanding them. Final display conversion now uses the piecewise sRGB curve with its linear near-black segment. Dithering uses the same offset for all color channels and fades out at absolute black. This targets coarse colored bands in very dark areas without simply blurring textures or desaturating the scene.

The previous water and Nether improvements are included. Actual buffer allocation on the user's GPU has not been measured; the change still needs an in-game visual check. `tools/test_dark_colors.py` verifies format declarations, pure black, neutral gradients and retained dark-ramp levels.

## Nether haze update

Nearby Nether terrain now has much less haze: artistic fog starts after 10 blocks and builds progressively with distance. Background haze is thicker and the chunk-edge fade starts earlier. Empty Nether background pixels are filled with the same atmospheric color used by distant terrain, instead of showing the black scene clear color. The Nether minimum haze color is slightly brighter. This is atmospheric haze, not volumetric smoke particles.

Natural water waves and the water atlas fix are retained. `tools/test_nether.py` and `nether-test-results.json` provide focused regression checks for the background fill and fog curve.

## Water hotfix

The previous build sampled `colortex3` in the water gbuffers pass. Iris binds the atlas there instead of scene color, causing item/block icons across the water. The opaque scene is now written to and sampled from `colortex4`, which is available in that pass. New checks explicitly reject gbuffers reads from `colortex0` through `colortex3`.

Water now uses several rotated layers of smoothly evolving seeded noise, rather than repeating sine-wave crests. Each layer moves at its own speed and changes shape over time. Fine ripples fade with distance. Depth-checked screen-space refraction and surface detail from the actual animated water atlas sprite remain enabled. Ordinary glass remains on its existing path. Waves animate surface normals/refraction; they do not displace the mesh.

Replace the previous ZIP in the same instance rather than keeping both under similar names. Select High to see the intended wave/reflection settings. The filename stays `Jasper-shaders-v1.0.zip` so it can replace the original directly.

## Installation

1. Install Minecraft Java 1.21.1 and a matching Iris/Sodium installation. Iris 1.8.8 has a published Fabric build for 1.21–1.21.1; use dependencies appropriate to your chosen Iris build.
2. Open Minecraft's game directory. For launchers with separate instances, use that instance's directory.
3. Place **Jasper-shaders-v1.0.zip** directly into `shaderpacks`. Keep it zipped.
4. Open **Options → Video Settings → Shader Packs**, select **Jasper-shaders-v1.0.zip**, and apply.
5. Open the shaderpack settings and select **Medium** or **High** to begin. The source defaults match High's quality settings.

Typical game directories: Windows `%APPDATA%\.minecraft`, Linux `~/.minecraft`, macOS `~/Library/Application Support/minecraft`. Custom launchers may use a different location.

This is a shaderpack, not a resource pack or a Fabric/Forge mod. Do not put it in `mods` or `resourcepacks`. The archive's `shaders/` directory is at its root.

## Implemented effects

- Directional sun and moon diffuse lighting, warm low-sun color, cool nights and rain-dependent illumination.
- Skylight ambient illumination, vanilla vertex AO, warm block lighting and distance-attenuated held-light illumination.
- Radially warped shadow mapping, normal-offset/depth bias, configurable disk PCF filtering, resolution and distance. Cutout alpha is tested in the shadow pass.
- Procedural, time-animated water wave normals; Schlick Fresnel; depth-dependent transmission blended over the current scene, preserving already-drawn entities.
- Optional water screen-space ray-marched reflections with four refinement steps, edge/distance fading and analytic sky fallback.
- Analytic sky gradients, sunset glow and sun-facing haze. Vanilla sun, moon, stars and clouds are retained.
- Distance/height/weather haze, chunk-boundary fading and underwater absorption. Nether and End have separate ambient/fog rules and no solar direct light.
- Depth-reconstructed SSAO for opaque geometry, with silhouette-conscious normal reconstruction and distance-limited occlusion.
- Block-ID-driven emissive treatment for the vanilla light blocks listed in `block.properties`.
- Rain-dependent upward-surface darkening and specular sheen; sun/moon highlights on water.
- Linear HDR scene buffers, separable half-resolution bloom, filmic tone mapping, saturation, contrast, exposure, optional vignette, output gamma and dithering.
- Modest exposure adaptation driven by Iris's smoothed eye skylight and time of day.
- Optional, center-focused depth of field and optional camera-only motion blur. Both default off in every preset.

## Settings and presets

All menu controls are connected to shader code. Numeric zero disables SSAO/bloom where offered. Reflection quality 0 keeps the analytic sky reflection and skips screen-space tracing. Water quality 0 uses flat geometric normals.

| Preset | Shadow map | Distance | PCF taps | AO taps | Wave octaves | SSR steps | Bloom |
|---|---:|---:|---:|---:|---:|---:|---:|
| Low | 512 | 48 blocks | 1 | 0 | 2 | 0 | 0 |
| Medium | 1024 | 64 blocks | 4 | 4 | 2 | 0 | 0.06 |
| High | 2048 | 96 blocks | 12 | 8 | 3 | 16 | 0.12 |
| Ultra | 4096 | 128 blocks | 20 | 16 | 4 | 48 | 0.18 |

Low disables rain surface sheen. Other presets enable it. Exposure, color controls and artistic fog are independent preferences and are not reset when changing quality presets. DoF and camera blur are deliberately independent artistic choices, rather than mandatory Ultra effects.

## Performance

No measured Minecraft FPS or GPU benchmark is available. Start with Medium on a midrange GPU and High on a stronger GPU. Screen-space reflections and filtered shadows are the principal expensive effects. Lower reflection quality first around large bodies of water; lower shadow resolution/distance and AO samples for general performance.

Four color attachments are used: full-resolution scene and opaque snapshot, plus two half-resolution bloom attachments, all RGBA16F. Their logical single-copy payload is 20 bytes per screen pixel (about 39.6 MiB at 1920×1080). Iris ping-pong copies, depth buffers, shadow maps and game resources add to this; that figure is **not total VRAM usage**. At 4096, shadow memory and draw cost increase substantially.

Bloom disabled at zero skips filter texture taps but retains the small output passes. Camera effects also retain a copy pass when disabled. No history buffer, compute shader, custom texture download or resource pack is required.

## Honest limitations

- Minecraft/Iris shader patching, actual geometry routing, image quality and hardware-driver compatibility remain unverified until tested in-game.
- Sky and haze are art-directed analytic approximations, not physically integrated multiple scattering. Clouds are Minecraft clouds, not volumetric clouds. There are no volumetric light shafts or path tracing.
- Water waves perturb normals, not mesh height; this avoids shoreline cracks and depth discrepancies. There is no displaced-water geometry; snapshot-based refraction has been removed to preserve late-rendered entities.
- Water SSR sees only the opaque snapshot already on screen. It cannot reflect offscreen objects, later transparent geometry or hidden surfaces. It falls back to the sky. Reflections can disappear at edges or miss thin geometry.
- Water transmission blends over the live framebuffer. Multiple overlapping transparent layers, particles behind water and translucent entities are not order-independent. This should be inspected in-game.
- No colored glass shadows; translucent terrain is excluded from shadow rendering. Single-map shadows can lose precision or show bias at grazing angles. Distant shading beyond the shadow map uses skylight as a fallback.
- Emissive identification is a vanilla block allowlist, not LabPBR texture support or colored dynamic global illumination. Lava and light-block atlas artwork is retained.
- Wet-surface highlights are a simple normalized-direction specular approximation, not a full measured-material BRDF. SSR is for water, not every glossy block.
- SSAO can miss offscreen occluders and exhibit small halos. It does not run separately on transparent surfaces.
- Exposure adapts to smoothed eye skylight, not a luminance histogram. Dark caves retain a small ambient floor for playability.
- Motion blur handles camera motion only; it has no moving-entity vectors or history. DoF uses a small depth-weighted disk and does not reproduce full lens bokeh. The first-person exclusion is heuristic and must be checked in-game.
- No TAA, temporal accumulation, resource-pack normal/parallax mapping, Distant Horizons, Voxy or VR-specific rendering support. Modded dimensions inherit a fallback and have not been tested. GLSL 330 requires driver support; macOS has not been tested.

## Source, tests and rebuilding

The installable ZIP **is also the full source distribution**. `shaders/lib` contains the implementations; entry points select a program and dimension using includes. Thin entry points are intentional shared-source organization, not empty shaders.

- `ARCHITECTURE.md`: pass order, inputs, buffer contract and color handling.
- `FILE_TREE.md`: exhaustive file tree.
- `VALIDATION.md`: test evidence and manual Minecraft checklist.
- `validation-results.json`: complete compile/link counts and driver.
- `render-test-results.json`: synthetic draw measurements.
- `test-evidence/synthetic-postprocess.png`: a synthetic test chart, **not Minecraft imagery**.
- `SHA256SUMS`: source checksums.
- `tools/validate.py`: compile/link all entry points across eight configurations using system EGL/OpenGL on Linux.
- `tools/render_smoke.py`: controlled OpenGL draw tests; needs NumPy and Pillow.
- `tools/build.py`: cross-platform standard-library structure check and deterministic ZIP assembly.

From the extracted project directory:

```sh
python tools/build.py
```

On Linux with Mesa EGL/OpenGL and NumPy/Pillow available:

```sh
python tools/validate.py
python tools/render_smoke.py
python tools/build.py
```

The validator provides the one Iris stage macro referenced by the sky shader; it expands includes and settings itself. It does not run Iris's Java shader transformer. Test fixture results must not be represented as Minecraft testing.

## Troubleshooting

If Iris reports an error, keep `logs/latest.log` and the first shader compile error. Check you selected the right game instance and version. If the pack loads but a particular effect has artifacts, try Medium with reflection quality 0 and DoF/motion blur off to isolate the subsystem. Compare daytime, nighttime and an underwater view. Report the Iris version, GPU, driver, profile, game dimension and screenshot alongside the log.

## Documentation consulted

Consulted on 2026-10-26; the implementation deliberately avoids recently added Iris-only rendering features.

- https://shaders.properties/current/how-to/compatibility_vs_core/
- https://shaders.properties/current/reference/programs/overview/
- https://shaders.properties/current/reference/programs/gbuffers/
- https://shaders.properties/current/reference/buffers/colortex/
- https://shaders.properties/current/reference/buffers/atlases/
- https://shaders.properties/current/reference/buffers/depthtex/
- https://shaders.properties/current/reference/buffers/shadowtex/
- https://shaders.properties/current/reference/uniforms/overview/
- https://shaders.properties/current/reference/uniforms/matrices/
- https://shaders.properties/current/reference/uniforms/rendering/
- https://shaders.properties/current/reference/shadersproperties/shader_settings/
- https://shaders.properties/current/reference/shadersproperties/rendering/
- https://shaders.properties/current/reference/shadersproperties/ordering/
- https://shaders.properties/current/reference/miscellaneous/block_properties/
- https://modrinth.com/mod/iris/version/1.8.8%2B1.21.1-fabric

## Copyright and licence

**Copyright (c) 2026 Jasper. All rights reserved**, except for the permissions in [LICENCE](LICENCE).

Jasper is the copyright holder for the protectable project material owned by Jasper. This release uses the **Jasper-shaders Personal Use Licence**, a restrictive licence. It is not offered under MIT or as open-source software.

You may:

- Install and use a lawfully obtained copy for personal gameplay, including on multiplayer servers.
- Make private backups and modifications for your own use.
- Publish screenshots, gameplay videos and streams, including monetised gameplay content, without distributing the shaderpack files or code.
- Share a link to Jasper's authorised download page.

Without Jasper's prior written permission, you may **not**:

- Redistribute, mirror, reupload or share the shaderpack files, even for free.
- Sell it, put it behind a paywall, or include it in a paid bundle or subscription.
- Redistribute modified, renamed, ported or repackaged versions.
- Include it in modpacks, launcher downloads or server download packages.
- Reuse protected shaderpack code or assets in another distributed project.
- Remove ownership notices or claim the shaderpack as your own work.

For exceptions, contact Jasper through the account or page where Jasper officially publishes the shaderpack. The full [LICENCE](LICENCE) governs; this section is a summary. These terms do not retroactively withdraw permissions validly granted for earlier copies under another licence, or override mandatory legal rights or third-party terms.


## Underwater night fix
Underwater absorption now runs once in composite using the nearest visible depth, including the water surface, rather than fogging distant above-water terrain in the geometry pass. Fog scattering scales with daylight and night vision. All shader variants compile/link locally; Minecraft visual validation remains required. Transparent surfaces such as glass can also shorten the depth-based fog distance. Earlier render-test artifacts describe the previous version.


## Independent cloud distance fix
Replaces vanilla clouds with a procedural block-style cloud plane at Y=192, extending 4096 blocks horizontally and fading from 2800 blocks. Render distance and server chunk distance no longer control cloud coverage. Opaque scene depth preserves terrain/entity occlusion. Cloud patterns differ from vanilla; resource-pack cloud textures are not used. The water fix is retained. All 552 program variants compile/link locally; Minecraft visual testing is still required. Older synthetic render evidence predates this change.


## Blindness sky fix
Blindness now applies to the complete scene after bloom and tone mapping, including sky, clouds, sun, moon, and stars. Replaces the old geometry-only attenuation with a 2-to-7-block visibility fade at full strength. Retains the water and independent cloud fixes. All 552 program variants compile/link. Synthetic OpenGL tests confirm exact black for sky/distant pixels with bright bloom under full blindness and unchanged near pixels. In-game verification remains required.


## Cave water lighting fix
Sky reflection fallback and outdoor water haze now use local skylight. Screen-space reflection hits keep their existing lighting. Sun glints use normalized skylight, avoiding residual sunlight at zero sky light. Previous water, cloud-distance, and blindness fixes are retained. All 552 shader programs compile/link; synthetic OpenGL tests at three reflection settings verify dark cave water, brighter outdoor water, and preserved block-light response. Minecraft appearance still requires verification.


## Soft blue cave water adjustment
Supersedes the previous cave-water darkness tuning. Adds a faint blue ambient floor in sheltered areas, reduces maximum cave Fresnel reflection, and preserves more background transmission. The tint fades out with skylight, leaving fully outdoor shading unchanged. Updated synthetic tests check blue channel ordering, bounded cave brightness, preserved torch response, blindness, and late-entity blending. All 552 compile/link checks pass. In-game appearance still needs review.
