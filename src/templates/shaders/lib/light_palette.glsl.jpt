#ifndef JASPER_LIGHT_PALETTE
#define JASPER_LIGHT_PALETTE
@@JASPER CASE iris
// Fixed mineral palette: atlas centres often land on stone, not the mineral.
vec3 oreLightColor(int id) {
    if(id==12301) return vec3(1.0,0.62,0.38); // iron: warm tan
    if(id==12302) return vec3(1.0,0.32,0.10); // copper: orange
    if(id==12303) return vec3(1.0,0.72,0.08); // gold, including Nether gold
    if(id==12304) return vec3(0.035,0.13,1.0); // lapis
    if(id==12305) return vec3(0.06,0.85,1.0); // diamond
    if(id==12306) return vec3(0.025,1.0,0.12); // emerald
    if(id==12307 || id==12020) return vec3(1.0,0.025,0.008); // redstone, both states
    if(id==12308) return vec3(1.0,0.90,0.78); // quartz: warm white
    return vec3(0.0); // coal and all non-ore materials
}
@@JASPER CASE optifine,macos
@@JASPER END
vec3 sourceColor(int id) {
    // Activated ore casts a subtle red accent; redstone torches keep their strength.
    if(id==12020) return vec3(1.0,0.025,0.008)*0.20;
    // Shared hue, gently lower torch intensity. Values are linear radiance.
    if(id==12018) return vec3(0.50,1.0,0.72)*0.62;
    if(id==12019) return vec3(0.50,1.0,0.72)*0.50;
    if(id==12000) return vec3(1.0,0.48,0.12);
    if(id==12001) return vec3(0.08,0.70,1.0);
    if(id==12002) return vec3(1.0,0.025,0.008);
    if(id==12003) return vec3(1.0,0.66,0.27);
    if(id==12004) return vec3(0.53,0.90,1.0);
    if(id==12005) return vec3(1.0,0.26,0.035);
    if(id==12006) return vec3(0.83,0.74,1.0);
    if(id==12007) return vec3(1.0,0.80,0.29);
    if(id==12008) return vec3(0.48,1.0,0.40);
    if(id==12009) return vec3(1.0,0.38,0.80);
    if(id==12010) return vec3(0.53,0.12,1.0);
    if(id==12011) return vec3(0.66,1.0,0.48);
    if(id==12012) return vec3(0.40,1.0,0.67);
@@JASPER CASE iris
    if(id==12021) return vec3(0.10,0.57,0.80);
@@JASPER CASE macos
@@JASPER END
    if(id==12013) return vec3(0.10,0.57,0.80);
    if(id==12016) return vec3(1.0,0.55,0.10);
    if(id==12017) return vec3(0.30,1.0,0.80);
    if(id==12015) return vec3(1.0,0.62,0.24);
    return vec3(1.0,0.64,0.30);
}
vec3 glassColor(int index) {
    const vec3 colors[16]=vec3[16](
        vec3(0.94),vec3(1.0,0.35,0.045),vec3(0.85,0.10,0.75),vec3(0.22,0.65,1.0),
        vec3(1.0,0.85,0.06),vec3(0.40,1.0,0.06),vec3(1.0,0.35,0.57),vec3(0.25),
        vec3(0.58),vec3(0.03,0.63,0.67),vec3(0.40,0.06,0.80),vec3(0.055,0.13,0.95),
        vec3(0.40,0.19,0.07),vec3(0.14,0.48,0.035),vec3(0.95,0.035,0.025),vec3(0.055));
    return mix(vec3(0.93),colors[clamp(index,0,15)],GLASS_COLOR_STRENGTH);
}
bool isColoredGlass(int id) { return id>=12100 && id<12116; }
#endif
