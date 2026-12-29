
// Local timeline. Only the agreed 5-tick input window, 0.5 block lift and
// 5% per victim are gameplay values. Stage speeds and marks are study values.
const actions=DATA.acts.map(a=>a.map(floats));
const clamp=(x,l=0,h=1)=>Math.max(l,Math.min(h,x));
const sm=(a,b,t)=>{if(!Number.isFinite(a))return 0;const v=clamp((t-a)/(b-a));return v*v*(3-2*v)};
const bell=(t,a,b,c)=>sm(a,b,t)*(1-sm(b,c,t));
const mix=(x,y,f)=>x+(y-x)*f;
const mv=(a,b,f)=>a.map((v,j)=>mix(v,b[j],f));
const add=(a,b)=>a.map((v,j)=>v+b[j]), scale=(v,k)=>v.map(h=>h*k);
const Z=2.04,H1=4,H2=13,END=172,NATURAL=22.5;
function rot(m,axis,r){
 const a=m.slice(),p=(axis+1)%3*4,q=(axis+2)%3*4,c=Math.cos(r),s=Math.sin(r);
 for(let j=0;j<3;j++){a[p+j]=m[p+j]*c+m[q+j]*s;a[q+j]=-m[p+j]*s+m[q+j]*c}return a
}
const poseAt=(p,x=0,y=0,z=0)=>rot(rot(rot(modify(I,...p),1,y),0,x),2,z);
const pos=m=>[m[12],m[13],m[14]],axis=(m,j)=>[m[j*4],m[j*4+1],m[j*4+2]];
const dot=(a,b)=>a.reduce((v,e,j)=>v+e*b[j],0);
function withDir(m,v){
 let z=norm(v),x=cross(axis(m,1),z);
 if(len(x)<.05)x=cross([1,0,0],z);
 x=norm(x);let y=cross(z,x);
 let n=m.slice();n.set(x,0);n.set(y,4);n.set(z,8);return n
}
function sample(id,tm){
 const rows=actions[id],j=clamp(tm*4,0,rows.length-1),k=Math.floor(j),f=j-k,r=rows[k],s=rows[Math.min(k+1,rows.length-1)];
 return r.map((v,i)=>mix(v,s[i],f))
}
const START={age:'100000',dropRing:true,grade:'auto',edges:'6',part:'left',result:'crit',input:'pre',stage:'auto',field:'pair',avoid:'no',force:'auto',profile:'equal',blood:true,finish:'live',final:'normal',strength:'full',split:true};
const buttons={pre:11.75,tap:15,edge:18,late:19,none:null,both:11.75};
function firstPair(from,to,candidates){
 // Swept vertical cylinders. The target's feet must be inside the other
 // body's vertical interval. Only the earliest pair can consume the event.
 let found=null;
 const v=sub(to,from),A=v[0]**2+v[2]**2;
 if(!A)return null;
 for(const o of candidates){
  const d=sub(from,o.p),B=2*(v[0]*d[0]+v[2]*d[2]),C=d[0]**2+d[2]**2-(o.r+.31)**2;
  const delta=B*B-4*A*C;
  if(delta<0||C<=0)continue;
  const f=(-B-Math.sqrt(delta))/(2*A);
  if(f<0||f>1)continue;
  const p=mv(from,to,f);if(p[1]>o.p[1]+1.91||p[1]+1.91<o.p[1])continue;
  if(!found||f<found.f-1e-8||(Math.abs(f-found.f)<1e-8&&o.id<found.id))found={id:o.id,f,p};
 }
 return found
}
function airH(t){
 const u=clamp((t-H2)/(NATURAL-H2));return 2*u*(1-u)
}
function scene(options={}){
 const c={...START,...options},s=c.part==='left'?-1:c.part==='right'?1:0,
 abd=c.part==='belly',step=c.part==='chest'?.36:0,
 hit2=c.avoid!=='two',lift=hit2&&['crit','break','both'].includes(c.result),press=buttons[c.input],
 do3=press!==null,quick=lift&&do3&&press<=H2+5,
 start=do3?Math.max(18,press):Infinity,third=start+(quick?3.5:5),
 hit3=do3&&c.avoid==='no',drop=quick&&hit3,
 side=c.stage==='side'||(c.stage==='auto'&&!!s&&hit2&&!lift),
 mode=!do3?'none':quick?'drop':side?'cross':'slope',
 floor=drop?third+.75:lift?NATURAL:null,
 z=Z+step,turn=s||-1,aim=c.force==='auto'?turn:c.force==='left'?-1:1,
 a=[s*.324,abd?.965:s?1.37:1.245,Z-.166],
 b=[aim*(abd?.065:s?.153:.11),abd?.974:1.18,z-(abd?.24:.173)],
 q=[-.07,quick?1.15+airH(third):side?1.14:1.206,z-.162],
 origin=[0,drop?airH(third):0,z],end=[.145,0,z+.665],
 numbers=c.profile==='equal'?[100,200,200,200]:c.profile==='swap'?[100,300,1000,250]:[500,1000,300,250],
 crowd=c.field==='solo'?[]:[
 {id:2,p:c.field==='chain'?[-.26,0,z+1.09]:[-.48,0,z+1.18],r:.31},
 {id:1,p:[c.field!=='miss'?.37:1.20,0,z+.944],r:.31}],
 pair=drop?firstPair(origin,end,crowd):null;
 if(pair) {pair.t=third+.75*pair.f;pair.at=mv(origin,end,pair.f)}
 const landing=pair?add(pair.at,[-.22,-pair.at[1],.05]):end;
 const qAll={c,s,abd,step,hit2,lift,press,do3,quick,start,third,hit3,drop,side,mode,floor,z,turn,aim,a,b,q,origin,end,numbers,crowd,pair,landing};qAll.v=strikeState(qAll);return qAll
}
function score(t,S){
 const v=[0,0,0];
 if(t>=S.third&&S.hit3)v[0]=S.numbers[0];
 if(S.pair&&t>=S.pair.t){if(!(S.v.fatal&&S.v.lethal<=S.pair.t))v[0]+=S.numbers[1]*.05;v[S.pair.id]=S.numbers[S.pair.id+1]*.05}
 return v;
}
function body(t,S){
 const {s,turn,abd,step,hit2,lift,third,hit3,drop,mode,floor,side,origin,end,pair,landing}=S;
 const i=sm(4,5.3,t)*(1-.47*sm(5.3,9,t))*(1-sm(11.7,14,t));
 const j=hit2?sm(13,14.42,t)*(1-sm(15.35,20.5,t)):0;
 const g=hit3?sm(third,third+1.36,t)*(1-sm(third+2,third+7,t)):0;
 const slip=hit3?sm(third,third+3.45,t):0;
 const crosscut=mode==='cross',pose=side&&!lift?sm(15.3,18,t)*(1-sm(third,third+2.6,t)):0;
 let p=[0,lift?airH(t):0,Z+step*sm(4,8.5,t)];
 if(drop&&t>=third){
  const f=clamp((t-third)/.75);
  p=mv(origin,end,f);
  if(pair&&f>=pair.f)p=mv(pair.at,landing,clamp((f-pair.f)/(1-pair.f)));
  const post=sm(floor,floor+3.6,t);p=add(p,[pair?-.375*post:.10*post,0,.11*post]);
 }else if(!drop&&hit3&&t>=third){p[0]+=(crosscut?.4:.045)*slip;p[2]+=(crosscut?.155:.455)*slip}
 if(S.c.avoid==='two')p[0]+=1.24*sm(11.9,13,t);
 if(S.c.avoid==='three'&&S.do3)p[0]-=1.36*sm(S.start+1.95,third,t);
 const pitch=i*(abd?-.629:s?.048:.46)+j*(lift?.363:.206)+(crosscut?.095:drop?-.838:-.515)*g;
 const yaw=-s*i*.96-turn*(j*.51+pose*1.07)+(crosscut?-1.02:drop?.21:-.168)*g;
 const roll=-s*i*.164+S.aim*j*.42+(crosscut?-.355:drop&&pair?.46:-.11)*g;
 // Freeze the local contact, brace briefly, and discharge from the same pose.
 const pulse=S.v?.source==='shock'?bell(t,S.v.lethal-1.04,S.v.burst-.27,S.v.burst+1.42):0;
 return {p,pitch:pitch+.315*pulse,yaw:yaw+.084*pulse,roll:roll-.075*pulse,kick:j+.413*pulse,fold:g+.19*pulse,air:p[1],side:!!s,hop:step?bell(t,4,6.3,8.5):0,step2:hit3?bell(t,third,third+1.74,third+3.6):0}
}
function observer(t,S,o){
 const a=S.pair&&S.pair.id===o.id?t-S.pair.t:-1;
 const f=sm(0,3.24,a),h=bell(a,0,1.58,6.35),p=add(o.p,[.50*f,0,.30*f]);
 return {p,pitch:.325*h,yaw:.35*h,roll:-.535*h,kick:0,fold:h,air:0,hop:0,step2:bell(a,0,1.65,3.24)}
}

