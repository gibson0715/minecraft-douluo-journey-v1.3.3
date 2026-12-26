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
    float flow=.64+.36*sin(6.*p.y+9.*p.x);
    float air=.18*sin(5.4*p.y)*(1.-smoothstep(-.78,.31,p.y));
    float d=length(vec2((p.x+air)*(2.1-.77*p.y),p.y-.09));
    hot=G(d,18.);
    strength=G(d,2.)*flow+.74*hot+.57*G(d-.58,117.)*flow*(1.-abs(p.y));
    strength*=1.-smoothstep(.87,1.,r);
    if(strength<.0025)discard;
    vec3 c=mix(tint.rgb,vec3(1.),clamp(hot*.8,0.,.85));
    fragColor=vec4(c,tint.a*min(strength,1.));
}
