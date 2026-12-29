    // Keep the original UVs, including the eight windows. The leading
    // grey thread exposes real parts of the glyph, never a scaling disk.
    float p=forming;
    float innerBand=1.-smoothstep(.16,.41,abs(y+.71));
    float finalBand=smoothstep(.68,1.15,y);
    float v0=clamp((y+.72)/1.94,0.,1.);
    float localSeed=.5+.5*cos(TAU*(u+.062*y));
    float curve=mix(.18+.50*v0+.129*localSeed,.027+.085*localSeed,innerBand);
    curve=mix(curve,.681+.11*localSeed+.074*clamp(y-1.16,0.,1.),finalBand);
    float gate=smoothstep(curve-.037,curve+.106,p);
    float gleam=hair(p-curve-.062,.052,.031)*gate;
    rgb+=tip*.327*gleam;
    a*=gate*smoothstep(0.,.069,p);
    if(mode==4||mode==12){
        // Keep even the small-ring accents in the aura's own colour family.
        float mini=ornament.x;
        float fin=max(max(floret,hoop),.89*filament);
        float trail=pow(.5+.5*cos(TAU*(u*.25+scroll.x*.81+.12)),7.);
        float valley=exp2(-abs(y)*1.4);
        float path=hair(y+.303*sin(u*TAU),.11,dy);
        rgb=mix(rgb,tip,sat((.36*trail*valley+.25*fin+.33*trail*path)*mini));
        a=max(a,(.91*fin+.19*trail*valley)*feather*mini*spec.z);
    }
    if(mode==12){
        // Shorter spires and a chasing highlight keep the silhouette legible against the body.
        float glyphBand=hair(y+.71,.136,dy)+.53*hair(y-.78,.087,dy);
        float lace=pow(max(0.,.5+.5*cos(TAU*(.375*u+scroll.x+.09*y))),5.);
        float gleamA=lace*exp2(-abs(y)*.78);
        float edge=hair(y-1.01-.26*sin(TAU*.5*u),.086,dy);
        a=a*(1.-.73*smoothstep(2.02,3.44,y));
        a=max(a,(edge*.48+.24*glyphBand)*spec.z);
        rgb=mix(rgb,tip,sat(.13*glyphBand+.40*gleamA+.39*lace*edge));
        rgb+=tip*gleamA*.16;
    }
    if(mode==13){
       // The side wall is a real strip. It does not turn to face the viewer.
       float inset=abs(y);
       float bead=pow(.5+.5*cos((4.*u+scroll.x)*TAU),6.);
       float streak=pow(.5+.5*cos((.375*u+scroll.x)*TAU),7.);
       float core=exp2(-inset*inset*11.);
       rgb=mix(ink?mix(body,tip,.24):body,tip,sat(.49*core+.26*bead+.26*streak));
       a=(.79+.19*bead)*exp2(-inset*inset*3.8)*spec.z;
       focus=1.;
    }
    if(mode==8){
        float orbit=.5+.5*cos(TAU*(u*.25+.84*scroll.x+.31*ornament.y));
        float strand=hair(y-.23*cos(TAU*u),.162,dy*.76);
        float trace=max(.78*max(floret,hoop),max(strand,.78*filament));
        float halo=exp2(-1.76*abs(y));
        vec3 glowHue=ink?mix(body,tip,.52):body;
        rgb=mix(glowHue,tip,sat(.17*trace+.32*halo+.69*pow(orbit,6.)*trace));
        a=sat(.39*halo+.92*trace+.15*rays)*(.47+.53*orbit)*spec.z;
        a*=smoothstep(-2.4,-1.12,y)*(1.-smoothstep(1.45,3.85,y));
    }
    if(a<.003)discard;
