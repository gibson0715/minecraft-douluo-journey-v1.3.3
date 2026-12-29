 // Two converging fronts. Motion is integrated in the local frame of the receiver.
 // u=0 is the shell. u=1 is the body or the wrist. No sprite is a damage source.
 function towardCore(age){
   const x=cap(age);
   return 1-(.185*x+.815*x*x)
 }
 function intake(t,W,level,focus,initial){
   const aCount=level===2?30:15;
   const bCount=level===2?238:86;
   const origin=initial?[.02,1.157,.031]:W.ctr;
   const start=initial?10:44;
   const span=initial?38:42;
   const tick=t-start;
   let alpha=wave(0,7,tick)*(1-wave(span-6,span,tick));
   if(alpha<.002||level<1)return [0,0,0];
   let nBeams=0,nDrops=0,inward=0;

   const scale=initial?1:.79;
   // The sparse leading rays define the origination shell. Smaller streaks travel relative to these.
   for(let i=0;i<aCount;i++){
     const j=i+(initial?100:200),a=seed(j+6),b=seed(j+16),h=seed(j+7);
     const main=i%5===0||i%7===2;
     const str=main?1:.53;
     const phi=(i+.19+seed(j+161)*.46)*circle/aCount;
     const delay=main?(.8+6*b):(.5+13*b);
     const age=(tick-delay)/((initial?20:24)+h*9.);
     if(age<=0||age>1.31)continue;
     const A=Math.min(1,age),open=towardCore(A),tail=towardCore(age-(main?.50:.32));
     // Motion along a broad arc in world space. The camera is free to orbit without reorienting it.
     const side=(a-.50)*.53;
     const zeta=.42+.32*b-.1*initial;
     const reach=(2.99+1.43*h)*scale;
     function at(f){
       const q=phi+(f-.34)*side+.031*Math.sin(4.*f+phi)*f;
       const y=Math.sin(q);
       const d=f*reach;
       const x=Math.cos(q)*d;
       const clearance=origin[1]-(initial?.25:.11);
       // Flatten the bottom of the shell near the stone, leaving the sky unbounded.
       const yy=y>0?y*d*.86:-clearance*Math.tanh(-y*d*.89/clearance);
       const pz=(h-.55)*1.29*d+.17*Math.sin(phi*4.)*Math.sin(f*3.1);
       const pinch=initial?.186:.039;
       return [origin[0]+x*Math.cos(zeta)+pz*Math.sin(zeta)+pinch*Math.cos(phi),
         origin[1]+yy+pinch*Math.sin(phi),origin[2]-x*Math.sin(zeta)+pz*Math.cos(zeta)+pinch*.31]
     }
     // A long, dim guide only exists behind the moving leading knot.
     const fade=alpha*wave(.0,.29,age)*(1-wave(.89,1.24,age));
     const behind=Math.min(1,tail+.32*(1-A));
     const core=at(open);
     if(main&&fade>.002){
       // A semi-transparent sheath makes the stream legible before the hot head reaches it.
       const path=u=>at(1-u);
       const energy=alpha*wave(.016,.37,age)*(1-wave(.94,1.21,age));
       const size=(.132+.034*b)*scale;
       thread(28,path,size*2.3,.115*energy,.6);
       thread(22,path,size*.78,.36*energy,.99);
       thread(20,path,size*.11,.53*energy,1.48);
       const step=fract(.14*b+.4*tick/(9.3+h));
       const lead=towardCore(step);
       thread(10,u=>at(mix(lead+.19*(1.-lead),lead,u)),size*.57,energy*.62*Math.sin(step*Math.PI),1.56);
     }
     if(fade>.002&&behind>open+.004){
       nBeams++;
       const brightness=fade*str;
       const w=scale*(main?.168+.078*b:.038+.043*a);
       const line=u=>at(mix(behind,open,u));
       thread(main?22:12,line,w,brightness*.73,1.02,main);
       if(main){
         thread(18,line,w*2.45,brightness*.23,.63);
         thread(18,u=>add(line(u),[.026*Math.sin(12*u+phi),.022*Math.cos(8*u+phi),0]),w*.13,brightness*.68,1.59);
       }
       thread(10,u=>at(mix(Math.min(behind,open+.16),open,u)),w*.84,brightness*1.13,1.8);
       mote(core,(main?.138:.061)*(.79+.36*a),brightness*1.09,main);
       if(age<1)inward++;
       for(let k=0;k<(main?6:3);k++){
          const stage=fract(t*(.046+.014*h)+seed(j*7+k+410));
          const p=at(mix(behind,open,stage)),q=.044*(1.-stage);
          mote(add(p,[q*Math.sin(k*4+j),q*Math.cos(k*2+j),.02]),.019+.026*b,brightness*Math.sin(stage*Math.PI),k===0&&main)
       }
     }
   }
   // Flowing dust follows an independent 3D shell; ends disappear at a small radius.
   for(let j=0;j<bCount;j++){
     const i=j+(initial?91:498),f=seed(i+88),n=seed(i+501),q=seed(i+712);
     const time=(tick-6.5*f)/((10+10.*n));
     if(time<0)continue;
     const age=fract(time);
     const rad=towardCore(age),d=(1.83+1.37*q)*rad*scale;
     const theta=circle*f+.49*rad;
     const slope=1.92*n-.96,flat=Math.sqrt(1.-slope*slope);
     const spin=[Math.cos(theta)*flat,slope,Math.sin(theta)*flat];
     const P=add(origin,mul(spin,d));
     if(P[1]<.055)continue;
     const brightness=alpha*wave(0,.19,age)*(1-wave(.82,1,age))*(.55+.48*f);
     mote(P,(j%19===0?.073:.018+.021*q)*scale,brightness*.84,j%19===0);
     if(j%4===0)thread(4,u=>add(P,mul(spin,(1.-u)*(.21+.10*age))),.016*scale,brightness*.77,1.42);
     nDrops++;
   }
   // Light curls into the hub. It is occluded by the body, leaving the far side dark.
   const pinch=initial?.207:.145;
   for(let j=0;j<4;j++){
     const u=fract(tick/(13+2*j)+j*.28);
     const r=pinch+(.62+.16*j)*towardCore(u);
     const q=j*1.57-.09*tick;
     const glow=alpha*Math.sin(u*Math.PI)*.47;
     thread(33,h=>[origin[0]+r*Math.cos(q+2.4*h),origin[1]+r*Math.sin(q+2.4*h)*.74,
       origin[2]+r*(.6*Math.sin(q+2.4*h+j)*.8+.25)],.027,glow,1.2)
   }
   return [nBeams,nDrops,inward]
 }
 function eighth(t,W,tone,finish){
    // Preserve the angular velocities, phase offsets and radius ratio from RingStage.
    const first=Math.max(.48,.99*.92**7);
    const u=wave(105,127,t),land=soft(127,154,t);
    const tilt=soft(105,124,t);
    const Q=[1,0,0],Z=[0,0,1];
    const direction=norm(blend(W.axis,[0,1,0],tilt)),side=norm(blend(W.u,Q,tilt));
    const v=norm(cross(side,direction)),r=norm(cross(direction,v));
    const c=blend(cubic(W.ctr,add(W.ctr,[.49,.34,.39]),[.44,2.412,.34],[0,2.311,0],u),[0,.128,0],land);
    const radius=.271+.427*wave(105,127,t)+(first*1.25**7-.698)*wave(126,151,t);
    const inward=wave(100,107,t);
    const old=wave(119,131,t);
    if(old>.001)for(let i=0;i<7;i++){
       const g0=wave(119+1.21*i,127+1.21*i,t);
       const rad=first*1.25**i;
       drawSigil({hub:[0,.128,0],u:Q,v:Z,turn:-radTo(t,i),radius:rad,t:t+41*i,
          width:.088,glow:1,pulse:.011,style:12,small:.44,strength:.68*g0,tone:i<3?3:4});
    }
    if(inward>.001){
       const turn=-radTo(t,7),f=wave(105,128,t),seal=bell(t-153,4.);
       drawSigil({hub:c,u:r,v,turn,radius,t,width:.081,glow:1,pulse:.094+.16*seal,style:12,
          small:1-.85*f,strength:inward,tone});
       const edge=1-wave(.019,.365,Math.abs(dot(direction,norm(sub(c,viewEye)))));
       if(edge>.001)drawSigil({hub:c,u:r,v,turn,radius,t,width:.055,glow:1,pulse:0,style:13,small:0,strength:edge*inward,tone});
       if(t<153)drift({...W,ru:r,rz:v,path:c,angle:turn,radius,ring:0,amount:0},{sparks:true,night:false},0,tone);
    }
    return {count:t<119?0:t<154?7:8,y:c[1],radius,turn:-radTo(t,7),alpha:inward,curve:[0,.25,.5,.75,1].map(towardCore)};
    function radTo(s,i){return (s%360)*circle/360+i*circle/48}
 }
 function stageCamera(t,mode,pan,W){
   const turn=soft(5,44,t),close=soft(66,96,t),wide=soft(99,138,t);
   let goal=blend([.025,1.044,-.18],[.119,1.10,.16],turn);
   goal=blend(goal,blend(W.ctr,[.144,1.17,.02],.18),close);
   goal=blend(goal,[0,1.21,0],soft(101,125,t));
   goal=blend(goal,[0,.26,0],soft(124,158,t));
   let angle=2.66-2.26*turn+close*.84-wide*.93;
   let radius=4.05+.73*soft(12,34,t)-.69*soft(43,65,t)-1.98*close+5.48*wide;
   let tilt=.14+.074*turn+.104*close+.095*wide+.108*soft(134,161,t);
   let fov=34-7*close+11*wide;
   if(mode!==0){
     angle=mode===1?.315:mode===2?2.57:1.36;
     goal=[0,1,0];radius=5.02;tilt=.219;fov=39;
     if(mode===3){goal=blend(W.ctr,[0,1.1,0],.11);radius=1.87;tilt=.225;fov=32}
     const retreat=soft(98,141,t);
     radius=mix(radius,7.15,retreat);goal=blend(goal,[0,.22,0],retreat);
     tilt=mix(tilt,.508,retreat);fov=mix(fov,39,retreat);
   }
   angle+=pan;
   return [add(goal,[radius*Math.sin(angle),radius*tilt,radius*Math.cos(angle)]),goal,fov]
 }

