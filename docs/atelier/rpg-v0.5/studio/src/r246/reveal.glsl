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
    if(a<.003)discard;