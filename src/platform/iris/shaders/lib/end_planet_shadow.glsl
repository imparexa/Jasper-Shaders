#ifndef JASPER_END_PLANET_SHADOW
#define JASPER_END_PLANET_SHADOW
// Shared by the cache builder and the volume integrator. The light direction
// exactly matches the distant planet at (2.4, 2.7, -5.0).
const vec3 endLight=vec3(0.389332,0.437998,-0.811109);
vec3 endLightRight() { return normalize(cross(endLight,vec3(0.0,1.0,0.0))); }
vec3 endLightUp() { return cross(endLightRight(),endLight); }
#if LIGHT_CASCADES < 3
#define END_SHADOW_CASCADES LIGHT_CASCADES
#else
#define END_SHADOW_CASCADES 3
#endif
#endif
