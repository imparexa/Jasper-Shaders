#include "/lib/common.glsl"
out vec4 tint;
out vec2 texcoord;
void main() {
    gl_Position=ftransform();
    gl_Position.xy+=2.0*taaShift()*gl_Position.w;
    tint=gl_Color;
    texcoord=(gl_TextureMatrix[0]*gl_MultiTexCoord0).xy;
}
