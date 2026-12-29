
const CONTACT=11, BUFFER=32, FLANK=18, BOXEARLY=4, AFTER=36, BZ=1.435;
const txtKind={front:'顺势直刺',left:'左绕回切',right:'右绕反撩',early:'按早了',rest:'不追击',wall:'贴墙收步',miss:'对方闪开',block:'普通格挡'};
function toolParry(kind){return kind!=='block'}

// The orange sword must actually leave the defensive blade before the first allowed press.
// Markers sampled on the existing two reference clips. Do not run render geometry on the server.
const releaseTick=heavy=>heavy?3:2;
const demoPress=heavy=>releaseTick(heavy)+1.4;
function assess(kind,heavy,age){
 if(!Number.isFinite(age)||age<0||kind==='rest'||kind==='block')return 'none';
 if(age<releaseTick(heavy))return 'early';
 return age>=BUFFER?'late':age>=FLANK?'direct':'any'
}
function contactVector(q){
 const t=CONTACT+q.contact,edge=followRig(t,q),prev=followRig(t-.12,q);
 const d=clamp(dot(sub(q.point,edge.g),edge.axis),.26,1.57);
 const carry=vecunit(sub(add(edge.g,scale(edge.axis,d)),add(prev.g,scale(prev.axis,d))));
 const bone=enemyRig(t,q).dat.subarray(16,32);
 const outward=vecunit(axis(bone,2));
 // Let the cut emerge on the near side of the actual surface. No camera space hit positions.
 const tang=sub(carry,scale(outward,dot(carry,outward)));
 return {p:add(q.point,scale(outward,.013)),edge:d,normal:outward,tangent:vecunit(add(tang,scale(outward,q.dir?.38:.49)))}
}

