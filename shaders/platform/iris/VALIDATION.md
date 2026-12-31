# 1.5 validation

The current graphics compilation report is `validation-results.json` and the
new GPU transport report is `colored-gi-test-results.json`. See
`COLORED-LIGHTING-GI.md` for limitations. No Minecraft or FPS testing was possible.
Reports below and other historical test fixtures refer to previous revisions.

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

## v1.4.2 (2026-10-28)

Default mist top raised from 80 to 112. Existing GPU mist fixtures translated upward by 32 blocks to verify identical behaviour at the new altitude. `tools/test_night_mist.py` and `tools/validate.py` pass. No Minecraft runtime test. Earlier entries below are historical.

## v1.4.1 (2026-10-28)

Replaced uniform mist with world-space noise banks and varying heights. Current `tools/validate.py` and `tools/test_night_mist.py` pass. The density-grid GPU fixture has about 51% fully clear area at Y=68, with a maximum adjacent density change of 0.101 over 4 blocks. Mist is invariant to frame time, stays within its height range, and preserves daytime and non-Overworld grading. No in-game/performance test. The inherited general smoke suite limitation described below remains.

## v1.4 validation (2026-10-28)

Current run: `tools/validate.py`, `tools/test_night_mist.py`, `tools/test_cave_fog.py` passed on Mesa software OpenGL. Night fixture RGB spread fell about 35%; the result depends on input colours and is not a universal saturation measurement. Checks cover unchanged daytime/other dimensions, no mist above/below its finite layer, zero mist in daylight/shelter/underwater, continuous horizontal rays, and visibility looking down into the layer. All validation is synthetic, not Minecraft screenshots or Iris runtime validation. The inherited `tools/render_smoke.py` stops at its SSAO-change assertion (zero difference). The same failure was reproduced on the untouched v1.3 archive, so this suite is not claimed as passing. Other reports below are inherited historical evidence.

## Sun rays addition

Compilation: 936 program links / 1,872 shader stages passed.
New sun-rays-test-results.json: illuminated/blocked shadow buffers, patterned
occlusion, nighttime suppression, rain attenuation, foreground depth limits,
hand exclusion, temporal continuity and disabled Nether/End shafts all passed.
Underwater-mask regression rerun and passed. These are synthetic GPU fixtures,
not Minecraft screenshots. Existing water reports are from the unchanged water
material's previous revision.

## Smooth-reflection revision

936 links / 1,872 shader stages passed. Water-update, cave-water,
stream-surface, water-entity and underwater-mask GPU tests passed again.
water-update-test-results.json now covers SSR surfaces at 6, 30 and 60 blocks.
No in-game validation was available.

## Latest water update (27 October 2026)

See water-update-test-results.json, validation-results.json,
cave-water-test-results.json, stream-surface-test-results.json,
underwater-mask-test-results.json and water-entity-test-results.json for checks
rerun for this update. The stream minimum opacity threshold is now 0.20,
reflecting the explicitly requested increase in transparency (previously 0.45).
Earlier narrative and other reports below describe prior builds.
No Minecraft/Iris runtime was available. SSR cannot reflect hidden geometry.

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

# Jasper-shaders 1.0 water-hotfix validation report

Date: 2026-10-26. Target: Minecraft Java 1.21.1, Iris 1.8.8.

**Result: source structure checks, OpenGL compile/link tests and controlled synthetic draw tests passed. Minecraft runtime compatibility has NOT been confirmed.**

## Water regression and scope

The user confirmed the previous build loaded, then supplied an in-game screenshot showing the atlas spread across water. That symptom matches the documented Iris restriction: colortex0–3 are not scene samplers in gbuffers. The previous desktop OpenGL test harness had assigned the scene to colortex3 itself, hiding this integration fault. That earlier validation was insufficient.

The hotfix moves the snapshot producer and both water consumers to colortex4. Linked gbuffers programs are now checked for forbidden active samplers. A negative-control run deliberately reintroduced colortex3 in memory and was correctly rejected with `Forbidden Iris gbuffers scene sampler`. All eight corrected setting combinations pass that guard.

Three added render checks verify that water transmission responds to the supported scene sampler, wave quality changes refraction/shading, and the native atlas sprite contributes detail. The time-animation check also passes with the revised wave function. No new in-game test of this hotfix was performed here; shoreline behavior, look and motion remain to be checked in Minecraft.

