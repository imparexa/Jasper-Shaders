// Independent cloud plane: no terrain far-plane clipping or terrain fog.
float cloudNoise(vec2 p) {
    vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
    return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),
               mix(hash12(i+vec2(0,1)),hash12(i+vec2(1,1)),f.x),f.y);
}
vec3 renderCartoonClouds(vec3 scene,vec2 uv,float depth) {
    vec3 ray=worldDirection(viewPosition(uv,1.0));
    if(abs(ray.y)<0.00001) return scene;
    float travel=(192.0-cameraPosition.y)/ray.y;
    if(travel<=0.0) return scene;
    float horizontal=length(ray.xz)*travel;
    if(horizontal>=4096.0) return scene;
    // Keep foreground terrain and entities in front, even above cloud height.
    if(depth<1.0 && travel>=length(viewPosition(uv,depth))) return scene;
    vec2 position=cameraPosition.xz+ray.xz*travel;
    position.x+=frameTimeCounter*1.8;
    // Quantised coordinates retain a Minecraft-style block cloud outline.
    vec2 p=floor(position/12.0)*12.0/180.0;
    float density=cloudNoise(p)*0.7+cloudNoise(p*2.03+17.0)*0.3;
    float coverage=smoothstep(0.47,0.55,density);
    coverage*=1.0-smoothstep(2800.0,4096.0,horizontal);
    vec3 cloudColor=mix(vec3(0.025,0.033,0.05),vec3(1.05,1.03,1.0),daylight());
    cloudColor*=mix(1.0,0.48,rainStrength);
    cloudColor=mix(cloudColor,atmosphere(ray),smoothstep(700.0,4096.0,horizontal)*0.65);
    return mix(scene,cloudColor,coverage*0.94);
}

#if SKY_STYLE == 1
float cloudNoise3(vec3 p) {
    vec3 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f);
    vec2 a=i.xz+vec2(37.0,113.0)*i.y;
    float low=mix(mix(hash12(a),hash12(a+vec2(1,0)),f.x),
                  mix(hash12(a+vec2(0,1)),hash12(a+vec2(1,1)),f.x),f.z);
    a+=vec2(37.0,113.0);
    float high=mix(mix(hash12(a),hash12(a+vec2(1,0)),f.x),
                   mix(hash12(a+vec2(0,1)),hash12(a+vec2(1,1)),f.x),f.z);
    return mix(low,high,f.y);
}
float realisticCloudDensity(vec3 world) {
    float h=(world.y-192.0)/88.0;
    if(h<=0.0 || h>=1.0) return 0.0;
    vec3 p=(world+vec3(frameTimeCounter*1.8,0.0,frameTimeCounter*0.45))/150.0;
    float shape=cloudNoise3(p)*0.60+cloudNoise3(p*2.03+17.0)*0.28
               +cloudNoise3(p*4.11+41.0)*0.12;
    float envelope=smoothstep(0.0,0.15,h)*(1.0-smoothstep(0.55,1.0,h));
    float coverage=mix(0.46,0.34,rainStrength);
    return smoothstep(coverage,coverage+0.20,shape)*envelope;
}
vec3 renderRealisticClouds(vec3 scene,vec2 uv,float depth) {
    vec3 ray=worldDirection(viewPosition(uv,1.0));
    float start=0.0,finish=6000.0;
    if(abs(ray.y)<0.00001) {
        if(cameraPosition.y<=192.0 || cameraPosition.y>=280.0) return scene;
    } else {
        float a=(192.0-cameraPosition.y)/ray.y;
        float b=(280.0-cameraPosition.y)/ray.y;
        start=max(0.0,min(a,b)); finish=min(finish,max(a,b));
    }
    if(depth<1.0) finish=min(finish,length(viewPosition(uv,depth)));
    if(finish<=start) return scene;
    // Long grazing rays previously spread 32 samples across up to 6000 blocks.
    // Concentrate samples near the eye and increase integration resolution.
    const int marchSteps=CLOUD_STEPS*4;
    float span=finish-start;
    // Fixed per-pixel stratification breaks coherent horizontal slice bands.
    // No frame counter: the pattern does not flicker while standing still.
    float sampleOffset=mix(0.2,0.8,hash12(gl_FragCoord.xy));
    vec3 sunlight=worldDirection(shadowLightPosition);
    float day=daylight();
    float silver=pow(sat(dot(ray,sunlight)),10.0);
    vec3 ambient=mix(vec3(0.009,0.015,0.028),vec3(0.23,0.30,0.40),day);
    vec3 direct=directColor()*mix(0.38,0.17,rainStrength);
    vec3 accumulated=vec3(0.0); float transmission=1.0;
    for(int i=0;i<marchSteps;i++) {
        float u0=float(i)/float(marchSteps);
        float u1=float(i+1)/float(marchSteps);
        float segmentStart=start+span*u0*u0;
        float segmentEnd=start+span*u1*u1;
        float stepLength=segmentEnd-segmentStart;
        float t=mix(segmentStart,segmentEnd,sampleOffset);
        vec3 position=cameraPosition+ray*t;
        float density=realisticCloudDensity(position);
        density*=1.0-smoothstep(4200.0,6000.0,t);
        if(density>0.001) {
            float shade=realisticCloudDensity(position+sunlight*24.0)*24.0
                       +realisticCloudDensity(position+sunlight*64.0)*40.0;
            float sunVisibility=exp(-shade*0.055);
            float height=sat((position.y-192.0)/88.0);
            vec3 light=ambient*mix(0.65,1.2,height)+direct*sunVisibility*(0.8+silver*1.5);
            light=mix(light,atmosphere(ray),smoothstep(1200.0,6000.0,t)*0.75);
            float alpha=1.0-exp(-density*stepLength*0.045);
            accumulated+=transmission*alpha*light;
            transmission*=1.0-alpha;
            if(transmission<0.003) break;
        }
    }
    return scene*transmission+accumulated;
}
#endif
vec3 renderDistantClouds(vec3 scene,vec2 uv,float depth) {
#if SKY_STYLE == 1
    return renderRealisticClouds(scene,uv,depth);
#else
    return renderCartoonClouds(scene,uv,depth);
#endif
}
