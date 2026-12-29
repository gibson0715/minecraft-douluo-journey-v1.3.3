 // Visible in relief in the stone joints. Each pulse moves from larger to smaller radius.
 if(kind==1 && flow.y>.5 && flow.x<88.){
   float t=flow.x;
   vec2 uv=vertex.xz;
   float d=length(uv);
   float a=atan(uv.y,uv.x);
   float weight=smoothstep(12.,30.,t)*(1.-smoothstep(63.,85.,t));
   float pulse=fract(t*.032+.07*sin(6.*a));
   float line=exp2(-16.*abs(d-3.6*(1.-pulse)))*sin(pulse*3.1415926);
   float rib=pow(abs(cos(8.*a+.035*t+.37*d)),47.);
   float edge=smoothstep(.2,.6,d)*(1.-smoothstep(2.1,3.85,d));
   float rush=pow(.5+.5*cos(7.*d+.32*t+.34*sin(a*5.)),6.);
   col+=glowTint*weight*edge*(.14*line+.11*rib*(.29+.7*rush)+.08*rush)*(1.-.45*grid(uv));
 }