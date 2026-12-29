 // Body-space tracery follows the moving mesh. Only external surfaces receive the flare.
 if(kind!=3){
   vec3 d=vertex-trackLight.xyz;
   float r2=dot(d,d);
   float facing=clamp(.46-.52*dot(normalize(d+vec3(.0001)),n),0.,1.);
   float hot=exp2(-r2*11.)*trackLight.w*facing;
   col+=glowTint*hot*(.33+.32*base);
 }
 if(kind==0&&flow.z>.002 && dot(vertex.xz,vertex.xz)<.53){
   float t=flow.x;
   float phi=atan(vertex.z+.002,vertex.x);
   float y=vertex.y;
   float tendril=sin(6.*phi+6.*y-1.25*sin(7.*y+phi)+.082*t);
   float oct=abs(sin(12.7*y+3.*phi+.42*tendril-.105*t));
   float rear=abs(sin(-8.4*y+phi*4.+.71*sin(2.*phi+3.5*y)-.074*t));
   float join=exp2(-26.*min(oct,rear))+.20*exp2(-6.*rear);
   float ripple=exp2(-10.*abs(y-.05-(t-30.)*.045));
   float fade=smoothstep(.1,.37,y)*(1.-smoothstep(1.39,1.58,y));
   float edge=pow(1.-clamp(dot(n,s),0.,1.),2.);
   float pulse=.56+.44*sin(4.*phi+.32*t+y*3.);
   col+=flow.z*fade*(.081+.23*edge+.46*ripple+.78*join)*(.68+.32*pulse)*
         mix(glowTint,vec3(1.,.91,.80),.24*min(join,1.));
 }
 if(kind==0 && flow.w>0.)col+=glowTint*flow.w*exp2(-7.*dot(vertex-ringPoint,vertex-ringPoint))*.226;