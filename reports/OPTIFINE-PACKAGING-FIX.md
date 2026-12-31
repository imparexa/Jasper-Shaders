# OptiFine 1.5.2 — dimension-directory packaging fix

Reported environment: Minecraft 1.21.4 with OptiFine. The screenshot shows Overworld-style clouds in the End and a noisy purple background.

## Confirmed defect and likely explanation

The initial master builder wrote only regular file entries into its ZIPs. The original uploaded OptiFine pack had explicit `shaders/`, `shaders/world1/`, and `shaders/world-1/` directory entries; the generated 1.5.1 pack had none. Ordinary ZIP extraction recreates these folders automatically, so the previous extracted-source compile checks could not detect the packaging difference.

OptiFine documents that the presence of a dimension folder controls whether shaders are loaded from that folder instead of the default shader folder. A directory lookup in a ZIP can require an explicit entry. A missed End directory followed by loading the default Overworld programs is consistent with the reported clouds and missing custom End sky. This is a strong diagnosis, not an observed reproduction inside OptiFine 1.21.4; the exact installed OptiFine binary was not available for inspection or execution.

Reference: https://github.com/sp614x/optifine/blob/master/OptiFineDoc/doc/shaders.properties (dimension-folder section).

## Changes

- `build.py` writes every parent directory as an explicit deterministic ZIP directory entry, including both dimension folders.
- ZIP validation checks directory entries separately from file contents, then performs CRC and exact payload checks.
- Regression tests verify End/Nether directory entries and their dimension wrappers, and reject the previous file-only ZIP format.
- OptiFine output advances to 1.5.2 to distinguish the corrected package. Iris remains 1.5.3 and macOS remains 1.5.1.
- No GLSL, options, textures or shaderpack file payloads changed from the End-port builds. All three builds receive the packaging correction. All three generated packs are included under `dist/` in the master project.

## Validation and limits

17 regression tests pass. Direct ZIP comparisons prove that all regular-file bytes are unchanged; the difference is ZIP directory metadata and the OptiFine output name. `packaging-fix-validation.json` lists each archive's explicit directories. Repeated builds remain deterministic.

The previous Mesa shader compilation evidence remains applicable to the unchanged shader bytes; it was not rerun as a substitute for testing this loader issue. Minecraft/OptiFine 1.21.4 was not run here. Please select the new 1.5.2 ZIP explicitly in the shader menu and test the End and Nether. If the problem remains, provide `.minecraft/logs/latest.log` from immediately after selecting this pack so the next fix can target loader/program errors rather than infer them from pixels.
