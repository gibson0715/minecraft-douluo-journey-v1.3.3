
// The world and collision receipts use ticks. Render interpolation adds a fraction,
// independent of camera, visibility, blood, split and the palette.
const TCIRCLE=2*Math.PI;
const toneColors=[[0,0,0],[.71,.928,1],[1,.781,.094],[.74,.262,1],[.516,.273,.934],[1,.074,.042],[1,.704,.187],[1,.91,.596]];
function looseTime(years){
  const x=Math.log10(years>0?years:100);
  const a=x<=6?x:6+.72*(-Math.expm1(-(x-6)/.72));
  return 11.6+5*a+.84*a*a
}
function ringGrade(y){
 return y>=1e6?6:y>=1e5?5:y>=1e4?4:y>=1000?3:y>=100?2:1
}
function ringTimes(q){
 const valid=q.v.fatal&&q.c.dropRing===true;
 const year=+q.c.age,travel=looseTime(year);
 const anchor=q.drop?q.landing:body(q.v.fatal?q.v.floorStart:23,q).p;
 const floor=[anchor[0],.065,anchor[2]];
 const wash=q.v.burst+25.9,settle=wash+6.1,joined=settle+29;
 return {valid,year,travel,wash,settle,joined,full:joined+travel,floor}
}
function ringAt(t,q){
 const x=ringTimes(q),{valid,year,travel,wash,settle,joined,full,floor}=x;
 const tone=q.c.grade==='auto'?ringGrade(year):+q.c.grade;
 const glow=valid?sm(settle+4,joined-1.4,t):0,lift=valid?sm(joined,full,t):0;
 const turn=-((t%360)*TCIRCLE/360);
 const visible=valid&&glow>0;
 const f=Math.sin(Math.PI*lift);
 const y=mix(.065,1.02,lift)+.032*Math.sin(t*.098)*sm(full-5,full+9,t)*lift;
 const hub=[floor[0],y,floor[2]],color=toneColors[tone];
 return {...x,tone,color,turn,visible,lift,hub,glow,t,style:3,
   pulse:.13+.65*f,radius:.78+.047*f,available:valid&&t>=full}
}
function ringLabel(t,q){
 const x=ringAt(t,q);
 if(!x.valid)return t>q.v.burst+22?['无环对照','目标消散，地面没有额外魂环']:contactPhase(t,q);
 if(t<x.wash)return t>=q.v.burst+15?['余灰随风','等待兽身消散，不提前显环']:contactPhase(t,q);
 if(t<x.settle)return ['最后一缕','灰丝回到魂兽的承重点，环纹尚未出现'];
 if(t<x.joined)return x.glow<.186?['先成内圈','最后的灰丝在地面收拢成环']:x.glow<.704?['灰丝织纹','从内圈向外展开，沿八处纹路交织']:['外沿合拢','两条边纹合成一枚，环面还在地上'];
 if(t<x.full)return ['魂环升起',x.year.toLocaleString('zh-CN')+' 年　上升用时 '+(x.travel/20).toFixed(2)+' 秒，俯视逆时针'];
 return ['悬停','出环完成，后续按归属与引导状态处理']
}
function followCam(k,t,q){
 const x=ringAt(t,q),h=x.floor,lerp=sm(q.v.burst+5,q.v.burst+36,t);
 if(k===8)return [add(h,[0,4.17,.001]),h,41.3];
 if(k===9)return [add(h,[-4.19,1.75,1.27]),add(h,[0,1.038,-.315]),36.4];
 const from=[-5.41,2.45,.02],to=add(h,[-2.67,2.317,1.814]);
 const startAim=[0,1.34,1.48],focus=add(h,[0,.17+.827*x.lift,0]);
 const eye=mv(from,to,lerp);eye[1]+=.705*x.lift;
 return [eye,mv(startAim,focus,lerp),mix(39.8,32.8,lerp)]
}
