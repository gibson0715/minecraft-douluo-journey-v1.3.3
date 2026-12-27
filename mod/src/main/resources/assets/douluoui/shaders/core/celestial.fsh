#version 150
in vec3 pos;
in vec3 eyeNormal;
in vec3 local;
in vec3 pigment;
in vec2 st;
flat in int materialId;
uniform sampler2D Sampler0;
uniform vec4 Drama;
uniform vec4 Palette;
uniform vec4 Canvas; // framebuffer pixels, distortion available, first-person soft zone
out vec4 fragColor;
float sq(float x){return x*x;}
float hash(vec3 x){
    vec3 p=fract(x*vec3(.1031,.103,.0973));
    p+=dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
float field(vec3 p){
    vec3 i=floor(p),f=fract(p);
    f*=f*(3.-2.*f);
    vec2 h=vec2(0.,1.);
    return mix(mix(mix(hash(i),hash(i+h.yxx),f.x),mix(hash(i+h.xyx),hash(i+h.yyx),f.x),f.y),
               mix(mix(hash(i+h.xxy),hash(i+h.yxy),f.x),mix(hash(i+h.xyy),hash(i+1.),f.x),f.y),f.z);
}
vec3 safe(vec3 v){return v*inversesqrt(max(dot(v,v),.0000001));}
float rail(float u,float r){return 1.-smoothstep(r,r+max(.001,fwidth(u)),abs(u));}
float maximum(vec3 v){return max(max(v.x,v.y),v.z);}
void main(){
    float d=length(pos);
    vec2 coords=gl_FragCoord.xy/Canvas.xy;
    if(d<.38 || Drama.w<.009)discard;
    vec3 V=-pos/d;
    vec3 G=safe(cross(dFdx(pos),dFdy(pos)));
    vec3 N=safe(eyeNormal);
    if(dot(N,V)<0.)N=-N;
    if(dot(G,V)<0.)G=-G;
    int m=materialId;
    float t=Drama.x*.21,k=Drama.y,u=max(0.,Drama.z);
    float phi=6.2831853*st.y;
    vec3 flow=local*vec3(3.7,4.7,3.4)+vec3(Palette.w*.143,-t*.41,t*.46);
    float a=field(flow);
    float b=field(flow*2.34+vec3(.37*t,a*1.26,1.73));
    float f=a*.63+b*.37;
    bool water=Palette.w>=180. && Palette.w<=190.;
    float last=water?smoothstep(.872,.996,u):smoothstep(.53,.98,u);
    float erosion=1.-f*.54-.08*local.y- .06*sin(local.z*3.-t)+.03*b;
    if(water)erosion=.899-.37*f;
    float threshold=last*1.24+(1.-k)*.93;
    float rim=1.-smoothstep(.001,.072,abs(erosion-threshold));
    float alpha=smoothstep(-.012,.027,erosion-threshold);
    if(alpha<.01)discard;
    float flare=exp(-67.*sq(u))*k;
    vec3 pal=max(Palette.rgb,vec3(.006));
    vec3 source=max(vec3(.007),pigment);
    vec3 hue=source/max(.235,maximum(source));
    vec3 frost=mix(hue,vec3(1.),.71);
    // Two-tone skylight plus a moving strip reflection rather than uniform emission.
    vec3 L=normalize(vec3(-.6,.82,.57));
    vec3 J=normalize(vec3(.64,.18,-.61));
    N=safe(mix(N,G,(m==0 || m==14 || m==17)? .47:.103));
    float light=clamp(dot(N,L)*.52+.48,0.,1.);
    float kick=max(0.,dot(J,N));
    float fr=sq(1.-abs(dot(V,N)));
    float mirror=max(dot(N,safe(L+V)),0.);
    float gloss=pow(mirror,48.);
    float hit=pow(mirror,9.);
    vec3 refl=reflect(-V,N);
    float edge=rail(sin(5.43*refl.y+refl.z*1.84+.31*sin(t*.57)+.208*a),.108);
    float strand=sin((st.x*42.+5.*cos(phi*2.+a)+phi*3.-2.61*t));
    vec3 c=source*(.26+.72*light)+.28*pal*fr;
    c+=frost*(.19*hit+.67*gloss+.05*kick);
    float opacity=1.;
    if(water){
        // Density travels on the local surface. The world sample supplies the
        // refracted background; no full-screen exposure boost or screen overlays.
        float distanceFade=min(1.,5.6/d);
        vec3 current=local*vec3(2.24,1.81,2.24)+vec3(.62*t,-1.47*t,.91*t);
        float o=field(current+.66*a);
        float q=field(2.89*current+vec3(o,f,a)*1.47);
        float film=.57*o+.23*q+.20*f;
        vec2 dr=N.xy*(.036+.024*film)+vec2(.011*(o-.5),.016*(b-.5));
        vec3 sea=vec3(.027,.189,.398);
        if(Canvas.z>.0){
            if(Canvas.z<.5)dr=vec2(0.);
            vec2 uvR=clamp(coords+distanceFade*dr,.001,.999);
            sea=texture(Sampler0,uvR).rgb;
            sea.b=texture(Sampler0,clamp(uvR+.13*dr*distanceFade,.001,.999)).b;
        }
        vec3 azure=mix(vec3(.0,.183,.566),vec3(.088,.738,1.),smoothstep(.16,.69,film));
        vec3 white=vec3(.819,.991,1.);
        float flowLine=abs(.515-o+.279*(.46-q)+.071*sin(11.*local.y-6.*t));
        float line=1.-smoothstep(.002,.059+fwidth(flowLine),flowLine);
        float seam=1.-smoothstep(.0,.022+fwidth(flowLine),flowLine);
        float gleam=smoothstep(.386,.96,dot(N,L));
        float border=smoothstep(.029,.599,fr+.18*abs(kick));
        if(m==8){
            // Radial band is continuous across the seam. Its middle goes still
            // after the sphere vanishes and before the second impulse.
            float radius=st.x;
            float x=radius-.821+.016*sin(4.*phi+t)+.027*(film-.5);
            float toe=1.-smoothstep(.0,.083,abs(x));
            float arc=pow(max(0.,cos(9.*phi+2.*t+1.7*o)),2.);
            float tail=1.-smoothstep(.041,.094,abs(x+.18-.019*arc));
            c=sea+vec3(.008,.242,.354)*(.113+.961*toe+.071*arc);
            c=mix(c,white,clamp((1.-smoothstep(.004,.028,abs(x)))*(.67+.219*arc)+.234*tail,0.,1.));
            c+=white*(.32*toe+.089*seam);
            opacity=(.64*toe+.37*tail+.16*line+.37)*(1.-smoothstep(.88,1.,radius));
            opacity*=smoothstep(.17,.51,radius);
        }else{
            float body=m==15?1.:m==14?.58:.18;
            float trace=sin(5.*phi+16.*st.x+4.32*film-3.36*t);
            float shell=clamp(.47*border+.25*gleam+.31*line+.17*q+.14*body,0.,1.);
            c=azure*(.627+.38*light)+sea*(.38-.11*body);
            c=mix(c,white,shell*.63);
            c+=vec3(.019,.177,.231)*(.49*trace+.484*seam+.56*line+.232*body);
            c+=white*(.36*gloss+.293*seam+.224*border+.092*hit+.161*edge);
            if(m==15){
                float inner=pow(clamp(dot(V,N),.0,1.),2.9);
                c+=vec3(.096,.193,.263)*(.29+inner+.69*sq(max(0.,trace)));
                c+=white*.14*smoothstep(.53,.872,film);
                opacity=.964+.03*gleam;
            }else if(m==14){
                float curl=smoothstep(.48,.988,st.x);
                c+=white*curl*(.29+.26*q);
                opacity=.33+.40*curl+.23*border+.11*line;
            }else{
                float breaks=.16+.242*st.x+.128*sin(phi*2.06+t*1.84);
                c+=vec3(.147,.21,.21)*(.47+.41*line+.26*gleam);
                opacity=(.49+.36*border+.24*seam+.23*q)*smoothstep(breaks-.05,breaks+.126,film+.079);
            }
        }
    }else if(m>=28){
        // Material flow along real tubes and curved vanes. The wake stays
        // connected to the wing and wears away into continuous tongues of fire.
        float v=st.x;
        vec3 p=vec3(v*5.8-t*1.71,1.3*cos(phi),1.3*sin(phi));
        float v0=field(p+local*.62);
        float v1=field(2.36*p+vec3(.71*t,1.16*v0,.04*t));
        float v2=field(4.87*p+v1);
        float turbulence=.5*v0+.367*v1+.133*v2;
        float breath=smoothstep(.03,.27,v)*(1.-smoothstep(.71,1.,v));
        float trace=abs(dot(N,V));
        float power=1.-smoothstep(.22,.76,abs(v-.38));
        float crest=1.-smoothstep(.19,.5,abs(turbulence-.51));
        if(m==28){
            float fork=pow(.5+.5*cos(6.*phi+turbulence*4.),3.);
            c=vec3(.251,.344,1.)+vec3(.696,.732,.98)*(.31+.76*trace+.31*fork);
            opacity=(.68+.25*sin(t*5.1+v*4.1+local.x))*(.81+.19*breath);
        }else if(m==29){
            float fluted=smoothstep(.26,.72,turbulence+.14*trace+.046*strand);
            float thickness=smoothstep(.03,.19,v)*(1.-smoothstep(.63,1.,v));
            float hot=.13*trace+.51*fluted+.11*power+.012*cos(phi+3.*t);
            c=mix(vec3(.48,.016,.069),vec3(1.,.166,.015),smoothstep(.09,.6,hot));
            c=mix(c,vec3(1.,.665,.042),smoothstep(.46,.899,hot));
            c=mix(c,vec3(1.,.978,.641),smoothstep(.913,1.21,hot));
            float cutoff=.33+.29*v+.43*last;
            opacity=smoothstep(cutoff-.05,cutoff+.07,turbulence+.16*trace)*(.17+.61*thickness);
            c+=.2*frost*abs(fluted-.61)*power;
        }else if(m==30){
            c=mix(hue,source,.69)*(.61+.46*trace);
            c+=frost*(.138*pow(max(0.,1.-fr),3.)+.12*pow(fr,4.)+.152*crest);
            opacity=(.15+.429*power)*smoothstep(.125+.421*v,.48+.28*v,turbulence+.161*trace);
        }else{
            float thread=pow(.5+.5*sin(v1*4.17+phi*4.-t*3.1+v*7.),6.);
            c=source*(.92+.26*thread)+frost*(.14+.26*trace+.27*thread);
            opacity=(.33+.53*trace+.239*thread)*(.41+.58*breath);
        }
    }else if(m>=20){
        // Broad planes carry the original sculpture. Coloured subsurface flow runs
        // under them. Only the rail, eye glints and the burning edge approach white.
        vec3 albedo=pow(source,vec3(1.19));
        vec3 back=mix(pal,hue,.26);
        float rimN=pow(1.-clamp(dot(V,N),0.,1.),2.8);
        float band=sin(4.33*local.y-3.43*local.z+1.17*sin(local.x*3.)-1.56*t+f*2.44);
        float stroke=smoothstep(.37,.76,band);
        float detail=field(flow*4.7+.54*b);
        float lambert=.312+.71*light+.134*stroke+.047*detail;
        c=albedo*lambert+back*(.032+.074*kick+.178*rimN);
        c+=frost*(.31*gloss+.037*hit+.061*edge);
        if(m==20)c+=vec3(.32,.02,.54)*(.33*stroke+.28*rimN)*(1.-source.g);
        vec3 highlight=mix(back,frost,.31);
        if(m==20 || m==23 || m==25 || m==27){
            float v=local.z*3.41+local.y*2.36-.77*t;
            float arc=abs(.5-a+.56*(.5-b)+.27*(.5-detail)+.127*sin(v));
            float current=1.-smoothstep(.001,.044,arc);
            float vein=1.-smoothstep(.001,.012,arc);
            float beat=smoothstep(.13,.83,sin(v+.41));
            c+=back*(.068+.41*current)*(.158+beat)+highlight*(.37*vein+.20*rimN);
            c+=pow(max(0.,dot(G,L)),16.)*.109*frost;
            c+=highlight*(.132*stroke+.218*rimN)*flare;
            if(m==20)c+=vec3(.08,.189,.458)*(.28*gloss+.56*rimN+.33*beat*current);
        }else if(m==21){
            float heat=clamp(.59*f+.23*detail+.127*stroke+.18*rimN,0.,1.);
            float inner=smoothstep(.20,.66,albedo.g);
            vec3 ember=mix(vec3(.69,.029,.013),vec3(1.,.63,.083),inner);
            vec3 sun=mix(vec3(.88,.079,.013),vec3(1.,.895,.28),smoothstep(.398,.797,heat));
            float blaze=(.14+.32*inner)*(.69+heat);
            c=mix(c,ember,.17+.21*heat)+sun*(blaze+.19*rimN);
            c+=vec3(.42,.112,.035)*gloss+.49*highlight*rimN;
            // Deep violet roots mark the corrupt flame in the early grades.
            if(Palette.w<37.)c=mix(c,c*vec3(.77,.41,1.)+vec3(.081,.0,.184),.79*(1.-inner)*(1.-heat));
        }else if(m==22 || m==24 || m==26){
            float blades=.5+.5*sin(78.*local.y-17.*local.z+31.*detail+7.*f);
            c*=.766+.077*blades;
            float value=smoothstep(.12,.68,maximum(albedo));
            c*=.35+.705*value;
            c+=back*(.048*stroke+.105*hit+.19*rimN*blades+.038*b)*value;
            if(m==24)c+=vec3(.19,.0,.41)*(.075+.39*rimN+.154*stroke);
        }
        opacity=.957+.045*stroke+.03*rimN;
    }else if(m==0 || m==17){
        float brush=pow(.5+.5*sin(32.*phi+24.*st.x+.32*a),3.);
        float enamel=.88+.108*brush;
        float line=rail(sin(52.*st.x+2.2*cos(phi*4.)),.106);
        c=source*(.23+.22*light+.35*smoothstep(-.23,.59,refl.y)) *enamel;
        c+=mix(frost,source,.39)*(.095*line+.48*edge+.26*fr+.73*hit)+frost*gloss;
        c+=pal*(.078+.13*flare)*kick;
    }else if(m==1 || m==10 || m==13){
        float fire=.5+.5*sin(11.*st.x-4.55*t+phi+f*2.);
        c=source*(.92+.23*fire+.21*flare)+frost*(.082+.24*fr+.13*hit);
        if(m==13)c+=vec3(.18,.135,.052)*(.52+flare);
        if(m==10)c+=pal*.27*sq(fire);
    }else if(m==2){
        vec2 cell=vec2(st.x*16.,st.y*11.);
        cell.y+=.5*mod(floor(cell.x),2.);
        vec2 g=fract(cell)-.5;
        float scallop=g.x+1.23*g.y*g.y;
        float mask=1.-smoothstep(.18,.27,scallop);
        float sparkle=rail(scallop-.226,.034);
        float lightline=pow(.5+.5*cos(9.*local.z+.36*local.y-3.17*t+2.*f),6.);
        c=c*(.75+.31*mask)+hue*.127*kick+pal*.158*(1.-mask);
        c+=frost*sparkle*(.093+.18*lightline+.17*fr)+fr*.44*pal;
    }else if(m==3 || m==18){
        float x=.54*f+.21*b+.16*(1.-st.x)+.27*fr;
        vec3 lava=mix(vec3(.119,.016,.052),vec3(1.,.073,.01),smoothstep(.11,.46,x));
        lava=mix(lava,vec3(1.,.721,.07),smoothstep(.39,.65,x));
        lava=mix(lava,vec3(1.,.99,.73),smoothstep(.69,.94,x));
        if(m==18)lava*=.11+.89*smoothstep(.33,.48,abs(a-.5)*1.32+.15*b);
        c=mix(lava,source,.24)+.13*frost*flare;
        opacity=(m==18)?1.:.48+.51*smoothstep(.13,.45,x);
    }else if(m==4 || m==7){
        float r=abs(st.y-.5);
        float shaft=rail(r,.017);
        float vanes=sin(st.x*(m==4?101.:64.)-r*19.+.61*f-1.36*t);
        float glint=pow(max(0.,vanes),6.)*(.4+.6*fr);
        float tip=smoothstep(.66,1.,st.x);
        c=source*(.54+.48*light+.14*vanes+.31*glint);
        c+=frost*(.106*shaft+.189*tip+.099*gloss+.109*smoothstep(.422,.51,r));
        c+=pal*(.29*fr+.21*pow(max(0.,strand),7.));
        if(m==7)opacity=.849+.09*fr;
    }else if(m==5 || m==12 || m==16){
        float line=sin(phi*11.+cos(15.*st.x+f)+6.*b);
        vec3 back=pal*(.14+.185*kick)*pow(1.-light,2.);
        c=source*(.21+.79*light+.081*line)+back;
        c+=frost*(fr*.36+gloss*.27+hit*.106)+pal*(.03+.23*kick+.16*fr);
        if(m==12)c+=hue*.134*sq(line);
    }else if(m==6 || m==8 || m==14 || m==15){
        float prism=sin(phi*2.+st.x*13.5-2.*t+4.1*a+1.33*b);
        float glint=pow(.5+.5*prism,9.);
        vec3 transmitted=source*.41;
        if(Canvas.z>.0){
            vec2 q=coords;
            if(Canvas.z>.5)q+=(.011+.004*glint)*N.xy*min(1.,6./d);
            transmitted=mix(transmitted,texture(Sampler0,clamp(q,vec2(.002),vec2(.998))).rgb,.47);
        }
        c=mix(transmitted,source,.53)+hue*(.31*kick+.13*hit)+frost*(.49*fr+.24*edge+.63*gloss);
        c+=mix(source,frost,.52)*(.33*glint+.11*b);
        if(m==8)c=source*.23+.78*c;
        opacity=(m==8?.92:.76)+fr*.2;
    }else if(m==9 || m==19){
        float slash=pow(.5+.5*sin(9.*local.z+7.*local.x-4.*t+5.1*f),7.);
        c=source*(.29+.61*light)+.13*frost*slash+pal*(.37*fr+.42*b+.19*edge);
        opacity=.39+.48*fr+.33*slash;
        if(m==19)opacity*=smoothstep(.25,.75,a);
    }else if(m==11){
        c*=.49+.38*b+.29*a;
        c+=pal*fr*.14+frost*.13*edge;
    }
    if(Palette.w==193. && (m==21 || m==29)){
        float v=st.x;
        float flame=field(vec3(local.xz*7.,8.17*local.y-2.66*t)+vec3(1.3*b,1.23*a,1.72*f));
        float cut=flame*.64+.21*b+.15*a-.33*v;
        float hot=smoothstep(.03,.58,cut+.21*(1.-v));
        vec3 coal=mix(vec3(.59,.014,.012),vec3(1.,.183,.009),smoothstep(.16,.68,hot));
        vec3 core=mix(coal,vec3(1.,.804,.179),smoothstep(.58,.99,hot));
        c=mix(c,core,m==21?.68:.83);
        opacity=(m==21?.88:.72)*smoothstep(.05,.32,cut+.086)*smoothstep(0.,.09,v)*(1.-smoothstep(.67,1.,v));
    }
    if(Palette.w==192. && m==30){
        float film=field(vec3(5.61*local.xz,7.82*local.y-1.64*t)+vec3(1.26*b,.52*t,1.6*a));
        float streak=smoothstep(.39,.79,film+.13*f);
        c=mix(vec3(.217,.031,.33),vec3(.384,1.,.058),streak)+.26*fr*source;
        opacity=(.086+.49*streak)*smoothstep(.0,.24,st.x)*(1.-smoothstep(.62,1.,st.x));
    }
    c+=mix(pal,frost,.41)*rim*.82;
    c+=pal*(.044+.061*flare)*smoothstep(.67,1.,f);
    // Keep saturated cores even when multiple glints coincide.
    vec3 over=max(c-.82,vec3(0.));
    c=min(c,vec3(.82))+.18*(1.-exp(-over*5.5));
    vec2 aim=(coords-.5)*vec2(Canvas.x/Canvas.y,1.);
    float mask=1.-Canvas.w*(1.-smoothstep(.047,.244,length(aim)))*.983;
    alpha*=opacity*Drama.w*mask*smoothstep(.42,1.21,d);
    if(alpha<.034)discard;
    fragColor=vec4(c,min(1.,alpha));
}
