#ifndef JASPER_ORE_GLOW_GLSL
#define JASPER_ORE_GLOW_GLSL
// Reuse the existing atlas sample: no extra fetches, passes, or temporal noise.
// Smooth colour masks target vanilla mineral flecks, excluding neutral stone.
vec3 oreGlow(vec3 c,int id) {
    float mask=0.0;
    vec3 glow=linearColor(c);
    if(id==12300) {
        // Coal has no chroma. Keep its dark flecks a very faint neutral grey.
        mask=1.0-smoothstep(0.10,0.23,max(c.r,max(c.g,c.b)));
        glow=vec3(0.045);
    } else if(id==12301) {
        mask=smoothstep(0.025,0.12,c.r-c.b)*smoothstep(0.20,0.50,c.g);
    } else if(id==12302) {
        float copper=smoothstep(0.04,0.18,c.r-max(c.g,c.b));
        float green=smoothstep(0.035,0.15,c.g-c.r);
        mask=max(copper,green);
    } else if(id==12303) {
        mask=smoothstep(0.07,0.25,min(c.r,c.g)-c.b)*smoothstep(0.30,0.65,c.g);
    } else if(id==12304) {
        mask=smoothstep(0.04,0.20,c.b-max(c.r,c.g));
    } else if(id==12305) {
        mask=smoothstep(0.04,0.20,min(c.g,c.b)-c.r);
    } else if(id==12306) {
        mask=smoothstep(0.04,0.20,c.g-max(c.r,c.b));
    } else if(id==12307 || id==12020) {
        mask=smoothstep(0.04,0.20,c.r-max(c.g,c.b));
    } else if(id==12308) {
        // Quartz is bright and nearly neutral; netherrack is red and dark.
        mask=smoothstep(0.35,0.65,min(c.r,min(c.g,c.b)));
    }
    return glow*mask;
}
#endif
