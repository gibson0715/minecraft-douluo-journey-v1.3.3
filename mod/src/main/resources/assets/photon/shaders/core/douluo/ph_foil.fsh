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
    float w=pow(max(0.,1.-abs(p.x)),.62);
    float y=(p.y-.46*p.x*p.x+.18)/max(.021,w);
    float fine=.5+.5*cos(100.*y+5.*p.x+sin(11.*p.x));
    hot=G(y+.078,2070.);strength=hot+.57*G(y,55.)+.14*G(y,.39)*fine;
    strength*=1.-smoothstep(.87,1.,r);
    if(strength<.0025)discard;
    vec3 c=mix(tint.rgb,vec3(1.),clamp(hot*.8,0.,.85));
    fragColor=vec4(c,tint.a*min(strength,1.));
}
