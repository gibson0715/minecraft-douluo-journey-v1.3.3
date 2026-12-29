const DATA={acts:require('./acts.json'),rig:[]};const floats=x=>new Float32Array(Uint8Array.from(atob(x),a=>a.charCodeAt(0)).buffer);
const mesh=DATA.rig.map(([n,i,p,x,y,z,b])=>({n,i,p,x,y,z,v:floats(b)}));
const sub=(a,b)=>a.map((x,i)=>x-b[i]),len=v=>Math.hypot(...v),norm=v=>v.map(x=>x/len(v)),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const I=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
const modify=(m,x=0,y=0,z=0,w=1,h=1,d=1)=>{let a=m.slice();for(let k=0;k<3;k++){a[k+12]+=x*m[k]+y*m[k+4]+z*m[k+8];a[k]*=w;a[k+4]*=h;a[k+8]*=d}return a};

// Local timeline. Only the agreed 5-tick input window, 0.5 block lift and
// 5% per victim are gameplay values. Stage speeds and marks are study values.
const actions=DATA.acts.map(a=>a.map(floats));
const clamp=(x,l=0,h=1)=>Math.max(l,Math.min(h,x));
const sm=(a,b,t)=>{if(!Number.isFinite(a))return 0;const v=clamp((t-a)/(b-a));return v*v*(3-2*v)};
const bell=(t,a,b,c)=>sm(a,b,t)*(1-sm(b,c,t));
const mix=(x,y,f)=>x+(y-x)*f;
const mv=(a,b,f)=>a.map((v,j)=>mix(v,b[j],f));
const add=(a,b)=>a.map((v,j)=>v+b[j]), scale=(v,k)=>v.map(h=>h*k);
const Z=2.04,H1=4,H2=13,END=34,NATURAL=22.5;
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
const START={part:'left',result:'crit',input:'pre',stage:'auto',field:'pair',avoid:'no',force:'auto',profile:'equal',blood:true};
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
 return {c,s,abd,step,hit2,lift,press,do3,quick,start,third,hit3,drop,side,mode,floor,z,turn,aim,a,b,q,origin,end,numbers,crowd,pair,landing}
}
function score(t,S){
 const v=[0,0,0];
 if(t>=S.third&&S.hit3)v[0]=S.numbers[0];
 if(S.pair&&t>=S.pair.t){v[0]+=S.numbers[1]*.05;v[S.pair.id]=S.numbers[S.pair.id+1]*.05}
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
 return {p,pitch,yaw,roll,kick:j,fold:g,air:p[1],side:!!s,hop:step?bell(t,4,6.3,8.5):0,step2:hit3?bell(t,third,third+1.74,third+3.6):0}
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


const strict=require('node:assert/strict');
const testSets={cases:0,airCount:0,fastCount:0,collisionCount:0,tests:[]};
let maxTip=0,minTip=10;
const pairs=[['equal',100,10,10],['mixed',500,50,15],['swap',100,15,50]];
const roles=['left','right','chest','belly'];
for(const part of roles)for(const result of ['normal','crit','break','both'])for(const input of ['pre','tap','edge','late','both','none'])for (const avoid of ['no','two','three'])for(const field of ['pair','chain','miss','solo'])for(const [profile,atk,a,b] of pairs){
 let q=scene({part,result,input,avoid,field,profile});
 let air=result!=='normal'&&avoid!=='two',fast=air&&!['none','late'].includes(input),hit=input!=='none'&&avoid==='no',extra=fast&&hit&&['pair','chain'].includes(field);
 strict.equal(q.lift,air);
 strict.equal(q.quick,fast);
 strict.equal(q.hit3,hit);
 strict.equal(q.drop,hit&&fast);
 strict.equal(q.pair?.id||0,extra?1:0);
 strict.deepEqual(score(34,q),[hit?atk+(extra?a:0):0,extra?b:0,0]);
 if(q.lift){strict.equal(body(17.75,q).air,.5);strict.ok(body(22.5,q).air===0)}
 else strict.equal(body(17.75,q).air,0);
 if(extra){
  strict.ok(q.third<q.pair.t&&q.pair.t<q.floor);
  strict.deepEqual(score(q.third,q),[atk,0,0]);
  strict.deepEqual(score(q.pair.t-.0001,q),[atk,0,0]);
  strict.deepEqual(score(q.pair.t,q),[atk+a,b,0]);
  strict.deepEqual(body(q.floor,q).p,q.landing);
  strict.equal(firstPair(q.origin,q.end,[...q.crowd].reverse()).id,1)
 }
 strict.equal(contacts(34,q).length,1+(avoid==='two'?0:1)+(hit?1:0));
 for(const h of [0,4,5.7,13,16.75,20,21.5,22.25,24,34]){const r=body(h,q);strict.ok([r.pitch,r.roll,r.yaw,...r.p].every(Number.isFinite))}
 testSets.cases++;testSets.airCount+=+air;testSets.fastCount+=+fast;testSets.collisionCount+=+extra;
}
for(const part of roles)for(const force of ['left','right','auto'])for(const result of ['normal','crit'])for(const stage of ['side','front','auto'])for(const input of ['tap','pre','edge','none','late']){
 const q=scene({part,force,result,stage,input});
 for(const [t,p] of contacts(34,q)){
  const arm=actor(t,q),D=sub(p,arm.g),L=len(D);maxTip=Math.max(maxTip,L);minTip=Math.min(minTip,L);
  strict.ok(L<=1.57&&L>=.295);strict.ok(dot(norm(D),arm.axis)>.9999)
 }
 for(let m=0;m<=136;m++){
   let pose=actor(m*.25,q);
   strict.ok(pose.dat.every(Number.isFinite))
 }
}
strict.equal(body(5.65,scene({part:'left'})).yaw,-body(5.65,scene({part:'right'})).yaw);
strict.ok(body(5.65,scene({part:'belly'})).pitch<0&&body(5.65,scene({part:'chest'})).pitch>0);
strict.ok(body(9.5,scene({part:'chest'})).p[2]>Z&&body(9.5,scene({part:'left'})).p[2]===Z);
strict.equal(scene({stage:'side',result:'normal'}).mode,'cross');
strict.equal(scene({stage:'front',result:'normal'}).mode,'slope');
let trial=scene({field:'chain'});
strict.equal(firstPair(trial.origin,trial.end,[trial.crowd[0]]).id,2);
strict.equal(firstPair(trial.origin,trial.end,[trial.crowd[1]]).id,1);
strict.equal(firstPair(trial.origin,trial.end,[...trial.crowd].reverse()).id,1);
const res=[1,2].map(id=>({id,p:[0,0,2.92],r:.31}));
strict.equal(firstPair(trial.origin,trial.end,res.reverse()).id,1);
testSets.bladeRange=[minTip,maxTip];testSets.poseSamples=360*137;testSets.tests=['R214 sides and tilt','R216 one lift even on crit + break','R218-220 pre input / 5 / 6 / no / repeated','R221 ground posture override','R222 real cylinder contact vs nearby','R224 earliest by contact time, reverse listing and ties','R225 three example sets','finite joint matrices, target within blade span'];
require('fs').writeFileSync(require('path').join(__dirname,'checked.json'),JSON.stringify(testSets,null,2));console.log(testSets)
