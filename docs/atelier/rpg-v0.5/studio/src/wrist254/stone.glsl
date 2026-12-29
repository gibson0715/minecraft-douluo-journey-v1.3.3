  // Shallow veins and damp, bevelled joints. No bloom in the centre of the view.
  vec2 cell=fract(p)-.5;
  float lip=max(abs(cell.x),abs(cell.y));
  col=mix(vec3(.059,.111,.151),vec3(.147,.226,.278),.56*tiles+.2);
  col*=1.-.56*smoothstep(.48,.5,lip);
  col+=.031*(1.-smoothstep(.0,.018,abs(cell.y-.457)));
  col+=.04*vec3(.33,.39,.44)*sin(p.x*2.7+.41*p.y)*cos(p.y*.7);
  col+=vec3(.014,.033,.061)*exp(-p.y*p.y*.0361);
  col*=1.-.69*exp(-dot(p-foot.xz,p-foot.xz)*4.3);
 }
 if(kind==2){pixel=vec4(base, color.a);return;}
 if(kind==3)col=base;
 // A local approximation of the nearest luminous point on a circular emitter.
 // Use surface direction and the forearm silhouette, not a screen-space colour wash.
 float night=photo.w;
 col*=mix(1.,kind==3?.36:.166,night);
 vec3 off=vertex-ringPoint;
 float far2=dot(off,off);
 if(kind!=3 && photo.z>.0 && far2<4.55){
   float h=dot(off,planeN);
   vec3 planar=off-h*planeN;
   float rho=max(length(planar),.0001);
   vec3 outDir=planar/rho;
   float nearest=rho-photo.x;
   vec3 toward=-(outDir*nearest+planeN*h);
   float dsq=max(dot(toward,toward),.00001);
   vec3 L=toward*inversesqrt(dsq);
   float face=max(0.,dot(n,L));
   float arc=.5+.5*dot(outDir,lobe);
   arc=arc*arc;arc=arc*arc;
   float sweep=.59+.51*arc;
   float wrist=photo.y;
   float reach=mix(3.63,17.,wrist);
   float att=exp2(-dsq*reach)*(1.-smoothstep(1.42,2.02,far2));
   float back=1.-smoothstep(.39,.62,abs(h))*wrist;
   float land=1.-wrist;
   float shine=pow(max(0.,dot(n,normalize(L+s))),19.);
   float gloss=shine*face*.102;
   vec3 Lit=mix(.20*base+.109,.155*base+.137,wrist);
  	vec3 spill=glowTint*(Lit*(.08+.92*face)+gloss)*att*sweep*back;
   if(kind==0 && wrist<.001 && far2<1.){
     // A softer reflected line over hair and shoulder plates, without full-screen tint.
     spill+=glowTint*.102*exp2(-dsq*5.6)*(.16+.84*face)*(.68+.51*arc);
   }
   if(kind==0 && wrist>.001 && far2<.79){
     // Soft segment lights follow the actual two tilted loops; normal response keeps the far side cool.
     for(int i=0;i<2;i++){
       vec3 at=i==0?beadA:beadB;
       vec3 delta=at-vertex;
       float d2=dot(delta,delta);
       vec3 aim=delta*inversesqrt(max(d2,1e-4));
       float wrapLight=clamp((dot(n,aim)+.225)*.816,0.,1.);
       float fall=exp2(-10.2*d2);
       float glint=pow(max(0.,dot(normalize(aim+s),n)),24.);
       spill+=glowTint*fall*(.19+.81*wrapLight)*(.135+.13*base+.19*glint)*wrist;
     }
     float reflected=exp2(-21.*h*h-22.*nearest*nearest)*(.3+.7*face);
     spill+=glowTint*.068*reflected*wrist;
   }
   if(kind==1){
     // The light footprint is broken up by grout and softly shadowed near the owner's feet.
     vec2 floorUV=vertex.xz;
     float pattern=cos(atan(outDir.x,outDir.z)*8.+2.*dot(lobe,outDir));
     float contact=1.-.80*exp(-dot(floorUV-foot.xz,floorUV-foot.xz)*4.2);
     float grout=1.-.49*grid(floorUV);
     float reflection=exp2(-nearest*nearest*27.-h*h*3.8)*(.5+.5*pattern);
     spill=(spill*.77+land*glowTint*.098*reflection)*contact*grout;
   }
   col+=spill*photo.z*(1.+.49*night)*(1.-clamp(col,0.,1.)*.66);
 }
 col=mix(col,vec3(.046,.103,.157)*(1.-.85*night),smoothstep(8.,39.,range)*.42);
