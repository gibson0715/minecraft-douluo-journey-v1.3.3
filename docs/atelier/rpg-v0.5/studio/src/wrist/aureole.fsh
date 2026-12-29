#version 150
// One narrow annular strip. The edge, filigree and penumbra are functions of
// polar coordinates; there is no sprite sheet, colour key or per-ring texture.
in vec2 glyph;                   // motif index, distance from the middle of the band
flat in int tone;
flat in vec3 spec;               // excitation, outside clearance, opacity
flat in vec2 scroll;             // counter-rotating tracer, phase of the pulse
out vec4 fragColor;
const float TAU=6.2831853072;

float sat(float x){return clamp(x,0.,1.);}
float repeatDist(float x){return abs(fract(x+.5)-.5);}
float hair(float d,float w,float aa){
    return (1.-smoothstep(max(0.,w-aa),w+aa,abs(d)))*min(1.,1.4*w/aa);
}
float haze(float d,float b){return exp2(-abs(d)*b);}
float iris(float x,float y,float wing,float aa){
    float k=abs(x*wing)+abs(y);
    return max(hair(k-1.,.092,aa),hair(k-.53,.083,aa));
}
void main(){
    float u=glyph.x,y=glyph.y;
    float dx=clamp(.56*fwidth(u),.001,.25);
    float dy=clamp(.52*fwidth(y),.015,2.25);
    float pulse=spec.x, expansion=spec.y;
    float x=repeatDist(u),x2=repeatDist(u-.5), ax=repeatDist(2.*u)*.5;
    float height=.90+.10*cos(TAU*(u+scroll.y));
    float principal=step(0.,cos(3.14159265*u));
    float x3=repeatDist(3.*u)/3.;
    float outside=max(0.,y-.63);
    bool ink=tone==4;

    // Six grades share a bright cut edge but retain different colour in the shadow.
    vec3 shade,body,tip;
    if(tone==1){shade=vec3(.32,.51,.69);body=vec3(.86,.96,1.);tip=vec3(1.);}
    else if(tone==2){shade=vec3(.71,.22,.003);body=vec3(1.,.81,.025);tip=vec3(1.,1.,.55);}
    else if(tone==3){shade=vec3(.33,.005,.68);body=vec3(.78,.105,1.);tip=vec3(1.,.64,1.);}
    else if(ink){shade=vec3(.008,.003,.026);body=vec3(.095,.041,.185);tip=vec3(.63,.51,.90);}
    else if(tone==5){shade=vec3(.45,.001,.029);body=vec3(1.,.043,.09);tip=vec3(1.,.57,.34);}
    else if(tone==6){shade=vec3(.86,.37,.018);body=vec3(1.,.78,.12);tip=vec3(1.,.982,.81);}
    else if(tone==7){shade=vec3(.48,.36,.16);body=vec3(1.,.925,.731);tip=vec3(.995,1.,.983);}
    else if(tone==8){shade=vec3(.58,.112,.126);body=vec3(1.,.61,.47);tip=vec3(1.,.912,.811);}
    else if(tone==9){shade=vec3(.231,.39,.006);body=vec3(.705,.911,.008);tip=vec3(.946,1.,.445);}
    else if(tone==11){shade=vec3(.061,.007,.14);body=vec3(.431,.081,.98);tip=vec3(.71,.64,1.);}
    else if(tone==12){
        float ember=.5+.5*cos(TAU*(3.*u-scroll.x+.066*y));
        shade=vec3(.42,.008,.006);
        body=mix(vec3(1.,.045,.006),vec3(1.,.356,.009),ember*.77);
        tip=mix(vec3(1.,.418,.014),vec3(1.,.884,.19),ember);
    }
    else {shade=vec3(.76,.127,.004);body=vec3(1.,.46,.008);tip=vec3(1.,.802,.083);}

    // Double chase, a row of moving beads and interlaced windows across the band.
    float hoop=max(hair(y-.77,.117,dy),hair(y+.71,.089,dy));
    float chase=repeatDist(4.*u+scroll.x);
    float key=hair(chase-.21,.048,dx*4.)*hair(y+.37,.16,dy);
    float tick=hair(repeatDist(10.*u-scroll.x),.165,dx*10.)*hair(y-1.075,.136,dy);
    float arch=abs(ax-.125)*6.6;
    float weave=hair(abs(y)-.81+arch,.093,dy+6.6*dx);
    float sash=1.-smoothstep(.51-dy,.85+dy,abs(y));
    float rim=hair(y-1.16,.036,dy);
    float leaf=iris(x,(y-.79)*(.85-.26*principal),9.5,.6*dy+9.*dx);
    float jewel=iris(x2,(y-.53)*.96,12.,dy+11.*dx);
    float inner=iris(x2,(y+.68)*.82,14.,dy+13.*dx);
    float barb=hair(abs(x-.105)*13.+(y-.6)*.79-.84,.094,dy+dx*12.)*
               smoothstep(.15,.59,y)*(1.-smoothstep(.10,.17,x));
    float floret=max(max(leaf,inner),max(jewel,barb));
    if(tone>=5){
        float crown=hair(y-1.66+abs(x-.112)*7.,.08,dy+dx*7.)*(1.-smoothstep(.17,.29,x));
        floret=max(floret,crown);
    }
    // A curved, split nib at the cardinal points. Heavy grades curl inward.
    float v=clamp((y+.07)/2.91,0.,1.);
    float twist=tone>=4?.044:.024;
    float arc=.129*(1.-v)*(1.-v)+.014+twist*sin(v*TAU);
    float hook=hair(x-arc,.009+.013*(1.-v),dx+.064*dy)*
               smoothstep(.12,.73,y)*(1.-smoothstep(2.33,2.95,y));
    float spear=hair(x*8.+abs(y-1.78)*.44-.58,.061,8.*dx+dy*.44)
                  *smoothstep(.20,.75,y);
    float wing=hair(x2*11.+abs(y+1.07)*1.09-.68,.083,10.*dx+dy);
    floret=max(floret,max(.93*hook,.88*wing));
    if(tone==4 || tone>=6)floret=max(floret,spear);
    float filament=max(max(key,tick),max(rim,weave));
    float cut=max(hoop,floret);
    float focus=.66+.34*height;
    float flame=max(hair(x,.019,dx),.73*hair(x3,.012,dx));
    float blade=max(.92*haze(x,24.),.69*haze(x3,33.));
    float reach=(1.78+4.97*expansion+1.17*pulse)*height;
    float shaft=max(haze(repeatDist(4.*u),26.)*.39,haze(repeatDist(8.*u+.13),32.)*.20);
    float rays=(.77*flame+.71*blade+.39*shaft)*exp2(-2.3*outside/reach)
               *(1.-smoothstep(.52*reach,reach,outside))*smoothstep(.03,.86,y);
    float mist=(.52*haze(x,12.)+.36*haze(x3,17.))*haze(outside,2.14/reach);
    float flare=pow(max(0.,1.-outside/reach),1.54)*haze(x3,55.);
    mist*=smoothstep(-.82,.95,y);
    rays=max(rays,.58*mist+.81*flare*smoothstep(-.61,.87,y))*(.87+.27*height);
    float sparkle=haze(ax,25.)*haze(y-.82,1.36);
    float glow=haze(y,1.48)*(.63+.22*height)+haze(y-.8,2.45)*.33
               +(.12+.17*expansion)*haze(y-1.,.584);
    float width=2.82+expansion*3.58+pulse*.88;
    float flank=mix(1.59,2.61,max(pulse,.21*expansion));
    float reachLimit=mix(1.71,width-.02,max(expansion,pulse));
    float feather=(1.-smoothstep(flank*.71,flank,-y))*(1.-smoothstep(.68*reachLimit,reachLimit,y));
    float coverage=max(sash*.64,max(cut,filament*.88));
    float bright=max(max(floret,.92*hoop),.60*filament);
    float opacity;
    vec3 rgb;
    if(ink){
        // True absorption. Keep the silhouette black even on pale stone, with
        // a narrow cool reflection to keep the engraving legible on a dark floor.
        float shadow=max(.96*sash,max(.74*glow,max(.97*rays,.85*coverage)));
        float tracer=max(.53*leaf,max(.47*hoop,max(.22*filament,.43*barb)));
        float prism=smoothstep(.8,1.,cos(TAU*(u+scroll.y)))*.3;
        float sheen=tracer*(.84+prism+.41*pulse)+.16*sparkle;
        rgb=mix(mix(shade,body,.11+.30*filament),tip,sat(sheen));
        rgb+=vec3(.18,.13,.30)*pulse*floret;
        opacity=sat(shadow+.12*sparkle+.13*glow+.18*floret);
    } else {
        float bloom=max(.44*glow,.79*rays);
        float light=sat(.10+.53*glow+.65*rays+.24*coverage+.22*pulse);
        rgb=mix(shade,body,light);
        rgb=mix(rgb,tip,sat(.86*bright+.17*sparkle+.09*pulse));
        rgb+=body*(.32*sparkle+.26*rays+.097*height)+tip*.14*mist;
        opacity=sat(max(coverage,bloom)+.24*glow+.26*sparkle+.20*rays+.06*pulse*glow);
    }
    // Small, low rays may cross the gap. Broad glow must leave a valley between equal grades.
    float air=mix(1.,.16+.77*floret+.39*flame,smoothstep(.84,1.28,abs(y))*(1.-max(expansion,pulse)));
    float a=opacity*feather*min(air,1.)*spec.z;
    if(a<.003)discard;
    fragColor=vec4(min(rgb,vec3(1.)),a*focus);
}
