#ifndef JASPER_END_VOLUMETRICS
#define JASPER_END_VOLUMETRICS
#include "/lib/common.glsl"
// A finite, world-space emitting medium. Camera movement changes the sampled
// positions; flying through the layer works without a hemisphere/skybox switch.
float endCurtainDensity(vec3 p,float sampleSpan) {
    float h=(p.y-136.0)/112.0;
    float height=smoothstep(0.0,0.12,h)*(1.0-smoothstep(0.45,1.0,h));
    vec2 q=p.xz*0.017;
    float t=frameTimeCounter*0.12;
    float fold=sin(q.x*0.8+t)*1.1+sin(q.x*1.9-t*0.72)*0.37;
    float bend=sin(h*3.4+q.x*0.7+t*0.4)*h*0.40;
    float sheet=sin(q.y+fold+bend+t*0.15);
    // Prefilter the thin sheet over the integration footprint at grazing angles.
    float widthSquared=0.033333+sampleSpan*sampleSpan*0.00012;
    float ribbon=exp(-sheet*sheet/widthSquared)*sqrt(0.033333/widthSquared);
    float filamentFilter=exp(-sampleSpan*sampleSpan*0.012);
    float filaments=0.66+filamentFilter*(0.20*sin(q.x*9.0+fold*2.0+t*1.4)
                         +0.14*sin(q.x*17.0-t*1.1));
    float patch=0.65+0.35*sin(q.x*0.47-q.y*0.3+t*0.2);
    return height*ribbon*filaments*patch;
}
vec3 endAuroraVolume(vec3 color,vec3 worldRay,float surfaceDistance) {
    if(END_AURORA_STRENGTH<=0.0) return color;
    vec3 origin=cameraPosition+gbufferModelViewInverse[3].xyz;
    float begin=0.0,finish=min(surfaceDistance,1100.0);
    if(abs(worldRay.y)<0.00001) {
        if(origin.y<136.0 || origin.y>248.0) return color;
    } else {
        float a=(136.0-origin.y)/worldRay.y;
        float b=(248.0-origin.y)/worldRay.y;
        begin=max(0.0,min(a,b));finish=min(finish,max(a,b));
    }
    if(finish<=begin) return color;
    float stepLength=(finish-begin)/float(END_VOLUME_STEPS);
    float transmission=1.0;
    vec3 radiance=vec3(0.0);
    for(int i=0;i<END_VOLUME_STEPS;i++) {
        float travel=begin+(float(i)+0.5)*stepLength;
        vec3 p=origin+worldRay*travel;
        float density=endCurtainDensity(p,stepLength*length(worldRay.xz))*END_AURORA_STRENGTH;
        density*=1.0-smoothstep(750.0,1100.0,travel);
        float opacity=1.0-exp(-density*stepLength*0.018);
        float h=sat((p.y-136.0)/112.0);
        vec3 emission=mix(vec3(0.38,0.055,0.80),vec3(0.26,0.10,0.54),h);
        radiance+=transmission*opacity*emission;
        transmission*=1.0-opacity;
        if(transmission<0.015) break;
    }
    return color*transmission+radiance;

}
@@JASPER CASE iris
// Actual depth-bounded scattering through world-space air, like sunRays.
// Terrain occlusion is cached once per frame, never traced per screen pixel.
#include "/lib/end_planet_shadow.glsl"
uniform sampler2D endPlanetDepthSampler;
float endCachedVisibility(vec3 p,int cascade) {
    vec2 uv=vec2(dot(p,endLightRight()),dot(p,endLightUp()))/112.0+0.5;
    vec2 texel=uv*128.0-0.5;
    ivec2 base=ivec2(floor(texel));
    vec2 f=fract(texel);
    float visible=0.0;
    for(int j=0;j<4;j++) {
        ivec2 corner=ivec2(j&1,j>>1);
        ivec2 tap=clamp(base+corner,ivec2(0),ivec2(127))+ivec2(0,cascade*128);
        float blocker=texelFetch(endPlanetDepthSampler,tap,0).r;
        vec2 weight=mix(vec2(1.0)-f,f,vec2(corner));
        // Compare each depth before blending; never interpolate blocker depths.
        visible+=step(blocker+0.05,dot(p,endLight))*weight.x*weight.y;
    }
    return visible;
}
float endAirVisibility(vec3 relative) {
    float result=0.0,remaining=1.0;
    for(int cascade=0;cascade<END_SHADOW_CASCADES;cascade++) {
        float scale=exp2(float(cascade));
        vec3 p=relative/scale+fract(cameraPosition/scale);
        float edge=32.0-max(abs(p.x),max(abs(p.y),abs(p.z)));
        float weight=remaining*smoothstep(2.0,8.0,edge);
        if(weight>0.001) result+=endCachedVisibility(p,cascade)*weight;
        remaining-=weight;
        if(remaining<0.001) break;
    }
    return result;
}
// Low-cost, non-periodic value noise for the transverse light field.
// Arithmetic hashing avoids a sine lattice and extra texture lookups.
float endShaftHash(vec2 p) {
    vec3 q=fract(vec3(p.x,p.y,p.x)*0.1031);
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float endShaftNoise(vec2 p) {
    vec2 cell=floor(p),f=fract(p);
    f=f*f*f*(f*(f*6.0-15.0)+10.0);
    return mix(mix(endShaftHash(cell),endShaftHash(cell+vec2(1,0)),f.x),
               mix(endShaftHash(cell+vec2(0,1)),endShaftHash(cell+vec2(1,1)),f.x),f.y);
}
float endShaftFocus(vec2 column) {
    // Slow continuous drift, with an independently moving second scale so
    // patches gently change shape instead of sliding as one rigid pattern.
    float t=frameTimeCounter;
    float fine=endShaftNoise((column+vec2(t*0.24,t*0.11))/12.0+vec2(31.7,17.3));
    vec2 rotated=mat2(0.8,-0.6,0.6,0.8)*column;
    float broad=endShaftNoise((rotated+vec2(-t*0.09,t*0.13))/27.0+vec2(17.2,9.4));
    float patch=smoothstep(0.52,0.82,fine*0.80+broad*0.20);
    return patch*patch;
}
vec3 endPlanetShafts(vec3 endpoint,float depth) {
    if(END_SHAFT_STRENGTH<=0.0 || isEyeInWater!=0) return vec3(0.0);
    vec3 ray=worldDirection(endpoint);
    vec3 origin=gbufferModelViewInverse[3].xyz;
    float range=min(88.0,24.0*exp2(float(END_SHADOW_CASCADES-1)));
    float rayLength=depth>=0.999999?range:min(length(endpoint),range);
    if(rayLength<0.1) return vec3(0.0);
    // Fewer samples than the Overworld, at one quarter of its pixel count.
    // Static stratification is handled by
    // the pack's existing TAA; there is no extra temporal history buffer.
    const int steps=24;
    float jitter=hash12(gl_FragCoord.xy+vec2(17.0,43.0));
    float sum=0.0;
    for(int i=0;i<steps;i++) {
        float a=float(i)/float(steps),b=float(i+1)/float(steps);
        float start=a*a*rayLength,finish=b*b*rayLength;
        float travel=mix(start,finish,jitter);
        vec3 relative=origin+ray*travel;
        vec3 world=relative+cameraPosition;
        // Thin irregular columns remain aligned with the planet and move
        // smoothly in world space, independently of the camera.
        vec2 column=vec2(dot(world,endLightRight()),dot(world,endLightUp()));
        float focus=endShaftFocus(column);
        // Exact zero focus contributes no radiance; retain all nonzero samples.
        if(focus==0.0) continue;
        float fade=1.0-smoothstep(range*0.65,range,travel);
        sum+=endAirVisibility(relative)*focus*fade*exp(-travel*0.009)*(finish-start);
    }
    float phase=0.45+0.55*pow(max(dot(ray,endLight),0.0),4.0);
    return vec3(0.48,0.30,0.74)*sum*0.0045*phase*END_SHAFT_STRENGTH;
}
@@JASPER CASE optifine,macos
@@JASPER END
#endif
