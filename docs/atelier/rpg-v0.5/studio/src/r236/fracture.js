 // The two dominant masses survive a single cut. Only material inside a
 // small band around the severing plane may become secondary chips.
 function partition(Q){
  const v=Q.v,target=body(v.source==="shock"?v.burst:v.floorStart,Q),center=cutPoint(Q,v.floorStart),raw=[];
  const char=v.source==='shock',heat=v.source==='burn';
  const col=char?[.066,.08,.117]:heat?[.114,.041,.019]:!v.direct?[.128,.199,.264]:Q.c.strength==='off'?[.089,.146,.19]:[.226,.014,.035];
  const toModel=(ar,m,c)=>{
   const tri=[];
   for(let i=0;i<ar.length;i+=6)tri.push([...[0,1,2].map(j=>m[12+j]+ar[i]*m[j]+ar[i+1]*m[j+4]+ar[i+2]*m[j+8]),(c>>16&255)/255,(c>>8&255)/255,(c&255)/255]);
   raw.push(tri)
  };
  gather=toModel;
  try{spar(target,0,-1)}finally{gather=null}
  const pieces=[],emit=(tri,axis,side,role,pass=0)=>{
   if(tri.length)pieces.push({tri,axis,side,role,pass})
  };
  // Clip each convex box separately. A cape, arm or plate is never bridged
  // to another component by an artificial cross section.
  function split(tri,N,d){
   const neg=[],pos=[],b=dot(N,center)+d;
   for(const src of tri){
     let hi=-Infinity,lo=Infinity;
     for(const p of src){const h=dot(N,p)-b;hi=Math.max(hi,h);lo=Math.min(lo,h)}
     if(lo>=-.0001)pos.push(src);
     else if(hi<=.0001)neg.push(src);
     else{
      const a=fragment(src,N,b,false,col),z=fragment(src,N,b,true,col);
      if(a.length)neg.push(a);if(z.length)pos.push(z)
     }
   }
   return [neg,pos]
  }
  const hits=v.hits;
  if(v.direct&&hits.length===1){
   const {plane:N,tangent:D,dist}=hits[0],main=split(raw,N,dist);
   for(let h=0;h<2;h++){
    let side=h*2-1,keep=main[h],B=scale(N,side);
    if(v.strong){
     const band=split(keep,B,dist*side+(h?.067:.089));
     const dt=h?[-.248,-.117,.09,.184]:[-.159,-.047,.207,.319];
     let rest=band[0],saved=[...band[1]];
     // Two staggered, shallow notches per lip. The rest of the lip
     // stays attached to its parent even when it consists of many boxes.
     for(let i=0;i<4;i++){
      const tangent=norm(add(D,scale(B,.237*Math.sin(.4+i*2.7))));
      const [w,r]=split(rest,tangent,dt[i]);rest=r;
      if(!(i%2))saved.push(...w);
      else emit(w,norm(add(add(scale(B,.49),scale(D,i===1?-.98:.88)),[0,.216,side*.761])),side,'lip',i+h*5)
     }
     keep=saved.concat(rest)
    }
    emit(keep,B,side,'half')
   }
  }else if(v.direct){
    let groups=[{tri:raw,axis:[0,0,0],pass:0}];
    // Partition on actual accepted planes, never on a fixed grid.
    for(const hit of hits){
     const next=[];
     for(let i=0;i<groups.length;i++){
      const part=groups[i],both=split(part.tri,hit.plane,hit.dist);
      if(!both[0].length||!both[1].length||next.length+groups.length-i>=24){next.push(part);continue}
      both.forEach((tri,k)=>next.push({tri,axis:add(part.axis,scale(hit.plane,(k*2-1)*(.86+.07*hit.pass))),pass:hit.pass}))
     }
     groups=next
    }
    for(let p of groups)emit(p.tri,norm(p.axis),p.axis[1]<0?-1:1,'cross',p.pass)
  }else{
    // A charge breaks at material joints. No planar sword cuts on a
    // discharge. Each piece keeps its own surface as the current escapes.
    const group=Array.from({length:8},()=>[]);
    for(const tri of raw){
     const p=[0,1,2].map(k=>tri.reduce((s,a)=>s+a[k],0)/tri.length-center[k]);
     const h=p[1]>.39?0:p[1]<-.35?p[0]<0?1:2:Math.abs(p[0])>.274?p[0]<0?3:4:p[1]>.04?5:6;
     group[h].push(tri)
    }
    const dirs=[[.25,1,.24],[-.77,-.65,-.23],[.82,-.63,.23],[-1,.48,.52],[1,.28,-.4],[.19,.27,1],[-.34,-.51,-.59]];
    group.forEach((tri,j)=>{if(tri.length)emit(tri,norm(dirs[j]),dirs[j][1]<0?-1:1,'node',j)})
  }
  debugParts=pieces.length;
  return pieces.map((o,j)=>{
   const vert=o.tri.flat(),lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
   for(let p of vert)for(let a=0;a<3;a++){lo[a]=Math.min(lo[a],p[a]);hi[a]=Math.max(hi[a],p[a])}
   const mid=mv(lo,hi,.5);
   const arr=new Float32Array(vert.flatMap(V=>[...sub(V.slice(0,3),mid),...V.slice(3)]));
   let radius=0;
   for(let j=0;j<arr.length;j+=6)radius=Math.max(radius,Math.hypot(arr[j],arr[j+1],arr[j+2]));
   return {mesh:arr,p:mid,axis:o.axis,id:j,side:o.side,radius,role:o.role,pass:o.pass}
  })
 }
 function originOf(Q){return cutPoint(Q,Q.v.floorStart)}
 function placeShard(piece,life,q){
   const hard=q.v.strong||!q.v.direct,kind=piece.role,j=piece.id,
     lip=kind==='lip',half=kind==='half',cross=kind==='cross',power=q.v.source==='shock',fire=q.v.source==='burn';
   const lag=lip?.29+.044*piece.pass:cross?.055*piece.pass:power?.052*j:0;
   const age=Math.max(0,life-lag),f=clamp(age/10),fade=1-sm(lip?3.52:hard?5.73:4.91,lip?7.82:10.77,age);
   const push=half?(hard?.418:.316):lip?.674+.18*Math.sin(piece.pass+1):cross?.654+.251*Math.sin(1.7*j):.629;
   const dur=half?hard?3.25:4.36:power?3.15:3.54;
   const m=1-Math.exp(-age*3/dur),k=sm(0,7.43,age);
   const gravity=sm(lip?.94:1.05,9.58,age);
   const arc=(lip?.294:half?.081:.201)*Math.sin(f*Math.PI);
   const loc=add(add(piece.p,scale(piece.axis,push*m)),[m*(cross?.213*Math.sin(j*2.398):piece.side*(half?.047:.139)),arc+gravity*(fire?.67:-.825),m*(power?.161:half?.091:cross?.319*Math.cos(j*1.9):.22)]);
   const u=poseAt(loc,(half?.419:lip?2:1.18)*(1+j%4*.132)*k*piece.side,k*(lip?2.72:.415)*Math.cos(j*11),-piece.side*k*(half?.287:lip?2.92:.856));
   let minY=Infinity;for(let i=0;i<piece.mesh.length;i+=6)minY=Math.min(minY,fade*(piece.mesh[i]*u[1]+piece.mesh[i+1]*u[5]+piece.mesh[i+2]*u[9]));
   u[13]=Math.max(loc[1],.014-minY);
   return {pose:u,fade}
 }
