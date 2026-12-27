#version 150
in vec2 uv;
out vec4 fragColor;
uniform sampler2D Sampler0;
uniform sampler2D Sampler1;
uniform sampler2D Sampler2;
uniform sampler2D Sampler3;
uniform float Phase;
uniform float Heat;
uniform vec2 Stride;
uniform mat4 ToWorld;
uniform mat4 ToClip;
uniform vec4 Source;
uniform vec4 Power;
uniform vec4 Beat;
uniform vec4 SourceB;
uniform vec4 PowerB;
uniform vec4 BeatB;
uniform vec4 LowA;
uniform vec4 HighA;
uniform vec4 LowB;
uniform vec4 HighB;
const vec3 luma=vec3(.21,.72,.07);
float peak(vec3 v){return max(v.r,max(v.g,v.b));}
vec3 unproject(vec2 st,float d){
    vec4 w=ToWorld*vec4(2.*st-1.,2.*d-1.,1.);
    return w.xyz/max(.00001,w.w);
}
// Short contact shadows only. Hidden fragments stay at the world's original depth.
float visibility(vec3 receiver,vec3 delta,bool status){
    float reach=length(delta);
    float shadow=1.;
    for(int k=1;k<=6;k++){
        float slice=k==1?0.2:k==2?0.357:k==3?0.46:k==4?0.601:k==5?0.668:0.785;
        vec3 test=receiver+delta*slice;
        vec4 screen=ToClip*vec4(test,1.);
        vec2 st=.5+.5*screen.xy/max(.001,screen.w);
        if(screen.w<.06 || max(abs(st.x-.5),abs(st.y-.5))>.499)continue;
        float d=texture(Sampler1,st).r;
        if(d>=.999999)continue;
        float thickness=length(test)-length(unproject(st,d));
        // A distributed status emitter surrounds its host. Its own shoulders
        // must not cast a square shadow over the entire contact patch.
        float penumbra=status?smoothstep(.39,.94,reach*(1.-slice)):1.;
        shadow=min(shadow,1.-.94*penumbra*smoothstep(0.018,0.078,thickness)*(1.-smoothstep(0.9,2.6,thickness)));
    }
    return shadow;
}
// A restrained, local bounce on existing geometry. Inputs are the original
// shader pack's scene colour and depth; don't replace its exposure or sky.
vec3 shade(vec4 src,vec4 col,vec4 phase,vec4 low,vec4 high,vec3 base,vec3 p,vec3 n,vec3 v){
    if(src.w<=.02 || col.w<.003)return vec3(0.);
    vec3 d=src.xyz-p;
    float r2=dot(d,d),x=r2/(src.w*src.w);
    if(x>=1.)return vec3(0.);
    if(low.w>.5){
        vec3 gap=max(d-low.xyz,-d-high.xyz);
        col.w*=1.-smoothstep(.045,.39,max(max(gap.x,gap.z),gap.y));
    }
    if(col.w<.003)return vec3(0.);
    vec3 l=d*inversesqrt(max(.0001,r2));
    float face=dot(n,l);
    bool host=phase.w==3.;
    float y=dot(base,luma);
    float dark=1.-smoothstep(.03,.42,y);
    vec3 pigment=col.rgb/max(.12,peak(col.rgb));
    vec3 tint=mix(pigment,vec3(dot(pigment,luma)),.22);
    if(face<-.025){
        if(!host)return vec3(0.);
        // Restrict reflected light on the wearer to the immediate silhouette.
        float wrap=(1.-smoothstep(.28,.54,length(d.xz)))*(1.-smoothstep(.76,1.13,abs(d.y)));
        vec3 detail=vec3(.015)+sqrt(max(base,vec3(0.)))*.86;
        return col.w*tint*wrap*detail*(.50+.38*dark+.12*(1.-max(.0,dot(n,v))));
    }
    float atten=(1.-x)*(1.-x)/(1.+1.86*x);
    float gain=col.w*atten*smoothstep(-.025,.19,face)*(.19+.81*sqrt(max(0.,face)));
    if(gain<.002)return vec3(0.);
    float occ=visibility(p+n*.019,d-n*.019,host);
    float t=phase.x*.275;
    float spec=clamp(dot(n,normalize(v+l)),0.,1.);
    // Gentle shader-specific detail stays on the actual surface, with no
    // projected symbols, spokes, ambient colour wash or repeating wavefronts.
    vec3 m=abs(n);
    vec2 q=m.y>max(m.z,m.x)?d.xz:(m.x>m.z?d.zy:d.xy);
    float shimmer=1.;
    if(phase.z==1.){
        float ripple=sin(2.8*q.x+.84*t+.46*sin(q.y-t))+cos(3.39*q.y-.93*t);
        shimmer+=.084*ripple;
        spec=clamp(spec+.033*ripple,0.,1.);
    }else if(phase.z==2.){
        float flame=sin(1.46*t+1.3*q.x+.52*sin(q.y+2.*t))+.51*sin(.78*t+2.52*q.y);
        shimmer+=.083*flame;
        tint.g*=1.06+.061*flame;
    }else if(phase.z==3.){
        spec=clamp(spec+.027*sin(6.21*q.y+.57*t+4.85*q.x),0.,1.);
    }
    // Soft falloff and local contrast preserve the pack's material texture.
    vec3 receiver=vec3(.058+.172*dark)+.53*sqrt(max(base,vec3(0.)));
    vec3 glint=mix(tint,vec3(1.),.38)*(.172*pow(spec,38.));
    return gain*occ*(receiver*tint*shimmer+glint)*(.27+.66*dark);
}
vec3 contact(){
    float depth=texture(Sampler1,uv).r;
    vec3 p=unproject(uv,depth);
    vec3 dx=dFdx(p),dy=dFdy(p);
    if(depth>.999998)discard;
    // A derivative across a column silhouette belongs to two surfaces.
    // Reconstruct only this minority of pixels using the nearer neighbour.
    vec2 pixel=1./vec2(textureSize(Sampler1,0));
    float jump=max(.018,4.7*pixel.y*length(p));
    if(dot(dx,dx)>jump*jump){
        vec2 off=vec2(pixel.x,0.);
        vec3 a=unproject(uv+off,texture(Sampler1,uv+off).r)-p;
        vec3 b=p-unproject(uv-off,texture(Sampler1,uv-off).r);
        dx=dot(a,a)<dot(b,b)?a:b;
    }
    if(dot(dy,dy)>jump*jump){
        vec2 off=vec2(0.,pixel.y);
        vec3 a=unproject(uv+off,texture(Sampler1,uv+off).r)-p;
        vec3 b=p-unproject(uv-off,texture(Sampler1,uv-off).r);
        dy=dot(a,a)<dot(b,b)?a:b;
    }
    vec3 n=cross(dx,dy);
    if(dot(n,n)<1.e-16)discard;
    vec3 v=normalize(-p);
    n=normalize(n);
    if(dot(n,v)<0.)n=-n;
    vec3 base=texture(Sampler0,uv).rgb;
    vec3 energy=shade(Source,Power,Beat,LowA,HighA,base,p,n,v)
               +shade(SourceB,PowerB,BeatB,LowB,HighB,base,p,n,v);
    if(peak(energy)<.0004)discard;
    // Refract lit air above the contact. Restrict the offset to a single
    // depth layer, so neither a nearby wall nor a silhouette leaks across.
    bool mainFlame=Beat.z==2. && Power.w>.014;
    vec4 fire=mainFlame?Source:SourceB;
    vec4 flame=mainFlame?Beat:BeatB;
    if(Heat>.5 && flame.z==2. && fire.w>.02 && (mainFlame || PowerB.w>.014) && energy.r>energy.b){
        vec3 d=p-fire.xyz;
        float amount=(1.-smoothstep(.2,fire.w,length(d)))*smoothstep(-1.,.5,d.y);
        vec2 bend=vec2(sin(7.*d.y-.62*flame.x+sin(3.*d.x)),cos(9.*d.x+.21*flame.x));
        vec2 at=clamp(uv+vec2(.0019,.0009)*bend*amount,.001,.999);
        float distanceShift=abs(length(p)-length(unproject(at,texture(Sampler1,at).r)));
        float blendAir=amount*(1.-smoothstep(.10,.37,distanceShift))*smoothstep(.04,.37,energy.r);
        base=mix(base,texture(Sampler0,at).rgb,.8*blendAir);
    }
    return base+(1.-base)*(1.-exp(-energy));
}
vec3 threshold(vec2 st){
    vec3 art=texture(Sampler0,st).rgb;
    vec3 base=texture(Sampler1,st).rgb;
    vec3 e=max(vec3(0.),art-base);
    float y=dot(art,luma),x=peak(art);
    float power=smoothstep(.41,.94,.61*x+.39*y)*smoothstep(.035,.31,peak(e));
    return e*(.12+.88*power)*mix(art,vec3(1.),.24);
}
vec3 lens(sampler2D s,vec2 p,vec2 d){
    return .25*(texture(s,p+d).rgb+texture(s,p-d).rgb+
             texture(s,p+d*vec2(-1,1)).rgb+texture(s,p+d*vec2(1,-1)).rgb);
}
void main(){
    if(Phase<.5){
        fragColor=vec4(contact(),1.);
    }else if(Phase<1.5){
        vec2 r=Stride*.29;
        vec3 v=threshold(uv)*.24+.19*(threshold(uv+r)+threshold(uv-r)+
                         threshold(uv+vec2(-r.x,r.y))+threshold(uv+vec2(r.x,-r.y)));
        fragColor=vec4(sqrt(v),1.);
    }else if(Phase<2.5){
        vec3 v=lens(Sampler0,uv,Stride*.44)*.33+lens(Sampler0,uv,Stride*1.34)*.32+
               lens(Sampler0,uv,Stride*vec2(2.34,.49))*.17+lens(Sampler0,uv,Stride*vec2(.49,2.34))*.18;
        fragColor=vec4(v,1.);
    }else{
        vec3 art=texture(Sampler0,uv).rgb;
        vec2 s=1./vec2(textureSize(Sampler2,0));
        vec3 fine=lens(Sampler2,uv,s*.71);
        vec3 wide=texture(Sampler3,uv).rgb;
        vec3 halo=.56*fine*fine+.24*fine+.26*wide;
        halo*=1.-.56*smoothstep(.43,.93,dot(art,luma));
        fragColor=vec4(art+(1.-art)*(1.-exp(-halo)),1.);
    }
}
