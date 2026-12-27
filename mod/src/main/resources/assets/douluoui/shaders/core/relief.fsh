#version 150
in vec3 vPosition;
in vec3 normalV;
in vec2 st;
in vec4 tint;
flat in int materialId;
flat in float seed;
flat in float nearEye;
uniform sampler2D Sampler0;
uniform vec2 WindowSize;
uniform float Time;
uniform float UseScene;
out vec4 fragColor;
float pow2(float x){return x*x;}
float line(float x,float w){return 1.-smoothstep(w,w+max(.001,fwidth(x)),abs(x));}
vec3 safeUnit(vec3 p){return p*inversesqrt(max(dot(p,p),1.e-8));}
void main(){
    float dist=length(vPosition);
    if(dist<.27 || tint.a<.006)discard;
    vec3 V=-vPosition/max(.01,dist);
    vec3 geometric=safeUnit(cross(dFdx(vPosition),dFdy(vPosition)));
    vec3 N=safeUnit(normalV);
    if(dot(N,V)<0.)N=-N;
    if(dot(geometric,V)<0.)geometric=-geometric;
    int m=materialId;
    float t=Time*.128,u=st.x,v=st.y*6.28318531;
    float w=sin(v*3.+seed+7.*u+t*.83)*.63+sin(17.*u-2.*v-t*1.17)*.37;
    float flow=sin(20.*u-3.*v-t*2.3+w*1.49);
    float thread=pow2(pow2(.5+.5*flow));
    float gem=(m==3 || m==4 || m==5 || m==8 || m==10 || m==11)?1.:0.;
    N=safeUnit(mix(N,geometric,gem*.69));
    if(m==1 || m==7 || m==9)N=safeUnit(N+.068*vec3(w,flow,sin(v+t)));
    vec3 L=normalize(vec3(-.46,.8,.56));
    float ndl=dot(N,L)*.5+.5;
    float fr=pow2(1.-abs(dot(N,V)));
    float spec=max(dot(safeUnit(L+V),N),0.);
    float gloss=pow(spec,44.)+.35*pow(spec,10.);
    float strip=pow2(pow2(.5+.5*cos(11.*N.y+4.*N.z+1.3*w)));
    float horizon=pow2(1.-abs(N.y));
    float edge=line(sin(v*2.),.08);
    float shine=clamp(.77*gloss+.72*fr+.31*strip*ndl+.07*thread,.0,1.);
    vec3 base=max(tint.rgb,vec3(.018));
    vec3 white=mix(vec3(1.),base,.29);
    vec3 light=base*(.42+.64*ndl)+white*(.27*shine+.39*gloss);
    float opacity=.86;
    if(m==1 || m==3 || m==8){
        vec3 deep=base*vec3(.18,.49,.74);
        if(m!=1)deep=base*.39;
        float caustic=line(sin(2.*v+12.*u+t+w*1.65),.073);
        vec3 refracted=deep;
        if(UseScene>.5){
            vec2 duv=N.xy*(.010+.008*fr+.002*w)*min(1.,5./dist);
            vec3 behind=texture(Sampler0,clamp(gl_FragCoord.xy/WindowSize+duv,vec2(.002),vec2(.998))).rgb;
            refracted=mix(deep,behind*mix(vec3(1.),base,.38),.44);
        }
        vec3 body=mix(refracted,base,min(.88,.22+.42*ndl+.24*thread));
        light=body+white*(.34*strip+.2*caustic+.57*fr+.69*gloss);
        if(m==1){
            light+=vec3(.09,.24,.28)*pow2(max(.0,.6+w*.45));
            opacity=.66+.27*shine;
        }else{
            light+=white*(.24*edge+.08*horizon);
            opacity=(m==8?.54:.73)+.2*fr;
        }
    }else if(m==2){
        float heat=clamp(.82-u*.73+.26*w+.135*thread,.0,1.);
        light=mix(base*.33+vec3(.22,.015,0.),vec3(1.,.32,.035),smoothstep(.0,.53,heat));
        light=mix(light,vec3(1.,.93,.59),smoothstep(.46,1.,heat))+.21*gloss;
        opacity=.81-.37*u+.17*thread;
    }else if(m==4){
        float bevel=pow2(abs(cos(2.*v)));
        float run=line(sin(6.*u+v*.29-t*1.65),.14);
        vec3 steel=mix(base*.26,base,.18+.62*ndl);
        light=steel+white*(.33*bevel+.37*run+.53*gloss+.25*fr+.13*edge);
        opacity=.89+.09*fr;
    }else if(m==10){
        float grain=sin(v*9.+w*.46+1.7*u)*.5+.5;
        vec3 enamel=mix(base,vec3(1.,.91,.76),.38+.15*grain);
        light=enamel*(.39+.65*ndl)+white*(.17*strip+.37*gloss+.18*fr);
        opacity=.94;
    }else if(m==5){
        light=base*(.24+.84*ndl)+white*(.15*strip+.20*gloss);
        opacity=.98;
    }else if(m==6){
        light=mix(base*.72,white,.17+.54*thread+.25*ndl)+.24*fr;
        opacity=.82+.14*thread;
    }else if(m==7){
        light=base*(.27+.64*ndl+.22*w)+white*(.48*gloss+.33*fr+.21*edge);
        opacity=.81;
    }else if(m==9){
        float filigree=pow2(.5+.5*sin(14.*v+w+3.*u));
        light=base*(.36+.59*ndl+.18*filigree)+white*(.29*fr+.43*edge+.23*gloss);
        opacity=.71+.16*filigree;
    }else if(m==11 || m==12){
        light=base*(.17+.37*ndl+.24*thread)+white*(.36*fr+.17*gloss+.11*edge);
        opacity=m==12?.46+.13*w:.89;
    }else if(m==13){
        float ridges=pow2(max(0.,cos(u*21.+v*.18+w*.2)));
        vec3 glaze=mix(base*.45,base,ndl)+vec3(.2,.065,.014)*ridges;
        light=glaze+vec3(1.,.81,.56)*(.53*gloss+.12*fr+.09*strip);
        opacity=.98;
    }
    // Roll off specular highlights per channel while retaining hue at a bright rim.
    light=max(light,vec3(.0));
    vec3 shoulder=vec3(.81)+vec3(.19)*(1.-exp(-max(light-.81,vec3(.0))*5.26));
    light=min(light,shoulder);
    float alpha=tint.a*opacity*smoothstep(.27,.88,dist);
    // A camera inside the cast can still see the rims in peripheral vision.
    if(nearEye>.0){
        float side=smoothstep(.12,.88,length(V.xy));
        float facing=mix(.08,.55,side)+(.13+.19*side)*fr;
        alpha*=mix(1.,facing,nearEye*(1.-smoothstep(2.2,4.35,dist)));
    }
    fragColor=vec4(light,alpha);
}