## Environment and test boundaries

- Mesa 25.2.8, OpenGL 4.5 compatibility context, LLVM llvmpipe software renderer.
- GLSL source version: 330 compatibility.
- Linux surfaceless EGL context, invoked through Python ctypes.
- No Minecraft installation/instance was available. No Minecraft world was loaded. No Iris Java shader transformer was executed.
- These are actual driver compilations and GPU-pipeline draw calls through software OpenGL, rather than only text linting. They are not game tests, hardware GPU benchmarks or a visual acceptance review of Minecraft scenes.

## Compiler checks

23 vertex/fragment program pairs × three dimension entry sets = 69 program pairs.

Every pair was compiled and linked under all of:

1. Default source settings.
2. Low.
3. Medium.
4. High.
5. Ultra.
6. Ultra with depth of field and camera motion blur enabled together.
7. Low with flat water normals.
8. High with reflection quality 2 (32 steps).

**1,104 shader-stage compilations and 552 program links passed.** This covers all compiled on/off branches and reflection/wave quality levels, but is not an exhaustive Cartesian product of every slider value.

The validator resolves absolute includes under `shaders/`, rejects missing/cyclic includes, substitutes declared option values, checks paired stages, and supplies the `MC_RENDER_STAGE_STARS` preprocessor token that Iris normally injects. It checks matching shader interfaces through real program linking. It does not imitate Iris's full rewriting or binding logic.

## Controlled rendering checks

**25 draw/response checks passed, with finite pixels and no OpenGL error in the tested draw paths.** See `render-test-results.json` for values.

- SSAO changes a stepped-depth fixture.
- Horizontal/vertical bloom produces positive highlight spread using half-resolution attachments.
- Exposure changes tone-mapped output; final values remain in display range.
- Depth of field changes an out-of-focus fixture.
- Camera movement changes the reprojection blur fixture.
- Overworld terrain produces nonblack daytime output.
- A controlled shadow-depth occluder darkens its receiver.
- Day/night lighting differs.
- Rain lighting differs.
- Underwater absorption differs.
- Nether and End terrain fixtures produce nonblack output.
- Mapped emissive blocks differ from ordinary terrain.
- Water wave normals change with time.
- Water material ID produces different shading from ordinary translucent terrain.
- Water transmission reads the supported opaque-scene sampler.
- Wave quality changes refraction and surface shading.
- The atlas sprite contributes water surface detail without being used as scene color.
- Entity, block-entity, first-person, weather and shadow shaders draw finite output.
- Analytic sky shader draws finite output.

Fixtures use synthetic textures/depth and explicit uniform values. They establish that tested mathematical paths run and relevant controls have an effect. They do not establish shadow alignment on Minecraft chunks, successful SSR hits in a real world, correct entity sorting, HUD/hand integration, star placement or subjective visual quality. The bundled test image is explicitly a synthetic post-processing chart, not a game screenshot.

## Integration and packaging checks

- Complete vertex/fragment pairs for every supplied program in each dimension set.
- All includes resolve; no empty source implementations.
- Shared settings definitions; menu and preset references resolve to declared legal values.
- No custom unsupported sampler names; documented Iris uniforms and attributes used.
- Buffer routing explicitly documented; water uses a separate opaque copy rather than sampling its own color attachment.
- Half-resolution bloom allocation and matching output targets checked.
- Color/depth-space consistency reviewed; projection inverse used for depth reconstruction.
- Manual code review corrected water's duplicated fog application and terrain cutout testing with separate vertex AO.
- Source files, documentation, complete tree, reproducible build tools and test outputs included.
- ZIP root contains `shaders/`, with no extra enclosing project directory.
- ZIP duplicate-name and CRC checks pass when assembled by `tools/build.py`.
- SHA256SUMS records the bundled file contents, excluding itself.

## Outstanding in-game acceptance checklist

The following items are **not performed**, and must pass before this build can be called runtime-confirmed:

