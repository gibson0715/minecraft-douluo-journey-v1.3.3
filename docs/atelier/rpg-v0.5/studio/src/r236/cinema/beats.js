// Timing in local presentation ticks. Contact boundary = dt 0.
// The 20 Hz clock controls poses, fractional ticks are rendered smoothly.
const beats={input:-9,contact:0,release:5.6,knee:29,hold:46,cut:50,rise:77,talk:89,tail:104};
const zeroPose={pitch:0,yaw:0,roll:0,hop:0,step2:0,fold:0,kick:0,air:0};
const wardNames={blade:'剑斩',maul:'重锤',thunder:'雷爆'};
const targetPos=[0,0,2.13];
function poseDefender(t){
 const impact=bell(t,0,4.7,17.15),glide=sm(4.39,28.52,t);
 const skid=1-(1-glide)**1.7,dip=sm(19.67,29,t)*(1-sm(58,77,t));
 const brace=bell(t,17,30,45),recoil=bell(t,7,17,24.1);
 const breath=Math.sin((t+3)*.137);
 const p=[.225*skid+.105*recoil,.148*recoil,2.13+2.753*skid];
 const lift=sm(47,56,t)*(1-sm(62,79,t));
 return {...zeroPose,p,knee:dip,tilt:lift,air:p[1],pitch:.386*impact+.246*recoil-.658*dip-.137*brace+.014*breath,
   roll:-.099*impact+.151*recoil-.126*dip,yaw:-.117*sm(4,15,t)+.163*dip-.2*lift,
   kick:.32*impact+.428*recoil,hop:recoil*.481,step2:recoil*.784,fold:.411*brace,scene:true}
}
function lens(t,confirmed,cam=0){
 const root=poseDefender(t).p;
 const eye0=[-3.26,1.659,-2.673],focus0=[-.045,1.211,1.581],fov0=37.6;
 if(cam===1)return{eye:[-6.71,1.896,2.624],look:[.0,1.182,2.62],fov:39.3,shot:'全景核对'};
 if(cam===2)return{eye:[-1.185,1.768,-1.975],look:[-.027,1.192,2.014],fov:40,shot:'护体特写'};
 if(cam===3)return{eye:[-2.67,1.12,2.072],look:[.2,.957,4.707],fov:37.6,shot:'台阶侧摄'};
 if(!confirmed||t<=0)return {eye:eye0,look:focus0,fov:fov0,shot:'玩家视角'};
 if(t<beats.cut){
   const a=sm(0,18.4,t),b=sm(7.12,38,t),c=sm(18,50,t);
   const eye=[eye0[0]-1.21*a+.152*c,eye0[1]-.302*a-.495*c,eye0[2]+4.11*a+1.832*b];
   const chip=bell(t,.015,6.85,17.61),h=1.21-.307*sm(20,29,t);
   const look=mv(focus0,[root[0]-.327*chip,h+.237*chip,root[2]-.076*chip],sm(.05,10.56,t));
   return {eye,look,fov:fov0+4.23*a-6.98*c,shot:t<11?'顺势跟碎片':'侧面跟退场'}
 }
 const r=sm(50,88,t),b=sm(55,78,t);
 return {eye:[-1.811+.264*r,1.077+.535*b,2.438+.057*r],look:[.137-.056*r,.857+.762*b,4.483+.327*b],fov:38.36-6.97*r,shot:'起身近景'}
}
function outcome(t,variant,confirmed){
 if(!confirmed)return ['挥空','没有收到命中，保留操作视角'];
 if(t<0)return ['交手','出手后，镜头等待实际命中'];
 if(t<5.6)return {blade:['刃线显形','斜切仅落在狐影上'],maul:['内陷','锤面压入，震纹从凹陷向外蔓延'],thunder:['雷流导入','电流聚向护层内部，目标保持完整']}[variant];
 if(t<13.1)return ['护体破裂',{blade:'主刃两侧的狐影错开，镜头顺碎片外拉',maul:'护层沿震纹崩开，锤头顺着反力回收',thunder:'回击从内部向外开枝，余电落到阶前'}[variant]];
 if(t<29)return ['败退','后撤到台阶边，压低身体落膝'];
 if(t<50)return ['单膝撑地','保持侧面，先拍清落膝'];
 if(t<58)return ['抬眼','近景从地面回到人物'];
 if(t<78)return ['起身','支撑腿发力，手臂回收'];
 if(t<89)return ['站稳','视线回到对手身上'];
 return ['对白入口','切回剧情对话，样片不代写正式台词']
}
function playClock(seconds){
 const t=seconds*20;
 if(t<9)return t-9;
 if(t<32)return (t-9)*.335;
 const p=t-32;
 return 23*.335+p-.3325*5*(1-Math.exp(-p/5))*2
}
