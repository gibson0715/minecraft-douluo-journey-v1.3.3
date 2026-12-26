// node scripts/motion/basic.cjs
// Right/left shoulder, leading leg and torso keys are keyed separately.
// Angles are in the local playerAnimator basis, not screen coordinates.
const fs=require("node:fs"),path=require("node:path")
const root=path.resolve(__dirname,"../../mod/src/main/resources")
const {weapons}=require(root+"/data/douluoui/combat.json")
const folder=root+"/assets/dl_motion/player_animation"
fs.mkdirSync(folder,{recursive:true})
const pose=(rx,ry,rz,lx,ly,lz,turn,lean,bank,step,leg=0)=>[rx,ry,rz,lx,ly,lz,turn,lean,bank,step,leg]
const P={
 idle:pose(-18,12,6,-9,-8,-8,4,1,-1,7),
 rest:pose(0,0,0,0,0,0,0,0,0,1),
 high:pose(-164,-13,17,-138,25,-20,-25,-14,-8,-22),
 drop:pose(-56,15,-12,-42,-9,17,29,28,7,28),
 drag:pose(20,-36,36,-71,7,-18,-56,13,-14,-41),
 hook:pose(-130,26,8,-27,-19,-18,49,-9,12,13),
 right:pose(-81,-50,55,-64,26,-3,-60,8,-9,-23),
 left:pose(-91,53,-9,-57,-48,-41,60,6,4,31),
 stab:pose(-93,5,0,32,6,-34,38,14,-3,37),
 back:pose(-24,-38,23,-86,4,-14,-50,-8,-9,-28),
 claw:pose(-51,44,-13,-146,0,-41,45,21,-26,17),
 rake:pose(-147,-4,45,-47,-34,2,-41,14,21,-21),
 cross:pose(-89,46,-21,-86,-45,18,2,12,0,-15),
 reach:pose(-105,7,14,-103,-8,-11,4,14,1,34),
 pull:pose(-17,-18,9,-25,23,-10,0,-19,1,-21),
 spread:pose(-94,-48,83,-88,52,-80,-9,-7,3,12),
 dive:pose(-38,1,8,-39,-8,-18,-14,38,0,-33),
 sky:pose(-172,12,14,-154,-11,-25,7,-13,12,-15),
 fan:pose(-134,-41,49,-31,26,-35,-41,-8,14,25),
 toss:pose(-103,25,-10,-81,0,-34,29,3,-8,28),
 sling:pose(-47,-12,52,-126,-27,-47,-27,4,30,31),
 palm:pose(-75,30,18,-110,5,-2,21,-10,5,17),
 bow:pose(-90,-39,0,-100,20,-12,-51,2,5,-19),
 twist:pose(-102,0,13,-84,38,-67,73,17,24,32),
 kneel:pose(-42,38,0,-53,21,-52,14,31,0,51,-31),
 fist:pose(-86,13,-8,-39,-12,2,34,17,-8,37),
 elbow:pose(-33,15,45,-103,-33,12,-45,11,20,-27),
 cover:pose(-101,36,4,-105,-33,-8,-7,11,-8,-14),
 block:pose(-75,17,28,-101,-16,-23,-14,9,-3,-15),
 kick:pose(4,-31,64,-77,17,-36,43,-22,13,19,-94),
 side:pose(-57,-8,51,-15,-13,-56,-60,-7,47,-8,98),
 jump:pose(-130,-12,14,-152,22,-36,-24,10,-9,54,-65),
 heel:pose(-24,10,18,-32,-19,-57,49,22,-33,4,-130),
 pin:pose(-102,31,21,-134,-13,-10,-29,-8,-6,26),
 sweep:pose(-61,53,5,-78,24,-29,64,22,-1,33),
 spin:pose(-92,-59,57,-79,29,-52,-71,13,28,33),
 arc:pose(-142,24,7,-64,24,-69,59,-14,-31,-23),
}
// Four explicit paths per spirit. The centre key marks the server contact frame.
const styles=[
 ["right left sweep","drag hook high","spin drop kneel","drag high drop kneel","block",7],
 ["rake claw pull","claw cross spread","pull reach drop","spread sky dive cross","cross",4],
 ["dive spread fan","fan toss palm","sky cross dive","kneel sky spread pull","spread",4],
 ["elbow fist block","back elbow claw","spin side kneel","cover jump drop kneel","cover",5],
 ["back stab palm","drag arc right","right sweep left","bow high stab sweep","pin",4],
 ["pin hook sky","cross spread sky","sky drop kneel","kneel spread sky reach","palm",5],
 ["right toss sling","sling left back","bow reach pull","spread cross pull kneel","reach",5],
 ["kneel palm back","fan stab sweep","rake cross pull","dive high claw cross","claw",4],
 ["kneel claw drag","claw rake elbow","pull stab twist","drag jump cross side","rake",3],
 ["palm toss fan","spin fan spread","cross sky palm","sling spread pull high","fan",4],
 ["bow toss pull","claw pin cross","fan reach dive","high spread cross kneel","cross",5],
 ["spin claw kneel","pull elbow twist","rake sweep back","cover side twist spread","sling",3],
 ["pin palm reach","sling fan arc","spread sky pull","bow cross high spread","sky",4],
 ["cover fan palm","sky pull pin","kneel spread reach","dive pull sky fan","palm",4],
 ["drag toss palm","back hook sling","sling sweep fan","spin arc reach spread","bow",4],
 ["back kick kneel","kneel side jump","jump heel drop","drag jump heel kneel","elbow",3],
]
// Execution, evasion, and ready guards. Time in complete integrated-server ticks.
const flourish=[
 ["drag high drop kneel","drag elbow kneel","high"],
 ["kneel claw reach pull","cross claw elbow","claw"],
 ["dive jump spread sky","dive fan spread","fan"],
 ["rake cover fist elbow","kneel elbow hook","block"],
 ["bow arc left pin","bow kneel arc","back"],
 ["spread high dive pin","pin spread bow","pin"],
 ["bow pull sky toss","rake pull back","sling"],
 ["spin claw side pull","side palm kneel","twist"],
 ["jump rake cross dive","elbow spin claw","kneel"],
 ["fan toss cross bow","fan sling pull","toss"],
 ["drag pin hook sweep","back elbow spin","cross"],
 ["sling twist spread kneel","palm twist back","drag"],
 ["bow sky palm fan","cover palm fan","palm"],
 ["kneel fan reach sky","pull fan bow","bow"],
 ["sling toss hook spread","spin toss palm","sling"],
 ["side jump heel kneel","kick side jump","kick"]
]
const trajectories={}
const fmt=v=>String(v).padStart(2,"0"),round=x=>Math.round(x*100)/100
const mix=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k)
const degree=d=>d*Math.PI/180
for(const w of weapons){
 const id=w.wid,group=styles[id-1],mass=[0,1.11,1,.91,1.05,.98,1.1,.92,.85,.86,1,.88,1.08,.93,.88,.94,1][id]
 for(let step=1;step<=12;step++){
  const name="basic_"+fmt(id)+"_"+fmt(step)
  let seq=step<5?group[step-1].split(" "):step==5?["idle",group[4],group[4]]:step==6?[group[4],id%2?"arc":"rake","block"]:[group[4],"idle","rest"]
  let wind=step<5?group[5]+(step==4?4:step==3?1:0):step==5?2:step==6?2:1
  let end=step<5?wind+(step==4?8:step==3?6:4):step==5?9:step==6?6:4
  const [finish,dodge,stance]=flourish[id-1]
  if(step==8){seq=finish.split(' ');wind=9;end=19}
  if(step==9){seq=dodge.split(' ');wind=4;end=10}
  if(step==10||step==11){seq=[stance,stance,stance];wind=4;end=step==10?60:16}
  if(step==12){seq=['block','pull',stance];wind=2;end=7}
  const looping=step==5||step==10||step==11
  const stop=end+(looping?0:2)
  const keys=[[0,P.idle]]
  if(seq.length===4)keys.push([Math.floor(wind*.38),P[seq.shift()]])
  keys.push([Math.floor(wind*.74),P[seq[0]]],[wind,P[seq[1]]],[Math.min(end,wind+(step==4?4:2)),P[seq[2]]],[end,step==5?P[group[4]]:P.idle],[stop,step==5?P[group[4]]:P.rest])
  let moves=[],tips=[]
  for(let tick=0;tick<=stop;tick++){
   let q=keys.findLastIndex(([t])=>t<=tick),[t0,a]=keys[q],[t1,b]=keys[q+1]||[stop+1,a]
   let u=(tick-t0)/(t1-t0),v=mix(a,b,u*u*(3-2*u))
   if(step==10||step==11){
    const flow=Math.PI*tick*2/end,run=step==11,low=id==9||id==8||id==12
    v=mix(P.idle,P[stance],id==16?.31:id==1?.59:low?.43:.52)
    const breathe=Math.sin(flow)
    if(run){
     v[0]+=19*breathe;v[3]-=23*breathe;v[6]+=10*breathe;v[7]+=low?25:13;v[9]=35*breathe;v[10]=0
    }else{
     v[7]-=2*breathe;v[0]+=breathe*3;v[3]-=breathe*2;v[6]+=1.2*Math.cos(flow)
     v[9]=Math.max(-18,Math.min(18,v[9]));v[10]=0
    }
   }
   const [rx,ry,rz,lx,ly,lz,yaw,pitch,roll,stride,leg]=v
   const muscle=id==4||id==2||id==16?1.1:1, bend=Math.sin(Math.PI*tick/Math.max(1,stop))
   const side=(id%5-2)*3.1*bend
   const joint=(p,y,r)=>({pitch:round(p),yaw:round(y),roll:round(r)})
   moves.push({tick,easing:"linear",head:joint(-pitch*.48,-yaw*.74,-roll*.6),
    torso:joint(pitch*mass,yaw*mass+side,roll*mass),
    rightArm:joint(rx,ry+side,rz*muscle),leftArm:joint(lx,ly-side,lz*muscle),
    rightLeg:joint(leg||stride*.92,-yaw*.18,maxLeg(leg,roll,1)),leftLeg:joint(leg?-stride*.8:-stride*.92,-yaw*.22,maxLeg(leg,roll,-1))})
   const kick=id==16&&Math.abs(leg)>40,arm=degree(kick?leg:rx+pitch*.45)
   const spin=degree(yaw*.76+ry*.72),reach=kick?1.32:({1:1.63,5:1.9,6:1.53,7:1.6,10:1.12}[id]||.98)
   const z=-Math.sin(arm)*reach+.10
   tips.push([.31*Math.cos(spin)+Math.sin(spin)*z,(kick?.81:1.42)-Math.cos(arm)*reach*(id==1?.65:.74),Math.cos(spin)*z-.30*Math.sin(spin)].map(round))
  }
  const clip={name,version:3,description:w.name+" "+step,emote:{beginTick:0,endTick:end,stopTick:stop,isLoop:looping,returnTick:step==5?3:0,degrees:true,moves}}
  fs.writeFileSync(folder+"/"+name+".json",JSON.stringify(clip)+"\n")
  if(step<5)trajectories[name]=tips
 }
}
function maxLeg(leg,r,sign){return leg?sign*(leg>40?31:-6):sign*Math.min(15,Math.abs(r)*.18+3)}
fs.writeFileSync(root+"/assets/douluoui/basic_paths.json",JSON.stringify(trajectories)+"\n")
console.log("16 spirits / 64 attack paths / 128 other motions")
