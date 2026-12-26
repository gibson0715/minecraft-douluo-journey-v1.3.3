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
    float stem=1.-abs(p.x);
    hot=G(p.y/(.08+stem),900.);
    strength=hot+.68*G(p.y,42.)*stem+.46*G(r,25.)+.76*G(p.x,2990.)*G(p.y,16.);
    strength*=1.-smoothstep(.87,1.,r);
    if(strength<.0025)discard;
    vec3 c=mix(tint.rgb,vec3(1.),clamp(hot*.8,0.,.85));
    fragColor=vec4(c,tint.a*min(strength,1.));
}
