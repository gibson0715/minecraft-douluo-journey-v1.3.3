// Local cool reflection only, never a full-screen color flash.
 if(storm.w>0.0001 && kind!=3){
    vec3 ray=storm.xyz-vertex;
    float r=length(ray);
    float falloff=(1.-smoothstep(.25,2.42,r))/(.85+1.52*r*r);
    vec3 l=ray/(r+.001);
    float d=max(.0,dot(n,l)),h=pow(max(0.,dot(n,normalize(l+s))),19.);
    vec3 ice=vec3(.09,.49,.98);
    col+=storm.w*falloff*((.09+.48*d)*ice*(.6+base)+.155*rim*ice+h*vec3(.095,.273,.45));
 }