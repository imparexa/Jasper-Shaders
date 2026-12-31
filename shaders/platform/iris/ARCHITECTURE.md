# 1.5 lighting pipeline additions

Shadow vertices atomically voxelize block ID, emission level and albedo into
`voxelMaterial`. Iris clears this integer image every frame. Setup clears four
RGBA16F light history images. Shadowcomp compute stages propagate direct and
indirect light using alternating A/B images; the first stage reprojects integer
camera motion. An even number of stages always leaves results in A. Image
barriers use Iris's sequential compute ordering; concurrent compute is disabled.
Terrain, water and entities sample the final world-space volumes. The shadow
map now retains translucent geometry and its color; opaque-only shadowtex1
prevents transparent surfaces from allowing light through an opaque occluder.

The historical architecture below predates these additions.

---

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

# Rendering architecture

## Pass and buffer contract

| Stage | Reads | Writes | Purpose |
|---|---|---|---|
| shadow | gtexture, vertex attributes | shadow depth, shadowcolor0 | Alpha-tested casters with shared radial distortion |
| opaque gbuffers | gtexture, light coordinates, shadowtex0, matrices | colortex0 and automatic depth | Linear forward HDR shading with per-surface fog |
| deferred | colortex0, depthtex1, depthtex2 | colortex0 and colortex4 | SSAO and opaque scene snapshot |
| translucent gbuffers | atlas, shadowtex0; water also colortex4/depthtex1 | colortex0 and engine depth where enabled | Forward translucent shading and live-framebuffer water blending |
| composite | colortex0, depthtex0/2, current/previous matrices | colortex0 | Optional DoF and camera reprojection blur |
| composite1 | colortex0 | colortex1 | Thresholded horizontal bloom, half resolution |
| composite2 | colortex1 | colortex2 | Vertical bloom, half resolution |
| final | colortex0, colortex2 | screen | Exposure, bloom combine, tone map, grade, gamma, dither |

Iris composite/deferred ping-pong behavior separates the input image from the output image when rewriting colortex0. Water reads colortex4, which is not an attachment of the water pass. The bloom passes read and write distinct attachments. There is no intentional sampler/render-target feedback.

All four color attachments use RGBA16F. The scene is cleared each frame; the opaque copy and bloom buffers are overwritten by full-attachment passes. No persistent temporal history is allocated. Buffer size directives change bloom allocation to 0.5 × 0.5, rather than merely shrinking the viewport into a larger image.

The stock geometry texture is `gtexture`, not a custom atlas uniform. Texture coordinates use `gl_TextureMatrix[0]`; lightmap coordinates use `gl_TextureMatrix[1]`. In compatibility profile, Iris transforms the legacy geometry attributes internally. The provided vertex shaders do not attempt to add a chunk offset a second time.

## Coordinate conventions

View positions are `gl_ModelViewMatrix * gl_Vertex`. For shadow lookup, `gbufferModelViewInverse` converts these positions to camera-relative player space. `shadowModelView` then `shadowProjection` convert to light clip space. Rasterization and lookup share the same radial XY distortion and Z compression. Normal-offset bias is applied before projection and a small depth bias after projection. Out-of-map positions are guarded before sampling. The shadow map fades into a skylight-gated fallback near its distance limit.

Screen positions are reconstructed from depth with `gbufferProjectionInverse`, not a linear-depth formula that assumes `far` is the projection far plane. Iris's `far` uniform is used only for the visible chunk-boundary fade. Texture depth is mapped from [0,1] to clip Z [-1,1]. No reversed-Z assumption is made.

Camera blur reconstructs player-relative position, adds current minus previous camera position, then applies the previous view/projection. It samples only the current scene along that velocity. Thus it uses prior matrices, but is not temporal accumulation and does not require a history buffer.

## Geometry and dimensions

Root shader entry points select Overworld behavior. Complete `world-1` and `world1` entry-point sets select Nether and End behavior. Shared functions provide their ambient/fog rules. Solar directional terms and shadow lookups are compiled out there. Their shadow entry points remain valid; Iris can omit unused shadow work.

Terrain has explicit separate vertex AO, while water preserves transparency and material selection. The water program covers translucent terrain generally, so only block ID 10001 enables water shading. Glass follows the ordinary translucent path. Light-emitting blocks use ID 10002. Block entities and entities use the entity tint overlay. First-person shaders omit distance haze and shadow lookup on the item itself.

