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
    if(mode==4 && tone==5){
      // A sparse asymmetric gold inlay lets the eye follow a small red hoop.
      // Do not raise the whole layer to white. The hoops rotate in ring-local UV.
      float small=ornament.x, roll=ornament.y;
      float sig=smoothstep(.79,.999,cos(TAU*(u/8.-.131)));
      float rhomb=1.-smoothstep(.09,.135+dx*.72,abs(repeatDist(u)-.17)+abs(y-.08)*.126);
      float lace=max(hair(y+.66,.094,dy*.71),hair(y-.72,.102,dy*.74));
      float core=exp(-3.2*y*y);
      float marks=smoothstep(.68,1.,cos(TAU*u))*exp(-abs(y)*.85);
      float close=exp(-abs(y)*1.38);
      float trace=max(marks*.77,rhomb)*(.5+.5*principal);
      float readout=small*max(lace*.78,max(.62*trace,sig*core));
      rgb+=vec3(.15,.028,.013)*small*close;
      rgb=mix(rgb,vec3(1.,.353,.156),small*.58*max(trace,lace));
      rgb=mix(rgb,vec3(1.,.80,.44),sat(sig*(.18+.82*small)*max(.96*close,lace)));
      rgb+=vec3(.136,.093,.024)*roll*close;
      a=max(a*(1.+small*.19),sat(readout*.97));
      // A second, broader motif is deliberately resolved before the transparent blend.
      float span=smoothstep(.32,.94,small);
      float foldY=cos(6.2831853*u);
      float braid=hair(y+1.60+.38*foldY,.146,dy*.73)*.86;
      float outer=hair(y-1.73+.82*abs(fract(u+.5)*2.-1.),.119,dy*.89);
      float tooth=exp(-.75*(y-1.13)*(y-1.13)-66.*repeatDist(u)*repeatDist(u));
      float seal=max(max(braid,outer)*.92,tooth);
      float stone=exp(-15.*pow(abs(y-.2)*.61,2.)-88.*repeatDist(u)*repeatDist(u));
      float gold=max(.63*seal,stone)*(.71+.29*principal);
      rgb=mix(rgb,vec3(1.,.602,.236),span*gold);
      rgb=mix(rgb,vec3(1.,.865,.531),span*sig*seal);
      rgb+=vec3(.06,.28,.08)*(span*tooth*sig);
      a=max(a,span*seal);

    }
    if(a<.003)discard;
