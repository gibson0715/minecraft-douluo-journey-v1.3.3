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
    float needle=sin(11.*a+23.*r)*sin(5.*a-7.*r);
    float edge=.786+.039*needle+.015*sin(23.*a);
    hot=G(r-edge,4610.);
    strength=hot*.89+.33*G(r-edge,250.)+.36*G(r-edge*.86,1900.)*smoothstep(-.4,.2,needle);
    strength*=1.-smoothstep(.87,1.,r);
    if(strength<.0025)discard;
    vec3 c=mix(tint.rgb,vec3(1.),clamp(hot*.8,0.,.85));
    fragColor=vec4(c,tint.a*min(strength,1.));
}
