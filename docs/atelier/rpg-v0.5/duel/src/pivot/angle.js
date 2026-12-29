
// R283–286. A training partner wears one rigid boss plate and two ordinary flank plates.
// All dimensions and clock choices are for this rehearsal. The game supplies its own outcomes.
const STUDY={turn:1.54,air:7.4,rest:4.63,close:13.2,post:8.7};
const HARD=[[-.238,.238],[.194,.701],[.141,.296]];
const COAT=[[-.292,.292],[.034,.744],[-.157,.149]];
const SIDE_FENCE=[1.015,1.26,-1.026,1.499];
const SLOT={face:'落地前回身',late:'出刃后回身',still:'绕侧成功',wait:'转身后收势',left:'左闪返撩',right:'右闪返撩',stay:'原地平刺',wall:'贴墙受阻',hold:'侧闪收剑',defend:'立即防御',bare:'只看弹刀',evade:'侧击落空'};
function clipPart(b,m,bounds){
  const vec=sub(b.g,pos(m));
  if(![...vec,...b.axis,...m].every(Number.isFinite))throw Error('invalid rig, contact refused');
  let near=.26,far=1.57;
  for(let j=0;j<3;j++){
    const k=axis(m,j),base=dot(k,vec),dv=dot(k,b.axis),[a,z]=bounds[j];
    if(Math.abs(dv)<1e-7){if(base<a||base>z)return null;continue}
    let x=(a-base)/dv,y=(z-base)/dv;
    if(x>y)[x,y]=[y,x];
    near=Math.max(near,x);far=Math.min(far,y);
    if(near>far)return null
  }
  return {edge:near,pt:pointOnWeapon(b,near)}
}
function firstPart(blue,red){
 const m=red.dat.subarray(16,32);
 const h=clipPart(blue,m,HARD),w=clipPart(blue,m,COAT);
 if(!h&&!w)return null;
 const hard=h&&(!w||h.edge<w.edge+.00001);
 return {...(hard?h:w),hard:!!hard}
}
function findFirst(from,to,check){
 let p=from;
 for(let i=0;i<97;i++){
   let t=mix(from,to,i/96),z=check(t);
   if(z){
    for(let k=0;k<14;k++){const x=.5*(p+t),h=check(x);if(h){z=h;t=x}else p=x}
    return {...z,at:t}
   }
   p=t
 }
 return null
}

