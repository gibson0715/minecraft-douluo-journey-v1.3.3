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
 float below=length(vertex-ringPoint);
 if(kind<3)col+=vec3(.17,.017,.009)*exp(-1.85*below*below);
 col=mix(col,vec3(.046,.103,.157),smoothstep(8.,39.,range)*.42);
