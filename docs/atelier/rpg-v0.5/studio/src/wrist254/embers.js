 // Analytic fountain. A single depth-tested draw call. The sample for an individual
 // mote is a function of elapsed time / index, independent of the displayed frame rate.
 const veil=g.createProgram(),veilVA=g.createVertexArray();
 for(const [kind,source] of [[g.VERTEX_SHADER,`#version 300 es
 precision highp float;
 precision highp int;
 uniform vec3 eye,front,rightward,upward,hub,ax,ay;
 uniform float invtan;
 uniform vec4 aura,amount;
 out vec2 point;
 out vec3 v;
 flat out int part;
 const float tau=6.28318530718;
 float noise1(float id){vec3 p=fract(vec3(id)*vec3(.1031,.11369,.13787));p+=dot(p,p.yzx+19.19);return fract((p.x+p.y)*p.z);}
 void main(){
   int q=gl_VertexID/6,k=gl_VertexID-q*6;
   float s=(k==2||k==4||k==5)?1.:0.,w=(k==1||k==2||k==4)?1.:-1.;
   vec3 az=cross(ay,ax);
   float t=aura.x,r=aura.y,rot=aura.z,small=aura.w,above=amount.y;
   vec3 position;
   if(q<288){
     // Six broken filaments weave above and behind the engraved rim.
     float stream=float(q/48),u=(float(q%48)+s)/48.;
     float p=floor(stream*.5),fine=mod(stream,2.);
     float a=rot*(1.54+.39*p)+2.094395*p-.09*fine+u*(1.41+.53*fine+.15*sin(.067*t+p));
     float wax=sin(3.14159*u);
     vec3 polar=ax*cos(a)+ay*sin(a);
     float wave=sin(3.*a+.046*t+2.*p+fine*.74);
     float rim=1.005+(.18-.038*fine)*wax+wave*.047;
     float dip=.17*sin(a*2.+p*2.-.051*t+fine*.49)+.051*fine;
     float width=(.055-.026*fine)*(.24+.76*wax);
     position=hub+r*(polar*(rim+width*w)+az*dip);
     v=vec3(pow(max(0.,wax),.59)*(.88-.32*fine),.24+.46*(1.-u),1.);
     point=vec2(u,w);part=0;
   }else{
     // Individual sparks leave the edge tangentially and pick up a small vertical drift.
     float id=float(q-288),a0=noise1(id+11.),a1=noise1(id+271.),a2=noise1(id+501.),a3=noise1(id+801.);
     float age=fract(t*(.023+.027*a2)+a1);
     float twirl=(1.-a2)*age+.24*age*age;
     float a=rot+a0*tau-twirl+.11*sin(4.*age+a0*27.);
     vec3 pol=ax*cos(a)+ay*sin(a),tanD=ax*sin(a)-ay*cos(a);
     float large=step(.82,a3),isStar=step(.938,a3);
     float flight=(.12+.40*a1)*age;
     vec3 drift=pol*(.985+flight+.035*cos(6.*a+age*7.))
        +az*(.052*sin(3.*a-.038*t)+age*(a2-.5)*.64);
     vec3 P=hub+r*drift;
     P.y+=r*(.04+.25*a0)*age*age*mix(1.,-1.,above);
     float lived=smoothstep(.0,.17,age)*(1.-smoothstep(.39,1.,age));
     float wave=.5+.5*cos(t*.219+a2*61.);
     float life=lived*(.62+.38*wave)*smoothstep(.005,.095,P.y);
     float dim=(.017+.015*a1+.017*large+.031*isStar)*(.77+.51*wave);
     vec3 tangent=tanD+pol*.45;
     vec2 dir=vec2(dot(tangent,rightward),dot(tangent,upward))+.0001;
     dir=normalize(dir);
     vec3 across=rightward*dir.x+upward*dir.y;
     vec3 normal=-rightward*dir.y+upward*dir.x;
     float streak=(1.2+2.7*a2*large)*(1.-isStar)+isStar;
     float xx=s*2.-1.;
     position=P+r*dim*(streak*xx*across+w*normal);
     point=vec2(xx,w);part=isStar>.5?2:1;
     v=vec3(life*(.79+.38*large),.21+.79*a1,1.-age);
   }
   vec3 p=position-eye;float z=dot(p,front);
   gl_Position=vec4(dot(p,rightward)*invtan*.5625,dot(p,upward)*invtan,z*1.0015-.08006,z);
 }`],[g.FRAGMENT_SHADER,`#version 300 es
 precision highp float;
 precision highp int;
 uniform vec3 deep,bright;
 uniform vec4 amount;
 in vec2 point;
 in vec3 v;
 flat in int part;
 out vec4 pixel;
 void main(){
   vec2 d=abs(point);float d2=dot(point,point);
   float core=0.,mist=0.;
   if(part==0){
      core=exp2(-d.y*d.y*62.);
      mist=exp2(-d.y*d.y*5.);
   }else{
      core=exp2(-d2*21.);
      mist=exp2(-d2*3.9);
      if(part==2){
        core+=max(0.,1.-length(d))*(exp2(-d.y*32.)+exp2(-d.x*20.));
        mist+=.35*exp2(-d2*5.);
      }
   }
   vec3 rgb=mix(deep,bright,v.y*min(1.,core)*.91);
   float gain=(.96*core+.38*mist)*amount.x*v.x;
   if(gain<.002)discard;
   pixel=vec4(rgb,gain);
 }`]]){
   const sh=g.createShader(kind);g.shaderSource(sh,source);g.compileShader(sh);
   if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));
   g.attachShader(veil,sh);g.deleteShader(sh)
 }
 g.linkProgram(veil);if(!g.getProgramParameter(veil,g.LINK_STATUS))throw Error(g.getProgramInfoLog(veil));
 const vl=Object.fromEntries(['eye','front','rightward','upward','hub','ax','ay','invtan','aura','amount','deep','bright'].map(n=>[n,g.getUniformLocation(veil,n)]));
 function drift(W,state,cam,tone){
   // Do not chase a near-plane entrance, and use only a few sparks when space is limited.
   if(!state.sparks||cam===2||W.ring>=.91||W.amount>.05)return 0;
   const a=(1-wave(.14,.91,W.ring))*(1-W.compact*.53)*(tone===4?.69:1)*(state.night?.89:1);
   if(a<.002)return 0;
   const count=W.compact>.75?24:128;
   g.bindVertexArray(veilVA);g.useProgram(veil);
   g.uniform3fv(vl.eye,viewEye);g.uniform3fv(vl.front,norm(cross(viewUp,viewRight)));g.uniform3fv(vl.upward,viewUp);g.uniform3fv(vl.rightward,viewRight);g.uniform1f(vl.invtan,fovScale);
   g.uniform3fv(vl.hub,W.path);g.uniform3fv(vl.ax,W.ru);g.uniform3fv(vl.ay,W.rz);
   g.uniform4f(vl.aura,W.t,W.radius,W.angle,W.compact);g.uniform4f(vl.amount,a,W.crown,0,0);
   const palette=inks[tone];
   g.uniform3fv(vl.deep,blend(palette[1],palette[2],.5));
   g.uniform3fv(vl.bright,blend(palette[3],[1,.97,.90],tone===4?.04:.37));
   g.enable(g.BLEND);g.depthMask(false);g.blendFunc(g.SRC_ALPHA,g.ONE);
   g.drawArrays(g.TRIANGLES,0,(288+count)*6);
   g.depthMask(true);g.disable(g.BLEND);g.bindVertexArray(null);g.useProgram(prog);
   return count
 }