function align(m,v){
 let z=norm(v),a=norm(axis(m,2)),w=cross(a,z),cs=dot(z,a);
 if(cs<-.96)return withDir(m,v);
 const k=1/(1+cs),n=m.slice();
 for(let j=0;j<3;j++){const u=axis(m,j),cr=cross(w,u);n.set(norm(add(add(u,cr),scale(cross(w,cr),k))),j*4)}
 return n;
}
function actor(t,S){
 const at=t<9?0:t<S.start?1:2,down=at===2&&S.mode!=='cross',quick=S.quick;
 let ph=at===0?t:at===1?t-9:t-S.start;
 if(at===2){
  const m=quick?3.5:5;
  ph=ph<2?ph:ph<m?2+(ph-2)*3/(m-2):5+(ph-m);
  if(S.hit3&&t>=S.third){let r=t-S.third;ph=5+r-.47*bell(r,0,.84,3.38)}
 }
 const dat=sample(at,ph),bone=j=>dat.subarray(16*j,16*(j+1));
 // Keep the wrist out of the neutral idle pose between successive attacks.
 function flow(begin,end,ia,ta,ib,tb){
   if(t<=begin||t>=end)return;
   const alpha=sm(begin,end,t),gain=bell(t,begin,(begin+end)*.5,end)*.88;
   const aa=sample(ia,ta),bb=sample(ib,tb);
   for(const j of [1,2,3,4,5,6,7,8,15]){
    const n=bone(j);
    for(let l=0;l<15;l++)n[l]=mix(n[l],mix(aa[16*j+l],bb[16*j+l],alpha),gain);
    const f=norm(axis(n,2)),x=norm(cross(axis(n,1),f)),y=cross(f,x);
    n.set(x,0);n.set(y,4);n.set(f,8);
   }
 }
 flow(6,11.5,0,6,1,2.5);
 if(S.do3&&S.start===18&&t>=S.press)flow(Math.max(15.2,S.press),20.38,1,6.2,2,2.38);
 // The feet step under the moving pelvis. Keep the grip joint and blade socket together.
 const advance=sm(6.15,12.65,t),follow=S.step*sm(8.2,12.8,t),
 root=-.566+.655*advance+follow;
 for(let j=0;j<17;j++){bone(j)[14]+=root}
 const feet=bell(t,6.2,8.8,10.56),heel=bell(t,9.15,10.78,12.84);
 for(const [j,q] of [[9,feet],[12,heel]]){
  for(let u=1;u<=2;u++){bone(j+u)[13]+=q*.056*u;bone(j+u)[14]+=q*.05*u}
 }
 // Body contribution of the selected line. Turn the chest and arms as one unit.
 const touch=at===0?S.a:at===1?S.b:S.q;
 const time=at===0?4:at===1?13:S.third,dt=t-time;
 const w=at===0?bell(t,1.7,3.93,6.44):at===1?bell(t,10.2,12.96,14.65):bell(ph,2.1,4.96,7.35);
 const tilt=at===0?(S.abd?.196:.034)*w:at===1?(S.abd?.235:.103)*w:down?.034*w:-.095*bell(ph,1.74,3.41,5.3);
 const yaw=(at===0?S.s*.193:at===1?S.aim*.117:down?-.071:-.161)*w;
 const pivot=pos(bone(1));
 function tw(v){const a=v[0]*Math.cos(yaw)+v[2]*Math.sin(yaw),b=-v[0]*Math.sin(yaw)+v[2]*Math.cos(yaw);
  return [a,v[1]*Math.cos(tilt)-b*Math.sin(tilt),v[1]*Math.sin(tilt)+b*Math.cos(tilt)]}
 for(const j of [1,2,3,4,5,6,7,8,15]){
  const m=bone(j);m.set(add(pivot,tw(sub(pos(m),pivot))),12);
  for(let q=0;q<3;q++)m.set(tw(axis(m,q)),q*4)
 }
 if(at===2){
   const liftArm=down?-.935*bell(ph,1.3,4.68,6.28):.232*bell(ph,.98,3.24,5.7);
   const center=pos(bone(3));
   const lift=([x,y,z])=>[x,y*Math.cos(liftArm)-z*Math.sin(liftArm),z*Math.cos(liftArm)+y*Math.sin(liftArm)];
   for(const j of [3,4,5,15]){
    const b=bone(j);b.set(add(center,lift(sub(pos(b),center))),12);
    for(let k=0;k<3;k++)b.set(lift(axis(b,k)),k*4)
   }
 }
 const mm=bone(15),g=pos(mm);
 let tp=touch;
 if(at===1)tp=add(touch,[-.295*dt,.62*dt,0]);
 if(at===2){
  const u=ph-5;
  tp=add(touch,[u*(down?.506:.97),down?-.64*u:.045*u,0])
 }
 const n=align(mm,mv(axis(mm,2),norm(sub(tp,g)),w));
 mm.set(n);
 return {dat,at,ph,g,tip:add(g,scale(axis(mm,2),1.57)),axis:axis(mm,2)}
}
function contacts(t,S){
 return [[4,S.a,'平刺',true],[13,S.b,'返撩',S.hit2],[S.third,S.q,'截月',S.hit3]].filter(a=>a[3]&&a[0]<=t)
}
function explain(t,S){
 const where={left:'左肩扭开',right:'右肩扭开',belly:'腹部弓起',chest:'胸口承力退步'}[S.c.part];
 if(t<4)return ['平刺','前脚支撑，剑尖先行'];
 if(t<9)return ['平刺命中',where];
 if(t<13)return ['返撩',S.c.force!=='auto'?'手动改向，出刃后固定':S.abd?'降低剑尖，从下方送起':S.step?'短步追近，接住退步':'贴着扭开的肋下撩起'];
 if(!S.hit2&&t<S.start)return ['返撩落空','对手已闪离，剑路保持原方向'];
 if(t<(S.do3?S.start:35))return [S.lift?'返撩挑空':'返撩命中',!S.do3?(t<NATURAL?'未接第三剑':'收势，脚下不留裂痕'):S.lift?'离地约半格，等待截月':'半边肩胸抬起，脚下仍然站稳'];
 if(t<S.third)return [S.quick?'截月 · 加速下劈':S.side?'截月 · 顺势横斩':'截月 · 斜劈压退',S.quick?'举剑节奏不变，只缩短下劈':S.lift?'晚按，按正常速度出剑':S.side?'侧身露肋，腰髋带剑横切':'正面站稳，沉肩向下切入'];
 if(!S.hit3)return ['截月落空','没有压落、碰撞或裂痕'];
 if(!S.drop)return [S.side?'横斩收势':'斜劈收势',S.side?'顺剑势侧跌，只有一剑伤害':'向后承力，只有一剑伤害'];
 if(t<S.floor)return [S.pair&&t>=S.pair.t?'身体相撞':'截月命中','剑刃已经砍实，脚下尚未触地'];
 if(!S.pair)return ['压落触地','未发生身体接触，只有短裂痕'];
 return ['压落触地','甲和乙撞开，丙不受影响']
}

