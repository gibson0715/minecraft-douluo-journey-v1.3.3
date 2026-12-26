#version 150
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
out vec2 glyph;
flat out int tone;
flat out vec3 spec;
flat out vec2 scroll;
void main(){
    gl_Position=ProjMat*ModelViewMat*vec4(Position,1.);
    glyph=UV0;
    tone=int(round(Color.r*255.));
    spec=Color.gba;
    scroll=vec2(UV2)/4096.;
}
