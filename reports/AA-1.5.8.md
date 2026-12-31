# Adaptive temporal anti-aliasing

The three editions share one 3x3 neighbourhood for directional edge smoothing and variance limits on reprojected colour. The filter keeps more matching history during pans. Subtracting camera positions before adding the relative position reduces precision loss at large coordinates. The projection stays fixed. Depth, frame, viewport, immersion and teleport checks remain in place. Independently moving objects have no per-object motion vectors, so some trails or shimmer can remain.

## Windows GPU test

The RTX 4070 Ti ran the Iris resolve on a synthetic plane with sloped edges and fine broken lines. Each sequence used 32 frames with 8 warm-up frames. Reference pixels averaged 64 samples. Lower RMS error is better.

| Pixels per frame | Coverage error v1.5.7 | Coverage error v1.5.8 | Frame-to-frame error change v1.5.7 | Frame-to-frame error change v1.5.8 |
|---|---|---|---|---|
| 0.35 | 0.10455 | 0.09640 | 0.06103 | 0.05996 |
| 3.60 | 0.09966 | 0.09058 | 0.15175 | 0.13193 |
| 12.25 | 0.09305 | 0.07249 | 0.13763 | 0.08965 |

For timing, the supplied snowy forest screenshot was tiled to 1920x1080 with uniform synthetic depth and shifted history. At 3.6 pixels per frame the median GPU time per resolve fell from 0.0985 to 0.0857 ms. Timing varies with clocks and scene. Minecraft frame rates and Apple drivers remain untested.

Run `python tools/benchmark_aa.py path/to/Jasper-Shaders-v1.5.7-Iris.zip` from the master with NumPy, glfw, PyOpenGL and a compatibility OpenGL driver. An optional second argument accepts a screenshot with Pillow. The default timing input is synthetic.

## In-game comparison

Use the same world, render distance, preset and field of view. Pan slowly across snowy treetops and strafe past a nearby trunk. Check for distant sparkle, trails behind the trunk, and texture softness when stopping. Try a held item and a water crossing. Lower History Strength one step if moving entities trail. Lower Edge Smoothing if fine textures look too soft.