function makeOrder(kind='front',heavy=false,down=demoPress(heavy),pattern='demo',response='follow'){
 if(kind==='early')down=0;
 let dir=kind==='left'||kind==='wall'?1:kind==='right'?-1:0;
 const gate=assess(kind,heavy,down), valid=gate==='any'||gate==='direct';
 if(!valid||down>=FLANK)dir=0;
 const elapsed=valid?down:1000;
 const start=elapsed+(dir?(heavy?6.66:6.22):.21);
 const hit=start+4;
 const aim=dir>0?1:dir<0?2:0;
 const extra=pattern==='manual'?CONTACT+BUFFER+15:CONTACT+24;
 const q={kind,response,gate,open:releaseTick(heavy),dir,heavy,down,valid,elapsed,start,hit,aim,pattern, connects:false,contact:hit,
  end:valid?Math.max(extra,CONTACT+hit+12.5):extra,
  blue:toolParry(kind),wall:kind==='wall',tip:heavy?2:0};
 if(q.wall&&q.dir){
   const blocked=wallSweep(q);
   if(blocked){
     const front=makeOrder('front',heavy,down,pattern,response);
     return {...front,kind,wall:true,blocked}
   }
 }
 if(valid)traceBlade(q);
 if(q.connects){q.wound=contactVector(q);q.extraction=drawoutInfo(q)}
 return q
}
function blendPose(x,y,v){
 if(v<=0)return x;if(v>=1)return y;
 const ans={...x,...y};
 for(const a of ['root','h','off'])ans[a]=mv(x[a],y[a],v);
 for(const a of ['pitch','roll','twist','bank'])ans[a]=mix(x[a],y[a],v);
 ans.blade=slerp(x.blade,y.blade,v);
 ans.feet=x.feet.map((p,i)=>mv(p,y.feet[i],v));
 return ans
}
function releasePose(t,q,defender){
 const j=q.tip,a=t-CONTACT,parry=q.blue;
 const src=guardRig(clamp(QT[j]+a,j===0?0:29.5,QT[j]+(j===0?2.62:3.87)),parry?'parry':'catch',2,defender).spec;
 let k=0;
 if(q.heavy&&defender&&parry&&a>0){
   // Absorb the vertical cut in the shoulder. Take weight through the rear foot.
   let load=bell(a,0,1.83,5.04),give=sm(.25,3.44,a)*(1-sm(4.08,8.52,a));
   let drift=[.035*give,-.11*load,-.196*give];
   let h=add(src.h,scale(drift,.92)),blade=a<1.45?vecunit(sub(src.cp,h)):slerp(vecunit(sub(src.cp,h)),src.blade,sm(1.45,2.78,a));
   Object.assign(src,{root:add(src.root,drift),h,blade,pitch:src.pitch-.089*load,roll:src.roll+.108*give,
    feet:src.feet.map((x,i)=>add(x,[0,.022*load,-give*(i?.242:.139)]))});
 }
 const w=defender?1:-1;
 k=sm(q.heavy?3.5:2.35,q.heavy?10.6:8.59,a);
 const settle=defender?{root:[0,.662,-1.353],h:[-.362,1.039,-.744],blade:[.105,.746,.82],
   off:[.396,1.097,-.855],pitch:.141,twist:.342,roll:.003,bank:-.25,feet:[[-.25,.125,-1.108],[.216,.125,-1.575]]}:
   {root:[.019,.687,BZ],h:[.44,1.185,1.04],blade:[.764,.864,.05],off:[-.53,1.11,1.025],pitch:.087,twist:.179,roll:-.008,bank:.53,feet:[[.19,.125,1.243],[-.213,.125,1.607]]};
 const pose=blendPose(src,settle,k);
 if(k>=1&&defender)pose.cp=guards[j].c;
 return pose
}
function tempo(a,q){
 const x=a-q.contact;
 if(!q.connects||x<=0||x>=6.3)return a;
 const h=[1.1,1.4,1.8][q.aim];
 if(x<h)return q.contact+x*.11;
 const v=(x-h)/(6.3-h);
 return a-.89*(1-v)*(1-v)*(h*(1+2*v)+(6.3-h)*v)
}
const flankAngle=109*Math.PI/180;
function excursion(a,q){
 const progress=sm(q.elapsed,q.hit-.34,a),turn=q.dir*flankAngle*sm(q.elapsed+.23,q.hit-.49,a);
 return {progress,turn}
}
function about(origin,angle){
 const z=origin[2]-BZ,co=Math.cos(angle),si=Math.sin(angle);
 return [co*origin[0]-si*z,origin[1],BZ+si*origin[0]+co*z]
}
function expand(p,turn){
 const C=fullBody(p,1,0);if(!turn)return C;
 const rotate=v=>rotateV(v,[0,1,0],-turn);
 for(let n=0;n<17;n++){
  const m=C.dat.subarray(n*16,n*16+16);
  m.set(about(pos(m),turn),12);
  for(let k=0;k<3;k++)m.set(rotate(axis(m,k)),4*k)
 }
 C.g=about(C.g,turn);C.axis=rotate(C.axis);C.tip=about(C.tip,turn);C.root=about(C.root,turn);
 return C
}
function centerAt(q){return [[.057,1.217,BZ-.164],[-.067,1.29,BZ-.182],[.036,1.105,BZ-.178]][q.aim]}
function followRig(t,q){
 const a=t-CONTACT,s=q.dir,orig=releasePose(t,q,true);
 if(!q.valid||a<=q.elapsed)return fullBody(orig,1,t);
 const now=tempo(a,q),u=now-q.hit,age=a-q.elapsed;
 const {progress,turn}=excursion(a,q);
 const to=sm(q.elapsed,q.hit-(s?3.93:1.37),a);
 const take=s?bell(a,q.elapsed,q.start-.08,q.hit):bell(a,q.elapsed,q.elapsed+1.38,q.hit);
 const stretch=bell(u,-3.16,0,5.49),follow=sm(.22,2.71,u),recover=sm(2.65,9.34,u);
 const intro=clamp((now-q.start)/4),swing=intro*intro;
 const lunge=(q.heavy?.161:.017)*(1-sm(q.elapsed,q.hit,a));
 const rear=s?1.41:1.36,depth=s?.59:.80;
 const step=progress*(depth-(s?.04:.102)*recover),z=-rear+step-lunge;
 let root=[s?-.076*take:-.039*stretch,.662-.099*take-.067*stretch+.036*follow-.026*recover+(s?.10*bell(progress,.081,.51,.914):0),z];
 const bank=s===0?-.73:s>0?.93:-.46;
 const setup=s===0?[-.432,.955,z+.471]:s===1?[-.606,1.581,z+.279]:[.232,.913,z+.443];
 const from=s===0?[-.733,-.156,.86]:s===1?[-.99,.51,.133]:[.867,-.55,.18];
 const at=s===0?[-.103,1.197,z+.833]:s===1?[-.39,1.224,z+.745]:[-.073,1.047,z+.708];
 const past=s===0?[-.118,1.174,z+.904]:s===1?[.241,1.098,z+.616]:[-.699,1.399,z+.537];
 const goal=s===0?[.13,.076,1]:s===1?[.94,-.285,.176]:[-.766,.744,.206];
 let hand=mv(mv(setup,at,sm(-3.54,0,u)),past,follow);
 let blade=slerp(from,vecunit(sub(centerAt(q),hand)),swing);
 if(u>0)blade=slerp(vecunit(sub(centerAt(q),hand)),goal,follow);
 const resistance=q.connects?bell(a-q.contact,0,.7,2.4):0;
 hand=add(hand,scale(blade,.021*resistance));
 const carry=sm(-1.92,2.37,u);
 let twist=s===0?.24+.233*stretch:s===1?.094+.919*carry:.836-.921*carry;
 const off=s===0?[.59,1.112,z-.437*stretch]:s===1?[.56,1.24,z-.27*carry]:[.556,1.284,z-.23*(1-carry)];
 function foot(i){
   const lead=i===0,q0=lead?-.225:.204,dz=lead?.25:-.213;
   const l=s?sm(lead?-.04:.15,lead?.82:1,progress):sm(lead?0:.22,lead?.83:1,progress);
   let zz=-rear+depth*l+dz-.087*recover;
   const lift=lead?bell(progress,.026,.37,.829):bell(progress,.15,.56,1);
   return [q0+(lead?-.051:.03)*stretch+(s?((lead?1:-1)*s*.166*lift):0),.125+lift*(s?(lead?.295:.217):.135),zz+(s?(lead?1:-1)*.137*lift:0)]
 }
 const pose={root,h:hand,blade,off,twist,roll:-.086*take+(s===0?.106:s>0?.175:-.163)*stretch,pitch:.16+.13*take+.185*stretch-.084*follow,bank:bank+.22*stretch,feet:[foot(0),foot(1)],cp:guards[q.tip].c};
 const rest={root:[0,.677,z],h:[-.362,1.07,z+.49],blade:[-.335,.37,.839],off:[.457,1.05,z+.377],pitch:.16,twist:.254,roll:0,bank:.18,feet:[[-.207,.125,z+.234],[.205,.125,z-.229]],cp:guards[q.tip].c};
 let x=blendPose(orig,blendPose(pose,rest,recover),to);
 // A return thrust is a push and a pull. The line was chosen before hit resolution.
 // Keep both the contact pose and the previous attack timing intact, without target homing.
 if(q.connects&&!q.dir&&a>q.contact){
    const age=a-q.contact,unload=sm(1.88,4.29,age),recover=sm(4.53,8.54,age);
    const settle=sm(0,.63,age)*(1-recover);
    const st=bell(age,.04,1.71,3.24);
    x.h=add(x.h,scale([-.081*unload,-.064*unload+.021*st,.058*st-.422*unload],1-recover));
    const path=add(q.point,[.068*sm(0,1.58,age)-.176*unload,.012*st-.073*unload,.0]);
    x.blade=slerp(x.blade,vecunit(sub(path,x.h)),settle);
    x.bank+=settle*(-.24*st+.451*unload);
    x.twist-=.169*unload*(1-recover);
    x.pitch-=.069*unload*(1-recover);
    x.off=add(x.off,scale([.07,.039,.179],unload*(1-recover)))
 }
 return expand(x,turn)
}
function enemyRig(t,q){
 const a=t-CONTACT,base=releasePose(t,q,false);
 const j=q.tip;
 const guard=sm(j===2?2.96:1.92,j===2?5.19:4.13,a)*(1-sm(7,13,a));
 const lift=sm(q.elapsed,q.hit-1.59,a)*(1-sm(2.46,7.5,a-q.hit));
 const arm=Math.max(guard,lift),held={root:[0,.694,BZ],pitch:.053,twist:.139,roll:.016,
   h:[.589,1.458,1.158],blade:[.763,.522,.166],bank:.35,off:[-.607,1.132,1.17],feet:[[.178,.125,1.228],[-.214,.125,1.654]]};
 let p=blendPose(base,held,arm);
 if(q.blue&&!q.valid&&a>9||!q.blue&&a>9){
   const idle={...held,blade:[-.485,.699,-.721],h:[.256,1.157,.867],off:[-.34,1.11,1.028]};
   p=blendPose(p,idle,sm(9,16,a))
 }
 let x=a-q.contact;
 if(q.kind==='miss'&&q.valid){
  const side=.992*sm(-3.05,-.48,x);
  for(let a of ['root','h','off'])p[a]=add(p[a],[side,.05*bell(x,-3,-1.3,.22),0]);
  p.feet=p.feet.map((f,i)=>add(f,[side,.128*bell(x,-3.1,-1.88+.91*i,.39),0]));
  p.blade=slerp(p.blade,[.176,.98,-.12],sm(-3,0,x));
 }
 const fresh=q.response==='follow'&&q.dir===0;
 if(q.connects&&x>=0&&fresh){
   settleLight(p,x,q)
 }else if(q.connects&&x>=0){
  const delta=tempo(a,q)-q.contact,recoil=bell(delta,-.02,1.59,6.13),push=sm(.041,3.74,delta);
  const lag=bell(x,0,.78,2.51),power=q.heavy?1.21:1;
  const v=vecunit(sub([0,0,BZ],about([0,0,-.6],q.dir*flankAngle)));
  const step=add(scale(v,power*((q.dir?.355:.462)*push+.027*lag)),[0,-.067*recoil,0]);
  p.root=add(p.root,step);
  p.h=add(p.h,add(step,[.102*recoil,.126*recoil,.163*recoil]));
  p.off=add(p.off,add(step,[-.172*recoil,-.135*recoil,.044*recoil]));
  p.pitch-=(q.dir===0?.46:.135)*recoil+.047*lag;
  p.twist+=q.dir*(.736*recoil+.102*lag);
  p.roll+=(q.dir===0?-.119:q.dir*.34)*recoil;
  p.feet=p.feet.map((f,i)=>add(f,add(scale(v,power*(q.dir?.355:.462)*sm(.04+i*.55,3.9+i*.18,delta)),[0,.084*bell(delta,.1+i*.49,1.86+i,.0+4.16),0])));
  p.blade=slerp(p.blade,[.254,.583,-.94],sm(2.53,8.91,x))
 }
 if(q.valid&&q.dir===0){
   const releaseArm=sm(q.elapsed,q.hit-1.08,a)*(1-sm(3.85,8.31,a-q.hit));
   const drift=[-.719,-.141,.069];
   p.off=mv(p.off,add(p.root,drift),releaseArm);
   if(fresh&&q.connects&&x>=0){
     const lag=bell(x,0,1.77,4.01),pull=bell(q.extraction?x-q.extraction.release:-100,0,1.67,5.21);
     p.off=add(p.off,[.067*pull,-.065*lag,.105*lag-.175*pull]);
   }
 }
 const rig=fullBody(p,-1,t);
 if(fresh&&q.connects&&x>=0){
   // Chin follows the chest with a slight delay. No extra root displacement.
   const tuck=bell(x,.12,1.63,5.4),settle=bell(x,2.01,4.08,7.82);
   const head=poseAt(anchor(rig.dat.subarray(16,32),0,.742-.029*tuck,.078*tuck+.022*settle),p.pitch*.18-.055+.228*tuck+.063*settle,
                  Math.PI+p.twist*.25-.088*tuck,p.roll*.22+.048*tuck);
   rig.dat.set(head,32)
 }
 return rig
}

