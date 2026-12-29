if(ashGate.w>.5){
   float value=ashValue(remnant+localP);
   float gap=value-ashGate.x;
   if(gap<-.001) discard;
   float halo=1.-smoothstep(.0,.128,gap);
   float edge=1.-smoothstep(.0,.032,gap);
   bool charged=ashGate.y>1.5&&ashGate.y<2.5;
   float power=charged?.53:.68;
   col=mix(col,col*vec3(.29,.2,.21),halo);
   col+=contour*(power*edge+.274*halo*halo);
   col+=vec3(.151,.142,.122)*edge*edge;
  }