// Local ground haze: no depth lookups, scene colour samples or reprojection.
// Evaluated only on terrain geometry, never on mobs, hands or sky.
float groundMistNoise(vec2 p) {
    vec2 cell=floor(p), f=fract(p);
    f=f*f*(3.0-2.0*f);
    return mix(mix(hash12(cell),hash12(cell+vec2(1,0)),f.x),
               mix(hash12(cell+vec2(0,1)),hash12(cell+vec2(1,1)),f.x),f.y);
}
vec3 groundSurfaceMist(vec3 color,vec3 viewPos,vec3 normal,float localSky,float emission) {
    if(isEyeInWater!=0) return color;
    float amount=nightAmount()*NIGHT_FOG_STRENGTH
        *smoothstep(0.08,0.65,localSky);
    // Vertical crossed plant quads and walls cannot become mist emitters.
    vec3 worldN=worldDirection(normal);
    amount*=smoothstep(0.55,0.95,worldN.y)*(1.0-sat(emission));
    if(amount<=0.0) return color;
    vec3 relative=(gbufferModelViewInverse*vec4(viewPos,1.0)).xyz;
    vec3 worldPos=relative+cameraPosition;
    float distanceToEye=length(viewPos);
    vec3 toEye=worldDirection(-viewPos);
    // Analytic optical depth of a shallow layer rooted at THIS surface.
    // This is surface haze, not reconstructed free-air volumetric geometry.
    float travel=min(distanceToEye,GROUND_MIST_DEPTH/max(toEye.y,0.12));
    float patch=smoothstep(0.22,0.72,groundMistNoise(worldPos.xz/40.0));
    float nearFade=smoothstep(1.5,7.0,distanceToEye);
    float opacity=0.18*(1.0-exp(-travel*0.10*amount))*patch*nearFade;
    return mix(color,vec3(0.040,0.048,0.060),opacity);
}
