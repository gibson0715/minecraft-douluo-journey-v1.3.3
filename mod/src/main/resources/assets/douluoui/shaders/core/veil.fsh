#version 150
// Procedural spirit surfaces. Coordinates, tint and life come from four vertices.
// The only optional sampler is a small, single-frame copy of the current game view.
uniform sampler2D Sampler0;
uniform vec2 WindowSize;
uniform float UseScene;
uniform float Time;
in vec4 tint;
in vec2 p;
flat in int kind;
flat in float life;
out vec4 fragColor;
const float PI=3.14159265359;
const float TAU=6.28318530718;
float sq(float x){return x*x;}
float g(float d,float k){return exp(-d*d*k);}
float aa(float d,float w){return 1.-smoothstep(w,w+.007,abs(d));}
float band(float d,float w){return 1.-smoothstep(0.,w,abs(d));}
float rand2(vec2 a){
    vec3 p3=fract(a.xyx*vec3(.1031,.0973,.1099));
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 a){
    vec2 i=floor(a),f=fract(a);f=f*f*(3.-2.*f);
    return mix(mix(rand2(i),rand2(i+vec2(1,0)),f.x),mix(rand2(i+vec2(0,1)),rand2(i+1.),f.x),f.y);
}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
vec2 sector(float r,float a,float n){
    float s=TAU/n;
    float v=mod(a+s*.5,s)-s*.5;
    return vec2(cos(v),abs(sin(v)))*r;
}
vec3 through(vec2 v){
    vec2 q=clamp((gl_FragCoord.xy+v)/WindowSize,vec2(.002),vec2(.998));
    return texture(Sampler0,q).rgb;
}
void main(){
    float radius=length(p);
    if(radius>1.)discard;
    float a=atan(p.y,p.x+.000001);
    float t=Time;
    vec3 base=tint.rgb;
    vec3 col=base;
    float alpha=0.;
    float core=0.;
    float outer=1.-smoothstep(.9,1.,radius);
    if(kind==0){
        // A thin water membrane, an offset highlight and two counterrotating vortices.
        float rho=radius/.88;
        vec2 q=p/.88;
        float z=sqrt(max(0.,1.-rho*rho));
        float theta=a+t*.26+2.8*rho;
        vec2 swirl=rot(-t*.147-z*.93)*q;
        float ripple=.014*sin(theta*6.+z*12.)+.006*cos(theta*15.-z*23.-t*.45);
        float d=rho-1.+ripple;
        float edge=g(d,3680.)+.46*g(d+.068,750.)+.21*g(d,116.);
        float veins=sin(25.*(z+ripple*2.)+1.9*sin(4.*theta+t*.22)+sin(swirl.x*11.));
        float swash=g(veins,10.)*(.12+.52*noise(swirl*5.+z*3.));
        float crest=g(rho-.67+.113*sin(3.*theta),1780.)*.66;
        vec3 n=normalize(vec3(q, z+.028));
        float sparkle=pow(max(0.,dot(n,normalize(vec3(-.46,.58,.68)))),84.);
        float fresnel=pow(max(0.,1.-z),1.63);
        core=edge+sparkle+crest+swash;
        vec3 film=mix(base*.24,base,.16+swash+.65*fresnel);
        if(UseScene>.5 && rho<.995){
            vec2 drift=(q*(.31+z)*11.+ripple*120.)*min(WindowSize.y/800.,2.1);
            vec3 bg=through(drift);
            bg.r=through(drift*1.21).r;bg.b=through(drift*.86).b;
            film=mix(bg*(.69+base*.36),film,.27);
        }
        vec3 soak=base*(.13+swash*.31+.7*edge)+vec3(.73,.96,1.)*(.37*core+sparkle*.43);
        col=film+soak;
        alpha=mix(.54,.8,UseScene)*(1.-smoothstep(-.02,.006,d))+.79*edge;
    }else if(kind==1){
        // A 2.5D crest. Life separates into broken filaments, then pinches off into spray.
        float n=noise(rot(-.12*t)*p*6.);
        float strand=.064*sin(8.*a+radius*3.+life*5.)+.043*sin(13.*a+life*6.);
        float q=radius-.679-strand-.29*(n-.54);
        float f=noise(rot(life+.41)*p*16.);
        float split=smoothstep(.8*life-.35,.9*life+.01,f+.28*n);
        core=(g(q,2397.)+.48*g(q-.06,1890.))*split;
        float foam=g(q-.115,.78*850.)*smoothstep(.24,.78,f);
        col=mix(base,vec3(.81,.95,1.),min(.98,core+.42*foam));
        alpha=.41*g(q,.62*83.)*split+core+.51*foam;
    }else if(kind==2){
        // Refraction is constrained to the updraft, not a full-screen displacement pass.
        vec2 q=p;
        q.x*=1.15+.14*p.y;
        float f=noise(q*3.-vec2(.11*t,.39*t));
        float fine=noise(q*6.+vec2(.23*t,-.57*t)+f);
        q.x+=.29*(fine-.5);
        float gap=length(q)-.73+.39*(f-.5);
        float mask=(1.-smoothstep(-.37,.15,gap))*(1.-smoothstep(.74,.98,radius));
        float tongues=.12*mask*g(gap+.26,55.)*(.21+fine);
        core=tongues;
        if(UseScene>.5){
            vec2 drift=vec2((fine-.43)*15.,(f-.44)*24.+2.)*mask;
            col=through(drift)+base*tongues*1.9;
            alpha=mask*.63;
        }else{
            col=base+vec3(.19,.07,.01);
            alpha=tongues*.72;
        }
    }else if(kind==3){
        // Curved metal strip with a torn, luminous outer edge.
        vec2 q=p;
        float y=(q.y-.46*q.x*q.x+.19)/(.063+1.-abs(q.x));
        float n=noise(vec2(2.*q.x+life,21.*y));
        float slice=g(y+.082,2196.);
        core=1.2*slice+.52*g(y+.041,1150.)+.33*g(y+.17,2402.);
        alpha=.37*g(y,22.)+.46*g(y+.04,378.)+core+.3*n*n*g(y-.26,8.);
        col=base*(.41+n*.73)+vec3(.98,.99,1.)*.81*core;
    }else if(kind==4){
        vec2 q=sector(radius,a+life*.49,6.);
        float d=min(abs(q.x-.1-q.y*1.32),min(abs(q.x-.43-1.14*q.y),abs(q.x-.65-q.y)));
        float leaf=aa(d,.009)*band(q.y,.22);
        float spine=aa(q.y,.011);
        core=spine+.81*leaf+.53*g(radius-.36,897.);
        col=base+vec3(.52,.63,.79)*core;
        alpha=core+.22*g(q.y,51.)+.47*g(radius-.29,290.);
    }else if(kind==5){
        // Hot centre, negative flame gaps and a moving red outer contour.
        vec2 q=vec2(p.x*1.18,p.y+.16);
        float f=noise(q*2.8-vec2(.065,.246)*t);
        float sh=noise(q*6.-vec2(.23,.45)*t+f);
        float rip=noise(q*13.-vec2(-.13,.64)*t+sh);
        q.x+=.19*sin(6.*q.y-t*.16)*(.44+q.y);
        float plume=.68-abs(q.x)*(1.+q.y*.5)-.43*abs(q.y+.23)+.8*(f-.5)+.55*(sh-.5)+.29*(rip-.5);
        core=smoothstep(.31,.86,plume);
        col=mix(base*vec3(.93,.36,.3),vec3(1.,.71,.19),core)+vec3(.36,.41,.41)*sq(core);
        alpha=smoothstep(-.18,.25,plume)*(.32+.58*core);
    }else if(kind==6){
        vec2 sector1=sector(radius,a-life*1.7,8.);
        vec2 sector2=sector(radius,a+life*2.4,24.);
        float ring=aa(sector1.x-.71,.012)+.37*aa(radius-.835,.005);
        float rune=aa(sector1.x-.39-sector1.y,.032)*band(radius-.464,.155);
        float ticks=aa(sector2.y,.014)*band(radius-.79,.092);
        core=ring+.64*rune+ticks;col+=vec3(.92)*.49*core;
        alpha=core+.19*g(radius-.68,93.)+.15*g(radius-.41,86.);
    }else if(kind==7){
        vec2 q=sector(radius,a-life*.95,9.);
        float y=sin(q.x*PI*1.19)*.156;
        float vein=aa(q.y,.004)*band(q.x-.51,.36);
        core=g(q.y-y,2650.)+.47*vein;
        col=base+vec3(.79,.59,.32)*core;
        alpha=.33*g(q.y-y,106.)+core+.43*g(radius,33.);
    }else if(kind==8){
        vec2 v=sector(radius,a+life*.56,12.);
        float wave=g(radius-.74+.035*sin(a*9.+3.*life),1160.);
        float inlay=g(v.y-.106,2531.)*g(v.x-.59,26.);
        core=wave+.64*inlay;
        col+=vec3(.68,.64,.53)*core;
        alpha=core+.37*g(radius-.714,170.)+.47*g(radius-.68,970.);
    }else if(kind==9){
        vec2 q=p;
        float n=noise(q*4.-vec2(.13,.06)*t);
        float f=noise(q*9.+n-vec2(.041,.126)*t);
        float d=radius-.57+.47*(n-.49)+.27*(f-.38);
        alpha=smoothstep(.67,.0+1.,1.-d)*.42+.18*g(d,120.);
        col=base*(.39+.74*f)+vec3(.18)*g(d,97.);
    }else if(kind==10){
        vec2 q=sector(radius,a+.26*life,8.);
        float web=aa(q.y,.009);
        float webRing=abs(fract((q.x-.89*q.y*q.y)*6.)-.5);
        core=web+.69*aa(webRing,.028);
        alpha=core*min(1.,radius*2.)+.19*g(webRing,38.);
        col+=.23*core;
    }else if(kind==11){
        // Electrostatic discharge with a finer offshoot.
        float x=p.x;
        float n=noise(vec2(x*8.,floor(t*.87)));
        float y=p.y+.16*sin(4.*x+t*.19)+.31*(n-.49)+.057*sin(x*54.+floor(t*.87));
        core=aa(y,.008)+.79*g(y,980.);
        float fork=y-max(0.,x+.08)*.49-.048*cos(x*16.);
        alpha=core+.38*g(y,103.)+.46*aa(fork,.006)*smoothstep(-.2,.1,x);
        col=mix(base,vec3(1.),min(1.,core*.87));
    }else if(kind==13){
        // Irregular six-point diffraction, with a centre kept much smaller than the target.
        vec2 q=sector(radius,a-.86*life,6.);
        float spoke=.013+(.80-q.x)*.043;
        float x=g(q.y/max(.002,spoke),1.6)*band(q.x-.16,.69);
        float y=g(p.y,.57*1117.)*g(p.x,2.8);
        float halo=g(radius-.26-.2*life,2890.)*(.58+.39*cos(12.*a-life*23.));
        core=.78*x+.74*y+.83*g(radius,113.);
        col=base+vec3(1.,.9,.76)*core;
        alpha=core+halo*.56+.29*g(radius,14.);
    }else if(kind==14){
        // A tapered cut with one splintered ridge.
        float v=.6-.59*p.x;
        float width=.014+.033*max(0.,v);
        float ridge=p.y+.018*sin(p.x*4.+5.*life);
        float tip=smoothstep(-.94,-.57,p.x)*(1.-smoothstep(.36,.98,p.x));
        float cut=abs(ridge)+.026*p.x;
        float shard=ridge+.051*v*sin(27.*p.x-life*3.);
        core=tip*(aa(cut,.013)+.69*band(cut,width)+.51*g(shard,6180.));
        col=base+vec3(.64,.8,.87)*core;
        alpha=core+.3*tip*g(cut,.82*146.);
    }else if(kind==17){
        // The pearl opens above the crown. Gold wisps spiral down either side of the body.
        float down=.5-.5*p.y;
        float front=1.-smoothstep(life-.04,life+.16,down);
        float strata=noise(p*vec2(4.1,2.3)+vec2(.12*sin(.13*t),.057*t));
        float vapour=noise(p*vec2(8.2,4.9)+1.39*strata+vec2(-.019*t,.099*t));
        float span=.174+.62*down+.114*sin(p.y*4.+t*.148+strata);
        float radial=abs(p.x)-span+.086*(vapour-.5);
        float curtain=g(radial,18.)+g(radial-.17,67.)*.59;
        float silk=g(radial+.07*cos(9.*p.y+t*.21)-.11*strata,1740.);
        float flow=sin(9.*p.y+6.*p.x+.29*t+3.54*strata);
        vec2 seed=vec2(p.x*23.,p.y*11.+.071*t);
        float fleck=g(length(fract(seed)-.5),46.)*step(.84,rand2(floor(seed)));
        core=1.14*silk+.93*fleck+g(radius-.82,540.)*.14;
        col=mix(base,vec3(1.,.946,.639),clamp(vapour*.61+.72*core,0.,1.));
        alpha=(curtain*(.20+.26*strata+.14*flow)+.24*vapour+.52*core)*front;
    }else if(kind==15){
        // Stone fractures splay from the contact point and stop in staggered steps.
        vec2 q=sector(radius,a,7.);
        float v=q.y-.055-.061*sin(floor(13.*q.x)*2.);
        float k=smoothstep(.11,.21,radius)*(1.-smoothstep(.71,.89,radius));
        float seam=aa(v,.01)*k+.51*aa(v+.13*max(0.,radius-.34),.007)*k;
        float chips=g(q.x-.39-q.y*.5,1967.)+.45*g(q.x-.56+q.y*.41,2043.);
        core=seam+chips*(.73+.27*cos(a*8.));
        col=base+vec3(.69,.46,.25)*core;
        alpha=core+.22*g(v,225.)*k;
    }else {
        vec2 q=abs(p);
        float y=q.y+.44*q.x*q.x-.57;
        core=aa(y,.033)*smoothstep(.09,.35,q.x);
        float claw=aa(abs(fract((p.x+.26*p.y)*3.3)-.5),.074)*band(p.x,.61);
        alpha=core+claw*.57;
        col+=.51*core;
    }
    float opacity=min(.99,max(0.,alpha)*outer*tint.a);
    if(opacity<.003)discard;
    fragColor=vec4(clamp(col,0.,1.),opacity);
}