function boxCheck(t,q){
 let blue=followRig(t,q),red=enemyRig(t,q),M=red.dat.slice(16,32),w=sub(blue.g,pos(M)),near=.26,far=1.57;let ij=0;
 const ranges=[[-.258,.258],[0,.75],[-.137,.137]];
 for(let k=0;k<3;k++){let u=dot(axis(M,k),w),v=dot(axis(M,k),blue.axis),[a,b]=ranges[k];if(Math.abs(v)<1e-5){if(u<a||u>b)return null;else continue}let lo=(a-u)/v,hi=(b-u)/v;
  if(lo>hi)[lo,hi]=[hi,lo];near=Math.max(near,lo);far=Math.min(far,hi);if(near>far)return null;
 }
 return add(blue.g,scale(blue.axis,near));
}

function traceBlade(q){
 // The reference windows are relative to counter motion, not to JustGuard.
 const from=q.start+4/30*20,to=q.start+8/30*20;
 for(let i=0;i<=64;i++){
   let a=from+(to-from)*i/64;
   let p=boxCheck(a+CONTACT,q);
   if(!p)continue;
   let lo=Math.max(from,a-(to-from)/64),hi=a;
   for(let j=0;j<9;j++){
     const mid=(lo+hi)/2,impact=boxCheck(CONTACT+mid,q);
     if(impact){hi=mid;p=impact}else lo=mid
   }
   q.contact=hi;q.point=p;q.connects=true;return
 }
}
const PLAN_CACHE=new Map();
function fixedOrder(k,h,stamp=demoPress(h),response='follow'){
 const key=k+'-'+h+'-'+stamp+'-'+response;
 if(!PLAN_CACHE.has(key))PLAN_CACHE.set(key,makeOrder(k,h,stamp,'demo',response));
 return PLAN_CACHE.get(key)
}