// R285–286. These are animation schedules only. The landing test and hit ray never read a scene label.
function pivotPlan(q){
 const m=q.move;
 if(!m||m.block)return null;
 if(q.tag==='face'||q.tag==='wait')return [m.start+.82,m.end-.33];
 if(q.tag==='late'&&q.acts.length)return [q.acts[0].start+.26,q.acts[0].start+3.91];
 return null
}
function posedPartner(t,q,p){
 const span=pivotPlan(q);
 if(!span||t<=span[0])return fullBody(p,-1,t);
 const u=clamp((t-span[0])/(span[1]-span[0])),spin=q.move.a,phase=sm(0,1,u);
 const coil=bell(u,0,.46,1),yaw=spin*phase;
 // The planted and stepping feet arrive on different beats. Transform the entire posed skeleton
 // and the sword together. The gold face and flank boxes are queried from the resulting rib matrix.
 const yFoot=[sm(.04,.78,u),sm(.23,1,u)];
 if(spin<0)yFoot.reverse();
 p.feet=p.feet.map((foot,i)=>{
    const z=about(foot,spin*yFoot[i]-yaw);
    z[1]+=.145*Math.sin(Math.PI*yFoot[i]);return z
 });
 p.pitch+=.132*coil;p.roll-=.061*spin*coil;p.twist-=.126*spin*coil;
 p.root=add(p.root,[0,-.071*coil,0]);
 p.h=add(p.h,[.048*coil,-.088*coil,.105*coil]);
 p.off=add(p.off,[-.044*coil,.044*coil,.145*coil]);
 const C=fullBody(p,-1,t),rotate=v=>rotateV(v,[0,1,0],-yaw);
 for(let n=0;n<17;n++){
  const mat=C.dat.subarray(n*16,n*16+16);
  mat.set(about(pos(mat),yaw),12);
  for(let k=0;k<3;k++)mat.set(rotate(axis(mat,k)),4*k);
 }
 C.g=about(C.g,yaw);C.axis=rotate(C.axis);C.tip=about(C.tip,yaw);C.root=about(C.root,yaw);
 return C
}
function guardAt(t,q){
 const r=partner(t,q),target=r.dat.subarray(16,32),normal=axis(target,2);
 return {base:pos(target),forward:vecunit([normal[0],0,normal[2]])}
}
function partner(t,q){
 const r=enemyRig(t,q);
 if(!q.armour||!q.valid)return r;
 const p=r.spec;
 // Unlike a soft target, the armoured dummy stays planted. It never leans into a withdrawal.
 const age=t-q.first;
 const brace=bell(age,0,1.06,4.13);
 p.pitch-=.035*brace;p.twist+=.018*brace;
 const recover=sm(.5,6.22,age);
 p.h=mv(p.h,[.473,1.512,1.193],recover);
 p.blade=slerp(p.blade,[.077,.891,.447],recover);
 p.off=mv(p.off,[-.421,1.455,1.125],recover);
 const attack=q.acts[0];
 if(attack&&q.tag==='evade'){
   const w=sm(attack.start+.24,attack.peak-.63,t);
   const move=aroundY([0,.067*bell(w,0,.49,1),1.242*w],-q.move.a);
   for(const f of ['root','h','off'])p[f]=add(p[f],move);
   p.feet=p.feet.map((v,i)=>add(v,[move[0],.144*bell(w,0,i?.69:.35,1),move[2]]));
   p.twist-=.186*bell(w,0,.568,1)
 }
 const k=attack?.hit;
 if(k&&t>k.at){
   const shock=bell(t-k.at,0,1.8,6.19),s=q.move?.sign||0;
   if(k.hard)p.pitch-=.043*shock;
   else{
    p.roll+=.173*shock*s;p.twist-=.223*s*shock;
    p.h=add(p.h,[-.070*s*shock,.168*shock,0])
   }
 }
 return posedPartner(t,q,p)
}
// The thrust approaches from below. Hold the edge at the contact until the elbow yields.
function stabSpec(t,q){
 const spec=followRig(t,q).spec;
 if(!q.valid)return spec;
 const a=t-CONTACT-q.start;
 if(a<=.19)return spec;
 const u=sm(.21,2.55,a),d=sm(1.34,4.37,a);
 const hand=[mix(-.41,-.144,d),mix(.921,1.186,d),mix(-1.063,-.283,d)];
 const line=slerp([-.411,.036,.918],[.083,.028,1],sm(.07,3.28,a));
 spec.h=mv(spec.h,hand,u);
 spec.blade=slerp(spec.blade,line,u);
 return spec
}
function facing(t,q){return aimPath(t,q)}
function recoverBase(t,q){
 if(!q.valid||t<=q.first)return stabSpec(t,q);
 const v=t-q.first,ref=q.anchor;
 const angle=q.move?.sign||0;
 const fold=bell(v,0,1.13,4.67),w=sm(.071,2.945,v),r=sm(2.11,6.28,v);
 const k=sm(.007,.345,v);
 const pull=mv(ref.h,[-.468,1.318,-.532],w);
 const away=mv(pull,[-.417,1.084,-.286],r);
 const h=add(away,[-.078*fold,.055*fold,-.064*k*(1-r)-.153*fold]);
 const b=slerp(slerp(ref.blade,[-.737,.596,.106],sm(.045,2.839,v)),[-.377,.403,.849],r);
 const p={...ref,h,blade:b,off:mv(ref.off,[.443,1.113,-.343],sm(.1,5.43,v)),
   twist:mix(ref.twist,.21,w)-.527*fold,roll:mix(ref.roll,.038,w)-.172*fold,pitch:mix(ref.pitch,.093,w)-.18*fold,
   bank:mix(ref.bank,.191,w)+.885*fold,root:add(mv(ref.root,[0,.672,-.686],w),[-.052*fold,-.055*fold,-.064*fold])};
 p.feet=ref.feet.map((f,n)=>mv(f,[n?.217:-.221,.125,n?-.924:-.425],sm(.031,3.16,v)));
 if(q.guard&&t>=q.guard){
   const u=t-q.guard,f=sm(0,2.1,u);
   return blendPose(p,{...p,h:[-.372,1.15,-.118],blade:vecunit([.738,.619,-.017]),pitch:.174,twist:.341,off:[.348,1.29,-.295],bank:.514},f)
 }
 if(!q.move||t<=q.move.start)return p;
 const z=q.move,n=clamp((t-z.start)/(z.end-z.start)),air=bell(n,0,.46,1);
 const gather=sm(0,.595,n),pose=sm(.56,.99,n),blocked=!!z.block;
 // One foot pushes; the outside leg travels first, then the inside heel catches the floor.
 const side=angle*(blocked?.272:1),x=side*bell(n,0,.39,1);
 const body=add(mv(p.root,[0,.655,-.632],gather),[.124*x,-.18*air,-.116*air]);
 const pref={...p,root:body,twist:mix(p.twist,.25,gather)-.448*x,roll:mix(p.roll,.022,gather)-.446*x,
    pitch:mix(p.pitch,.145,gather)+.382*air,bank:mix(p.bank,-.106,gather)+.613*air,
    h:mv(p.h,[-.449,1.042-.242*air,-.266-.347*air],gather),
    off:mv(p.off,blocked?[.429+.205*air,1.048-.193*air,-.356]:[.439+.122*air,1.048+.073*air,-.429+.251*air],gather),
    blade:slerp(p.blade,slerp([-.874,-.256,-.334],[-.404,.067,.954],pose),sm(.025,.597,n)),
    feet:p.feet.map((f,j)=>{
       const lead=angle>0?j===1:j===0;
       let jump=bell(n,lead?.027:.158,lead?.362:.586,lead?.888:1);
       const push=side*bell(n,0,lead?.316:.534,1);
       return add(mv(f,[j?.207:-.213,.125,j?-.836:-.355],gather),[push*(lead?.214:-.249),jump*(lead?.277:.169),jump*(lead?.192:-.272)])
    })};
 return pref
}
// A level recovery is chambered at the ribs. The flank cut lifts the elbow along the near face.
function strokePose(t,q,k){
 const p=posture(t,q,k),a=stepClock(t,k),w=sm(-2.88,-1.43,a)*(1-sm(1.76,3.94,a));
 if(k.index===1){
   const reach=sm(-2.14,.22,a);
   const wrist=[-.217+.094*reach,1.198-.025*reach,-.934+.537*reach];
   p.h=mv(p.h,wrist,w);
   p.blade=slerp(p.blade,[.103,.009,1],w);
 }else{
   const u=q.move.sign;
   const grip=stages(a,[[-1.48,[-.393,.803,-.635]],[-.86,[-.221,.901,-.494]],[-.12,[-.144,1.067,-.351]],[.55,[-.131,1.264,-.398]],[1.51,[-.267,1.456,-.587]]]);
   const b=stages(a,[[-1.5,[-.244,-.421,.94]],[-.77,[.047,-.253,.946]],[-.21,[.089,-.047,.99]],[.14,[.119,.078,.98]],[.62,[.154,.318,.941]],[1.68,[.467,.918,.251]]],true);
   p.h=mv(p.h,grip,w);
   p.blade=slerp(p.blade,b,w);
 }
 return p
}
function studyHero(t,q){
 let p=recoverBase(t,q);
 const k=q.acts[0];
 if(k&&t>k.start){
    let x=t;
    if(k.hit?.hard&&x>=k.hit.at)x=k.hit.at;
    p=blendPose(recoverBase(x,q),strokePose(x,q,k),sm(k.start,k.start+2.06,x));
    if(k.hit?.hard&&t>k.hit.at){
       // Both cuts can rebound. An upward cut opens the elbow and carries across the shoulder.
       const f=t-k.hit.at,fold=bell(f,0,1.5,5.84),z=sm(.01,.442,f);
       if(k.index===2){
         const split=sm(.183,2.44,f),rise=bell(f,.181,2.29,6.48);
         p={...p,h:add(p.h,[-.212*fold,.333*rise,-.334*fold-.154*sm(.002,.301,f)]),
           blade:slerp(p.blade,[-.868,.48,-.421],split),roll:p.roll-.166*fold,twist:p.twist-.84*fold,
           pitch:p.pitch-.123*fold,bank:p.bank+.862*rise};
       }else{
         p={...p,h:add(p.h,[-.149*fold,.151*fold,-.31*fold-.104*z]),blade:slerp(p.blade,[-.632,.777,-.16],sm(.125,2.49,f)),
           twist:p.twist-.67*fold,pitch:p.pitch-.249*fold,bank:p.bank+.639*fold};
       }
       p=blendPose(p,recoverBase(t,q),sm(2.54,7.43,f))
    }
 }
 return expand(p,facing(t,q))
}
function atPlate(t,q){return firstPart(studyHero(t,q),partner(t,q))}
function makePlate(tag='left',heavy=true,down=demoPress(heavy),manual=false){
 const q=makeOrder('front',heavy,down,manual?'manual':'demo');
 Object.assign(q,{connects:false,armour:true,dirY:0,acts:[],first:Infinity,contact:q.hit,wound:null,extraction:null,move:null,wall:tag==='wall',tag,guard:0,pending:null});
 if(!q.valid){q.end=CONTACT+BUFFER+3;return q}
 const a=CONTACT+q.start;
 const z=findFirst(a+2.54,a+5.23,t=>atPlate(t,q));
 if(!z?.hard)throw Error('missing hard contact '+JSON.stringify(z));
 q.first=z.at;q.contact=z.at-CONTACT;q.impact=z;q.anchor=stabSpec(z.at,q);
 q.end=q.first+16.2;
 return q
}

