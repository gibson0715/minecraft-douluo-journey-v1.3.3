
 // A depth-tested, open-sided curtain. Its feet are at the ring, emission trails upward.
 const shroud=g.createProgram(),shroudVA=g.createVertexArray();
 const shadowV='#version 300 es\n'+[
  'precision highp float;',
  'uniform vec3 eye,front,rightward,upward;uniform float invtan;',
  'uniform vec4 knot,pulse;out vec3 local;out float height;',
  'void main(){',
  ' int i=gl_VertexID/6,k=gl_VertexID%6;',
  ' float u=(float(i%128)+(k==2||k==4||k==5?1.:0.))/128.;',
  ' float v=(float(i/128)+(k==1||k==2||k==4?1.:0.))/16.;',
  ' float a=u*6.2831853;',
  ' float t=knot.w;',
  ' float phi=a+pulse.w+v*(.06+.28*pulse.z)*(1.-.4*v);',
  ' float h=v*pulse.x;',
  ' float d=knot.x-h*(.098+.18*pulse.z)+.035*h*sin(8.*phi-.06*t);',
  ' vec3 p=vec3(cos(phi)*d,knot.y+h,sin(phi)*d);',
  ' vec3 w=p-eye;',
  ' float z=dot(w,front);',
  ' gl_Position=vec4(dot(w,rightward)*invtan*.5625,dot(w,upward)*invtan,z*1.0015-.08006,z);',
  ' float nearSide=dot(vec2(cos(phi),sin(phi)),normalize(eye.xz+vec2(.00001)));',
  ' local=vec3(u,v,nearSide);height=h;',
  '}'].join('\n');
 const shadowF='#version 300 es\n'+[
  'precision highp float;',
  'uniform vec4 knot,pulse;uniform vec3 deep,tip;in vec3 local;in float height;out vec4 frag;',
  'void main(){',
  ' float a=local.x*6.283185307, v=local.y,t=knot.w;',
  ' float clear=1.-.87*smoothstep(.51,.92,local.z);',
  ' float x=local.x*16.;float m=fract(x+.5)-.5;',
  ' float ridge=pow(max(cos(8.*a),0.),5.);',
  ' float thin=exp2(-abs(m)*76.);float thick=exp2(-abs(m)*19.);',
  ' float flow=pow(.5+.5*cos(14.*height+t*1.27+10.*a),6.);',
  ' float s=pow(.5+.5*cos(112.*a+2.2*sin(8.*a)+.9*v),18.);',
  ' float band=.18+.51*ridge+.20*flow;',
  ' float end=1.-smoothstep(.012,1.,v);',
  ' float spread=.07+.15*ridge;float jewel=abs(m)/spread+abs(v-.195)/(.156+.088*ridge);',
  ' float rhombus=exp2(-11.*abs(jewel-1.));',
  ' float sliver=exp2(-33.*abs(v-.05-.08*abs(m)));',
  ' float rays=thick*(.38+.83*ridge)+thin*(.54+.6*flow)+.22*rhombus+.071*s+.15*sliver;',
  ' float glow=.15*exp2(-7.*v)+.085+.056*band+.048*sin(24.*a+height*2.);',
  ' float light=clamp(clear*end*pulse.y*(rays+glow),0.,.9);',
  ' vec3 col=mix(deep,tip,clamp(.32*thin+.55*rhombus+.20*thick+.32*sliver,0.,1.));',
  ' if(light<.002)discard;frag=vec4(col,light);',
  '}'].join('\n');
 for(const [type,source] of [[g.VERTEX_SHADER,shadowV],[g.FRAGMENT_SHADER,shadowF]]){
   const shader=g.createShader(type);g.shaderSource(shader,source);g.compileShader(shader);
   if(!g.getShaderParameter(shader,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(shader));
   g.attachShader(shroud,shader);g.deleteShader(shader)
 }
 g.linkProgram(shroud);
 if(!g.getProgramParameter(shroud,g.LINK_STATUS))throw Error(g.getProgramInfoLog(shroud));
 const shadeLoc=Object.fromEntries(['eye','front','rightward','upward','invtan','deep','tip','knot','pulse'].map(k=>[k,g.getUniformLocation(shroud,k)]));
 function veilOfLight(t,tone,x){
   const depth=wave(116,132,t)*(1-wave(154,168,t));
   if(depth<.001)return;
   const L=shadeLoc,q=inks[tone],a=soft(143,154,t),burn=bell(t-154.3,2.7);
   const length=depth*Math.min(.43+Math.max(0,3.46-x.center[1])*.77,.24+.42*x.tension+2.68*a)*(1.-.20*wave(154,163,t));
   const strength=depth*(.48+.14*x.tension+.26*a+.22*burn);
   g.useProgram(shroud);g.bindVertexArray(shroudVA);
   g.uniform3fv(L.eye,viewEye);g.uniform3fv(L.front,norm(cross(viewUp,viewRight)));
   g.uniform3fv(L.upward,viewUp);g.uniform3fv(L.rightward,viewRight);g.uniform1f(L.invtan,fovScale);
   g.uniform3fv(L.deep,blend(q[1],q[2],tone===4?.75:.35));g.uniform3fv(L.tip,tone===5?[1,.69,.29]:blend(q[3],[1,.985,.9],.4));
   g.uniform4f(L.knot,x.radius,x.center[1],0,t);
   g.uniform4f(L.pulse,length,strength,a,x.turn);
   g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE);g.depthMask(false);
   g.drawArrays(g.TRIANGLES,0,128*16*6);
   g.depthMask(true);g.disable(g.BLEND);g.bindVertexArray(null);g.useProgram(prog)
 }