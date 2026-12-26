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
    vec2 q=vec2(cos(mod(a+.5236,1.0472)-.5236),sin(mod(a+.5236,1.0472)-.5236))*r;
    hot=H(.007,.025,q.y);
    float pair=min(abs(q.x-abs(q.y)*.94-.307),abs(q.x-abs(q.y)*.94-.539));
    strength=.72*hot+.81*H(.009,.027,pair)*H(.11,.17,q.y)+G(r,13.)+.18*G(q.y,53.);
    strength*=1.-smoothstep(.87,1.,r);
    if(strength<.0025)discard;
    vec3 c=mix(tint.rgb,vec3(1.),clamp(hot*.8,0.,.85));
    fragColor=vec4(c,tint.a*min(strength,1.));
}
