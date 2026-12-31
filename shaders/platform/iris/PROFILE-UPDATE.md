# Updated quality profiles

Default/reset settings now match High, including an 8-chunk colored-light radius.
Each preset explicitly sets colored lighting on/off, so switching from Low back
to Medium/High/Ultra/Extreme reliably enables it again. Low disables voxel GI too.
All presets keep TAA enabled. Distances are radii; loaded terrain still limits
which light sources are available. Existing distance enforcement remains active.

| Setting | Low | Medium | High | Ultra | Extreme |
|---|---|---|---|---|---|
| Colored lighting | Off | 4 chunks | 8 chunks | 16 chunks | 32 chunks |
| Voxel GI | Off | On | On | On | On |
| Shadow radius | 2 chunks | 4 chunks | 8 chunks | 16 chunks | 32 chunks |
| Shadow resolution | 512 | 1024 | 2048 | 4096 | 4096 |
| Shadow samples | 1 | 4 | 12 | 20 | 20 |
| Cloud steps | 16 | 24 | 32 | 48 (Ultra) | 48 (Ultra) |
| Cloud self-shadow quality | 0 | 1 | 1 | 2 | 2 |
| Cloud range (blocks) | 2000 | 3000 | 4000 | 6000 | 6000 |
| Water reflections | Sky only | 32 steps | 64 steps | 96 steps | 96 steps |
| Wave quality | 1 | 1 | 2 | 3 | 3 |
| Lighting propagation steps/frame | 2 (inactive) | 2 | 4 | 6 | 6 |

Extreme maximizes rendering-quality controls, with the exact requested shadow,
cloud and water settings. Exposure, color saturation, fog density, wave amplitude
and other artistic controls retain their existing values: their highest numeric
values do not represent higher rendering quality. Depth of field and motion blur
remain off in every profile for a clear gameplay view.

Ultra already used the highest cloud, shadow-filter and water quality available
in this pack. Extreme retains those maxima and extends both lighting/shadow
radii to 32 chunks. Larger radii cost more and distant lighting remains coarser.

Only preset definitions, High defaults, labels and documentation were changed.
Rendering algorithms are unchanged from the uploaded ZIP. Compilation is checked
with the bundled validator; gameplay FPS and in-game appearance are not tested.
