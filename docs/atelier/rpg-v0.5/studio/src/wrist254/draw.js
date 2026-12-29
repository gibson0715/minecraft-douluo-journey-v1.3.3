
 const clips=[DATA.sword,...DATA.combo].map(a=>a.map(floats));
 function sample(cl,at) {
    const rows=clips[cl],hi=rows.length-1,v=cap(at*4,0,hi),k=Math.floor(v),a=rows[k],b=rows[Math.min(k+1,hi)];
    return a.map((n,i)=>mix(n,b[i],v-k))
 }
 function between(a,b,f){
    for(let i=0;i<272;i++)a[i]=mix(a[i],b[i],f);
    // Make each joint's frame orthonormal after interpolating clips.
    for(let n=0;n<272;n+=16){
      const A=a.subarray(n,n+16),Z=norm(offset(A,2)),X=norm(cross(offset(A,1),Z)),Y=norm(cross(Z,X));
      A.set(X,0);A.set(Y,4);A.set(Z,8)
    }
    return a
 }
 function skeleton(state,view){
   const t=state.clock,p=state.strike;
   const attack=p<0?0:wave(0,2,p)*(1-wave(30,34,p));
   const pose=rest.slice();
   if(attack>.00001){
     const a=p-2,cl=a<9?0:a<18?1:2,base=sample(cl,a-9*cl);
     for(let i=0;i<2;i++){
       let at=9+i*9;
       if(a>at-2.65&&a<at+2.36){
          const bridge=between(sample(i,6.35),sample(i+1,2.36),wave(at-2.65,at+2.36,a));
          between(base,bridge,wave(at-2.65,at-.08,a)*(1-wave(at+.09,at+2.36,a)));
       }
     }
     between(pose,base,attack);
   }
   const aim=state.arm*(1-attack),twist=state.inspect*(1-attack);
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
     const shift=attack;
     for(let b of [6,7,8]){
       pose[b*16+12]+=lateral;
       pose[b*16+13]-=.102*shift;
       pose[b*16+14]+=.087*shift
     }
   }
   return pose
 }
 function motionState(state,cam){
   const mats=skeleton(state,cam);
   const body=cam===2?0:state.yaw, turnAngle=cam===2?state.lead-state.yaw:state.lead;
   const R=frameAt(0,0,0,body),S=frameAt(0,0,0,turnAngle);
   if(body!==0)for(let j=0;j<17;j++){
      const bind=mats.subarray(j*16,(j+1)*16);
      bind.set(relative(R,bind));
   }
   const M=mats.slice(112,128);
   const axis=norm(offset(M,1)),u=norm(cross(axis,offset(M,2))),v=norm(cross(u,axis));
   const mount=I.slice();mount.set(u,0);mount.set(axis,4);mount.set(v,8);
   const ctr=add(xyz(M),mul(axis,-.146));mount.set(ctr,12);
   const up=wave(0,.79,state.wear);
   const k=wave(.745,1,state.wear);
   // Size and anchor track the environment separately. A mid-transition reversal uses the same curve.
   const compact=wave(0,1,state.small);
   // Lift over the back of the head before settling above the crown. +Z faces forward.
   const localPoint=(m,p)=>xyz(modify(m,...p));
   const bob=(1-.36*compact)*.017*Math.sin(state.clock*.117);
   const crown=wave(0,1,state.crown),a=crown*Math.PI/2;
   const back=[0,1.112+1.129*Math.sin(a)+.304*Math.sin(2*a)+bob,-.744*Math.cos(a)-.276*Math.sin(2*a)];
   const dock=localPoint(S,blend(back,[0,.328+bob,-.547],compact*(1-crown)));
   const track=trailAt(state.arrival,dock);
   const base=track;
   const side=localPoint(R,blend([1.72,1.14+1.22*crown,-1.08+.96*crown],[.65,.48,-.52],compact));
   const fore=localPoint(R,blend([1.52,1.56+.27*crown,.976],[.61,1.36,.76],compact));
   const path=cubic(base,side,fore,ctr,up);
   const homeU=offset(S,0),homeN=add(mul(offset(S,2),-Math.cos(a)),[0,Math.sin(a),0]);
   const rx=norm(blend(homeU,u,up)),ry=norm(blend(homeN,axis,up));
   const rz=norm(cross(rx,ry)),ru=norm(cross(ry,rz));
   const angle=-rad(state.clock+46),radius=mix(mix(mix(.651,.218,compact),.582,crown),.279,wave(0,.85,up));
   return {t:state.clock,crown,compact,mats,axis,u,v,angle,ctr,mount,amount:k,ring:up,path,ru,rz,radius}
 }
 function perspective(cam,spin,bearing){
   let [eye0,aim,fov]=[
    [[3.74,3.24,3.13],[.10,1.18,-.16],34],
    [[2.34,1.96,.79],[.375,1.25,.503],24.2],
    [[0,1.674,.068],[0,1.428,1.37],69],
    [[1.36,4.32,1.39],[0,1.41,0],49],
    [[0,1.12,-4.37],[0,1.155,-.26],37],
    [[6.35,6.3,4.65],[1.65,.70,-1.73],46],
    [[2.46,3.91,3.42],[0,1.22,-.06],34]
   ][cam];
   if(cam===1||cam===4){
     const swivel=frameAt(0,0,0,bearing);
     eye0=xyz(modify(swivel,...eye0));aim=xyz(modify(swivel,...aim));
   }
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
 return (state,cam,tone,spin=0)=>{
   const t=state.clock;
   g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
   const W=motionState(state,cam),k=W.amount;
   const lights=state.light!==false, micro=state.halos!==false, night=state.night===true;
   const power=wave(0,1,k),q=W.angle*2.29;
   const lobe=add(mul(W.ru,Math.cos(q)),mul(W.rz,Math.sin(q)));
   const phase=.5+.5*Math.sin(.118*t-.37);
   const accent=state.strike<0?0:Math.max(...[6,15,25].map(hit=>Math.exp(-.68*(state.strike-hit)**2)));
   const flare=.87+.19*phase+.34*accent;
   const falloff=tone===4?.56:tone===1||tone===7?.73:1;
   const chroma=inks[tone][tone===4?3:2];
   const lamp=inks[tone][1].map((x,i)=>mix(x,chroma[i],tone===4?.61:.27));
   g.uniform3fv(loc.glowTint,lamp);
   g.uniform3fv(loc.planeN,norm(cross(W.rz,W.ru)));
   g.uniform3fv(loc.lobe,lobe);
   g.uniform4f(loc.photo,W.radius,power,lights?flare*falloff:0,night?1:0);
   function orbital(side){
     const phi=W.angle*(side===1?2.37:1.53)+side*1.85;
     const tilt=add(mul(W.u,Math.cos(phi)),mul(W.v,Math.sin(phi)));
     const rolled=norm(add(W.axis,mul(tilt,.21+.066*phase)));
     const ru=norm(cross(rolled,W.v)),rv=norm(cross(ru,rolled));
     const hub=add(W.ctr,mul(W.axis,side*(.104+.019*Math.sin(.127*t+side*1.25)+.021*accent)));
     const radius=(side<0?.278:.303)+.008*Math.sin(.14*t+side*1.44)+.012*accent;
     const width=side===1?.032:.029;
     const spark={hub,u:ru,v:rv,radius,turn:W.angle*(side===1?2.13:1.34)+side*1.092,t,style:8,small:1,glow:1,
        pulse:.094+.071*accent,width,fold:side,strength:k*(.82+.067*side+.10*phase),tone};
     const source=spark.turn-Math.PI*((t*.014+spark.turn/Math.PI)*.84+side*.31);
     const spot=add(hub,mul(add(mul(ru,Math.cos(source)),mul(rv,Math.sin(source))),radius));
     return {spark,spot}
   }
   const orbiters=micro&&k>.002?[-1,1].map(orbital):[];
   g.uniform3fv(loc.beadA,orbiters[0]?.spot||[50,50,50]);
   g.uniform3fv(loc.beadB,orbiters[1]?.spot||[50,50,50]);
   const view=perspective(cam,spin,cam===1?state.yaw:state.bearing||0);
   g.uniform3fv(loc.ringPoint,W.path);g.uniform3fv(loc.foot,[0,0,0]);stone();
   if(cam===5||state.arrival<1) {
     // Short stone screen. Actual incoming route goes around its open end.
     const pillar=modify(I,2.20,0,-3.47);
     for(let i=0;i<5;i++){
       box(pillar,i%2===0?0x364d61:0x273e52,0,.159+i*.32,0,1.42,.31,1.22);
       box(pillar,0x708288,0,.321+i*.32,0,1.43,.013,1.245);
     }
     box(pillar,0x577684,0,1.679,0,1.55,.14,1.36);
     box(pillar,0xe0af74,0,1.58,0,1.50,.038,1.31);
     for(let sign of [-1,1])box(pillar,0xc3946d,sign*.55,.85,.631,.039,1.52,.036);
   }
   hero(W.mats,cam===2,t*4,0);
   cuff(W,k,tone,night,lights?flare:0);
   const ghost=[];
   if(W.ring>.71&&k>.06){
     const r=.270+.004*Math.sin(t*.15);
     drawSigil({hub:W.ctr,radius:r,turn:W.angle,t,style:4,small:1,glow:1,pulse:.1+.08*accent,width:.041,fold:0,
       u:W.u,v:W.v,strength:k*.72,tone});
     for(const {spark} of orbiters){drawSigil(spark);ghost.push(spark)}
   }
   const opening=1-wave(.34,1,k);
   if(opening>.0001)drawSigil({hub:W.path,u:W.ru,v:W.rz,turn:W.angle,radius:W.radius,pulse:.092,style:12,small:Math.max(W.compact,W.ring),width:mix(.067,.045,Math.max(W.compact,W.ring)),glow:1,strength:opening*(.97+.03*phase),t,tone});
   const facing=Math.abs(dot(norm(sub(W.path,viewEye)),norm(cross(W.rz,W.ru))));
   const edgeStrength=(1-wave(.025,.41,facing))*(1-wave(.36,.93,W.ring));
   if(edgeStrength>.0001)drawSigil({hub:W.path,u:W.ru,v:W.rz,turn:W.angle,radius:W.radius,pulse:.0,style:13,small:W.compact,width:.068,glow:1,strength:edgeStrength*.91,t,tone});
   const motes=drift(W,state,cam,tone);
   const local=sub(W.ctr,viewEye),front=norm(cross(viewUp,viewRight)),ds=dot(local,front);
   const screen=[.5+.5*dot(local,viewRight)*fovScale*.5625/ds,.5-.5*dot(local,viewUp)*fovScale/ds];
   const bandPixels=[];
   if(cam===2&&k>0){
    for(const band of [{hub:W.ctr,u:W.u,v:W.v,radius:.325,du:.078},...ghost.map(x=>({...x,radius:x.radius*(1+4*x.width),du:0}))]){
      for(let side of (band.du===0?[0]:[-1,1]))for(let i=0;i<96;i++){
       const a=i*Math.PI/48;
       const r=add(add(sub(band.hub,viewEye),mul(W.axis,side*band.du)),add(mul(band.u,band.radius*Math.cos(a)),mul(band.v,band.radius*Math.sin(a))));
       if(dot(r,front)>.04)bandPixels.push([.5+.5*dot(r,viewRight)*fovScale*.5625/dot(r,front),.5-.5*dot(r,viewUp)*fovScale/dot(r,front)])
      }
    }
   }
   return {gl:g.getError(),motes,edgeStrength,crown:W.crown,normal:norm(cross(W.rz,W.ru)),bandY:W.rz,loops:ghost.length,radius:W.radius,angle:W.angle,screen,bandPixels,view,k,ctr:W.ctr,axis:W.axis,anchor:xyz(W.mats.subarray(112,128)),path:W.path,up:W.ring};
 }
}
