#version 150
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
out vec4 tint;
out vec2 p;
flat out ivec4 tattoo; // spirit, slot, floor, combat geometry
flat out int simple;
flat out int basic;
flat out float life;
flat out float seed;
void main(){
    gl_Position=ProjMat*ModelViewMat*vec4(Position,1.);
    p=UV0;
    tint=Color;
    int id=UV2.x&255;
    basic=(id>=160 && id<224)?1:0;
    int index=id<160?id:id<224?id-160:id-224;
    int n=basic==1?4:10;
    int spirit=id<224?index/n+1:0;
    int slot=id<224?index%n+1:index;
    tattoo=ivec4(spirit,slot,(UV2.x>>8)&7,UV2.y>>11);
    simple=(UV2.x>>11)&1;
    life=float(UV2.y&2047)/2047.;
    seed=float((UV2.x>>12)&7)*.8975979;
}
