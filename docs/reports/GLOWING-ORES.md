# Subtle glowing ores

Adds a surface glow to coal, iron, copper, gold, lapis, diamond, emerald, redstone, their deepslate variants, Nether gold and Nether quartz in all three builds. Mineral colour masks use the existing atlas sample. Coal receives a particularly faint neutral glow. Stone retains normal lighting except possible mask overlap in unusually dark/custom textures.

Lighting > Glowing Ores: default 0.25, optional 0/0.15/0.4/0.6. Independent of lamp strength and coloured lighting. Applied before fog, without extra texture samples, render passes or animation. This is surface emission, not new light cast onto neighbouring blocks. Existing activated-redstone world lighting remains intact. Vanilla-style textures are the target; differently coloured resource packs may need different masks.

Build/static checks and Mesa compile/link checks are automated; Minecraft visual quality, real loader behaviour, Apple drivers and FPS require in-game testing. No Minecraft visual or performance result is claimed.
