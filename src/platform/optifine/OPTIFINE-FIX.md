# OptiFine compatibility patch for Jasper-shaders v1.4

This patch addresses a likely cause of missing clouds: comma-separated uniform
lists hide depthtex1/depthtex2 from a line-oriented loader resource scan. Both
cloud styles use depthtex1 for occlusion; an unavailable/zero depth texture
makes both styles return the background without clouds.

For non-Iris loaders, declare each uniform separately. Iris keeps the exact
original declarations through IS_IRIS conditionals. No rendering algorithms,
cloud settings, profiles, texture formats, or output attachments were changed.
The same declaration correction also covers water depth, TAA history/depth,
bloom inputs, and other grouped uniforms. These are compatibility corrections,
not separately confirmed in-game bugs.

OptiFine documents depth-buffer allocation as driven by depthtexN declarations:
https://github.com/sp614x/optifine/blob/master/OptiFineDoc/doc/shaders.txt

Validation performed for this patch:
- 936 program links / 1,872 shader stage compilations on Mesa OpenGL.
- All 144 Iris-preprocessed stages equal the uploaded original.
- Both cloud styles visible in synthetic GL rendering; foreground depth still
  blocks clouds; Iris/non-Iris branches produce identical pixels.
- Existing cloud-style checks passed at 16, 32, and 48 steps, including night,
  camera altitude, terrain occlusion and render-distance independence.
- A line-scanner regression detects depthtex1/depthtex2 with the patch and
  demonstrates the original comma-list detection gap.

These tests do not run OptiFine's actual loader or Minecraft. The screenshot
alone cannot prove the runtime root cause. This is a targeted compatibility
patch requiring confirmation in OptiFine 1.21.1.

Installation: put the ZIP directly in .minecraft/shaderpacks and select it.
Test Realistic and Cartoony sky styles in the Overworld. Check that clouds stay
behind terrain, water looks correct, and switching dimensions still works.
If clouds remain absent, provide the exact OptiFine build and latest.log after
loading this pack so the runtime issue can be traced further.

Re-run compatibility regression with the original ZIP available:
python tools/test_optifine.py /path/to/original/Jasper-shaders-v1.4.zip

Other pre-existing reports in this archive describe earlier synthetic tests;
only the checks listed above were rerun for this patch.
