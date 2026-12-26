#version 150
in vec3 Position;
in vec4 Color;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;

out vec4 dye;
out vec3 eye;

void main(){
    vec4 p = ModelViewMat * vec4(Position,1.0);
    eye = p.xyz;
    dye = Color;
    gl_Position = ProjMat * p;
}