- Launch Minecraft 1.21.1 with Iris/Sodium, select the ZIP and inspect `latest.log` for compile/patch/link errors.
- Check Overworld noon, sunrise, sunset and night; sun/moon shadow direction, stationary-camera stability and moving-camera precision.
- Check every preset and menu slider, resize the window, change fullscreen and render distance, reload shaders and switch dimensions.
- Check Nether and End lighting, fog and sky; check End portal and beacon geometry.
- Check caves, held torches in both hands, night vision, blindness and glowing entities.
- Check rain, snow, cloud edges, wet surfaces and entering/leaving shelter.
- Check water from above and below, shallow/deep shorelines, waterfalls, wave motion, reflection edge fade and SSR hit accuracy.
- Check stained glass, slime, ice, portals, particles and multiple overlapping translucent surfaces.
- Check leaves/cutout textures, signs, block breaking overlays, entity damage tint, enchanted armor and items, nametags and emissive eyes.
- Check first-person opaque/transparent items with DoF/blur off and on, sprint/FOV changes, camera rotation and third-person.
- Check representative NVIDIA, AMD and Intel hardware; no GPU model has been benchmarked here.

If any fail, retain the first error and a minimal reproduction scene. This report intentionally leaves those checks open instead of marking unobserved behavior as passed.

## Natural wave update

The user confirmed the atlas bug was fixed, but observed overly repetitive wave patterns. The sine-based gradient has been replaced by rotated multiscale value noise with analytic spatial derivatives, independent advection and smooth time-slice evolution. No new textures or shader interfaces were added.

All 1,104 shader compilations and 552 links were rerun successfully. The 25 synthetic checks include comparing adjacent frames 0.016 seconds apart with frames 6 seconds apart: adjacent-frame change remains below a quarter of the longer-term change. This checks continuity, not subjective realism. In-game appearance of this wave update remains to be checked by the user.

## Nether haze update

User feedback: excessive nearby fog and pitch-black gaps beyond rendered Nether terrain. The update changes Nether distance fog and fills untouched Nether background depth with the matching atmosphere color. The exact visual result has not been tested in Minecraft here.

All 1,104 stage compilations, 552 links and 25 general synthetic render checks pass after the change. Ten additional recorded checks in `nether-test-results.json` verify that empty Nether pixels and the opaque snapshot receive matching nonblack haze, Overworld/End background behavior stays unchanged, loaded black geometry is not replaced, and the actual fog function increases monotonically at six distances. At a 128-block render distance and default fog setting, the sampled haze fractions are 0 at 4/10 blocks, about 0.036 at 20, 0.653 at 64, 0.947 at 100 and 1.0 at 128. These are synthetic shader measurements, not Minecraft screenshots or performance benchmarks.

## Dark-color update

User screenshots show colored bands/patches in dark areas. Premature color quantization is a suspected contributor; actual Iris attachment formats on the user's GPU have not been inspected. Format tokens now use the documented block-comment declaration, and final output uses piecewise sRGB encoding instead of a pure gamma power. Dither fades out at zero luminance.

The full compilation/link suite, 25 general rendering checks and Nether checks pass. `dark-color-test-results.json` additionally records exact black preservation, equal channels for neutral gray and monotonic dark-ramp output within dither tolerance. A synthetic 0–0.03 linear ramp retained 131 measured output levels at 0.001 measurement resolution, compared with 12 for a deliberately 8-bit-quantized input fixture. This comparison demonstrates the importance of retaining scene precision; it does not prove the user's original runtime buffer was 8-bit. In-game confirmation of the fix is outstanding.

Reference: https://shaders.properties/current/reference/constants/buffer_format/

## Water/player visibility update

The user reported players vanishing across the water interface; the screenshot shows a submerged body being replaced by water/terrain. The prior water output replaced the live framebuffer with an earlier snapshot at alpha 1. The update uses explicit straight-alpha blending over live scene color, keeps wave/reflection shading, removes snapshot transmission/refraction and avoids a second absorption path when the camera is underwater. This diagnoses and fixes a compositing failure mechanism; it is not proof of every Minecraft entity draw order.

All 1,104 stage compilations and 552 links pass, as do the general rendering, Nether and dark-color suites. Six new real OpenGL blend fixtures retain independently colored late-scene markers absent from the opaque snapshot under LOW/HIGH/ULTRA and above/below-water camera states. See water-entity-test-results.json. Actual two-player tests with skins, armor, nametags and both camera sides are outstanding. The requested restrictive LICENCE and corresponding README terms are included in this release; build.py now expects LICENCE.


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
