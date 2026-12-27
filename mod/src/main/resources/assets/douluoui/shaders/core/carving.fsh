#version 150
uniform vec4 Carve;
in vec3 local;
in vec3 ray;
in vec4 stone;
out vec4 fragColor;

float grain(vec3 p){
    vec3 v=fract(p*vec3(.1517,.1171,.1733));
    v+=dot(v,v.zxy+17.3);
    return fract((v.x+v.y)*v.z);
}
void main(){
    vec3 eye=normalize(ray);
    vec3 cr=cross(dFdx(local),dFdy(local));
    vec3 n=cr*inversesqrt(max(dot(cr,cr),1.e-24));
    if(dot(n,eye)<0.)n=-n;
    vec3 sun=normalize(vec3(-.43,.69,.59));
    float metal=smoothstep(.48,.835,stone.a);
    float beacon=smoothstep(.94,.975,stone.a);
    float day=clamp(Carve.x,0.,1.);
    float glow=clamp(Carve.z,0.,1.);
    float lit=clamp(.26+.74*dot(n,sun),0.,1.);
    vec3 sky=mix(vec3(.21,.256,.369),vec3(.57,.637,.698),day);
    vec3 base=stone.rgb*(sky*(.78+.22*n.y)+vec3(1.,.865,.67)*lit*(.19+.51*day));
    float distance=length(ray);
    float pore=grain(floor(local*vec3(57.,112.,71.)))-.5;
    base*=1.+pore*.088*(1.-smoothstep(4.,18.,distance));
    float lobe=max(0.,dot(n,normalize(eye+sun)));
    float edge=pow(clamp(1.-dot(eye,n),0.,1.),3.);
    vec3 cut=vec3(.65,.81,1.)*edge*.23;
    vec3 glint=mix(vec3(.22,.27,.32),mix(stone.rgb,vec3(1.,.9,.7),.64),metal);
    float streak=pow(max(.0,sin(local.x*1.45+local.y*.26-Carve.w*1.9)),18.);
    float gleam=pow(lobe,mix(19.,67.,metal))*(.36+.8*metal)+.14*pow(lobe,6.);
    base+=glint*(gleam+.3*metal*streak*edge)*(.52+.5*day)+cut;
    base=mix(base,stone.rgb*(1.05+.1*sin(Carve.w*2.+local.y)),beacon);
    base+=glow*vec3(.92,.51,.078)*(.17+.65*edge+.32*streak);
    float mist=smoothstep(58.,175.,distance);
    fragColor=vec4(mix(base,mix(vec3(.12,.18,.27),vec3(.72,.82,.91),day),.47*mist),Carve.y);
}
