
// Local study times use the 20 Hz game tick, evaluated continuously for rendering.
const QT=[11,22,37], HT=[4,13,23], guardMass=[1,1.4,1.4];
const isGuard=m=>['parry','catch','mix'].includes(m);
const parried=(m,j)=>m==='parry'||m==='mix'&&j>0;
const matNames={parry:'振刀',catch:'普通格挡',mix:'先挡再振',flesh:'血肉',iron:'铁甲',air:'挥空',evade:'第二剑闪开'};
const titleSet=['斜斩','反手横切','纵劈'],touchSet=['平刺','返撩','截月'];
const poseMode=['无停顿','等时停顿','分招受力'];
function vecunit(p,alt=[0,0,1]){const q=len(p);return q<.000001?alt:scale(p,1/q)}
const anchor=(p,x,y,z)=>pos(modify(p,x,y,z));
function rotateV(v,k,a){
 const si=Math.sin(a),co=Math.cos(a);
 return add(add(scale(v,co),scale(cross(k,v),si)),scale(k,(1-co)*dot(v,k)))
}
function slerp(a,b,q){
 let w=vecunit(a),v=vecunit(b),k=vecunit(cross(w,v),[1,0,0]),ang=Math.acos(clamp(dot(w,v),-1,1));
 return rotateV(w,k,ang*q)
}
function basis(p,x,y,z){
 let m=I.slice();m.set(p,12);m.set(x,0);m.set(y,4);m.set(z,8);return m
}
function asLimb(p,q,side,ratio=1){
 let y=vecunit(sub(p,q),[0,1,0]),z=vecunit(cross(side,y)),x=vecunit(cross(y,z));
 return basis(p,x,scale(y,ratio),z)
}
function limb(p,end,bend,l0,l1){
 const d=sub(end,p),L=Math.max(.0001,len(d)),u=scale(d,1/L);
 const side=sub(bend,scale(u,dot(u,bend))),v=vecunit(side);
 const m=clamp((L*L+l0*l0-l1*l1)/(2*L),0,l0);
 return L>=l0+l1?mv(p,end,l0/(l0+l1)):add(p,add(scale(u,m),scale(v,Math.sqrt(Math.max(0,l0*l0-m*m)))))
}
function fullBody(p,f,t){
 const d=new Float32Array(272),put=(j,m)=>d.set(m,16*j);
 const root=p.root,face=f===1?0:Math.PI,P=poseAt(root,0,face),rib=poseAt(root,p.pitch,face+p.twist,p.roll);
 const head=poseAt(anchor(rib,0,.742,0),p.pitch*.18-.055,face+p.twist*.25,p.roll*.22);
 put(0,P);put(1,rib);put(2,head);
 const rh=anchor(rib,-.336,.648,0),lh=anchor(rib,.336,.648,0);
 function arm(o,from,to,bend){
   const end=add(from,scale(vecunit(sub(to,from)),clamp(len(sub(to,from)),.115,.676)));
   const e=limb(from,end,bend,.311,.325),w=mv(e,end,.805);
   const side=[.93*f,.15,0];
   put(o,asLimb(from,e,side,len(sub(from,e))/.311));
   put(o+1,asLimb(e,w,side,len(sub(e,w))/.25));put(o+2,asLimb(w,end,side));
   return end
 }
 const h=arm(3,rh,p.h,[-.8*f,-.95,-.36*f]);
 const other=arm(6,lh,p.off,[.85*f,-.92,-.25*f]);
 put(16,modify(I,...other));
 const z=vecunit(p.blade);
 // Use a stable blade frame even when the sword rises above the shoulder.
 const er=rotateV(vecunit(cross(vecunit([1,.11,.07]),z),[0,-1,0]),z,p.bank),x=vecunit(cross(er,z));
 const sword=basis(h,x,er,z);put(15,sword);
 for(let side of [-1,1]){
   let o=side===-1?9:12;
   const hip=anchor(P,side*.133,0,0),foot=p.feet[(side+1)/2];
   const knee=limb(hip,foot,[side*.32*f,.05,f],.37,.252);
   put(o,asLimb(hip,knee,[f,0,0],len(sub(hip,knee))/.375));
   put(o+1,asLimb(knee,foot,[f,0,0],len(sub(knee,foot))/.25));
   put(o+2,poseAt(foot,0,face+side*.185));
 }
 return {dat:d,g:h,axis:z,tip:add(h,scale(z,1.57)),root,H:p.h,stretch:len(sub(p.h,rh)),error:len(sub(h,p.h)),spec:p}
}
// Three authored contacts. Only the touch point is shared by both rigs.
const guards=[
 {c:[-.04,1.49,0],blue:[-.39,1.068,-.66],red:[.27,1.22,.68],throw:[-.32,.83,.47],attack:[1.08,1.34,-.23],rest:[.65,-.43,.36],side:-1},
 {c:[.072,1.18,-.008],blue:[-.255,1.55,-.71],red:[.235,.989,.69],throw:[.95,.46,.24],attack:[-1.38,-.025,-.47],rest:[.45,.86,.15],side:1},
 {c:[-.075,1.535,-.045],blue:[-.386,1.105,-.64],red:[.164,1.475,.68],throw:[-.86,.68,.51],attack:[.14,1.12,.115],rest:[.42,-.46,.93],side:-1}
];
function beat(t){
 if(t<16.5)return 0;if(t<29.5)return 1;return 2
}
const HGUARD=[.79,.96,1.36];
function guardRig(t,mode,style,defender){
 const j=beat(t),q=guards[j],hit=QT[j],a=t-hit,sg=q.side,f=defender?1:-1;
 const perfect=parried(mode,j),amp=(j===2?1.22:j===0?1:.94);
 const before=(j===0?0:j===1?16.5:29.5)-hit,after=(j===0?16.5:j===1?29.5:51)-hit;
 const start=sm(before,-.28,a),reset=sm(j===2?4.6:2.55,after,a);
 const brace=bell(a,before,-.035,after),charge=bell(a,before,defender?-1.85:-3.64,0);
 const L=style===0?0:style===1?2:HGUARD[j]*(perfect?1:1.10);
 const w=sm(L,(j===2?4.14:3.25),a)*(1-reset);
 const push=bell(a,0,Math.max(.95,L+.21),j===2?6.25:4.29);
 const spring=style!==2?0:Math.sin(1.04*clamp(a,0,.96)*Math.PI/2)*Math.exp(-Math.max(0,a-.96)*1.5)*(1-sm(1.8,2.9,a));
 const strain=(style===2?1:0)*bell(a,0,L,Math.min(4.65,L+1.82));
 const drive=sm(before,-.12,a)*(1-reset);
 const guardSlide=perfect?.042:.105*guardMass[j];
 const transfer=style===2?push*guardSlide:0;
 const retreat=defender?(perfect?.045:.218*guardMass[j]):(perfect?.205*amp:.024);
 const travel=(j===2?.223:.145)*drive-retreat*w;
 const lean=(defender?.127:.157)*(start-reset)+.058*drive;
 let yaw=(defender?(j===1?.515:.221):(j===1?.423:.315))*drive;
 yaw+=sg*(defender?-.31:.58)*charge+sg*(defender?.38:-.65)*w*(perfect?1:.46);
 let root=[f*(-.02+.043*drive)+sg*w*(defender?.055:-.08),.694-(defender?.041:.023)*drive-.038*charge-(defender&&!perfect?.109:.038)*push*amp,
   f*(-(j===2?1.518:1.435)+travel)-(defender?.57:1)*transfer];
 // Match the rest stance at beat boundaries.
 root[2]+=f*(.083*(j===2?1:0)*(1-drive));
 const hipTilt=(defender?-.065:.067)*sg*drive;
 const idle=defender?[-.425,1.008,-.957]:[.476,1.043,.958];
 let h0=defender?q.blue:q.red;
 const idleB=defender?[-.186,.733,.89]:[.18,.48,-.87];
 const windH=defender?add(h0,[sg*.08,-.141,-.123]):j===0?[.708,1.583,1.04]:j===1?[-.30,1.44,.956]:[.172,1.967,1.017];
 const windB=defender?q.rest:q.attack;
 const over=defender?add(h0,[sg*.247,.06,-.09]):add(h0,[-sg*.115,.273,.238]);
 const passive=defender?add(h0,[.058,-.24,-.219]):add(h0,[.117,-.15,-.115]);
 const throwDir=defender?[sg*.994,j===1?.662:-.132,.461]:q.throw;
 const heldDir=defender?[.51,.69,.56]:[-.073,-.391,-.931];
 const cp=add(q.c,[sg*.032*strain,-(perfect?.047:.096)*strain,-transfer]);
 const hLock=add(h0,[.015*strain,-(defender?.052:.033)*strain,-transfer]);
 const hBase=mv(idle,windH,sm(before,defender?-1.85:-3.64,a));
 const draw=sm(before,defender?-1.85:(j===1?-2.85:-3.64),a);
 let bBase=slerp(idleB,windB,draw);
 if(j===1&&!defender){
   const arc=vecunit([-.05,.74,.67]);
   bBase=slerp(slerp(idleB,arc,draw),slerp(arc,windB,draw),draw)
 }
 // Accelerate all the way to the edge, then keep both weapons bound to C while taking load.
 const fwd=clamp(1+a/(defender?2.55:3.2));
 let hand=mv(hBase,hLock,fwd**1.68),blade=slerp(bBase,sub(cp,hLock),fwd**2.12);
 if(a>=0){
   const wh=sm(L,j===2?4.28:3.14,a);
   hand=mv(hLock,perfect?over:passive,wh);
   blade=slerp(sub(cp,hLock),perfect?throwDir:heldDir,wh);
   hand=mv(hand,idle,reset);blade=slerp(blade,idleB,reset);
   // Decaying torsion has a node at the hilt. No change to the camera.
   const u=Math.max(0,a-L);
   const recoil=style===2?Math.sin(u*3.68)*Math.exp(-u*1.08)*.162*amp*(1-reset):0;
   blade=rotateV(blade,[0,0,1],sg*f*recoil);
 }
 const chestPitch=.086+lean-(defender?1:-1)*.026*push+(defender?(perfect?.045:-.22):perfect?-.36:.071)*w;
 const off0=defender?[.402,1.14,-.675]:[-.46,1.18,.728];
 const secondHand=mv(off0,add(hand,scale(blade,-.187)),(defender&&j!==1||!defender&&j===2)?.93*drive:.18*drive);
 const offHand=add(secondHand,[f*(.069*charge+.227*w),-.17*w,-.245*f*w]);
 const feet=[-1,1].map(side=>{
    const lead=side===-1;
    const stride=(j===2?.163:.117)*(lead?1:.57);
    const q=sm(before+(lead?.33:1),lead?-1.42:-.43,a)*(1-sm(lead?2.84:3.31,after,a));
    const st=bell(a,before+.13,lead?-3:-1.32,lead?-1.42:-.23);
    const k=bell(a,L+.1,lead?4.21:2.825,after);
    return [f*side*(.17+.046*q),.125+.079*st+.064*k,f*(-1.435+(lead?.226:-.188)+stride*q-(lead?.64:1.05)*retreat*w)-(defender?.48:1)*transfer];
 });
 return fullBody({root,pitch:chestPitch,twist:yaw,roll:hipTilt+sg*(.05*spring+.094*w),h:hand,blade,bank:(defender?-.58:.25)*sg+.14*spring,off:offHand,feet,cp,j,a,L,perfect},f,t)
}
