#version 300 es
precision highp float;
precision highp int;
out vec2 glyph;
flat out int tone;
flat out vec3 spec;
flat out vec2 scroll;
uniform vec3 eye,front,rightward,upward,hub;
uniform vec4 sizeTurn;
uniform vec4 state;
uniform int mode;uniform float invtan;uniform vec3 ringU,ringV;
void main(){
 int quad=gl_VertexID/6, vert=gl_VertexID-6*quad;
 bool next=vert==2||vert==4||vert==5;
 bool outer=vert==1||vert==2||vert==4;
 float unit=(float(quad)+(next?1.:0.))/144.;
 float u=unit*8.,w=outer?2.82+3.58+state.y*.88:-2.62;
 float a=sizeTurn.w+unit*6.2831853072;
 vec3 r=hub+(ringU*cos(a)+ringV*sin(a))*(sizeTurn.x+w*sizeTurn.y)-eye;
 if(mode==13){
   w=outer?1.:-1.;
   r=hub+(ringU*cos(a)+ringV*sin(a))*sizeTurn.x+cross(ringV,ringU)*w*sizeTurn.y*.76-eye;
 }
 float z=dot(r,front);
 gl_Position=vec4(dot(r,rightward)*invtan*.5625,dot(r,upward)*invtan,z*1.0015-.08006,z);
 glyph=vec2(u,w);
 tone=int(round(sizeTurn.z));
 spec=vec3(state.y,1.,state.x);
 scroll=state.zw;
}
