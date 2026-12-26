// ACT-03 · Offline local-space particle choreography. Y is up, +Z is the cast direction.
// No browser, canvas, game API or network. Rendering and damage are independent.
'use strict';
const Rig=(()=>{
const PI=Math.PI, tau=PI*2, D=PI/180, {sin,cos,sqrt,max,min,abs}=Math;
const add=(a,b)=>a.map((v,i)=>v+b[i]), sub=(a,b)=>a.map((v,i)=>v-b[i]), mul=(a,k)=>a.map(v=>v*k),
dot=(a,b)=>a.reduce((x,v,i)=>x+v*b[i],0),cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u],
len=a=>Math.hypot(...a),unit=a=>mul(a,1/max(.0000001,len(a))),lerp=(a,b,f)=>a+(b-a)*f,
mix=(a,b,f)=>a.map((v,i)=>lerp(v,b[i],f)),bound=(v,l=0,h=1)=>max(l,min(v,h)),ease=x=>(x=bound(x),x*x*(3-2*x)),
phase=(t,a,b)=>ease((t-a)/max(.001,b-a)),ID=[0,0,0,1],Y=[0,1,0],X=[1,0,0],Z=[0,0,1];
function qm([a,b,c,d],[e,f,g,h]){return [d*e+a*h+b*g-c*f,d*f-a*g+b*h+c*e,d*g+a*f-b*e+c*h,d*h-a*e-b*f-c*g]}
function qr(q,v){let a=cross(q,v);return add(v,mul(add(mul(a,q[3]),cross(q,a)),2))}
const rot=(v,a)=>[...mul(v,sin(a/2)),cos(a/2)];
function euler(x=0,y=0,z=0){return qm(qm(rot(Y,y*D),rot(X,x*D)),rot(Z,z*D))}
function align(v){let t=unit(v);if(t[1]<-.999999)return [1,0,0,0];return unit([t[2],0,-t[0],1+t[1]])}
function chain(a,b,pole,l,r){
 const v=sub(b,a),d=bound(len(v),abs(l-r)+.015,(l+r)*.999),n=unit(v),m=(d*d+l*l-r*r)/(2*d);
 let u=sub(pole,mul(n,dot(pole,n)));if(len(u)<.001)u=cross(n,X);
 const mid=add(add(a,mul(n,m)),mul(unit(u),sqrt(max(0,l*l-m*m))));
 return [a,mid,add(a,mul(n,d))]
}
const poses={};for(const line of "扛锤 87 6 -31 -6 24 -33 -4 28 -10 -12 46 44 -161\n拖锤 70 32 -48 -12 33 -37 -38 -13 -6 -37 14 -30 -138\n举锤 84 -11 -10 0 19 -19 55 8 1 50 22 62 -155\n砸地 57 40 12 5 33 -15 -33 48 2 -30 38 -42 5\n挥锤 75 18 48 13 32 -34 1 56 -2 1 43 7 55\n倒提 75 20 -15 -8 24 -43 -29 21 -16 -14 14 -64 -30\n挡架 81 4 -16 -3 26 -34 7 36 22 3 40 5 86\n旋身 73 15 73 18 26 -60 9 29 58 -6 -17 9 112\n扎根 71 4 0 0 10 -43 -32 14 46 -32 13 -36 -28\n拔剑 77 10 -36 -9 29 14 -39 17 25 -24 24 -14 148\n横剑 84 4 -28 -5 21 -39 14 33 -5 13 42 4 97\n指剑 84 5 12 -2 27 -26 -4 44 14 -20 24 -7 -5\n刺出 71 25 38 8 37 -22 11 69 53 -17 -27 0 0\n横斩 73 14 -37 -7 35 -58 -7 37 56 -14 15 -3 -57\n上挑 83 -12 29 -12 27 -16 48 46 38 -29 -18 51 6\n下斩 63 32 20 11 37 -24 -32 56 50 10 -21 -40 -8\n收剑 87 1 -14 -1 17 -35 -41 22 16 -31 11 -32 29\n双举 88 -13 0 0 14 -28 57 19 27 57 19 89 8\n侧引 74 16 -49 -14 32 -56 -15 -20 21 5 48 -18 -122\n反手 81 8 -27 -9 25 -39 16 32 27 -15 18 -83 -45\n交臂 80 9 0 0 14 8 6 20 -8 2 36 38 79\n护胸 81 12 -15 -3 20 -9 -13 23 7 -6 25 25 66\n低伏 51 47 -22 -10 33 -43 -42 13 28 -28 39 -26 15\n侧退 80 -15 -38 7 -25 -43 -24 23 29 6 42 38 -28\n猛扑 62 38 23 6 37 -26 16 58 32 8 38 4 2\n迈步 78 17 20 -8 33 -23 -5 46 38 -44 -29 15 5\n落定 62 25 -9 -5 36 -45 -34 34 31 2 -34 -23 31\n踏地 73 12 -7 7 -31 -44 -44 1 49 -36 -12 6 -42\n弓步 71 16 16 3 38 -33 -8 36 37 -26 21 18 -6\n握拳 83 1 -15 0 20 -31 -25 18 23 -12 23 3 9\n左爪 70 19 -46 17 -24 -52 -14 -9 14 6 61 37 -9\n右爪 72 24 49 -16 27 -16 3 61 56 -13 -16 20 12\n交爪 72 16 0 1 19 19 1 31 -18 -9 32 17 54\n下抓 69 32 20 -8 33 -16 -28 56 31 20 29 -49 8\n格挡 75 6 -27 3 31 -14 12 24 24 12 38 65 5\n振臂 82 -11 1 0 16 -72 -12 4 72 -12 4 21 -83\n张口 72 27 3 1 33 -50 -27 -28 53 -25 -29 -16 -85\n仰颈 87 -19 5 -2 15 -40 -32 4 43 -32 4 60 10\n含胸 70 26 -12 3 16 -18 -12 17 14 -21 16 27 47\n蹲蓄 45 33 -13 -7 27 -34 -35 -26 38 -34 -23 -17 -109\n张翼 85 -8 3 0 10 -74 19 -17 74 19 -17 31 -78\n叠翼 77 18 -5 -3 20 12 -6 23 -9 -18 27 21 11\n高跃 88 -13 -19 -13 12 -33 48 25 37 38 -4 60 -76\n俯冲 75 59 16 6 27 -28 47 29 36 -45 -21 4 3\n挺身 89 -9 -2 -2 9 -45 -41 -13 44 -38 -9 9 -30\n后仰 77 -32 8 8 -20 -37 0 27 51 7 27 10 -18\n双推 72 21 0 0 32 -18 11 61 19 11 61 5 0\n摁地 44 57 15 6 34 -18 -43 40 57 -12 -21 -85 0\n按掌 81 13 10 2 21 -19 -30 47 24 -15 24 -19 -4\n抬掌 86 -4 11 -4 17 -24 25 40 32 -31 12 44 -14\n合掌 85 2 0 0 11 -6 4 29 6 4 29 89 0\n分掌 84 -6 -4 -3 12 -64 1 33 61 1 33 5 -57\n虚抱 83 6 0 0 18 -28 -15 36 28 -16 36 34 20\n托举 87 -4 -3 0 11 -12 8 37 12 7 37 61 -4\n前指 81 13 30 -4 27 -25 8 56 36 -31 6 1 0\n指天 87 -9 18 -6 12 -28 60 9 21 -12 29 87 5\n挑指 85 -5 19 -8 15 -16 26 50 26 -18 13 29 15\n捏诀 86 3 -11 -3 12 -15 11 22 13 -16 28 69 15\n招手 83 -7 18 5 -16 -23 6 24 45 -31 1 25 46\n牵丝 74 8 -34 8 28 -47 -14 15 9 12 57 53 5\n扬手 85 -8 8 -11 15 -53 42 28 34 -26 -6 52 -26\n甩手 77 17 39 5 25 5 -10 45 59 -19 -24 -24 47\n垂腕 84 8 3 2 14 -28 -38 36 22 -27 23 -45 -8\n托塔 88 2 -16 0 16 -18 -12 26 23 -17 39 23 24\n扶塔 86 4 -7 3 18 -5 6 40 21 -15 38 56 32\n授物 78 17 22 6 25 -7 -12 54 20 -18 43 12 -10\n旋腕 84 1 -24 9 18 -8 9 44 31 -24 14 -3 59\n抛送 82 -7 27 4 18 -31 31 53 36 -24 -15 33 7\n弓腰 69 -28 -32 -9 -24 -23 7 47 32 -6 42 19 9\n提膝 85 4 25 13 11 -37 -16 -14 13 18 29 31 1\n横踢 80 -18 52 24 9 -37 -14 23 55 19 -14 27 -9\n后踢 76 38 -112 -24 15 -46 -11 36 37 -33 29 10 26\n翻身 80 -43 85 -53 -14 -35 27 47 46 -11 48 35 15\n扫腿 48 30 68 -21 18 -44 -34 21 46 18 -21 25 -13\n抓握 77 17 -7 7 26 -14 -1 47 12 0 53 16 8\n侧倾 78 6 -34 -23 22 -39 -27 19 49 -21 -16 -14 27\n定格 86 1 18 1 15 -27 1 49 26 -33 3 7 2\n回望 82 7 -75 -9 -17 -54 -28 -17 39 -7 27 11 85\n垂手 86 3 -4 0 13 -32 -53 6 32 -53 6 -48 -22\n立正 89 0 0 0 5 -29 -51 9 29 -51 9 -24 12\n架剑 76 12 -28 9 31 -43 28 5 12 11 42 38 -155".split(/\n/)){
 let [name,...n]=line.trim().split(/\s+/);if(!name)continue;
 let low=name==='提膝', kick=name==='横踢',back=name==='后踢',sweep=name==='扫腿', flip=name==='翻身',leap=name==='高跃';
 poses[name]=[...n.map(Number),+low,+kick,+back,+sweep,+flip,+leap,+(name==='张翼'),+(name==='张口'||name==='仰颈')];
}
const P=name=>poses[name].slice(), turns={'w3_s4':1,'w8_s4':-1,'w12_s6':1,'w14_s6':-1,'w16_s4':-1},boost={'w1_s8':.26,'w16_s9':.65,'w16_s10':.18,'w3_s6':.24,'w6_s2':.29,'w6_s7':.082,'w9_s4':.14,'w9_s7':.16,'w5_s7':.20};
function poseTrack(w,s){
 const t=s.ticks, seq=t.direct.length?t.direct:[t.active], id=s.id,n=s.beats.length, i=w.wid;
 let idle=P(w.idlePose),p0=P(s.poses[0]),p2=P(s.poses[2]);
 if(i===9)idle=mix(P('低伏'),P('握拳'),.46);
 if(i===15)idle=mix(P('授物'),P('托举'),.5);
 if(i===16)idle=mix(P('弓步'),P('格挡'),.45);
 if(i===5&&s.slot===3){p0[5]=-34;p0[6]=-44;p0[7]=28;p0[11]=-45;p2[11]=34}
 if(i===1&&s.slot===6){p0[11]=12;p0[12]=-89}
 if(i===5&&s.slot===4){p0[6]=32;p0[11]=-86}
 if(i===5&&s.slot===10){p0[11]=88}
 if(i===5&&s.slot===7){p0[11]=70;p0[12]=-126}
 if(i===6&&s.slot===5)p0[11]=74;
 if(id==='w1_s5'){p0=P('倒提');p0[0]=61;p0[1]=27;p0[11]=-35;p0[12]=-96}
 if(id==='w1_s10'){p0[11]=28;p0[12]=-167;p0[1]=-17}
 let early=P(s.motion.early), prepT=max(.45,t.wind*.49);
 if(i===1&&id==='w1_s10'){early[11]=-25;early[12]=-146}
 const path=[[0,idle],[prepT,mix(early,p0,.22)],[t.wind,p0]];
 for(let j=0;j<n;j++){
  const name=s.beats[j],b=P(name), sign=j%2?1:-1, k=n===1?0:(2*j/(n-1)-1);
  if(n>1){
   if(name==='张口'){b[2]+=18*k;b[1]+=sign*4}
   if(name==='张翼'){b[6]+=7*sign;b[9]+=7*sign;b[1]+=2*sign}
   if(['分掌','双推','下抓','甩手','牵丝','挑指','双举'].includes(name)){
    let a=j%2?5:8;b[a+1]+=name==='双推'?-13:10;b[a+2]-=17;
    b[2]+=9*k;b[3]+=sign*4;
    if(name==='下抓'&&i===2&&j%2){b.splice(5,6,-31,20,29,16,-28,56)}
   }
   if(id==='w1_s6'){b[4]*=Math.floor(j/3)%2?-1:1;b[1]+=j*1.15;b[12]+=9*k}
   if(id==='w1_s9'){b[11]=[0,34,82][j];b[12]=[0,-10,6][j]}
   if(id==='w5_s6'){b[1]=14;b[6]=-11;b[11]=-15;b[12]=k*17;b[9]=22-j*5}
   if(id==='w5_s10'){b[12]=j*90;b[2]=[9,44,82,-38][j];b[11]=[8,12,17,10][j]}
   if(id==='w6_s9'){b[2]+=k*23;b[12]=k*35}
   if(id==='w9_s8'||id==='w9_s9'){b[1]+=k*9;b[0]+=sign*5}
   if(id==='w16_s3'||id==='w16_s8')b[3]+=10*sign;
   if(id==='w16_s9'){b[2]+=15*k;b[3]-=13*k}
   if(j&&s.beats[j-1]===name){
    const r=mix(b,p0,id==='w5_s10'?.10:name==='张口'?.36:.29);
    if(id==='w5_s10'){r[12]=b[12]-45;r[11]=49}
    if(name==='张翼'){r[6]=-14;r[9]=-14;r[19]=.19}
    if(id==='w6_s9'){r[6]=24;r[11]=55}
    path.push([(seq[j-1]+seq[j])*.5,r]);
   }else if(j&&id==='w5_s9')path.push([seq[j]-2,P('架剑')]);
   else if(j&&id==='w1_s3')path.push([seq[j]-2,P(j===1?'倒提':'举锤')]);
  }
  if(id==='w5_s4'){b[0]=53;b[1]=23;b[2]=8;b[5]=-18;b[6]=23;b[7]=45;b[11]=-88;b[12]=10}
  if(id==='w1_s5'){b[0]=64;b[1]=19;b[2]=-9;b[4]=21;b[11]=-53;b[12]=-1}
  if(id==='w1_s10'){b[0]=58;b[1]=45;b[2]=1;b[3]=0;b[4]=32;b[5]=-6;b[6]=-12;b[7]=59;b[11]=-28;b[12]=1}
  if(id==='w1_s6'&&!j){b[0]=63;b[1]=23;b[2]=32;b[11]=26;b[12]=-43;b[6]=6;b[9]=-14;b[7]=54;b[10]=41}
  if(id==='w4_s3'){b[5]=-56;b[8]=56;b[6]=12;b[9]=12;b[7]=12;b[10]=12}
  if(id==='w15_s6'){b[5]=-35;b[8]=36;b[6]=26;b[9]=26}
  if(id==='w13_s3'){b[5]=-49;b[6]=-41;b[7]=16;b[2]=-28}
  if(id==='w4_s9'){b[0]=63;b[1]=19;b[4]=38;b[5]=-64;b[8]=65;b[6]=b[9]=-12}
  if(id==='w5_s9'&&!j){b[2]=43;b[3]=-20;b[11]=29;b[12]=28}
  if(id==='w6_s4'){b[0]=80;b[6]=b[9]=-8;b[7]=b[10]=14;b[19]=.53}
  if(id==='w15_s4'){b[1]=8;b[6]=10;b[7]=48;b[8]=32;b[10]=41}
  if(id==='w5_s7'){b[11]=0;b[12]=0}
  if(id==='w5_s2'){b[2]=25;b[5]=-22;b[6]=21;b[7]=67}
  if(id==='w5_s5'){b[11]=6;b[12]=-86}
  if(id==='w1_s4'){b[0]=46;b[1]=26;b[4]=9;b[5]=-37;b[6]=-31;b[7]=43;b[8]=22;b[9]=-30;b[10]=52;b[11]=-9;b[12]=-55}
  if(id==='w1_s8'){b[11]=64;b[12]=0}
  if(id==='w16_s2'){b[2]=-57;b[3]=12}
  path.push([seq[j],b]);
 }
 let follow=P(s.motion.follow);
 if(i===1&&s.slot===10){follow[11]=-35;follow[12]=19}
 path.push([t.last+(t.settle-t.last)*.53,mix(follow,path.at(-1)[1],.25)],[t.settle,p2],[t.rest,idle]);return path;
}
const cache=new WeakMap();
function sample(w,s,tm){
 const t=s.ticks, i=w.wid,k=s.slot,id=s.id, parts=[],joints={}, direct=t.direct.length?t.direct:[t.active];
 if(!cache.has(s))cache.set(s,poseTrack(w,s));
 const track=cache.get(s);let p=track.at(-1)[1];
 for(let j=1;j<track.length;j++){let [b,kp]=track[j],[a,prev]=track[j-1];if(tm<=b){p=mix(prev,kp,phase(tm,a,b));break}}
 let [hy,pitch,yaw,lean,step,rx,ry,rz,lx,ly,lz,wp,wv,knee,side,back,low,flip,jump,open,mouth]=p;
 // 轨道位移只用于灰模预演，绝不可作为服务器的移动量。
 const wind=phase(tm,0,t.wind),attack=phase(tm,t.wind,t.active),out=phase(tm,t.last,t.rest), prep=wind*(1-attack), live=attack*(1-out);
 const beat=Math.max(0,...direct.map(a=>max(0,1-abs(tm-a)/1.8)));
 const dash=s.geometry.shape==='突',endDash=['w1_s6','w9_s10'].includes(id)?t.last:t.active;
 const rt=s.motion.route,[dx,dy,dz,twist,bank]=s.motion.points;
 const reach=dash?phase(tm,t.wind,endDash):0, span=max(1,t.last-t.active), progress=bound((tm-t.active)/span),
 cycle=(tm-t.active)/max(2,s.damage.intervalTicks||6), pulse=sin(cycle*PI), footing=cos(cycle*PI),
 onair=phase(tm,t.wind-.35,t.active)*(1-phase(tm,t.last,t.settle)),floating=phase(tm,0,t.active)*(1-phase(tm,t.last,t.rest)),
 before=phase(tm,0,t.wind),land=phase(tm,t.last,t.settle), recoil=sin(land*PI);
 const trail=prep+live, mode=name=>rt===name;
 let swing=0,forwardFlip=0, hipSwing=0, raiseR=0, raiseL=0, footSpan=0, bend=0, tucked=0;
 let lift=jump*.21+flip*.28+dy*.01*live;
 let X0=dx*.01*(live-prep*.4),Z0=dz*.01*(live-prep*.27)-.07*prep+.09*recoil;
 let pitch0=pitch, yaw0=yaw;
 const adjust=(key,value)=>value;
 yaw+=twist*(live-prep*.61);lean+=bank*(live-prep*.37);
 function lower(amount){hy=lerp(hy,min(hy,amount),onair)}
 const spiral=mode('右旋')?-1:1;
 if(mode('跨步')){step+=15*live;raiseL=.39*4*attack*(1-attack);hipSwing=-16*live;bend=18*live;Z0+=.12*live}
 if(mode('弓步')){lower(65);step=lerp(step,43,onair);pitch+=10*live;hipSwing=12*live;Z0+=.14*live}
 if(mode('马步')){lower(66);footSpan=.19*live;step*=1-.77*live;pitch-=5*live;raiseR=.28*prep}
 if(mode('钉步')){hy+=.7*live;step*=1-.38*live;footSpan=.06*live;pitch+=9*prep}
 if(mode('扭身')){hipSwing=38*live-24*prep;step-=17*live;pitch-=5*live;raiseR=.25*onair}
 if(mode('侧扑')){lower(67);X0+=Math.sign(dx||1)*.24*live;lean+=Math.sign(bank||1)*12*live;raiseR=.27*onair;pitch+=5*live}
 if(mode('后撤')){raiseR=.36*prep;Z0-=.15*live;pitch-=10*live;step=lerp(step,-33,live)}
 if(mode('换重')){let mv=footing*onair;X0+=.26*mv;lean+=10*mv;hipSwing=18*mv;step+=22*mv;footSpan=.085*live;raiseL=max(0,.27*pulse*live);raiseR=max(0,-.27*pulse*live)}
 if(mode('挺跃')){lift+=.18*4*attack*(1-attack);pitch-=10*live;raiseR=.31*live;raiseL=.14*live;hipSwing=17*live}
 if(mode('伏身')){lower(46);pitch=lerp(pitch,57,live);step=lerp(step,36,live);footSpan=.14*live;tucked=.75*live}
 if(mode('跪滑')||mode('落膝')){lower(mode('跪滑')?39:49);step=lerp(step,32,onair);pitch+=mode('跪滑')?9*live:0;footSpan=.076*live;
   bend=65*live;Z0+=mode('跪滑')?.22*phase(tm,t.wind,t.active)*(1-phase(tm,t.settle,t.rest)):0}
 if(mode('连步')){let stride=PI*cycle*(id==='w1_s6'?.333:1);let a=sin(stride)*live,b=cos(stride)*live;
   X0+=.36*b;Z0+=.125*a;hipSwing=19*b;lean+=10*a;step=lerp(step,36*b,live);raiseL=.39*max(0,a);raiseR=.39*max(0,-a);lift+=.07*abs(a)}
 if(mode('左旋')||mode('右旋')){swing=360*spiral*phase(tm,t.wind-.15,t.settle);footSpan=.07*live;raiseR=.37*live;Z0+=.09*live}
 if(mode('连旋')){swing=360*phase(tm,t.wind,t.last);X0+=.29*pulse*live;raiseR=.24*live;step-=28*live;
   if(i===9)swing+=360*phase(tm,t.active+span*.4,t.settle)}
 if(mode('前翻')){let f=phase(tm,max(.05,t.wind-1),i===16?t.active+8:t.active+1.1);
   forwardFlip=f*360;lift+=sin(f*PI)*.74;tucked=sin(f*PI);raiseR=.42*tucked;raiseL=.42*tucked}
 if(mode('擎天')){lower(86);step*=1-.74*onair;pitch-=6*live;footSpan=.079*onair;lift+=.09*live}
 if(mode('侧跳')||mode('后跃')){let f=sin(PI*phase(tm,t.wind,t.settle));lift+=.26*f;raiseL=.36*live;raiseR=.15*live;hipSwing=-33*live;X0+=Math.sign(dx||1)*.11*f;Z0-=mode('后跃')?.12*f:0}
 if(mode('团身')){lower(42);pitch+=22*live;step*=1-.72*live;footSpan=.12*live}
 if(mode('悬浮')||mode('腾升')){let rise=phase(tm,.15,t.active)*(1-phase(tm,t.last+.2,t.rest));lift+=rise*(mode('腾升')?.32:.16+sin(tm*.45)*.065);raiseR=.42*rise;raiseL=.11*rise;step=lerp(step,-20,rise);if(i===5&&k===10)hipSwing=90*progress}
 if(mode('凌冲')){let f=sin(PI*reach);lift+=.24*f;raiseL=.14*onair;raiseR=.36*onair;pitch+=18*live;lean+=12*live;step=lerp(step,-29,live)}
 if(mode('起落')){lift+=onair*(.19+.16*footing);hipSwing=-21*onair;raiseL=.33*onair;raiseR=.16*onair;lean+=9*pulse*onair}
 if(mode('蹬跳')){let f=sin(PI*phase(tm,t.wind,t.settle));lift+=.43*f;raiseR=.35*f;raiseL=.10*f;hipSwing=24*f;lean-=8*f}
 if(mode('跺地')){lift+=.45*prep;knee=max(knee,.96*prep);footSpan=.15*live;hy-=13*onair}
 if(mode('凌降')){let f=phase(tm,0,t.wind)*(1-phase(tm,t.wind,t.active));lift+=f*.89;raiseL=f*.38;raiseR=f*.25;pitch-=16*f;hipSwing=-15*f;
  if(id==='w1_s10'){forwardFlip=86*attack*(1-land);tucked=.5*prep;lift+=.37*onair;pitch-=24*live}}
 if(i===16&&[1,3,7,8].includes(k))Z0+=.68*live;
 if(id==='w16_s7')knee=max(knee,live*.97);
 if(id==='w1_s5'){wv=lerp(wv,-6,live);wp=lerp(wp,-17,live)}
 if(id==='w1_s7'){pitch-=7*live;wp=lerp(wp,87,live);wv=lerp(wv,0,live)}
 if(id==='w1_s4'){hy-=14*live;footSpan+=.077*live;wv=lerp(wv,-44,live);wp=lerp(wp,-10,live)}
 if(id==='w1_s1'){wv=lerp(wv,35,live);wp=lerp(wp,-32,live)}
 if(id==='w1_s2'){wv=lerp(wv,93,live);wp=lerp(wp,-4,live)}
 if(id==='w4_s9'){pitch+=8*live}
 if(id==='w5_s9'){swing=180*(1-phase(tm,t.active,t.last))*phase(tm,t.wind,t.active);if(tm>=t.last)swing=0}
 if(id==='w9_s8'){swing=30*sin(cycle*PI)*live}
 hy=bound(hy,36,90);lift=max(0,lift);
 let root=[X0,lift,(dash?2.13*reach:0)+Z0];
 let parent=euler(forwardFlip,swing,0),torso=qm(parent,euler(pitch,yaw,lean)),ground=qm(parent,euler(0,yaw*.36+hipSwing,0));
 let hip=add(root,[0,hy/100+.014*beat,0]),shoulder=add(hip,qr(torso,[0,.49,0])),head=add(shoulder,qr(torso,[0,.25,0]));
 let qhead=qm(parent,euler(pitch*.45-21*mouth,yaw*(id==='w16_s2'?-.55:.37),lean*.57));
 function piece(key,center,size,q=ID,mat=0){parts.push({key,p:center,size,q,mat})}
 function local(name,a,q,v,size,m){piece(name,add(a,qr(q,v)),size,q,m)}
 function beam(key,a,b,wide,deep,mat=0){let v=sub(b,a);piece(key,mix(a,b,.5),[wide,len(v),deep],align(v),mat)}
 function lpos(a,q,x,y,z){return add(a,qr(q,[x,y,z]))}
 // 石墨内骨架、象牙瓷甲、蓝灰接缝和武魂色导线
 piece('Pelvis',hip,[.366,.175,.245],ground,1);
 local('Abdomen',hip,torso,[0,.166,0],[.325,.245,.214],2);
 local('Chest',shoulder,torso,[0,-.094,0],[.43,.283,.258],0);
 local('Gorget',shoulder,torso,[0,.064,0],[.265,.079,.208],1);
 local('Sternum',shoulder,torso,[0,-.112,.135],[.073,.177,.018],3);
 local('Belt',hip,ground,[0,.084,0],[.366,.057,.253],4);
 piece('Mask',head,[.302,.31,.293],qhead,0);
 local('Visor',head,qhead,[0,.014,.147],[.292,.069,.018],1);
 local('Sight',head,qhead,[0,.014,.158],[.184,.018,.012],3);
 Object.assign(joints,{hip,root,shoulder,head,mouth:lpos(head,qhead,0,-.066,.157)});
 const right=lpos(shoulder,torso,rx/100,ry/100,rz/100),left=lpos(shoulder,torso,lx/100,ly/100,lz/100);
 let dir=qr(parent,[sin(D*wv)*cos(D*wp),sin(D*wp),cos(D*wv)*cos(D*wp)]),grip=mix(right,left,.44);
 if(i===1){
   let edge=add(grip,mul(dir,.78));if(edge[1]<.19){edge[1]=.19;dir=unit(sub(edge,grip))}
 }
 for(let f of [-1,1]){
  const R=f<0,F=R?'R':'L',thigh=lpos(hip,ground,f*.112,.012,0);
  let foot=lpos(root,ground,f*(.175+(90-hy)*.00175+footSpan),.087+(R?raiseR:raiseL),f*step/100);
  if(tucked>0)foot=mix(foot,lpos(hip,ground,f*.20,-.316,.102*f),tucked*.68);
  if(R&&bend>0){foot=mix(foot,lpos(root,ground,-.195,.11,-.61),bound(bend/65))}
  const near=R?.87:.12;
  if(R){
   foot=mix(foot,lpos(hip,parent,-.19,-.21,.32),knee);
   foot=mix(foot,lpos(hip,parent,-.44,.22,.75),side);
   foot=mix(foot,lpos(hip,parent,.15,.085,.87),back);
   foot=mix(foot,lpos(hip,parent,-.73,-.34,.38),low);
   foot=mix(foot,lpos(hip,parent,-.43,.64,.38),flip);
   foot=mix(foot,lpos(hip,parent,-.19,-.29,-.40),jump);
  }else{
   foot=mix(foot,lpos(hip,parent,.36,-.4,-.46),flip);
   foot=mix(foot,lpos(hip,parent,.23,-.55,.15),jump);
  }
  if(dash)foot[1]+=live*(1-reach)*near*.34;
  let [a,m,b]=chain(thigh,foot,qr(ground,[f*.26,.42,1]),.455,.445);
  if(R&&bend>0){m=mix(m,lpos(root,ground,-.18,.12,-.047),bound(bend/65))}m[1]=max(.069,m[1]);
  beam('Thigh.'+F,a,m,.166,.175,2);beam('Greave.'+F,m,b,.142,.159,0);
  piece('Knee.'+F,m,[.173,.135,.166],ground,1);
  let bootQ=qm(ground,euler(R?-(47*side+33*low+46*back-70*jump):24*jump,12*f,0));
  local('Boot.'+F,b,bootQ,[0,-.007,.06],[.176,.143,.287],1);
  local('Toe.'+F,b,bootQ,[0,.005,.164],[.18,.087,.092],4);
  joints['foot'+F]=b;joints['knee'+F]=m;
  let armStart=lpos(shoulder,torso,f*.24,0,0),hand=R?right:left;
  if(i===1){let swap=id==='w1_s6'?cos(PI*cycle/3):1;hand=add(grip,mul(dir,(R?-.124:.118)*swap));if(id==='w1_s6')hand=add(hand,mul(qr(torso,[R?-.067:.067,0,0]),sin(PI*cycle/3)**2))}
  if(i===13&&!R)hand=mix(hand,lpos(shoulder,torso,.21,-.14,.4),k===7?.26:.81);
  if(i===15&&!R)hand=mix(hand,lpos(shoulder,torso,.21,-.17,.37),.61);
  if(i===5&&id==='w5_s2'&&!R)hand=mix(hand,lpos(shoulder,torso,.31,-.12,-.22),live*.47);
  const pole=qr(torso,[f*.81,-.96,-.8]);
  if(i===1&&id==='w1_s7'&&!R)hand=mix(hand,add(grip,mul(dir,-.41)),onair*.88);
  if(i===13&&k===7&&!R)hand=mix(hand,lpos(shoulder,torso,.16,.52,.19),onair);
  if(i===1&&id==='w1_s5'){hand=mix(hand,lpos(shoulder,torso,R?-.16:.082,-.01,R?.34:.55),onair)}
  if(i===4&&k===7){hand=mix(hand,lpos(hip,ground,f*.29,-.41,.77),onair)}
  hand[1]=max(hand[1],.08);
  let [u,e,h]=chain(armStart,hand,pole,.327,.327);
  const arm=R&&i===2?1.35:i===4?1.13:1;
  beam('UpperArm.'+F,u,e,.143*arm,.14*arm,2);
  piece('Shoulder.'+F,u,[.18*arm,.165*arm,.198*arm],torso,0);
  beam('Bracer.'+F,e,h,.157*arm,.146*arm,0);
  beam('Cuff.'+F,mix(e,h,.73),mix(e,h,.91),.171*arm,.156*arm,3);
  piece('Glove.'+F,h,[.14,.14,.149],align(sub(h,e)),1);
  joints['elbow'+F]=e;joints['palm'+F]=h;joints['arm'+F]=u;
  if(i===9||i===4||i===2||i===11){
   for(let n=-1;n<=1;n++){
    let offset=qr(torso,[n*.052,0,0]),start=add(h,offset),v=unit(add(unit(sub(h,e)),qr(torso,[n*.21,-.16,.42])));
    let end=add(start,mul(v,(i===2&&R?.315:i===4?.131:.208)+live*.056));end[1]=max(.018,end[1]);beam('Talon'+(n+2)+'.'+F,start,end,.025,.033,i===11?4:3)
   }
  }
 }
 // 装备为可拆卸的出场演示件，分色肩甲、鎏金腹甲和双片后摆并不扩大碰撞。
 const backplate=qm(torso,euler(0,0,45));
 local('HeartBase',shoulder,torso,[0,-.092,.138],[.202,.135,.036],1);
 piece('HeartSeal',lpos(shoulder,torso,0,-.092,.167),[.10,.10,.039],backplate,4);
 piece('HeartStone',lpos(shoulder,torso,0,-.093,.184),[.066,.066,.032],backplate,3);
 local('Brow',head,qhead,[0,.073,.151],[.333,.027,.041],4);
 local('Faceguard',head,qhead,[0,-.093,.147],[.184,.071,.033],2);
 local('CrownSpine',head,qhead,[0,.151,-.024],[.054,.052,.32],3);
 for(let f of [-1,1]){
   let nm=f<0?'R':'L',u=joints['arm'+nm],bq=qm(torso,euler(0,0,-f*21)),winged=[2,3,6,8,9,11,16].includes(i);
   local('Pauldrons.'+nm,u,bq,[f*.032,.051,0],[.215,.084,.242],1);
   local('ShoulderEdge.'+nm,u,bq,[f*.058,.093,.003],[.205,.021,.253],4);
   local('ShoulderTop.'+nm,u,bq,[f*.071,.115,0],[.104,.027,.19],3);
   local('SideHelm.'+nm,head,qhead,[f*.151,-.007,-.036],[.026,.19,.2],2);
   if(!winged)beam('HelmFins.'+nm,lpos(head,qhead,.139*f,.025,.04),lpos(head,qhead,.205*f,.20,-.19),.025,.068,4);
   let tail=lpos(hip,ground,f*.106,.08,-.159);
   let lend=.205+(i===5||i===12||i===13?.078:0), drape=live*.50+.10*abs(pulse)*live+.30*reach;
   for(let g=0;g<3;g++){
    let th=.28+drape*(.83+g*.37)+.12*sin(tm*.56-g*.68)*trail,dir=lpos(tail,ground,f*(.034+.05*drape),-lend*cos(th),-lend*sin(th));
    dir[1]=max(.052,dir[1]);
    beam('Sash.'+nm+g,tail,dir,.138-.013*g,.036, g===2?3:1);
    tail=dir;
   }
   joints['cloth'+nm]=tail;
 }
 local('BeltStone',hip,ground,[0,.08,.14],[.096,.096,.055],3);
 const hr=joints.palmR,hl=joints.palmL;
 if(i===1){
   let g=mix(hr,hl,.51);
   let want=add(g,mul(dir,.805));
   if(want[1]<.376){let flat=unit([dir[0],0,dir[2]]);if(len(flat)<.99)flat=Z;const dy=bound((.376-g[1])/.805,-1,1);dir=add(mul(flat,sqrt(1-dy*dy)),[0,dy,0])}
   const top=add(g,mul(dir,.805)),base=add(g,mul(dir,-.346));let q=align(dir);
   beam('Hammer.Handle',base,top,.078,.078,2);beam('Hammer.Hilt',base,add(base,mul(dir,.069)),.113,.113,4);
   piece('Hammer.Core',top,[.418,.341,.459],q,1);
   for(let f of [-1,1]){
    local('Hammer.Rim'+f,top,q,[0,0,f*.238],[.46,.355,.065],4);
    local('Hammer.Flank'+f,top,q,[f*.21,0,0],[.016,.18,.184],3);
   }
   for(let sign of [-1,1]){
     local('Hammer.Gold'+sign,top,q,[0,0,sign*.178],[.454,.362,.023],3);
     local('Hammer.Face'+sign,top,q,[0,0,sign*.281],[.34,.294,.028],2);
     local('Hammer.Gem'+sign,top,q,[0,0,sign*.302],[.165,.156,.027],3);
     local('Hammer.BandA'+sign,top,q,[sign*.218,.095,0],[.021,.024,.32],4);
     local('Hammer.BandB'+sign,top,q,[sign*.218,-.095,0],[.021,.024,.32],4);
   }
   joints.tip=top;joints.guard=g;
 }else if(i===5||i===6&&[1,5,9,10].includes(k)){
  let sz=i===5?1.02:.834;
  if(hr[1]+dir[1]*sz<.032){let dy=bound((.032-hr[1])/sz,-1,1),flat=unit([dir[0],0,dir[2]]);dir=add(mul(flat,sqrt(1-dy*dy)),[0,dy,0])}
  let top=add(hr,mul(dir,sz)),g=add(hr,mul(dir,.127)),qw=qm(align(dir),rot(Y,((id==='w5_s2'?90*attack:0)+26)*D));
  beam('Sword.Hilt',add(hr,mul(dir,-.182)),g,.045,.045,2);
  piece('Sword.Guard',g,[.315,.061,.083],qw,4);
  piece('Sword.Blade',mix(g,top,.48),[.081,len(sub(g,top))*.96,.037],qw,0);
  piece('Sword.Fuller',mix(g,top,.49),[.034,len(sub(g,top))*.97,.041],qw,3);
  piece('Sword.Point',top,[.046,.127,.036],qw,3);
  for(let f of [-1,1]){
    let b=lpos(g,qw,.09*f,0,0),v=lpos(g,qw,.204*f,.097,0);
    beam('Sword.Quillon'+f,b,v,.036,.038,4);
    local('Sword.Core'+f,g,qw,[0,.009,.044*f],[.073,.109,.017],3);
   }
   local('Sword.Pommel',hr,qw,[0,-.205,0],[.07,.093,.073],4);
   joints.tip=top;joints.guard=g
 }else{joints.tip=hr;joints.guard=hl}
 for(let f of [-1,1]){
  const R=f<0,F=R?'R':'L';
  if(i===6||i===3||i===2&&k===7){
   let pairs=i===6?3:i===2?2:1;
   for(let n=0;n<pairs;n++){
    let spread=bound(.28+open*.61+live*.33+beat*.09-n*.032-(dash?.23:0));
    let gap=n-(pairs-1)/2,wd=(i===6?1.12:.98)*[1,.94,.83][n],
        base=lpos(shoulder,torso,f*.144,-.073-gap*.114,-.13),
        joint=lpos(base,torso,f*(.17+.32*spread),.254-gap*.21,-.22),
        tip=lpos(joint,torso,f*wd*(.19+.75*spread),-.52+.96*spread-gap*.47,-(.48-.25*spread));
    beam('Wing.'+F+n+'.root',base,joint,.077,.089,4);beam('Wing.'+F+n+'.edge',joint,tip,.081,.072,3);
    let count=i===6?4:6;
    for(let z=0;z<count;z++){
     let a=mix(joint,tip,.04+z*.148),b=lpos(a,torso,f*(.08+z*.026+.26*spread),-.31+z*.026,-.143);
     beam('Wing.'+F+n+'.p'+z,a,b,.076,.036,z%2===0?0:3);
    }joints['wing'+F+n]=tip;
   }
  }
  if([2,8,9,16].includes(i)){
    let high=i===16?.46:i===2?.243:.147,b=lpos(head,qhead,f*.118,.105,-.015),tip=lpos(b,qhead,f*.071,high,-.053-live*(i===16?.334:.074));
    beam('Crest.'+F,b,tip,.069,.068,3);
  }
  if(i===11){
   for(let z=0;z<4;z++){
    let v=z-1.55, a=lpos(shoulder,torso,f*.143,-.142-v*.103,-.119),
        b=lpos(a,torso,f*(.34+.075*live),-.27*v,-.24),
        c=lpos(b,torso,f*(.24+.21*open),.21-v*.042,.237+.123*live),
        e=lpos(c,torso,f*(-.048+.11*open),-.33+.081*sin(tm*.48+z*1.31)*live,.12+.20*live);
    c[1]=max(c[1],.29);e[1]=max(.045,e[1]);
    let n='Spider.'+F+(z+1);
    beam(n+'.root',a,b,.072,.06,1);beam(n+'.knee',b,c,.062,.057,4);beam(n+'.point',c,e,.033,.039,3);
    joints['spine'+F+z]=e;
   }
  }
 }
 if([8,9].includes(i)){
   let q=hip;for(let n=1;n<=8;n++){
     let f=n/8,v=lpos(hip,ground,(i===9?.22:.36)*sin(-2.8*f+tm*.125)*f,-hy*.01*f+.58*f**3*(i===9?1.46:.45),-.12-f*(i===8?1.35:.79));
     let b=(i===8?.133:.077)-f*.045;beam('Tail.'+n,q,v,b,b,n%4===0?3:2);q=v;
   }joints.tail=q;
 }
 if(i===7||i===12){
  for(let f of [-1,1]){
    let a=f<0?hr:hl,b=a;
    for(let n=1;n<=5;n++){
     let u=n/5,m=add(a,qr(ground,[f*.053*sin(u*4.3-tm*.19),-min(.51,a[1]-.04)*u,.13*sin(u*4+f+tm*.14)]));
     beam('Thread.'+f+'_'+n,b,m,.019,.023,i===7?3:2);b=m;
    }
  }
 }
 if(i===13){
   let center=add(hl,[0,.116+.054*live,0]);
   for(let n=0;n<7;n++){
     let v=.285-n*.023;
     piece('Tower.Roof.'+(n+1),add(center,[0,n*.081,0]),[v,.032,v],euler(0,12+tm*1.5,0),(n%3===0)?4:3);
     piece('Tower.Level.'+(n+1),add(center,[0,n*.081+.04,0]),[v*.5,.049,v*.5],euler(0,12+tm*1.5,0),0);
   }joints.tip=add(center,[0,.57,0])
 }
 if(i===10||i===14){
   let flower=add(hl,[0,.154,0]),n=i===10?12:9;
   for(let z=0;z<n;z++){
    let a=tau*z/n,r=i===10?.197:.157,q=add(flower,[r*cos(a),.112-live*.10,r*sin(a)]);
    beam('Petal.'+z,flower,q,i===10?.035:.073,.036,z%3===1?0:3);
   }
   piece('Calyx',flower,[.09,.112,.09],ID,4);joints.tip=flower
 }
 if(i===15){
   let a=add(hl,[0,.098,0]);piece('Tray',a,[.336,.024,.26],ground,4);
   let food=mix(add(a,[0,.068,0]),add(hr,[0,.068,0]),.88*live);
   piece('Food',food,[.263,.079,.083],euler(0,live*67,0),3);joints.tip=food;
 }
 return {parts,j:joints,stage:{prep,live,attack,reach,wind,out,beat,swing,forwardFlip,hipSwing,pitch,yaw,lean},angles:{pitch,yaw,lean,mouth}};
}
return {sample,poses,poseTrack,add,sub,len,unit,mul,mix,qr,rot,euler,dot,bound,phase,ID,align,cross}
})();

