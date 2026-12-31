// Depth-aware reconstruction; never interpolate scene colour or geometry.
uniform sampler2D colortex3;
vec2 volumeSampleUV(ivec2 p,ivec2 size) {
    vec2 fullSize=vec2(viewWidth,viewHeight);
    return (floor((vec2(p)+0.5)/vec2(size)*fullSize)+0.5)/fullSize;
}
vec4 resolveVolume(sampler2D depths,vec2 uv,float depth,out float total) {
    ivec2 size=textureSize(colortex3,0);
    vec2 grid=uv*vec2(size)-0.5;
    ivec2 base=ivec2(floor(grid));
    vec2 f=fract(grid);
    float z=-viewPosition(uv,depth).z;
    vec4 sum=vec4(0.0);total=0.0;
    for(int i=0;i<4;i++) {
        ivec2 offset=ivec2(i&1,i>>1);
        ivec2 p=clamp(base+offset,ivec2(0),size-1);
        vec2 sampleUV=volumeSampleUV(p,size);
        float sd=texelFetch(depths,ivec2(sampleUV*vec2(viewWidth,viewHeight)),0).r;
        bool sameSky=(depth>=1.0)==(sd>=1.0);
        float dz=abs(-viewPosition(sampleUV,sd).z-z);
        float tolerance=max(0.08,abs(z)*0.015);
        float weight=(offset.x==0?1.0-f.x:f.x)*(offset.y==0?1.0-f.y:f.y);
        weight*=sameSky?1.0:0.0;
        if(depth<1.0) weight*=1.0-smoothstep(tolerance,tolerance*2.0,dz);
        sum+=texelFetch(colortex3,p,0)*weight;total+=weight;
    }
    return sum/max(total,0.000001);
}
