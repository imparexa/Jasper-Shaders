#ifndef JASPER_END_CELESTIAL
#define JASPER_END_CELESTIAL
#include "/lib/common.glsl"
// Sky-only artwork in world-direction space. No camera translation/parallax,
// shadow-map dependencies, history buffers, or light-volume injection.
vec3 endCelestial(vec3 sky,vec3 d) {
    d=safeNormalize(d);

    const vec3 center=vec3(2.4,2.7,-5.0);
    const float radius=1.0;
    vec3 axis=safeNormalize(center);
    vec3 right=safeNormalize(cross(axis,vec3(0.0,1.0,0.0)));
    vec3 up=cross(right,axis);
    float alignment=dot(d,axis);
    vec2 angular=vec2(dot(d,right),dot(d,up));
    float distanceFromPlanet=length(angular);
    if(alignment>0.0) {
        // A restrained atmospheric halo; shafts are integrated in world space.
        float halo=exp(-distanceFromPlanet*distanceFromPlanet*17.0);
        sky+=vec3(0.25,0.075,0.48)*halo*0.035;
    }
    float b=dot(d,center);
    float disc=b*b-dot(center,center)+radius*radius;
    float sphereT=1e5;
    if(disc>0.0 && b>0.0) {
        sphereT=b-sqrt(disc);
        vec3 n=(d*sphereT-center)/radius;
        vec3 light=safeNormalize(vec3(-0.65,0.65,0.5));
        float latitude=dot(n,safeNormalize(vec3(0.15,0.55,0.82)));
        float swirl=sin(n.x*12.0+n.z*9.0)*0.025
                   +sin(n.x*27.0-n.z*13.0)*0.009;
        float bands=0.5+0.25*sin((latitude+swirl)*19.0)+0.15*sin((latitude+swirl)*43.0);
        float fine=0.5+0.5*sin((latitude+swirl*0.35)*170.0);
        vec3 gas=mix(vec3(0.12,0.045,0.24),vec3(0.47,0.23,0.64),bands*0.55+fine*0.025);
        float diffuse=max(dot(n,light),0.0);
        vec3 planet=gas*(0.12+1.15*diffuse);
        float rim=pow(1.0-max(dot(n,-d),0.0),3.0);
        planet+=vec3(0.21,0.09,0.45)*rim*(0.15+0.6*diffuse);
        float edge=smoothstep(0.0,0.009,disc);
        sky=mix(sky,planet,edge);
    }
    // Ray/plane intersection gives correctly overlapping near and far rings.
    vec3 ringNormal=safeNormalize(vec3(0.15,0.55,0.82));
    float denom=dot(d,ringNormal);
    if(abs(denom)>0.0001) {
        float ringT=dot(center,ringNormal)/denom;
        if(ringT>0.0 && ringT<sphereT) {
            vec3 r=d*ringT-center;
            float radiusR=length(r);
            float mask=smoothstep(1.20,1.24,radiusR)*(1.0-smoothstep(2.02,2.08,radiusR));
            // Analytically attenuate subpixel radial bands (no shimmering rings).
            float footprint=ringT*2.5/(max(viewHeight,1.0)*max(abs(denom),0.05));
            float detail=exp(-pow(footprint*65.0,2.0));
            float bands=0.5+0.25*sin(radiusR*28.0)+0.12*sin(radiusR*90.0)*detail;
            float gap=1.0-0.90*exp(-pow((radiusR-1.65)*65.0,2.0));
            float opacity=mask*gap*(0.44+0.30*bands);
            vec3 ring=mix(vec3(0.17,0.07,0.30),vec3(0.58,0.33,0.72),bands);
            // Soft planetary shadow on the ring, along the illumination ray.
            vec3 light=safeNormalize(vec3(-0.65,0.65,0.5));
            float along=dot(r,light);
            float separation=length(r-light*along);
            float shade=mix(1.0,0.20,(1.0-smoothstep(0.85,1.05,separation))*step(along,0.0));
            sky=mix(sky,ring*shade,opacity);
        }
    }
    return sky;
}
#endif
