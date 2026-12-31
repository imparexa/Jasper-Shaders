// Native OptiFine 1.17+ line input. Do not use legacy gl_Vertex/ftransform:
// duplicated endpoints must be expanded into a screen-space ribbon explicitly.
#include "/lib/common.glsl"
in vec3 vaPosition;
in vec3 vaNormal;
in vec4 vaColor;
uniform mat4 modelViewMatrix;
uniform mat4 projectionMatrix;
uniform vec4 colorModulator;
out vec3 lineViewPos;
out vec4 lineTint;
void main() {
    vec4 view=modelViewMatrix*vec4(vaPosition,1.0);
    lineViewPos=view.xyz;
    lineTint=vaColor*colorModulator;
    // Vanilla's small view-space shrink keeps coplanar selection edges visible.
    const float shrink=1.0-1.0/256.0;
    vec4 clip=projectionMatrix*vec4(view.xyz*shrink,view.w);
    vec4 tangent=projectionMatrix*vec4(mat3(modelViewMatrix)*vaNormal*shrink,0.0);
    vec2 viewport=max(vec2(viewWidth,viewHeight),vec2(1.0));
    // Homogeneous projected tangent avoids dividing by a second endpoint's w.
    vec2 direction=(tangent.xy*clip.w-clip.xy*tangent.w)*viewport;
    float magnitude=length(direction);
    direction=magnitude>1e-8?direction/magnitude:vec2(1.0,0.0);
    vec2 offset=vec2(-direction.y,direction.x)*2.0/viewport;
    if(offset.x<0.0) offset=-offset;
    float side=(gl_VertexID%2)==0?1.0:-1.0;
    clip.xy+=side*offset*clip.w;
    clip.xy+=2.0*taaShift()*clip.w;
    gl_Position=clip;
}
