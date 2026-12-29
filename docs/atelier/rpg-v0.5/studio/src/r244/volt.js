 // Drawing a curved channel uses a shared, depth-tested, camera-facing
 // strip. This is a local emitter and a surface reflection, not a screen pass.
 let viewEye,viewUp,viewRight;
 const glow=[],fog=[],scratches=[];
 const dice=i=>{let a=Math.sin(i*12.76312+2.14)*41322.6156;return a-Math.floor(a)};
 const cold=[.063,.323,1],iceColor=[.241,.748,1],plasma=[.926,1,1],violet=[.302,.111,.872];
 const unitOr=(v,backup)=>len(v)>.0001?norm(v):backup;
 function beginDischarge(t,Q){
   glow.length=fog.length=scratches.length=0;
   const v=Q.v,dt=t-v.burst;
   const w=pressTint(t,Q)+(v.source==='charged'?.42*bell(t,Q.third-.24,Q.third+.21,v.burst+1.8):0);
   if(w>0)g.uniform4f(loc.storm,...add(cutPoint(Q,t),[-.13,-.087,-.14]),w*1.58);
   else g.uniform4f(loc.storm,0,0,0,0)
 }
 function finishDischarge(t,Q){
   sheet(scratches);sheet(fog);sheet(glow,true);
   window.diag236={pieces:debugParts,detail:shardFor===Q&&shardSet?shardSet.map(v=>v.role):[],
    lightVerts:glow.length/7,soot:scratches.length/7,branches:arcCount,cutHits:Q.v.direct?Q.v.hits.length:0,
    meshes:buffers.size};
   arcCount=0
 }
 function ellipse(out,o,x,y,color,intensity,rad=[0,.073,.225,.52,1],gain=[1,.91,.46,.112,0],rag=0){
   if(intensity<.006)return;
   const rows=[],steps=20;
   for(let i=0;i<=steps;i++){
    const t=i*Math.PI*2/steps,dir=add(scale(x,Math.cos(t)),scale(y,Math.sin(t)));
    const r=1+rag*(dice(i%steps+1.1)-.5);
    rows.push(rad.map((u,j)=>[...add(o,scale(dir,u*r)),...color,intensity*gain[j]]))
   }
   strip(out,rows)
 }
 function bloom(o,r,p,c=cold){
   if(p<=.004||r<.0001)return;
   ellipse(glow,o,scale(viewRight,r),scale(viewUp,r),c,p);
 }
 function chargeLine(out,points,width,style,taper=0,weight=null){
   if(points.length<2||width<=.0001)return;
   const rows=[];let prev=null;
   for(let i=0;i<points.length;i++){
    const p=points[i],v=sub(points[Math.min(points.length-1,i+1)],points[Math.max(0,i-1)]),eye=sub(viewEye,p);
    let right=unitOr(cross(v,eye),prev||viewRight);
    if(prev&&dot(right,prev)<0)right=scale(right,-1);
    prev=right;
    const f=i/(points.length-1),r=width*(1-taper*f),G=weight?weight(f):1;
    rows.push(style.map(([s,col,k])=>[...add(p,scale(right,s*r)),...col,G*k]))
   }
   strip(out,rows)
 }
 let arcCount=0;
 function branchPath(start,end,id,age,n=4,planar=false,chaos=1){
   const L=len(sub(end,start)),D=unitOr(sub(end,start),[0,0,1]);
   const A=unitOr(cross(D,Math.abs(D[1])>.932?[0,0,1]:[0,1,0]),[1,0,0]),B=cross(D,A);
   // Endpoints and low-frequency joints persist. The tips breathe, the
   // conductor does not change identity every time a frame is redrawn.
   let arr=[start,end];
   for(let j=0;j<n;j++){
    const next=[];
    for(let h=0;h<arr.length-1;h++){
     const key=1.313+id*8.57+j*142.01+h*11.034,span=L*.212*Math.pow(.571,j)*chaos;
     const a=arr[h],b=arr[h+1],m=mv(a,b,.324+.347*dice(key));
     const f=(dice(key+.41)*2-1)*.847+.114*Math.sin(1.9*age+key),y=(dice(key-.27)*2-1)*.712+.148*Math.sin(1.237*age-key);
     let v=add(m,add(scale(A,span*f),scale(B,planar?0:span*y)));
     if(planar)v[1]=.023+.007*dice(key+3.14);
     else v[1]=Math.max(.025,v[1]);
     next.push(a,v)
    }
    next.push(end);arr=next
   }
   return arr
 }
 function trim(path,start,end){
   const L=path.length-1,lo=clamp(start)*L,hi=clamp(end)*L;
   if(hi-lo<.003)return [];
   const at=h=>mv(path[Math.floor(h)],path[Math.min(L,Math.floor(h)+1)],h-Math.floor(h));
   return [at(lo),...path.slice(Math.floor(lo)+1,Math.ceil(hi)),at(hi)]
 }
 const corona=[[-9,cold,0],[-4.4,cold,.095],[-1.6,cold,.535],[-.65,iceColor,.923],[0,plasma,1],[.65,iceColor,.923],[1.6,cold,.535],[4.4,cold,.095],[9,cold,0]];
 const hair=[[-3.9,cold,0],[-1.04,iceColor,.646],[0,plasma,1],[1.04,iceColor,.64],[3.9,cold,0]];
 function current(a,b,id,age,width,alpha,opts={}){
   const {forks=0,ground=false,low=0,high=1,taper=.59,depth=4,chaos=1,pulse=-1}=opts;
   const L=len(sub(b,a));if(alpha<.009||width<.00025||high-low<.004||L<.018)return;
   const path=branchPath(a,b,id,age,depth,ground,chaos),active=trim(path,low,high);
   if(active.length<2)return;
   arcCount++;
   const amp=f=>alpha*(.835+.164*Math.sin(1.77*age+id+f*7.27)+.524*Math.exp(-Math.pow((f-pulse)*6,2)));
   chargeLine(glow,active,width,depth<4?hair:corona,taper,amp);
   if(depth>=4&&width>.012){
    chargeLine(glow,active,width*.455,[[-1,iceColor,0],[0,plasma,.934],[1,iceColor,0]],taper,amp);
    glowKnot(active[Math.floor(active.length*.51)],width*8,.278*alpha)
   }
   for(let j=0;j<forks;j++){
    const a0=(j+.245+.383*dice(id*9.3+j*19.14))/forks;
    const ix=clamp(Math.round((path.length-1)*a0),1,path.length-2),frac=ix/(path.length-1);
    if(frac<low||frac>high)continue;
    const v=path[ix],key=id*17.33+j*1.316+43.1;
    const D=norm(sub(b,a)),R=unitOr(cross(D,Math.abs(D[1])>.93?[1,0,0]:[0,1,0]),viewRight);
    const up=cross(D,R),side=j%2?1:-1;
    const axis=norm(add(add(scale(D,.28+dice(key+.18)*.62),scale(R,side*.804)),scale(up,ground?0:(dice(key+.61)-.5)*1.5)));
    const to=add(v,scale(axis,L*(.12+.267*dice(key))*(1-.42*frac)));
    to[1]=ground?.024:Math.max(.033,to[1]);
    const f=clamp((high-frac)*6);
    current(v,to,key,age,width*(.39+.165*dice(key+1.56)),alpha*(.53+.41*dice(key-.6)),{depth:3,ground,taper:.97,high:f,chaos:1.15});
   }
 }
 function glowKnot(o,r,p){
  bloom(o,r,p,cold);bloom(o,r*.36,p*.65,iceColor)
 }
 function hotSurface(P,j,s,t,w){
  if(w<=0)return;
  const G=add(P,[0,.009,0]),U=[s,0,0],V=[0,0,s*.712];
  ellipse(scratches,G,U,V,[.017,.019,.041],.77*w,[0,.26,.62,.97,1],[1,.944,.71,.127,0],.433);
  ellipse(glow,add(G,[0,.002,0]),scale(U,.82),scale(V,.79),[.182,.267,.641],Math.exp(-.41*t)*.759*w);
  const theta=2.41*j+.4;
  for(let k=0;k<4;k++){
    const a=theta+k*1.57+.15*dice(j*5+k),dir=[Math.cos(a),0,Math.sin(a)];
    let pts=branchPath(G,add(G,scale(dir,s*(.69+.48*dice(5*j+k)))),j*9+k,0,3,true,.941);
    pts.forEach(p=>p[1]=.013);
    chargeLine(scratches,pts,.048*s,[[-1,[.019,.018,.034],0],[0,[.039,.028,.026],w],[1,[.03,.027,.026],0]],.912)
  }
 }
 function liveNode(Q,piece,u,fade,life){
   if(piece.role==='lip')return;
   const j=piece.id,anchor=[u[12],u[13],u[14]],P=add(anchor,[-.109*fade,.018*fade,-.081*fade]);
   const L=Math.min(.376,piece.radius)*fade;
   const w=(1-sm(1.12,6.7,life))*(.651+.298*Math.sin(j*3+life*3.25));
   if(w<.036)return;
   const dest=add(P,scale(norm([Math.cos(j*1.13),.63*Math.sin(j*2.25),Math.sin(j*1.13)]),L));
   dest[1]=Math.max(.03,dest[1]);
   current(P,dest,371+j,life,.014*fade,w,{depth:3,forks:j%2,chaos:1.48});
   if(Q.v.source==='shock'&&life<3.61&&j%2===1)current(add(originOf(Q),[-.1,.03,-.07]),P,j+143,life,.021,w*.78,{depth:3,chaos:1.48});
   glowKnot(P,.257*fade,.347*w)
 }
 function electricGraph(t,Q,F){
   const v=Q.v;if(!v.fatal||!['shock','charged'].includes(v.source)||t<Q.third)return;
   const age=t-Q.third,dt=t-v.burst,spot=cutPoint(Q,t),o=add(spot,[-.164,-.012,-.132]);
   const contact=add(spot,[-.185,.286,-.19]);
   const tip=add(spot,[.236,-.258,-.216]);
   if(v.source==='charged'){
     const power=clamp(1-sm(.25,3.9,dt));
     if(power>0){
       current(contact,tip,8,age,.024,power,{forks:2,high:sm(-.3,.62,age),pulse:clamp(age)});
       const end=add(o,[-.38,-.31,.145]);
       current(tip,end,18,age,.013,.87*power,{forks:1,high:sm(.26,1.1,age)});
       glowKnot(o,.491,power*.355)
     }
     return
   }
   const floor=add(originOf(Q),[0,-1.016,0]);
   const pre=sm(-.24,1.086,age)*(1-sm(-.41,.79,dt));
   const flash=bell(dt,-.127,.33,2.18)+.222*bell(dt,1.47,1.926,2.952);
   if(dt<1.01){
    const drawBack=sm(-3.74,-.433,dt);
    const watch=1-sm(-.594,.71,dt);
    current(contact,tip,8,age,.015,.72*pre,{high:sm(-.2,.975,age),forks:1});
    const spokes=[[-.52,.521,.017],[.482,.517,-.112],[.26,-.71,-.135],[-.24,-.717,-.123],[.044,.881,-.243]];
    for(const [j,r] of spokes.entries()){
      const start=add(spot,r),a=mv(start,o,drawBack*.252);
      const high=sm(j*.384-.123,j*.384+1.29,age);
      current(o,a,119+j,dt,.018+.009*drawBack,watch*(.421+.463*drawBack),{high,low:Math.max(0,drawBack-.79),forks:j%2+1,chaos:.847,pulse:1-drawBack});
      if(drawBack>0)current(a,o,123+j,dt,.012,pre*.74,{high:drawBack,chaos:.77})
    }
    const aperture=1-sm(-2.72,-.074,dt);
    for(let j=0;j<14;j++){
      const a=j*2.4,r=(.24+.505*dice(j))*aperture;
      const tail=add(o,[r*Math.cos(a),r*Math.sin(a),-.128]);
      const end=mv(tail,o,.815);
      chargeLine(glow,[tail,end],.014,hair,.76,f=>pre*.78*(1-f)*drawBack)
    }
    glowKnot(o,.32+.42*drawBack,(.257+.236*drawBack)*pre);
    bloom(contact,.22,.342*pre,iceColor)
   }
   if(dt<0)return;
   const reach=sm(-.09,.957,dt);
   if(dt<4.56){
    // The brightest return starts at the same junction. Three primary
    // axes, asymmetric forks, grounded tails and two finer ligaments.
    const dirs=[[-.885,.92,.28],[.496,1.03,-.29],[.916,.466,1.34],[-.67,-.907,1.04],[.772,-.936,-.096],[-.87,-.035,-.426],[.289,.11,1.721],[.437,-.733,.997]];
    for(const [j,axis]of dirs.entries()){
     const start=.107*(j%3),life=dt-start,p=sm(-.06,.536+.109*(j%4),life),fade=1-sm(.742+1.12*dice(j+13),3.46+.55*dice(j),life);
     const end=add(o,axis);end[1]=Math.max(.032,end[1]);
     const low=sm(.81,3.21,life)*.848;
     const amp=fade*(.824+.142*Math.cos(life*5+j))*(j===3||j===1||j===2?1.12:.841);
     current(o,end,35+j,dt,.028+.013*(j%3===1),amp,{forks:j<5?3:2,high:p,low,depth:j<5?5:4,taper:.86,chaos:.968,pulse:clamp(1.73*life)});
     if(p>=.98&&end[1]<.16)glowKnot(end,.271,fade*.49)
    }
    if(flash>0){
     ellipse(glow,o,scale(viewRight,1.17),scale(viewUp,.044),iceColor,.59*flash);
     ellipse(glow,o,scale(viewRight,.066),scale(viewUp,.662),violet,.481*flash);
     bloom(o,.816,flash*.927);bloom(o,.438,flash*.772,iceColor);bloom(o,.242,flash*.719,plasma)
    }
    for(let j=0;j<32;j++){
      const f=clamp((dt-.185*dice(j+25))/(2.39+1.34*dice(j+2)));
      const a=j*2.4,len0=.45+.88*dice(j+1.916);
      const dir=scale([Math.cos(a),Math.sin(a)*1.047,Math.sin(13*a)*.765],len0);
      const path=[.158,.058,0].map(delta=>{
       const q=clamp(f-delta),p=add(o,scale(dir,1-(1-q)**2));
       p[1]=Math.max(.019,p[1]-.565*q*q);return p
      });
      chargeLine(glow,path,.004+.009*dice(j*2.22),hair,.284,f1=>.938*(1-f)*f1*reach)
    }
   }
   if(dt>=.29&&dt<20.5){
    const u=dt-.29,b=sm(.22,1.47,u),fade=1-sm(3.25,10.43,u);
    hotSurface(floor,4,.925,u,b*(1-sm(8,20,u)));
    const source=add(floor,[0,.026,0]);
    if(u<3.1)current(o,source,134,u,.041,.845*(1-sm(.97,2.46,u)),{forks:3,low:sm(.64,2.44,u),high:sm(-.14,.64,u),taper:.337});
    for(let j=0;j<7;j++){
      const a=2.4*j+.14,L=.74+.954*dice(j*1.417+31.5),dt2=u-.19*(j%3),done=sm(.067,1.12,dt2);
      const p=add(source,[L*Math.cos(a),0,L*Math.sin(a)]);
      const flick=.515+.197*Math.sin(j*1.756+dt2*2.91)+.201*Math.cos(dt2*2.281+j*.921);
      const tip=sm(1.53,8.17,dt2);
      current(source,p,215+j,dt2,.021+.008*(j%2),(.16+flick)*fade,{ground:true,high:done,low:tip*.674,depth:4,forks:j%2+1,taper:.73,chaos:.956});
      if(done>0)ellipse(glow,mv(source,p,done),[.23,0,0],[0,0,.22],iceColor,.512*done*fade*flick)
    }
    for(let i=0;i<11;i++){
      const v=clamp((u-1.47*dice(i+4.87))/(6+4*dice(3*i+.711)));
      const p=add(source,[.49*Math.cos(i*2.4)+.127*Math.cos(i+5*v),.146+.854*v,.42*Math.sin(i*2.4)+v*.226]);
      const h=.139+.322*v;
      ellipse(fog,p,scale(viewRight,h),scale(viewUp,1.42*h),[.075,.096,.137],.309*Math.sin(Math.PI*v),undefined,undefined,.435);
      if(i%2===0)bloom(p,.086,.37*Math.sin(Math.PI*v),[.878,.327,.114])
    }
   }
 }
