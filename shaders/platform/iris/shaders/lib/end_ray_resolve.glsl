// Joint bilateral reconstruction: never spread bright air across terrain,
// the player's hand, or a water silhouette from a neighbouring half-size pixel.
uniform sampler2D colortex7;
vec3 endResolveShafts(vec2 uv,float depth) {
    if(END_SHAFT_STRENGTH<=0.0 || isEyeInWater!=0) return vec3(0.0);
    float distance=depth>=0.999999?10000.0:length(viewPosition(uv,depth));
    vec2 size=vec2(textureSize(colortex7,0));
    vec2 pixel=uv*size-0.5;
    ivec2 base=ivec2(floor(pixel));
    vec2 f=fract(pixel);
    vec3 result=vec3(0.0);float total=0.0;
    for(int i=0;i<4;i++) {
        ivec2 corner=ivec2(i&1,i>>1);
        vec4 sampleRay=texelFetch(colortex7,clamp(base+corner,ivec2(0),ivec2(size)-1),0);
        vec2 weight=mix(vec2(1.0)-f,f,vec2(corner));
        float w=weight.x*weight.y*exp(-abs(sampleRay.a-distance)/max(0.5,distance*0.025));
        result+=sampleRay.rgb*w;total+=w;
    }
    return total>0.001?result/total:vec3(0.0);
}
