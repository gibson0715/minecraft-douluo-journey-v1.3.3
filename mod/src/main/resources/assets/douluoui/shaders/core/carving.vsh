#version 150
in vec3 Position;
in vec4 Color;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
out vec3 local;
out vec3 ray;
out vec4 stone;
void main(){
    vec4 eye=ModelViewMat*vec4(Position,1.);
    gl_Position=ProjMat*eye;
    ray=-eye.xyz * mat3(ModelViewMat);
    local=Position;
    stone=Color;
}