const randomTable = new Float32Array(65536);
let seed0=1193799;
for (let i=0;i<randomTable.length;i++) {
  seed0=(Math.imul(1664525,seed0)+1013904223)>>>0;
  randomTable[i]=seed0/4294967296;
}
const Dust={random:n=>randomTable[(n*673+751)&65535],density:.024};
const {add,sub,mul,mix,unit,qr,len,dot,cross,bound,phase}=Rig;
const PI=Math.PI,T=PI*2,{sin,cos,sqrt,abs,min,max,atan2,pow}=Math,rad=PI/180;
const rand=x=>{x=sin(x*127.13+8.79)*43758.5;return x-Math.floor(x)};
const point=(o,x=0,y=0,z=0)=>[o[0]+x,o[1]+y,o[2]+z];
const flat=(o,r,a,h=0)=>point(o,sin(a)*r,h,cos(a)*r);
const floor=(o,y=.018)=>[o[0],y,o[2]];
const whole=(n,fn)=>{for(let m=0;m<n;m++)fn(m,n>1?m/(n-1):.5)};
function table(n,fn){let v=[];whole(n+1,(i,k)=>v.push(fn(k,i)));return v}

function choreography(w,s,tm,write){
 const opts={raw:true,angle:49,pitch:12}, stack=[];
 const ctx={globalAlpha:1,save(){stack.push(this.globalAlpha)},restore(){this.globalAlpha=stack.pop()}};
 const {parts,j,stage}=Rig.sample(w,s,tm),t=s.ticks,a=t.active,k=w.wid*100+s.slot;
 const dashes=s.geometry.shape==='突',self=s.geometry.shape==='自',ally=['友','群'].includes(s.geometry.shape),area=s.geometry.shape==='身',rp=s.geometry.shape==='点',proj=s.geometry.shape==='线',lock=s.geometry.shape==='锁',allyAct=ally||w.wid>=13&&w.wid<=15;
 const impact=t.direct.length?t.direct:[a];let hit=0;impact.forEach((v,n)=>{if(tm>=v)hit=n});
 const now=impact[hit],age=tm-now,count=impact.length,first=tm-a,tail=tm-t.last,progress=bound((tm-t.wind)/(t.last-t.wind+3)),
 m=bound((tm-t.wind)/(a-t.wind)),rel=phase(tm,t.wind,a),e=bound((tm-now+1.45)/4.55),sweep=phase(tm,now-2,now+2),glow=phase(tm,.1,max(1,t.wind))*(1-phase(tm,t.last+2,t.rest+2)),
 strength=phase(tm,0,t.wind)*(1-phase(tm,t.last+1,t.rest+1)),wide=.5+.5*sin(tm*.55),alive=1-phase(tm,t.last+1,t.rest+1),
 flash=age<0?0:1-phase(age,0,3.7),form=s.slot===7&&tm>=t.active,miss=!!opts.miss&&!self&&!ally,ind=mi=>phase(tm,(impact[mi]??a)-2,(impact[mi]??a)+.15)*(1-phase(tm,(impact[mi]??a)+1,(impact[mi]??a)+5));
 const az=(opts.angle??62)*rad,el=(opts.pitch??13)*rad,ca=cos(az),sa=sin(az),ce=cos(el),se=sin(el),view=[-sa*ce,se,ca*ce];
 const melee=({103:1.71,201:1.53,501:1.58,601:1.54,902:1.61,1201:1.41,1601:1.70,1603:1.74,1607:1.82,1608:1.74})[k],tall=([104,107,108,110,310,506,1310,1610].includes(k)||w.wid===6),viewH=k===108?1.67:tall?1.44:k===503?1.34:1.20;
 const compare=!!opts.compare,big=!opts.clean&&(s.slot===7||!!opts.awake),majestic=!opts.clean&&s.slot===10,forte=big||majestic,
 formLive=s.slot===7?phase(tm,max(.5,t.wind-1),a)*(1-phase(tm,t.rest+21,s.clipEnd)):opts.awake?1:0;
 const [C,B]=w.colors,white='#F1FCFF',blue='#83D6FF',gold='#FFD794',dark='#071526',rosy='#FF8BAE',grey='#BCCEDB',green='#68F3BF';
 const base=[0,.023,0],O=floor(j.root),P=j.shoulder,R=j.palmR,L=j.palmL,F=j.tip,G=j.guard,M=j.mouth,Tg=[0,.028,self?O[2]:area?1.35:dashes?2.72:melee||3.09],H0=point(Tg,0,.92,0),A=point(O,0,1,0),Z=[0,.03,3.96],aim=point(Z,0,.95,0),front=point(Tg,0,0,.87);
 const C0=miss?point(Tg,-1.26,0,.20):Tg,H1=point(C0,0,.92,0);

 function line(pts,c=C,b=.014,op=1,g=0,closed=false){
   write(closed?[...pts,pts[0]]:pts,c,b,op*ctx.globalAlpha*(1+g*.15),0)
 }
 function mark(o,c=C,r=.1,v=.4){
   write([o],c,r,v*ctx.globalAlpha,2)
 }
 function plane(pts,c=C,op=.3,edge=null){
   if(op>.10) write([...pts,pts[0]],c,.036,op*ctx.globalAlpha*.45,3)
   if(edge)line(pts,edge,.011,op,0,true)
 }
 function body(parts,op,offset){
   for(const part of parts){
     const m=add(part.p,offset),d=qr(part.q,[0,.48*part.size[1],0]);
     line([sub(m,d),add(m,d)],pigment,.094,op,.4)
   }
 }
 function ray(a,b,c=C,width=.033,op=1){line([a,b],c,width,op,.87);if(width>.029)line([a,b],white,width*.31,op*.83)}
 function curve(a,b,offset,c=C,width=.016,op=1){let pts=table(18,f=>add(mix(a,b,f),mul(offset,sin(f*PI))));line(pts,c,width,op,.67);return pts}
 function circle(o,r,c=C,v=.81,width=.014,planeType=0,n=38,ang=0,extent=T){
  let ps=table(n,f=>{let q=ang+extent*f;return planeType===0?flat(o,r,q):planeType===1?point(o,r*cos(q),r*sin(q),0):planeType===2?point(o,0,r*sin(q),r*cos(q)):point(o,-sa*cos(q)*r,sin(q)*r,ca*cos(q)*r)});
  line(ps,c,width,v,.55);return ps
 }
 function glowRing(o,r,c=C,op=.75,width=.022){let pts=circle(o,r,c,op,width);plane(pts,c,.059*op)}
 function slash(o,r,start,end,c=C,b=.145,tilt=.18,v=1){
   let dir=end-start,pts=(inner)=>table(22,f=>{
    let a=(start+dir*f)*rad,sz=r-(inner?0.1:1)*b*pow(sin(f*PI),.69);
    return point(o,sz*sin(a)*tilt,sz*sin(a)+.06*sin(f*PI)*tilt,sz*cos(a))});
   let a=pts(true),b2=pts(false);plane([...a,...b2.reverse()],c,v*.52);line(a,c,.024,v,1);
   line(a.slice(3,17),B,.009,v*.93)
 }
 function feather(o,to,width=.08,c=C,op=1,twist=0){
   let v=sub(to,o),d=cross(v,view);if(len(d)<.0001)d=[1,0,0];d=mul(unit(d),width);
   let mid=mix(o,to,.42),a=add(mid,d),b=sub(mid,mul(d,.62));
   if(twist)a=point(a,twist,0,0);
   plane([o,a,to,b],c,.5*op);plane([o,a,to],c,.55*op);line([o,to],B,.009,op*.89,.6)
 }
 function spire(a,b,r=.12,c=C,op=.92,n=4){let pts=table(n,f=>flat(a,r,f*T));
   whole(n,j=>plane([pts[j],pts[j+1],b],j%2===0?c:B,op*(j%2?.46:.86)));line([pts[0],b,pts[2]],c,.014,op,.55)
 }
 function bolt(a,b,v=.12,c=C,op=1,seed=1,n=9,bw=.023){let pts=table(n,(f,index)=>{
    const t=sin(f*PI)*v,key=index*1.4+seed*7+Math.floor(tm*1.45)*3;
    return point(mix(a,b,f),(rand(key+1)-.5)*t*2,(rand(key+5)-.5)*t*2,(rand(key+7)-.5)*t*2)});
    line(pts,c,bw,op,1);line(pts,white,bw*.38,.85*op);return pts
 }

 function spark(o,r=.13,c=B,op=1,ang=.23){
   mark(o,c,r*1.82,.82*op);
   for(const q of [ang,ang+PI*.5]){
     const d=[cos(q)*r,sin(q)*r,-.24*cos(q)*r];
     line([sub(o,d),o,add(o,d)],c,.017,op,.65);
   }
 }
 function spray(o,n,r,c=C,pos=0,v=1,kind=0){
   whole(n,(i,f)=>{let q=(i*2.399+pos),a=r*(.29+.73*rand(i+9))*sin(.4+e*1.14),h=r*(.1+rand(i+55)*1.08)*(.2+e*1.2);
    let p=flat(o,a,q,h*(kind===1?.15:kind===2?-1:1)),d=point(o,0,-.15,0);
    let x=mix(d,p,.81+.15*rand(i+6));if(kind===3)feather(x,p,.048,c,v);else line([x,p],i%5?c:B,i%3?.013:.025,v*(1-e*.55),.54)
   })
 }
 function helical(a,b,r=.14,n=2,col=C,op=1,off=0,axis=0){let q=table(36,f=>{let ang=n*T*f+off,sz=r*(.78+.22*sin(f*PI));return point(mix(a,b,f),sz*cos(ang),axis?0:sz*sin(ang),axis?sz*sin(ang):0)});
   line(q,col,.024,op,.8);return q}
 function flower(o,n,r,h=0,c=C,ang=0,op=1,vertical=false){whole(n,(i,f)=>{
    let a=T*i/n+ang,outer=vertical?point(o,cos(a)*r,sin(a)*r,h):flat(o,r,a,h);
    feather(o,outer,r*(n>=12?.094:.185),i%3===0?B:c,op)
   });spark(o,r*.16,B,op)}
 function lattice(o,r,n,c=C,op=1,offset=0){let vs=[];whole(n,i=>vs.push(flat(o,r,T*i/n+offset)));line(vs,c,.015,op,.55,true);return vs}
 function guarding(o,r,h,n,c=C,op=1,offset=0,ratio=.39){
   whole(n,i=>{let a=i*T/n+offset,f=PI*2/n*ratio;
    let x=flat(o,r,a-f,h*.2),y=flat(o,r,a+f,h*.2),z=flat(o,r*.86,a,h);
    let p=[flat(o,r*.72,a,.01),x,flat(o,r,a-f,h*.77),z,flat(o,r,a+f,h*.77),y];
    plane(p,c,.105*op);line(p,i%2?B:c,.015,op*.8,.25,true);line([p[0],z],c,.008,op*.34)
   })
 }
 function wing(o,span,level,n,c=C,op=1,spread=1){
  for(let l of [-1,1])whole(n,(i,f)=>{
   let root=point(o,l*.14,level,0),q=point(o,l*span*(.22+.78*f)*spread,level+(-.56+1.18*f)*span*.64,-span*(.31+.21*f));
   let e=point(o,l*span*(.13+.15*f),level+f*span*.095,-.04);feather(e,q,span*.059,i%3===1?B:c,op);
   if(i===n-1)curve(root,q,[l*.09,.21,0],c,.027,op)
  })
 }
 function panel(o,r,h,angle,c=C,op=1){let d=[r*cos(angle),0,r*sin(angle)],b=sub(o,d),a=add(o,d);
   let p=[a,point(a,0,h,0),point(b,0,h,0),b];plane(p,c,.13*op);line(p,c,.015,op,.44,true);
   line([a,p[2]],B,.011,op*.66);line([b,p[1]],B,.011,op*.66)
 }
 function streak(a,b,col=C,wide=.15,op=1){
   let dir=unit(sub(b,a)),up=unit(cross(view,dir)),tail=add(a,mul(dir,.09)),mid=mix(a,b,.36);
   plane([tail,add(mid,mul(up,wide)),b,sub(mid,mul(up,wide*.48))],col,.31*op);
   ray(a,b,col,.035,op);spark(b,wide*.72,B,op)
 }
 function animTrail(which,shade=C,op=1,span=3.5){
   let pts=[];whole(10,(i,f)=>{let pose=Rig.sample(w,s,max(0,tm-span+f*span));pts.push(pose.j[which])});
   line(pts,shade,.043,op*.68,.76);line(pts.slice(4),B,.015,op*.91,.5)
 }
 // 近景舞台中的光、质地和景深。由服务端事件驱动时应以 confirmed 事件替换假想命中。
 const wid=w.wid,slot=s.slot,rich=slot>=7,power=bound(.19+slot*.078),codeSeed=k*41,
 pigment=['','#EF590F','#116EFF','#DC1633','#546FBB','#1166F4','#EA8D18','#036BE6','#03A55A','#6631E7','#B23ADB','#AF16CF','#4A3DC1','#0A9EF9','#D43981','#D25725','#D64288'][wid],
 edgeColor=['','#F9DF87','#4BE9FF','#FFBA29','#86D5FE','#68CCFF','#FFDF83','#FFDD72','#DF55FF','#DC92FF','#FD9DFA','#FF517F','#8479EF','#FB7DCF','#FF7F9F','#FFE98A','#FFCAE3'][wid],
 qi=max(glow,formLive*.48),windup=phase(tm,0,t.wind),boosted=phase(tm,t.wind-.5,a)*(1-phase(tm,t.last+1,t.rest)),
  pAnchor=wid===16&&[1,3,4,7,8,9].includes(slot)?j.footR:wid===3&&[1,2].includes(slot)||wid===4&&[1,9,10].includes(slot)||k===206?M:F,
  tipKey=pAnchor===j.footR?'footR':pAnchor===M?'mouth':'tip',isHerb=[7,10,14].includes(wid),assist=[13,14,15].includes(wid),
  baseAim=self?P:area?point(O,0,.32):H0,landing=miss?aim:baseAim,
  fg=[Knot(H0,.17,0),Knot(H0,.09,1)],rainbow=['#FF8378','#FFAF62','#FFE872','#86FFD9','#70F2FF','#79A1FF','#C19AFF','#FFD2EC','#FFFEE8'];
 function Knot(p,v,n){return point(p,v*sin(n+tm*.37),v*cos(n+tm*.37),0)}
 function blend(mode,op,fn){if(op<.003)return;ctx.save();ctx.globalCompositeOperation=mode;ctx.globalAlpha*=bound(op);fn();ctx.restore()}
 function shadowLine(points,c,r,op=1,core=white){

   line(points,c,r*1.7,op*.55,.9);line(points,core,r*.51,op,.98);
 }
 const ensign=spark;
 function silk(points,width,c=C,op=1,seed=1,kind=1){
   if(!points.length||op<=.004)return;
   let left=[],right=[],inner=[],back=[],n=points.length-1;
   for(let m=0;m<=n;m++){
    let v=sub(points[min(n,m+1)],points[max(0,m-1)]),bi=unit(cross(view,v)),f=m/n;
    let size=width*pow(max(0,sin(f*PI)),kind===2?.43:.69),fold=.55+.36*sin(f*9.8-seed+tm*.31);
    left.push(add(points[m],mul(bi,size)));right.push(sub(points[m],mul(bi,size*(kind===2?.39:.72))));
    inner.push(sub(points[m],mul(bi,size*.21)));back.push(add(points[m],mul(bi,size*fold)))
   }
   plane([...left,...right.slice().reverse()],c,.17*op);
   plane([...left,...back.slice().reverse()],c,.37*op);
   plane([...right,...inner.slice().reverse()],c,.076*op);
   line(left,c,.017,op*.89,.83);line(right,c,.008,op*.55);line(back,kind===2?edgeColor:B,.007,op*.85);
   if(kind===2)line(inner,edgeColor,.008,op*.56)
 }
 const bent=(a,b,c,d,n=20)=>table(n,f=>{let g=1-f;return add(add(mul(a,g*g*g),mul(b,3*g*g*f)),add(mul(c,3*g*f*f),mul(d,f*f*f)))});
 const hair=(a,b,off1,off2,wd,c=C,op=1,tag=0)=>{let wave=bent(a,add(mix(a,b,.24),off1),add(mix(a,b,.7),off2),b);silk(wave,wd,c,op,tag);return wave};
 const mirrorDot=(a,b,n)=>mix(a,b,rand(201+n));
 function bloomTrail(o,dir,hue,r=.115,intensity=1){mark(o,hue,r*1.8,.48*intensity)}
 // 流光只取已播出的骨骼位置。每个关键点在同一帧最多求一次骨架。
 let cachedTrack=null;
 function traceHand(which=tipKey,c=C,op=1,width=.108){
   if(!cachedTrack)cachedTrack=table(9,f=>Rig.sample(w,s,max(0,tm-(1-f)*min(3.2,1.6+a*.16))).j);
   let path=cachedTrack.map(v=>v[which]),h=path.at(-1);
   if(len(sub(h,path[0]))<.07)return;
   silk(path,width,c,op,6,2);line(path.slice(4),B,.012,.63*op,.67);
   if(wid===5||wid===1){let spine=cachedTrack.map(v=>v.guard);
    for(let n=1;n<path.length;n++)plane([path[n-1],path[n],mix(spine[n],path[n],.3),mix(spine[n-1],path[n-1],.3)],c,n/9*.127*op)}
 }
 function boltShards(at,n,size,c=C,op=1,ph=0,drop=0){
   if(op<.01)return;
   whole(n,(ix,f)=>{
    let seed=ix*3.79+k+hit*97,q=ix*2.39996+ph,bright=rand(seed+9),l=size*(.25+rand(seed+1)*.83),time=bound(age/6),h=sin(q)*l*(.60+.4*bright)-drop*(time*time),
     pt=point(at,cos(seed)*l*.63,h,cos(q)*l*1.15),end=point(at,cos(seed)*l*.43,h*.49,cos(q)*l*.53),from=mix(end,pt,.65*rand(seed+84));
    if(ix%4===1)feather(from,pt,.009+.018*bright,ix%3?c:edgeColor,op);
    else line([from,pt],ix%3?c:B,.005+bright*.012,op*(.37+.6*bright));
    if(ix%6===0){mark(pt,c,.066+.064*bright,.5*op);line([mix(pt,end,.19),pt],white,.008,.79*op)}
   })
 }
 function behind(){
   if(qi<.003)return;
   blend('screen',1,()=>{
    mark(P,pigment,.91+power*.3,.46*qi);mark(pAnchor,C,.44+.21*power,.29*glow);
    if(stage.reach>.04&&dashes&&glow>.25){
      for(let i of [-1,1]){let pp=point(base,i*.13,.26,0),v=point(j.hip,i*.17,-.032,0);hair(pp,v,[i*.24,.43,0],[-i*.27,-.28,0],.058,i===1?C:edgeColor,.75*glow,i)}
    }
    motiff();
   })
 }
 function finish(){
   if(qi>.002){
    blend('screen',1,()=>{
     if(glow>.025){
       if(!opts.fast&&[1,2,4,5,6,9,11,16].includes(wid))traceHand(tipKey,C,glow*.85,.071+.035*power);
       if(!opts.fast&&[4,9,11].includes(wid)&&!self)traceHand('palmL',edgeColor,glow*.63,.057);
       if(!opts.fast&&[7,10,13,14,15].includes(wid))traceHand('palmL',edgeColor,glow*.88,.081);
       if(wid===5)shadowLine([G,F],pigment,.038,.82*glow,B);
       detail();
     }
     if(formLive>.025)lasting();
     if(!miss&&first>=0&&flash>.01&&!self){
       let u=area?point(O,0,.165):H0,v=(.22+power*.15)*(1-.34*e);
       if(k===502||k===507)ensign(u,v*.83,C,flash,.15);
       else if(allyAct)ensign(u,v*.61,B,flash*.88,-.74);
       else if(!area&&k!==107&&k!==110&&k!==1610){ensign(u,v*.68,edgeColor,flash*.92,.06*sin(k));if(t.direct.length&&wid!==7&&wid!==8&&wid!==10)boltShards(u,22+slot,.68+.27*power,C,.64*flash,hit*.88,.3)}
     }
    })
   }

 }
 const awakeForm=slot===7||opts.awake,paired=k===910&&opts.pair,expTower=wid===13&&!!opts.evolved;
 const sealIndex=paired?19:k===1508&&!awakeForm?20:wid===3&&!awakeForm?17:expTower?18:wid;
 const appearance=awakeForm?formLive:slot===10?glow*(.27+.41*rel):[205,305,405,506,608,705,803,806,910,1006,1108,1205,1309,1410,1508,1609].includes(k)?glow*(k===1508?.77:.39)*(.4+.6*rel):0;
 function flyingBlade(a,b,width,op,c=C){
   const axis=unit(sub(b,a)),up=unit(cross(axis,view)),g=mix(a,b,.218),lo=mix(a,b,.153),left=add(g,mul(up,width)),right=sub(g,mul(up,width));
   const tip1=add(mix(g,b,.83),mul(up,width*.43)),tip2=sub(mix(g,b,.83),mul(up,width*.43));
   plane([left,tip1,b,g],c,.51*op);plane([right,tip2,b,g],pigment,.64*op);line([left,tip1,b,tip2,right],B,.011,op,.84);
   line([mix(g,b,.09),b],white,.009,op*.97);ray(a,g,c,width*.52,op);
   line([add(g,mul(up,width*2.61)),lo,sub(g,mul(up,width*2.61))],B,.022,.83*op,.83);
   mark(g,c,width*4,.63*op)
 }
 function petals3(o,n,sz,loft,phase0,op,clr=C,vertical=false){
   whole(n,(i,f)=>{
    let q=phase0+i/n*T,scale=(1+.086*sin(i*2.48+tm*.35))*sz,
     v=vertical?point(o,.37*cos(q)*scale,sin(q)*scale,.94*cos(q)*scale):flat(o,scale,q,loft+.19*scale*sin(q*3+tm*.19)),
     m=vertical?point(mix(o,v,.32),.19*scale,.05,-.07):point(mix(o,v,.37),cos(q)*.28*sz,.29*scale,-sin(q)*.28*sz),
     c=i%3===1?B:clr,points=bent(o,m,point(mix(o,v,.72),-.19*sin(q)*sz,.16*scale,.09),v,11);
    silk(points,sz*(n>16?.038:.089),c,op,i);
    if(!(i%3))mark(v,B,sz*.098,.56*op)
   })
 }
 function angelWing(root,span,tilt,pair,fold,op,cc=gold){
   for(let sign of [-1,1]){
     let turn=tilt+.10*sin(tm*.21+pair*.67),widen=.81+.13*cos(tm*.23+pair*.6),len0=span*fold;
     const out=(d,h,fr)=>point(root,sign*d*widen,h,sign*d*.64-fr);
     let shoulder=out(.36*len0,len0*(turn*.72+.29),.22*len0),end=out(len0,len0*turn,.33*len0),axis=bent(root,shoulder,out(len0*.64,len0*turn,.25*len0),end);
     shadowLine(axis,cc,.024,op,B);
     whole(12,(i,f)=>{
       let g=axis[2+Math.round(f*11)],v=out(len0*(.26+.84*f),len0*(turn*(.48+.52*f)-.57*(1-f)),len0*(.19+.28*f));
       let md=point(mix(g,v,.54),-.056*sign,-.086,.078);
       silk(bent(g,md,md,v,9),.038*span,i%3?cc:B,op*(.63+.26*f),i);
       if(i%4===2)ensign(v,.049,cc,.75*op,.18)
     })
   }
 }
 function scaledCoil(o,r,ht,loops,op,cc,dragon=false){
   let spine=table(42,(f,i)=>{
    let q=(1-f)*T*loops+tm*.093+PI*.43,
     rr=(.54+.52*sin(PI*f))*(1-.57*f)*r;
    return flat(o,rr,q,ht*(.05+.93*f)+.094*sin(3*q+tm*.19))
   });
   silk(spine,.12*r,cc,op,3,2);
   spine.forEach((p,i)=>{
    let n=i/42,q=tm*.093+PI*.43+T*loops*(1-n);
    if(i>2&&i<40){
     let ray0=point(p,.082*cos(q),.014,-.082*sin(q)),tip=flat(p,.12+.06*sin(i*1.57),q,dragon?.17:.07);
     feather(ray0,tip,.043,i%3?cc:B,.77*op);if(!(i%3))line([p,spine[i+1]],B,.014,.91*op)
    }
   });
   const h=spine.at(-1),sn=point(h,0,-.08,.43);
   for(let i of [-1,1]){
     let g=point(h,.13*i,.12,.04);
     feather(g,point(h,.25*i,dragon?.38:.08,-.11),.077,cc,op);
     feather(g,sn,.104,cc,.91*op);mark(point(h,.13*i,.037,.21),edgeColor,.113,.83*op);
     if(dragon)hair(sn,point(h,.76*i,.12,.72),[.23*i,-.36,.31],[-.05,.26,.007],.019,cc,op,i);
     else feather(sn,point(sn,.073*i,-.19,.04),.04,B,op)
   }
   if(dragon)bolt(sn,point(sn,0,-.33,.32),.047,B,.79*op,k,5,.009)
 }
 function spiderLegs(hip,rad,op,forward=false){
   // 四对三节附肢，不由攻击范围下推数量。
   for(let side of [-1,1])whole(4,(i,f)=>{
    const progress=sin(tm*.38+i*PI+side*1.6),z=(f-.5)*2.36,
      root=point(hip,side*.19,-.21,z*.18-.18),
      a0=point(root,side*.42,.24+progress*.035,z*.32),
      mid=point(a0,side*rad*(.55+.19*sin(PI*f)),.31+.28*f+.134*progress,z*.63),
      foot=point(floor(mid),side*rad*.29,.035+.24*max(0,progress),z*.43+(forward&&i===3?.69:.1));
    feather(root,a0,.118,'#932FB8',op);feather(a0,mid,.088,C,op);
    feather(mid,foot,.073,i%2?'#C94EFC':B,op);
    shadowLine([a0,mid],pigment,.021,.86*op,edgeColor);
    mark(mid,C,.128,.79*op);if(foot[1]<.08)mark(foot,edgeColor,.23,.61*op,.27)
   });
   let belly=point(hip,0,-.18,-.36);mark(belly,'#8B1EC6',.56,.96*op);
   for(let l of [-1,1])whole(4,(i,f)=>{let g=point(hip,l*(.24-.08*f),f*.49,-.31+.18*f),q=point(g,.06*l,.135,.34);feather(g,q,.073,C,op);line([g,q],B,.016,op*.82)})
 }
 function spectralHand(o,hand,height,op,cc=C,twist=0){
   const wrist=point(o,0,.11,0),p=point(o,.18*hand,.52*height,.16),
   handTop=point(p,.084*hand,.26*height,.12);
   hair(wrist,handTop,[.21*hand,0,.21],[-.28*hand,.01,-.22],height*.169,cc,op);
   whole(5,(i,f)=>{
    const tail=(f-.5)*height,palm=point(p,tail*.18,0,tail*.35),
    a=point(handTop,.17*tail,(1-abs(f-.48))*.18*height,.55*tail),
    b=point(a,.16*hand,.12*height,.123*twist),
    nail=point(b,.069*hand,-.16*height,.19*twist+.063);
    feather(palm,a,.063*height,cc,op);feather(a,b,.047*height,B,.89*op);feather(b,nail,.032*height,cc,op);
    line([palm,a,b,nail],B,.008,op,.6)
   })
 }
 function palace(o,levels,h,size,op){
   const h0=h/levels;
   whole(levels,(n,f)=>{
    let floor0=point(o,0,n*h0+.028*sin(tm*.16+n*.37)),d=size*(1-f*.56),cc=rainbow[n],spin=.39+tm*.026;
    const ring0=table(8,u=>flat(floor0,d*.62,u*T+spin)),rim=table(8,u=>flat(floor0,d,u*T+spin,h0*.61)),rim2=table(8,u=>flat(floor0,d*.47,u*T+spin,h0*.91));
    line(ring0,cc,.012,op);line(rim,gold,.016,op,.57);
    whole(8,i=>{
     let mi=mix(rim[i],rim[i+1],.5),low=point(mi,0,-.179*h0);
     plane([rim[i],low,rim[i+1],rim2[i+1],rim2[i]],cc,.24*op);
     line([rim[i],low,rim[i+1]],B,.011,op*.93,.45);line([ring0[i],rim2[i]],cc,.014,.96*op);
     if(!(i%2)){let bell=point(rim[i],.032*sin(tm*.47+i),-h0*.31,0);ray(rim[i],bell,cc,.01,op);spark(bell,.026,gold,op)}
    });
    mark(point(floor0,0,h0*.5),cc,d*.88,.29*op,.56)
   });
   const apex=point(o,0,h);spire(apex,point(apex,0,.23),.067,gold,op,6);ensign(point(apex,0,.23),.109,gold,op,.003)
 }
 function awakening(){
   if(formLive<=.002)return;
   const act=formLive,alpha=act*(slot===7?.96:.68),turn=tm*.105,still=sin(turn),dz=.096*still;
   blend('screen',alpha,()=>{
    // 地面、近身、法相为不同深度的演出。
    switch(wid){
     case 1:{
       const d=unit(sub(F,G)),end=add(G,mul(d,1.32));shadowLine([G,end],pigment,.108,.67,gold);
       for(let n of [-1,1]){const e=point(end,0,0,n*.47);feather(point(end,.041,0,0),e,.33,pigment,.77);
        whole(3,i=>{let h=point(e,0,0,-n*.06*i);line(table(8,f=>point(h,.318*cos(f*T),.279*sin(f*T),0)),gold,.019,.9,.65)})}
       whole(8,n=>{let q=T*n/8+PI/8;auraCrack(flat(O,.52,q),flat(O,1.59+.09*still,q),n)});break}
     case 2:scaledCoil(O,1.21,1.94,1.11,.81,C,true);
       for(let i of [-1,1])bolt(point(P,i*.19),point(P,i*.73,.14+dz,.43),.093,C,.83,i+2,9,.019);break;
     case 3:{
       let heart=point(P,0,0,-.25);whole(7,(i,f)=>{let off=(f-.5)*2,v=point(heart,off*1.31,.55+(.64-.57*off*off)+.069*sin(i+turn),off*.75);
        let path=hair(heart,v,[off*.03,-.08,.16],[.19*off,.35,-.21],.036,'#FB642C',.86,i);
        feather(v,point(v,.129*off,.118,.16),.056,B,.9);mark(v,edgeColor,.13,.65)});
       for(let sign of [-1,1])whole(3,(i,f)=>{let v=point(O,sign*(1.44+.38*f),.36+dz*f,-.43-i*.19);hair(P,v,[.17*sign,-.119,-.39],[1.4*sign,-1.35,.12],.094,i%2?C:edgeColor,.8,i)});break}
     case 4:{
       for(let n of [-1,1]){let paw=point(O,n*.49,.04,.54+.179*sin(turn*3+n*1.6));for(let h=0;h<3;h++){let b=point(paw,(h-1)*.11,0);hair(point(P,n*.27,(h-1)*.094,.12),point(b,0,0,.42),[n*.69,-.22,.09],[n*.14,-.23,.13],.033,C,.76,h);mark(b,gold,.106,.78)}}
       break}
     case 5:{
       // 七枚副剑在路径末端归匣，后续贴背。
       const lock=slot===7?phase(tm,a-.3,a+3):1;
       if(slot===7&&first>=0&&first<6)flyingBlade([0,.99,-.37],point(F,0,0,.16),.19,(1-phase(first,1,5))*.83,B);
       whole(7,(n,f)=>{let d=(f-.5)*2,root=point(j.hip,d*.18,.043,-.39),end=point(root,d*1.06,1.05+.51*(1-d*d)+.075*sin(.23*tm+n),d*.62-.217);
       flyingBlade(root,end,.048,.85*lock,C)});break}
     case 6:whole(3,(n,f)=>angelWing(point(P,0,.12-f*.34,-.12),[1.34,1.86,1.13][n],[.83,.17,-.41][n],n,act,.81,C));break;
     case 7:{
      whole(10,(n,f)=>{let q=turn*.3+n*.62831,e=flat(O,.81+.39*cos(n),q,1.12+1.1*rand(n+2)+.136*sin(n+turn)),ii=flat(O,.28,q,.83);
       let rib=bent(O,ii,point(e,-.20*cos(q),.51,.13*sin(q)),e);silk(rib,.124,n%2?blue:'#27BDFF',.87,n);line(rib,'#FFE683',.011,.91,.47)});
       shadowLine([j.footL,j.hip,P,j.head],'#29B5FF',.036,.83,gold);break}
     case 8:scaledCoil(O,1.49,1.24,2.09,.84,C,false);for(let i of [-1,1])hair(point(P,i*.19,.13,0),point(O,i*1.47,.05,.03),[.36*i,0,.57],[-.037*i,-.63,-.27],.074,'#B645FB',.76);break;
     case 9:{
      let origin=point(j.hip,.05,-.09,-.03),e=point(O,.57,.96+.56*still,-1.35+dz);silk(bent(origin,point(origin,0,-.78,-.78),point(e,-.42,.53,.06),e),.076,pigment,.89,4,2);
      for(let n of [-1,1]){let ear=point(j.head,n*.136,.17);feather(ear,point(ear,n*.105,.183,.035),.094,B,.97)}break}
     case 10:petals3(point(P,0,-.1,-.29),22,1.18,.226,turn*.44,.74,'#BF68FA',true);petals3(O,16,1.47,.25,-turn*.52,.62,'#F793EA');break;
     case 11:spiderLegs(j.hip,1.17,1,first<3);break;
     case 12:for(let i of [-1,1])spectralHand(point(O,i*1.12,0,-.13+i*.34),i,1.18+.19*sin(i+turn),.7,C,-i);
       whole(9,(i,f)=>{let p=point(j.hip,.123*sin(i),.14*f,0),v=flat(O,1.42,i*.68+.46,.044);hair(p,v,[.15,.02,.19],[-.39,.27*sin(i+turn),.14],.049,'#A89BFF',.66,i)});break;
     case 13:whole(expTower?9:7,n=>{let z=flat(L,.092,n*.75,.17+.075*n);mark(z,rainbow[n],.103,.8)});break;
     case 14:{
       const flower0=point(P,0,.17,-.22);petals3(O,9,1.56,.23,turn*.42,.69,rosy);
       whole(9,(i,f)=>{let end=flat(flower0,.44,i*T/9+turn*.45,.32+.24*sin(f*PI));curve(flower0,end,[0,.14,0],gold,.015,.81);spark(end,.05,B,.88)});break}
     case 15:{
       for(let sign of [-1,1]){let clamp=point(P,sign*.84,.23,.15*sign);panel(point(clamp,0,-.36),.29,.74,.76,gold,.79);
       let src=point(clamp,-.099,0,-.16),end=point(clamp,.099,0,.16);hair(src,end,[0,-.14,0],[0,-.14,0],.089,'#FF9445',.91);ensign(end,.095,gold,.91,sign*.55)}
       break}
     case 16:{
       for(let sign of [-1,1]){let st=point(j.head,sign*.085,.09,-.028),end=point(st,sign*.21,.46+dz,-.34+.082*still);hair(st,end,[0,.23,.19],[.061*sign,.05,0],.058,rosy,.98);
         whole(3,(i,f)=>{let p=point(O,sign*(.4+.5*f),.044,-.46-i*.29);mark(p,rosy,.11,.71,.34);line([p,point(p,.009,.066,-.19)],B,.013,.74)})}break}
    }
   });
 }
 function auraCrack(a,b,n){let v=bolt(a,b,.047,gold,.63,n+27,6,.014);let z=point(v[4],.18,.28+.15*sin(tm*.21+n),-.17);feather(v[4],z,.039,pigment,.74)}
 function lasting(){
   let op=formLive*.66;
   if(wid===7||wid===6||wid===12||wid===11){
    for(let f of ['R','L']){let arm=[j['arm'+f],j['elbow'+f],j['palm'+f]],leg=[j.hip,j['knee'+f],j['foot'+f]];
      let cc=wid===7?'#57B5FF':C;
      shadowLine(arm,cc,.056,op,wid===7?gold:B);
      if(wid!==11)shadowLine(leg,cc,.039,op,B)}
   }
   if(wid===5){shadowLine([G,F],C,.139,op);ensign(F,.14,B,.66*formLive,.41)}
   if(wid===1){let n=unit(sub(F,G)),v=add(G,mul(n,1.32));line([G,v],gold,.013,op,.7)}
   const b=point(O,0,.02);let edge=flat(b,.94,tm*.22,.025);mark(edge,edgeColor,.23,.32*formLive,.24)
 }

  // 二次演出。每个槽位独立指定空间粒子、冲击、材料变化和散场。
 const on=first>=0,lit=boosted,cut=bound(.069+rel*.931),linger=phase(tm,0,t.wind)*(1-phase(tm,t.last+1,t.rest)),
  drift=tm*.144,roll=drift+hit*.86,kick2=bound(age/5),z0=O[2],targetMark=miss?aim:H0,frm=wid+20,
  fight=age>=0?1-.46*phase(age,.2,5):.65*rel,steer=max(.16,rel),hotpt=mix(pAnchor,targetMark,cut),
  glowUp=glow*max(.14,rel),rim=lit*(1-phase(tm,t.last+.65,t.rest+.6)),lastPop=t.last===now;
 const hue2=wid===10?'#C863FA':edgeColor,china='#0F4AD3',lilac='#C752FF',ice='#60CFFF',melt='#FD6815';
 function fanDarts(ori,count,range,half,level,amount,c=C){
   whole(count,(i,f)=>{let theta=(f*2-1)*half,r=range*(.63+.38*sin(f*PI))*amount,
    p=flat(ori,r,theta,level+sin(f*PI)*.42),q=flat(ori,r*(.42+.27*rand(i+8)),theta,.036);
    feather(q,p,.033+.049*rand(i+11),i%4===0?B:c,.82);mark(p,c,.085,.61)})
 }
 function sweepTrim(o,sz,phi,lo,hi,dip,cc=C,op=1){
   const ribbon=(b,dist)=>table(36,f=>{const q=phi+(hi-lo)*f+lo;return flat(o,sz+dist,q,b+dip*sin(q*1.38)+.23*sin(f*PI))});
   const line0=ribbon(0,0);
   silk(line0,.123*sz,cc,op,6,2);shadowLine(line0,cc,.042,op,B);
   for(let n=0;n<4;n++)line(ribbon((n-1)*.041,(n-1)*.056).slice(n*3,30+n),n%2?edgeColor:cc,.006,.64*op);
   whole(18,(n,f)=>{let p=line0[1+n*2],q=point(p,(rand(n+2)-.44)*.31,(rand(n+12)-.44)*.29,-.074*rand(n+3));line([p,q],n%3?cc:B,.009,op*.63)});
   ensign(line0[21],.135,cc,.88*op,phi)
 }
 function particles(o,count,sz,cc,op=1,gravity=1,radial=true){
  whole(count,(i,f)=>{
    let seed=i*2.13+k+.241*hit,ls=rand(seed+3.3),q=T*rand(seed+9),
      age0=age>=0?min(1,.22+age*.12+.23*rand(seed+17)):.084*cut,
      u=age0*ls,rr=sz*age0*(.38+.66*ls),
      h=sz*(age0*(.41+1.35*ls)-gravity*age0**2*1.67),
      p=flat(o,rr,q,h),e=flat(o,rr*.87,q,h-.077*(1-age0*gravity*2));
    if(p[1]<0)return;
    if(radial&&i%6===1){spire(p,point(p,.03,.062+.13*ls,0),.028+.024*ls,cc,op,3);return}
    line([e,p],i%4?cc:B,.005+.015*ls,op*(.47+.52*ls));if(i%5===0)mark(p,cc,.074,.46*op)
  })
 }
 function rune(o,n,r,c=C,op=1,theta=drift*.38,level=.018){
   let v=point(o,0,level),path=table(n,f=>flat(v,r,theta+T*f));
   line(path,c,.017,op,.68);
   whole(n,(i,f)=>{
    let angle=theta+i*T/n,g=path[i],z=flat(v,r*1.16,angle);
    line([flat(v,r*.89,angle-.13),z,flat(v,r*.89,angle+.13)],i%3?c:B,.013,.77*op);
    line([flat(v,r*.74,angle-.076),g,flat(v,r*.74,angle+.076)],B,.009,.65*op);mark(g,c,.114,.66*op);
    for(let j=0;j<6;j++){let q=angle+T/n*(.19+.098*j);line([flat(v,r*.956,q),flat(v,r*(j%3?.993:1.05),q)],c,.007,.8*op)}
   });
   circle(v,r*.81,c,.71*op,.009);circle(v,r*1.047,B,.51*op,.007)
 }
 function inlay(o,count,span,ht,c,op=1,ang=0){
   whole(count,(n,f)=>{
    let a=ang+n*T/count,s1=.89*PI/count,bot=flat(o,span,a,ht*.03),top=point(flat(o,.78*span,a),0,ht),
      p=flat(o,span,a-s1,.42*ht),q=flat(o,span,a+s1,.42*ht),m=point(mix(top,bot,.52),.03,.098,0);
    plane([bot,p,top,m],c,op*.11);plane([bot,q,top,m],c,.23*op);
    line([p,top,q,bot,p],n%3?c:B,.014,.92*op,.68);line([bot,m,top],edgeColor,.009,.8*op);spark(m,.057,B,.93*op,ang)
   })
 }
 function traceBeam(u,v,r,c,op=1,coils=2.3,amount=3){
   const axis=unit(sub(v,u)),up=unit(cross(axis,view)),side=cross(axis,up);
   whole(amount,(n,f0)=>{
     let seed=f0*4.8,q=seed+drift*(n%2?1:-1)*2.07;
     let ps=table(31,f=>{let an=q+f*T*(coils+n*.026),rr=r*(.25+pow(sin(f*PI),.57)*(.75+n*.06));return add(mix(u,v,f),add(mul(up,rr*cos(an)),mul(side,rr*.97*sin(an))))});
     if(n%2)line(ps,n%3?c:B,.014,.65*op,.57);else silk(ps,r*.19,n%3?c:edgeColor,.9*op,n);
     let z=ps[Math.floor(4+((tm*2.7+n*8)%23))];mark(z,n%3?c:B,r*.41,.67*op)
   });
   shadowLine([u,v],c,r*.26,op);bloomTrail(mix(u,v,.65),u,r>.175?c:B,.26,op)
 }
 function tear(a0,b0,n,width,delta=0){
  let center=point(mix(a0,b0,.52),.08,.1,0),up=unit(cross(view,sub(b0,a0)));
  const w0=add(center,mul(up,width)),w1=sub(center,mul(up,width));
  blend('source-over',.93,()=>plane([a0,w0,b0,w1],'#020319',.91));
  for(let i of [-1,1]){let side=add(center,mul(up,width*i));shadowLine([a0,side,b0],n,.027,.96,B);
   for(let j=0;j<4;j++){
    let mix0=mix(a0,b0,.26+.14*j),z=add(mix0,mul(up,(.87+.38*rand(4+j))*i*width));bolt(z,add(z,mul(up,i*(width*.8+.15*rand(8+j)))),.034,n,.68,j+delta,5,.011)
   }}
 }
 function shower(at,n,h,spread,c=C,vertical=false){
   whole(n,(i,f)=>{
    let q=i*2.3999,tt=(rand(i+1)+tm*.071)%1,r=spread*sqrt(rand(i*4.1+3));
    let p=flat(at,r,q,h*(vertical?tt:1-tt)),d=point(p,.065*sin(q+tt),vertical?-.38:.4,-.09);
    line([p,d],i%3?c:B,.006+.012*(1-tt),.87*sin(tt*PI),.49);
    if(!(i%5))feather(d,p,.039,c,.89*sin(tt*PI));if(!(i%3))mark(p,c,.118,.69*sin(tt*PI))
   })
 }
 function orbitArc(o,r,h,angle,len0,c=C,op=1,ratio=1,thick=.046){
   let x=table(28,f=>flat(o,r*(.94+.08*f),angle+len0*f,h+sin(f*PI)*ratio*.52));
   silk(x,thick,c,op,angle,2);line(x,c,.013,.48*op,.63);
   let p=x[15];mark(p,c,.19,.46*op)
 }
 function waveCut(begin,end,op){
   let seed=1;const water=(v,d,q)=>{
    const flow=sin(v*PI),wave=sin(v*7.6+drift*.62+q*.44),r=(.41+.79*q)*flow,
     y=(.036+1.11*pow(q,2.2))*(.71+.28*wave)+.24*sin(v*2.4*PI-q*.24);
    return point(mix(begin,end,v),d*(.13+q*.72+kick2*.27)*flow,flow*(y*(d===-1?1.56:-.96)+.08*sin(q*16+v*4)),.175*q*sin(v*8.2-q)+d*.12*sin(q*4))
   };
   for(let d of [-1,1])for(let m=0;m<16;m++){
     let f=m/15,path=table(31,v=>water(v,d,f));
     line(path,m%7?china:ice,.009+.025*f,.56*op);
     if(m===15||m===12){for(let j=0;j<580;j++){
       let v=Dust.random(++seed),w=Dust.random(seed+99), life=(w+.056*tm)%1,origin=water(v,d,f);
       let loft=sin(v*PI)*(.34+.39*Dust.random(seed+219))*sin(life*PI);
       let pt=point(origin,d*life*.21,d===-1?loft:-loft*.72,.71*life*life);

       write([pt],j%3?'#65ADFD':'#CEFBFF',w>.91?.037:.021,(1-life)*.94*op*ctx.globalAlpha,1)
     }}
   }
 }
 function jianQi(){
   const axis=point(aim,0,.04,.41),top=point(O,0,.92),v=point(P,0,.03,.03);
   switch(slot){
    case 1:{
     // 强化银蓝月刃，所有弧在同一扇面下朝右收锋。
     let m=point(P,0,-.22,-.026),radius=1.08+.62*cut;
     sweepTrim(m,radius,.1*(1-e),-1.25,.83,.095,china,.96);
     if(on){let t=point(m,0,.18,.74);
     const pic=bent(point(m,0,-.37,-.84),point(m,-1.83,-.43,.41),point(m,-1.26,.61,2.9),point(m,.52,1.19,1.32),54);
     silk(pic,.22,china,.96,2,2);shadowLine(pic,ice,.033,.97,B);
     for(let i=1;i<11;i++)line(pic.slice(i*2,54-i).map((p,g)=>point(p,.021*i,-.017*i,.01*i*sin(g*PI/54))),i%3?china:ice,.014,.68);
     sweepTrim(m,radius+.128,.07,-1.07,.61,.155,ice,.57);particles(Tg,28,1.08,ice,.75,.46)}
     break}
    case 2:{
     if(!on){for(let n=0;n<9;n++){let u=flat(G,.72-.35*cut,n*T/9+roll,.41*sin(n*2.4+roll));hair(u,G,[0,.096,.12],[.11,-.14,-.12],.016,ice,.84,n)}ensign(G,.11+.08*cut,ice,.99,.02);break}
     let begin=point(G,0,.01,-.06);
     waveCut(begin,axis,lit);bloomTrail(mix(begin,axis,.57),begin,ice,.347,lit);
     for(let l of [-1,1])whole(6,(n,f)=>{
       let path=table(27,g=>{let ang=(g*PI),width=(.21+.49*f+.11*kick2)*sin(ang)**.74;
         return point(mix(begin,axis,g),l*width*.73,l*(width*(1+.108*sin(g*T*2.5+drift+n*.23))),.028*f)
       });if(n%3)silk(path,.027,n%2?ice:china,.72,n);else line(path,B,.011,.66);
       let i1=9+2*n;feather(path[i1],point(path[i1],-.066*l,l*(.078+.11*kick2),.127),.022,C,.86)
     });
     break}
    case 3:{
     let u=point(Tg,0,.035,-.07),h=point(u,.12,2.48*cut,.34);
     let path=bent(point(G,0,-.21,.11),point(u,0,-.14,-.65),point(u,.11,-.03,.7),h);
     silk(path,.155,china,.94,3,2);shadowLine(path,ice,.035,.86);flyingBlade(u,h,.065,.92,ice);
     if(on)particles(u,69,1.48,ice,.81,.32);break}
    case 4:{
     if(on)shower(O,57,1.51,1.66,ice,true);
     rune(O,7,1.79,ice,.78,.17);
     whole(7,n=>{let theta=.17+n*T/7,ft=flat(O,1.72,theta,.018),g=flat(O,2.01,theta,1.32+(.65-rel*.65)+.11*sin(drift+n));
      flyingBlade(g,ft,.069,.87);if(on){let h=flat(O,1.72,theta+T*3/7,.05);shadowLine([ft,h],china,.024,.82,C);particles(ft,9,.58,C,.72,.24)}});break}
    case 5:{
     whole(4,n=>{let q=T*n/4,op=lit*.75;
      let h=flat(O,1.87*cut,q);auraIce(O,h,n,op);let u=point(h,0,.78+.14*sin(drift+n),0);
      if(on){flyingBlade(u,h,.045,.9);particles(h,16,.92,blue,.76,.56)}
     });break}
    case 6:{
     let fixed=point(Tg,.069,1.69,-.27);shower(point(Tg,0,.4),65,2.48,1.22,ice);
     whole(6,(row,f)=>{
      let dist=row-hit,timing=ind(row),h=2.82-.34*abs(f-.5),z=Tg[2]-.97+1.63*f;
      if(dist<-1)return;
      whole(5,(i,g)=>{
        let down=phase(tm,t.direct[row]-1.98,t.direct[row]),p0=[(g-.5)*1.65,h+.43*sin(g*PI)-.19,(z-.62)],q=[(g-.5)*1.38,.03,z+.013*i],
         tip=mix(p0,q,down),tail=point(tip,0,.78+.24*g,-.19);
        flyingBlade(tail,tip,.034,dist>0?.26:.87*timing,i%2?ice:B);
        if(timing>.1){shadowLine([p0,tip],china,.029,timing*.78,C);mark(tip,C,.153,timing)}
      })
     });break}
    case 7:if(on){for(let side of [-1,1])hair(point(base,side*.14,.69),point(F,side*.11,.03,.09),[side*.29,.13,.13],[side*.32,-.15,.09],.067,ice,.86,2)}break;
    case 8:{
     let b=point(O,0,.66,1.54);waveCut(point(F,0,.21),point(Tg,0,.4,.51),lit);
     whole(2,i=>{let d=i?-1:1;whole(7,(n,g)=>{
       let p=flat(O,2.67*cut,d*(.24+.68*g),0),x=point(p,d*.2,.32+.38*rand(n+4)*sin(g*PI),.03);
       spire(p,x,.124,'#538DCA',.78,5);hair(floor(F),x,[d*.24,.05,.11],[d*.38,.23,.21],.038,ice,.81,n)
     })});break}
    case 9:{
     let dir=hit?-1:1,u=point(top,0,-.66*dir,-.37),v=point(axis,0,.91*dir,.14),q=mix(u,v,cut);
     tear(u,q,'#88A1FF',.166);
     if(hit){let d=point(top,0,-.57,-.14),e=point(axis,0,.86,0);shadowLine([d,e],china,.046,.82,C);silk([d,mix(d,e,.26),mix(d,e,.63),e],.137,ice,.93,3);bloomTrail(targetMark,d,B,.19,.83)}
     if(!miss&&on)boltShards(targetMark,37,.94,hit?white:'#778BED',.84,hit,.55);break}
    case 10:{
     const ext=2.04;
     rune(O,4,ext*1.28,china,.86,.25*PI);
     // 四道剑幕位于四个真实朝向。远景低亮，轮到的剑幕落刃。
     for(let m=0;m<4;m++){
      const q=m*PI/2,current=m===hit,tint=m>hit?.43:current?.94:.24,fall=phase(tm,t.direct[m]-2.31,t.direct[m]+.33),
       d0=ext+.33-.35*fall,b=flat(O,d0,q,.032);
      let midH=point(b,0,1.46+.29*(1-fall));
      if(current&&on)shower(b,82,2.7,1.13,ice);
      whole(9,(n,f)=>{
       const x=(f-.5)*2.56,hl=2.67-.71*abs(2*f-1),h=point(b,x*cos(q),.11+.76*(1-fall)+.05*cos(n+drift),-x*sin(q)),e=point(h,0,hl,-.03);
       if(n%2===0){flyingBlade(e,h,n===4?.087:.046,tint,n===4?white:'#79BDFF');if(current&&on)mark(h,C,.24,flash*.69)}
       else if(current||m>hit){line([e,h],C,.013,tint*.49,.75)}
      });
      if(current&&on)shadowLine([point(b,-1.2*cos(q),0,1.2*sin(q)),point(b,1.2*cos(q),0,-1.2*sin(q))],china,.043,.96,C)
     }
     whole(3,i=>orbitArc(O,2+.12*i,.11+.11*i,drift+i*T/3,1.81,ice,.8,.34,.047));break}
   }
 }
 function auraIce(o,h,n,op){
   const path=bolt(o,h,.104,china,.31+.47*op,n+19,8,.048);line(path,C,.014,.97,.61);
   for(let i of [3,5])bolt(path[i],point(path[i],.18*cos(n),.02,.195*sin(n)),.056,ice,.84,n+i*4,5,.014)
 }

 // 以世界坐标为输入的发射器。光点只记录颜色、位置、相位和寿命。没有击中回调。
 function mistPoint(p,hue,energy,size=1){

   write([p],hue,size*.022,energy*ctx.globalAlpha,1)
 }
 function stream(path,n,hue,op=1,d=.042,rate=.076,jewel=B,seed=1){
   if(op<.005)return;
   let loop=tm*rate,len1=path.length-1,idx0=codeSeed+seed*2731;
   let total=n*Dust.density,inv=1/max(.5,Dust.density);
   for(let i=0;i<total;i++){
    let id=i*17+idx0,q=(Dust.random(id)+1000+loop)%1,j0=min(len1-1,Math.floor(q*len1)),g=q*len1-j0,u=path[j0],v=path[j0+1],
     r=(.09+Dust.random(id+2)**1.75)*d*(.43+sin(q*PI)),a=6.283*Dust.random(id+3)+drift*1.42+q*5.2,
     energy=op*(.34+.66*sin(q*PI))*(.29+.74*Dust.random(id+4))*sqrt(inv),
     x=u[0]+g*(v[0]-u[0])+r*cos(a),y=u[1]+g*(v[1]-u[1])+r*sin(a),z=u[2]+g*(v[2]-u[2])+.46*r*cos(a*1.85);
    mistPoint([x,y,z],i%8===1?jewel:hue,energy,i%27?1:1.72)
   }
 }
 function gust(u,v,offset,c=C,op=1,r=.078,energy=480,rate=.057){
   let pts=table(31,f=>add(mix(u,v,f),mul(offset,sin(f*PI))));
   stream(pts,energy,c,op,r,rate,B,energy+Math.round(offset[0]*29));
   return pts
 }
 function plume(base,h,wide,lean,col=flameRed,rate=.046,n=1740,op=1,twirl=1){
   if(op<=.005)return;
   for(let i=0;i<n*Dust.density;i++){
    let id=i*29+codeSeed,life=(Dust.random(id)+tm*rate*(.61+.45*Dust.random(id+5)))%1,fang=Dust.random(id+9),
     r0=(.11+fang*.89)*wide,a=2.3999632*i+twirl*(life*6.89+drift),
     f=life*(.62+.41*sin(i*1.373)),outer=r0*(.36+.81*cos(4.9*life+fang)),
     y=h*life*(.59+.46*fang),x=outer*sin(a)+lean*y,z=outer*cos(a)+.086*life*sin(i+tm*.27);
    mistPoint(point(base,x,y,z),life<.29?i%2?gold:edgeColor:i%7?col:B,op*(.38+.67*fang)*(1-life**1.62),i%21===0?1.71:1)
   }
 }
 function sphere(o,r,hue,n,op,shape=[1,1,1],spin=drift){
   for(let i=0;i<n*Dust.density;i++){
    let x=i*47+k,lat=Dust.random(x)*2-1,h=sqrt(max(0,1-lat*lat)),q=2.39996*i+spin*(.58+.35*lat),
     rr=r*(.369+.631*Dust.random(x+1)**.24)*(.961+.063*sin(drift*2.6+.13*i));
    mistPoint(point(o,cos(q)*rr*h*shape[0],rr*lat*shape[1],sin(q)*rr*h*shape[2]),i%10?i%3?hue:edgeColor:B,op*(.21+.67*h),i%11?1:1.38)
   }
 }
 function electric(u,v,n=3,amp=.168,bold=.04,op=1,seed0=4){
   for(let m=0;m<n;m++){
    let fr=n===1?0:m/(n-1)-.5,p=point(v,.24*fr,.21*fr,.27*fr);
    let wire=bolt(u,p,amp,china,op,11*m+seed0,17,bold);
    stream(wire,459,ice,.78*op,.061,.168,'#B998FF',m+k);
    whole(4,j=>{
     let t=wire[4+3*j],ww=bolt(t,point(t,(rand(j*m+2)-.5)*.71,.46*sin(11*m+3*j+drift),.29*cos(j*3.124+drift)),.059,j%2?ice:'#845DFF',op*.72,j+m+23,7,.016);
     if(!(j%2))bolt(ww[3],point(ww[5],.113,.091,-.11),.021,B,.81*op,j+k,5,.009)
    })
   }
 }
 function corona(o,r,n,c=C,op=1,tilt=0){
   whole(n,(i,f)=>{let q=T*i/n+tilt,p=flat(o,r,q),end=point(p,.156*sin(q),.34+.49*cos(i*4.13)**2,.17*cos(q));
     let path=bent(p,point(p,0,.14,.073),point(p,.147,.323,.029),end);
     stream(path,164,c,op,.069,.079,B,i);
     if(!(i%3))spire(p,end,.074,c,op*.8,3)
   })
 }
 function rosebud(o,span,n,hue,op=1,rotation=0,back=false){
   let depth=back?-1:1;
   for(let i=0;i<n;i++){
    const ang=rotation+T*i/n,r=span*(.862+.14*sin(i*4.883)),a=flat(o,.07*r,ang,.044),
     b=flat(o,r*.89,ang-.6,-.09*r*depth),c=flat(o,1.11*r,ang+.18,.41*depth*r),
     tip=flat(o,r,ang+.3,depth*(.27+.12*sin(drift+i))*r),p=bent(a,b,c,tip,14);
    silk(p,r*(n>11?.054:.102),i%3?hue:edgeColor,.86*op,i);stream(p,211,hue,op,r*.074,.053,B,i+1);
    if(i%2===0)mark(tip,hue,r*.124,.63*op)
   }
   sphere(o,.12*span,gold,229,op)
 }
 function maple(p,v,c,op,w=.1,n=406){
   let path=bent(p,point(mix(p,v,.26),w*.64,-.054,w),point(mix(p,v,.74),-.127,.17,w*.69),v);
   silk(path,w,c,op,5,2);stream(path,n,c,op,.52*w,.049,edgeColor,5);
   return path
 }
 function geyser(at,h,rad,hue,op=1,orient=1){
  whole(4,(i,f)=>{
    let track=table(39,g=>{let q=i*PI*.5+g*4.4+drift*.56,r=rad*(.46+.19*sin(g*PI)+.34*f);return flat(at,r,q,h*(orient<0?1-g:g))});
    silk(track,rad*.063,i%2?hue:edgeColor,op,i);stream(track,487,hue,op,rad*.072,.063,B,i)
  });
  shower(at,39,h,rad,hue,orient===1)
 }
 const flameRed='#FF2B0D',aubergine='#8A23EF',amber='#FF8A00',honey='#FFE678',coral='#FF4D6E',teal='#00D0BF',wind='#9CF2FF',magenta='#FB4EF8',amethyst='#AB55FF',shadow='#3635CE',mint='#4EF651',
   groundSelf=point(O,0,.05),midpoint=point(O,0,1.013),high=point(Tg,0,2.69,-.14),a0=point(Tg,0,.046),ab=point(Tg,0,.73),pulse0=on?min(1,.32+.9*flash):.28*cut,
   seat=ally?Tg:O,stem=point(L,0,.15),stageHot=point(P,0,.04,.14),act=on?1:.27+.64*rel;
 function layer(){
 switch(k){
 case 101:{
   let source=floor(F);if(!on){sphere(F,.34,melt,830,.73);break}
   whole(5,(i,f)=>{let p=flat(source,1.72+.27*sin(f*PI),(f-.5)*1.74);auraCrack(source,p,i);gust(source,p,[0,.119,.13],melt,.86,.109,367,.138);plume(p,.69,.22,0,flameRed,.079,375,.82)});
   particles(source,98,1.58,amber,.97,.91);break}
 case 102:{
   for(let l of [-1,1]){
    let x=point(P,l*(.61-.24*rel),-.57,.19);
    whole(5,(i,f)=>{let z=point(x,l*.079,f*.73,.146*cos(f*PI));sphere(z,.072,i%2?amber:gold,136,.88);
     gust(point(F,0,.03),z,[l*.33,.25,.044],amber,.64,.039,147,.068)});
    inlay(point(x,0,-.23),5,.23,.89,melt,.78,drift*.43)
   }break}
 case 103:{
   let ht=[.43,.95,.73][hit];sweepTrim(point(O,0,ht),1.46,drift,-1.82,1.3,[-.24,.51,-.47][hit],hit===2?gold:melt,.94);
   particles(F,74,1.36,melt,.87,1.4);if(hit===2)sphere(F,.436,amber,792,.7,[1.11,.82,1.37]);break}
 case 104:{
   whole(6,(i,f)=>{let x=flat(O,1.88,i*T/6);if(!on){gust(point(x,0,.89),F,[0,.42,.28],amber,.87,.104,483,.104)}else{let u=flat(O,.29,i*T/6);gust(u,x,[0,.37,.075],melt,.97,.187,508,.144);particles(x,18,.67,amber,.94)}});
   if(on){sphere(F,.43,gold,778,.92);orbitArc(O,1.64,.09,drift,T,melt,.89,.03,.058)}break}
 case 105:{
   whole(7,(i,f)=>{let rise=phase(tm,.71*i,a+i*.18)*(1-phase(tm,t.active+.57*(6-i),t.rest)),v=point(base,0,.061,.44+.53*i);
    const h=.17+.52*rise+.13*sin(i*3);for(let side of [-1,1]){
     let b=point(v,.44*side),e=point(b,.077*side,h,.18);
     gust(b,e,[.1,.19,.05],melt,rise,.105,194);spire(b,e,.157,amber,rise,4);line([b,point(b,0,0,.51)],gold,.032,rise)}
    if(rise>.5)particles(v,21,.77,melt,.79,1.3)
   });break}
 case 106:{
   whole(9,(i,f)=>{let g=i%3,z=[.15*(g-1),.12+.17*(g===1),.42+2.46*f],o=i>hit?.12:i===hit?1:.53;
    let tri=[point(z,-.24,0),point(z,0,.38,.13),point(z,.25,0),point(z,-.24,0)];
    stream(tri,412,g===1?melt:amber,o,.067,.15,B,i);if(i===hit&&on)particles(z,39,.83,melt,.71)
   });
   traceBeam(G,F,.17,amber,.83,1.4,3);break}
 case 107:if(on){rune(O,8,1.01,amber,.79,.39);particles(floor(F),38,.76,amber,.86)}break;
 case 108:{
   let fall0=phase(tm,t.wind,a),z=point(Tg,0,2.61-2.32*fall0);
   sphere(z,.45,amber,2219,.93);
   if(on){for(let l of [-1,1])gust(z,point(z,l*.79,.67,.57),[0,.44,.12],melt,lit,.19,651);
   particles(z,99,1.8,amber,.96,.86);boltShards(z,59,1.48,gold,pulse0,.37)}
   else traceBeam(high,z,.19,amber,.79,1.24,4);break}
 case 109:{
   whole(3,(n,f)=>{let a=point(base,0,0,1.16+n*1.15),rise=ind(n);if(rise>.021){
    for(let l of [-1,1]){let b=point(a,l*(.35+.54*rise)),v=point(b,l*(.28+n*.16),1.39+.41*n,-.17);
      spire(b,v,.34,amber,.81*rise,6);gust(a,v,[l*.21,.33,0],melt,rise,.29,833,.081)}
    particles(a,54,1.44,melt,rise)
   }});break}
 case 110:{
   for(let i=0;i<4;i++){let q=(i+.5)*PI/2,g=flat(Tg,1.24,q),v=point(mix(g,Tg,rel*.58),0,2.4-1.56*rel);gust(g,v,[0,.22,.25],amber,.89,.22,927);particles(g,49,1.54,gold,lit)}
   rune(Tg,4,1.61,gold,.86,PI*.25);if(on){plume(Tg,1.79,1.13,0,melt,.053,3270,.89);orbitArc(Tg,1.84,.04,drift,T,melt,.96,.16,.16)}break}
 case 201:{
   for(let l of [-1,0,1]){let b=point(targetMark,l*.211,.52*l,.11-.23*l);
    let g=point(j.elbowR,.077*l,.046*l);gust(g,mix(R,b,cut),[.296*l,.32+.206*l,.167],china,act,.069,714);
    electric(R,mix(R,b,cut),1,.069,.023,.9,l+4)}break}
 case 202:{
   let dest=hit?point(H0,1.44,.15,-.51):H0,origin=hit?H0:R;
   electric(origin,mix(origin,dest,cut),3,.149,.038,.97,hit+5);
   if(!miss&&on){sphere(dest,.326,china,1342,.68);whole(6,i=>bolt(flat(dest,.44,i*T/6,.08*sin(i*4)),dest,.061,ice,.83,i,8,.014))}break}
 case 203:{
   whole(3,(i,f)=>{let v=point(P,(f-.5)*.54,.78-.24*abs(2*f-1),-.47);maple(j.hip,v,china,.81,.096,428);electric(v,flat(O,1.23,i*2.094,.18),1,.117,.028,.68,i)});
   particles(P,79,.97,ice,.68,1.93);break}
 case 204:{
   for(let l of [-1,1])whole(3,(i,f)=>{let v=mix(l===1?R:L,l===1?j.armR:j.armL,f);inlay(point(v,0,-.16),6,.205,.37,china,.79,i*.43)});
   if(on)whole(6,i=>bolt(O,flat(O,1.39,i*T/6),.116,ice,.73,i,12,.023));break}
 case 205:{
   let v=point(R,0,.08,.36);for(let l of [-1,1])maple(R,point(v,l*.28,.33,-.09),ice,.94,.097);
   electric(v,mix(v,aim,cut),3,.179,.057,.9);traceBeam(v,mix(v,aim,cut),.121,china,.83,1.088,4);break}
 case 206:{
   whole(5,(i,f)=>{let p=flat(M,2.91,(f-.5)*1.34+.047*(hit-2),.19*sin(i*2.4));
    electric(M,mix(M,p,cut),1,.21,.031,.67,i+hit*4);if((hit+i)%3===0)gust(M,p,[.09,.23,.09],china,.68,.22,565)});
   sphere(M,.189,ice,442,.69);break}
 case 207:{let v=flat(P,.82,hit*PI*.5);electric(v,point(v,.073,-.71,.42),1,.152,.031,.81);break}
 case 208:{
   let source=point(high,.39*(hit-1),0,-.36),dest=flat(Tg,.34,hit*2.4);sphere(source,.57,china,1222,.78,[1.6,.28,1.2]);
   if(on){electric(source,dest,hit+1,.218,.057,.99,hit+2);if(hit===2)whole(6,i=>electric(dest,flat(Tg,1.15,i*1.049),1,.09,.028,.76,i+1))}break}
 case 209:{
   let end=mix(P,aim,cut);traceBeam(P,end,.24,china,.91,2.28,5);
   whole(15,(i,f)=>{let p=point(mix(P,end,f),.15*sin(8*f+drift),.25*sin(3*T*f+drift),0);circle(p,.158+.097*f,ice,.76,.016,1,13);if(i%3===2)bolt(p,point(p,.28,.36,.13),.067,B,.81,i)});
   sphere(end,.291,china,1033,.83);break}
 case 210:{
   rune(Tg,9,1.49,ice,.78,.1);whole(9,i=>{let v=flat(Tg,1.29,i*T/9,2.37+.17*sin(i+drift));
     if(i>=hit)sphere(v,.134,china,233,.84);if(i===hit&&on)electric(v,Tg,3,.228,.047,1,i);if(i===hit+1)bolt(v,point(v,0,-.61),.074,ice,.75,i)});
    sphere(Tg,.377,ice,568,.78);particles(Tg,48,1.46,china,.84);break}

 case 301:{
   let end=mix(M,aim,cut),d=unit(sub(end,M));
   for(let side of [-1,1])stream(table(37,f=>point(mix(M,end,f),side*.148*sin(4*PI*f+roll),side*.135*cos(4*PI*f+roll),0)),1712,flameRed,.9,.097,.115,gold,side+3);
   if(on)plume(targetMark,.71,.24,.08,amber,.092,887,.95);break}
 case 302:{
   for(let i=0;i<3;i++){let p=flat(Tg,1.1,i*T/3);gust(Tg,p,[0,.06,0],melt,.91,.061);if(on)plume(p,1.32,.28,.13,flameRed,.055,937,.91)}
   if(on){plume(Tg,3.04,.65,-.14,flameRed,.067,5379);geyser(Tg,2.38,.48,amber,.78)}break}
 case 303:{
   inlay(O,7,.82-.33*rel,1.68,'#FD7150',act,roll*.14);
   whole(13,(i,f)=>{let p=flat(O,.97,.49*i,.81+sin(i*3.26)*.58);gust(p,stageHot,[.043,.18,-.089],i%3?melt:gold,act,.083,316,.109)});
   if(on){sphere(P,.31,gold,622,.87);shower(O,38,1.86,.79,'#F6E7E0',true)}break}
 case 304:{
   for(let n=0;n<4;n++)orbitArc(O,1.49*cut,.68,drift+n*1.571,T*.279,n%2?gold:flameRed,.96,.23,.184);
   whole(18,i=>{let theta=i*T/18+drift,u=flat(O,1.41*cut,theta,.65),v=flat(O,1.71*cut,theta+.22,.86);maple(u,v,i%2?melt:amber,act,.071,200)});break}
 case 305:{
   whole(4,n=>{if(n<hit)return;let top=point(Tg,n%2?.72:-.7,2.39,1.6*(n/3-.5)),land=flat(Tg,.61,n*1.571),
    v=mix(top,land,phase(tm,t.direct[n]-4,t.direct[n]));
    sphere(v,.176,flameRed,576,.88,[1,1.39,1]);
    if(n===hit){gust(top,v,[.17,.14,.01],flameRed,.97,.177,1168,.143);if(on){plume(land,1.189,.399,.28,flameRed,.076,1687);particles(land,61,1.28,amber,.8)}}
   });break}
 case 306:{
   let end=point(F,0,.03,.39);
   for(let l of [-1,1]){let start=point(base,l*.31,.58,-.54),v=hair(start,end,[l*.77,.89,-.31],[l*.76,-.29,.065],.147,melt,.97,l);
   stream(v,1748,flameRed,.98,.143,.121,amber,l);whole(6,(n,f)=>{let tip=v[5+2*n];maple(tip,point(tip,l*.21,.24*sin(f*3.141),-.38),amber,.74,.063,179)})}break}
 case 307:fanDarts(O,18,2.43,.76,.428,cut,melt);if(on)particles(O,109,1.47,melt,.76,.42);break;
 case 308:{
   whole(10,(n,f)=>{if(n<hit)return;let u=(n%5)/4-.5,dir=n<5?-1:1,g=point(P,dir*(.36+.58*(u+.5)),.43,.136),v=point(P,dir*(.82+.38*u),.93-.44*u,1.12+1.79*u);
    let neck=hair(g,v,[dir*.41,.174,-.14],[-dir*.43,.44,.031],.039,n===hit?gold:flameRed,n===hit?.99:.59,n);
    stream(neck,435,melt,.76,.048,.067,amber,n);sphere(v,.087,gold,96,.76);
    if(n===hit){gust(v,ab,[dir*.43,.33,.11],flameRed,.97,.137,1229,.167);if(on)plume(Tg,1.416,.442,.043,amber,.063,951)}
   });break}
 case 309:{
   whole(9,i=>{let p=flat(O,1.917,i*T/9);plume(p,.94+.217*sin(i),.234,.031,melt,.046,612,act);gust(p,point(O,0,.04),[.17,.057,.14],flameRed,.56,.054,313,.025)});
   for(let i=0;i<3;i++)orbitArc(O,1.86,.09,i*2.094+roll*.34,1.96,amber,.89,.48,.047);break}
 case 310:{
   for(let l of [-1,1])for(let j=0;j<8;j++){
    let p=point(Tg,l*.17,.21),q=point(p,l*(.38+.2*j),1.37+.113*j,l*(.24+.116*j));
    let path=hair(p,q,[l*.31,.28,.143],[l*.713,.116,-.08],.11,flameRed,.77,j);stream(path,574,j%3?flameRed:amber,.84,.163,.071,gold,j)
   }
   if(on){corona(Tg,13,1.53,amber,.79);plume(Tg,2.67,.91,.21,flameRed,.043,3219,.94)}break}
 case 401:{
   let end=mix(M,aim,cut);sphere(M,.24,B,423,.87);traceBeam(M,end,.162,ice,.91,1.38,4);
   whole(3,i=>{let f=.26+.212*i+.05*kick2;let g=mix(M,end,f);
    let rib=table(26,u=>point(g,.218*cos(u*T),.238*sin(u*T),.147*cos(u*T)));stream(rib,448,gold,.83,.047,.14,B,i)});break}
 case 402:{
   const d=.86-.27*rel;
   whole(4,(i,f)=>{let q=i*T/4+.14,foot=flat(O,d,q,.343),jaw=flat(O,d*.94,q,1.387);
     let rib=hair(foot,jaw,[.17,.21,.01],[.19,.083,.093],i===0?.24:.139,ice,act,i);stream(rib,472,B,.64,.089,.08,gold,i);
     for(let l of [-1,1])maple(jaw,flat(O,d*1.12,q+l*.19,.88),gold,.88,.069,203)});
   break}
 case 403:{
   whole(7,(i,f)=>{let rise=phase(tm,i*.56,a-1+i*.31),at=point(O,0,.228+f*1.35);
   for(let l of [-1,1]){
    let v=point(at,l*(.33+.15*f),.06,.09),l0=point(at,.036*l,0,.19);
    let rib=gust(l0,v,[l*.088,.138,-.018],amber,rise,.056,331,.013);
    silk(rib,.047,gold,rise,i);
   }});if(on)particles(O,46,.76,gold,.793,.37);break}
 case 404:{
   whole(6,n=>{let pi=flat(Tg,.58,n*T/6),q=point(Tg,n%2?.86:-.86,2.55,-.82+1.43*n/6);
    let fall=phase(tm,t.direct[n]-2,t.direct[n]),tip=mix(q,pi,fall);
    if(n>=hit){sphere(tip,.117,ice,227,.84);if(n===hit){traceBeam(q,tip,.103,C,.88,.77,3);particles(tip,41,.81,gold,.73)}}
    else mark(pi,gold,.187,.68,.24)
   });break}
 case 405:{
   const orig=point(P,0,.327,-.349);
   for(let l of [-1,1]){let v=point(orig,l*.416,.377,.629);maple(v,point(v,l*.124,-.64,.199),B,.84,.125);
    for(let i=0;i<4;i++)maple(point(orig,l*.327,i*.069),point(orig,l*(.79+.172*i),.19-.19*i,.14),gold,.83,.069,278)}
   if(on)whole(3,i=>orbitArc(O,1.53,.211*i+.11,.19+2.094*i,2.03,C,.81,.34,.068));break}
 case 406:{
   let p=hit?Tg:point(j.armR,0,0,.49);
   if(!hit)sphere(p,.51,ice,1269,.75,[1,.79,1.53]);
   else{sphere(p,.54,gold,893,.86,[.91,.27,1.21]);whole(4,n=>{let q=flat(p,.57,(n-1.5)*.37);sphere(q,.139,C,207,.91,[1,.54,1.21]);particles(q,19,.88,amber,.76)})}break}
 case 407:for(let l of [-1,1]){let o=point(O,.55*l,0,.74);particles(o,38,.66,gold,.89);gust(o,point(O,.86*l,.26,-.49),[.13*l,.226,-.16],C,.72,.116,675)}break;
 case 408:{
   whole(5,(i,f)=>{let p=point(O,0,.04,(f-.5)*2.76);
    for(let d of [-1,1])maple(point(p,d*.21),point(p,d*(1.19+.36*sin(f*PI)),.326+.136*sin(i+roll),.175),i%2?ice:gold,.96,.105,406)});break}
 case 409:{
   for(let i=0;i<5;i++){let f=.21+.146*i,pt=mix(M,aim,cut*f);
     let seg=table(35,q=>point(pt,cos(q*T)*(.19+.13*i),sin(q*T)*(.21+.142*i),.114*sin(q*PI*3+drift)));
     stream(seg,564,i%2?gold:ice,.85,.065,.036,B,i);
   }
   for(let d of [-1,1])gust(M,mix(M,point(aim,0,d*.77,.01),cut),[.05,.32*d,.03],C,.72,.13,780);break}
 case 410:{
   let center=point(O,0,1.92,0);sphere(center,.47,gold,1369,.89,[1,.43,1.16]);
   whole(4,n=>{let p=flat(center,.67,(n-1.5)*.62),v=flat(O,1.49,(n-1.5)*.62);sphere(p,.177,C,291,.87);
   if(on){gust(p,v,[.26,.23,.16],ice,.86,.209,836,.14);particles(v,36,1.051,gold,.73)}});
   if(on)orbitArc(O,1.54,.07,.56,T,amber,.8,.14,.091);break}

 case 601:{
   let cut0=bent(point(G,0,.74,-.36),point(G,.26,1.33,.98),point(Tg,-.28,.84,.07),point(Tg,0,.16,.14));
   stream(cut0,2710,gold,act,.097,.106,white,1);whole(3,(i,f)=>{let u=cut0[5+i*5];maple(u,point(u,.23-f*.44,-.347-.11*f,-.32),B,.94,.089,434)});break}
 case 602:{
   for(let l of [-1,1]){
    let v=point(P,l*.18,.022,0);
    let p=gust(point(base,l*.417,.24),v,[l*.28,.412,.172],gold,.87,.094,1430);
    for(let n=0;n<7;n++)maple(p[7+n*3],point(p[7+n*3],.274*l,-.223,-.16),B,.76,.044,159);
    if(on)maple(v,point(v,.31*l,-.52,.43),gold,.82,.21,722)
   }break}
 case 603:{
   shower(Tg,69,2.69,1.11,gold);whole(12,i=>{let q=i*2.4+drift*.23,level=2.36*(1-(tm*.047+rand(i+2))%1),p=flat(Tg,i%2?.84:.55,q,level);maple(point(p,.087,.33,.06),p,i%2?gold:B,.83,.05,120)});
   if(on)orbitArc(Tg,1.06,.08,.56,T,gold,.79,.059,.13);break}
 case 604:{
   whole(6,i=>{let v=flat(O,1.32,i*T/6,.941),p=mix(P,v,cut);
    gust(P,p,[0,.34,.11],gold,act,.084,570,.099);if(on){maple(point(v,0,.29),point(v,.09,-.21,.22),white,.87,.127,298);
    let arc0=table(5,u=>point(p,.18*cos(T*u),.26*sin(T*u),.143*cos(T*u)));stream(arc0,313,amber,.71,.05,.056,B,i)}
   });break}
 case 605:{
   const v=mix(G,aim,cut);for(let l of [-1,1]){let out=point(G,.109*l,.231*l,.11);
   let p=gust(out,v,[.11*l,.18*l,.174],gold,act,.062,1428,.128);silk(p,.084,amber,act,l)}
   if(on){flyingBlade(G,v,.169,.98,gold);boltShards(v,31,1.26,amber,.71)}break}
 case 606:{
   whole(5,i=>{let n=ind(i);if(n<.005)return;
    let p=point(M,0,0,.53+2.16*phase(tm,t.direct[i]-3,t.direct[i]+3));for(let l of [-1,1]){let v=point(p,l*.83,l*.26,-.235);maple(p,v,i%2?amber:gold,n,.24,662);gust(p,v,[0,.271,.094],B,n,.108,466)}
   });break}
 case 607:if(on){shower(O,46,2.63,1.46,gold);for(let i=0;i<3;i++)orbitArc(O,1.07+i*.118,.079,.66+2.094*i+drift*.73,2.042,gold,.74,.31,.044)}break;
 case 608:{
   whole(6,i=>{let p=flat(O,1.78,i*T/6);maple(O,p,gold,act,.082,679);shower(p,12,1.322,.158,B,true)});
   if(on){let theta=.5*PI*hit;gust(flat(O,1.66,theta,.668),flat(O,1.66,theta+PI,.668),[0,.19,.17],gold,.89,.079,1964,.112)}break}
 case 609:{
   let root=point(Tg,0,0,(hit-1)*.37),goal=point(root,0,2.69+.13*hit);
   for(let d of [-1,1]){let v=point(goal,d*(.6+.3*hit),.12,.4*d);maple(v,goal,gold,.86,.16,809)}
   if(on){flyingBlade(goal,root,.117+hit*.05,.87,gold);traceBeam(goal,root,.139+.029*hit,amber,.89,.79,3);particles(root,54,1.18,B,.87)}break}
 case 610:{
   let g=mix(P,aim,cut);traceBeam(P,g,.152,amber,.97,.684,4);
   for(let l of [-1,1])whole(10,(i,f)=>{let v=mix(P,g,.12+.78*f);maple(v,point(v,l*.68,(1.37*f+.092)*l,.33),i%2?gold:B,.83,.079,284)});
   if(on){let cap=point(aim,0,.16,0);whole(12,n=>{let a=T*n/12;let z=point(cap,0,.73*sin(a),.73*cos(a));gust(z,point(cap,0,1.11*sin(a),1.11*cos(a)),[.08,.08,0],gold,.73,.078,283)})}break}
 case 701:{
   if(miss)break;
   for(let l of [-1,1]){let branch=table(36,f=>flat(Tg,(.121+.384*(1-f)),l*5.31*f+1.36*l,.839*f*cut));
    stream(branch,1379,teal,.84,.068,.082,honey,l+3);
    for(let u of [9,19,29])maple(branch[u],point(branch[u],l*.28,.21,.14),blue,.8,.092,326)}
   if(on)sphere(point(Tg,0,.742),.136,honey,219,.86);break}
 case 702:{
   whole(8,i=>{let q=i*T/8,p=flat(Tg,.91,q),t=point(Tg,0,1.79*cut);
    let stem=bent(p,flat(Tg,1.23,q-.073,.99*cut),flat(Tg,.77,q+.268,1.884*cut),t);
    stream(stem,696,china,.89,.071,.063,gold,i);line(stem,gold,.009,.79);for(let n of [5,12])maple(stem[n],point(stem[n],.163*cos(q),.227,.17*sin(q)),teal,.73,.068,141)
   });break}
 case 703:{
   let b=mix(R,aim,cut);traceBeam(R,b,.157,china,.88,3.61,4);
   let root=mix(R,b,.64);for(let d of [-1,1])maple(point(root,.079*d,.073*d,-.19),b,honey,.99,.104,677);if(on)boltShards(b,36,.94,gold,.91);break}
 case 704:{
   whole(4,i=>{let th=i*PI/4,o=point(Tg,0,.067+.079*i),swing=phase(tm,i*.38,a-(3-i)*.34);
    for(let e of [-.54,0,.54]){
      let hh=flat(o,e,th+PI*.5);let q=flat(hh,.92,th),r=flat(hh,.92,th+PI);
      gust(q,mix(q,r,swing),[.053,.09,.032],i%2?teal:blue,.85,.052,301,.063);
      if(on)sphere(q,.061,gold,83,.73)
    }
   });break}
 case 705:{
   whole(3,i=>{let p=flat(Tg,.497,i*2.094),f=ind(i);if(f>.012){
   whole(5,n=>{let v=flat(p,.26,n*T/5),q=point(v,.11*cos(n*4),f*(1.27+.249*i+.149*sin(n)),.137*sin(n*4));
    maple(v,q,n%2?teal:blue,.84,.086,441);line([v,q],gold,.014,.93)});particles(p,33,1.09,teal,.82)}
   else if(i>hit)orbitArc(p,.31,.04,.14,T,teal,.51,.05,.031)});break}
 case 706:{
   const center=mix(P,H0,.45);whole(21,(i,f)=>{let a=i*T/21,v=point(center,.32*cos(a),.69*sin(a),.52*cos(a)),end=point(H0,(f-.5)*1.33,.85*sin(a),.21*cos(a)),p=mix(v,end,rel);
   let s0=gust(center,p,[.09,.08,.12],i%2?teal:ice,.76,.051,288,.114);
   if(on)feather(s0[22],p,.061,B,.87)});break}
 case 707:{
    for(let d of [-1,1]){let u=point(P,d*.34,.07,.35),v=point(u,d*.84,.66,-.144);maple(u,v,blue,.84,.163,681)}
    if(on)shower(O,32,1.49,.79,teal,true);break}
 case 708:{
    let b=mix(P,aim,cut);whole(3,i=>{let chain=helical(P,b,.233,1.52,i%2?gold:blue,.86,i*2.094);stream(chain,938,teal,.81,.066,.073,gold,i);
    let w0=chain[28];maple(w0,point(b,.27*cos(2.094*i),.28*sin(2.094*i),.18),honey,.94,.059,311)});
    for(let d of [-1,1])gust(b,point(b,d*.66,.33,-.8),[d*.412,-.41,.11],teal,.89,.053,419);break}
 case 709:{
   for(let l of [-1,1]){let r=1.041+l*.22;
    for(let n=0;n<3;n++)orbitArc(Tg,r,.21+.23*n,drift*l+n,T*.91,l>0?blue:teal,.78,.49,.096);
    if(l>0)whole(9,i=>{let p=flat(Tg,r,i*T/9+drift);maple(p,point(p,0,.82),blue,.76,.135,329)})
    else if(!miss)sphere(ab,.279,gold,823,.68)
   }break}
 case 710:{
   whole(8,i=>{let q=i*T/8,p=flat(O,1.96,q),v=flat(O,1.67,q+.34,1.94+.57*rand(i+1));
   gust(p,v,[.23,.18,-.15],teal,act,.098,879,.043);
   whole(5,(n,f)=>maple(v,flat(v,.87,1.1*n+q,.42*sin(f*3.141)),n%2?blue:gold,.78,.087,238))});
   if(on)shower(O,48,2.67,1.91,honey);break}

 case 801:{
   let end=mix(R,targetMark,cut);
   for(let d of [-1,1]){
    let p=point(end,d*.13,.23,.04),v=point(end,d*.09,-.16,.11);
    gust(R,p,[d*.24,.28,.16],mint,act,.061,792,.112);
    maple(p,v,green,act,.062,274);if(!miss&&on)sphere(v,.069,magenta,229,.79)
   }break}
 case 802:{
   whole(3,i=>{let o=flat(Tg,.44,i*2.094);plume(o,.64,.62,.034,i%2?lilac:mint,.034,2031,act);orbitArc(Tg,1.13,.08,drift*.38+i*2.094,2.129,i%2?magenta:mint,act,.28,.066)});
   whole(11,n=>{let u=(.43*n+tm*.063)%1;sphere(flat(Tg,.85,n*2.435,u*.59),.079*sin(u*PI),mint,77,.66*sin(u*PI))});break}
 case 803:{
   for(let l of [-1,1]){whole(9,(i,f)=>{let p=point(P,l*.224,-.22),q=point(P,l*(.32+sin(f*PI)*.72),-.39+1.21*f,.43);maple(p,q,i%2?green:mint,act,.063,384)});
    let eye=point(P,l*.772,.28,.41);sphere(eye,.136,gold,463,.94,[.43,1,.4]);gust(eye,flat(O,1.82,.5*l),[l*.23,.218,.157],mint,lit,.14,401)}break}
 case 804:{
   let path=table(61,f=>flat(O,1.51*cut,drift-5.74*f,.16+.09*sin(6*f+drift)));
   stream(path,2821,mint,.94,.074,.051,magenta);silk(path,.092,teal,.88,7);
   for(let n of [2,6,10,14,18,24,29,34,38,41,45,52,57])particles(path[n],13,.31,mint,.73,1.1);break}
 case 805:{
   whole(3,i=>{let pts=table(51,f=>flat(O,.68+.11*sin(f*T),-drift+f*T+.34*i,.26+i*.48+.42*f));
    stream(pts,937,i===2?amethyst:mint,.88,.078,-.07,green,i);
    for(let n=0;n<11;n++){let j=n*4+4;feather(pts[j],point(pts[j+2],0,.17,.064),.109,green,.76)}
   });
   if(on)corona(O,16,1.26,mint,.89);break}
 case 806:{
   whole(5,(i,f)=>{let p=table(45,g=>point(Tg,(f-.5)*1.63+.121*sin(T*2*g+drift),.112+.076*sin(3*PI*g),g*2.06-1.03));
   stream(p,624,i%2?mint:amethyst,act,.073,i%2?.073:-.046,B,i);if(on)whole(5,n=>plume(p[n*9],.66,.162,0,i%2?green:lilac,.034,121,.76))});break}
 case 807:if(on)whole(5,i=>{let b=flat(O,2.49,(i-2)*.28);gust(O,b,[0,.23,.09],lilac,.91,.114,739,.091)});break;
 case 808:{
   let fr=min(a,tm);
   whole(24,i=>{let q=2.4*i+.07*fr,h=(.31*i+fr*.076)%1,v=flat(O,.42+1.34*rand(i+23),q,.13+h*1.96);
     let r=.05+.061*rand(i+37);sphere(v,r,i%2?green:ice,123,.72,[1,1.21,1],fr*.13);
     if(i%3===0)ensign(point(v,0,r*.53),r*.89,B,.93,.29)
   });
   if(on)orbitArc(O,1.67,.06,.43,T,ice,.61,.09,.046);break}
 case 809:{
   let v=mix(P,aim,cut);
   for(let l of [-1,1]){let helix=table(51,f=>point(mix(P,v,f),l*.18*sin(4.87*PI*f+drift),l*.18*cos(4.87*PI*f+drift),0));
    stream(helix,1621,l>0?mint:amethyst,.98,.079,.096,B,l);silk(helix,.047,l>0?green:magenta,.82,l);
    for(let i=0;i<9;i++){let p=floor(helix[i*5]);maple(p,point(p,l*.12,.04,.17),green,.57,.079,77)}
   }break}
 case 810:{
   whole(9,i=>{let u=flat(Tg,1.76,i*T/9);gust(u,Tg,[.33,.28,-.19],i%2?mint:amethyst,.87,.128,693,.073);
    if(i%3===1)maple(u,point(u,-.1,1.068,.136),B,.87,.161,631)});
   plume(Tg,.91,1.024,-.063,amethyst,.039,3151,act);break}
 case 901:{
   for(let l of [-1,1]){
    let v=point(base,l*.116,.067,-.29),u=point(j.footR,l*.234,.087,-.11);
    let ps=hair(v,u,[.36*l,.22,.32],[-.41*l,.041,-.19],.074,aubergine,.88,l);
    stream(ps,997,lilac,.82,.092,.119,B,l)
   }
   if(on)gust(R,point(R,0,-.083,.65),[.15,.17,.18],amethyst,.78,.059,788);break}
 case 902:{
   const d=hit%2?1:-1;
   whole(3,(i,f)=>{let z=(f-.5)*.31,p=point(H0,z-.12,d*.61,-.49),v=point(H0,z+.12,-d*.63,.49);
   let track=gust(p,v,[.18*d,.058,.16],i===1?lilac:magenta,act,.047,741,.158);silk(track,.074,amethyst,act,i)});
   if(on&&!miss)boltShards(H0,25,.67,amethyst,pulse0,.48*hit);break}
 case 903:{
   let end=mix(P,aim,cut);tear(point(P,0,-.15),end,aubergine,.191,3);
   for(let d of [-1,1])gust(P,end,[.034*d,.17*d,.023],amethyst,.78,.066,1266,.14);
   if(on)boltShards(end,36,.89,lilac,.79);break}
 case 904:{
   let v=point(Tg,0,.17,-.37);
   let tail=hair(v,point(v,.51,.86,-.71),[.31,.23,-.051],[-.11,.91,-.42],.049,lilac,.78,3);
   stream(tail,973,aubergine,.79,.061,.074,B);if(hit)gust(point(v,0,.79),H0,[.26,.28,.074],magenta,act,.074,1084);break}
 case 905:{
   whole(3,i=>{let p=flat(Tg,.86,[-1.95,1.95,PI][i],.61);
    let f=ind(i);plume(floor(p),1.31,.211,.08,shadow,.041,893,.54+.29*f);
    if(i===2)maple(p,point(p,.27,.47,-.46),amethyst,.81,.074,337);
    if(f>.012)gust(p,H0,[0,.388,.107],magenta,f,.064,719,.163)
   });break}
 case 906:{
   let root=hit?H0:R,dest=hit?R:H0;
   for(let d of [-1,1]){let path=gust(root,mix(root,dest,cut),[.38*d,.219*d,.079],lilac,act,.081,1321,.134);silk(path,.069,shadow,.75,d)}
   if(!miss&&on){let p=point(H0,1.061,.36,.39);gust(H0,p,[-.16,.129,.21],amethyst,.81,.078,636,.081)}break}
 case 907:{
   let p=point(base,0,.19,.05);for(let d of [-1,1])gust(p,point(j.hip,d*.236,.113),[d*.578,.19,.11],amethyst,.81,.104,622,.067);break}
 case 908:{
   whole(6,i=>{let v=flat(Tg,1.16,i*T/6),f=ind(i);
    sphere(v,.163,lilac,209,i===hit?.96:.39,[.71,.39,1.28]);
    if(f>.01){gust(v,H0,[.317,.37,.14],amethyst,f,.174,1471,.149);plume(v,1.21,.15,.071,aubergine,.073,499,f)}
   });break}
 case 909:{
   if(miss)break;whole(9,i=>{let v=point(H0,.17*sin(i),.76-.16*i,.42*cos(i*2.4)),phase0=ind(i);
    if(i>=hit||phase0>.021){
     let arc0=table(18,f=>point(v,.072*cos(PI*f),.159*sin(PI*f),.289*(f-.5)));
     stream(arc0,i%3===2?383:228,magenta,i===hit?1:.58,.034,.087,B,i);if(phase0>.03)boltShards(v,11,.37,lilac,phase0,.48*i)
    }});break}
 case 910:{
   let d=hit%2?-1:1;
   for(let i of [-1,0,1]){
    let p=point(H0,i*.18,d*.74,-.58),v=point(H0,i*.17,-d*.63,.55);
    let q=gust(p,v,[.257*d,.166,.38],opts.pair&&i===1?B:amethyst,act,.112,1487,.173);silk(q,.118,i%2?lilac:magenta,act,i)
   }
   if(opts.pair)for(let side of [-1,1])maple(point(P,side*.13),point(P,side*.96,.86,-.23),white,.79,.144,805);break}

 case 1001:{
   let end=mix(F,aim,cut);maple(F,end,gold,.98,.051,776);gust(F,end,[.109,.061,.13],honey,.68,.091,1264,.123);
   whole(7,i=>{let tip=mix(F,end,.19+.101*i);feather(point(tip,0,.063,-.218),tip,.029,i%2?honey:amethyst,.89)});break}
 case 1002:{
   whole(9,i=>{let p=flat(O,.347,i*T/9),g=point(O,0,1.768),v=flat(O,.964,i*T/9,1.19);
    let path=bent(p,flat(O,.674,i*T/9,.289),v,g);silk(path,.112,amethyst,.87,i);stream(path,539,magenta,.78,.059,.047,honey,i)});
   if(on)whole(5,i=>gust(flat(O,1.36,1.2566*i),O,[.14,.126,.089],gold,.79,.038,219));break}
 case 1003:{
   whole(4,i=>{let op=phase(tm,t.wind+i*.46,a+.33*i);if(op>.02)rosebud(point(Tg,0,.083+.116*i),.39+.238*i,7+i*2,i%2?gold:magenta,op,.25*i+drift*.36)});
   if(on)geyser(Tg,1.16,.31,gold,.8);break}
 case 1004:{
   rosebud(j.hip,1.87*cut,17,amethyst,act,drift);
   whole(11,i=>{let p=flat(O,1.37*cut,i*T/11-drift,.638),q=flat(O,1.93*cut,i*T/11-drift+.48,.38);
    maple(p,q,amber,.76,.071,237)});break}
 case 1005:{
   sphere(O,.289,gold,469,.75);whole(23,i=>{
    let start=flat(O,1.929,i*T/23,.19),path=bent(start,flat(O,1.46,i*T/23+.78,.55),flat(O,.55,i*T/23+.91,.173),O);
    stream(path,276,i%2?gold:amethyst,.8,.038,.076,magenta,i);let x=path[Math.floor(1+(i*.773+tm*.076)%1*18)];feather(x,point(x,.113,.057,.09),.061,magenta,.87)
   });break}
 case 1006:{
   whole(15,(i,f)=>{let p=flat(R,2.316*cut,(f-.5)*1.641,.59*sin(f*PI)-.33+.117*hit);
    if(i%5===hit)maple(R,p,gold,act,.123,569);else gust(R,p,[.17,.167,.03],i%2?magenta:amber,.66,.046,315,.109)
   });break}
 case 1007:if(on){rosebud(O,.74+.248*hit,10+hit*3,hit%2?gold:magenta,.85,drift*.47);particles(P,36,.94,honey,.71,.6)}break;
 case 1008:{
   let center=point(Tg,0,2.194,-.34);rosebud(center,.91,15,amethyst,1-.11*hit,drift*.39);
   for(let i=0;i<6;i++){let p=flat(Tg,.71,(i+hit*.61)*1.047),v=flat(center,.61,1.047*i+drift);
    let z=gust(v,p,[.138,.224,.16],i%2?gold:magenta,act,.046,537,.161);silk(z,.053,amethyst,.87,i);if(on)sphere(p,.079,gold,64,.83)}
   if(hit===5)rosebud(Tg,1.12,14,magenta,.69);break}
 case 1009:{
   whole(26,i=>{let q=T*i/26+min(tm,a)*.117,cc=opts.pair&&i>=13?grey:i%2?gold:amethyst;
    let p=flat(O,1.44,q,.81+.281*sin(2*q)),v=point(p,.21*cos(q),.36,-.21*sin(q));
    maple(p,v,cc,.86,.079,214);if(opts.pair&&i>=13)gust(p,flat(O,1.56,q+.5,.34),[-.18,.183,.044],grey,.67,.06,163,.023)
   });break}
 case 1010:{
   rune(Tg,6,1.49,gold,.78,hit*.217);whole(6,i=>{let q=i*T/6+hit*.25,p=flat(Tg,1.137,q,2.139);
    let dest=flat(Tg,hit===4?.059:1,q+PI*.5,.088);maple(p,dest,i%2?magenta:gold,.91,.121,857)});
   if(on)rosebud(Tg,1.39-hit*.15,15,magenta,.83,drift);break}
 case 1101:{
   for(let d of [-1,0,1])gust(R,mix(R,point(aim,d*.131,.043*d),cut),[d*.17,.18,.19],amethyst,.89,.037,848,.138);
   if(!miss&&on){rune(Tg,6,.49,magenta,.81,0);whole(6,i=>gust(flat(Tg,.48,i*1.047),ab,[.071,.1,.11],lilac,.71,.013,131))}break}
 case 1102:{
   if(miss)break;let p=mix(R,H0,cut);hair(R,p,[.12,.217,.04],[.076,.19,.07],.118,aubergine,.92);
   for(let i=0;i<3;i++){let path=gust(point(R,.044*i),p,[.089*i,.183+.063*i,.18],i%2?magenta:coral,.76,.031,438);
    sphere(path[(i*7+Math.floor(2.14*tm))%30],.061,coral,111,.79)}break}
 case 1103:{
   whole(8,i=>{let p=flat(O,1.66,.15+i*T/8);
    gust(p,O,[.03,.073,.045],amethyst,.88,.04,398);plume(p,.47,.27,.071,aubergine,.026,432,.81);
    whole(4,j=>{let r=.45+j*.36;
     let u=flat(O,r,.15+i*T/8),v=flat(O,r,.15+(i+1)*T/8);gust(u,v,[-.1*cos(i),.073,-.08*sin(i)],i%3?amethyst:magenta,.74,.029,121,.03)})
   });break}
 case 1104:{
   inlay(point(O,0,.17),8,.641,1.28,aubergine,.96,drift*.24);
   whole(8,i=>{let p=flat(O,.49,i*.785,.81),v=flat(O,1.43,i*.785,1.11+.19*cos(i));if(on)maple(p,v,magenta,.79,.046,243);
    else gust(point(P,0,0,-.15),p,[.12,.126,.11],lilac,.87,.14,368)});break}
 case 1105:{
   whole(4,i=>{let p=flat(Tg,.69,i*T/4+.51);sphere(p,.23+.029*sin(tm*.29+i),aubergine,645,act,[1.21,.74,1]);
   plume(p,.76,.43,.16,magenta,.031,1047,.79);gust(p,ab,[.171,.089,.13],aubergine,.84,.13,541,.061)});break}
 case 1106:{
   for(let d of [-1,1]){let p=point(H0,d*.393,.353,.11),q=point(R,-d*.16,-.22);
     let v=hit?gust(p,q,[d*.31,-.319,.067],coral,act,.061,1197,.097):gust(q,p,[d*.27,.267,.038],magenta,act,.091,1098,.126);
     if(!hit)silk(v,.11,lilac,.89,d);else sphere(v[14],.067,coral,137,.9)}break}
 case 1107:if(on){fanDarts(O,8,2.17,.88,.44,cut,lilac);if(!miss&&age>.4)gust(H0,P,[.26,.27,.173],coral,.89,.057,676,.117)}break;
 case 1108:{
   whole(4,i=>{let p=flat(Tg,1.12,i*T/4+.34),v=point(p,0,1.37),h=ind(i);
    if(i>=hit){inlay(p,4,.299,1.32,lilac,.54,.341*i);sphere(v,.184,aubergine,287,.63)}
    if(h>.01){maple(v,H0,magenta,h,.096,625);shower(p,24,1.533,.27,lilac,true)}
   });break}
 case 1109:{
   if(!on)inlay(O,9,.72,1.82,aubergine,.92,.126);
   else{particles(P,72,1.26,amethyst,flash,.83);
    let knot=table(41,f=>point(P,.079*cos(f*T),.174*sin(2*f*T),.246*cos(f*T)+.13));stream(knot,1451,coral,.89,.031,.038,B)}break}
 case 1110:{
   const h=mix(point(P,0,.05),aim,cut);
   for(let d of [-1,1]){
    let a=point(h,d*.16,-.76,-.37),b=point(h,d*.38,.93,.288),p=hair(a,b,[.36*d,-.28,.81],[d*.13,.25,.58],.124,lilac,.87,d);
    stream(p,1068,d>0?coral:amethyst,.91,.082,.13,magenta,d)}
   if(on)whole(5,i=>sphere(flat(h,.41,i*T/5,.37*sin(i)),.118,amethyst,339,.82));break}
 case 1201:{
   let p=point(floor(R),0,.03,.046);
   if(on)spectralHand(p,1,1.27,.87,grey,.41);
   whole(3,i=>{let v=flat(O,1.63*cut,(i-1)*.58,.74);gust(O,v,[.251,.484,.083],shadow,.91,.123,778,.116)});break}
 case 1202:{
   whole(9,(i,f)=>{let o=point(base,.178*sin(f*9),0,2.21*f*.97);
    if(i%3!==1)plume(o,1.44*(1-f)+.18,.239,.41,shadow,.047,589,.69)});
   if(on)mark(O,grey,.16,.61,.24);break}
 case 1203:{
   const v=hit?mix(aim,P,sweep):mix(P,aim,sweep),d=hit?-1:1;
   whole(2,i=>{let p=point(v,i?-.14:.14,.063,d*.067);maple(p,point(p,.103*d,.078,.136*d),B,.93,.046,198)});
   inlay(point(v,0,-.29),6,.271,.61,shadow,.88,.314);
   for(let i of [-1,1])gust(point(v,0,.03,-d*1.34),v,[i*.41,.32,.129],amethyst,.88,.142,819,.179);break}
 case 1204:{
   whole(29,i=>{let p=flat(O,1.682,i*T/29),q=point(p,.086*sin(i),.739+.46*rand(i+12),.134*cos(i));
    gust(q,p,[.064,.052,.052],i%3?shadow:grey,.76,.046,187,.046)});
   rune(O,8,.72,grey,.68,.12);break}
 case 1205:{
   let n=point(Tg,0,.014);whole(5,i=>{let x=(i-2)*.227,p=point(n,x,0,.19),v=point(p,x*.29,1.46-.123*abs(i-2),.214);
     let path=hair(p,v,[.188,.189,.173],[.074,.223,.201],.079,shadow,.84,i);stream(path,848,amethyst,.84,.083,.06,B,i)});
   if(on)spectralHand(n,-1,1.363,.91,grey,.61);break}
 case 1206:{
   for(let d of [-1,1]){let p=point(Tg,0,0,d*.961);
    for(let l of [-1,1])gust(point(p,l*.529),point(p,l*.529,1.84),[l*.075,.073,.113],lilac,.86,.088,666);
    gust(point(p,-.529,1.82),point(p,.529,1.82),[0,.371,.027],grey,.91,.076,663);
    plume(p,1.69,.53,-.076,shadow,.052,1024,.81);
    if(on)gust(hit?ab:p,hit?p:ab,[.18,.29,.19],magenta,.86,.19,487,.112)
   }break}
 case 1207:if(on){plume(O,1.13,.628,-.11,shadow,.041,1728,.84);orbitArc(O,1.09,.07,drift,T,grey,.84,.22,.06)}break;
 case 1208:{
   whole(4,i=>{if(i>hit)return;let dest=flat(Tg,.961,i*T/4+.39,.38+.37*rand(i+9)),ps=gust(H0,dest,[.091,-.18,.26],shadow,.87,.067,673,.137);
    spectralHand(floor(dest),i%2?1:-1,.67,.74,amethyst,.34);
    sphere(ps[27],.086,grey,169,.86)});break}
 case 1209:{
   whole(3,i=>{let h=ind(i);if(h<.03)return;
    let p=point(Tg,0,1.87+.16*i),n=6+i*3;
    whole(n,m=>{let v=flat(p,1.14-i*.187,m*T/n),d=point(v,0,-1.336,.094);maple(v,d,m%3?amethyst:grey,h,.088,367)});
    if(i===2)for(let l of [-1,1])sphere(point(H0,.149*l,.37),.131,B,171,h,[1,.29,1])
   });break}
 case 1210:{
   whole(4,i=>{let x=ind(i);if(x<.017)return;
    for(let d of [-1,1]){let p=flat(O,1.56-.163*i,i*1.571+d*1.12);
     spectralHand(p,d,1.616-.09*i,x,B,d*.4);gust(p,P,[d*.366,.518,.146],amethyst,x,.14,719,.062)}
   });inlay(O,6,.574,1.52,shadow,act*.87,.32);break}

 case 1301:{
   let p=mix(F,H0,cut);traceBeam(F,p,.136,coral,.86,1.14,2);
   if(on){inlay(point(H0,0,-.19),4,.216,.42,coral,.86,.26);
   whole(3,i=>{let g=flat(H0,.66,i*T/3,.239);gust(H0,g,[.07,.26,.068],coral,.91,.053,471)})}break}
 case 1302:{
   whole(4,i=>{let p=flat(Tg,.54,i*T/4,.112);for(let l of [-1,1]){
    let v=point(p,l*.196,.319,-.582);
    maple(p,v,teal,.88,.071,347);gust(point(v,0,0,-.37),p,[.12,.084,.17],green,.67,.05,355,.128)
   }});break}
 case 1303:{
   let v=mix(F,H0,cut);gust(F,v,[.043,.329,.119],amber,.83,.067,647);
   whole(3,i=>{let p=point(v,(i-1)*.337,.21-.113*abs(1-i),.123);inlay(point(p,0,-.21),4,.228,.48,i===1?gold:amber,act,PI*.253);
   gust(p,point(p,0,-.351),[.101,.09,.059],gold,act,.053,311)});break}
 case 1304:{
   whole(4,i=>{let q=i*T/4,p=flat(Tg,.84-.194*cut,q),lo=flat(p,.481,q+PI/2),hi=flat(p,.481,q-PI/2),v=point(lo,0,1.65),u=point(hi,0,1.65);
    let ring=[lo,v,u,hi,lo];stream(ring,1391,rainbow[3+i],act,.043,.064,white,i);
    for(let z of [lo,hi])sphere(z,.113,blue,167,act)});break}
 case 1305:{
   let h=point(H0,-.26,0,.141),p=mix(F,h,cut);
   for(let l of [-1,1])gust(F,p,[l*.238,.24*l,.18],amber,.93,.08,824,.097);
   if(on){let a=point(h,0,-.22),b=point(h,0,.486);spire(h,b,.158,gold,.87,6);spire(h,a,.158,amber,.84,6);sphere(h,.187,gold,673,.88,[1,1.8,1])}break}
 case 1306:{
   whole(6,i=>{let z=flat(Tg,.54,T*i/6),p=point(z,0,1.65);
    let root=i%2?p:z,end=i%2?point(p,.26,.32,.163):p;
    let path=gust(root,mix(root,end,cut),[.096,.16,.128],i%2?grey:blue,.82,.086,784,.098);if(i%2===0)sphere(path[26],.067,ice,116,.89)
   });break}
 case 1307:if(on)whole(7,i=>{let p=point(L,0,.058*i+.167);gust(p,point(H0,0,(i-3)*.134),[0,.16+.036*i,.063],rainbow[i],.84,.054,372,.063)});break;
 case 1308:{
   whole(4,i=>{let p=flat(Tg,.64,1.571*i+.533);let v=point(p,0,1.74*cut);
    gust(p,v,[.098,.017,.086],rainbow[i+2],act,.059,886);maple(p,point(v,.074,.087,-.071),ice,.58,.132,459);sphere(v,.083,gold,126,.78)});
   orbitArc(Tg,.81,.21,drift,T,ice,.81,.72,.061);break}
 case 1309:{
   whole(9,i=>{let p=flat(Tg,.601,i*T/9,.59+.161*sin(i*1.268)),q=point(p,0,.67);
    inlay(p,4,.184,.49,rainbow[i],act,.34*i);gust(p,q,[.011,.034,.023],i%2?gold:ice,act,.063,361)});
   if(on)rune(Tg,9,.897,gold,.74,.126);break}
 case 1310:{
   let apex=point(O,0,2.71-.34*rel);
   whole(9,i=>{let p=flat(O,1.97,i*T/9,1.64),v=floor(p);
     let stack=gust(apex,p,[.14,.219,.108],rainbow[i],act,.063,611);silk(stack,.059,rainbow[i],act,i);
     gust(p,v,[.01,.03,.011],rainbow[i],act*.72,.066,621,.083);
     if(on)particles(v,9,.479,rainbow[i],.83)});
   if(on)rune(O,9,1.924,C,.79,0);break}
 case 1401:{
   const center=point(H0,0,.031);
   for(let d of [-1,0,1]){let p=point(center,d*.281,.16*cos(d),0),end=mix(F,p,cut);
    let arc=gust(F,end,[d*.33,.676-.093*abs(d),.123],d===0?white:rosy,.91,.063,677,.087);
    silk(arc.slice(19),.107,rosy,.92,d);if(on&&d!==0)maple(p,point(p,d*.47,.24,.09),coral,.83,.064,311)}
   if(on)rosebud(Tg,.523,5,rosy,.81,.57);break}
 case 1402:{
   let start=point(H0,0,.679);rosebud(start,.391,4,rosy,.93,.864);
   if(on){let v=point(start,0,-.73*bound(age/6));sphere(v,.108,B,407,.91,[1,1.41,1]);gust(start,v,[.051,.016,.011],rosy,.88,.049,466)}
   else gust(F,mix(F,start,cut),[.21,.34,.116],rosy,.89,.061,614);
   break}
 case 1403:{
   for(let n of [0,1]){let u=bound(cut-n*.21+kick2*.22),top=point(Tg,0,.069+1.527*u);
    orbitArc(top,.574,.09,drift+n,T,wind,.9,.097,.081);
    shower(Tg,28,1.54*u,.623,n?ice:teal,true)}
   if(on)maple(H0,point(H0,.113,.284,.074),rosy,.87,.102,541);break}
 case 1404:{
   whole(5,i=>{let p=flat(Tg,.87,i*T/5,.09),v=point(p,0,1.54*cut);
    let leaf=hair(p,v,[.21,.063,-.142],[-.194,-.13,.09],.18,rosy,.88,i);stream(leaf,612,coral,.77,.094,.059,B,i);
    for(let d of [-1,1])gust(p,v,[d*.197,.013,.076],rosy,.57,.029,231)});break}
 case 1405:{
   rosebud(Tg,.793,8,coral,.87,.39);whole(7,i=>{let v=flat(Tg,.566,i*T/7,.176);
    gust(v,H0,[.063,.37,.11],i%2?B:rosy,act,.06,484,.077)});
   if(on)orbitArc(Tg,.651,.38,.13,T,rosy,.88,.084,.067);break}
 case 1406:{
   const u=point(Tg,0,.074);rosebud(u,.98,9,ice,.91,.21,true);if(on)rosebud(u,1.06,9,rosy,.81,-.14);
   whole(3,i=>orbitArc(u,1.12-.223*i,.07,drift*(i%2?1:-1),T,i===2?wind:ice,.61,.05,.053));break}
 case 1407:if(on){rosebud(O,1.56,9,rosy,.69,.47);rosebud(Tg,.397,5,B,.89);shower(O,33,1.81,1.61,rosy)}break;
 case 1408:{
   whole(8,i=>{let p=flat(Tg,1.184,i*T/8),v=point(Tg,0,1.48*cut);
    let leaf=bent(p,flat(Tg,1.01,i*T/8,.58),flat(Tg,.586,i*T/8,1.312),v);
    stream(leaf,682,rosy,act,.089,.052,B,i);silk(leaf.slice(9),.079,rosy,.83,i)});
   if(on)sphere(point(Tg,0,1.27),.218,coral,477,.83,[1,1.27,1]);break}
 case 1409:{
   whole(6,i=>{let r=.51+i*.241;
    orbitArc(O,r,.031+.038*i,.291*i+drift*.24,T,i%2?coral:rosy,.69,.076,.048);
    for(let n=0;n<5;n++){let p=flat(O,r,1.256*n+i*.44);maple(p,point(p,.11,.197,.157),i%2?B:rosy,.76,.052,149)}});
   if(on)gust(H0,point(H0,.276,1.34,.36),[.19,.263,.167],grey,.69,.09,381);break}
 case 1410:{
   for(let l of [-1,1]){let path=gust(point(O,l*.39),point(Tg,l*.46),[.109*l,.898,.09],B,.91,.124,1217);
    for(let i=0;i<10;i++){
     let p=path[3*i+2];maple(p,point(p,.314*l,.19,.19),i%2?coral:rosy,.79,.103,255)
    }
    if(on)gust(point(H0,l*.483,.37),H0,[l*.19,-.178,.16],rosy,.83,.129,582)
   }
   if(on)shower(Tg,32,1.96,.46,honey);break}

 case 1501:{
   let travel=gust(F,H0,[0,.71,.11],amber,.78,.049,667,.071),p=travel[Math.round(cut*31)];
   let food=bent(point(p,0,.061,-.207),point(p,0,-.22,-.08),point(p,0,-.24,.16),point(p,0,.056,.237));
   stream(food,641,melt,.89,.076,.024,honey);plume(p,.439,.093,-.163,honey,.034,322,.76);
   if(on)for(let d of [-1,1])gust(p,point(H0,.64*d,.088,.21),[d*.28,.211,.067],gold,.87,.069,329,.079);break}
 case 1502:{
   let g=point(Tg,0,1.61-1.39*cut);orbitArc(g,.621,.036,drift,T,green,.94,.054,.082);
   whole(12,i=>{let u=flat(g,.473,i*T/12),q=flat(g,.893,i*T/12+.27,.198);maple(u,q,i%2?green:white,.82,.059,242)});
   if(on)particles(g,33,.91,teal,.77,1.4);break}
 case 1503:{
   for(let l of [-1,1]){
    let p=point(H0,l*.399,.11,.116);
    sphere(p,.207,coral,613,.87,[1,1.227,.98]);plume(p,.479,.183,.156,flameRed,.046,543,.88);
    let a=point(Tg,l*.18,.067,-.57),b=point(a,l*.138,0,1.37);
    gust(a,b,[.12,.138,.014],coral,.91,.069,499,.13)
   }break}
 case 1504:{
   whole(5,i=>{let p=flat(Tg,.834,i*T/5,.528+.161*(i%2));
    let disc=table(31,f=>flat(p,.25,f*T));stream(disc,508,amber,.92,.036,.079,B,i);
    for(let m=0;m<5;m++){let g=flat(p,.15,m*T/5,.104);sphere(g,.061,rainbow[(m+i)%7],67,.89)}
    plume(p,.412,.071,.11,gold,.039,197,.68)
   });break}
 case 1505:{
   for(let l of [-1,1])for(let i=0;i<2;i++){
    let g=point(H0,l*.187,.129-.131*i,-.176),v=point(g,l*(.751-.24*i),.197-i*.261,l*.39),rib=gust(g,v,[l*.112,.427+.08*sin(drift),.106],i?ice:green,act,.069,705);
    silk(rib,.146,green,.84,l);
    for(let n of [6,13,20,27])maple(rib[n],point(g,0,-.09,.076),wind,.86,.046,162)
   }
   for(let l of [-1,1])gust(point(Tg,l*.18,.41),point(Tg,l*.191,0,-.523),[.063,.102,.064],teal,.88,.066,407);break}
 case 1506:{
   let waist=point(Tg,0,.676);
   gust(R,waist,[.19,.23,.056],teal,act,.079,726);
   whole(12,i=>{let f=phase(tm,.171*i,a+.111*i),p=flat(waist,.47,i*T/12);
    let q=point(p,0,.17);maple(p,q,i%3?teal:gold,f,.069,187);if(i%3===0&&on)plume(p,.591,.135,.31,green,.042,352,.76)});
   if(on)gust(H0,point(H0,.324,.58,.661),[.169,.141,.11],grey,.59,.123,419);break}
 case 1507:{
   let z=point(F,0,.184);for(let l of [-1,1]){let p=point(z,l*.46,.066,.166);sphere(p,.132,l>0?honey:coral,323,.88,[1.5,.72,1]);maple(p,point(p,l*.316,.246),gold,.91,.084,306)}
   if(on)orbitArc(O,1.008,.06,.31,T,honey,.81,.141,.078);break}
 case 1508:{
   let path=gust(F,H0,[0,.37,.02],gold,.83,.066,738,.064),p=path[Math.round(cut*31)];
   for(let l of [-1,1]){let v=point(p,.49*l,.316+.118*sin(tm*1.68),l*.163);maple(p,v,honey,.93,.134,463)}
   if(on)inlay(Tg,4,.59,1.582,amber,.92,.62);break}
 case 1509:{
   for(let l of [-1,1]){let g=point(F,l*.319,.174,.09),r=l===1?.239:.134;
    inlay(point(g,0,-.168),6,r,r*2.1,l===1?wind:teal,.94,-drift);
    sphere(g,r,ice,477,.89,[1,1.38,1])
   }
   if(on){orbitArc(O,1.53,.036,drift,T,ice,.91,.113,.089);inlay(Tg,6,.527,1.37,wind,.68,.18)}break}
 case 1510:{
   const head0=point(P,0,.73,.36),p0=bent(point(head0,-.93,-.34,-.53),point(head0,-.26,.513,-.15),point(head0,.464,.478,.23),point(head0,.94,-.128,.57));
   whole(12,(i,f)=>sphere(p0[Math.floor(f*20)],.109+.023*sin(i*3.8+drift),i%3?wind:gold,231,.83));
   if(on)whole(8,i=>{let p=flat(O,1.64,i*T/8,.67);gust(p0[i*2+3],p,[.143,.19,.187],i%2?amber:ice,.86,.074,529,.087);
    maple(p,point(p,.1,.29,.14),honey,.73,.046,162)});break}
 case 1601:{
   if(miss)break;
   let path=bent(j.footL,j.hip,point(j.hip,0,.92,.15),point(H0,0,.341,.036));
   stream(path,2182,rosy,act,.058,.126,white,4);silk(path,.067,coral,.79,3);
   if(on)boltShards(H0,19,.63,gold,pulse0,.36,.41);break}
 case 1602:{
   whole(5,i=>{let q=table(31,f=>flat(j.head,cut*(.95+i*.36),(f-.5)*1.38,-.14+.17*sin(f*PI)));
    stream(q,i===4?1177:431,i%2?coral:rosy,act,.073,.044,B,i)});
   for(let l of [-1,1])ensign(point(j.head,.095*l,.027,.181),.116,B,.86,-.19*l);break}
 case 1603:{
   if(miss)break;let key=['palmR','kneeR','elbowL','kneeR','footR','palmR','footR','footR'][hit],u=j[key];
   let od=hit%2===0?1:-1;
   let tend=point(H0,od*.173,.477*sin(hit*2.22),.083);
   gust(u,tend,[.133*od,.216,.116],rosy,.96,.077,648,.189);
   for(let i=0;i<=hit;i++){let p=flat(H0,.43,T*i/8,.41*sin(i*.785));
    let curve0=table(17,g=>point(p,.019*sin(g*PI),.207*sin(g*PI),.274*(g-.5)));
    stream(curve0,213,i===hit?gold:rosy,i===hit?1:.44,.031,.11,B,i)}
   if(hit===7){particles(Tg,59,1.11,gold,.88,1.27);orbitArc(Tg,.75,.037,.516,T,rosy,.91,.139,.068)}break}
 case 1604:{
   let h=hit?.21:.94;
   sweepTrim(point(O,0,h),1.49,drift-.42,-1.66,1.54,hit?.092:-.29,rosy,.87);
   let path=table(41,f=>flat(O,1.21,drift+f*3.378,h+.17*sin(PI*f)));stream(path,1453,coral,.91,.088,.123,B);
   if(hit)orbitArc(O,1.28,.91,-drift,2.56,B,.49,.071,.058);break}
 case 1605:{
   for(let start of [base,O]){
    for(let l of [-1,1]){let p=point(start,l*.145,.28),b=point(start,l*.329,1.099,-.238);
      let path=hair(p,b,[.19*l,.17,.061],[-.021,.13,.218],.076,rosy,.87,l);
      stream(path,936,coral,.76,.046,.137,B,l)}
    particles(start,18,.843,rosy,.69,.66)
   }
   gust(base,O,[.14,.214,.079],rosy,pulse0,.034,671,.112);break}
 case 1606:{
   for(let l of ['L','R']){
    let path=[j['foot'+l],j['knee'+l],j.hip,j['arm'+l],j.head];
    stream(path,1884,gold,.91,.103,.071,B,l==='L'?11:22);
    let u=j['arm'+l],v=j['palm'+l];maple(u,v,gold,.81,.071,428)
   }
   if(on)orbitArc(O,.87+.66*kick2,.078,.091,T,gold,.89,.12,.073);break}
 case 1607:if(!miss&&on){for(let l of [-1,1])orbitArc(Tg,.489,.11+l*.047,.17+l*.733,T,rosy,.92,l*.27,.062)}break;
 case 1608:{
   if(miss)break;
   let l=hit%2?1:-1,key=['footR','elbowR','kneeR','hip','footR','palmR','footR','footR'][hit];
   let trail=bent(point(P,.56*l,.06,-.39),point(j[key],l*.56,.418,.38),point(H0,l*.274,.517,.31),H0);
   stream(trail,1694,hit===7?gold:rosy,.57+.05*hit,.101,.159,B,hit);silk(trail,.087,coral,.79,l);
   if(hit===7)for(let d of [-1,1])gust(point(H0,0,.51,-d*.5),point(H0,0,-.51,d*.5),[.11,.047,.075],honey,.93,.067,693,.178);break}
 case 1609:{
   whole(3,i=>{let op=ind(i),p=point(Tg,0,2.19-1.73*phase(tm,t.direct[i]-2,t.direct[i]+2));
    if(op>.02)for(let l of [-1,1]){
     let path=table(39,f=>point(p,.27*sin(f*PI),.829*sin(f*PI*1.72+i),.839*cos(f*PI*1.72+i)*l));
     stream(path,1356,i===1?gold:rosy,op,.084,.033,B,l);silk(path,.107,rosy,op,l)
    }});
   if(on)orbitArc(Tg,1.04,.076,drift,T,honey,.76,.19,.071);break}
 case 1610:{
   for(let n=0;n<=hit;n++)whole(6,(i,f)=>{
    let q=[0,PI/2,.785,2.356,.22][n],v=flat(Tg,(f-.5)*1.972,q+PI/2,.041+n*.145),
     u=flat(v,.817,q),b=flat(v,.817,q+PI),l=n===3?.59:n===4?.742:.069;
    let path=gust(u,b,[n===3?.23:0,l,.128],n%2?rosy:gold,n===hit?.9:.46,.031,373,.067);
    if(n===hit)sphere(path[i*5],.047,honey,46,.79)
   });
   if(hit===4){rune(Tg,8,1.246,gold,.8,.39);sphere(point(Tg,0,.364),.232,rosy,874,.79)}break}
 default:throw new Error('未定义粒子层 '+k)


 }
 }
function motiff(){if(glow<.002)return;blend('screen',glow,()=>{if(wid===5){jianQi();return}layer()
})}function detail(){if(glow<.002)return;blend('screen',glow,()=>{if(!on&&wid===5)ensign(G,.113,ice,.91,.06);if(wid===5&&slot===2&&on){bloomTrail(F,G,ice,.21,.89);ensign(F,.119,B,.86,.026)}})}


 if(tm>0){
   if(rp){let p=phase(tm,0,a);circle(Tg,1.0,C,(1-p*.57)*.59*(1-phase(tm,t.last,t.rest)),.011,0,54,-PI*.5,T*p)}
   if(proj&&w.wid!==5)line([floor(O),Z],C,.009,strength*.39);
   if(dashes){line([base,point(base,0,0,2.12)],C,.012,.42*strength);whole(3,n=>line([[-.12,.04,.62*n+.43],[0,.04,.62*n+.64],[.12,.04,.62*n+.43]],C,.018,strength*.71))}
   if(dashes&&stage.reach>.1&&liveCondition()){let past=Rig.sample(w,s,max(0,tm-1.18));body(past.parts,.28*strength,[0,0,0],true)}
   if(w.wid===12&&strength>.08){let earlier=Rig.sample(w,s,min(s.clipEnd,tm+1));let dark=earlier.parts.map(b=>({...b,p:[b.p[0],b.p[1]*.10,b.p[2]+b.p[1]*.64],size:[...b.size]}));body(dark,.17*strength,[0,0,0],true)}
   if(form)mark(P,C,1.54,.25*alive)
 }
 function liveCondition(){return stage.reach<1||tail<2}

 awakening();behind();
 if(!opts.clean&&glow>.001){
 ctx.save();ctx.globalCompositeOperation='screen';
 ctx.globalAlpha=glow;
 const lead=bound(.13+.87*rel),impactNow=first>=0,uc=age>=0?1:.27+.5*rel;
 const volume=.33+.67*rel,show=impactNow?1:rel*rel*.72,step=(hit+.5)/count,
 charge=(at,c=C,r=.29)=>{mark(at,c,r,.35+.36*wide);spark(at,r*.24,B,.6+wide*.25,tm*.21)};
 const endAt=(a,b)=>mix(a,b,lead),lifted=(v,dy)=>point(v,0,dy,0);
 const axisChain=point(H0,1.44,.15,-.51),helper=point(H0,1.12,-.23,.34),flame='#FF7749',violet='#B892FF',ink='#5060AB';
 const shoot=(from,to,c=C,b=.048,op=1)=>{let u=endAt(from,to);ray(from,u,c,b,op);mark(u,c,b*4,.44*op)};
 const kick=age>=0?bound(age/4):0,turn=tm*.097;
 const gates=n=>{let side=n%2?1:-1;return point(H0,side*.52,(n%3-.94)*.32,(n/count-.5)*.75)};
 const sprayRay=(from,to,n,c=C,x=.45,y=.46)=>whole(n,(h,f)=>curve(from,endAt(from,point(to,(f-.5)*x,(rand(h+3)-.5)*y,0)),[(f-.5)*.12,.075,0],h%3?c:B,.012,.79));
 const fillRing=(o,r,c=C,op=.6)=>{let ps=circle(o,r,c,op,.015);plane(ps,c,op*.095)};
 const fanGround=(o,r,half,n,c=C,op=1)=>whole(n,(i,f)=>{let ang=(2*f-1)*half*rad;bolt(o,flat(o,r,ang),.12,i%2?B:c,op,i+1,7,.021)});
 const shock=(o,r,c=C,v=1)=>{glowRing(o,r*(.58+.42*sweep),c,v,.032);glowRing(o,r*(.44+.24*sweep),B,v*.48,.014)};
 const claw=(o,dir=1,size=.58,n=3,col=C,op=1)=>whole(n,(i,f)=>slash(point(o,0,(f-.5)*.29,(f-.5)*.19),size,dir*69,dir*-82,i%2?B:col,.069,.43*dir,op));
 const hitcol=[...Array(10)].map((_,i)=>i%2?B:C);
 switch(k){
 // 昊天锤，重心落在不同的接触面
 case 101:{
   animTrail('tip',C,.82,2.1);let b=floor(F);
   if(impactNow){fanGround(b,1.98,51,5);spray(b,14,.89,gold,0,1,3);shock(b,.70,C,.64)}
   break}
 case 102:{
   for(let l of [-1,1]){let a=mix(F,point(P,.28*l,-.33,.02),rel);panel(a,.201,.42,l*.96,C,.87);whole(3,p=>spark(point(a,0,.055+p*.15,.11),.044,gold))}
   break}
 case 103:{
   animTrail('tip',gold,1,2.42);
   whole(3,h=>{let f=ind(h);if(f>.01){slash(point(A,0,0,.33),1.12,...[[-49,19],[3,112],[125,-48]][h],h===2?B:C,.112,.3+h*.21,f);
    if(h===2)panel(point(F,0,-.146,0),.33,.37,.3,gold,f);spray(F,8,.50,C,h,f)}});
   break}
 case 104:{
   whole(6,(i,f)=>{let b=flat(O,1.72*volume,i*PI/3);let p=mix(flat(O,.6,i*PI/3,.94),P,rel);if(!impactNow)feather(p,P,.14,C,.87);else{ray(O,b,C,.044);spire(b,point(b,0,.33,.14),.11,gold);spray(b,4,.29,B,i,.79,3)}});mark(P,gold,.84,1-kick);break}
 case 105:{
   let x=floor(F);whole(7,(q,f)=>{let v=phase(tm,a-2+f*1.9,a+f*.1)*(1-phase(tm,a+f*2,a+3+f*2));
    let b=point(mix(x,Z,f),0,.24*v,0),l=.28;plane([point(b,-l,0,-.12),point(b,l,0,-.12),point(b,l,0,.12),point(b,-l,0,.12)],C,.15+.24*v,B);if(v>.2)ray(point(b,-l,0,.12),point(b,l,0,.12),gold,.023,.64)});
   shoot(x,Z,B,.047);break}
 case 106:{
   whole(9,n=>{let u=ind(n),base=point(O,0,0,-(hit-n)*.23);if(u>.01){let c=point(base,((n%3)-1)*.35,.7+n%3*.23,.59);slash(c,.58,n%3===0?-74:103,n%3===0?55:-53,n%2?B:C,.094,(n%3-1)*.54,u);lattice(point(base,0,.03,.76),.23,3,gold,u,n*2)}});animTrail('tip',C,.69,1.19);break}
 case 107:{
   whole(7,n=>{let g=flat(F,.324,n*T/7);ray(mix(G,F,.49),g,C,.015,.79);spark(g,.042,B,.66)});mark(F,C,.85,.49);if(impactNow){lattice(O,1.50,4,gold,.84,PI/4);shock(O,1.84,C,.58);spray(O,20,1.29,C,0,.56,3)}break}
 case 108:{
   whole(4,n=>{let h=flat(Tg,.94,n*PI/2+PI/4);spire(h,lifted(h,.45),.065,C);line([h,Tg],gold,.012,.44)});
   let core=lifted(Tg,2.61-2.28*rel);panel(point(core,0,-.19,0),.42,.47,1.42,B);ray(core,lifted(core,.82),C,.096,.89);spark(lifted(Tg,.19),.31,C);
   if(impactNow){spray(Tg,13,1.15,C,0,1,3);shock(Tg,.97)}break}
 case 109:{
   shoot(point(G,0,-.17,0),aim,gold,.042);whole(3,n=>{let f=ind(n),b=[0,.045,1.75+n*.82];
    if(n>=hit-1)for(let l of [-1,1]){let top=point(b,.31*l+f*.27*l,.47+n*.4,f*.19*l);spire(point(b,.22*l,0,0),top,.17,n===hit?gold:C,n===hit?.71:.18);if(n===hit)bolt(top,b,.1,B,.82,n)}
   });break}
 case 110:{
   let h=.2+1.88*(1-rel)+kick*.24;
   whole(4,n=>{let q=n*T/4+PI/4,p=flat(Tg,1.1,q);spire(p,flat(Tg,1.10-rel*.82,q,h),.19,C,.71);ray(p,flat(Tg,1.1,q+PI/2),B,.026,.64)});
   let ctr=lifted(Tg,h);lattice(ctr,.76,4,C,1,PI/4);mark(ctr,C,1.09,.57,.23);if(impactNow){spray(Tg,23,1.25,B,0,.72,1);shock(Tg,1.22)}break}
 // 蓝电霸王龙，沿骨节、链路、落雷序列放电
 case 201:{whole(3,(n,f)=>{let v=point(R,(f-.5)*.21,.06,.19);bolt(j.elbowR,v,.069,B,.82,n);slash(point(v,0,(f-.5)*.36,.25),.78,38,-68,C,.082,.39,volume)});break}
 case 202:{bolt(R,endAt(R,H0),.14,C,hit?.37:1,5,11,.043);bolt(L,endAt(L,H0),.08,B,.56);
   if(hit===1){bolt(H0,axisChain,.23,B,.94,2,9,.036);spark(axisChain,.20,C)}else if(impactNow)spark(H0,.21,C);break}
 case 203:{whole(5,(n,f)=>{let p=point(P,(f-.5)*.39,.29*sin(f*PI)-.08,-.28),b=lifted(p,volume*.51);spire(p,b,.041,C);
   if(impactNow)bolt(b,flat(O,1.42,n*T/5),.15,C,.91,n);else spark(b,.094,C)});spray(P,12,.95,blue,0,.65,3);break}
 case 204:{whole(3,n=>{let a=lifted(O,.27+.4*n);let p=lattice(a,.43,6,n%2?B:C,.72,.28+n*.41);whole(6,f=>line([p[f],flat(a,.44,f*T/6+.69+n*.41,.34)],violet,.011,.54))});
   if(impactNow)whole(7,n=>bolt(flat(O,.42,n),flat(O,1.29,n),.10,C,.79,n));break}
 case 205:{let p=point(R,0,.03,.4*rel);
   for(let f of [-1,1]){feather(point(R,f*.05,0,0),point(p,f*.21,.3,0),.063,B);bolt(point(p,f*.21,.3,0),endAt(p,aim),.075,C,.79,3+f)}
   streak(p,endAt(p,aim),blue,.14);break}
 case 206:{let a=(hit-2)*.085;whole(5,(i,f)=>{let b=flat(M,2.69,(f-.5)*1.37+a,(i%2?.24:-.27));
   let x=bolt(M,endAt(M,b),.22,i===2?B:C,.75,i+hit,13,.018);bolt(x[7],point(x[10],f*.37,.34-i*.067,.18),.14,blue,.62,i,5,.009)});break}
 case 207:{for(let f of ['R','L']){let v=j['wing'+f+'0'];bolt(P,v,.13,B,.93,hit);whole(3,(n,a)=>bolt(v,flat(O,1.75,(f==='L'?1:-1)*(.58+a*1.5)),.19,C,.7,n+hit))}
   shock(O,1.56,C,.47);if(hit===3)bolt(j.hip,j.head,.08,B,1);break}
 case 208:{let p=point(Tg,.28*(hit-1),2.59,0),b=point(Tg,.16*(hit-1),0,0);
   slash(p,.38,171,358,blue,.082,.31,.8);let arcs=bolt(p,endAt(p,b),.28,B,1,hit,13,.047);whole(hit*2,(n,f)=>bolt(arcs[4+n],point(b,(f-.5)*1.59,.02,(n%2?1:-1)*.41),.15,C,.82,n));if(impactNow)shock(b,.84,C,.63);break}
 case 209:{let h=endAt(P,aim);ray(P,h,B,.064);let axis=bolt(P,h,.19,C,.87,2,15,.024);
   whole(10,(n,f)=>{let v=axis[n+3];circle(v,.13+f*.11,C,.64,.017,1,6,f*PI);spire(v,point(v,0,.24+f*.21,-.05),.064,C,.68)});claw(h,1,.31,2);break}
 case 210:{lattice(Tg,1.07,9,C,.82);
   whole(9,n=>{let v=flat(Tg,1.07,n*T/9),u=lifted(v,1.98+.28*cos(n*3));line([v,u],C,.007,n>=hit?.29:.09);
    if(n>=hit)spark(u,.080,B,.85);if(n===hit||n===hit-1)bolt(u,endAt(u,Tg),.21,n===hit?B:C,n===hit?1:.35,n,11,.037)
   });mark(Tg,C,.79,.57);break}
 // 邪火凤凰，细火芯、羽轴和大幅开合
 case 301:{let b=endAt(M,aim);ray(M,b,gold,.077);for(let f of [0,PI])helical(M,b,.109,2.22,flame,.88,f-.41*tm);spray(b,9,.29,C,1,.85);break}
 case 302:{whole(3,n=>bolt(Tg,flat(Tg,.99,n*T/3),.11,C,.9,n));
   whole(7,(n,f)=>{let a=flat(Tg,.31,n*T/7),b=flat(Tg,.73,n*T/7,volume*(1.29+.66*sin(f*PI)));feather(a,b,.139,n%3?C:gold,volume)});
   if(impactNow){ray(Tg,lifted(Tg,2.32),B,.082);spray(Tg,16,1.21,gold,0,.83)}break}
 case 303:{guarding(O,.64-.22*rel,1.64,6,'#BE9582',.7,.21);bolt(j.hip,j.head,.15,gold,volume);if(impactNow)spray(P,14,.72,grey,.23,.84,3);
   mark(P,flame,.81,.61);break}
 case 304:{let o=point(O,0,.68,0);whole(18,n=>{let q=n*T/18+turn;
   feather(flat(o,1.29*volume,q),flat(o,1.66*volume,q+.44,.19+.12*sin(n*1.76)),.107,n%3?C:gold,.84-kick*.38)});circle(o,1.44*volume,C,.74,.036);if(impactNow)spray(o,20,1.71,flame,0,.62);break}
 case 305:{whole(4,n=>{let a=point(Tg,n%2?.72:-.7,2.39,1.6*(n/3-.5)),v=flat(Tg,.49,n*1.57),f=ind(n);
   if(n>=hit)spark(a,.13,B,.91);if(f>.01){streak(a,v,C,.20,f);spray(v,8,.71,gold,n,f)}});break}
 case 306:{for(let f of [-1,1]){let a=point(base,f*.18,.93,.03);curve(a,F,[.34*f,.1,.11],C,.043,.89);feather(point(a,f*.12,.23,0),point(P,0,.04,.69),.157,gold,.67)}
   helical([0,.86,0],point(P,0,0,.58),.20,1.26,C,.81,tm*.12);break}
 case 307:{wing(P,1.88,.12,9,C,.88,volume);whole(9,(n,f)=>{let u=flat(O,2.57,(f-.5)*1.66,.14+.37*sin(PI*f));feather(P,endAt(P,u),.088,n%2?gold:flame,.57)});
    if(impactNow)fanGround(O,2.54,50,5,C,.7);break}
 case 308:{whole(10,n=>{let pt=point(P,(n%2-.5)*1.22,.64+.32*sin(.8*n),.74+.37*Math.floor(n*.5)),end=flat(Tg,.44,n*T/10,.06);
   if(n>=hit){curve(P,pt,[n%2?.21:-.21,.32,-.12],C,.015,.55);spark(pt,.073,B,.84)}
   if(n===hit){streak(pt,endAt(pt,end),gold,.16);spray(end,8,.46,flame,n,1,3)}});break}
 case 309:{whole(9,n=>{let u=flat(O,1.78,n*T/9);feather(u,point(u,0,volume*(.83+.29*cos(n)),.07),.115,C,.89);bolt(u,mix(u,O,.44+.33*sin(n+turn*1.6)),.12,flame,.67,n,5,.016)});
   circle(O,1.77,gold,.64,.02,0,9);mark(O,C,1.77,.22,.28);break}
 case 310:{let v=lifted(Tg,1.41);wing(v,1.93,.2,11,C,.95,volume);
   feather(Tg,point(v,0,.71,-.2),.21,gold,.94);whole(15,n=>{let p=flat(Tg,1.12,n*T/15);feather(p,lifted(p,volume*(.38+.46*rand(n))),.09,n%3?C:gold,.93)});spray(v,17,1.01,C,1,.64,3);break}
 // 白虎，横纹、肩撞、掌印
 case 401:{let q=endAt(M,aim);streak(M,q,C,.24);ray(M,q,B,.079);
   whole(3,n=>circle(mix(M,q,.24+n*.23),.179+n*.027,'#6886AD',.94,.037,1,25,.77,T*.73));break}
 case 402:{guarding(O,.70-.23*rel,1.68,4,C,.89,.33);for(let f of [-1,1])feather(point(P,f*.26,0,.2),point(P,f*.23,-.52,.25),.113,B,.79);
   charge(P,B,.24);break}
 case 403:{whole(7,n=>{let f=phase(tm,.14*n,a+.16*n);line([point(O,-.32,.23+n*.19,.11),point(O,0,.13+n*.19,.25),point(O,.32,.23+n*.19,.11)],n%2?gold:B,.028,f,.77)});
   for(let x of [L,R])mark(x,gold,.43,.49);break}
 case 404:{whole(6,n=>{let v=flat(Tg,.58,n*T/6),u=point(Tg,n%2?.86:-.86,2.55,n%2?-1.24:1.15);
   if(n<=hit&&impactNow)circle(v,.113,B,.82,.021);if(ind(n)>.02)streak(u,v,C,.135,ind(n))});break}
 case 405:{let p=point(P,0,.25,-.37);
   for(let f of [-1,1]){spire(point(p,f*.39,0,0),point(p,f*.63,.55,-.08),.21,C,.72);feather(point(p,f*.28,-.08,.38),point(p,f*.23,-.44,.34),.093,B)}
   whole(3,n=>circle(point(O,0,.39+n*.29,0),(.98+.24*n)*volume,C,.67,.027,0,34,n*.64,T*.76));break}
 case 406:{let x=hit?R:j.armR;if(!hit){whole(3,n=>circle(point(x,0,0,.13*n),.45-.05*n,C,.73,.022,1,30));animTrail('armR',C,.64,2.8)}
   else {let a=floor(R);fillRing(a,.27,B,.76);whole(4,(n,f)=>fillRing(flat(a,.385,(f-.5)*2.27),.10,C,.78));shock(a,.77)}break}
 case 407:{for(let f of [-1,1]){let b=point(O,f*.46,0,.64);spire(b,point(P,f*.53,.16,-.09),.166,C,.64);circle(b,.27,B,.82);whole(3,n=>feather(point(P,f*.24,.19,-.04),point(P,f*.68,-.14+n*.14,.03),.042,n%2?C:B))}guarding(O,.7,1.64,4,C,.55,.53);break}
 case 408:{whole(4,n=>{let v=point(O,0,0,(n-1.5)*.64);curve(point(v,-1.47,0,0),point(v,1.47,0,0),[0,.02,.17],n===hit?B:C,.046,n<=hit?1:.16)});lattice(O,1.74,8,C,.55);break}
 case 409:{whole(5,(n,f)=>{let p=mix(M,aim,(.17+.75*f)*lead);circle(p,.18+f*.59,C,.71,.022,1,24,.74*f,4.83)});for(let f of [-1,1])bolt(M,endAt(M,point(aim,f*1.04,.06,0)),.15,B,.74,1+f);spray(aim,9,.5,C,0,show,3);break}
 case 410:{fillRing(O,.77,C,.61);whole(4,(n,f)=>{let a=flat(O,1.24,(f-.5)*2.48);circle(a,.286,B,.71,.022);let b=lifted(a,2.05-.38*kick);curve(b,point(P,0,.77,0),[0,.23,0],C,.042,.81);feather(b,point(P,0,.63,0),.24,C,.59)});guarding(O,1.28,2.11,5,C,.49,turn);break}
 // 七杀剑，同一把剑的横、刺、挑、插、震、引、穿、劈、反、御
 case 501:{
   animTrail('tip',C,1,2.3);let v=point(P,0,-.21,.05);
   let arc=(r,h)=>table(29,f=>flat(v,r,(.5-f)*1.92,h*sin(f*PI)));
   let x=arc(1.68,.09),y=arc(1.45,-.02);plane([...x,...y.reverse()],C,.28*volume);line(x,B,.024,volume,.88);line(arc(1.75,.16),C,.012,rel*.61);break}
 case 502:{
   let end=point(aim,0,.03,.34);
   if(!impactNow){charge(G,B,.36);let a=point(G,0,0,.17);whole(5,(n,f)=>curve(flat(a,.47,f*T-.14),G,[0,.12,0],C,.014,.54));line([G,end],C,.009,.32*rel);break}
   let source=point(G,0,.015,-.12);
   mark(H0,C,.84,.45);mark(G,C,.54,.48);
   // 同帧贯通，随后只把两侧浪尖向外推
   for(let sign of [-1,1]){
    const wave=(amp,offset)=>table(34,f=>{
     let y=sin(PI*f)**.82*amp*(.81+.16*sin(f*7+tm*.61));
     return point(mix(source,end,f),sign*(.12+kick*.15)*sin(f*PI),sign*y,offset*f)
    });
    let v=wave(.16+.14*kick,.05),low=wave(.04,0);
    plane([...v,...low.reverse()],C,.113);line(v,C,.024,.74,.98);
    line(wave(.32+.17*kick,-.02).slice(4,25),C,.009,.54);
    line(wave(.26+.19*kick,0).slice(10,31),B,.012,.69,.69)
   }
   whole(5,n=>{
    let f=.17+.13*n+.04*kick,u=n%2?1:-1,hh=u*(.12+.055*n+.06*kick);
    let c=point(mix(source,end,f),0,hh,0),v=point(c,0,u*.033,.34+.06*rand(n));
    feather(point(c,0,0,-.16),v,.036,n%2?C:B,.92);line([point(c,0,0,-.35),c],C,.009,.77);
   });
   ray(source,end,C,.085);ray(source,end,white,.026,.93);spark(end,.12,B,.85);
   if(!miss){line([point(H0,0,-.37,-.10),point(H0,0,.54,.16)],B,.025,1,1);spray(H0,11,.48,C,-.3,.82)}
   break}
 case 503:{
   animTrail('tip',C,.83,2.74);let b=endAt(P,aim);feather(point(P,0,-.57,.24),point(b,0,.37,0),.38,C,.59);
   slash(point(b,0,0,-.38),.78,-71,82,C,.163,.12,volume);shoot(P,aim,B,.047);
   if(impactNow)line([[-.21,.04,.55],[0,.04,.83],[.21,.04,.55]],B,.026,.96,.8);break}
 case 504:{let ps=lattice(O,1.62,7,C,.62,.17);
   ps.forEach((p,n)=>{let d=lifted(p,1.45*(1-rel)),q=point(mix(d,lifted(O,d[1]-.02),.21),0,.87,0);
    feather(q,d,.073,C,.98);let g=mix(q,d,.25);ray(point(g,-.16),point(g,.16),B,.024);
    if(impactNow)ray(p,ps[(n+3)%7],n%2?C:B,.014,.79)});
   mark(O,C,1.04,.34,.27);break}
 case 505:{whole(4,n=>{let h=flat(O,1.68*lead,n*PI/2);let pp=bolt(O,h,.154,C,.92,n,9,.029);bolt(pp[5],flat(O,1.39*lead,n*PI/2+.27),.10,B,.72,n+4,6,.011);spark(h,.086,B,.8)});
   if(impactNow)glowRing(O,1.68,C,.65,.017);break}
 case 506:{whole(6,(n,f)=>{let b=point(Tg,0,0,(f-.5)*1.79),tall=point(b,0,2.7,-.61+f*.43),opacity=ind(n);
    if(n>hit)line([tall,point(tall,0,-.21,.068)],C,.018,.53,.67);
    if(opacity>.01)whole(3,(p,g)=>{let x=(g-.5)*.89,v=point(tall,x,-g*.26,.024*p),h=point(b,x,0,0);line([v,h],C,.011,.82*opacity);feather(mix(v,h,.49),h,.049,n%2?C:B,opacity);spark(h,.13,B,opacity)})
   });break}
 case 507:{
   let end=point(F,0,0,.06);for(let n of [-1,1])curve([0,1,-.26],end,[0,n*.20,0],C,.027,.84);
   feather([0,1,-.08],end,.29,C,.37);if(impactNow&&first>1.5)whole(7,(n,f)=>{let a=point(P,(f-.5)*.79,-.66,-.39),b=point(a,(f-.5)*.32,1.08+.41*sin(f*PI),-.12);feather(a,b,.052,C,.82)});break}
 case 508:{animTrail('tip',C,.82,2.12);
   whole(9,(n,f)=>{let a=(f-.5)*1.80,b=flat(O,2.7*lead,a),u=point(b,0,.27+.33*sin(f*PI),-.29);
    if(n%2){spire(mix(O,b,.75),u,.201,'#8BADC6',.84);bolt(floor(F),b,.11,B,.64,n)}else curve(floor(F),b,[sin(a)*.19,.24,0],C,.034,.87)
   });break}
 case 509:{
   let b=point(aim,0,.08,.21);let p=point(O,0,.39,.12);
   streak(p,point(b,0,.43,0),ink,.15,hit?.52:1);
   if(hit){streak(point(P,0,.65,.31),point(b,0,-.45,0),B,.153);if(!miss)spark(H0,.26,B,.89)}
   animTrail('tip',hit?B:ink,.91,2.45);break}
 case 510:{whole(4,n=>{let q=n*PI/2,u=flat(O,1.54-.29*ind(n),q);panel(u,.97,1.78,-q,n===hit?B:C,n<=hit?n===hit?.8:.3:.08);
   if(n===hit)whole(5,(m,g)=>{let v=point(u,(g-.5)*1.69*cos(q),0,-(g-.5)*1.69*sin(q));feather(lifted(v,1.80),v,.057,B,.80)})});lattice(O,1.84,4,C,.49,PI/4);break}
 // 六翼天使，根羽、羽脉和六向关系
 case 601:{animTrail('tip',gold,.91,2.43);slash(point(P,0,-.3,.27),1.26,86,-52,gold,.25,-.39,volume);
   whole(3,(n,f)=>feather(point(F,(f-.5)*.54,.35*f,0),point(F,.16,.46-kick*.23,.61+f*.13),.068,B,.94));break}
 case 602:{for(let f of [-1,1]){curve(point(base,f*.31,.81,-.24),point(O,f*.31,.94,.15),[f*.1,.29,.05],B,.026,.88);if(impactNow)feather(point(O,f*.44,1.21,.28),point(O,f*.08,.39,.43),.199,C,.86)}
   if(impactNow)guarding(O,.49,1.3,3,C,.61);break}
 case 603:{whole(19,(n,f)=>{let p=flat(Tg,.88*sqrt(f),n*2.399),top=lifted(p,1.74+.61*rand(n)),b=lifted(p,(1-rel)*1.48+.20*rand(n));
   line([top,b],C,.009,.43);feather(lifted(b,.31),b,.037,n%2?C:white,.85)});shock(Tg,1.01,B,.67);break}
 case 604:{whole(6,n=>{let b=flat(O,1.22,n*T/6,.87),p=endAt(P,b);
   curve(P,p,[0,.21,0],B,.012,.61);feather(lifted(p,.39),point(p,0,-.27,.09),.148,n%2?C:B,.89)});
   guarding(O,.49,1.63,4,C,.49,.14);break}
 case 605:{let b=endAt(G,aim);for(let f of [-1,1]){let a=point(G,0,.16*f,0);curve(a,b,[0,.083*f,0],C,.028);feather(a,b,.125,C,.4)}
   if(impactNow)ray(G,b,white,.038);break}
 case 606:{whole(5,n=>{let op=ind(n),p=point(M,0,0,.85+1.44*sweep);
   if(op>.012){circle(p,.57+.1*wide,C,.77*op,.029,1,24,.58,5.47);whole(5,(m,f)=>{let q=point(p,f-.5,.29*sin(f*2*PI),0);feather(point(q,0,.09,-.35),q,.057,B,op)})}
   });sprayRay(M,aim,3,C,.9,.7);break}
 case 607:{for(let f of ['L','R'])whole(3,n=>{let a=j['wing'+f+n];if(a){ray(P,endAt(P,a),gold,.035,.83);spark(a,.13,B,.9)}});
   if(impactNow){spray(point(P,0,.63,0),16,.87,white,0,.59,2);shock(O,1.8,C,.62)}break}
 case 608:{whole(6,n=>{let b=flat(O,1.79,n*T/6);feather(O,b,.102,C,.75);if((n+hit)%2===0)ray(b,lifted(b,.73),B,.024,.67)});
   circle(point(O,0,.31+.16*hit,0),1.64,C,.68,.024,0,37,.3*hit,T*.93);break}
 case 609:{let b=point(Tg,0,0,(hit-1)*.37);for(let f of [-1,1]){let u=point(b,f*.8,2.45,-.2);feather(u,lifted(b,1.68),.122,B);
   ray(lifted(b,1.70),point(b,f*.38,1.91,0),C,.038)}
   streak(lifted(b,2.15),b,C,.106+.065*hit);glowRing(Tg,.97,B,.64,.02);break}
 case 610:{let p=point(P,0,.09,.21),b=endAt(p,aim);circle(lifted(P,.65),.55,C,.71,.026,1,50,turn,5.54);
   streak(p,b,C,.21);whole(12,(n,f)=>{let x=mix(p,b,f);feather(x,point(x,n%2?.64:-.64,(n%2?.32:-.32)+.12*sin(f*PI),.27),.062,n%2?B:C,.66)});
   ray(p,b,B,.05);break}
 // 蓝银皇，所有根从地面长出
 case 701:{if(miss)break;for(let f of [0,PI]){helical(Tg,lifted(Tg,.78*volume),.24,.74,green,.86,f+rel,1);feather(lifted(Tg,.46),point(Tg,cos(f)*.26,.79,.03),.077,B,.94)}
   spark(lifted(Tg,.49),.105,B);break}
 case 702:{whole(8,n=>{let p=flat(Tg,.85,T*n/8),b=lifted(Tg,1.91*rel);let pts=curve(p,b,[.45*sin(T*n/8),.46*rel,.45*cos(T*n/8)],n%2?C:green,.047,.86);feather(pts[9],point(pts[11],.104,.092,.021),.067,B,.83)});lattice(Tg,.85,8,C,.64);break}
 case 703:{let b=endAt(R,aim);helical(R,b,.089,3.2,C,.88,tm*.11);ray(R,b,blue,.041);feather(mix(R,b,.66),b,.095,gold,1);spark(b,.16,gold);break}
 case 704:{whole(4,n=>{let dir=n*PI/4,b=lifted(Tg,.04+n*.054);whole(4,(m,f)=>{let p=flat(b,(f-.5)*1.41,dir+PI/2);let r=sqrt(1-((f-.5)*1.41)**2);let v=flat(p,r,dir),a=flat(p,r,dir+PI);
    if(n<=hit){curve(a,v,[0,n===hit?.31:.04,0],n===hit?B:C,.021,n===hit?.89:.50);feather(a,lifted(a,.14),.037,C,.8)}})});circle(Tg,1,C,.7);break}
 case 705:{whole(3,n=>{let p=flat(Tg,.43,T*n/3);if(n<=hit){whole(4,(i,f)=>{let b=flat(p,.17,T*i/4);spire(b,point(b,.06,.51+.41*n+.4*f,.12),.082,n===hit?C:blue,n===hit?.94:.35)})}else glowRing(p,.3,C,.54)});break}
 case 706:{let c=mix(P,H0,.39);circle(c,.67,B,.77*(1-rel*.57),.022,1,6);
   whole(17,(n,f)=>{let a=flat(O,2.51,(f-.5)*1.68,.43+rand(n)*1.2),v=endAt(c,a);feather(mix(c,v,.69),v,.094,n%2?C:B,.88)});break}
 case 707:{for(let f of [-1,1]){let b=point(O,f*.96,1.46,-.58);feather(point(O,0,.63,-.33),b,.164,C,.82);curve(O,point(O,0,.27,1.94),[f*.35,1.27,0],green,.05,.89)}
   whole(7,n=>{let b=flat(O,1.79,n*T/7);feather(b,lifted(b,.41),.115,B,.67)});break}
 case 708:{for(let n of [0,1,2]){let b=endAt(P,aim);helical(P,b,.144+.049*n,1.5,n===hit?gold:C,n===hit?1:.56,tm*.30+n*T/3)}
   for(let l of [-1,1])curve(point(H0,.38*l,.14,-.26),aim,[l*.26,.19,0],B,.022,.88);break}
 case 709:{for(let l of [-1,1]){let r=.89+l*.24;whole(10,n=>{let a=n*T/10+turn*l,v=flat(Tg,r,a,.32-.22*l);feather(v,flat(Tg,r,a+l*.67,.48-.25*l),.11,l===1?C:B,.84)});
   helical(Tg,lifted(Tg,.56),r,l,C,.63,turn*l,1)}break}
 case 710:{whole(8,n=>{let v=flat(O,1.80,n*T/8),h=point(v,0,(1.74+.24*rand(n))*volume,.03);
   curve(v,h,[.1,0,.07],C,.038,.81);for(let f of [-1,1])feather(h,point(h,f*.47,.21,f*.12),.096,B,.74);
   if(n%4===hit)ray(v,h,gold,.03,.92)});circle(O,1.80,C,.66);break}
 // 碧磷蛇皇，毒雾压低，时间停滞以悬珠表达
 case 801:{let c=endAt(R,H0);curve(R,c,[.11,.14,0],C,.036);for(let l of [-1,1]){let p=point(c,l*.107,0,0);feather(point(p,0,.37,-.12),p,.045,B,.94);if(impactNow&&!miss)mark(p,C,.144,.8)}break}
 case 802:{let a=lifted(Tg,.22);mark(a,violet,1.37,.52,.32);whole(3,n=>{circle(lifted(Tg,.09*n),.89-.08*n,n%2?violet:C,.66,.021,0,35,turn+n*2.11,4.73)});
   whole(9,n=>{let u=flat(Tg,.77*rand(n),2.4*n,.21+rand(n+4)*.26);mark(u,C,.28,.32,.71)});break}
 case 803:{for(let l of [-1,1]){let q=point(j.head,l*.56,.07,-.25);feather(point(P,0,-.41,-.21),lifted(q,.4),.32,C,volume);
   circle(q,.124,B,.67,.021,1,20);ray(point(q,0,-.09),point(q,0,.09),gold,.03,show)}fanGround(O,2.13,52,4,C,.4);break}
 case 804:{let h=point(O,0,.29,0);animTrail('tail',C,.83,3.61);circle(h,1.67*volume,C,.83,.055,0,47,turn,5.67);
   whole(12,n=>{let a=n*T/12+turn;feather(flat(h,1.62*volume,a),flat(h,1.74*volume,a+.31,.11),.051,B,.78)});break}
 case 805:{let pts=helical(O,lifted(O,1.73),.48,3,green,.84,-turn,1);
   whole(18,n=>feather(pts[n*2],pts[n*2+2],.088,n%2?C:B,.81));
   if(impactNow)whole(9,n=>feather(flat(O,.49,n*T/9,.82),flat(O,1.28,n*T/9,.58),.064,C,.73));break}
 case 806:{whole(4,n=>{let pts=table(43,f=>point(Tg,(n-1.5)*.29+.13*sin(f*11.4+tm*.13),.068+.03*n,(f-.5)*1.64));
   line(pts,n%2?C:violet,.022,.88,.55);if(n===0||n===3)whole(6,m=>{let a=pts[m*8];ray(a,lifted(a,.47*(1-kick)),C,.011,.53)})});fillRing(Tg,.94,violet,.55);break}
 case 807:{whole(4,n=>{let p=table(24,f=>flat(O,(.79+n*.57)*lead,(f-.5)*2.09,.21+.09*cos(4*f+n+turn)));
   line(p,n===3?C:violet,.049,.75,.75);plane([O,...p],violet,.061)});
   for(let u of [-1,1])curve(M,point(H0,0,.11,0),[.55*u,.41,0],C,.025,.73);break}
 case 808:{let freeze=min(tm,a)*.15;whole(16,(n,f)=>{let p=flat(O,.62+rand(n+2)*1.14,n*2.4+freeze,.31+rand(n)*1.42);
   circle(p,.063+rand(n+5)*.043,n%2?C:blue,.76,.013,2,17);spark(point(p,0,.05,.028),.04,B,n%4===Math.floor(tm/2)%4?.88:.38)});
   circle(O,1.73,blue,.49,.014);break}
 case 809:{let v=endAt(P,aim);for(let h of [0,PI])helical(P,v,.13,2.75,h?blue:C,.91,h+tm*.19);
   whole(8,(n,f)=>{let p=floor(mix(P,v,f));feather(point(p,-.12,0,-.08),point(p,.17,0,.08),.061,C,.62)});break}
 case 810:{whole(9,n=>{let p=flat(Tg,1.12,n*T/9);curve(p,Tg,[.101,.05,.21],n%2?C:violet,.028,.85);
   if(n%3===0)spire(p,point(mix(p,Tg,.25),0,.59,0),.12,B);mark(mix(p,Tg,.61),violet,.63,.30,.48)});
   mark(point(Tg,0,.22,0),green,1.02,.34,.42);break}
 // 幽冥灵猫，短残影与交替爪击
 case 901:{for(let l of [-1,1])curve(point(base,l*.18,.09,-.12),point(O,l*.1,.14,0),[.04,.04,0],C,.025,.93);
   if(impactNow)claw(point(R,0,0,.11),1,.43,3,C,.95);animTrail('tail',C,.81,2.3);break}
 case 902:{whole(6,n=>{if(n>hit||n<hit-2)return;let u=point(A,0,.11-.038*n,.71+.036*n);claw(u,n%2?1:-1,.78,3,n%2?C:B,n===hit?volume:.16)});
   animTrail(hit%2?'palmR':'palmL',C,.85,1.33);break}
 case 903:{for(let f of [-1,1]){let a=point(A,0,.078*f,.3);curve(a,endAt(a,aim),[0,f*.122,0],B,.019,.91);feather(a,endAt(a,aim),.081,violet,.54)}
   animTrail('palmR',C,.83,2.51);break}
 case 904:{body(Rig.sample(w,s,0).parts,.28*(1-progress),[0,0,0],true);if(impactNow){body(Rig.sample(w,s,a).parts,.48,[.28,0,.19],true);claw(point(H0,0,.14,-.21),hit?-1:1,.52,3,hit?B:C,.97);for(let l of [-1,1])spire(point(P,l*.13,.41,.09),point(P,l*.18,.64,.0),.079,B,.75)}break}
 case 905:{whole(3,n=>{let a=flat(Tg,.68,[1.95,-1.95,0][n]),f=ind(n);
   if(n>=hit||f>.02){let p=point(a,0,1.21,0);curve(a,p,[.15,.23,-.14],C,.032,.49);if(n===2)curve(a,point(a,.14,.49,.51),[0,-.11,.17],B,.018,.8);
   if(f>.02){claw(mix(p,H0,.54),n%2?-1:1,.53,3,C,f);ray(p,H0,C,.019,f)}}});break}
 case 906:{let q=hit?H0:R,b=hit?R:H0;curve(q,endAt(q,b),[.23,.25,.08],C,.026,.91);
   if(impactNow){curve(H0,axisChain,[-.15,.34,.11],B,.026,.91);claw(H0,hit?-1:1,.39,2,hit?B:C)}break}
 case 907:{let h=point(P,0,.21,.33);for(let l of [-1,1]){feather(point(O,0,.32,-.17),point(h,l*.33,.21,.06),.164,C,.61);
    curve(point(O,0,.52,-.43),point(h,l*.21,.29,.05),[l*.29,.51,-.27],violet,.039,.94)}
   animTrail('tail',B,.79,3.42);break}
 case 908:{whole(6,n=>{let b=flat(Tg,.95,T*n/6),f=ind(n);if(n<=hit){circle(b,.113,C,.53,.024);whole(3,(m,q)=>mark(flat(b,.14,T*n/6+(q-.5)*1.34),B,.061,.83))}
   if(f>.01){streak(lifted(b,.37),H0,C,.067,f);claw(H0,n%2?-1:1,.47,2,B,f)}});break}
 case 909:{if(miss)break;whole(9,n=>{let v=point(H0,(n%2-.5)*.31,.53-.132*n,(n%3-1)*.19);
   if(n>=hit)slash(v,.237,158,319,n%3===2?B:C,n%3===2?.083:.038,n%2?1:-1,n===hit?.93:.33);
   if(n===hit&&impactNow)spray(v,6,.48,B,n,.93)});break}
 case 910:{whole(3,n=>{let v=point(H0,0,(n-1)*.21,.17*(n-1));if(n<=hit)slash(v,.86,n===1?-58:68,n===1?86:-69,C,.146,.39*(n-1),n===hit?1:.38)});
   if(opts.pair){let v=point(P,.59,0,-.17);for(let f of [-1,1])feather(point(v,f*.15,.19,.12),point(H0,.10*f,0,.23),.126,B,.87)}
   break}
 // 奇茸通天菊，花蕊定轴，细瓣切入
 case 1001:{let b=endAt(R,aim);ray(R,b,C,.025);feather(mix(R,b,.61),b,.047,gold);whole(12,(n,f)=>mark(point(mix(R,b,f),rand(n)*.16,.16*rand(8+n),0),B,.045,.91));break}
 case 1002:{whole(8,n=>{let p=flat(O,.44,n*PI/4),b=flat(O,.17,n*PI/4,1.88*volume);
   curve(p,b,[.34*sin(n*PI/4),0,.34*cos(n*PI/4)],C,.06,.79);feather(p,b,.24,n%2?C:B,.31)});flower(O,9,.62,.07,gold,turn,.51);break}
 case 1003:{spire(Tg,lifted(Tg,.49),.052,B);
   whole(4,n=>{let r=.36+.22*n;if(n<=hit){flower(lifted(Tg,.065+n*.033),8+n*2,r,.26-kick*.16,C,n*.42,n===hit?.85:.27);circle(Tg,r,C,.48,.017)}});break}
 case 1004:{let a=lifted(O,.81);whole(26,n=>{let b=flat(a,(n%2?1.78:1.28)*volume,T*n/26+turn,.11*sin(n));feather(a,b,.094,n%2?C:B,.76)});circle(a,1.76*volume,C,.57,.018);break}
 case 1005:{whole(12,n=>{let q=n*T/12,b=flat(Tg,1.05,q),c=flat(Tg,1.08-.93*rel,q+.66*rel,.23);
   curve(b,c,[.08,.1,-.07],C,.014,.64);feather(c,point(c,.13,.07,-.1),.043,B,.81)});mark(Tg,C,.54,.69,.46);break}
 case 1006:{whole(5,(n,f)=>{let dir=(f-.5)*1.27;
    whole(4,(m,t)=>{let b=flat(P,2.48*volume,dir+(t-.5)*.31,(t-.5)*.42);feather(mix(P,b,n===hit?.31:.04),b,n===hit?.079:.035,n===hit?B:C,n===hit?.97:.23)})});break}
 case 1007:{line([O,point(P,0,.19,-.24)],green,.029,.79);
   whole(4,n=>{let b=lifted(O,.34+n*.41);if(n<=hit){flower(b,14,1.55,n*-.22,C,n*.29,n===hit?.83:.20);circle(b,1.63,C,.46*ind(n),.014)}});break}
 case 1008:{let top=lifted(Tg,2.12);flower(top,18,.89,.08,C,turn,.81*(1-progress));
   whole(6,n=>{let q=T*n/6,b=flat(Tg,.53,q),u=flat(top,.75,q);if(n<=hit)flower(b,6,.22,.086,gold,q,.48);
    if(ind(n)>.01)whole(3,m=>feather(point(u,(m-1)*.15,0,0),point(b,(m-1)*.09,0,0),.065,m%2?C:B,ind(n)))});
   break}
 case 1009:{whole(22,n=>{let q=T*n/22+min(tm,a)*.114,b=flat(O,1.33,q,.78+.28*sin(q*2));let v=opts.pair&&n>10?grey:C;
   feather(point(b,0,-.23,-.09),point(b,0,.26,.09),.066,v,.92);if(!impactNow)line([b,flat(O,1.33,q-.24,b[1])],v,.019,.72)});
   circle(O,1.66,opts.pair?grey:C,.49,.015);break}
 case 1010:{let p=lifted(Tg,1.92);if(hit<4){let h=lifted(Tg,2.26-1.98*sweep);flower(h,12,1.0,-.18,C,hit*.32+turn,.83);lattice(h,.92,6,B,.71,turn)}
   else{whole(12,n=>{let b=flat(p,1.03,n*PI/6);feather(b,Tg,.044,n%2?C:B,.88)});ray(p,Tg,C,.067)}break}
 // 死亡蛛皇，丝线、毒囊和八个锚点
 case 1101:{whole(3,(n,q)=>{let p=point(R,(q-.5)*.24,(q-.5)*.21,0);shoot(p,point(aim,(q-.5)*.24,(q-.5)*.21,0),n===1?B:C,.014,.94)});
   if(impactNow&&!miss){let b=lattice(Tg,.51,6,C,.83);b.forEach(p=>line([p,lifted(Tg,.41)],B,.014,.83))}break}
 case 1102:{if(miss)break;let end=endAt(R,H0);feather(R,end,.099,violet,.86);
   whole(3,(n,f)=>{let b=point(end,0,(f-.5)*.10,0);line([point(R,0,(f-.5)*.09,0),b],rosy,.009,.91,.29);
    if(impactNow)spark(point(b,0,-.18*kick+.063*n,.02),.063,C,.9)});break}
 case 1103:{whole(3,n=>lattice(O,.55+.5*n,8,n%2?B:C,.8,.15));
   whole(8,n=>{let p=flat(O,1.55,n*PI/4+.15);ray(p,lifted(O,.31*(1-rel)),C,.015,.92);spire(p,lifted(p,.21),.047,B,.88)});
   mark(O,C,1.56,.26,.3);break}
 case 1104:{guarding(O,.67-.21*rel,1.55,8,C,.91,turn,.441);
   whole(8,n=>{let p=flat(O,.48,T*n/8,.65);if(impactNow)feather(p,flat(O,1.49,T*n/8,.31),.041,B,.89)});break}
 case 1105:{whole(4,n=>{let p=flat(Tg,.78,n*PI/2+.13);circle(p,.146,C,.93,.021);
   let q=mix(p,lifted(Tg,.22),volume*.77);mark(q,C,.57,.41,.47);circle(q,.10+.062*wide,B,.63,.013,1,14);
   curve(p,Tg,[0,.33,0],violet,.021,.65)});glowRing(Tg,.94,C,.57);break}
 case 1106:{if(!hit){for(let f of [-1,1])slash(H0,.67,58*f,-86*f,C,.126,.7*f,volume)}
   else for(let x of [L,R]){curve(x,H0,[x===L?.09:-.09,.12,0],rosy,.022,.97);spark(mix(H0,x,sweep),.132,B)}break}
 case 1107:{whole(8,(n,f)=>{let p=j['spine'+(n<4?'R':'L')+(n%4)],b=flat(O,2.43,(f-.5)*1.98);
   feather(p,endAt(p,b),.064,n%2?C:B,.97)});if(!miss&&impactNow){curve(H0,P,[.11,.37,0],rosy,.03,.92);spark(mix(H0,P,kick),.145,rosy)}break}
 case 1108:{whole(4,n=>{let p=flat(Tg,.94,n*PI/2+.4),b=lifted(p,1.26);
    if(n>=hit){helical(p,b,.176,1.59,n===hit?B:C,.79,n,1);spire(p,b,.16,violet,.3)}
    if(n===hit){feather(b,H0,.075,B,.91);spray(p,6,.56,C,n,.65)}});break}
 case 1109:{if(!impactNow)helical(O,lifted(O,1.69),.46,4,C,.91,turn,1);else spray(P,13,.89,violet,.3,.87,3);
   let b=point(P,-.105,-.11,.19);for(let n of [-1,1])circle(point(b,0,.058*n,0),.094,B,.87,.021,2,5,n*.49);
   mark(b,rosy,.31,.34);break}
 case 1110:{let p=endAt(R,H0);line([R,endAt(R,aim)],rosy,.022,.89,.74);
   for(let n of [-1,1])slash(p,.667,tm*28+90*n,tm*28+90*n+148,C,.132,n*.311,.96);
   if(impactNow)whole(5,n=>spark(flat(aim,.31,n*T/5,.13*sin(n)),.089,C,.94));break}
 // 鬼魅，地影与银边分层
 case 1201:{whole(3,(n,f)=>{let a=flat(O,1.34,(f-.5)*1.34);ray(O,a,ink,.071,.77);slash(lifted(a,.51*volume),.58,-70,79,C,.083,(f-.5)*1.44,volume)});break}
 case 1202:{body(Rig.sample(w,s,0).parts,.38,[0,0,0],true);whole(8,(n,f)=>{let v=mix(base,O,f);mark(lifted(v,.33+rand(n)*.51),C,.35,n%2?.21:.34)});
   spark(point(O,0,.055,.03),.108,grey,.86);break}
 case 1203:{let g=hit?mix(aim,P,sweep):mix(P,aim,sweep);
   for(let t of [-1,1]){let a=point(g,t*.136,0,0);feather(lifted(a,.25),point(a,-.07*t,-.23,0),.112,grey);ray(a,point(a,0,-.02,hit?-.16:.16),C,.022,.92)}
   line([P,aim],ink,.065,.67);break}
 case 1204:{whole(26,n=>{let a=flat(O,1.71,T*n/26),b=lifted(a,volume*(.74+.43*rand(n*1.63)));
   curve(b,a,[0,0,.08],n%4?C:grey,.012,.68)});lattice(O,.44,5,B,.74);circle(O,1.71,C,.52);break}
 case 1205:{whole(5,(n,f)=>{let p=flat(Tg,.69,(f-.5)*4.03),r=phase(tm,t.wind+n*.26,a);
    let q=point(mix(p,Tg,.36*r),0,(.62+.59*sin(f*PI))*r,0);curve(Tg,p,[0,.04,.03],B,.019,.84);curve(p,q,[.102,.14,.017],C,.073,.88);feather(q,lifted(Tg,.83),.081,grey,.69)});circle(Tg,.71,C,.63);break}
 case 1206:{for(let n of [-1,1]){let p=point(Tg,0,0,.78*n),u=lifted(p,.86);panel(p,.51,1.8,0,n<0?C:B,hit===(n<0?0:1)?.94:.46);
    let from=hit?H0:u,to=hit?u:H0;streak(from,mix(from,to,sweep),C,.139);circle(u,.34,grey,.56,.018,1,28,tm*.08,T*.79)}break}
 case 1207:{mark(O,ink,1.74,.58,.32);whole(6,n=>{let p=flat(O,1.34,n*T/6),q=lifted(p,.7*volume);
    ray(p,q,ink,.13,.81);whole(4,(m,f)=>feather(point(q,(f-.5)*.19,0,0),point(q,(f-.5)*.28,.28,.037),.028,n%2?C:B,.85));lattice(p,.19,5,C,.64,n)});break}
 case 1208:{whole(4,n=>{if(n>hit)return;let src=n===0?R:n===1?H0:axisChain,b=n===0?H0:n===1?axisChain:point(H0,(n-2)*1.71-.64,(n-2)*.43,.38);
   curve(src,b,[0,.34,-.14],n===hit?C:ink,.025,.76);panel(point(b,0,-.17,0),.12,.31,n*.61,B,n===hit?.94:.44)});break}
 case 1209:{let c=lifted(Tg,1.95-.37*hit);circle(c,1.05,C,.66,.021);
   whole(5+hit*4,(n,f)=>{let u=flat(c,1.01,f*T),p=flat(Tg,.77-.21*hit,f*T,.14);feather(u,mix(u,p,sweep),.084,n%3?C:B,.83)});
   if(hit===2)for(let z of [-1,1])ray(point(H0,z*.20,.19,0),point(H0,z*.074,.12,0),B,.024,.9);break}
 case 1210:{whole(4,n=>{let d=n*PI/2,p=flat(O,1.65,d),u=flat(O,.46,d,1.32);
   if(n<=hit){curve(p,u,[.21,.81,0],n===hit?B:C,.061,.64);whole(4,(v,f)=>feather(flat(O,.97,d+(f-.5)*.54,1.52),u,.046,C,.91))}});
   guarding(O,.49,1.54,4,C,.33+hit*.15);break}
 // 七宝琉璃塔，折射、分色与不同切面
 case 1301:{let red='#FF736A';shoot(F,H0,red,.037);feather(mix(F,H0,.74),H0,.14,red,.98);
   for(let l of [-1,1])ray(H0,point(H0,.57*l,.11,.24*l),red,.022,show);break}
 case 1302:{whole(4,n=>{let o=flat(Tg,.57,n*T/4,.13);for(let l of [-1,1]){let x=point(o,l*.11,0,0);feather(x,point(x,0,.45,-.33),.062,green,.9);ray(x,point(x,0,.03,-.68),green,.018,.83)}});shoot(F,Tg,green,.022,.8);break}
 case 1303:{let c='#E6B17D';shoot(F,H0,c,.031);whole(3,n=>{let x=point(H0,(n-1)*.24,.12,-.08);
   plane([point(x,-.19,.17),point(x,.19,.17),point(x,.09,-.19,.11),point(x,-.09,-.19,.11)],c,.52,gold)});
   break}
 case 1304:{whole(4,n=>{let a=n*PI/2;let p=flat(Tg,.75-.24*rel,a);panel(p,.45,1.68,-a,C,.81);circle(lifted(p,.83),.21,B,.39,.009,n%2?2:1,4)});lattice(Tg,.75,4,green,.61,PI/4);break}
 case 1305:{let c=point(H0,-.24,0,.15);streak(F,endAt(F,c),gold,.102);feather(lifted(c,.36),point(c,0,-.24,.18),.146,gold);ray(c,point(c,0,.21,.68),gold,.026,show);break}
 case 1306:{whole(6,n=>{let a=flat(Tg,.47,n*T/6),top=lifted(a,1.56);ray(a,mix(a,top,volume),blue,.021,.72);let p=flat(top,.32*rel,n*T/6,.22*rel);
   line([top,p],grey,.014,.63);spark(p,.057,grey,.7)});mark(Tg,blue,.86,.53,.37);break}
 case 1307:{let colors=['#FC807F','#F0BE79','#FFE980','#81EDBA','#6DEBEE','#93B6F8','#C396EC'];
   whole(7,(n,f)=>{let a=point(F,0,-.53+.08*n,0),g=point(H0,(f-.5)*1.33,.31*sin(f*PI),0);curve(a,endAt(a,g),[0,.12+.29*f,0],colors[n],.021,.86);spark(a,.053,colors[n])});break}
 case 1308:{whole(4,n=>{let a=n*PI/2+.53,p=flat(Tg,.49,a);
   panel(p,.44,1.81*volume,-a,B,.83);let b=flat(Tg,.65,a+PI/4);ray(b,lifted(b,1.73*volume),gold,.021,.8)});shoot(F,H0,blue,.02,.67);break}
 case 1309:{guarding(Tg,.49,1.72,9,C,.66,0,.45);
   whole(9,n=>{let a=flat(Tg,.56,n*T/9,1.78),b=flat(Tg,.56,(n+.79)*T/9,1.78);line([a,b],gold,.033,n<9-kick*2.3?.99:.14,.71)});charge(H0,gold,.39);break}
 case 1310:{let top=lifted(O,2.77-.37*rel),ring=lifted(O,1.76);
   let vs=lattice(ring,1.89,8,C,.68,.26);vs.forEach((p,n)=>{line([p,top],n%2?C:B,.023,.81);line([p,floor(p)],C,.012,.49);plane([p,top,vs[(n+1)%8]],C,.074)});
   if(impactNow){shock(O,1.88,C,.57);spark(H0,.24,B,.79)}break}
 // 九心海棠，花只在受益者处完整绽放
 case 1401:{whole(3,(n,f)=>{let q=point(H0,(f-.5)*.42,.13*sin(f*PI),0);let p=curve(F,endAt(F,q),[.04,.66+.16*f,0],B,.013,.75);
   feather(p[13],p[18],.083,n%2?B:C,.93);if(n!==1)feather(H0,point(H0,(f-.5)*1.49,.28,.23),.063,B,.74)});
   flower(Tg,5,.41,.1,C,turn,.63);break}
 case 1402:{let b=lifted(H0,.66);flower(b,4,.29,.03,C,.61,.81,true);
   ray(b,H0,B,.016,.59);spark(mix(b,H0,kick),.118,B,.92);mark(H0,C,.39,.32);break}
 case 1403:{for(let d of [0,.25]){let p=lifted(Tg,.1+1.32*max(0,rel-d));circle(p,.58,blue,.85,.026);whole(8,n=>{let c=flat(p,.56,n*PI/4);line([c,point(c,0,-.21,0)],B,.014,.8)})}
   feather(point(H0,-.08,-.15,-.06),point(H0,.22,.19,0),.13,C,show);break}
 case 1404:{whole(5,n=>{let q=n*T/5,c=flat(Tg,.81,q,.17),p=lifted(c,1.37);
   feather(p,c,.23,C,.66);for(let h of [-1,1])curve(p,c,[h*.22,0,.12],B,.012,.75)});break}
 case 1405:{flower(Tg,8,.59,.43,C,0,.76);whole(7,n=>{let a=flat(Tg,.52,n*T/7,.29);curve(a,H0,[0,.13,.17],B,.017,1-.72*kick)});
   circle(lifted(Tg,.48),.49,C,.89,.029);break}
 case 1406:{let p=point(Tg,0,.04,0);fillRing(p,1.02,blue,.69);flower(p,9,.79,-.14,blue,.36,.72);
   flower(p,9,.72,.83*volume,C,.36,.77);circle(p,1.0-.57*kick,B,.88,.018);break}
 case 1407:{flower(O,9,1.81,.21,B,0,.8);flower(point(P,0,.16,-.37),9,.72,0,C,.14,.72,true);
   whole(9,n=>{let a=flat(O,1.43,n*T/9);spark(lifted(a,.95),.071,B,.82)});spark(H0,.158,green,.97);break}
 case 1408:{whole(8,n=>{let a=flat(Tg,.86,n*T/8),b=lifted(Tg,1.41);
   let p=mix(a,flat(Tg,.23,n*T/8,.58),rel);feather(p,b,.142,n%3?C:B,.75);curve(a,b,[0,.13,.09],C,.011,.69)});
   mark(lifted(Tg,.99),C,.51,.44);break}
 case 1409:{whole(6,n=>{let a=lifted(O,n*.028),r=.49+.23*n;
   circle(a,r,n%2?B:C,.84,.016);whole(n+3,(h,g)=>{let p=flat(a,r,T*h/(n+3)+n*.34);feather(p,point(p,0,.13,.07),.046,C,.76)})});
   feather(H0,lifted(H0,.57),.088,grey,.82);break}
 case 1410:{for(let f of [-1,1]){let p=curve(point(O,f*.46,0,0),point(Tg,f*.41,0,0),[0,.68,.07],B,.047,.85);
    whole(6,n=>feather(p[n*3],point(p[n*3+2],.38*f,.29,0),.113,C,.82))}
   flower(Tg,9,.84,.29,B,0,.81);guarding(Tg,.48,1.62,4,C,.72);break}
 // 食物系，抛物线、接收姿态和功能图形
 case 1501:{let q=curve(F,H0,[0,.71,.11],gold,.014,.55),x=q[Math.round(18*rel)];feather(point(x,0,0,-.21),point(x,0,.03,.17),.111,C);
   whole(3,(n,f)=>curve(point(x,.11*f,.02,-.11+n*.08),point(x,.07,.29+n*.05,0),[.04,.02,.04],B,.012,.73));
   if(impactNow)for(let d of [-1,1])feather(H0,point(H0,d*.59,.16,d*.27),.06,C,.87);break}
 case 1502:{let v=lifted(Tg,1.38-1.12*rel);circle(v,.53,green,.83,.032);whole(6,n=>{let a=flat(v,.43,n*T/6);
   feather(lifted(a,.28),a,.082,B,.81);let b=flat(v,.81,n*T/6,.36);circle(b,.073,n%2?green:C,.71,.012,1,11)});break}
 case 1503:{for(let l of [-1,1]){let p=point(H0,l*.41,.12,.11),b=point(Tg,.14*l,.19,.03);
   circle(p,.16,flame,.78,.023,1,6);curve(p,b,[l*.27,.08,-.07],C,.024,.85);streak(b,point(b,0,.08,.74),gold,.079,.86)}break}
 case 1504:{whole(5,n=>{let p=flat(Tg,.69,n*T/5,.66+.17*(n%2));circle(p,.23,B,.79,.023);
   whole(5,f=>line([p,flat(p,.23,f*T/5)],gold,.015,.74));spark(lifted(p,.12),.073,C,.88)});
   curve(F,H0,[0,.6,0],C,.014,.63);break}
 case 1505:{for(let l of [-1,1]){for(let n of [0,1]){let v=point(H0,l*(.56-.18*n),.28-n*.31,-.14);
   curve(H0,v,[0,.32,0],B,.031,.78);circle(v,.26-.06*n,C,.84,.036,1,20,0,PI)}
   helical(point(Tg,l*.19,.03,.09),point(H0,l*.18,-.36,0),.086,1.27,green,.88,turn,1)}break}
 case 1506:{let v=lifted(Tg,.67);shoot(R,v,green,.041);
   whole(10,n=>{let a=flat(v,.44,n*T/10);ray(a,flat(v,.44,(n+.79)*T/10),green,.066,.87)});
   mark(point(H0,0,.16,.54*rel),grey,.54,.28);break}
 case 1507:{for(let l of [-1,1]){let p=point(F,l*.38*volume,.15,.05);feather(point(p,0,-.14,0),point(p,0,.17,.17),.073,l<0?C:B,.9);circle(p,.23,l<0?rosy:B,.87,.018,1,l<0?6:18)}
   if(impactNow)whole(7,n=>{let a=flat(O,.41,n*T/7);ray(a,flat(O,1.53,n*T/7),C,.021,.83)});break}
 case 1508:{let p=curve(F,H0,[0,.37,.02],gold,.023,.89),b=p[Math.round(18*rel)];
   wing(b,.41,.12,3,gold,.83,.87);guarding(Tg,.55,1.62,4,gold,show,.4);break}
 case 1509:{for(let l of [-1,1]){let p=point(F,l*.27,.06,.03),r=l===1?.26:.16;spire(p,lifted(p,r),r,blue);spire(p,lifted(p,-r),r,B)}
   if(impactNow){shock(O,1.86,gold,.78);lattice(lifted(Tg,.73),.43,7,blue,.74)}break}
 case 1510:{let top=point(P,0,.78,.28);
   whole(8,(n,f)=>{let p=point(top,(f-.5)*1.29,.114*sin(PI*f),.13);circle(p,.105,n%2?gold:blue,.83,.026,2,6);
    let q=flat(O,1.69,n*T/8,.68);curve(p,endAt(p,q),[.06,.24,.1],n%2?C:B,.015,.68);spark(q,.122,gold,show)});
   break}
 // 柔骨兔，接触点按八拍逐个显示
 case 1601:{let q=curve(j.footL,H0,[.13,.32,.02],C,.025,.92);
   line([j.footL,j.hip,j.kneeR],B,.014,.72,.54);if(!miss&&impactNow)spark(j.kneeR,.186,gold);animTrail('kneeR',C,.68,1.81);break}
 case 1602:{let v=j.head;let arc=table(30,f=>flat(v,2.42*lead,(f-.5)*1.42,-.22));
   plane([v,...arc],C,.105);line(arc,rosy,.031,.89,.79);for(let l of [-1,1]){ray(v,arc[l<0?0:30],B,.013,.69);spark(point(v,.12*l,0,.161),.074,B,.88)}
   break}
 case 1603:{let tag=['palmR','kneeR','elbowL','kneeR','footR','palmR','footR','footL'][hit],p=j[tag];
   animTrail(tag,C,.83,1.45);if(!miss){let h=point(H0,0,[.02,.24,.13,.37,.50,-.29,-.49,-.71][hit],(hit%2-.5)*.33);
    curve(p,h,[0,.13,.04],C,.028,volume);slash(h,.29,-68+hit*44,88+hit*44,B,.079,.39,volume);if(impactNow)spark(h,hit===7?.25:.089,B);
    if(hit===7)shock(Tg,.75,C,.91)}break}
 case 1604:{whole(2,n=>{if(n>hit)return;let p=lifted(O,n?.21:.94);
   circle(p,1.17,n?B:C,n===hit?.92:.33,.044,0,33,turn+n,4.87);circle(p,1.05,C,.53,.018,0,33,turn+n+.17,4.11)});
   animTrail('footR',C,.89,2.75);break}
 case 1605:{for(let o of [base,O]){
    let b=lifted(o,.059);curve(b,point(b,0,1.2,-.27),[0,.02,.20],C,.022,.89);curve(b,point(b,0,1.2,-.27),[0,.02,-.12],B,.018,.63)}
   ray(lifted(base,.44),lifted(O,.44),B,.022,.8*(1-kick));break}
 case 1606:{for(let l of ['R','L']){let q=[j['foot'+l],j['knee'+l],j.hip,j['arm'+l],j['palm'+l],j.head];
   line(q,gold,.029,.93,.87);whole(4,n=>mark(q[n],gold,.18,.49))}
   if(impactNow)glowRing(O,1.52,gold,.74,.018);break}
 case 1607:{if(!miss){let q=curve(R,Tg,[0,.61,0],C,.022,.9);
    for(let f of [-1,1]){let v=q[Math.round(18*rel)];feather(v,point(v,f*.11,.41,-.14),.054,B,.94);circle(point(Tg,0,.32+.11*f,0),.34,f<0?C:B,.84,.025,0,27,.64*f,5.71)}
    ray(R,L,C,.017,.73)}break}
 case 1608:{let l=hit%2?1:-1,d=Rig.sample(w,s,max(0,now)),key=['footR','elbowR','kneeR','hip','footR','palmR','footR','footR'][hit];body(d.parts,.24+.34*step,[l*.17,0,l*.33],true);
   animTrail(key,B,.71,1.49);if(!miss){let v=point(H0,0,.41*abs(sin(hit*1.1))-.12,.13*l);feather(j[key],v,.082,C,.45+.54*step);
    slash(v,.43,56*l,-65*l,C,.112,l*.32,.49+.5*step);if(hit===7)slash(v,.47,-54,65,B,.127,-.32,.92)}break}
 case 1609:{let p=lifted(Tg,2.19-1.73*sweep);
   circle(p,.67,C,.82,.031,2,40,-1.25+hit*1.83,hit===1?T:3.73);
   if(hit===1)mark(p,C,.71,.49);else slash(p,.64,hit===0?-74:92,hit===0?93:257,B,.19,.09,.87);
   circle(Tg,.84,B,.63,.022);animTrail('footR',C,.85,2.42);break}
 case 1610:{whole(5,n=>{if(n>hit)return;whole(5,(m,f)=>{let q=[0,PI/2,.77,2.29,3.72][n],r=.99;
    let a=flat(Tg,(f-.5)*1.69,q+PI/2,.19+.19*n),l=flat(a,r*.74,q),b=flat(a,r*.74,q+PI);
    curve(l,b,[0,n>=3?.42:.06,0],n===hit?B:gold,.017,n===hit?.95:.49)})});if(hit===4)lattice(lifted(Tg,1.21),1.06,9,C,.83);break}
 default:throw new Error('未知动作 '+s.actionId)
 }
 if(s.echo&&impactNow&&!miss){
   let v=allyAct?helper:H0;
   curve(point(base,0,.79,0),v,[0,-.18,0],gold,.014,.6*flash);
   if(flash>.05)spark(v,.116,gold,flash)
 }
 if(t.direct.length&&impactNow&&!miss&&flash>.01&&k!==502){
  const v=allyAct?helper:H0;
  spark(v,.098,B,.65*flash,.3+hit);if(w.wid<13&&s.damage.perHit>=100)spray(v,7,.43,C,hit,.54*flash);
 }
 ctx.restore()
 }

 finish();
 return Tg[2]
}
module.exports=choreography;
