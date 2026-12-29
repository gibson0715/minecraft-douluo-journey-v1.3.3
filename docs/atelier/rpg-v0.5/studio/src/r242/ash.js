 // One local-space value field drives both the disappearing surface
 // and the time/location of the flecks leaving that surface.
 let ashInfo,ashColor,ashNodes=0;
 const cutTint=[.517,.892,1],coalTint=[.217,.493,1],dustTint=[.908,.502,.155];
 function ashSettings(q){
   const v=q.v,bolt=v.source==='shock',pound=v.source==='hammer',signed=v.direct;
   const warm=v.source==='burn',cold=v.source==='frost',venom=v.source==='toxin';
   return {mode:signed?1:bolt?2:3,bolt,pound,signed,warm,cold,venom,
     ribbon:signed?cutTint:bolt?coalTint:warm?[1,.31,.044]:cold?[.5,.968,1]:venom?[.409,.747,.153]:dustTint,
     dust:bolt?[.057,.069,.096]:pound?[.384,.271,.196]:warm?[.195,.114,.088]:cold?[.641,.884,1]:venom?[.231,.426,.115]:[.317,.359,.425]}
 }
 function resetAsh(q){
   g.uniform4f(loc.ashGate,0,0,0,0);
   const info=ashSettings(q);ashColor=info;
   ashInfo={flecks:0,mist:0,landings:[],mistPeak:0,impactDust:0,remains:0,mode:info.mode,meshScale:1,front:[],lip:0,main:0,shape:'',source:q.v.source};
   const planes=new Float32Array(24),hits=info.signed?q.v.hits:[];
   hits.forEach((h,i)=>planes.set([...h.plane,h.dist],4*i));
   g.uniform4fv(loc['ridges[0]'],planes);g.uniform1i(loc.ridgeCount,hits.length);
   g.uniform3fv(loc.contour,info.ribbon)
 }
 function solidDust(v){
   return .54*(.045*Math.sin(dot(v,[36.2,21.4,-41.5]))+.024*Math.cos(dot(v,[-47.42,75.6,54.7]))+.019*Math.sin(dot(v,[-121.3,83.71,-94.57]))+.06*Math.sin(dot(v,[11.47,-15.8,6.53])))
 }
 function compileErosion(piece,q,num){
   const src=piece.mesh,info=ashColor,offset=sub(piece.p,originOf(q));
   let extent=.01,area=0,faces=[];
   const depth=p=>{const v=add(p,offset);let d=4;
     for(const h of q.v.hits)d=Math.min(d,Math.abs(dot(h.plane,v)-h.dist));return d};
   const get=j=>[src[j],src[j+1],src[j+2]];
   for(let k=0;k<src.length;k+=18){
     const tri=[get(k),get(k+6),get(k+12)],weight=len(cross(sub(tri[1],tri[0]),sub(tri[2],tri[0])));
     if(weight<.000003)continue;
     for(let p of tri)extent=Math.max(extent,info.signed?depth(p):info.bolt?len(p):Math.abs(p[1]));
     area+=weight;faces.push({tri,area})
   }
   // For unsplit and very thin pieces the same field still works.
   extent=Math.max(info.signed?.073:.018,extent);
   const count=Math.max(9,Math.round((num<3?257:num<8?336:357)*(.64/num+.36*Math.min(1,area/50))));
   const flecks=[];
   for(let j=0;j<count&&faces.length;j++){
    const k=3.773+j*7.578+piece.id*1123.493;
    let w=(j+dice(k+99))*area/count;
    const {tri:[a,b,c]}=faces.find(f=>f.area>=w)||faces[faces.length-1];
    const pt=mv(a,mv(b,c,dice(k+.61)),Math.sqrt(dice(k+.153)));
    const q0=info.signed?depth(pt)/extent:info.bolt?Math.max(0,1-len(pt)/extent):clamp(.5+.5*pt[1]/extent);
    const value=.78*Math.min(1,q0)+.13+solidDust(add(pt,offset));
    const frac=clamp((value+.191)/1.393);
    flecks.push({pt,frac,k})
   }
   return {extent,offset,flecks}
 }
 function worldPos(p,m){
  return [0,1,2].map(i=>m[12+i]+p[0]*m[i]+p[1]*m[i+4]+p[2]*m[i+8])
 }
 function drawErosion(piece,life,q,num){
   const info=ashColor,maul=info.pound,power=info.bolt;
   const mat=piece.field||(piece.field=compileErosion(piece,q,num));
   const motion=placeShard(piece,life,q),{pose:m,prog,front,dt,hop}=motion;
   const hot=info.warm,ice=info.cold;
   ashInfo.landings.push({piece:piece.id,age:dt,lift:hop,at:piece.touch+piece.delay});
   ashInfo.front.push(front);ashInfo.shape=piece.role;
   if(piece.role==='half')ashInfo.main++;if(piece.role==='lip')ashInfo.lip++;
   if(prog<1){
     const ink=power?life<.53?0x93cef2:life<1.29?0x9d8d86:0x534954:hot?0xaf461d:info.venom?0x92aa57:ice?0x99cdf8:maul?0xe6d3bb:0xffecef;
     g.uniform3fv(loc.remnant,mat.offset);
     g.uniform4f(loc.ashGate,front,info.mode,mat.extent,prog>0?1:0);
     draw(piece.mesh,m,ink);
     g.uniform4f(loc.ashGate,0,0,0,0);ashInfo.remains++;
     if((power||q.v.source==='charged')&&life<7)liveNode(q,piece,m,1-prog,life)
   }
   if(maul&&dt>=0&&dt<7.6){
     ashInfo.impactDust++;
     const o=[m[12],.036,m[14]],u=clamp(dt/7.6),C=info.dust;
     const impact=sm(-.06,.38,dt)*(1-sm(.67,2.31,dt));
     for(let j=0;j<6;j++){
      const f=piece.id*.381+2.401*j,L=(.17+.421*dice(piece.id*44+j+1)),r=L*(.04+.957*Math.sqrt(u));
      const d=[Math.cos(f),0,Math.sin(f)],p=add(o,scale(d,r));
      p[1]+=.032+.205*u;
      const rad=.086+.257*Math.sqrt(u);
      ellipse(fog,p,scale(viewRight,rad),scale(viewUp,rad*.564),C,.487*sm(-.061,.817,dt)*(1-sm(1.278,6.652,dt)),undefined,undefined,.58);
      if(impact>0)chargeLine(glow,[add(o,scale(d,r*.91)),add(o,scale(d,r*1.55))],.007,hair,.83,x=>(1-x)*impact*.23)
     }
   }
   if(life<motion.when-1)return;
   for(const f of mat.flecks){
     const {k,frac,pt}=f,birth=motion.when+motion.span*frac+motion.delay;
     const age=life-birth,span=(power?5.7:maul?4.814:5.6)+3.93*dice(k-3.417);
     if(age<0||age>span)continue;
     // At most once per fleck and piece, even when the camera changes or
     // the viewer scrubs backwards. Reconstruct its launch position at birth.
     if(!f.birth){
       const m0=placeShard(piece,birth,q).pose,m1=placeShard(piece,birth-.116,q).pose;
       const a=worldPos(pt,m0),b=worldPos(pt,m1);
       f.birth=a;f.velocity=scale(sub(a,b),1/.116)
     }
     const u=age/span,lift=power?.571:maul?.369:.477;
     const drift=scale(f.velocity,Math.min(.876,age*.511));
     const curl=dice(k+2.617)*6.2832;
     let dir=add(scale(piece.axis,.37),[(dice(k-3)-.5)*.671,.744+.736*dice(k+.371),.41*(dice(k-.159)-.39)]);
     if(info.signed&&q.v.hits.length){
       const blade=q.v.hits[piece.pass%q.v.hits.length].tangent;
       dir=add(dir,scale(blade,(dice(k+.29)-.5)*.964))
     }
     const P=add(add(f.birth,drift),scale(dir,u*lift));
     P[0]+=.176*u*u+.092*Math.sin(curl+3.91*u)*u;
     P[2]+=.167*u*Math.cos(4.1*u+curl);
     P[1]=Math.max(.021,P[1]-.182*u*u);
     const a=sm(-.74,.41,age)*(1-sm(.363,1,u)),size=.0037+.0172*dice(k+16.84);
     const twist=curl+age*(.4+.61*dice(k+65)),co=Math.cos(twist),si=Math.sin(twist);
     const r=scale(add(scale(viewRight,co),scale(viewUp,si)),size*(.132+.704*Math.abs(Math.cos(1.532*age+curl))));
     const h=scale(sub(scale(viewUp,co),scale(viewRight,si)),size*(.582+1.01*dice(k+89)));
     const C=mv(info.dust,info.ribbon,(1-sm(.045,.263,u))*(power?.259:.71));
     const p0=add(P,r),p1=add(P,h),p2=sub(P,r),p3=sub(P,h);
     for(let v of [p0,p1,p2,p0,p2,p3])fog.push(...v,...C,a*(.51+.459*dice(k+1.584)));
     if(u<.54&&dice(k+19.51)>.659){
       const trail=scale(dir,(.072+.124*dice(k+31))*(1-u));
       chargeLine(glow,[sub(P,trail),P],size*.798,[[-1,info.ribbon,0],[0,info.ribbon,.76],[1,info.ribbon,0]],.167,x=>x*a*(1-u/.54))
     }
     if(dice(k+8.35)>.795){
       const R=(power?.293:.214)*(.54+.74*u);
       ellipse(fog,P,scale(viewRight,R),scale(viewUp,R*.739),info.dust,a*(power?.314:.193),undefined,undefined,.326)
     }
     ashInfo.flecks++
   }
 }
 function veil(t,Q){
   if(Q.c.strength==='off'||!Q.v.fatal)return;
   const life=t-Q.v.burst;if(life<1.21||life>15.481)return;
   const {bolt,pound,signed,warm,cold,venom}=ashColor;
   if(warm||cold||venom)return;
   const hard=Q.v.strong,n=hard?23:10;
   const C=bolt?[.286,.059,.068]:[.512,.026,.051];
   const intensity=(hard?.298:.131)*(Q.c.strength==='mid'?.59:1)*(bolt?.387:1);
   const core=originOf(Q);
   for(let j=0;j<n;j++){
     const k=4.118*j+3.145,D=signed?Q.v.hits[j%Q.v.hits.length].tangent:[Math.cos(k),.31,Math.sin(k)];
     const dt=life-(pound?3.617:1.386)-2.23*dice(k+.54),span=hard?10.2:6,u=dt/span;
     if(u<0||u>1)continue;
     const r=.089+dice(k+.33)*.183+(hard?.317:.177)*u;
     const dir=scale(D,(dice(k+.399)-.46)*(hard?1.67:.932));
     const p=add(core,scale(dir,.126+1.12*Math.sqrt(u)));
     p[0]+=-.142+.119*Math.sin(k+2*u)+.29*u*u;
     p[1]+=(pound?-.746:.083-.362*sm(3,9,life))+(.087+.193*dice(k-.742))*u+.197*(dice(k+.33)-.5);
     p[2]+=-.256+.299*Math.cos(k);
     const a=intensity*sm(0,.253,u)*(1-sm(.294,1,u))*(.57+.55*dice(k+.731));
     ellipse(fog,p,scale(viewRight,r*1.32),scale(viewUp,r),mv(C,[.229,.016,.035],dice(k+1.936)*.82),a,[0,.166,.441,.731,1],[1,.891,.541,.19,0],.357);
     ashInfo.mist++;ashInfo.mistPeak=Math.max(ashInfo.mistPeak,a)
   }
 }
 function collapse(t,q,F){
    if(!F.active)return;
    const life=t-q.v.burst;if(life<0)return;
    const key=(q.c.strength==='off'?0:1)+(q.c.split?2:0);
    if(shardFor!==q||piecesShade!==key){disposePieces();shardSet=partition(q);shardFor=q;piecesShade=key}
    for(let part of shardSet)drawErosion(part,life,q,shardSet.length);
    debugParts=q.c.split?ashInfo.remains:0;
    veil(t,q)
 }