# Temporal supersampling in v1.5.9

Terrain, entities, hands, sky, water and selection lines sample eight subpixel positions in opposite pairs. Shadow maps and fullscreen passes stay fixed. Reconstruction accounts for the shift in depth, screen-space reflections and optional motion blur. The resolver combines bounded cubic history with current samples and reduces sharpening on highlights. TAA off disables both the offsets and accumulation.

## Snowy forest test

Windows, Minecraft 26.4.1, Iris 1.12.5, Vulkan, RTX 4070 Ti, 2560 x 1351, High presets. The comparison used Complementary Reimagined r5.10.1 with its built-in Unbound style. I took Minecraft screenshots from a fixed position above the spruce trees before and after horizontal camera turns of about 3.3 to 3.45 degrees. I aligned the views by fitting camera rotation and compared luminance after normalizing each 20 x 10 pixel region for local contrast. Lower values indicate less change between the two views.

| Pack | Distant crowns | Middle crowns | Near crowns |
|---|---:|---:|---:|
| Jasper 1.5.8 | 0.402 | 0.249 | 0.222 |
| Complementary Unbound style | 0.353 | 0.225 | 0.213 |
| Jasper 1.5.9 | 0.188 | 0.129 | 0.139 |

These are matched views at the ends of short pans. They cannot establish continuous flight quality or isolate AA from lighting, fog and softness. In two stationary comparisons 0.013% and 0.031% of the 920 x 180 treetop pixels changed by more than 25 brightness levels out of 255. Some shimmer remains. Motion of individual entities has no separate velocity buffer and may leave trails. Apple drivers and OptiFine were not tested in Minecraft.

## Reproduction and compatibility

Run tools/benchmark_aa.py with a v1.5.8 Iris ZIP as the first argument on a compatibility OpenGL driver with glfw, PyOpenGL and NumPy installed. The benchmark supplies the matching sampling offset to a synthetic moving pattern and compares against 64 reference samples per pixel.

| Speed in pixels per frame | RMS change in error, v1.5.8 | RMS change in error, v1.5.9 |
|---:|---:|---:|
| 0 | 0 | 0.00399 |
| 0.35 | 0.05996 | 0.05472 |
| 3.6 | 0.13193 | 0.10822 |
| 12.25 | 0.08965 | 0.07708 |

The additional history taps cost GPU time during motion. The synthetic 1080p pass at 3.6 pixels per frame measured 0.1233 ms versus 0.1094 ms in v1.5.8. The 28 master tests passed. All 228 graphics programs linked on Windows with TAA on and off, and the Iris parser accepted 328 stages. Older bundled test reports describe earlier builds. The Linux Mesa harness was updated but not run here. The Iris log reported existing boolean option warnings during load.
