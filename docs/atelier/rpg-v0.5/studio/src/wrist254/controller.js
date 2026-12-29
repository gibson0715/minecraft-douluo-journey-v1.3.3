
// Local state only. Combat decisions do not depend on animation speed or camera.
const toward=(v,to,inc)=>v<to?Math.min(to,v+inc):Math.max(to,v-inc);
function trailAt(t,dock){
 if(t>=1)return dock.slice();
 const v=wave(0,1,t);
 if(v<.37)return [4.72,dock[1],mix(-4.06,-1.86,v/.37)];
 if(v<.57){
   const u=(v-.37)/.20;
   return [4.72-1.09*u*u,dock[1],-1.86+.99*(2*u-u*u)]
 }
 const f=(v-.57)/.43;
 return [mix(3.63,dock[0],f),dock[1],mix(-.87,dock[2],wave(0,1,f))]
}
function newState(){
 return {crown:0,ceiling:false,high:false,sparks:true,yaw:0,lead:0,startYaw:0,wishYaw:0,turnT:-1,light:true,night:false,halos:true,clock:0,wear:0,small:0,arm:0,inspect:0,tour:-1,strike:-1,arrival:1,
  waiting:false,want:false,combat:false,narrow:false,flips:0,route:-1}
}
function issue(s,command){
 switch(command){
  case 'altitude':s.high=!s.high;break;
  case 'turn':
   if(s.turnT<0&&s.route<0){s.startYaw=s.yaw;s.wishYaw=s.yaw+Math.PI/2;s.turnT=0;}
   break;
  case 'toggle':
   s.want=!s.want;s.flips++;
   s.waiting=s.want&&(s.arrival<1||(s.strike>=0&&s.wear===0));
   break;
  case 'combat':case 'ceiling':case 'narrow':s[command]=!s[command];break;
  case 'combo':
   if(s.strike<0){s.strike=0;s.tour=-1}
   break;
  case 'inspect':if(s.strike<0)s.tour=0;break;
  case 'route':{
   const n=newState();
   Object.assign(s,n,{combat:true,narrow:s.narrow,small:1,
    clock:s.clock,high:s.high,ceiling:s.ceiling,sparks:s.sparks,halos:s.halos,night:s.night,light:s.light,route:0,arrival:0});break;
  }
 }
}
function tickTrial(s,dt){
 if(s.turnT>=0){
   s.turnT+=dt;
   s.yaw=mix(s.startYaw,s.wishYaw,wave(0,11,s.turnT));
   s.lead=mix(s.startYaw,s.wishYaw,wave(1.25,15,s.turnT));
   if(s.turnT>=15){s.turnT=-1;s.yaw=s.lead=s.wishYaw%(Math.PI*2)}
 }
 if(s.route>=0){
   const before=s.route;
   s.route+=dt;
   if(before<51&&s.route>=51&&s.strike<0)issue(s,'combo');
   s.arrival=cap(s.route/82);
   if(s.route>=124)s.route=-1;
 }
 s.clock+=dt;
 s.crown=toward(s.crown,s.high&&!s.ceiling&&!s.narrow&&!s.combat?1:0,dt/14);
 if(s.strike>=0){
   s.strike+=dt/1.88;
   if(s.strike>=34)s.strike=-1;
 }
 if(s.tour>=0){s.tour+=dt;if(s.tour>=48)s.tour=-1}
 // The decision is made after accounting for the entire combo, never between clips.
 if(s.waiting&&(s.arrival>=1&&s.strike<0||!s.want))s.waiting=false;
 const wear=s.want&&!s.waiting&&s.arrival>=1;
 s.wear=toward(s.wear,wear?1:0,dt/20);
 s.small=toward(s.small,s.combat||s.narrow?1:0,dt/9);
 s.arm=toward(s.arm,wear||s.tour>=0?1:0,dt/12);
 s.inspect=wave(5,19,s.tour)*(1-wave(28,44,s.tour));
}
function progress(s,dt){
 if(!Number.isFinite(dt)||dt<0)return;
 while(dt>0){let d=Math.min(.25,dt);tickTrial(s,d);dt-=d}
}
function currentMove(s){
 if(s.strike<0)return '';
 return s.strike<11?'平刺':s.strike<20?'返撩':s.strike<30?'截月':'收势';
}
function stateLabels(s){
 const move=currentMove(s);
 const text=s.arrival<1?'绕墙追赶':s.wear===1?'手腕佩戴':s.wear>0?s.want?'正在入腕':'正在展开':s.small>.5?'脚后小环':s.crown>.5?'头顶横环':'身后竖环';
 const hint=s.waiting?'取消预约':s.want?'切回跟随':s.arrival<1||s.strike>=0?'预约佩戴':'戴到手腕';
 const note=s.waiting?(s.arrival<1?'已预约，仍沿原路追来。':'已追到，等整套连招收势。'):s.arrival<1?'点一次预约，途中再点一次取消。':s.wear===1?'可试试暗场，开关局部映光观察衣袖。':s.wear>0?'再次点按可沿原路切回。':s.combat||s.narrow?'战斗或空间不足时低悬。':s.high?'横环悬在头顶。点「斜上方」看完整环纹。':'竖环跟着人物转身。点「定格对照」切换两种位置。';
 return {text,hint,note,move};
}
