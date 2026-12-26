#version 150
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
out vec4 tint;
out vec2 uv;
void main() {
    gl_Position=ProjMat*ModelViewMat*vec4(Position,1.);
    uv=UV0*2.-1.;
    tint=vec4(Color.rgb*(.994+.006*clamp(float(UV2.x)*.00417,0.,1.)),Color.a);
}
