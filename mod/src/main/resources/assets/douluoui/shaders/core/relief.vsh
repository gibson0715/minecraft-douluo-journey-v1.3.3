#version 150
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
in vec3 Normal;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
out vec3 vPosition;
out vec3 normalV;
out vec2 st;
out vec4 tint;
flat out int materialId;
flat out float seed;
flat out float nearEye;
void main(){
    vec4 eye=ModelViewMat*vec4(Position,1.);
    gl_Position=ProjMat*eye;
    vPosition=eye.xyz;
    normalV=mat3(ModelViewMat)*Normal;
    st=UV0;
    tint=Color;
    materialId=UV2.x;
    seed=mod(float(UV2.y & 2047)*.07131,6.2831853);
    nearEye=float(UV2.y >> 11)/15.;
}