Basic geometry, generic textures, lit textures, terrain, entities, block entities, both hand paths, water, weather, both sky paths, clouds, damage overlay, enchantment glint, emissive eyes and beacons have explicit entry points. Remaining Iris subprograms use their documented fallbacks. No optional ENTITY_TRANSLUCENT feature or new-version-exclusive program is requested.

## Color and transparency

Atlas and tint RGB are decoded with an approximate gamma 2.2 curve. Lighting, fog and alpha blending operate on linear HDR RGB. Vertex AO is a multiplier rather than a second gamma conversion. Shader color grading occurs after the filmic shoulder; the piecewise sRGB display transfer is applied once before dithering.

Ordinary transparent geometry preserves source alpha. Water now outputs straight-alpha surface scattering/reflection and explicitly uses SRC_ALPHA / ONE_MINUS_SRC_ALPHA blending. The current framebuffer supplies transmitted terrain and entities; water no longer substitutes the older opaque snapshot or writes alpha 1. Scalar transmission approximates absorption, with a 12% minimum to avoid erasing existing objects. Underwater geometry already receives camera-distance absorption, so the water interface does not apply another long absorption path. Snapshot-based refraction has been removed. The opaque snapshot remains available only for optional reflections. Overlapping translucent surfaces and entities drawn after depth-writing water still depend on Minecraft/Iris ordering and need runtime testing.

Minecraft sun/moon texture blending, glint blending and world overlay ordering are inherited. These integration details need the outstanding Iris runtime tests.

## Quality controls

Every numerical option is declared once in `lib/settings.glsl`, with a legal value list, and included consistently. The menu uses only these options plus the recognized shadow constants. Presets replace shader definitions/constants, so loop counts and disabled feature branches can be optimized at compile time. DoF and motion blur are disabled by default; zero SSR removes its ray-march body, and zero AO removes its sampling loop.

There are no downloaded textures or external shader dependencies. GLSL sources remain human-readable within the ZIP.

## Water hotfix: Iris sampler restrictions

In gbuffers, colortex0 through colortex3 sample the atlas rather than the scene. The prior version incorrectly used colortex3. The deferred snapshot now writes attachment 4; water transmission and SSR read colortex4. The validator checks linked active uniforms against this rule. This is distinct from desktop OpenGL legality, which was insufficient to catch the original bug.

Refraction changes only the screen-space scene UV, never the atlas UV. Candidate scene samples are rejected if their depth lies in front of the water surface. The native animated water sprite modulates surface scattering and a small transmission detail term. Wave gradients now come from analytic derivatives of quintic-interpolated value noise. Layers are rotated, offset and advected independently. Interpolating independent seeded time slices changes wave shapes continuously instead of resampling random values each frame. A screen-footprint filter fades fine ripples at a distance.

## Nether background and fog

In Nether deferred, pixels whose opaque depth is exactly the clear value 1.0 receive atmosphere color before scene/snapshot outputs are written. This occurs before translucent geometry, so later particles and effects still composite normally. Loaded surfaces, Overworld and End background paths are unchanged by this fill. Fluid immersion and blindness are applied through the shared fog function.

Nether artistic haze has a 10-block clear region and quadratic optical depth thereafter, with a render-distance-dependent length scale clamped to 48–96 blocks. The edge fade runs from 55% to 90% of the render distance. Both distant surfaces and the empty background use the same biome-dependent atmosphere color with a slightly brighter warm minimum. This is a depth-dependent haze approximation, not volumetric smoke.

## Dark-color precision update

The four requested RGBA16F formats are declared symbolically inside a block comment, as documented by Iris, avoiding macro replacement of format names with numeric GL enums. A compile test alone cannot verify the framebuffer format that Iris allocates. The build now guards against reintroducing that macro.

Display encoding uses the linear sRGB segment below 0.0031308 and the standard power segment above it. A simple 1/2.2 power previously exaggerated tiny near-zero values. Shared-channel dithering fades to zero at absolute black, preventing lifted-black noise or independently colored grain. No blanket shadow desaturation or texture blur was added.

## Multiplayer visibility update

This update supersedes earlier descriptions of snapshot-based water transmission/refraction. The earlier scene snapshot can omit entity layers, and replacing live color with that snapshot removed their submerged pixels. The revised surface blend retains current scene color. Explicit blend directives cover all three dimension water programs. Test markers drawn into the live framebuffer but absent from the snapshot remain visible in LOW/HIGH/ULTRA, above and below water, in six controlled OpenGL tests.
