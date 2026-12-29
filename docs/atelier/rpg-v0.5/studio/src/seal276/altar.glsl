
 // Physical coordinates in the local trial, +Y up. A coloured pool replaces a fullscreen flash.
 if(seal.x>.5&&flow.x>100.){
   float t=flow.x, age=t-154.;
   // Foreground stage props are cut only between the subject and its orbit camera. The floor is continuous.
   if(kind!=1&&length(vertex.xz)>5.32&&dot(normalize(eye.xz),normalize(vertex.xz))>.685)discard;
   float peak=smoothstep(104.,127.,t)*(1.-smoothstep(142.,153.,t));
   float live=smoothstep(112.,129.,t)*(1.-smoothstep(166.,194.,t));
   float after=step(0.,age)*(1.-smoothstep(2.,23.,age));
   float strike=seal.w;
   float d=length(vertex.xz);
   vec3 shade=mix(glowTint,vec3(1.,.78,.48),.22);
   col*=1.-peak*(kind==3?.53:.23)*(.38+.62*smoothstep(1.,5.,d));
   if(kind==0){
     float profile=exp2(-4.*abs(vertex.y-seal.y));
     float edge=pow(1.-abs(dot(n,s)),2.);
     float onFigure=1.-smoothstep(.6,1.28,d);
     float floorLight=exp2(-1.7*abs(vertex.y-.13));
     col+=shade*(.12*peak*(.25+max(0.,n.y)+.74*edge)+
       (.55*profile+.14*floorLight)*live*(.35+.55*edge)+(.43+.32*edge)*strike*(floorLight+.53))*onFigure;
     col+=glowTint*exp2(-3.3*abs(d-(2.65+age*.25)))*after*.157;
   }
   if(kind==1&&d<5.6&&live>.0001){
      float a=atan(vertex.z,vertex.x);
      float rays=pow(max(0.,cos(8.*a+.30)),20.);
      float petal=.12*cos(8.*a+.3)*(.22+.78*after);
      float hair=pow(max(0.,cos(32.*a+.68*sin(16.*a))),21.);
      float rim=exp2(-3.65*abs(d-seal.z));
      float inner=smoothstep(.25,.82,d)*(1.-smoothstep(2.35,2.83,d));
      float at=fwidth(d)*.86+.012;
      float r1=2.59+max(age,0.)*.226;
      float r2=.42+.119*max(age,0.);
      float dr=d-r1+petal;
      float thick=exp2(-13.*abs(dr))+exp2(-57.*abs(dr+.14));
      float thin=exp2(-23.*abs(d-r2-.09*petal));
      float ember=exp2(-abs(d-2.61-.27*cos(8.*a+.30)-.05*cos(16.*a+.60))/at);
      float etch=exp2(-abs(d-2.33-.18*cos(16.*a+1.3))/at);
      float onground=1.-.48*grid(vertex.xz);
      float shadow=smoothstep(.31,.97,d)*(1.-smoothstep(4.85,5.57,d));
      float wash=.145*rim*live+.35*rim*strike+.097*peak*inner*(.7+.6*rays);
      float g=abs(d-2.63*clamp(1.-age/13.,0.,1.));
      float echo=exp2(-8.0*g)*after*smoothstep(.36,.90,d);
      float pool=live*(.047*hair+.071*rays)*inner+.082*rim*live*rays;
      vec3 sheen=mix(glowTint,vec3(1.,.63,.28),.30);
      col+=onground*sheen*(echo*.29+after*shadow*(.37*hair+.118*rays)*exp2(-1.95*abs(dr)));
      vec3 inlay=shade*(.61*thick+.32*thin+.20*exp2(-3.8*abs(dr))+.24*ember+.19*etch);
      col+=onground*(shadow*after*inlay+glowTint*(wash+pool+strike*.093*inner));
   }
 }