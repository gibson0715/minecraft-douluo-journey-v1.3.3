#version 150
in vec4 tint;
in vec2 uv;
out vec4 fragColor;
float G(float x,float k){return exp(-x*x*k);}
float H(float x,float y,float v){return 1.-smoothstep(x,y,abs(v));}
void main(){
    vec2 p=uv;
    float r=length(p);
    float a=atan(p.y,p.x);
    float strength=0.;
    float hot=0.;
    float bit=fract((a+3.141593)*3.819719);
    float line=H(.009,.022,r-.752)+.3*H(.003,.013,r-.69);
    float markers=H(.017,.044,bit-.5)*H(.027,.094,r-.724);
    hot=.46*line+.39*markers;
    strength=line+.45*G(r-.762,185.)+markers+G(r-.51,2200.)*smoothstep(.0,.61,cos(a*4.));
    strength*=1.-smoothstep(.87,1.,r);
    if(strength<.0025)discard;
    vec3 c=mix(tint.rgb,vec3(1.),clamp(hot*.8,0.,.85));
    fragColor=vec4(c,tint.a*min(strength,1.));
}