// Four contiguous wall panels. Sweep the fighter's horizontal body along every substep.
const FENCE=[1.016,1.26,-1.026,1.499];
function intersectsWall(a,b,box=FENCE,half=.30){
 let lo=0,hi=1;
 for(let i=0;i<2;i++){
   const r=i*2,u=a[r],k=b[r]-u,min=box[r]-half,max=box[r+1]+half;
   if(Math.abs(k)<1e-8){if(u<min||u>max)return false;continue}
   let near=(min-u)/k,far=(max-u)/k;
   if(near>far)[near,far]=[far,near];lo=Math.max(lo,near);hi=Math.min(hi,far);
   if(lo>hi)return false
 }
 return true
}
function wallSweep(q,box=FENCE){
 let p=followRig(CONTACT+q.elapsed,q).root;
 for(let j=1;j<=48;j++){
   let r=followRig(CONTACT+mix(q.elapsed,q.hit,j/48),q).root;
   if(intersectsWall(p,r,box))return {step:j,previous:p,next:r};
   p=r
 }
 return null
}

function pointOnWeapon(hero,d){return add(hero.g,scale(hero.axis,d))}
function chestAt(q,age){return enemyRig(CONTACT+q.contact+age,q).dat.slice(16,32)}
function chestSpace(b,v){return [0,1,2].map(i=>dot(axis(b,i),sub(v,pos(b))))}
function fromChest(b,local){return local.reduce((p,val,i)=>add(p,scale(axis(b,i),val)),pos(b))}
// First leave of the moving target only. This record has no combat callback.
function drawoutInfo(q){
 if(!q.connects||q.dir!==0)return null;
 const base=CONTACT+q.contact,c0=chestAt(q,0);
 let before=0,after=-1,hit=boxCheck(base,q)||q.point;
 for(let step=1;step<=120;step++){
  const age=step/20,w=boxCheck(base+age,q);
  if(!w){after=age;break}
  before=age;hit=w;
 }
 if(after<0)return null;
 for(let i=0;i<12;i++){
  const mid=(before+after)*.5,w=boxCheck(base+mid,q);
  if(w){before=mid;hit=w}else after=mid
 }
 const b=followRig(base+before,q),d=clamp(dot(sub(hit,b.g),b.axis),.26,1.57);
 const end=followRig(base+after+1.5,q);
 return {release:after,localIn:chestSpace(c0,q.point),localOut:chestSpace(chestAt(q,before),hit),
    edge:d,initialAxis:followRig(base,q).axis,depart:vecunit(sub(pointOnWeapon(end,d),hit)),from:hit}
}

