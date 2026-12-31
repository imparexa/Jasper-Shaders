# Optional rainbow block outline

All three editions: Camera & Color > Rainbow Block Outline, Off by default. Muted rainbow gradient with a 16-second colour cycle; native line width and alpha retained. Uses the existing basic/line fallback and renderStage == MC_RENDER_STAGE_OUTLINE to target the selection outline only. Fog and the existing post-processing still apply. No new render pass, texture lookup, or geometry expansion. The feature compiles out when disabled. Ore glow is preserved.

Validation: 19 build tests; shader compilation/linking with default settings and explicit outline-on variant on Mesa, plus existing profile checks. ZIP comparison against the ore builds limits runtime changes to settings, geometry fragment code, menu and English labels. Actual Minecraft/OptiFine/Iris and Apple GPU visual testing still required.

Loader references: https://shaders.properties/current/reference/macros/render_stages/ and https://github.com/sp614x/optifine/blob/master/OptiFineDoc/doc/shaders.txt