// A/D is a request, never a side verdict. The simulated motor below is replaced by server travel in MC.
function aimPath(t,q){
 if(!q.move)return 0;
 const m=q.move,n=clamp((t-m.start)/(m.end-m.start));
 return m.block?m.limit*Math.sin(Math.PI*n)**2:m.a*sm(.018,1,n)
}
function sweepDash(s,wall){
 const move={a:s*STUDY.turn,sign:s,block:false,limit:0};
 if(!wall)return move;
 let last=[0,0,-.638];
 for(let i=1;i<=54;i++){
    const a=move.a*i/54,b=about([0,0,-.638],a);
    if(intersectsWall(last,b,SIDE_FENCE,.335)){
      move.a=0;move.limit=STUDY.turn*s*Math.max(0,(i-9)/54);
      move.block=true;return move
    }
    last=b
 }
 return move
}
function eligible(q,t){
 return q.valid&&!q.guard&&!q.acts.length&&Number.isFinite(t)&&t>=q.first&&t<q.first+STUDY.close
}
function tryMove(q,t,sign){
 if(q.move||!eligible(q,t)||![-1,1].includes(sign))return false;
 q.move={...sweepDash(sign,q.wall),start:t,end:t+STUDY.air};
 q.end=q.move.end+STUDY.post+3;
 return true
}
function guardAfter(q,t){
 if(!eligible(q,t)||q.move)return false;
 q.guard=t;q.end=t+10.3;return true
}
function settleStep(q,t){
 const m=q.move;
 if(!m||t<m.end||m.done)return false;
 const actual=studyHero(m.end,q).root;
 const pose=guardAt(m.end,q);
 const d=vecunit([actual[0]-pose.base[0],0,actual[2]-pose.base[2]]);
 const start=studyHero(m.start,q).root,base=guardAt(m.start,q).base;
 const f=vecunit([start[0]-base[0],0,start[2]-base[2]]);
 const travel=m.sign*(f[0]*(actual[2]-start[2])-f[2]*(actual[0]-start[0]));
 m.pose=pose;m.travel=travel;m.cos=dot(d,pose.forward);
 m.done=true;
 // A rehearsal threshold for the two distinct poses. No fixed degrees exported to gameplay.
 m.side=!m.block&&travel>1&&m.cos<.62;
 m.where=actual;
 if(q.pending!==null){
    const held=q.pending;q.pending=null;
    return sendStroke(q,held,m.end)
 }
 return false
}
function sendStroke(q,input,from){
 if(!q.valid||q.guard||q.acts.length)return false;
 if(q.move&&!q.move.done)return false;
 const i=q.move?.side?2:1;
 const start=Math.max(from+.08,q.first+STUDY.rest);
 const k={tap:input,start,peak:start+(i===2?5.01:4.36),entry:-.066,goal:i===2?.106:-.042,index:i,label:STEP_NAME[i],hit:null};
 q.acts.push(k);q.end=k.peak+10.72;
 k.hit=findFirst(k.peak-2.17,k.peak+1.63,t=>atPlate(t,q));
 return true
}
function strikeAgain(q,t){
 if(!q.valid||q.guard||q.acts.length||q.pending!==null||!Number.isFinite(t)||t<q.first)return false;
 if(q.move){
    if(t<q.move.start||t>=q.move.end+STUDY.post)return false;
    if(t<q.move.end&&!q.move.done){q.pending=t;return true}
    settleStep(q,t)
 }else if(!eligible(q,t))return false;
 return sendStroke(q,t,t)
}
function angleDemo(tag='left',h=true){
 const q=makePlate(tag,h),a=q.first;
 if(tag==='bare')return q;
 if(tag==='defend'){guardAfter(q,a+.06);return q}
 if(tag==='stay'){strikeAgain(q,a+2.06);return q}
 if(!tryMove(q,a+1.657,tag==='right'?-1:1))throw Error('no move');
 if(tag!=='wait'&&tag!=='hold'&&tag!=='right')strikeAgain(q,q.move.start+3.19);
 settleStep(q,q.move.end);
 if(tag==='right')strikeAgain(q,q.move.end+1.348);
 return q
}
function hitsAt(q){
 const a=[];
 if(q.valid)a.push({name:'回刺',start:CONTACT+q.down,at:q.first,kind:'硬甲弹开',hit:true,idx:'反',percent:10});
 for(const k of q.acts){
  const h=k.hit;
  a.push({name:k.label,start:k.start,at:h?.at??k.peak,kind:!h?'挥空':h.hard?'硬甲弹开':'普通鲸甲',hit:!!h,idx:k.index===2?'二':'一',percent:!h?0:h.hard?10:40})
 }
 return a
}
function soundAngle(q){
 const a=[['attack'+(q.tip+1),CONTACT-(q.heavy?3.56:2.9)],['parry'+(q.tip+1),CONTACT]];
 if(q.heavy)a.push(['wind_groundHeel',CONTACT+2.14]);
 if(q.valid)a.push(['wind1',q.first-2.68],['iron3',q.first]);
 if(q.move)a.push([q.move.sign===1?'wind_clothL':'wind_clothR',q.move.start],['wind_groundHeel',q.move.end-.423]);
 if(q.guard)a.push(['wind_clothR',q.guard]);
 for(const k of q.acts){
  const h=k.hit;
  a.push(['wind'+k.index,(h?.at??k.peak)-(k.index===2?2.26:2.51)]);
  if(h)a.push([h.hard?'iron1':'iron2',h.at])
 }
 return a.map(([k,t])=>[k,t/20])
}
function tapMoments(q){
 const out=[];
 if(q.valid)out.push(['J',CONTACT+q.down]);
 if(q.move)out.push([q.move.sign===1?'A':'D',q.move.start]);
 if(q.guard)out.push(['F',q.guard]);
 for(const k of q.acts)out.push(['J',k.tap]);
 return out
}
function stateText(q,t){
 if(t<CONTACT)return '来刀';
 if(t<CONTACT+q.open)return '振刀';
 if(!q.valid||t<CONTACT+q.down)return '等反击';
 if(t<q.first)return '回刺';
 if(q.guard&&t>=q.guard)return '架剑防御';
 const k=q.acts[0],m=q.move;
 if(k&&t>=k.start)return t<(k.hit?.at??k.peak)?k.label+(q.tag==='late'&&t>k.start+.44?' · 对手回身':'出剑'):t>k.peak+4?'收势':k.label+' · '+(k.hit?(k.hit.hard?'再次弹开':'普通鲸甲'):'挥空');
 if(m&&t>=m.start){
    const tapped=q.pending??k?.tap??Infinity;
    if(t<m.end)return t>=tapped?'已预按 · 等落点':m.block&&t>m.start+2.78?'侧闪受阻':'侧闪';
    return t<m.end+4.68?(m.side?'落在侧面':'仍在正面'):'收势'
 }
 return t<q.first+3.63?'撞上硬甲 · 弹开':'收势'
}