// R226–234. The flight path is local to the study. The held blade, hip,
// shoulders and feet get different curves. Only the actor turns, not the view.
function strikeState(q) {
 const c=q.c,rupture=q.lift&&['break','both'].includes(c.result);
 const take=q.quick?rupture?q.press<=15.5?'front':'side':'hop':'ground';
 const volley=c.finish==='volley';
 const direct=['cut','charged','volley'].includes(c.finish);
 const fatal=c.finish!=='live'&&q.hit3, source=fatal?c.finish:'live';
 const {hits,all}=makePasses(q,volley);
 const lethal=fatal?(direct?hits[hits.length-1].time:c.finish==="hammer"?q.third:q.third+5.35):Infinity;
 const floorStart=fatal&&(direct||c.finish==="hammer")&&q.drop?Math.max(lethal,q.floor):lethal;
 const strong=c.final!=='normal';
 const burst=fatal?floorStart+(source==='shock'?1.667:volley?.52:strong?(c.final==='crit'?.465:.966):0):Infinity;
 return {rupture,take,direct,fatal,source,lethal,floorStart,strong,burst,volley,hits,all};
}
let debugParts=0;const normalActor=actor;
function spinAt(t,q){
 const {take,rupture}=q.v;
 const chosen=take!=='ground'&&t>=q.press;
 const lead=rupture?bell(t,13,14.32,16.75):0;
 if(!chosen)return {height:0,advance:0,roll:0,pitch:0,yaw:0,fold:0,press:lead,feet:0};
 const front=take==='front',side=take==='side';
 const t0=Math.max(q.press,front?14.37:side?15.5:15.35);
 const pk=q.third,air=clamp((t-t0)/(pk+1.35-t0)),par=4*air*(1-air);
 const h=(front?1.22:side?1.05:.785)*par;
 const u=sm(t0,pk-.06,t);
 const advance=(front?.68:side?.532:.502)*sm(t0,pk+1.28,t)-.12*sm(pk+3,pk+8.5,t);
 const landing=bell(t,pk+.14,pk+1.95,pk+5.12);
 const roll=side?-Math.PI*sm(t0,pk,t)-Math.PI*sm(pk,pk+2.33,t):front?-.096*Math.sin(u*Math.PI*2):.19*par;
 const pitch=(front?Math.PI*2*u:side?.08*Math.sin(u*Math.PI):-Math.sin(u*Math.PI)*.216)+.21*landing;
 const yaw=side?-.38*Math.sin(u*Math.PI):.16*Math.sin(u*Math.PI)*Math.sin(t*.37);
 return {height:h,advance,roll,pitch,yaw,fold:Math.sin(Math.PI*u),press:lead,feet:landing}
}
function aero(t,q){
 let rig=normalActor(t,q),d=rig.dat;
 const f=spinAt(t,q),basis=poseAt([0,0,0],f.pitch,f.yaw,f.roll);
 const joint=i=>d.subarray(i*16,i*16+16);
 function turn(v){return v.map((_,i)=>basis[i]*v[0]+basis[i+4]*v[1]+basis[i+8]*v[2])}
 function rotateChain(ids,anchor,axis,r){
   const A=pos(joint(anchor)),mx=rot(I,axis,r);
   function tr(v){return v.map((_,k)=>mx[k]*v[0]+mx[k+4]*v[1]+mx[k+8]*v[2])}
   for(const j of ids){
    const M=joint(j);M.set(add(A,tr(sub(pos(M),A))),12);
    for(let k=0;k<3;k++)M.set(tr(windowAxis(M,k)),k*4)
   }
 }
 const windowAxis=axis;
 const fold=f.fold,drive=fold*.79+f.feet*.334+f.press*.196,stretch=bell(t,18.45,20.22,21.75);
 if(f.height===0&&f.advance===0&&!f.press)return rig;
 const rest=joint(0),anchor=add(pos(rest),[0,.26,.037]);
 // Legs coil to the trunk asymmetrically, then release at staggered times.
 for(const j of [9,12]){
   const fwd=j===9;
   rotateChain([j,j+1,j+2],j,0,(fwd?-1.13:.435)*drive);
   rotateChain([j+1,j+2],j+1,0,(fwd?1.28:.92)*drive);
   rotateChain([j+2],j+2,0,-.62*drive);
   rotateChain([j,j+1,j+2],j,2,(fwd?-1:1)*(.091*f.press+.17*drive));
 }
 rotateChain([6,7,8],6,0,-.4*drive);
 rotateChain([6,7,8],6,2,-.78*drive);
 rotateChain([7,8],7,0,.58*drive);
 rotateChain([3,4,5,15],3,0,-.65*fold-.095*stretch);
 rotateChain([3,4,5,15],3,2,-.38*fold);
 rotateChain([4,5,15],4,0,-.54*fold);
 const root=add(anchor,[q.v.take==='side'?-.193*fold:0,f.height-.082*f.press-.075*f.feet,f.advance]);
 for(let j=0;j<17;j++){
   const M=joint(j);
   M.set(add(root,turn(sub(pos(M),anchor))),12);
   for(let k=0;k<3;k++)M.set(turn(axis(M,k)),k*4)
 }
 // Floor clearance at the helmet, hands and boots, including the inverted pose.
 let low=0;
 for(const [id,y,r]of [[2,.27,.363],[11,-.052,.067],[14,-.052,.067],[4,-.08,.109],[7,-.08,.107],[5,-.035,.109],[8,-.035,.109]]){
   const m=joint(id);low=Math.min(low,m[13]+m[5]*y-r)
 }
 if(low<0)for(let j=0;j<17;j++)joint(j)[13]-=low;
 const blade=joint(15),grip=pos(blade),raw=axis(blade,2),s=q.do3?t-q.third:-100;
 const rootFront=q.v.take==='front',side=q.v.take==='side';
 let target=add(q.q,[s*(side?-.32:.41),-.525*s,0]);
 let aim=norm(sub(target,grip));
 const a=sm(-1.91,-.01,s)*(1-sm(.07,1.78,s));
 const guard=norm([-.775+.13*fold,.53,.385]);
 let axisNow=norm(mv(raw,guard,Math.min(.98,fold*1.33)*(1-sm(-1.63,-.19,s))));
 axisNow=norm(mv(axisNow,aim,a));
 const ymin=clamp((.048-grip[1])/1.57,-.975,.98);
 if(axisNow[1]<ymin){let horiz=norm([axisNow[0],0,axisNow[2]]);axisNow=scale(horiz,Math.sqrt(Math.max(0,1-ymin*ymin)));axisNow[1]=ymin}
 const arm=align(blade,axisNow);blade.set(arm);
 return {dat:d,at:rig.at,ph:rig.ph,g:grip,tip:add(grip,scale(axisNow,1.57)),axis:axisNow}
}
// Select up to two different visible marks per strike. One near the viewer,
// then the smallest angular separation from the reticle among the rest.
function nearestTwo(rows){
 const a=rows.filter(v=>v.visible);
 a.sort((i,j)=>i.dist-j.dist||i.id-j.id);
 if(!a.length)return [];
 const nearest=a.shift();a.sort((i,j)=>i.angle-j.angle||i.id-j.id);
 return[nearest.id,...a.slice(0,1).map(v=>v.id)]
}
function deathClock(t,Q){
 const v=Q.v,fatal=v.fatal&&t>=v.lethal;
 return {marked:fatal,ready:fatal&&t>=v.floorStart,breakNow:fatal&&t>=v.burst,
  active:fatal&&t<=v.burst+37,
  details:Q.c.split,source:v.source,age:t-v.burst,
  type:!fatal?'alive':t<v.floorStart?'carried':t<v.burst?'compress':(!Q.c.split?'fade':!v.direct?'element':v.strong?'burst':'slice')}
}
function contactPhase(t,q){
 const base=explain(t,q),v=q.v,F=deathClock(t,q);
 if(F.breakNow&&F.age>4.1){
    if(F.age>26.3)return ['收势','临时效果退去，不重复结算'];
    if(F.age>18.6)return ['飞灰飘离','灰屑接住最后的动势，逐渐沉静'];
    if(!q.c.split)return ['完整消散','角色保持整身，边缘仍有细灰飘离'];
    if(v.source==='shock')return ['焦灰剥落','从焦黑外缘脱落，余电流入脚下'];
    if(v.source==='hammer')return ['触地回弹','按落点弹跳扬尘，从着地面风化'];
    if(v.direct)return [v.hits.length>1?'交错刃光':'切口细光','光线贴着切面推进，细灰沿边缘离去'];
    return ['残痕消散','保留元素颜色，逐渐风化']
 }
 if(q.c.finish==='hammer'&&t>=q.third-5)return q.hit3?t<q.third?['重锤蓄势','锤面沿落点下压']:['钝器重击','沿受力方向沉下，碎片分开']:['挥空','不产生地尘或死亡效果'];
 if(v.volley&&t>=q.third&&t<v.lethal&&q.hit3)return ['连续命中','该目标已中 '+v.hits.filter(h=>h.time<=t).length+' 道，沿实际剑路留线'];
 if(v.source==='shock'&&t>=q.third&&t<v.burst){
   return t<v.lethal?['雷流导入','沿接触点收至胸前，电流先细后亮']:['蓄电绷紧','已确认雷伤致命，短暂绷紧后放电']
 }
 if(F.marked){
  let source={volley:'剑芒交错',shock:'雷爆收尾',burn:'灼烧收尾',toxin:'中毒收尾',frost:'冰裂收尾',charged:'附雷切开',cut:'斩击收尾'}[v.source];
  if(F.type==='carried')return['空中致命',t>=q.pair?.t?'甲已退场，乙承受自身生命的 5%':'先留切线，触地再分离'];
  if(F.type==='compress')return['短促蓄压',v.direct?'接触地面，切线亮起':'元素向命中点收紧'];
  if(v.source==='shock'&&F.age<11.5)return F.age<2.1?['内爆回击','主干沿入射通道反冲，近处甲面与石板受光']:F.age<5?['电弧外放','余电顺着受力方向散开，焦黑逐渐显露']:['余电接地','残流沿地面衰退，焦痕暂留'];
  if(v.volley&&F.age<10)return ['剑芒收势','同批剑芒 · 实中 '+v.hits.length+' 道'+(!q.c.split?'，关闭碎裂':v.hits.length===1?'，保留单刀轮廓':'，沿实际刃路分离')];
  if(F.age>10)return ['收势','碎块仅作表现，不会再次造成伤害'];
  return [source,!q.c.split?'碎裂关闭，受力与元素保留':!v.direct?'后续独立伤害致命，改用本次元素':v.strong?'保留两大轮廓，只在主切口剥落小片':'普通致命，沿斜线分成两段']
 }
 if(t>=q.third&&q.hit3&&v.fatal&&!v.direct)return ['斜劈已中','目标尚存活，等待独立元素伤害'];
 if(!q.quick||t<13||t>=q.third)return base;
 if(t<q.press)return ['返撩挑空','还未接第三剑，身体不提前翻转'];
 const m=v.take==='front'?'破韧 · 前翻劈':v.take==='side'?'压线 · 侧翻劈':'暴击 · 跳劈';
 return [m,t<q.third-1.4?'蹬地，收膝带肩，视线保持水平':'剑锋下压，沿已选定的方向落下']
}
