#version 150
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
out vec4 tint;
out vec2 p;
flat out int kind;
flat out float life;
void main(){
    gl_Position=ProjMat*ModelViewMat*vec4(Position,1.);
    p=UV0;
    tint=Color;
    kind=UV2.x;
    life=float(UV2.y)/16384.;
}
