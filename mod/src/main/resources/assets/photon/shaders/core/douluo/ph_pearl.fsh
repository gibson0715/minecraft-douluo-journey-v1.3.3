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
    float z=sqrt(max(0.,1.-r*r));
    vec3 n=vec3(p,z);
    float s=dot(n,normalize(vec3(-.37,.52,.73)));
    float rim=G(r-.814,1840.)+.54*G(r-.81,125.);
    float shell=.5+.5*sin(23.*(z+.082*sin(4.*a+z*7.))+cos(a*3.+z*3.));
    float inner=G(r-.54-.065*sin(a*3.+8.*r),1650.);
    hot=pow(max(0.,s),87.)+.21*rim+.25*inner;
    strength=.078+.68*rim+.21*shell*shell+.41*inner+hot;
    strength*=1.-smoothstep(.87,1.,r);
    if(strength<.0025)discard;
    vec3 c=mix(tint.rgb,vec3(1.),clamp(hot*.8,0.,.85));
    fragColor=vec4(c,tint.a*min(strength,1.));
}
