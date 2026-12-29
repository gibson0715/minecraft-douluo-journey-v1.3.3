// Geometry stays at 1:1 scale. Dissolve from a surface in rest space.
uniform vec3 remnant;
uniform vec4 ashGate; // front, family (1 cut,2 lightning,3 blunt,...), reference max, enable
uniform vec4 ridges[6];
uniform int ridgeCount;
uniform vec3 contour;
in vec3 localP;
float grain(vec3 r){
 return .54*(.045*sin(dot(r,vec3(36.2,21.4,-41.5)))+.024*cos(dot(r,vec3(-47.42,75.6,54.7)))+.019*sin(dot(r,vec3(-121.3,83.71,-94.57)))+.06*sin(dot(r,vec3(11.47,-15.8,6.53))));
}
float ashValue(vec3 v){
  float q = 4.;
  if(ashGate.y<1.5){
    for(int i=0;i<6;i++)if(i<ridgeCount)q=min(q,abs(dot(ridges[i].xyz,v)-ridges[i].w));
  }else if(ashGate.y<2.5)q=max(0.,1.-length(localP)/ashGate.z);
  else q=clamp(.5+.5*localP.y/ashGate.z,0.,1.);
  if(ashGate.y<1.5)q=min(1.,q/ashGate.z);
  return .78*q+.13+grain(v);
}
