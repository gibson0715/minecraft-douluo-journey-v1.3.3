// R246–250. Times, radii and angles below are presentation choices, not server timing.
// World axes are X,Z. Tick 0 is after the prior sample's full rise. The caller supplies
// an already allocated ring with an eligible owner, a free slot and a valid same-world trail.
const cap=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), lerp=(a,b,h)=>a+(b-a)*h;
function wave(a,b,x){const t=cap((x-a)/(b-a));return t*t*(3-2*t)}
const gap=(a,b)=>Math.hypot(b[0]-a[0],b[1]-a[1]);
function measure(p){
 if(!Array.isArray(p)||!p.length||p.some(q=>q.length!==2||q.some(n=>!Number.isFinite(n))))throw Error('无有效同维度足迹');
 const sums=[0];
 for(let i=1;i<p.length;i++)sums.push(sums[i-1]+gap(p[i-1],p[i]));
 const total=sums.at(-1);
 function at(s){
  if(s<=0)return p[0].slice(); if(s>=total)return p.at(-1).slice();
  let j=1;while(sums[j]<s)j++;
  const h=(s-sums[j-1])/(sums[j]-sums[j-1]);
  return p[j-1].map((v,i)=>lerp(v,p[j][i],h))
 }
 return {p,sums,total,at}
}
// Visual centre-line. Parameter u stays in units of the unshortened foot trail.
// A quadratic fillet is C1 where it enters and leaves a straight segment.
// Keep a tested clearance margin, including shader rays, before rounding a corner.
function roundTrail(q){
 const {p,sums,at}=q.route;
 const bends=[];
 for(let j=1;j<p.length-1;j++){
  const len0=sums[j]-sums[j-1],len1=sums[j+1]-sums[j];
  let radius=Math.min(1.34,len0*.405,len1*.405);
  const vertex=p[j],s=sums[j];
  for(;radius>.047;radius*=.5){
    const a=at(s-radius),b=at(s+radius);
    const through=t=>vertex.map((v,k)=>v+(a[k]-v)*(1-t)*(1-t)+(b[k]-v)*t*t);
    const limit=1.36+radius/12;
    if(!Array.from({length:25},(_,i)=>clearAt(q,through(i/24))).every(v=>v>=limit))continue;
    bends.push({a:s-radius,b:s+radius,through});break
  }
 }
 const along=u=>{
   for(const v of bends)if(u>=v.a&&u<=v.b)return v.through((u-v.a)/(v.b-v.a));
   return at(u)
 };
 return along
}
function left(route,progress){if(!Number.isFinite(progress))throw Error('进度无效');return route.total-cap(progress,0,route.total)}
function over(route,progress=0){return left(route,progress)>24}
const studies=[
 {name:'循光绕行',seconds:4,route:20,id:'A'},
 {name:'恰好 24 格',seconds:4.6,route:24,id:'B'},
 {name:'绕路 26 格',seconds:3.35,route:26,id:'C'},
 {name:'让开山壁',seconds:5.10,id:'D'},
 {name:'穿过矿道',seconds:6.15,id:'E'}
];
function study(id,distance=studies[id].route,mirror=false){
 const meta=studies[id],sgn=mirror?-1:1;
 let obs=[],wall=null,pts=[],face=0,end=meta.seconds*20;
 if(id<=2){
  const leg=(distance-12)/2;
  if(!Number.isFinite(leg)||leg<3||leg>9)throw Error('本图只校对 18 至 30 格');
  pts=[[-6,0],[-6,-leg],[6,-leg],[6,0]];
  obs=[[-3.72,3.72,-leg+1.96,2.36]];
  wall={leg}; end=over(measure(pts))?67:Math.round(16+2.88*distance+6)
 }else if(id===3){
  pts=[[-3.65*sgn,0],[2.9*sgn,0],[4.1*sgn,-.94],[6*sgn,0]];
  obs=sgn>0?[[5.5,9,-4.7,-.5]]:[[-9,-5.5,-4.7,-.5]]
 }else{
  pts=[[-5.8,0],[1.85,0]];
  obs=[[-2.5,2.5,-3.61,-.5],[-2.5,2.5,.5,3.61]];
  face=Math.PI*.5
 }
 const route=measure(pts),far=over(route),stop=id===3?route.sums[2]:route.total-(id===4?.94:1.53);
 const out={id,meta,obs,wall,face,end,route,far,stop,sgn,straight:gap(pts[0],pts.at(-1))};
 out.silk=roundTrail(out);return out
}
function sample(Q,T,classic=false){
 const {id,end,route,far,face,sgn,stop}=Q,t=cap(T,0,end),pts=route.p;
 let hero=pts.at(-1).slice(),s=0,lead=0,point=pts[0].slice(),r=.78,y=1.02,shine=1,beat=0,motion=0;
 let drift=0,visible=true,dash=0,narrow=0,dial=0,stage='引光',line='环已升完，先让光路沿足迹贴地铺开。';
 if(far){
  const shrink=wave(8,24,t),restore=wave(31,49,t);
  const next=t>=28;
  point=route.at(next?stop:0);s=next?stop:0;
  shine=1-wave(19,25,t)+wave(30,36,t);visible=shine>.001;
  r=.78*(1-shrink+restore);y=1.02-.53*(shrink-restore)-.28*restore;
  dash=wave(8,18,t)*(1-wave(20,25,t))+wave(30,34,t)*(1-wave(36,48,t));
  stage=t<8?'确认路程':t<25?'原地收光':t<31?'短光隐去':t<49?'身后重展':'回归跟随';
  line=t<25?'剩余路程超过 24 格，保留同一枚环。':t<31?'没有穿过墙面的光束，也不在途中生成第二枚环。':'纹样接着原来的角度旋转，不重播凝环。';
  beat=restore;
 }else{
  const reach=id===3?40:id===4?42:end-11;
  const run=wave(9,reach,t);
  s=run*stop;point=(classic?route.at:Q.silk)(s);
  lead=stop*wave(.5,id===4?27:id===3?28:reach*.65,t);
  y=lerp(1.02,.74,wave(3,reach,t));beam:if(t>=9){
   if(t>=reach){stage='身后悬停';line='整环保持旋转，停在身后，不接管玩家镜头。';break beam}
   if(run>.81){stage='近身减速';line='顺着最后一段足迹减速，留出身后空位。';break beam}
   stage=run<.29?'沿光加速':'顺路追赶';
   line=id<=2?'沿走过的路线转弯，完整魂环留在墙外。':'跟随位置取决于可用净空。'
  }
  if(id===3){
   const step=wave(49,80,t),pivot=wave(66,83,t),back=wave(83,99,t);
   drift=3.05*step;hero[1]=drift;motion=4*step*(1-step);
   if(t>=reach)point=[lerp(4.1,6,back)*sgn,lerp(-.94,1.52,pivot)];
   if(t>25){stage=t<49?'侧后让位':t<66?'等待净空':t<83?'沿墙移出':t<99?'平滑回正':'回归跟随';
    line=t<66?'正后方只剩半格，先停在空出来的'+(sgn>0?'左':'右')+'侧。':'整环越过墙角，再滑向人物正后方。'}
  }else if(id===4){
   const step=wave(47,111,t);
   drift=4.6*step;hero[0]+=drift;motion=4*step*(1-step);
   if(t>=reach)point[0]+=drift;
   narrow=wave(-4.78,-3.14,point[0])*(1-wave(3.19,4.88,point[0]));
   point[0]-=.54*step*(1-narrow); // widen trailing gap only once the corridor clears
   // Respect the trailing edge during expansion, even when the owner brakes.
   narrow=Math.max(narrow,wave(-4.78,-3.14,point[0])*(1-wave(3.12,4.84,point[0])));
   r=lerp(.78,classic?.215:.234,narrow);y=lerp(y,.224,narrow);
   if(t>=12){stage=point[0]<-3.13?'入洞收小':point[0]<3.14?'低悬跟随':narrow>.01?'出洞复原':'回归跟随';
    line=point[0]<3.14?'一格宽的通道里，环纹持续旋转，贴在脚后低处。':'走出墙角再放大，始终沿用原来的旋转相位。'}
  }
  beat=run;
 }
 y+=.024*Math.sin(t*.131+.2)*(1-.62*narrow);
 const stamp=144+t;
 const fold=far&&!classic?1-wave(24,31,t):0;
 const swirl=far&&!classic?wave(5,14,t)*(1-wave(19,26,t))+wave(29,35,t)*(1-wave(43,54,t)):0;
 const cone=far&&!classic?(t<28?wave(7,24,t):1-wave(32,51,t)):0;
 
 return {swirl,cone,fold,classic,hero,face,point,y,r,s,lead,shine,dash,narrow,motion,drift,visible:visible&&r>.003,
  turn:-(stamp%360)*Math.PI/180,stage,line,beat,t,stamp,remaining:left(route,s),
  lineStart:s,lineEnd:far?s:Math.max(s,lead),elapsed:t/20}
}
function clearAt(q,p){
 let v=Infinity;
 for(const [x1,x2,z1,z2]of q.obs)v=Math.min(v,Math.hypot(Math.max(0,x1-p[0],p[0]-x2),Math.max(0,z1-p[1],p[1]-z2)));
 return v
}
if(typeof module==='object'&&module.exports)module.exports={cap,gap,measure,left,over,study,sample,clearAt,studies};
