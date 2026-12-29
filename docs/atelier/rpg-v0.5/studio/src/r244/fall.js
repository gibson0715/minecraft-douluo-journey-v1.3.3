 // Use the support function of the actual rotated triangle set, then the
 // first crossing of the floor. Each body has its own time of first impact.
 function shardPose(piece,age,q){
   const lip=piece.role==='lip',whole=piece.role==='body',half=piece.role==='half',cross=piece.role==='cross',j=piece.id;
   const maul=q.v.source==='hammer',shock=q.v.source==='shock',fire=q.v.source==='burn',hard=q.v.strong;
   const delay=lip?.21+.052*piece.pass:cross?.053*piece.pass:maul?.034*j:shock?.042*j:0;
   const life=Math.max(0,age-delay),x=piece.p;
   const direction=piece.axis,amplitude=whole?.127:lip?.82:half?hard?.456:.319:cross?.61+.206*Math.sin(j*1.72):maul?.818:.658;
   const dist=1-Math.exp(-life*(maul?1.068:.825));
   const tumbleSign=piece.side,turn=piece.role==='node'?1.06:lip?2.25:.67,seed=j*19.251+6.335;
   const launch=whole?.038:lip?.19:maul?.18+.14*dice(seed+2):shock?.176:half?.077:.135;
   const gravity=maul?.189:lip?.136:.108;
   function orbit(h){
     const k=sm(0,whole?7.8:lip?5.1:6.83,h);
     const p=poseAt([0,0,0],whole?1.384*k:k*tumbleSign*(.517+dice(seed)*.53)*turn,
        k*(whole?.236:lip?2.34:.642)*Math.cos(j*11),-tumbleSign*k*(whole?.296:half?.251:lip?2.36:.849));
     let small=Infinity;
     const m=piece.mesh;
     for(let v=0;v<m.length;v+=6)small=Math.min(small,m[v]*p[1]+m[v+1]*p[5]+m[v+2]*p[9]);
     const center=x[1]+launch*h+(whole?0:direction[1])*(1-Math.exp(-h*.97))*amplitude-.5*gravity*h*h;
     return{m:p,h:center,ground:.013-small,bottom:center+small-.013}
   }
   if(piece.touch===undefined){
     let lo=0,hi=12;
     // Avoid a false landing on the starting frame when a foot lifts off.
     for(let k=0;k<12;k++){let mid=(lo+hi)*.5;if(orbit(mid).bottom>0)lo=mid;else hi=mid}
     piece.touch=hi;piece.delay=delay;
   }
   const dt=life-piece.touch,a=orbit(life);
   const rebound=maul?.244:shock?.079:lip?.136:whole?0:.067;
   const hop=dt<0?0:dt<2.83?rebound*4*(dt/2.83)*(1-dt/2.83):dt<4.24?rebound*.18*Math.sin((dt-2.83)*Math.PI/1.41):0;
   const slide=maul?.213:lip?.189:.094,drift=slide*sm(0,4.3,dt);
   a.m[12]=x[0]+direction[0]*(dist*amplitude+drift)+dist*(cross?.239*Math.sin(j*2.4):piece.side*(half?.061:whole?.04:.156));
   a.m[13]=dt<0?Math.max(a.h,a.ground):a.ground+hop;
   a.m[14]=x[2]+direction[2]*(dist*amplitude+drift)+dist*(shock?.161:half?.091:cross?.313*Math.cos(j*1.9):.232);
   const start=maul?Math.max(5.19,piece.touch+2.55):lip?3.41:whole?6.78:shock?4.81+1.234*dice(seed+1):4.57+1.81*dice(seed);
   const span=lip?7.34:maul?9.526:whole?10.448:shock?9.432:9.17;
   const prog=clamp((life-start)/span);
   const front=-.191+1.393*prog;
   return{pose:a.m,dt,hop,front,prog,delay,when:start,span,age:life,ground:a.ground}
 }
 function placeShard(piece,life,q){return shardPose(piece,life,q)}
