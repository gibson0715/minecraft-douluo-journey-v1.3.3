 const inks=DATA.palette.map(a=>a&&a.swatch.map(h=>[0,2,4].map(k=>parseInt(h.slice(k,k+2),16)/255)));
 
 const handP=g.createProgram(),handVAO=g.createVertexArray();
 // A closed, bevelled cuff. The local Y axis follows the forearm. No screen-space billboard.
 const cuffVS=`#version 300 es
 precision highp float;
 precision highp int;
 uniform vec3 eye,front,rightward,upward;
 uniform mat4 frame;
 uniform float invtan,radius,turn,amount;
 out vec3 N,ray;
 out vec2 coord;
 flat out int side;
 const float TAU=6.2831853;
 const int NSEG=112;
 const vec2 shape[9]=vec2[9](
   vec2(-1.,-.008),vec2(-1.,.005),vec2(-.815,.014),vec2(-.65,.009),
   vec2(.65,.009),vec2(.815,.014),vec2(1.,.005),vec2(1.,-.008),vec2(-1.,-.008));
 void main(){
    int q=gl_VertexID/6,k=gl_VertexID%6;
    side=q/NSEG;
    bool tip=k==2||k==4||k==5,right=k==1||k==2||k==4;
    float t=(float(q%NSEG)+(tip?1.:0.))/float(NSEG);
    vec2 v=shape[side+(right?1:0)];
    float a=t*TAU+turn;
    vec3 axis=vec3(cos(a),0.,sin(a));
    vec2 d=shape[side+1]-shape[side];
    vec3 local=(radius+v.y)*axis+vec3(0.,v.x*.070*amount,0.);
    vec3 pos=(frame*vec4(local,1.)).xyz;
    ray=eye-pos;
    N=normalize(mat3(frame)*(axis*d.x*.07-vec3(0.,d.y,0.)));
    coord=vec2(t,v.x);
    float z=dot(-ray,front);
    gl_Position=vec4(dot(-ray,rightward)*invtan*.5625,dot(-ray,upward)*invtan,z*1.0015-.08006,z);
 }`;
 const cuffFS=`#version 300 es
 precision highp float; precision highp int;
 in vec2 coord;in vec3 N,ray;
 flat in int side;
 uniform float amount,tick;
 uniform vec3 shade,ember,trim,shine;uniform vec2 lamp;
 out vec4 outPixel;
 const float TAU=6.2831853;
 float stroke(float v,float w){
   float aa=clamp(.67*fwidth(v),.008,.25);
   return (1.-smoothstep(max(0.,w-aa),w+aa,abs(v)))*min(1.,w*1.95/aa);
 }
 void main(){
   float t=coord.x,h=coord.y;
   if(t>amount)discard;
   vec3 n=normalize(N),eye=normalize(ray),key=normalize(vec3(.54,.9,.46));
   float nd=.36+.64*max(0.,dot(n,key));
   float gloss=pow(max(0.,dot(n,normalize(eye+key))),19.);
   float glint=pow(max(0.,dot(n,normalize(eye+vec3(-.28,.24,.37)))),33.);
   float rim=pow(1.-abs(dot(n,eye)),3.);
   float window=t*8.;
   float q=fract(window+.5)-.5;
   float alt=cos(TAU*4.*t)*.5+.5;
   float width=.215+.067*alt;
   float fold=abs(h)+abs(q)*1.81;
   float diamonds=stroke(fold-.51,.044);
   float stone=1.-smoothstep(.124,.261,fold);
   float bridge=stroke(abs(h)-(.21+.197*cos(TAU*window)),.039);
   float rails=stroke(abs(h)-.552,.037);
   float sparkle=pow(max(0.,cos(TAU*t+tick*.026)),20.);
   vec3 edge=mix(ember,trim,.78)*(.58+.45*nd)+shine*(.74*gloss+.45*glint);
   float cut=stroke(fold-.278,.033);
   float keyline=stroke(abs(h)-.453,.023);
   float wing=stroke(abs(q)*3.24+abs(h-.05)*.53-.93,.054)*(1.-smoothstep(.19,.42,abs(q)));
   float rib=stroke(h+.24*sin(TAU*window),.029);
   float ripple=.5+.5*sin(6.*TAU*t+1.4*h+tick*.023);
   float line=max(max(.81*rails,diamonds),max(bridge*.71,wing*.89));
   float bodyFac=clamp(.37+.32*nd+.11*alt+.12*ripple-.21*abs(h),0.,1.);
   vec3 base=mix(shade,ember,bodyFac);
   base+=trim*(.088*rim+.045*ripple)+shine*(.20*gloss+.045*glint);
   vec3 col;
   if(side==3){
      float detail=max(line,.62*cut);
      vec3 carving=mix(trim,shine,clamp(.12+.87*sparkle+.11*nd,0.,1.));
      col=mix(base,shade,.15*stroke(fold-.61,.12)+.24*keyline);
      col=mix(col,carving,max(detail,.37*rib));
      col+=trim*(.104*keyline+.152*bridge)+shine*(.34*sparkle*line);
      col=mix(col,mix(trim,shine,.81+.17*sparkle),stone);
   }else if(side==7)col=mix(shade,ember,.16+.14*nd);
   else if(side==2||side==4)col=mix(shade,ember,.34+.34*nd)+trim*.12;
   else if(side==0||side==6)col=mix(shade,ember,.42+.26*nd)+trim*rim*.16;
   else col=edge*(.86+.12*alt)+shine*rim*.12;
   // A narrow coloured caustic travels across the enamel with the orbiting arms.
   float hot=pow(.5+.5*cos(TAU*t*2.+tick*.077+1.65*h),9.);
   float groove=max(max(line,stone),.54*bridge);
   col*=mix(1.,side==3?.53+.38*groove:.39,lamp.x);
   col+=trim*hot*lamp.y*(side==3?.104:.068);
   if(side==3)col+=shine*(.067+.16*hot)*groove*lamp.y;
   if(amount<.995)col+=shine*exp(-abs(t-amount)*69.);
   outPixel=vec4(col,1.);
 }`;
 for(const [type,source] of [[g.VERTEX_SHADER,cuffVS],[g.FRAGMENT_SHADER,cuffFS]]){
   const sh=g.createShader(type);g.shaderSource(sh,source);g.compileShader(sh);
   if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));
   g.attachShader(handP,sh);g.deleteShader(sh)
 }
 g.linkProgram(handP);if(!g.getProgramParameter(handP,g.LINK_STATUS))throw Error(g.getProgramInfoLog(handP));
 const handLoc=Object.fromEntries(['eye','front','rightward','upward','invtan','frame','tick','amount','radius','turn','shade','ember','trim','shine','lamp'].map(k=>[k,g.getUniformLocation(handP,k)]));
 function cuff(W,amount,tone,night,flare){
  if(amount<.003)return;
  const p=handLoc;
  g.bindVertexArray(handVAO);g.useProgram(handP);g.uniform3fv(p.eye,viewEye);
  g.uniform3fv(p.front,norm(cross(viewUp,viewRight)));g.uniform3fv(p.upward,viewUp);g.uniform3fv(p.rightward,viewRight);g.uniform1f(p.invtan,fovScale);
  g.uniform1f(p.amount,amount);g.uniform1f(p.tick,W.t);g.uniform1f(p.turn,W.angle);g.uniform1f(p.radius,.243+.029*(1-amount));g.uniformMatrix4fv(p.frame,false,W.mount);
   g.uniform2f(p.lamp,night?1:0,flare);const palette=inks[tone];
   g.uniform3fv(p.shade,palette[0]);g.uniform3fv(p.ember,palette[1]);
   g.uniform3fv(p.trim,palette[2]);g.uniform3fv(p.shine,palette[3]);
  g.drawArrays(g.TRIANGLES,0,112*8*6);
  g.bindVertexArray(null);g.useProgram(prog)
 }