// R280. A single continuous reaction. Motion is not a second combat event.
// x is local time since the one direct impact. Only the upper body follows the blade.
function settleLight(p,x,q){
 const force=q.heavy?1:.91, travel=.462*(q.heavy?1.21:1);
 const draw=q.extraction?x-q.extraction.release:-100;
 const hit=bell(x,0,1.148,3.62),brace=bell(x,.035,1.679,5.52);
 const lean=bell(draw,0,1.73,6.075);
 const shoulder=bell(draw,0,1.56,5.12),step=sm(.24,3.041,x);
 const breathe=bell(draw,1.75,4.17,7.84);
 const rear=sm(.11,2.84,x),lead=sm(.56,3.39,x);
 const along=[.036*brace-.016*lean,-.089*brace-.023*lean+.011*breathe,travel*step];
 p.root=add(p.root,along);
 // Open shoulders away from the penetrating blade, then let the left shoulder follow its exit.
 p.pitch+=(-.226*hit-.079*brace+.162*lean-.025*breathe)*force;
 p.roll+=(-.079*hit+.101*shoulder-.024*breathe)*force;
 p.twist+=(.106*hit-.394*shoulder+.026*breathe)*force;
 p.h=add(p.h,add(along,[.054*brace,.133*hit-.083*lean,.168*brace-.083*lean]));
 p.off=add(p.off,add(along,[-.051*brace+.112*lean,-.108*brace-.03*lean,.078*hit-.188*lean]));
 p.bank+=.171*hit-.182*lean;
 p.feet=[[.178+.048*lead,.125,1.228+travel*lead],[-.214-.044*rear,.125,1.654+travel*rear]];
 p.blade=slerp(p.blade,[.254,.583,-.94],sm(2.53,8.91,x));
 // Pull the hand and weapon into a balanced resting guard without shifting the feet.
 const guard=sm(3.01,9.8,x);
 p.h=mv(p.h,add(p.root,[.406,.49,-.41]),guard);
 p.off=mv(p.off,add(p.root,[-.496,.253,-.323]),guard);
 p.blade=slerp(p.blade,[-.296,.761,-.577],guard);
 return p
}
