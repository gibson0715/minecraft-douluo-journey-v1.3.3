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
    vec2 q=vec2(abs(p.x),p.y);
    float line=q.x*1.73+.61*q.y*q.y-.53+.164*p.y;
    hot=H(.013,.039,line)+.41*H(.003,.017,q.x);
    strength=hot+.43*G(line,7.)+.34*H(.05,.6,line)*(1.-smoothstep(.0,.06,line));
    strength*=1.-smoothstep(.87,1.,r);
    if(strength<.0025)discard;
    vec3 c=mix(tint.rgb,vec3(1.),clamp(hot*.8,0.,.85));
    fragColor=vec4(c,tint.a*min(strength,1.));
}
