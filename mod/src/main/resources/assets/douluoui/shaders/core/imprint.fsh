#version 150
// Post-impact floor lighting. All distances are fractions of a clipped cosmetic
// footprint. Neither the visual outline nor its timing is a hit telegraph.
in vec4 tint;
in vec2 p;
flat in ivec4 tattoo;
flat in int simple;
flat in int basic;
flat in float life;
flat in float seed;
out vec4 fragColor;
const float TAU=6.28318530718;
const vec3 gold=vec3(1.,.631,.129),ivory=vec3(1.,.948,.749);
const vec3 azure=vec3(.031,.341,.968),ice=vec3(.557,.928,1.);
const vec3 jade=vec3(.078,.876,.581),rose=vec3(1.,.289,.534);
const vec3 violet=vec3(.569,.16,1.),coal=vec3(.045,.036,.067);
float aa,vary,grain,flow,progress;
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float hash(vec2 a){
    vec3 q=fract(a.xyx*vec3(.1031,.103,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float noiseAt(vec2 x){
    vec2 i=floor(x),f=fract(x);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
vec2 rotate(vec2 q,float a){
    float c=cos(a),s=sin(a);
    return vec2(c*q.x+s*q.y,c*q.y-s*q.x);
}
float angle(vec2 q){return atan(q.y,q.x+.000007);}
float stroke(float d,float w){
    return (1.-smoothstep(max(0.,w-aa*.33),w+aa,abs(d)))*min(1.,1.9*w/aa);
}
float band(float d,float w,float blur){
    return 1.-smoothstep(w,w+blur+aa,abs(d));
}
float fill(float v){return 1.-smoothstep(-aa,aa,v);}
float taper(float x,float low,float high){
    return smoothstep(low-.03,low+.07,x)*(1.-smoothstep(high-.09,high+.03,x));
}
float triangle(float x){return abs(fract(x)-.5);}
vec2 fold(vec2 q,float count,float rot){
    float a=angle(q)+rot;
    a=(fract(a*count/TAU+.5)-.5)*(TAU/count);
    return length(q)*vec2(cos(a),sin(a));
}
float oval(vec2 q,vec2 scale){return length(q/scale)-1.;}
float lance(vec2 q,float span,float width){
    float u=abs(q.y/span);
    return abs(q.x)-width*(1.-u*u);
}
float segment(vec2 q,vec2 a,vec2 b){
    vec2 ab=b-a;
    return length(q-a-ab*clamp(dot(q-a,ab)/max(.00001,dot(ab,ab)),0.,1.));
}
vec4 dye(vec3 rim,vec3 heart,float bed,float line,float light){
    float k=sat(line*.66+light*.76);
    vec3 c=mix(rim,heart,k);
    c+=heart*(.26*light+.087*flow*line);
    return vec4(c,sat(bed*.69+line*.71+light*.78));
}
// Faults share two angular displacement frequencies. The secondary channel
// branches at a different distance on each face, rather than drawing a ring.
vec2 crack(vec2 q,float count,float turn,float width){
    float r=length(q);
    float a=angle(q)/TAU*count+turn;
    float m=floor(a+.5);
    float d=(fract(a+.5)-.5)*max(.089,r)*TAU/count;
    float bend=.084*(triangle(3.7*r+.33*m)-.25)+.064*vary+.033*(grain-.5);
    float split=.219*(triangle(2.73*r+.78*m)-.16)+.043*vary;
    float trail=taper(r,.067,.935-.11*sin(m*3.04+seed));
    float ridge=stroke(d+bend,width*(1.11-.52*r));
    float spur=stroke(d-bend*.66+split,width*.643)*taper(r,.204,.829);
    if(simple==0)spur=max(spur,.856*stroke(d+bend+.19*triangle(2.*r-.216*m),width*.511)*taper(r,.374,.792));
    return vec2(max(ridge,spur*.853),max(band(d+bend,width,.084),.54*spur))*trail;
}

vec4 hammer(vec2 q,int s){
    // Hammer face, scattered plates, helical cloak, detonation, directed
    // fracture, sweeping hammer, true form, star strike, rift and divine anvil.
    float r=length(q);
    if(s==3)q=rotate(q,1.77*r-1.36*progress);
    if(s==6)q=rotate(q,.68*r+.41);
    if(s==9)q.x+=.066*vary+.054*sin(12.*q.y);
    float arms=s==1?5.:s==2?6.:s==3?3.:s==4?11.:s==5?2.:s==6?4.:s==7?8.:s==8?5.:s==9?3.:9.;
    vec2 fissure=crack(q,arms,.12+.043*seed,s==9?.028:.019);
    vec2 h=abs(rotate(q,s==6?.777:.13));
    float plate=max(h.x-.267,max(h.y-.168,h.x+h.y-.361));
    if(s==7)plate=min(plate,max(h.x-.059,abs(q.y+.343)-.296));
    if(s==2 || s==8 || s==10){
        vec2 b=fold(q,arms,s==8?.94:.15);
        plate=b.x+(s==8?.68:.09)*abs(b.y)-(s==2?.526:s==8?.393:.489);
    }
    if(s==4)plate=r-.187-.073*vary;
    if(s==5 || s==9)plate=abs(q.x+.049*vary)-(.123+.047*sin(17.*q.y));
    float chipped=plate+.042*vary;
    float heat=1.-smoothstep(.17,.91,life);
    float face=stroke(chipped,.025);
    float trench=fill(chipped)*(.697+.153*grain);
    vec3 alloy=mix(vec3(.29,.123,.049),gold,.444+.47*heat);
    float rubble=fill(plate-.16+.16*vary+.067*grain);
    float rut=stroke(plate+.063+.027*vary,.007);
    float split=stroke(plate-.093+.069*vary,.009);
    if(s==1 || s==7)rut=max(rut,stroke(max(h.x-.134,h.y-.068),.017));
    if(s==2)rut=max(rut,stroke(length(q*vec2(1.13,.9))-.187,.019));
    if(s==4)split=max(split,stroke(fold(q,10.,1.151*r).x-.533,.013));
    if(s==5)split=max(split,stroke(triangle(q.y*2.39+.37*abs(q.x)),.049)*taper(abs(q.x),-.11,.411));
    if(s==8)rut=max(rut,stroke(length(rotate(q,.6)*vec2(.7,1.73))-.128,.049));
    vec4 c=dye(vec3(.071,.043,.053),alloy,
             trench+.61*fissure.y+.57*rubble,face*.85+fissure.x+.68*rut+.53*split,fissure.x*heat+.27*face);
    c.rgb+=ivory*.33*face*heat+.133*gold*split;
    c.rgb*=.54+.47*grain+.13*flow;
    return c;
}
vec4 lightning(vec2 q,int s,bool conductor){
    float r=length(q),x=q.x,y=q.y;
    float count=s==1?3.:s==2?2.:s==3?5.:s==4?6.:s==5?2.:s==6?4.:s==7?6.:s==8?7.:s==9?3.:9.;
    if(s==7)q.x=abs(q.x)-.319;
    if(s==5)q.x=abs(q.x)-.151-.163*y;
    if(s==9)q=rotate(q,.268*sin(5.*y));
    float arc=.102*vary+.097*(triangle(4.52*y+.31*seed)-.21);
    vec2 bolt=crack(q,count,.244+.236*seed+.062*sin(11.*life),.019);
    float trunk=(s==2 || s==5 || s==9)?stroke(q.x+arc,.022):0.;
    if(s==1 || s==6){
        float finger=abs(q.x+arc)-(s==1?.193:.182+.22*y);
        trunk=max(stroke(q.x+arc,.022),stroke(finger,.019))*taper(y,-.61,.741);
    }
    if(s==4){
        vec2 f=fract(q*3.+vec2(.5*floor(q.y*3.),0.))-.5;
        trunk=stroke(f.y+.28-.903*f.x*f.x,.053)*taper(r,.16,.684);
    }
    if(s==8)trunk=stroke(r*.53+.04*vary,.073);
    if(s==3)trunk=max(trunk,stroke(abs(x)+.46*abs(y)-.243+.047*vary,.016));
    if(s==7)trunk=max(trunk,stroke(abs(x)+.179*y*y-.275+.09*arc,.018)*taper(y,-.47,.71));
    if(s==9)trunk=max(trunk,stroke(abs(x)-.21-.133*sin(4.*y+life*3.)+.314*arc,.014));
    float thread=max(bolt.x,trunk);
    float haze=max(bolt.y,.39*trunk);
    if(simple==0 || conductor){
        vec2 forks=crack(q+vec2(.089,-.045),count*.73+1.72,-.21,.011);
        thread=max(thread,.713*forks.x);haze=max(haze,.59*forks.y);
    }
    if(conductor){
        vec2 branch=crack(rotate(q,.62*r+.704),count+3.,seed*.08,.012);
        float bridge=stroke(q.x-.197*sin(4.2*q.y+seed)-arc,.013);
        thread=max(thread,max(.783*branch.x,.83*bridge));
        haze=max(haze,.892*branch.y);
    }
    float surge=.651+.293*sin(31.*life-9.*r+2.*vary);
    return dye(vec3(.033,.256,.827),ice,.928*haze+.259*sat(.741-r),thread,thread*surge+.263*haze);
}
vec4 phoenix(vec2 q,int s){
    float r=length(q);
    // Feathers are continuous fluted plumes, with a cooling burn at the root.
    float fan=s==1?1.:s==2?4.:s==3?3.:s==4?8.:s==5?5.:s==6?1.:s==7?2.:s==8?10.:s==9?7.:6.;
    vec2 f=q;
    if(s==1 || s==6)f=vec2(.52+.51*q.y,q.x+.111*sin(q.y*4.+life*6.));
    else if(s==7 || s==3){
        f=vec2(abs(q.x),q.y+.247-.71*abs(q.x));
        f.y+=.243*sq(f.x)-.041*sin(17.*f.x+flow);
    }else{
        float curl=(s==4?.78:s==9?1.23:.27)*r;
        f=fold(q,fan,curl+float(s)*.27+life*.211);
        if(s==5)f.x-=.093;
    }
    float u=f.x;
    float shaft=f.y-(s==6?.271:s==1?.072:.106)*sin(4.07*u);
    shaft+=.142*vary+.019*sin(17.*f.x-8.*life+2.*grain);
    float breadth=(s==7?.382:s==1?.155:s==3?.415:.26)*(1.-.048*fan);
    float hot=.29+.49*flow-.117*vary+.29*sin(18.*u-13.*life);
    float width=breadth*max(.0,sin(3.16*clamp(u,0.,.995)))*(.736+.279*hot+.079*sin(31.*u+flow));
    if(s==1)width*=.74;
    if(s==3)width*=.683;
    float bare=abs(shaft+.031*vary)-width;
    float cover=band(max(bare,.0),.001,.086)*taper(u,-.062,.962);
    float vanes=triangle(13.*u-3.11*abs(shaft)+.141*grain-2.04*life);
    float nib=stroke(shaft+.022*vary,.019)*taper(u,-.07,.913);
    float charred=stroke(bare-.018,.017)*taper(u,-.08,.903);
    if(s==3)nib=max(nib,stroke(q.x+.047*vary,.041)*taper(q.y,-.528,.547));
    float ribs=stroke(vanes,.067)*cover;
    float cool=smoothstep(.36,1.,life);
    float heat=sat((.293+.246*flow+.207*grain+.132*hot)*cover+.467*nib+.288*ribs);
    vec3 flame=mix(vec3(.155,.018,.029),vec3(1.,.172,.023),smoothstep(.13,.577,heat));
    flame=mix(flame,vec3(1.,.856,.214),smoothstep(.53,.94,heat));
    flame=mix(flame,vec3(.109,.061,.069),cool*(.73+.17*grain));
    float root=1.-smoothstep(.23,.86,r+.159*vary);
    if(s==7){
        // Three long tail plumes and a bent crest remain legible even
        // where the outer flight feathers cool into a darker silhouette.
        float axis=q.x+.044*sin(5.41*q.y+1.93*life)+.021*vary;
        float tail=min(abs(axis+.06*sin(7.1*q.y)),abs(abs(axis)+.44*q.y+.037*sin(9.12*q.y)-.026));
        float plume=band(tail,.015,.063)*taper(q.y,-.89+.51*abs(q.x),-.089);
        float keel=abs(axis+.081*sin(q.y*6.13))-.048*(1.-q.y);
        float plumeLight=max(.777*stroke(keel,.009),stroke(tail,.013)*plume);
        float fireCrest=abs(axis+.137*sin(6.7*q.y))-.216*q.y;
        float crown=stroke(fireCrest,.017)*taper(q.y,.036,.617);
        float spine=fill(keel)*taper(q.y,-.241,.723);
        float plumeAlpha=sat(.974*plume+spine+.794*crown);
        cover=max(cover,plumeAlpha);
        vec3 cinder=mix(vec3(.831,.152,.033),vec3(1.,.913,.443),plumeLight+.243*flow);
        flame=mix(flame,cinder,plumeAlpha*(1.-.739*cool));
    }
    flame+=vec3(.48,.088,.011)*charred*(1.-cool);
    return vec4(flame,sat(.947*cover+.75*nib+.473*root+.491*charred));
}

vec4 beast(vec2 q,int s,bool ghost){
    float r=length(q),n=float(s);
    // Ice-white tiger stripes have broad pads. The lynx leaves long violet
    // scratches which separate into shadows on either side of a dash.
    if(ghost){
        q=rotate(q,s==2?-.71:s==3?.536:s==6?.373:s==9?-.431:s==10?.47:0.);
        if(s==4 || s==8)q.x+=.085*sin(6.*q.y-.8*life);
    }else{
        q=rotate(q,s==1?.316:s==3?-.371:s==6?.811:s==9?.528:0.);
        if(s==1 || s==4 || s==7)q.y-=.111;
        if(s==5 || s==9)q.x+=.159*sin(5.*q.y+2.87*life);
    }
    float d=q.x+.216*sq(q.y)-.107+.044*vary;
    if(ghost && (s==4 || s==5 || s==7 || s==10))d=abs(q.x)-.274+q.y*.21;
    if(!ghost && (s==2 || s==5 || s==9 || s==10))d=abs(q.x)-.38+.359*sq(q.y);
    if(s==3)d+=.263*q.y;
    if(s==8)d+=.181*sin(6.*q.y+3.*life);
    if(s==6)d-=.24*sin(2.8*q.y);
    float spacing=(ghost?.091:.137)+.011*mod(n,4.);
    float id=floor(d/spacing+.5);
    float claw=d-spacing*id+(.019+.011*sin(n)) *id*q.y;
    float count=ghost?(s==2?3.:s==9?4.:1.):(s==4?3.:2.);
    float len=.81-.085*abs(id)-.093*sin(id+n);
    float travel=taper(q.y,-len+.042*n*.1,len);
    float allowed=step(abs(id),count)*travel;
    float pad=band(claw,.012,ghost?.046:.074)*allowed;
    float gash=stroke(claw,(ghost?.012:.024)*max(.18,1.-abs(q.y)))*allowed;
    float ledge=stroke(claw+.019,.008)*allowed;
    if(!ghost && (s==3 || s==7)){
        float paw=oval(q+vec2(.0,.317),vec2(.224,.149));
        float toes=length(vec2(abs(abs(q.x)-.184)-.089,q.y-.009+.134*abs(q.x)))-.073;
        float track=min(paw*.142,toes);
        pad=max(pad,fill(track));
        ledge=max(ledge,stroke(track,.009));
        gash*=smoothstep(.03,.254,q.y);
    }
    if(!ghost && (s==2 || s==5 || s==10)){
        float stripe=stroke(abs(q.y+.361*abs(q.x))-.167,.014)*taper(abs(q.x),.071,.687);
        gash=max(gash,stripe);
        ledge=max(ledge,stroke(abs(q.x)-.23+.693*sq(q.y-.225),.021));
    }
    if(!ghost && (s==4 || s==9)){
        vec2 shock=crack(q,5.,.33,.012);
        pad=max(pad,.833*shock.y);
        ledge=max(ledge,shock.x);
    }
    if(ghost && (s==2 || s==7 || s==10)){
        float other=stroke(triangle((q.y-.34*q.x*q.x)*8.),.073)*taper(abs(q.y),-.17,.406);
        gash=max(gash,other*.71);
        pad=max(pad,band(q.y,.042,.24)*.29);
    }
    if(ghost && (s==5 || s==6 || s==8)){
        float echo=stroke(abs(d)-.315+.073*sin(r*8.),.007);
        gash=max(gash,.72*echo);
    }
    if(!ghost && s==1){
        float shaft=abs(q.x-.094*q.y)-.083+.061*sq(q.y);
        pad=max(.51*pad,.827*band(shaft,.031,.082));
        ledge=max(.33*ledge,stroke(shaft,.014));
        gash=max(gash,stroke(q.x-.094*q.y,.019));
    }
    if(!ghost && (s==7 || s==10)){
        float brow=abs(q.y)-.121+.134*abs(q.x);
        float roar=stroke(brow,.012)*taper(abs(q.x),.01,.377);
        gash=max(gash,roar);
        if(s==10){
            float wave=stroke(triangle((q.y+.41*q.x*q.x)*3.7),.054);
            ledge=max(ledge,.793*wave);
        }
    }
    if(ghost && (s==1 || s==3)){
        float cut=s==1?q.x:-.973*q.x+q.y;
        gash=max(gash,stroke(cut-.16*q.y,.021));
    }
    if(ghost && s==9){
        vec2 f=fold(q,9.,.521*r+.17*life);
        gash=max(gash,stroke(f.y,.011)*taper(r,.117,.784));
    }
    if(ghost && s==10){
        float fangs=abs(q.x)-.349+.277*sq(q.y);
        ledge=max(ledge,stroke(fangs,.027));
    }
    vec3 pale=ghost?vec3(.88,.59,1.):ivory;
    if(ghost && s==10 && q.x<0.)pale=ivory;
    return dye(ghost?vec3(.256,.039,.573):vec3(.333,.207,.102),pale,
               pad+.12*grain*(1.-r),.82*gash+.25*ledge,ledge+.244*gash);
}

vec4 sword(vec2 q,int s){
    float r=length(q);
    vec2 v=q;
    if(s==1)v=rotate(q,1.271);
    if(s==4 || s==5 || s==6 || s==10){
        float blades=s==4?5.:s==5?4.:s==6?13.:7.;
        vec2 f=fold(q,blades,s==6?.583*r-.84*life:s==5?.785:.114*float(s));
        v=f.yx;
    }
    if(s==8)v=rotate(q,1.233);
    float curve=s==1?.493:s==3?.054:s==8?.288:s==9?.59:.023;
    float cut=v.x-curve*(v.y*v.y-.239)+.009*vary;
    if(s==2)cut=min(abs(cut),abs(.861*v.x-.51*v.y));
    if(s==9)cut=abs(q.x)-(.051+.407*q.y*q.y);
    if(s==7)cut=abs(cut)-.033;
    if(s==3)cut+=.036*sin(v.y*5.21+1.36*life);
    float width=(s==8?.042:s==7?.029:.018)*max(.21,1.-r*r);
    float shadow=band(cut,.023,.06),blade=stroke(cut,width);
    float glint=stroke(cut+width+.013,.006);
    float flash=exp(-63.*sq(v.y-.98*progress+.27));
    float flashSide=stroke(abs(cut)-.032-.04*flow,.007)*taper(v.y,-.449,.694);
    glint=max(glint,.79*flashSide);
    float sliver=stroke(cut-.117*sin(17.*v.y+seed)*(.47+grain),.007)*taper(v.y,-.29,.463);
    glint=max(glint,.77*sliver);
    if(s==4 || s==10)glint=max(glint,stroke(abs(v.x)-.227*v.y*(.751-v.y),.008)*taper(v.y,.019,.762));
    if(s==8 || s==5)glint=max(glint,.526*crack(q,6.,.17,.012).x);
    if(s==7)glint=max(glint,stroke(q.y+.46,.016)*taper(abs(q.x),-.15,.22));
    vec3 steel=s==9 && q.x<0.?vec3(.971,.594,.183):ice;
    return dye(vec3(.026,.149,.333),steel,shadow+.17*glint,
               blade*.735+glint*.8,glint*.821+blade*(.251+.61*flash));
}

vec4 angel(vec2 q,int s){
    float x=abs(q.x),y=q.y;
    float rise=s==1?-.36:s==2?.793:s==6?.066:s==9?-.26:s==7?.68:.405;
    float wingCurve=y-.506*sq(x)-rise*x+.126+.034*vary;
    float rank=clamp(floor((wingCurve+.193)/.273+.5),-1.,1.);
    float rib=wingCurve+.193-.273*rank;
    float span=.769+.122*rank-.056*float(s%3);
    float u=x/span;
    float shaft=max(.013,.109*max(0.,sin(u*3.141592)));
    float width=shaft+.034*fract(u*7.74-2.57*rib);
    float openWing=s==2 || s==9 ? 1.-step(.01,abs(rank)):1.;
    float wedge=fill(abs(rib)-width)*taper(u,.068,1.)*openWing;
    float feather=stroke(triangle(7.21*u-2.72*abs(rib)+.217*flow),.089);
    float cut=stroke(rib,.018)*wedge;
    float blade=stroke(q.x,.021)*taper(y,-.748,.766);
    if(s==4 || s==8)blade=max(blade,stroke(x+.53*abs(y)-.465,.016));
    if(s==5 || s==10)blade=max(blade,stroke(y+.438,.022)*taper(x,-.12,.342));
    if(s==3)blade=max(blade,stroke(x-.34*y,.013));
    if(s==1)blade=stroke(y+.18-.51*x*x,.021);
    if(s==6)blade=stroke(abs(y)-.359*x,.017);
    if(s==7 || s==9 || s==10)blade=max(blade,stroke(x+.186*abs(y)-.103,.014));
    if(s==8 || s==10)blade=max(blade,stroke(fold(q,6.,.519).y,.007)*taper(length(q),.189,.681));
    float plume=stroke(abs(rib)-width,.007)*taper(u,.117,1.)*openWing;
    vec4 c=dye(vec3(.846,.416,.044),ivory,wedge*(.81+.33*feather)+.237*plume,
               max(cut,blade)+.45*feather*wedge,.536*cut+.736*blade+.413*plume);
    c.rgb=mix(c.rgb,ivory,.24*wedge*flow);
    return c;
}

vec4 grass(vec2 q,int s){
    float x=q.x,y=q.y,r=length(q);
    float n=float(s);
    vec2 b=q;
    if(s==10){
        // A tuft grows from a single rooted sheath. Diverging offsets and
        // heights prevent a radial rosette from reading as a second flower.
        float t=sat((y+.739)*.638);
        float spacing=.039+.19*sqrt(t)+.082*sin(3.91*t);
        float bend=x+.091*sin(5.629*y+1.71*life)+.019*flow;
        float rank=floor(bend/spacing+.5);
        float len=.784-.069*sq(rank)+.183*sin(5.14*rank);
        float swing=.054*sin(6.67*y+rank*1.31+.73*life)*t;
        float local=bend-rank*spacing+swing;
        float span=min(spacing*.49-abs(swing),(.026+.065*taper(y,-.59,len))*(1.-.79*sq(y)));
        float blade=fill(abs(local)-span)*taper(y,-.758,len)*step(abs(rank),3.);
        float ridge=stroke(local,.011);
        float rib=stroke(local-.048+.023*sin(7.14*y),.006);
        float curl=stroke(abs(x)-.617+.931*sq(y+.12)+.117*sin(5.17*y+3.*life),.013)*taper(y,-.74,.641);
        vec4 stem=dye(vec3(.031,.186,.694),ice,.979*blade,.63*rib*blade+.337*blade,.762*curl);
        stem.rgb=mix(stem.rgb,gold,ridge*blade);
        stem.a=max(stem.a,.943*ridge*blade);
        return stem;
    }
    if(s==2 || s==4 || s==5){
        b=fold(q,s==2?8.:s==4?9.:5.,(s==4?.137:.473)*r+.087*life).yx;
        if(s==5)b.y-=.184;
    }
    float twist=s==1?.307:s==3?.031:s==8?.244:s==9?.41:.111;
    float vine=b.x+twist*sin((s==9?7.11:5.86)*b.y+1.28*progress+.346*n)+.017*vary;
    if(s==1 || s==9)vine=abs(b.x)-twist*(.69+.442*sin(8.*y-1.387*life));
    float leaf=fill(abs(vine)-(.072+.036*sin(6.*b.y))*max(.063,1.-.88*r));
    float mid=stroke(vine,.013);
    float curl=stroke(abs(vine)-.091+.058*r,.008);
    if(s==3)mid=max(mid,stroke(abs(q.x)-.321*(.662-abs(q.y-.136)),.009));
    if(s==8 || s==9)curl=max(curl,stroke(triangle(8.*b.y+1.287*abs(vine)),.052)*taper(abs(vine),-.097,.093));
    if(s==5)mid=max(mid,stroke(abs(b.x)-.35*(.631-abs(b.y)),.01));
    if(s==4)curl=max(curl,stroke(triangle(r*4.-.44*abs(vine)),.051));
    vec3 sap=(s==8 || s==9)?vec3(.023,.534,.462):vec3(.013,.294,.887);
    vec4 c=dye(sap,ice,.922*leaf+.177*curl,.61*curl+.387*leaf,.31*curl);
    c.rgb=mix(c.rgb,gold,mid*.949);
    c.a=max(c.a,.944*mid);
    if(s==2){
        float vein=stroke(b.x-.021*sin(11.*b.y),.007)*taper(b.y,.086,.64);
        c.rgb=mix(c.rgb,ice,.417*vein);c.a=max(c.a,.51*vein);
    }
    if(s==2 || s==5){
        float branch=b.x+.057*sin(7.21*b.y+seed)+.062*sq(b.y)+.03;
        float sprout=.047*sin(5.07*b.y);
        float blade=fill(abs(branch)-sprout)*taper(b.y,.151,.69);
        c.rgb=mix(c.rgb,azure,.474*blade);
        c.a=max(c.a,.751*blade);
    }
    if(s==3){
        float tip=abs(x)-(.143-.329*abs(y-.314));
        float spear=fill(tip);
        float haft=stroke(x,.021)*taper(y,-.739,.721);
        c.rgb=mix(c.rgb,gold,max(.891*spear,haft));
        c.a=max(c.a,max(spear,haft));
    }
    if(s==6){
        vec2 cut=crack(q,8.,.14,.013);
        float mirror=max(abs(x)*.911+.061*abs(y),.51*abs(x)+.74*abs(y));
        float plate=fill(mirror-.527);
        c=dye(vec3(.464,.023,.122),vec3(1.,.692,.763),
              plate*(.78+.21*flow),cut.x*plate,stroke(mirror-.527,.02));
    }
    if(s==7){
        float pulse=stroke(triangle((r+.062*sin(angle(q)*3.+seed))*3.9-2.434*life),.067);
        float body=oval(vec2(x-.063*sin(5.*y),y-.188),vec2(.213,.492))*.181;
        float trail=band(y+.173*sin(6.*x),.039,.217);
        float splash=stroke(body,.011);
        vec2 side=rotate(vec2(abs(x)-.264,y-.129),-1.13);
        float cheek=fill(lance(side,.172,.067));
        c=dye(vec3(.423,.017,.118),vec3(1.,.262,.334),.71*trail+.723*fill(body),.723*pulse,splash);
        c.rgb=mix(c.rgb,vec3(.064,.196,.348),.673*fill(body));
        c.rgb=mix(c.rgb,ice,.55*cheek);
        c.a=max(c.a,cheek);
        float fluke=abs(y+.246-.581*abs(x)+.193*x*x);
        float fin=band(fluke,.043,.107)*taper(abs(x),.051,.612);
        float crest=stroke(fluke,.014)*taper(abs(x),.026,.676);
        c.rgb=mix(c.rgb,mix(azure,ice,.752*crest),.851*fin);
        c.a=max(c.a,.769*fin);
    }
    return c;
}

vec4 venom(vec2 q,int s){
    float r=length(q),x=q.x,y=q.y;
    float pool=r+.14*vary+.046*sin(7.*angle(q)+flow);
    float d=x-.254*sin(4.91*y+.36*float(s)-1.74*life);
    float line=abs(d);
    if(s==1)line=abs(abs(x)-.192+.173*y*y);
    if(s==3 || s==7)line=abs(abs(x)-.113-.427*(.5+.5*y));
    if(s==4 || s==10)line=abs(pool-(s==4?.51:.386));
    if(s==5 || s==8)line=abs(fold(q,s==5?6.:8.,.34).x-.446);
    if(s==9)line=abs(x+.056*vary);
    float scales=stroke(triangle(7.*y+3.*sq(triangle(x*5.))),.098);
    float acid=band(line+.071*vary,.044,.188);
    if(s==2 || s==6 || s==10)acid=max(acid,sat(1.23-1.55*pool));
    float bubbles=stroke(acid-.55+.093*grain,.093);
    if(s==2 || s==10)bubbles=max(bubbles,.542*stroke(pool+.16*flow-.433,.014));
    if(s==1 || s==5 || s==8)bubbles=max(bubbles,stroke(abs(x)-.217+.414*y*y,.016));
    if(s==6){
        vec2 f=fold(q,3.,.864*r-.374*life);
        float coil=stroke(f.y+.371*(f.x-.151),.021);
        acid=max(acid,.632*band(f.y,.031,.112));
        bubbles=max(bubbles,coil);
    }
    if(s==8 || s==10){
        float freeze=stroke(triangle(q.y*4.+.317*abs(q.x)),.048);
        if(s==8)bubbles=max(bubbles,freeze*acid);
        else bubbles=max(bubbles,stroke(fold(q,7.,r*1.27).y,.012)*taper(r,.083,.674));
    }
    vec3 liquid=s==7?violet:s==8?ice:vec3(.61,1.,.227);
    vec3 base=s==7?vec3(.217,.016,.361):vec3(.013,.271,.126);
    return dye(base,liquid,acid+.18*scales,.636*scales*acid+bubbles,acid*(.14+.317*flow));
}

vec4 chrysanthemum(vec2 q,int s){
    float r=length(q);
    float rays=s==1?7.:s==2?10.:s==3?13.:s==4?16.:s==5?6.:s==6?9.:s==7?19.:s==8?12.:s==9?8.:21.;
    vec2 ray=fold(q,rays,.12*float(s)+r*(s==8?1.37:.379)-life*.185);
    float width=1.711/rays;
    // Fold onto the longitudinal axis: a curled tongue with a rounded lip.
    float lengthVar=.86+.19*sin(floor(angle(q)*rays/TAU+.5)*3.11+float(s));
    float petal=lance(ray.yx-vec2(.0,.441*lengthVar),.391*lengthVar,width);
    float floret=fill(petal+.009*vary);
    float lip=stroke(petal,.008);
    float rib=stroke(ray.y,.009)*taper(ray.x,.13,.817*lengthVar);
    float disk=1.-smoothstep(.073,.283,r+.057*vary);
    if(s==5)lip=max(lip,crack(q,6.,.361,.011).x);
    if(s==9)rib=max(rib,stroke(q.x,.016));
    if(s==1){
        float spit=abs(q.x+.094*floor(q.y*4.));
        lip=stroke(spit,.012);
        floret=band(spit,.017,.05);
    }
    if(s==6)floret*=smoothstep(-.341,.127,q.y);
    if(s==3 || s==7 || s==10)rib=max(rib,stroke(fold(q,rays*.526,r*1.19).y,.011)*taper(r,.029,.459));
    vec3 stem=s==5?vec3(.065,.471,.911):s==9 && q.x<0.?vec3(.427,.057,.697):vec3(.804,.268,.03);
    vec3 pollen=s==5?ice:s==9 && q.x<0.?vec3(.909,.687,1.):ivory;
    vec4 c=dye(stem,pollen,floret*.86+.26*(1.-r),lip+.621*rib,.47*rib+.19*flow*floret);
    c.rgb=mix(c.rgb,s==5?ice:gold,disk*(.4+.311*grain));c.a+=.27*disk;
    return c;
}

vec4 spider(vec2 q,int s){
    if(s==8)q.x=abs(q.x)-.336;
    float r=length(q);
    float arms=s==1?6.:s==3?10.:s==4?5.:s==7?7.:8.;
    vec2 b=fold(q,arms,.09*float(s)+.12*r);
    float tension=b.x-.273*abs(b.y)+.179*b.y*b.y;
    float thread=stroke(b.y,.014);
    float crossbar=stroke(triangle((s==1?6.:4.)*tension+.04*flow),.063);
    float fang=stroke(abs(q.x)-.206+.451*sq(q.y-.229),.022);
    if(s==2 || s==6 || s==7){
        thread=max(fang,.32*thread);
        crossbar*=s==2?.216:.439;
    }
    if(s==5 || s==9)crossbar=max(.683*crossbar,stroke(r+.16*vary-.362,.028));
    if(s==10){
        thread=stroke(abs(q.x)-.497+.873*sq(q.y+.093),.038);
        crossbar=.31*crossbar+stroke(q.y+.41*q.x,.016);
    }
    vec3 web=s==7 || s==10?vec3(1.,.167,.339):vec3(.861,.536,1.);
    vec3 pool=s==5?vec3(.153,.49,.21):vec3(.244,.018,.347);
    float silk=band(b.y,.013,.048)*.41;
    if(s==3 || s==4 || s==8)thread=max(thread,stroke(abs(b.y)-.044+.04*vary,.008));
    if(s==6 || s==7)thread=max(thread,stroke(abs(q.x)-.431+.523*sq(q.y-.117),.013));
    return dye(pool,web,.612*sat(1.-r+.34*vary)+silk,thread+.881*crossbar,.476*thread+.311*crossbar);
}

vec4 shade(vec2 q,int s){
    // Long fingers taper unevenly. Lower grades drag a single claw or a
    // broken shadow across the floor. Aerial mist never reaches this branch.
    float x=q.x,y=q.y,r=length(q);
    if(s==8 || s==9)x=abs(x)-.317;
    if(s==2 || s==3)x+=.26*sin(3.*y-.59*life+.4*float(s));
    if(s==4 || s==6 || s==10)x=abs(x)-.402+.09*sq(y);
    float gap=s==1?.092:s==5?.161:s==7?.147:.124;
    float lean=x-.122*y-.106*sq(y)+.096*vary;
    if(s==1 || s==7)lean+=.126*sin(y*5.73-life*3.41);
    if(s==4 || s==9)lean-=.121*y;
    float finger=floor(lean/gap+.5);
    float len=.851-.083*sq(finger)+.061*cos(7.33*finger+float(s));
    float tip=abs(lean-gap*finger)-gap*.271*sat(1.26-y/max(.08,len));
    float hand=fill(tip)*taper(y,-.095,len)*step(abs(finger),2.);
    float palm=fill(.24*oval(vec2(x+.037,y+.19),vec2(gap*2.49,.291))+.073*vary);
    if(s==2 || s==3)hand*=.73;
    if(s==4 || s==6)palm=max(palm,band(x+vary*.143,.026,.161));
    float haze=band(x+.161*sin(5.*y+flow),.068,.292)*(.36+.46*grain);
    float claw=stroke(tip,.008)*taper(y,.061,len)*step(abs(finger),2.);
    float core=max(palm,hand);
    float knuckle=abs(x+.019)-(.172+.04*vary)+.533*sq(y+.24);
    float tendon=stroke(knuckle,.009)*taper(y,-.56,.08);
    if(s==2 || s==4 || s==8)tendon=max(tendon,stroke(x+.076*sin(9.*y+flow),.013));
    if(s==5 || s==7 || s==10)tendon=max(tendon,stroke(lean-gap*finger,.006)*core);
    if(s==1 || s==3){
        palm*=.29;
        core=max(hand,palm);
        claw=max(claw,stroke(x+.092*sin(4.33*y),.013)*taper(y,-.751,.24));
    }
    if(s==6 || s==9){
        float gate=abs(x)-.243+.54*sq(y+.03);
        haze=max(haze,.81*band(gate,.013,.107));
        claw=max(claw,stroke(gate,.015));
        if(s==9)claw=max(claw,stroke(abs(q.x)+.563*abs(y)-.519,.012));
    }
    if(s==10)claw=max(claw,stroke(triangle((abs(y)+.51*abs(q.x))*3.11),.057)*core);
    claw=max(claw,tendon*.693);
    return dye(vec3(.046,.009,.103),vec3(.713,.398,.997),
               core+.631*haze,.339*core+.861*claw,claw*.683+.021*flow);
}

vec4 tower(vec2 q,int s){
    // Six blessings have six different crystal cuts. The revealed pagoda
    // casts a stepped projection through the refraction fan of each tier.
    float r=length(q),n=float(s);
    float sides=s==1?4.:s==2?3.:s==3?6.:s==4?7.:s==5?5.:s==6?8.:(s==8 || s==9)?9.:7.;
    float turn=s==1?.786:s==2?-.522:s==3?.521:s==5?.323:.249+.074*n;
    vec2 prism=fold(q,sides,turn);
    float face=prism.x+.071*abs(prism.y);
    float edge=face+.76*abs(prism.y);
    float splitDist=prism.y-.173*(prism.x-.142);
    float beam=band(splitDist,.012,.034+.174*abs(prism.x))*taper(prism.x,.063,.938);
    float ray=stroke(splitDist+.036+.054*flow,.01)*taper(prism.x,.22,.838);
    float ring=.468+.061*progress;
    float panel=fill(face-ring)*smoothstep(.083,.397,face+.063*flow);
    float ridge=stroke(face-ring,.019)+.72*stroke(edge-.247,.013);
    float caustic=stroke(edge+.087*life-.444,.012);
    float pane=fill(edge-.353)*(.54+.46*flow);
    if(s==2 || s==5){
        float cut=abs(q.x)-.128+.369*q.y;
        if(s==5)cut+=.373*abs(q.y)-.064;
        panel=max(panel,.641*band(cut,.017,.132));
        ray=max(ray,stroke(cut,.021)*taper(q.y,-.62,.611));
    }
    if(s==3 || s==6 || s==8 || s==9){
        vec2 pane2=fold(q,sides,turn+3.14159/sides);
        float inner=pane2.x+.219*abs(pane2.y);
        ridge=max(ridge,stroke(inner-.396,.011));
        pane=max(pane,.59*fill(inner-.366));
    }
    if(s==8){
        float plate=max(abs(q.x),.704*abs(q.y)+.496*abs(q.x))-.386;
        ridge=max(ridge,stroke(plate,.017));
        pane=max(pane,.697*fill(plate));
    }
    if(s==9)ray=max(ray,stroke(abs(q.x)+.127*abs(q.y)-.139,.018));
    if(s==10){
        float halo=stroke(prism.x+.051*abs(prism.y)-.692,.017);
        ray=max(ray,halo);
        ray=max(ray,stroke(prism.y,.012)*taper(prism.x,.274,.816));
    }
    float hue=clamp((.84*prism.y+.217*(face-.118))*3.13+.176*life,.0,1.);
    vec3 spectrum=.582+.418*cos(vec3(0.,2.094,4.189)+6.283*hue);
    vec3 color=mix(tint.rgb,spectrum,s<=6?.177:.837);
    if(s==4 || s==7 || s==10){
        float height=(q.y+.56)*5.71;
        float tier=floor(height),u=fract(height);
        float width=.426-.048*tier;
        float eave=.076+.541*sq(abs(q.x)/max(.12,width));
        float limit=taper(height,.011,6.992)*taper(abs(q.x),-.1,width);
        float roof=stroke((u-eave)*.17,.012)*limit;
        float window=band(abs(q.x)-.51*width,.013,.046)*limit;
        float wall=stroke(abs(q.x)-width*.71,.011)*limit;
        float plinth=stroke(q.y+.617,.023)*taper(abs(q.x),-.1,.483);
        pane=max(pane,.67*limit+.324*window);
        panel*=1.-.53*limit;
        ridge*=.41;
        ray*=.73;
        beam*=.901;
        caustic=max(max(wall,plinth),roof);
        color=mix(color,ice,.527*limit);
    }
    vec4 c=dye(color*.847,mix(color,ivory,.63),.753*panel+.731*beam+.672*pane,
               .8*ridge+ray,.373*ridge+.776*caustic);
    c.rgb=mix(c.rgb,spectrum,.549*beam*(s<=6?.36:1.));
    return c;
}

vec4 blossom(vec2 q,int s){
    // Branching calyx, paired jade leaves and a blush of nine stamens.
    float x=q.x,y=q.y,r=length(q);
    float n=float(s);
    if(s==1 || s==3 || s==7)q.x+=.096*sin(6.*y+n+.817*life);
    if(s==4 || s==8 || s==10)q.x=abs(x)-.274;
    if(s==1 || s==4)q.y-=.178;
    if(s==7 || s==8)q=rotate(q,.641*life+.356*r);
    int count=s==4 || s==10?5:s==7?6:9;
    vec2 petal=fold(q,float(count),.099*n+.24*r);
    float l=.238+.114*progress;
    if(s==1 || s==4 || s==7)l*=.785;
    float d=oval(petal-vec2(l,0.),vec2(l*.881,.121))*.119;
    d+=.018*sin(petal.y*33.)*smoothstep(.421,.728,r);
    float bloom=fill(d);
    float rim=stroke(d,.009);
    float stamen=stroke(petal.y,.009)*taper(petal.x,.027,l*1.1);
    float pollen=stroke(length(petal-vec2(.823*l,0.))-.024,.009);
    float bough=abs(x)-.437+.317*y*y+.037*sin(6.*y+n);
    if(s==1 || s==3 || s==7)bough=x-.314*sin(3.27*y+.31*n);
    if(s==4 || s==10)bough=abs(x)-.259+.129*sin(6.3*y);
    float vine=stroke(bough,.015)*taper(y,-.729,.66);
    float u=fract(y*2.114+.523)-.5;
    vec2 branch=rotate(vec2(abs(bough)-.095,u*.393-.045),.931);
    float leafShape=lance(branch,.181,.054);
    float leaf=fill(leafShape)*taper(y,-.806,.689);
    float mid=stroke(branch.x,.007)*leaf;
    float dew=stroke(length(rotate(vec2(abs(bough)-.162,u*.421-.077),.92))-.036,.008)*leaf;
    if(s==2 || s==5 || s==9){
        float stem=abs(x)-.611+.715*sq(y+.169);
        vine=max(vine,stroke(stem,.011)*taper(y,-.737,.649));
        if(s==5)rim=max(rim,stroke(abs(x)+.672*abs(y)-.594,.012));
        if(s==9)stamen=max(stamen,.72*stroke(petal.y,.008)*taper(petal.x,.478,.741));
    }
    if(s==6)rim=max(rim,stroke(length(q*vec2(.769,1.36))-.534-.066*flow,.014));
    if(s==8 || s==10){
        float wave=y+.362-.142*sin(5.*x-3.16*life);
        rim=max(rim,stroke(wave,.013));
    }
    if(s==3 || s==7)rim=max(rim,stroke(petal.x+.174*abs(petal.y)+.089*sin(3.47*r)-.624,.011));
    vec3 pink=s==6?ice:mix(rose,vec3(1.,.808,.867),.68*r);
    float blush=band(d,.001,.184)*(.32+.311*flow);
    vec4 c=dye(pink*.86,ivory,.778*bloom+.319*blush,rim+.639*stamen,.119*stamen+.77*pollen);
    float growth=max(vine,leaf);
    c.rgb=mix(c.rgb,mix(jade,ivory,.613*mid+.471*dew),growth*(1.-.719*bloom));
    c.a=max(c.a,.873*growth);
    return c;
}

vec4 banquet(vec2 q,int s){
    // Folded vapour and convection inside the bowl. Recipes add specific
    // botanical, mushroom, wing or cut-glass reflections to the ground.
    float y=q.y,r=length(q),x=q.x;
    float u=x+.091*sin(5.17*y-4.15*life+.57*float(s))+.024*vary;
    if(s==2 || s==6)u+=.129*sin(7.71*y+1.71*life);
    if(s==3 || s==8)u=abs(u)-.161-.117*y;
    if(s==4 || s==7)u=abs(x)-.264+.107*sin(y*6.19-2.19*life);
    float sleeve=abs(u)-.089-.052*sin(8.*y+flow);
    float syrup=stroke(sleeve,.016);
    float steam=band(u,.049,.186)*(.627+.308*flow);
    float vapour=stroke(u+.081*sin(y*12.72+3.1*life),.012);
    float oil=oval(vec2(q.x,y+.344),vec2(.421,.146))*.116;
    if(s==1 || s==3 || s==4){
        if(s==4)oil=oval(vec2(q.x,y+.328),vec2(.682,.194))*.117;
        float bowl=stroke(oil+.014*vary,.016);
        float spill=fill(oil)*(.524+.431*flow);
        float broth=stroke(oil+.057+.013*vary,.009);
        float echo=stroke(oil-.079-.033*life,.011);
        syrup=max(syrup,bowl);
        steam=max(steam,spill);
        vapour=max(vapour,max(broth,echo));
        if(s==4)syrup=max(syrup,stroke(x+.076*sin(7.*y-3.*life),.011));
        if(s==3)syrup=max(syrup,stroke(abs(x)+.196*sq(y)-.417+.041*sin(13.*y),.015));
    }
    if(s==2 || s==6){
        vec2 herb=rotate(vec2(abs(x)-.214,y+(s==2?.216:-.199)),.861);
        float leaf=lance(herb,s==2?.314:.389,.139);
        steam=max(steam,.869*fill(leaf));
        syrup=max(syrup,stroke(leaf,.017));
        vapour=max(vapour,stroke(herb.x,.011)*fill(leaf));
        if(s==6)syrup=max(syrup,stroke(abs(x)-.414+.293*y*y,.013));
    }
    if(s==5){
        float cap=oval(vec2(x,y-.072),vec2(.519,.39))*.329;
        float line=max(cap,-y-.057);
        float gill=stroke(triangle(6.47*x+.167*flow),.051)*fill(line)*taper(y,-.127,.137);
        syrup=max(syrup,stroke(line,.019));
        steam=max(steam,.886*fill(line));
        vapour=max(vapour,gill);
    }
    if(s==7 || s==8){
        vec2 f=rotate(vec2(abs(x)-.358,y-.111),.762);
        float shell=s==7?abs(x)+.91*abs(y)-.563:lance(f,.413,.134);
        float wing=stroke(shell,.016);
        syrup=max(syrup,wing);
        steam=max(steam,.537*fill(shell));
        if(s==7)vapour=max(vapour,stroke(x,.021)*taper(y,-.652,.676));
        if(s==8)vapour=max(vapour,stroke(f.x,.014)*fill(shell));
    }
    if(s==9 || s==10){
        vec2 f=fold(q,s==9?4.:6.,s==9?.783:.232+.171*r);
        float diamond=f.x+.263*abs(f.y)-.511;
        syrup=max(stroke(diamond,.018),stroke(f.x-.319,.011));
        steam=band(f.y,.045,.166)*taper(r,.061,.764)+.413*fill(diamond);
        vapour=stroke(abs(f.y)-.39*f.x,.011);
        if(s==10){
            float silk=stroke(sleeve,.012);
            vapour=max(vapour,.817*silk);
            steam+=.397*band(u,.129,.056);
        }
    }
    vec3 broth=s==2 || s==6?jade:s==5?vec3(.827,.519,.938):s==7 || s==9 || s==10?ice:s==3?vec3(1.,.218,.173):gold;
    vec4 c=dye(.791*broth,mix(broth,ivory,.614),steam,syrup,.741*vapour+.172*syrup);
    c.rgb+=broth*(.17*flow+.082*steam*grain);
    return c;
}

vec4 moon(vec2 q,int s){
    // The momentum of the kick forms a crescent. Eight impacts, the gold
    // body and the woven lunar prison each leave a different impression.
    float x=q.x,y=q.y,r=length(q);
    if(s==1 || s==4)q=rotate(q,s==1?.583:1.273+.59*life);
    if(s==7)q.x=abs(x)-.184;
    float arc=length(q-vec2(.216,.156));
    float orbit=length(q);
    float c=max(orbit-.579,.551-arc);
    float crescent=fill(c);
    float gouge=stroke(c,.011);
    float sweep=stroke(y+.337-.521*x*x,.022);
    if(s==1 || s==4 || s==7){
        float curve=.481*q.y*q.y-.221;
        float waist=q.x+(s==4?1.57:.867)*curve;
        sweep=stroke(waist,.024);
        gouge=max(gouge,stroke(waist+.091+.026*flow,.009));
        if(s==4)gouge=max(gouge,stroke(orbit-.694+.167*abs(q.x),.011));
        if(s==7)gouge=max(gouge,stroke(abs(x)-.253+.153*sin(5.*y),.012));
    }
    if(s==2 || s==5 || s==6 || s==9){
        vec2 ear=rotate(vec2(abs(x)-.153,y-.267),-.327);
        float mark=lance(ear,.389,.082);
        sweep=max(sweep,stroke(mark,.014));
        crescent=max(crescent,.712*fill(mark));
        gouge=max(gouge,stroke(ear.x,.009)*fill(mark));
        if(s==2){
            float heart=length(vec2(abs(x)-.136,y-.147))-.201;
            sweep=max(sweep,.784*stroke(max(heart,-y-.073),.012));
        }
        if(s==5)gouge=max(gouge,stroke(abs(x)+.243*y-.474,.012));
        if(s==6)gouge=max(gouge,stroke(abs(x)+.673*abs(y)-.547,.014));
        if(s==9)gouge=max(gouge,stroke(orbit-.677,.013));
    }
    if(s==3 || s==8 || s==10){
        vec2 f=fold(q,s==10?10.:8.,s==3?.241:s==8?.192+.619*r:.137-.19*r);
        float kick=lance(f.yx-vec2(0.,.481),.281,.087);
        sweep=max(stroke(kick,.011),.433*fill(kick));
        if(s==8)gouge=max(gouge,stroke(f.y,.012)*taper(r,.079,.791));
        if(s==10){
            float strand=stroke(triangle(4.7*f.x-1.2*abs(f.y)),.053);
            sweep=max(strand,stroke(f.y,.011));
        }
    }
    float spec=.417+.211*sin(8.71*x-7.17*y+7.14*life);
    vec3 silk=s==6 || s==10?gold:s==9?ice:rose;
    vec3 pearl=mix(silk,ivory,.794);
    vec4 stem=dye(.821*silk,pearl,.984*crescent,.913*sweep+.721*gouge,.433*sweep+.217*gouge);
    stem.rgb=mix(stem.rgb,pearl,spec*crescent);
    return stem;
}

vec4 generic(vec2 q,int kind,bool conductor){
    // Unnumbered encounters retain their source tint. They never project
    // the player's tower, paw print or a specific healing blossom.
    if(kind==2){
        float ember=sat(1.03-length(q)+.317*vary+.154*flow);
        float seam=stroke(ember-.589,.071);
        vec3 flame=mix(tint.rgb,vec3(1.,.243,.031),.447);
        return dye(flame*.49,mix(flame,ivory,.49),ember,seam,ember*.667);
    }
    if(kind==3){
        vec2 f=fold(q,6.,.176);
        float branch=stroke(triangle(6.1*(f.x-abs(f.y))),.053)*band(f.y,.041,.126);
        float shaft=stroke(f.y,.018);
        return dye(vec3(.116,.51,.859),ice,.24+.274*grain,branch,shaft);
    }
    if(kind==4)return sword(q,1);
    if(kind==5)return hammer(q,4);
    if(kind==6)return lightning(q,2,conductor);
    if(kind==7)return venom(q,2);
    if(kind==8 || kind==9){
        float r=length(q);
        vec2 f=fold(q,kind==8?4.:5.,.187+life*.271+r*.502);
        float leaf=lance(f.yx-vec2(0.,.427),.329,kind==8?.084:.136);
        float stem=stroke(f.y,.011)*taper(f.x,.128,.691);
        return dye(tint.rgb*.786,mix(tint.rgb,ivory,.684),
                   .793*fill(leaf)+.21*sat(.86-r),stroke(leaf,.013),.73*stem);
    }
    if(kind==10)return beast(q,6,false);
    if(kind==11)return spider(q,1);
    float r=length(q);
    float foam=stroke(triangle(4.2*r+.16*vary-life*2.4),.064);
    return dye(vec3(.041,.297,.587),ice,.37*flow+.091,.34*foam,.611*foam);
}
vec4 printSpirit(vec2 q,int w,int s,bool conductor){
    if(w==1)return hammer(q,s);
    if(w==2)return lightning(q,s,conductor);
    if(w==3)return phoenix(q,s);
    if(w==4 || w==9)return beast(q,s,w==9);
    if(w==5)return sword(q,s);
    if(w==6)return angel(q,s);
    if(w==7)return grass(q,s);
    if(w==8)return venom(q,s);
    if(w==10)return chrysanthemum(q,s);
    if(w==11)return spider(q,s);
    if(w==12)return shade(q,s);
    if(w==13)return tower(q,s);
    if(w==14)return blossom(q,s);
    if(w==15)return banquet(q,s);
    if(w==16)return moon(q,s);
    return generic(q,s,conductor);
}

// Surface response follows the existing pigment. The same contact can cross
// a shoreline or a metal inlay without changing its spirit or cast timeline.
vec4 couple(vec4 mark,vec2 q,float r,int w,int s,int medium){
    bool fire=w==3 || (w==0 && s==2);
    bool cold=(w==10 && s==5) || (w==0 && s==3);
    bool impact=w==1 || w==4 || w==5 || w==16 || (w==0 && (s==4 || s==5));
    bool plant=w==7 || w==10 || w==14;
    bool magic=w==6 || w==13 || w==15;
    bool spark=w==2 || (w==0 && s==6);
    bool poison=w==8 || (w==11 && (s==2 || s==5)) || (w==0 && s==7);
    bool dark=w==9 || w==12;
    bool wet=w==14 && s==6 || (w==0 && s==1);
    vec3 col=mark.rgb;
    float reach=sat(1.-r+.23*vary),a=mark.a;
    float sheen=sq(.53+.463*sin(q.y*18.-life*11.+4.*vary+q.x*8.));
    if(medium==1){
        // Displaced reflection and caustic filaments. No capture or extra
        // texture reads. Steam rises optically along the feather channels.
        float wake=triangle((impact?1.19*abs(q.x)+.21*q.y:r)*3.1+.238*vary-2.27*life);
        float waterline=stroke(wake,.074)*sat(.04+.864*a);
        if(fire){
            float evaporate=smoothstep(.016,.412,life+.079*vary);
            float steam=reach*sat(.68+.51*vary+.29*sin(8.*q.x+2.74*flow-7.*life));
            col=mix(col,mix(vec3(.194,.324,.45),vec3(.904,.977,1.),.49+flow*.49),evaporate);
            float boil=stroke(.67*a+.536*steam-.32-.161*flow,.053);
            col+=ice*.217*boil;
            a=max(a*(1.-.24*evaporate),.746*steam*evaporate)+.39*waterline+.229*boil;
        }else{
            float focus=waterline*.32+sheen*.154;
            vec3 reflection=mix(ice,mark.rgb,plant?.54:.187);
            col=mix(col,reflection,focus);
            col+=ice*(.232*waterline+.06*sheen);
            a+=.51*waterline+.074*reach*sheen;
            if(spark){col+=ice*.19*sheen;a+=a*.13*sheen;}
            if(cold){a+=.27*reach*grain;col=mix(col,ice,grain*.45);}
            if(dark || poison){
                float current=sat(1.19*reach+.54*vary-.351*flow);
                vec3 ink=dark?mix(coal,violet,.263*flow):mix(vec3(.152,.366,.061),jade,.738*sheen);
                col=mix(col,ink,(1.-.78*a)*current);
                a=max(a,current*.745);
            }
            if(w==11 || magic || wet){
                float glint=stroke(q.x-.18*q.y+.517*sin(4.17*q.y+2.11*life)-.31,.023);
                col+=ivory*.269*glint;
                a+=glint*(wet?.484:.211)*reach;
            }
        }
    }else if(medium==2){
        vec2 seams=crack(q,6.,.117,.011);
        float split=(impact?.831:.484)*seams.x;
        float facet=stroke(triangle(4.8*q.x-2.7*q.y+vary*.109),.043);
        if(fire){
            float melt=smoothstep(.027,.716,life);
            col=mix(col,vec3(.056,.182,.27)+ice*(.32*sheen+.291*split),.89*melt);
            a+=reach*.413*melt;
            col+=ice*.203*seams.y*melt;
        }else{
            // Cool recessed shadows keep pale materials readable on snow.
            float bed=sat(1.-a+.473*split);
            col=mix(col,vec3(.046,.143,.276),.161+.617*bed);
            col+=ice*(.241*facet+.123*seams.y+.081*flow);
            a+=.49*split+reach*(.193+.127*facet);
            if(poison)col=mix(col,vec3(.179,.463,.132),.368*bed);
            if(plant && !cold)a+=.149*reach*grain;
            if(cold)a+=.189*reach;
        }
    }else if(medium==3){
        // The flash cools into a fractured crust; fire keeps the lip molten.
        float slag=smoothstep(.19,.71,.517+vary-.132*flow);
        float seam=stroke(slag-.462,.086);
        float cool=fire?.117:(cold || wet?.971:.711)*smoothstep(.03,.787,life);
        vec3 rock=vec3(.079,.047,.092)+vec3(.137,.049,.013)*grain;
        vec3 ember=mix(vec3(.924,.127,.013),ivory,.42*flow+.471*seam);
        col=mix(col,rock,cool*(.21+.694*slag));
        float crust=(1.-a)*(.641+.348*slag);
        col=mix(col,rock,crust*.893);
        col=mix(col,ember,fire?.241+.213*sheen:.047+.317*seam);
        if(fire)col+=vec3(.371,.432,.107)*sq(a)*(.81*sheen+.279*flow);
        if(cold || wet)col+=ice*.284*seam;
        a+=reach*(.397+.371*cool)*(.58+.428*grain);
    }else if(medium==4){
        // Loam opens along roots. Healing and grass pull green through the
        // furrows; poison and dry impacts stain those channels instead.
        float veins=stroke(abs(vary)-.089,.076);
        float fertile=plant || w==15?.72:.22;
        vec3 bed=plant?jade:fire?vec3(.304,.073,.018):poison?vec3(.115,.192,.031):vec3(.277,.251,.107);
        col=mix(col,bed,.097+veins*fertile*.447);
        a+=reach*fertile*(.121+.361*veins);
        if(plant){
            float sprout=stroke(abs(vary)+.043*flow-.196,.027)*reach;
            col=mix(col,mix(jade,ivory,.31*flow),sprout*(1.-.67*a));
            a+=.431*sprout;
        }
        if(poison || fire || impact)a+=reach*.214*grain;
    }else if(medium==5){
        float fibres=.5+.5*sin(q.x*111.+3.53*vary+.617*sin(q.y*9.));
        vec3 grainTone=fire?vec3(.183,.019,.004):vec3(.711,.393,.137);
        col=mix(col,grainTone,.12+.284*sq(fibres));
        a*=.86+.187*fibres;
        if(fire || impact){
            float markGrain=reach*(.116+.212*sq(fibres));
            col=mix(col,fire?coal:grainTone,markGrain*(1.-a));
            a+=markGrain;
        }
    }else if(medium==6){
        float dune=.5+.5*sin(44.*q.y+4.67*q.x+2.63*vary-2.73*life);
        col=mix(col,vec3(.398,.212,.061),.096+.226*dune);
        a=a*(.683+.309*grain)+.134*dune*reach;
    }else if(medium==7){
        float glint=stroke(q.x-.813*q.y+1.081-2.21*life,.039);
        vec3 reflected=mix(col,ice,.538);
        col=mix(col,reflected,.218+.41*glint)+ivory*.261*glint;
        a+=a*.21*glint+.094*sheen*reach;
        if(impact || spark){
            float nick=stroke(q.x+.219*q.y-.214+.015*vary,.009);
            col+=ivory*.226*nick;
            a+=.213*nick*reach;
        }
    }else{
        col*=.867+.171*grain;
        if(impact || fire)a+=.137*reach*grain;
        if(magic)col+=tint.rgb*(.123*sheen);
    }
    return vec4(clamp(col,0.,1.),sat(a));
}

void main(){
    int w=tattoo.x,s=tattoo.y,medium=tattoo.z,geometry=tattoo.w;
    float radius=length(p);
    aa=clamp(max(length(dFdx(p)),length(dFdy(p))),.002,.087);
    if(radius>=.999 || life<.001 || life>=.999)discard;
    progress=1.-sq(sq(1.-life));
    float edge=1.-smoothstep(.762,.994,radius);
    float reveal=1.-smoothstep(.743*progress+.082,progress+.189,radius);
    float fall=(1.-smoothstep(basic==1?.338:.532,1.,life))*smoothstep(0.,.139,progress);
    float alpha=edge*reveal*fall*tint.a;
    if(alpha<.01)discard;

    vec2 base=p+vec2(seed*.341,-seed*.19);
    float rock=noiseAt(base*6.771);
    grain=simple==1?.54+.429*sin(17.*p.y+13.*p.x+4.*rock):noiseAt(base*20.31);
    vary=.662*rock+.338*grain-.5;
    flow=.5+.49*sin(p.y*7.417-p.x*4.043+4.1*vary+seed-8.19*life);
    vec2 q=p;
    if(medium==1)q+=vec2(.048*vary+.011*flow,.019*sin(17.*p.x+7.4*life));
    if(medium==3)q+=vec2(.039*vary,.026*(flow-.5));
    if(medium==6)q.x+=.049*vary+.054*life;
    if(geometry==1 || geometry==2)q.x*=geometry==1?1.217:1.338;
    if(geometry==3)q.y+=.167*q.x*q.x;
    if(geometry==4)q*=1.042;
    if(geometry==5)q*=.957;
    if(geometry==6)q*=1.096;
    if(geometry==7 || geometry==8)q=rotate(q,geometry==7?.062:-.073);
    if(geometry==9)q.x+=.086*sin(3.147*p.y+.17*seed);
    if(basic==1){
        q=rotate(q,s==1?.237:s==2?-.263:s==3?.738:.01);
        alpha*=s==4?.793:.672;
    }
    vec4 mark=printSpirit(q,w,s,medium==1 || medium==7);
    mark=couple(mark,q,radius,w,s,medium);
    alpha*=mark.a;
    if(alpha<.009)discard;
    fragColor=vec4(mark.rgb,alpha);
}
