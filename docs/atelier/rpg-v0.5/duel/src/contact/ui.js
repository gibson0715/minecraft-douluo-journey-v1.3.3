
const canvasEl=$('arena'),renderAt=make(canvasEl);
let m='parry',camId=0,style=2,burn=2,speed=1,tick=12.46,frame=0,playing=false,started=false,silent=false,sound=null,readyMix=null,master=null,actors=[],clock0=0,tick0=0,epoch=0,scrub=false,trial=null,announce=false;
const buffers0={};
const playTo=()=>isGuard(m)?51:36;
function judge(entry,now){
 if(now<0||now>51||now-entry.last<4)return -1;
 entry.last=now;
 const j=QT.findIndex(x=>now<=x&&now>=x-3);
 if(j<0||entry.good[j])return -1;
 entry.good[j]=true;entry.offset[j]=Math.round((QT[j]-now)*50);return j
}
const atTime=t=>trial?(trial.good[beat(t)]&&t>=QT[beat(t)]?'parry':'catch'):m;
function syncMode(){
 for(const a of document.querySelectorAll('button[data-m],button[data-s],button[data-v]')){
   const val=a.dataset;const y=val.m!==undefined?val.m===m&&!trial:val.s!==undefined?+val.s===style:+val.v===camId;
   a.classList.toggle('active',y);a.setAttribute('aria-pressed',String(y))
 }
 $('fx').textContent=['火花和刀光已关','旧版火花','新版火花'][burn];
 $('mute').textContent=silent?'打开声音':'静音';
 $('play').textContent=playing?'暂停':!started?'有声播放':tick>=playTo()?'再看一遍':'继续播放';
 $('seek').max=playTo();
 $('tries').classList.toggle('live',!!trial&&playing);
 $('tries').textContent=trial?(playing?'振刀　/　F':tick>=51?'再练一次':'继续练习'):'亲手振刀　/　开始练习';
 $('speed').disabled=!!trial&&playing;
 $('modeText').textContent=style===0?'对照用。两剑相遇即分，保留相同声源和机位。':style===1?'从素材中的 100 毫秒取一个等时对照。每一招都停同样长。':isGuard(m)?'振刀的三次交锋分别吃住约 40、48、68 毫秒。镜头固定，只动双手、剑锋、肩背和脚步。':'平刺 55、返撩 70、截月 90 毫秒。铁甲反弹更快。挥空不会卡住。';
 $('explain').innerHTML=trial?'<b>节奏练习</b>　只接受接触前 150 毫秒内的单次按下。此窗口仅供离线试玩。':({
  parry:'<b>振刀</b>　蓝方站稳，红方的剑被向外挑开。第二刀换边，最后一次下压最重。',
  catch:'<b>普通格挡</b>　同样的来刀。蓝方屈肘、沉肩、退步，金属声较短。',
  mix:'<b>先挡再振</b>　第一刀被压退，第二刀和第三刀主动拨开。',
  flesh:'<b>贴身三连</b>　平刺吃住肩头，返撩扭动躯干，截月压低重心。短促的切入声跟着接触时刻响起。',
  iron:'<b>铁甲</b>　换用金属声与更快回弹。无血肉声。',
  air:'<b>挥空</b>　三次只有破风，刀口没有受阻、火花或命中声。',
  evade:'<b>第二剑闪开</b>　只有平刺接触，后两剑照常挥完，不补命中声。'
 })[m];
 const ts=isGuard(m)?QT:HT;
 $('ticks').innerHTML=ts.map((x,i)=>'<button data-j="'+i+'" style="left:'+(x/playTo()*100)+'%">'+(isGuard(m)?titleSet:touchSet)[i]+'</button>').join('');
}
function hud(){
 const realMode=atTime(tick);
 const st=renderAt(tick,realMode,style,camId,burn,trial?.good),j=st.j,a=st.age;
 const type=isGuard(realMode),pr=type&&parried(realMode,j),span=style===0?0:style===1?2:type?HGUARD[j]*(pr?1:1.1):STICK[j]*(realMode==='iron'?.86:1);
 const title=(type?titleSet:touchSet)[j];
 $('point').textContent=(j+1)+' / 3　'+title+'　·　'+(trial?'手动接招':matNames[realMode]);
 $('status').textContent=a<0?(type?'来刀':'出刃'):!st.ok?'未接触':a<span?(type?'两刃相扣':'刃口受力'):a<4?(type?(pr?'挑开来刃':'卸力退步'):'顺势收剑'):'回势';
 $('badge').textContent=trial&&a>=0&&a<4.5?(pr?'振刀成功':'普通格挡'):trial&&tick>=51?'振刀 '+trial.good.filter(Boolean).length+' / 3':'';
 $('progress').style.width=$('pin').style.left=(tick/playTo()*100)+'%';
 $('seek').value=tick;$('clock').textContent=(tick/20).toFixed(3)+' / '+(playTo()/20).toFixed(2)+' s';
 if(trial)$('challenge').textContent=tick>=51?'本轮　'+QT.map((x,i)=>trial.good[i]?'提前 '+trial.offset[i]+' ms':'普通挡').join('　·　'):'每一刀接触前点一下 F，按住不会连续振刀。未按准仍能格挡。';
}
async function loadMix(){
 if(readyMix)return readyMix;
 if(!window.AudioContext)throw Error('no audio context');
 sound=new AudioContext({sampleRate:48000,latencyHint:'interactive'});
 master=sound.createGain();master.gain.value=silent?0:.93;master.connect(sound.destination);
 readyMix=Promise.all(Object.entries(files).map(async ([k,data])=>{
  const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));buffers0[k]=await sound.decodeAudioData(bytes.buffer)
 }));
 return readyMix
}
function timeNow(){return sound&&sound.state==='running'&&announce?sound.currentTime:performance.now()/1000}
function readNow(){return playing?clamp(tick0+Math.max(0,timeNow()-clock0)*speed*20,0,playTo()):tick}
function halt(){
 actors.forEach(({node})=>{try{node.stop()}catch{}});actors=[]
}
function nodePlay(key,t){
 if(!announce||!buffers0[key]||t*20<tick0-.0001)return;
 const node=sound.createBufferSource();node.buffer=buffers0[key];node.connect(master);
 node.start(Math.max(sound.currentTime,clock0+(t-tick0/20)/speed));
 actors.push({key,t,node})
}
function placeSounds(){
 const list=timelines[trial?'catch':m];
 for(let [k,t]of list){
  if(trial&&k.startsWith('catch')&&trial.good[+k.at(-1)-1])k=k.replace('catch','parry');
  nodePlay(k,t)
 }
}
function runFrame(){
 if(!playing)return;
 tick=readNow();hud();
 if(tick>=playTo()){playing=false;syncMode();return}
 frame=requestAnimationFrame(runFrame)
}
function stopPlay(){
 tick=readNow();playing=false;epoch++;cancelAnimationFrame(frame);halt();syncMode()
}
function dropTrial(){
 if(!trial)return;
 trial=null;$('challenge').textContent='看对面肩膀和剑锋，在交锋前点按 F 或这里。没按准会自动普通格挡。'
}
async function play(reset=false){
 stopPlay();const tag=++epoch;
 if(reset||tick>=playTo()||!started)tick=0;
 
 started=true;
 if(!readyMix||sound?.state!=='running'||!announce){
  try{const loading=loadMix();await sound.resume();await loading;announce=true}
  catch(e){announce=false;$('challenge').textContent='声音未能初始化，仍可查看动作。请打开随附有声影片。'}
 }
 if(tag!==epoch)return;
 clock0=timeNow()+.071;tick0=tick;playing=true;placeSounds();syncMode();runFrame()
}
function toggle(){
 if(playing){stopPlay();hud();return}
 if(trial&&tick>=51)dropTrial();
 play()
}
function position(v){
 stopPlay();dropTrial();started=true;tick=clamp(v,0,playTo());syncMode();hud()
}
function tap(){
 if(!trial||!playing){
  if(trial&&tick<51&&tick>0){play();return}
  stopPlay();m='parry';style=2;speed=1;$('speed').value='1';
  trial={good:[false,false,false],last:-100,offset:[]};tick=0;syncMode();play(true);return
 }
 const stamp=readNow(),j=judge(trial,stamp);
 if(j<0)return;
 for(const a of actors)if(a.key==='catch'+(j+1))a.node.stop();
 nodePlay('parry'+(j+1),QT[j]/20)
}
for(const e of document.querySelectorAll('[data-m]')){
 e.onclick=()=>{stopPlay();dropTrial();m=e.dataset.m;tick=0;syncMode();play(true)}
}
for(const e of document.querySelectorAll('[data-s]'))e.onclick=()=>{
 const live=playing;stopPlay();dropTrial();style=+e.dataset.s;syncMode();if(live)play(true);else hud()
};
for(const e of document.querySelectorAll('[data-v]'))e.onclick=()=>{camId=+e.dataset.v;syncMode();hud()};
$('fx').onclick=()=>{burn=(burn+2)%3;syncMode();hud()};
$('mute').onclick=()=>{
 silent=!silent;if(master)master.gain.setTargetAtTime(silent?0:.93,sound.currentTime,.006);syncMode()
};
$('seek').oninput=e=>position(+e.target.value);
$('speed').onchange=e=>{
 const a=playing;stopPlay();dropTrial();speed=+e.target.value;syncMode();if(a)play();else hud()
};
$('tries').onpointerdown=e=>{if(e.button===0){e.preventDefault();tap()}};
$('tries').onclick=e=>{if(e.detail===0)tap()};
$('play').onclick=toggle;$('restart').onclick=()=>{dropTrial();play(true)};
$('back').onclick=()=>position(readNow()-1/3);$('next').onclick=()=>position(readNow()+1/3);
$('ticks').onclick=e=>{const idx=e.target.dataset.j;if(idx!==undefined)position((isGuard(m)?QT:HT)[Number(idx)])};
window.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey||e.target.tagName==='SELECT'&&e.code!=='KeyF')return;
 if(!['KeyF','Space','ArrowLeft','ArrowRight'].includes(e.code))return;
 e.preventDefault();if(e.repeat)return;
 if(e.code==='KeyF')tap();else if(e.code==='Space')toggle();else position(readNow()+(e.code==='ArrowRight'?1:-1)/3)
});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing){stopPlay();hud()}});
window.bladeReady.then(()=>{syncMode();hud();window.ready214=true});
