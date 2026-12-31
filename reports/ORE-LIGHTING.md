# Subtle ore-colored light (Iris)

Uses the existing Iris voxel lighting volume to softly illuminate surfaces around glowing ores. Coal is explicitly excluded from the new light sources. Fixed vanilla mineral colors: iron warm tan; copper orange; gold yellow-gold; lapis blue; diamond cyan; emerald green; redstone red; Nether quartz warm white. Deepslate and Nether gold share their mineral's color. Texture packs that recolor ores do not alter this palette.

Control: Colored Lighting & GI > Ore Colored Light, default 0.10. Zero disables added light. Colored Block Lighting and Glowing Ores must be enabled. Both lit and unlit redstone use the same added source strength. With the feature disabled, existing vanilla activated-redstone lighting is preserved. Existing coal surface glow is unchanged; coal casts no added colored light.

No additional volume, render pass, propagation iteration, shadow resolution, or texture lookup was added. Performance has not been measured in Minecraft. A solid-emitter voxel kind injects only its own faint source and blocks unrelated incoming light. It also remains a blocker for End planet shafts and neighboring solar GI checks. At defaults, peak source radiance is approximately 0.063 versus 2.2 for a full-strength existing torch source, with the existing soft falloff and cascade blending.

OptiFine and macOS do not have the world-space colored lighting pipeline. Their existing surface-glow builds are retained; implementing surrounding colored lighting for them needs a separate renderer project. This feature is Iris-only, not falsely advertised as supported on those editions.

Validation: 19 build tests; Iris compile/link checks including both feature-off settings, GI-only and lamps-only configurations. Synthetic GPU testing exercised the actual shadow vertex voxel writes for all ore IDs, coal exclusion, matching redstone states, both off controls, and the colored-lighting switch. Actual compute dispatches verified color, falloff, opaque ore blocking, removal cleanup, plus existing lamps, glass filtering, GI and camera movement regressions. No Minecraft or Apple hardware visual/FPS test is claimed.

Subtle revision: default surrounding-light strength reduced from 0.35 to 0.10 (about 71% less emitted light), with 0.05 added for finer adjustment. Mineral surface glow is unchanged. GPU report is from the original 0.35 build; this revision changes only the setting default and its allowed values.
