
// R281/R282. The first result belongs to the actual return stab; the impact clock is in ticks.
// Follow-ups are separate presses. One pending slot per attack, no key repeat, no auto chase.
const PLAY = {
 through:'命中接三连', missed:'挥空重起', stop:'只出回刺', two:'停在返撩',
 escape:'返撩前闪开', still:'不追击', before:'振刀时早按'
};
const STEP_NAME=['回刺','平刺','返撩','截月'];
const TURN_DIR=Math.atan2(.994,2.02);
const SPAN_NEXT=9.4; // adjustable recovery window for this offline rig only
function newRoute(tag='through',heavy=true,press=demoPress(heavy),practice=false){
 const kind=tag==='still'?'rest':tag==='before'?'early':tag==='missed'?'miss':'front';
 const q=makeOrder(kind,heavy,press,practice?'manual':'demo');
 q.tag=tag;q.acts=[];q.dirY=q.kind==='miss'?TURN_DIR:0;
 q.first=CONTACT+q.contact;
 q.decision=q.connects?q.first:CONTACT+q.start+16/3;
 q.normalEnd=q.valid?q.first+14:CONTACT+BUFFER;
 q.end=q.normalEnd;q.practice=practice;
 return q
}
function nextSlot(q){
 if(!q.valid)return null;
 const last=q.acts.at(-1);
 if(!last)return {index:q.connects?2:1,open:q.decision,launch:q.first+(q.connects?4.16:4.85),close:q.decision+SPAN_NEXT};
 if(last.index===3)return null;
 return {index:last.index+1,open:last.start+1.3,launch:last.peak+4.43,close:last.peak+SPAN_NEXT}
}
function addTap(q,t){
 const slot=nextSlot(q);
 if(!slot||!Number.isFinite(t)||t<slot.open||t>=slot.close)return false;
 const start=Math.max(t+.07,slot.launch),index=slot.index;
 const peak=start+[0,4.36,5.01,5.18][index];
 const prev=q.acts.at(-1);
 const entry=prev?prev.goal:0;
 // Use the step to retake a half-step of ground before cutting upward. No target homing.
 const goal=entry+(index===1?.255:index===2?(q.connects?.69:.485):.25);
 const step={index,tap:t,start,peak,entry,goal,label:STEP_NAME[index],hit:null};
 q.acts.push(step);q.end=peak+13.8;
 traceStep(q,step);
 return true
}
function demoRoute(tag='through',h=true){
 const q=newRoute(tag,h);
 if(['stop','before','still'].includes(tag))return q;
 addTap(q,q.decision+2.10);
 if(tag==='through'||tag==='missed'){
   let b=q.acts.at(-1);
   addTap(q,b.peak-.77);
   if(tag==='missed')addTap(q,q.acts.at(-1).peak+.96);
 }
 return q
}
const aroundY=(v,a)=>rotateV(v,[0,1,0],a);
const STEP_O=[0,0,-.568];
function worldStep(v,yaw){return add(STEP_O,aroundY(v,yaw))}
function stepClock(t,step){
 const dt=t-step.peak;
 if(!step.hit||t<step.hit.at)return dt;
 const lag=[0,.89,1.05,1.5][step.index],since=t-step.hit.at;
 if(since>=4.3)return dt;
 const loss=(step.index===3?.739:.86)*Math.min(since,lag)*(1-sm(lag,4.3,since));
 return dt-loss
}
function stages(x,keys,angular=false){
 if(x<=keys[0][0])return keys[0][1];
 for(let i=1;i<keys.length;i++){
   const [a,p]=keys[i-1],[b,n]=keys[i];
   if(x<=b){
     const v=clamp((x-a)/(b-a)),u=v*.65+sm(0,1,v)*.35;
     return typeof p==='number'?mix(p,n,u):angular?slerp(p,n,u):mv(p,n,u)
   }
 }
 return keys.at(-1)[1]
}
function posture(t,q,s){
 const i=s.index,x=stepClock(t,s),r=t-s.start,rot=q.dirY;
 const z=mix(s.entry,s.goal,sm(.5,s.peak-s.start+.38,r));
 const wc=sm(2.93,9.9,x);
 const rec=bell(x,-4.93,-2.86,-.07),drive=bell(x,-2.1,.13,4.15);
 const e=bell(x,.05,2.7,7.86);
 let h,b,off,twist,pitch,roll,bank,body,lat;
 if(i===2){
  // Back edge down to the outside of the lead knee. The wrist rolls under the exposed ribs.
  h=stages(x,[[-5,[-.236,1.1,.46]],[-2.53,[-.625,.803,.105]],[-1.2,[-.548,.824,.368]],[0,[-.165,1.071,.78]],[1.45,[.146,1.456,.648]],[3.2,[.122,1.648,.302]],[5.8,[-.137,1.398,.488]]]);
  b=stages(x,[[-5,[-.117,-.067,.97]],[-2.68,[-.91,-.27,.234]],[-1.21,[-.544,-.362,.844]],[-.03,[.125,.006,.99]],[1.26,[.499,.566,.642]],[2.87,[.624,.795,-.16]],[5.68,[.205,.754,.567]]],true);
  // Clear the eye line only after the blade has left. Preserve the entry plane.
  const bow=sm(.278,1.744,x)*(1-sm(3.97,6.52,x));
  h[0]-=.461*bow; h[1]-=.057*bow; h[2]+=.067*bow;
  b=vecunit(add(b,[-.247*bow,.06*bow,0]));
  off=[.45+.153*rec-.1*e,1.105-.14*rec+.132*drive,.226-.548*drive-.337*e];
  twist=-.31*rec+.67*drive+.88*e+.04;
  pitch=.102+.39*rec+.17*drive-.244*e;
  roll=-.22*rec+.15*drive+.185*e;
  bank=-.44-.72*rec+.81*sm(-.47,2.53,x);
  body=.677-.163*rec-.048*drive+.057*e;lat=-.082*rec+.052*e
 }else if(i===3){
  // Carry through the shoulder, turn the waist and close on a descending diagonal.
  h=stages(x,[[-5.3,[-.27,1.47,.31]],[-2.89,[-.335,1.817,.076]],[-1.44,[-.51,1.689,.415]],[0,[-.181,1.211,.698]],[1.47,[.012,.796,.657]],[3.21,[.135,.696,.327]],[5.92,[-.217,1.067,.437]]]);
  b=stages(x,[[-5.3,[.414,.78,.027]],[-2.85,[-.62,.34,-.734]],[-1.63,[-.66,.704,.151]],[-.64,[-.263,.524,.861]],[0,[.136,-.012,.994]],[1.18,[.774,-.382,.54]],[2.96,[.99,-.248,-.12]],[6.23,[.44,.21,.665]]],true);
  off=[.308+.256*drive,1.049+.413*rec-.096*drive,.061+.115*rec-.39*drive-.106*e];
  twist=-.47*rec+.65*drive+.81*e+.092;pitch=.096-.194*rec+.329*drive+.44*e;
  roll=-.19*rec+.128*drive+.237*e;bank=.382+.735*rec-.87*e;
  body=.674+.052*rec-.101*drive-.164*e;lat=-.113*drive-.025*e
 }else{
  // On a whiff: return to a level thrust, no recovery hit from the first blade.
  h=stages(x,[[-4.4,[-.267,1.141,.38]],[-2.21,[-.486,1.05,.105]],[0,[-.156,1.191,.81]],[1.31,[-.117,1.205,.88]],[4.28,[-.257,1.043,.44]]]);
  b=stages(x,[[-4.4,[-.49,.164,.836]],[-2.21,[-.042,.093,1]],[0,[.14,.012,1]],[1.61,[.12,.018,1]],[4.28,[-.19,-.126,.86]]],true);
  off=[.526+.039*rec,1.102-.034*drive,.213-.635*drive];
  twist=-.13*rec+.522*drive+.074;pitch=.16+.066*rec+.18*drive;roll=.11*drive;bank=-.81;
  body=.662-.087*rec-.064*drive;lat=-.038*drive
 }
 const walk=(w,y)=>worldStep([w[0],w[1],y+w[2]],rot);
 const feet=[0,1].map(n=>{
   const m=s.peak-s.start;
   const a=n?1.66:.12,b=n?m+.68:m-.63;
   const p=mix(s.entry,s.goal,sm(a,b,r));
   const lift=bell(r,a,a+.48*(b-a),b)*(n?.107:.158);
   return worldStep([n?.213:-.228,.125+lift,p+(n?-.219:.252)],rot)
 });
 const src={root:walk([lat,body,0],z),h:walk(h,z),off:walk(off,z),feet,blade:aroundY(b,rot),pitch,roll,twist:rot+twist,bank};
 const idle={root:walk([0,.672,0],z),h:walk([-.36,1.068,.46],z),off:walk([.438,1.07,.312],z),feet,blade:aroundY([-.34,.394,.795],rot),pitch:.154,roll:.03,twist:rot+.26,bank:.14};
 return blendPose(src,idle,wc)
}
function linkedHero(t,q){
 const s=q.acts.filter(o=>o.start<t);
 if(!s.length)return followRig(t,q);
 let base=followRig(t,q).spec;
 for(const k of s){
   const blend=sm(k.start,k.start+2.12,t);
   base=blendPose(base,posture(t,q,k),blend)
 }
 let a=fullBody(base,1,t);
 if(q.dirY){
   const yaw=q.dirY*sm(s[0].start,s[0].start+2.42,t);
   for(const j of [11,14])a.dat.set(poseAt(base.feet[j===11?0:1],0,yaw+(j===11?-.185:.185)),16*j);
 }
 return a
}
function linkedEnemy(t,q){
 const base=enemyRig(t,q);let changed=false,p=base.spec;
 if(q.tag==='escape'&&q.acts.length){
  const k=q.acts[0],mov=sm(k.peak-2.66,k.peak-.46,t);
  if(mov>0){
   const step=[1.485*mov,.062*Math.sin(Math.PI*mov),.095*mov];
   for(const key of ['root','h','off'])p[key]=add(p[key],step);
   p.feet=p.feet.map((f,n)=>add(f,[step[0],.169*bell(mov,0,n?.23:.704,1),step[2]]));
   p.roll-=.189*Math.sin(Math.PI*mov);changed=true
  }
 }
 for(const k of q.acts){
  if(!k.hit||t<=k.hit.at)continue;
  changed=true;
  const x=t-k.hit.at, i=k.index;
  const a=bell(x,0,1.91,6.44),turn=bell(x,.09,2.95,8.71),snap=bell(x,0,.72,2.58);
  const step=sm(.148,i===3?3.56:3.13,x),slide=i===1?.273:i===2?.115:.456;
  const h=i===2?.072:-.072;
  const rep=aroundY([(i===2?.047:-.034)*turn,h*a,slide*step],q.dirY);
  p.root=add(p.root,rep);
  p.pitch+=(i===1?-.23:i===2?-.212:.468)*a;
  p.twist+=(i===1?.13:i===2?.431:-.593)*turn;
  p.roll+=(i===1?.091:i===2?-.331:.275)*a;
  p.h=add(p.h,add(rep,[.095*turn,(i===3?-.221:.134)*a,.17*snap]));
  p.off=add(p.off,add(rep,[-.099*turn,(i===3?-.187:.182)*a,.131*turn]));
  p.blade=slerp(p.blade,[.928,.345,-.133],a*.734);
  p.feet=p.feet.map((f,n)=>add(f,aroundY([0,i===2&&n?.057*a:0,slide*sm(.105+.334*n,3.6-.61*n,x)],q.dirY)))
 }
 return changed?fullBody(p,-1,t):base
}
function stepCheck(t,q){
 const blue=linkedHero(t,q),M=linkedEnemy(t,q).dat.subarray(16,32),w=sub(blue.g,pos(M));
 let near=.26,far=1.57;
 const ranges=[[-.258,.258],[0,.75],[-.137,.137]];
 for(let k=0;k<3;k++){
   const u=dot(axis(M,k),w),v=dot(axis(M,k),blue.axis),[a,b]=ranges[k];
   if(Math.abs(v)<1e-5){if(u<a||u>b)return null;continue}
   let lo=(a-u)/v,hi=(b-u)/v;if(lo>hi)[lo,hi]=[hi,lo];
   near=Math.max(near,lo);far=Math.min(far,hi);if(near>far)return null
 }
 return add(blue.g,scale(blue.axis,near))
}
function traceStep(q,k){
 const from=k.peak-1.64,to=k.peak+1.57;
 for(let n=0;n<=64;n++){
  let stamp=from+(to-from)*n/64,pt=stepCheck(stamp,q);
  if(!pt)continue;
  let lo=Math.max(from,stamp-(to-from)/64),hi=stamp;
  for(let z=0;z<10;z++){
    const mid=(lo+hi)/2,p=stepCheck(mid,q);
    if(p){hi=mid;pt=p}else lo=mid
  }
  let hero=linkedHero(hi,q),pre=linkedHero(hi-.072,q);
  // Project the local path out of the contacted face. A tip velocity pointing into
  // the torso used to hide the entire return arc behind the robe in side view.
  const bone=linkedEnemy(hi,q).dat.subarray(16,32),local=chestSpace(bone,pt);
  const side=scale(axis(bone,0),Math.sign(local[0]));
  const v=vecunit(sub(hero.tip,pre.tip)),slip=sub(v,scale(hero.axis,dot(v,hero.axis)));
  const w=sm(.155,.257,Math.abs(local[0]));
  const normal=vecunit(add(scale(hero.axis,-1),scale(side,w*.58)));
  const tangent=vecunit(add(slip,scale(normal,k.index===1?.21:.94)));
  const edge=clamp(dot(sub(pt,hero.g),hero.axis),.26,1.57);
  k.hit={at:hi,pt,wound:{p:add(pt,scale(normal,.013)),edge,normal,tangent}};
  return
 }
}
function scoreRoute(q){
 let events=[['attack'+(q.tip+1),CONTACT-(q.heavy?3.56:2.9)],['parry'+(q.tip+1),CONTACT]];
 if(q.heavy)events.push(['wind_groundHeel',CONTACT+2.14]);
 if(q.valid)events.push(['wind1',q.first-2.68]);
 if(q.connects)events.push(['flesh1',q.first]);
 for(const k of q.acts){
  const when=k.hit?k.hit.at:k.peak;
  events.push(['wind'+k.index,when-[0,2.68,2.26,2.52][k.index]]);
  if(k.hit)events.push(['flesh'+k.index,k.hit.at]);
 }
 return events.map(([v,t])=>[v,t/20])
}
