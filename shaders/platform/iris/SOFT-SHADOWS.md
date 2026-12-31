# Wider soft shadows — revision 2

Replaces the first revision's narrow edge smoothing with a continuous triangular (tent) blur on every profile. Low and Medium use a six-texel footprint; High, Ultra and Extreme use an eight-texel footprint. Fractional-texel weights keep the blur continuous as the camera moves, without animated noise or separated shadow copies.

All shadow resolutions, distances, other visual effects, and conservative sun-ray/GI occlusion checks remain unchanged. Receiver-plane correction is applied separately to every depth comparison. Colored shadow transmission remains supported.

Performance: Low/Medium evaluate 36 comparison positions, and High/Ultra/Extreme evaluate 64. This costs more than revision 1 (4/4/12/20/20); no FPS parity is claimed. The broader filtering adds no render passes, shadow-map memory, or temporal buffers. Shadow filter quality selects the compact kernel at settings 1/4 and the wider kernel at 8/12/20.

Validation: all 1,800 program links and 3,600 shader compilations passed in Mesa OpenGL. Both kernel sizes passed a synthetic GPU shadow-edge sweep against an independent numeric tent-filter reference, with fully lit and occluded checks. The hill-shadow regression also passed. These checks do not replace Minecraft testing, and FPS has not been benchmarked. Other bundled historical reports are not new measurements of this revision.

Installation: put this ZIP directly in shaderpacks, select it, then select your preferred profile. Every profile enables the wider softness automatically.
