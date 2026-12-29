
 const baseRadius=Math.max(.48,.99*.92**7),outer=baseRadius*1.25**7;
 const radMark=(t,i)=>-(t%360)*circle/360-i*circle/48;
 function ascend(t,W){
   const high=soft(105,129,t),peak=soft(128,140,t),launch=soft(140,154,t);
   const tension=wave(120,136,t)*(1-wave(139,151,t));
   const u=cap((t-140)/14),fall=u*u*(.46+.54*u);
   const raw=cubic(W.ctr,add(W.ctr,[.65,.57,.40]),[.36,3.46,.34],[0,3.32,0],high);
   const center=[raw[0],mix(raw[1]+.139*peak,.128,fall),raw[2]];
   const beat=bell(t-154.4,2.85);
   const radius=.271+1.15*wave(106,130,t)-.235*peak+(outer-1.186)*wave(140,154,t);
   const turn=radMark(t,7);
   return {high,fall,beat,tension,turn,center,radius,launch}
 }
 // Every point has a spawn time and ballistic position. There is no world mutation.
 function burst(t,x,drop){
   let petals=0,embers=0,ripples=0;
   const full=drop===2,d=t-154,R=x.radius,y=x.center[1],turn=x.turn;
   const radial=(r,a,H)=>[r*Math.cos(a),H,r*Math.sin(a)];
   const glow=wave(113,127,t)*(1-wave(154,164,t));
   const col=soft(143,154,t)*(1-wave(154,169,t));
   if(glow>.001){
     const count=full?16:8;
     for(let i=0;i<count;i++){
       const a=turn+circle*i/count,pi=i%2===0;
       const h=Math.min(.42+Math.max(0,3.46-y)*.66,glow*(pi?.52:.31)+1.92*col);
       const flare=glow*(pi?.85:.56);
       function wick(u){
         return radial(R-.37*u*x.launch+.051*Math.sin(Math.PI*u),a+.069*u,y+.01+h*u)
       }
       thread(13,wick,pi?.098:.052,flare,1.17);
       if(pi&&full)thread(12,wick,.228,flare*.265,.71);
       mote(wick(.013),pi?.20:.109,1.08*flare,true,1.54);
       if(full){
         const k=fract(seed(16+i)+t*.103);
         mote(wick(1-k),.08,k*(1.-k)*flare*3.7,true);
       }
     }
   }
   // A curtain of falling sparks is pulled into the band. The near side stays transparent.
   const lead=wave(111,128,t)*(1.-wave(150,156,t));
   if(lead>.001){
     for(let j=0;j<(full?148:48);j++){
       const a=seed(j+780)*circle+turn-.072*(t-148),q=seed(j+1910);
       const age=fract(.032*(t-114)*(1.+q*.74)+seed(j+400)),r=R+(.15+.72*q)*(1.-age);
       const z=radial(r,a,mix(.066+.67*q,y,age*age));
       const f=lead*Math.sin(Math.PI*age)*(.42+.56*q);
       mote(z,.019+.042*q,f,j%10===0);
       if(j%3===0)thread(5,u=>add(z,[0,-(.036+.21*q)*(1.-u),0]),.015,f,1.32)
     }
     const near=norm([viewEye[0],0,viewEye[2]]);
     for(let i=0;i<(full?8:4);i++){
       const a=turn+circle*i/(full?8:4);
       const f=.27*lead*(1.-.88*wave(.36,.89,dot(radial(1,a,0),near)));
       thread(32,u=>radial(R+.92*(1-u)**2,a-.65*(1-u),mix(.073,y,u)),.035,f,1.14);
     }
   }
   if(d>=0&&d<37){
     const rosette=wave(0,4,d)*(1.-wave(7,20,d));
     // Eight broad gold-edged petals, pressure reflects from the stand into the air.
     for(let j=0;j<8;j++){
       const a=radMark(154,7)+circle*(j+.5)/8,f=.91*rosette;
       const out=wave(0,9,d),height=wave(.1,6,d)*(1.-wave(6,19,d));
       function edge(u,side){
         const l=Math.sin(Math.PI*u);
         const dist=outer-.08+(.31+.807*out)*u;
         const phi=a+side*.108*l*(1.-.56*u);
         return radial(dist,phi,.115+(.08+.43*height)*l+.04*u)
       }
       if(f>.002){
         for(const side of [-1,1])thread(full?13:7,u=>edge(u,side),.044,f*.84,1.57);
         if(full)thread(15,u=>edge(u,0),.20,f*.3,.8);
         mote(edge(1,0),.131,f,true,1.3);petals++
       }
     }
     // An outer wake reaches the floor first, a finer concentric one follows it.
     for(let l=0;l<(full?2:1);l++){
       const h=d-l*3.1;if(h<0||h>19)continue;
       const u=h/19,r=outer+.064+(1.-(1.-u)**2)*2.18;
       const strength=(1.-wave(2,18,h))*(l?.55:1.);
       if(strength<.003)continue;
       for(let i=0;i<8;i++){
         function wavelet(b){const a=(i+b)*circle/8+turn+l*.23;return radial(r+.108*u*Math.cos(8*a),a,.062+.052*Math.sin(b*Math.PI))}
         thread(15,wavelet,.063,strength,1.4);
         if(full&&l===0)thread(13,wavelet,.211,.38*strength,.74);
       }
       ripples++
     }
     // The hairline fragments originate only at the ground contact, never the middle of a face.
     const total=full?312:100;
     for(let j=0;j<total;j++){
       const a=circle*seed(j+900),s=seed(j+355),q=seed(j+121);
       const start=4.*seed(j+1080)**2,age=d-start;
       const speed=.081+.231*s*s,duration=10+18*q;if(age<0||age>=duration)continue;
       const travelled=age/duration;
       const radialSpeed=.014+.102*q,r0=outer+seed(j+55)*.22-.1;
       const ballistic=h=>{
         const apex=speed*speed/(2*.023),life=2.*speed/.023;
         h=Math.max(0,h);
         const ht=h<life?h*(speed-.0115*h):Math.max(0,(h-life)*(.24*speed-.0115*(h-life)));
         return radial(r0+radialSpeed*h,a+.0031*h,.076+Math.max(0,ht))
       };
       const f=wave(0,.57,age)*(1.-wave(.38,1.,travelled))*(.61+.41*q);
       if(f<.003)continue;
       mote(ballistic(age),.018+.052*s,f*1.11,j%9===0,1.42);
       if(j%3===0&&age<12&&age>1)thread(5,h=>ballistic(age-h*(1.02+.8*q)),.017+.032*s,f,1.54);
       embers++;
     }
   }

   // Before the fall the ring draws a low, eight-point canopy of folded aerial marks.
   // They spring from the actual moving circumference and fold back into it before contact.
   const court=wave(116,132,t)*(1.-wave(140,152,t));
   if(court>.001){
     const flower=soft(113,130,t)*(1-soft(140,149,t));
     const face=norm([viewEye[0],0,viewEye[2]]);
     for(let i=0;i<8;i++){
       const a=turn+circle*i/8;
       const endAngle=Math.PI/8;
       const apex=R+.71*flower;
       const bend=(u,s)=>{
         const r=R+.02+.708*flower*(u+.15*Math.sin(Math.PI*u));
         const A=a+s*endAngle*(1.-u)**1.33;
         const H=y+.14*flower*u-.33*flower*Math.sin(Math.PI*u);
         return radial(r,A,H);
       };
       for(const s of [-1,1]){
         thread(18,u=>bend(u,s),.043,.91*court,1.58);
         if(full)thread(12,u=>bend(u,s),.103,.26*court,.7);
       }
       if(full)thread(13,u=>radial(R+.68*flower*u,a,y+.14*flower*u),.039,court*.83,1.64);
       mote(bend(1,1),.208,.98*court,true,1.54);
       // Paired hollow lozenges. The axis guides the eye towards the release point.
       const rows=full?8:4;
       const visible=1.-.42*wave(.46,.99,dot(face,radial(1,a,0)));
       const strand=(u,s)=>radial(apex-.071*u*flower,a+s*.043*Math.sin(Math.PI*u)**1.3,
                    y+.11*flower-u*(.65+.50*(i%2))*flower);
       for(const s of [-1,1])thread(rows,u=>strand(u,s),.036,.69*court*visible,1.35);
       mote(strand(1,1),.114,court*visible,true,1.48);
     }
   }
   // The pressure front arrives before the smaller sparks. Each ray opens from the circumference.
   if(d>=0&&d<20){
     const flash=(1-wave(2,17,d))*wave(0,1.4,d);
     const out=1.-(1.-cap(d/11))**2,peak=wave(0,4,d)*(1.-wave(5,15,d));
     const sector=full?32:16;
     const near=norm([viewEye[0],0,viewEye[2]]);
     for(let j=0;j<sector;j++){
       const a=radMark(154,7)+circle*j/sector;
       const q=seed(j+917),h=seed(j+152),major=j%Math.round(sector/8)===0;
       const axis=radial(1,a,0);
       const side=1.-.46*wave(.42,.99,dot(near,axis));
       const plume=u=>{
          const r=outer+.017+u*(major?1.58:.56+.73*q)*out;
          const b=.17*Math.sin(Math.PI*u)*(.5-h);
          const y=.097+.04*u+peak*side*(major?.91:.18+.65*q)*(u+.27*Math.sin(Math.PI*u));
          return radial(r,a+b,y)
       };
       const strength=flash*side*(major?1.:.53);
       thread(11,plume,major?.145:.065,strength,1.61,major);
       if(full)thread(10,plume,major?.32:.19,strength*.235,1.);
       mote(plume(.08),major?.43:.169,strength*.89,true,1.17);
       if(major||full)mote(plume(1.),.147,strength*.8,true,1.64)
     }
   }
   if(d>=0&&d<21){
     const h=wave(0,2.2,d)*(1.-wave(6.,20.,d));
     for(let i=0;i<7;i++){
       const sync=bell(d-1.75*(6-i)-1.5,2.25);
       if(sync<.01)continue;
       const R0=baseRadius*1.25**i,dy=.132+.085*sync;
       for(let j=0;j<8;j++){
          const edge=u=>radial(R0,radMark(t,i)+circle*(j+u)/8,dy+.018);
          thread(13,edge,.027+.04*sync,h*sync*.85,1.54);
          if(full)thread(10,edge,.13,sync*.16*h,.5);
          if(j%2===0)mote(edge(.25),.122,sync*1.12,true,1.5)
       }
     }
   }
   return [petals,embers,ripples]
 }
 function install(t,W,tone,drop,x){
   const tilt=soft(105,123,t),d=t-154;
   const U=[1,0,0],V=[0,0,1];
   const direction=norm(blend(W.axis,[0,1,0],tilt)),side=norm(blend(W.u,U,tilt));
   const v=norm(cross(side,direction)),r=norm(cross(direction,v));
   const inward=wave(100,107,t),height=x.center[1];
   let old=0;
   const heights=[],echoes=[];
   for(let i=0;i<7;i++){
     const g0=wave(119+1.4*i,127+1.4*i,t);
     const beat=bell(d-1.75*(6-i)-1.5,2.57);
     const at=.128+.087*beat;
     const strength=.36+.36*wave(-10,9,d)+.31*beat;
     heights.push(at);echoes.push(beat);
     if(g0<.001)continue;
     old++;
     drawSigil({hub:[0,at,0],u:U,v:V,turn:radMark(t,i),radius:baseRadius*1.25**i,t:t+41*i,
         width:.088,glow:1,pulse:.011+.44*beat,style:12,small:.44,strength:g0*strength,tone:i<3?3:4});
   }
   if(drop===2)veilOfLight(t,tone,x);
   const pulse=.09+.17*x.tension+.38*x.beat;
   if(inward>.001){
     drawSigil({hub:x.center,u:r,v,turn:x.turn,radius:x.radius,t,width:.083,glow:1,pulse,style:12,
        small:1-.85*x.high,strength:inward,tone});
     const through=1-wave(.021,.377,Math.abs(dot(direction,norm(sub(x.center,viewEye)))));
     if(through>.001)drawSigil({hub:x.center,u:r,v,turn:x.turn,radius:x.radius,t,width:.064,glow:1,pulse:.1,style:13,small:0,strength:through*inward,tone});
     if(t<148)drift({...W,ru:r,rz:v,path:x.center,angle:x.turn,radius:x.radius,ring:0,amount:0},{sparks:true,night:false},0,tone);
   }
   const tail=burst(t,x,drop);
   return {count:t<154?old:8,y:height,radius:x.radius,turn:x.turn,alpha:inward,heights,echoes,tail,drop,phase:x.fall,focus:x.center}
 }
 function liftCamera(t,mode,pan,W){
   const ref=stageCamera(t,mode,pan,W);
   // Fixed observers preserve identical optics for a reliable comparison.
   if(mode!==0){
      const pull=soft(101,128,t),back=soft(139,162,t);
      const angle=(mode===1?.315:mode===2?2.57:1.36)+pan;
      const aim=[0,1.61-1.09*back,0];
      const eye=add(aim,[7.46*Math.sin(angle),2.52+1.69*back,7.46*Math.cos(angle)]);
      return [blend(ref[0],eye,pull),blend(ref[1],aim,pull),mix(ref[2],43,pull)]
   }
   const climb=soft(100,127,t),release=soft(136,161,t),settle=soft(162,197,t);
   const angle=.46-.211*soft(119,164,t)+.146*settle+pan;
   const push=bell(t-155.3,4.6);
   const radius=6.64+1.79*release-1.37*settle+.32*push;
   const aim=[0,1.965-1.435*release-.26*settle,0];
   const elevation=-1.098+6.488*release-1.58*settle;
   const eye=add(aim,[radius*Math.sin(angle),elevation,radius*Math.cos(angle)]);
   const fov=49.4-6.1*release+1.36*push-4.1*settle;
   return [blend(ref[0],eye,climb),blend(ref[1],aim,climb),mix(ref[2],fov,climb)]
 }