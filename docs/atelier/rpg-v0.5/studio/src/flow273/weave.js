 // Camera-facing cross sections on depth-tested 3D lines. A common timer keeps the comparison synchronized.
 let flowLens=null;
 const weaveP=g.createProgram(),weaveVAO=g.createVertexArray(),weaveVBO=g.createBuffer();
 const weaveVS=`#version 300 es
 precision highp float;
 layout(location=0)in vec4 pivot;
 layout(location=1)in vec4 axis;
 layout(location=2)in vec4 local;
 uniform vec3 eye,front,rightward,upward;uniform float invtan;
 out vec2 uv;out vec2 gain;flat out int typ;
 void main(){
   vec3 r=pivot.xyz-eye;
   typ=int(round(axis.w));uv=local.xy;gain=local.zw;
   if(typ==0||typ==3){
     vec3 c=cross(r,axis.xyz);
     vec3 side=dot(c,c)<.000000001?rightward:normalize(c);
     r+=side*(pivot.w*local.y);
   }else r+=pivot.w*(rightward*local.x+upward*local.y);
   float z=dot(r,front);
   gl_Position=vec4(dot(r,rightward)*invtan*.75,dot(r,upward)*invtan,z*1.0015-.08006,z);
 }`;
 const weaveFS=`#version 300 es
 precision highp float;
 precision highp int;
 uniform vec3 base,tip;uniform float time;
 in vec2 uv,gain;flat in int typ;out vec4 pix;
 void main(){
   vec2 p=abs(uv);
   float intensity=0.,hot=0.;
   if(typ==0||typ==3){
     float q=p.y;
     float a=abs(uv.y-.19*sin(26.*uv.x-time*.113));
     float b=abs(uv.y+.42*cos(15.*uv.x+time*.156));
     float mid=exp2(-q*q*117.);
     float bright=exp2(-q*q*26.);
     float weave=.36*exp2(-a*a*380.)+.17*exp2(-b*b*390.);
     float ash=exp2(-q*q*4.9);
     if(typ==3)weave=0.;
     intensity=.55*mid+.31*bright+.30*ash+weave;
     hot=.58*mid+.12*bright+.45*weave;
   }else{
     float d=dot(uv,uv);
     float glare=exp2(-26.*d),core=exp2(-130.*d);
     float spike=(exp2(-38.*p.y)+exp2(-28.*p.x))*max(1.-length(uv),0.);
     float star=typ==2?spike*.83:0.;
     intensity=.28*exp2(-4.9*d)+.62*glare+.55*core+star;
     hot=core+.6*glare+.52*star;
   }
   float w=gain.x*intensity*.93;
   if(w<.002)discard;
   vec3 col=mix(base,tip,clamp(hot*gain.y*.78,0.,1.));
   pix=vec4(col,min(1.,w));
 }`;
 for(const [kind,src]of[[g.VERTEX_SHADER,weaveVS],[g.FRAGMENT_SHADER,weaveFS]]){
   const sh=g.createShader(kind);g.shaderSource(sh,src);g.compileShader(sh);
   if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));
   g.attachShader(weaveP,sh);g.deleteShader(sh)
 }
 g.linkProgram(weaveP);
 if(!g.getProgramParameter(weaveP,g.LINK_STATUS))throw Error(g.getProgramInfoLog(weaveP));
 const weft=Object.fromEntries(['eye','front','rightward','upward','invtan','base','tip','time'].map(key=>[key,g.getUniformLocation(weaveP,key)]));
 const verts=new Float32Array(12*38000);let ptr=0,weaveTime=0;
 g.bindVertexArray(weaveVAO);g.bindBuffer(g.ARRAY_BUFFER,weaveVBO);g.bufferData(g.ARRAY_BUFFER,verts.byteLength,g.DYNAMIC_DRAW);
 for(let i=0;i<3;i++){g.enableVertexAttribArray(i);g.vertexAttribPointer(i,4,g.FLOAT,false,48,16*i)}
 g.bindVertexArray(null);
 function flushGlow(tone){
   if(!ptr)return 0;
   if(ptr>verts.length)throw Error('Light vertex limit');
   const u=weft,p=inks[tone];
   g.bindVertexArray(weaveVAO);g.useProgram(weaveP);
   g.bindBuffer(g.ARRAY_BUFFER,weaveVBO);g.bufferSubData(g.ARRAY_BUFFER,0,verts,0,ptr);
   g.uniform3fv(u.eye,viewEye);g.uniform3fv(u.front,norm(cross(viewUp,viewRight)));
   g.uniform3fv(u.rightward,viewRight);g.uniform3fv(u.upward,viewUp);g.uniform1f(u.invtan,fovScale);
   g.uniform1f(u.time,weaveTime);
   g.uniform3fv(u.base,blend(p[1],p[2],tone===4?.77:.42));
   g.uniform3fv(u.tip,tone===5?[1,.71,.33]:blend(p[3],[1,.985,.9],tone===4?.19:.55));
   g.depthMask(false);g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE);
   g.drawArrays(g.TRIANGLES,0,ptr/12);
   g.disable(g.BLEND);g.depthMask(true);g.bindVertexArray(null);g.useProgram(prog);
   return ptr/12
 }
 function putBeam(p,d,w,u,v,intensity,kind,shine){
   verts[ptr++]=p[0];verts[ptr++]=p[1];verts[ptr++]=p[2];verts[ptr++]=w;
   verts[ptr++]=d[0];verts[ptr++]=d[1];verts[ptr++]=d[2];verts[ptr++]=kind;
   verts[ptr++]=u;verts[ptr++]=v;verts[ptr++]=intensity;verts[ptr++]=shine;
 }
 function mote(p,w,l,star=false,z=1.12){
    if(l<.002||w<.0001)return;
    const kind=star?2:1;
    for(let k=0;k<6;k++)putBeam(p,p,w,k===1||k===2||k===4?1:-1,k===2||k>=4?1:-1,l,kind,z)
 }
 function thread(count,path,width,light,shine=1,braid=false){
   if(light<.002||width<.0001||count<2)return;
   let a=path(0),b=path(1/count),prior=a;
   const kind=braid?0:3;
   function vertex(p,dir,u,v){
     const taper=Math.sin(Math.PI*u);
     putBeam(p,dir,width*(.11+.89*Math.pow(Math.max(0,taper),.49)),u,v,light*(.18+.82*wave(0,.16,Math.min(u,1-u))),kind,shine)
   }
   for(let j=0;j<count;j++){
     let c=j===count-1?b:path((j+2)/count);
     const left=sub(b,prior),right=sub(c,a),h=j/count,k=(j+1)/count;
     vertex(a,left,h,-1);vertex(a,left,h,1);vertex(b,right,k,1);
     vertex(a,left,h,-1);vertex(b,right,k,1);vertex(b,right,k,-1);
     prior=a;a=b;b=c;
   }
 }
 const fract=f=>f-Math.floor(f),seed=i=>fract(34862.2041*Math.sin(39.232*i+1.92));
 const soft=(start,end,t)=>{const f=cap((t-start)/(end-start));return f*f*f*(10+f*(-15+f*6))};
 const bell=(x,w)=>Math.exp(-((x/w)**2));
 const ringAt=(o,x,y,a,r)=>[0,1,2].map(i=>o[i]+(Math.cos(a)*x[i]+Math.sin(a)*y[i])*r);
 function connect(a,b,c,d,s){return cubic(a,b,c,d,s)}
 function choreograph(state,W,tone){
   const t=state.clock;ptr=0;weaveTime=t;
   const first=state.version===1,phase=wave(0,1,W.amount);
   const ready=wave(2,10,t)*(1-wave(10,21,t));
   const release=first?wave(9,32,t):wave(9,30,t);
   const hub=W.path,turn=W.angle*1.14+.14,ang=W.angle;
   const turn0=a=>ringAt(hub,W.ru,W.rz,a,W.radius);
   const atCuff=(a,r=.266,offset=0)=>ringAt(add(W.ctr,mul(W.axis,offset)),W.u,W.v,a,r);
   const joint=(id,x,y,z)=>xyz(modify(W.mats.subarray(16*id,16*id+16),x,y,z));
   const focus=state.lens||0;
   const zoom=soft(60,97,t);
   let aim=blend([.025,1.06,-.18],[.147,1.11,.107],soft(6,54,t));
   aim=blend(aim,blend([.21,1.34,.233],W.ctr,.76),zoom);
   let theta=mix(2.57,.48,soft(4,62,t));
   theta=mix(theta,1.214,soft(68,112,t));
   let dist=mix(4.26,3.87,soft(6,62,t))-1.83*zoom,tilt=.16+.137*soft(22,97,t),fov=33-6*zoom;
   if(focus===1){theta=2.67;aim=[0,1.04,-.27];dist=4.21;tilt=.145;fov=34}
   if(focus===2){theta=.758;aim=[.07,1.09,.07];dist=4.05;tilt=.216;fov=35}
   if(focus===3){theta=1.257;aim=blend(W.ctr,[.02,1.24,.07],.16);dist=1.96;tilt=.23;fov=29}
   theta+=state.pan||0;
   const eye=add(aim,[dist*Math.sin(theta),dist*tilt,dist*Math.cos(theta)]);
   const lens=[eye,aim,fov];
   const body=first?.19*wave(21,42,t)*(1-wave(55,69,t)):wave(23,43,t)*(1-wave(52,77,t));
   const flash=bell(t-94,3.1);
   let light=turn0(ang+release*circle),power=ready*.6;
   if(ready>0)for(let i=0;i<8;i++)mote(turn0(ang+i*circle/8),.09+.04*(i%2),ready*.96,i%2===0);
   // One path, increasing arc length. The moving tail is the point where the original ring opens.
   if(first&&t>=9&&t<90){
     const entry=turn0(ang);
     const around=u=>{
        const f=wave(0,1,u);
        const a=-1.02+u*circle*2.09;
        const r=mix(.765,.685,f)+.034*Math.sin(2.2*a+t*.059);
        return [Math.cos(a)*r,.40+1.11*u+.06*Math.cos(2*a+.33),Math.sin(a)*r*.96+.027]
     };
     const coil=u=>atCuff(turn-1.42*circle*(1-u),.267+.085*(1-u),.336*(1-u));
     function spine(h){
       if(h<0)return turn0(ang+h*circle*2.52);
       if(h<.071)return connect(entry,add(entry,[.156,.047,-.024]),[.287,.47,-.734],around(0),h/.071);
       if(h<.712)return around((h-.071)/.641);
       if(h<.804)return connect(around(1),[.83,1.62,-.119],add(coil(0),[.14,.14,-.073]),coil(0),(h-.712)/.092);
       if(h<1)return coil((h-.804)/.196);
       return atCuff(turn+circle*Math.min(1,(h-1)*4.6),.274)
     }
     const step=cap((t-9)/66);
     const lead=step+.024*Math.sin(Math.PI*step*2.)+wave(75,90,t)*.163;
     const tail=t<=32?-(1-release)/2.52:(.14*(t-32)/58+.86*((t-32)/58)**1.73)*1.163;
     const fade=wave(9,12,t)*(1-wave(73,89,t)),advance=cap((t-64)/15);
     function flow(u,layer){
       const k=mix(tail,lead,u),p=spine(k);
       if(layer===0)return p;
       const a=k*39-t*.154+layer*circle/5;
       const s=.104*Math.pow(Math.max(.0,Math.sin(Math.PI*u)),.60)*(1-.55*advance);
       return add(p,[s*Math.cos(a)*.93,s*Math.sin(a*1.22+layer*.55),s*Math.sin(a+layer*.58)])
     }
     const size=1-.48*advance;
     thread(164,u=>flow(u,0),.144*size,.98*fade,1.04,true);
     thread(120,u=>flow(u,0),.248*size,.20*fade,.9);
     for(let j=1;j<=5;j++)thread(116,u=>flow(u,j),(.017+.004*(j%3))*size,(.48+.13*(j%2))*fade,1.18);
     light=spine(lead);power=fade*1.93;
     mote(light,.24*size,1.32*fade,true);
     mote(light,.39*size,.56*fade,false);
     if(t<32)mote(spine(tail),.135,fade,true);
     for(let i=0;i<98;i++){
       const age=fract(seed(i+10)+t*(.011+.01*seed(i+430)));
       const v=fract(seed(170+i)+.0152*t);
       const c=flow(v,1+i%5),mu=(.04+.12*age)*size;
       const P=add(c,[mu*(seed(i+766)-.5)*2,mu*age,mu*(seed(i+664)-.5)*2]);
       mote(P,(i%13===0?.053:.012+.035*seed(i+966))*size,
         Math.sin(Math.PI*age)*Math.sin(Math.PI*v)*fade,i%13===0);
     }
   }
   // Split ring. Each beam begins on a separate opening, curves into a mesh-bound
   // contact and extinguishes. The outbound paths are newly emitted, after the pulse.
   if(!first&&t>=8&&t<90){
     const seeds=[
       [6,.08,-.04,.137],[6,.119,-.226,-.01],[1,.234,.303,.17],
       [12,.135,-.202,.111],[9,-.12,-.35,.106],[1,-.243,.095,.094],
       [3,-.162,-.022,.033],[1,-.164,.615,.153],[1,-.228,.583,-.164],
       [1,.139,.677,-.167],[1,.20,.357,-.13],[1,-.206,.234,-.158],
       [1,.23,.05,.123],[6,.147,.043,-.06],[3,-.115,-.283,.119],[1,.06,.426,.188]
     ];
     for(let j=0;j<16;j++){
       const n=seed(j+8),h=seed(j+61),a=j*circle/16+ang;
       const target=joint(...seeds[j]),start=turn0(a);
       const side=Math.sign(target[0])||1,clearance=(.35+.64*n)*side;
       const p1=add(start,[Math.cos(a+.45)*(.29+.25*h),.29*Math.sin(a+.41),-.13+.48*n]);
       const p2=add(target,[clearance,.48*(n-.36),seeds[j][3]<0?-.50:.37]);
       const step=cap((t-10-h*6)/(18+n*11));
       const end=wave(.0,1,step),from=wave(.43,1.17,step+(step===1?cap((t-28-h*6-n*11)/14):0));
       const spark=wave(9,16,t)*(1-wave(25,31,t));
       const source=turn0(a+circle/16*release);
       if(spark>0)mote(source,.087+.05*n,spark*.91,j%4===1);
       if(end>from+.0001){
         const path=u=>connect(start,p1,p2,target,mix(from,end,u));
         const gain=wave(.0,.15,step)*wave(.0,.19,end-from);
         thread(33,path,.028+.026*h,.79*gain,1.32,j%3===0);
         thread(25,path,.089,.21*gain,.83);
         mote(path(1),.06+.052*h,gain*1.14,j%3===1);
         for(let i=0;i<5;i++){
           const u=fract(.042*t+seed(j*19+i));
           mote(add(path(u),[.026*Math.sin(i*7+j),.032*Math.cos(i+j),-.02]),.031,gain*Math.sin(u*Math.PI))
         }
       }
       const pulse=bell(t-(28+h*6+n*11),3.44);
       if(pulse>.01)mote(target,.14+.053*h,1.27*pulse,j%3!==0);
       const peel=45+seed(j+35)*7;
       const l=cap((t-peel)/(20+6*h));
       if(t>peel-3&&t<peel+38){
         const origin=target;
         const phi=turn+circle*(j/16);
         const join=atCuff(phi,.274,.035*Math.sin(a));
         const fan=add(origin,[.12+.55*side,.53*(h-.47),.6+.49*n]);
         const pull=add(join,[.072+Math.cos(a)*.48,.62*Math.sin(a),.23+.275*h]);
         const lead=.28*l+.72*wave(0,1,l);
         const tail=wave(peel+12,peel+31+3*h,t);
         const fade=wave(peel-3,peel+3,t)*(1-wave(peel+22,peel+35,t));
         const path=u=>connect(origin,fan,pull,join,mix(tail,lead,u));
         if(lead>tail+.003){
           thread(30,path,.027+.019*h,.81*fade,1.33,j%3===1);
           thread(24,path,.085,.17*fade,.83);
           mote(path(1),.069+.029*n,fade,j%3===1);
           for(let i=0;i<4;i++){
             const u=fract(.046*t+seed(j*21+i+2));
             mote(add(path(u),[.039*Math.sin(i*7+j),.04*Math.cos(i+j),.039]),.026,fade*Math.sin(u*Math.PI))
           }
         }
         mote(origin,.082,.97*bell(t-peel,4.1),j%2===0);
         mote(join,.108,.66*bell(t-peel-21-6*h,3.5),j%4===0);
       }
     }
     light=blend([.05,1.05,-.1],W.ctr,wave(40,76,t));power=.62*wave(8,33,t)*(1-wave(69,89,t));
   }
   // Draw the luminous strand directly on the same indexed angle as the growing solid cuff.
   const born=wave(66,79,t)*(1-wave(92,101,t)),k=W.amount;
   if(born>.0001){
     const gather=wave(66,83,t);
     const turnPath=(u,j)=>{
        const a=turn+circle*(k-(1-u)*(.54+.31*gather))+j*.296;
        const r=.266+(.008+.061*(1-gather))*Math.sin(2*a+t*.23+j);
        return atCuff(a,r,.11*(1-u)*Math.sin(.282*t+j*1.44)+.024*j)
     };
     for(let j=-1;j<=1;j++)thread(72,u=>turnPath(u,j),j===0?.058:.021,born*(j===0?.95:.63),1.35,j===0);
     light=atCuff(turn+circle*k,.265,.002);
     mote(light,.155,born*1.12,true);
     power=born*1.4;
     for(let j=0;j<36;j++){
       const age=fract(seed(54+j)+t*(.024+.012*seed(21+j)));
       const p=atCuff(turn+circle*(k-age),.251+.134*age*(1.-.6*phase),(.22*seed(j+78)-.11)*age);
       mote(p,.021+.015*seed(j+238),born*Math.sin(Math.PI*age)*.97,j%8===0)
     }
   }
   if(flash>.003){
      for(let i=0;i<8;i++)mote(atCuff(turn+circle*i/8,.268),.084,flash*.77,true);
      const rip=wave(88,104,t);
      thread(96,u=>atCuff(turn+u*circle,.26+.24*rip),.014,flash*.76,1.21)
   }
   return {release,lens,light,power,turn,body,ignite:ready,flash,phase:t<9?'起势':t<32?first?'抽丝':'分光':t<48?first?'绕身':'入体':t<73?first?'游臂':'聚腕':t<95?'凝镯':'成环'};
 }
