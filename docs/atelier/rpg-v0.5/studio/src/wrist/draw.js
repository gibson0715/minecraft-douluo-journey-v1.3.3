
 const cuts=DATA.sword.map(floats);
 function skeleton(t,view){
   const attack=wave(75,79,t)*(1-wave(100,106,t));
   const pose=rest.slice();
   if(attack>.0001){
     const idx=cap((t-79)*36/21,0,36),j=Math.floor(idx),f=idx-j;
     for(let n=0;n<272;n++)pose[n]=mix(rest[n],mix(cuts[j][n],cuts[Math.min(36,j+1)][n],f),attack)
   }
   const aim=wave(6,23,t)*(1-wave(66,77,t)),twist=wave(34,56,t)*(1-wave(60,76,t));
   const breathe=.01*Math.sin(t*.109);
   const motion=frameAt(0,breathe,0,Math.sin(t*.08)*.027);
   for(let b=0;b<17;b++){
     const m=pose.subarray(b*16,(b+1)*16);
     if(b>=6&&b<=8){
       const tilt=frameAt(.396,1.35,.15,.53*aim,-.574*aim,-.1*twist);
       m.set(relative(modify(tilt,-.396,-1.35,-.15),m));
     }
     if(b>=6&&b<=8&&view===2){
       // A presenter offset is shared by the entire visible arm and cuff.
       const lift=1-.52*attack;
       m[12]-=.041*lift;m[13]+=.151*lift;m[14]+=.351*lift;
     }
     if((b>=3&&b<=5||b===15)&&view===2){
        const draw=frameAt(-.198,1.49,.078,.245*(1-attack),-.596*(1-attack));
        m.set(relative(modify(draw,.241,-1.413,.211),m))
     }
     m.set(relative(motion,m))
   }
   if(twist>0){
     const parent=pose.slice(7*16,8*16),axis=turn(I,1,twist*1.72);
     const inv=I.slice();for(let h=0;h<3;h++)for(let m=0;m<3;m++)inv[4*h+m]=parent[4*m+h];
     const rot0=relative(relative(parent,axis),modify(inv,...mul(xyz(parent),-1)));
     for(let n=7;n<=8;n++){let h=pose.subarray(n*16,n*16+16);h.set(relative(rot0,h))}
   }
   if(view===2){
     const wrist=pose.slice(112,128);
     const centre=xyz(modify(wrist,0,-.146,0));
     // Apply one stable view-rig offset to the complete left arm, never the bracelet.
     const x=.459-centre[0], lateral=.5*(x+Math.hypot(x,.018));
     const shift=wave(72,80,t)*(1-wave(98,105,t));
     for(let b of [6,7,8]){
       pose[b*16+12]+=lateral;
       pose[b*16+13]-=.102*shift;
       pose[b*16+14]+=.087*shift
     }
   }
   return pose
 }
 function motionState(t,cam){
   const mats=skeleton(t,cam);
   const M=mats.slice(112,128);
   const axis=norm(offset(M,1)),u=norm(cross(axis,offset(M,2))),v=norm(cross(u,axis));
   const mount=I.slice();mount.set(u,0);mount.set(axis,4);mount.set(v,8);
   const ctr=add(xyz(M),mul(axis,-.146));mount.set(ctr,12);
   const up=t>108?1-wave(108,133,t):wave(5,30,t);
   const k=t>108?1-wave(108,118,t):wave(28,40,t);
   const path=cubic([0,.692,-1.43],[1.57,.58,-1.18],[1.38,1.62,1.16],ctr,up);
   const rx=norm(blend([1,0,0],u,up)),ry=norm(blend([0,1,0],axis,up));
   const rz=norm(cross(rx,ry)),ru=norm(cross(ry,rz));
   const angle=-rad(t+46),radius=mix(.78,.279,wave(0,.85,up));
   return {t,mats,axis,u,v,angle,ctr,mount,amount:k,ring:up,path,ru,rz,radius}
 }
 function perspective(cam,spin){
   const [eye0,aim,fov]=[
    [[3.27,2.04,3.61],[.16,.95,-.19],35],
    [[2.34,1.96,.79],[.375,1.25,.503],24.2],
    [[0,1.674,.068],[0,1.428,1.37],69],
    [[1.92,2.84,.43],[.38,1.19,.38],26],
    [[.12,2.07,-3.98],[.53,.97,-.11],39]
   ][cam];
   let w=sub(eye0,aim),cs=Math.cos(spin),sn=Math.sin(spin);
   const eye=cam===2?eye0:add(aim,[w[0]*cs+w[2]*sn,w[1],w[2]*cs-w[0]*sn]);
   const d=norm(sub(aim,eye)),r=norm(cross(d,[0,1,0])),u=cross(r,d);
   fovScale=1/Math.tan(rad(fov*.5));viewEye=eye;viewRight=r;viewUp=u;
   g.uniform3fv(loc.eye,eye);g.uniform3fv(loc.front,d);g.uniform3fv(loc.rightward,r);g.uniform3fv(loc.upward,u);g.uniform1f(loc.invtan,fovScale);
   return [...eye,...d,fov]
 }
 function pavilion(){
   box(I,0x274259,0,-.138,0,36,.272,36,1);
   for(let d of [-1,1]){
    for(let x=-8;x<=8;x+=4){
     tallLamp(x,d*5.8,1.12);
     tallLamp(x+1,d*9,1.8)
    }
    for(let x of [-6,6])for(let z of [-3,0,3])tallLamp(x,z)
   }
   for(let s=0;s<4;s++){
    const m=frameAt(0,0,0,s*Math.PI/2);
    box(m,0x1a2b39,0,.406,6,11.66,.812,.24);
    box(m,0x4a5c61,0,.804,6,11.91,.09,.29);
    box(m,0x90774c,0,.717,5.871,11.85,.028,.016);
    box(m,0x233a51,0,1.62,10.21,21,3.24,.44);
    box(m,0x253e4a,0,3.31,10.21,21,.15,.62);
    for(let i=-5;i<=5;i++){
      box(m,0x305368,i,.403,5.845,.07,.67,.025);
      box(m,0x304b5a,i*2,1.81,9.78,.42,3.61,.63);
      box(m,0xe8b063,i*2,2.31,9.416,.14,.29,.036,3)
    }
   }
 }
 let courtMesh;
 function stone(){
   if(!courtMesh){
    const all=[[],[],[],[]];
    baking=(ar,m,c,k)=>{
      const l=all[k];for(let i=0;i<ar.length;i+=6){
       for(let j=0;j<3;j++)l.push(m[j]*ar[i]+m[4+j]*ar[i+1]+m[8+j]*ar[i+2]+m[12+j]);
       l.push((c>>16&255)/255,(c>>8&255)/255,(c&255)/255)
      }
    };pavilion();baking=null;courtMesh=all.map(v=>Float32Array.from(v))
   }
   courtMesh.forEach((a,i)=>draw(a,I,0xffffff,i))
 }
 return (t,cam,tone,spin=0)=>{
   g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
   const W=motionState(t,cam),k=W.amount;
   const view=perspective(cam,spin);
   g.uniform3fv(loc.ringPoint,W.path);g.uniform3fv(loc.foot,[0,0,0]);stone();
   hero(W.mats,cam===2,t*4,0);
   cuff(W,k,tone);
   if(W.ring>.71&&k>.06){
     const r=.272+.008*Math.sin(t*.15);
     drawSigil({hub:W.ctr,radius:r,turn:W.angle,t,style:4,small:1,glow:1,pulse:.115,width:.045,fold:0,
       u:W.u,v:W.v,strength:k*.6,tone})
   }
   const opening=1-wave(.34,1,k);
   if(opening>.0001)drawSigil({hub:W.path,u:W.ru,v:W.rz,turn:W.angle,radius:W.radius,pulse:.115,style:4,small:W.ring,width:mix(.106,.045,W.ring),glow:1,strength:opening,t,tone});
   const local=sub(W.ctr,viewEye),front=norm(cross(viewUp,viewRight)),ds=dot(local,front);
   const screen=[.5+.5*dot(local,viewRight)*fovScale*.5625/ds,.5-.5*dot(local,viewUp)*fovScale/ds];
   const bandPixels=[];
   if(cam===2&&k>0){
    for(let side of [-1,1])for(let i=0;i<64;i++){
     const a=i*Math.PI/32;
     const r=add(add(local,mul(W.axis,side*.076)),add(mul(W.u,.324*Math.cos(a)),mul(W.v,.324*Math.sin(a))));
     if(dot(r,front)>.04)bandPixels.push([.5+.5*dot(r,viewRight)*fovScale*.5625/dot(r,front),.5-.5*dot(r,viewUp)*fovScale/dot(r,front)])
    }
   }
   return {gl:g.getError(),screen,bandPixels,view,k,ctr:W.ctr,axis:W.axis,anchor:xyz(W.mats.subarray(112,128)),path:W.path,up:W.ring};
 }
}
