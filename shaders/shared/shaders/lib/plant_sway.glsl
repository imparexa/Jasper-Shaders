// The same world-space field drives terrain and shadow vertices. Do not
// displace the block centers used by the lighting volume.
bool windMaterial(int id) {
    return id==12016 || (id>=12202 && id<=12223);
}

vec3 plantSway(int id, vec3 rel, bool tip) {
    float distance2=dot(rel,rel);
    if(distance2>=6400.0) return vec3(0.0);
    float h=tip?1.0:0.0;
    float bend=0.042*h; // Rooted flowers, crops and short grass.
    bool aquatic=id>=12207 && id<=12210;
    if(id==12203) bend=0.017; // Leaves share offsets across adjacent cubes.
    if(id==12205 || id==12208 || id==12212) bend=0.026*h;
    if(id==12206 || id==12209 || id==12213) bend=0.026+0.042*h;
    // Continuous stems have no reliable end marker. Both sides of every
    // joint sample the same field regardless of UV orientation.
    if(id==12210) bend=0.039;
    if(id==12211) bend=0.009;
    if(id==12214) bend=0.028*(1.0-h);
    if(id==12215 || id==12219 || id==12016) bend=0.024;
    if(id==12218) bend=0.016;
    if(id==12220) bend=0.018*h;
    float y=rel.y+fract(cameraPosition.y);
    float aboveBase=fract(y+0.001)-0.001;
    if(id==12216) bend=0.010*smoothstep(0.0,0.15,aboveBase);
    if(id==12217) bend=0.018*smoothstep(0.1,0.9,fract(y-0.01));
    if(id==12221) bend=0.013*smoothstep(0.40,0.85,fract(y-0.01));
    if(id==12222) bend=0.012*(1.0-smoothstep(0.5,0.99,fract(y-0.01)));
    if(id==12223) bend=0.010;
    if(bend<=0.0) return vec3(0.0);

    // Integer cycles per 1000 blocks and per timer period avoid phase jumps.
    vec3 world=(mod(cameraPosition,1000.0)+rel)*0.0062831853;
    float t=frameTimeCounter*0.00174532925;
    vec2 wave;
    if(aquatic || id==12223) {
        wave=vec2(sin(dot(world,vec3(57,86,32))+t*456.0),
                  sin(dot(world,vec3(-38,51,60))+t*291.0)*0.45);
        bend*=0.72;
    } else {
        float gust=sin(dot(world,vec3(39,12,23))+t*634.0);
        float ripple=sin(dot(world,vec3(107,73,-83))+t*1151.0);
        wave=vec2(0.72*gust+0.28*ripple,0.36*gust-0.32*ripple);
    }
    return vec3(wave.x,0.0,wave.y)*bend*(1.0-smoothstep(1024.0,6400.0,distance2));
}
