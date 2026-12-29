const canvasEl=$('arena'),renderAt=make(canvasEl);
let sceneId='crack',heavy=true,order=retryDemo(sceneId,heavy),camId=7,fx=true,speed=.5,tick=order.acts[1].hit.at+.27,frame=0,playing=false,started=false,silent=false,sound=null,readyMix=null,master=null,actors=[],clock0=0,tick0=0,epoch=0,trial='',announce=false,held=false;
const buffers0={};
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
function readNow(){return playing?clamp(tick0+Math.max(0,timeNow()-clock0)*speed*20,0,order.end):tick}
function halt(){
 actors.forEach(({node})=>{try{node.stop()}catch{}});actors=[]
}
function nodePlay(key,t){
 if(!announce||!buffers0[key]||t*20<tick0-.0001)return;
 const node=sound.createBufferSource();node.buffer=buffers0[key];node.connect(master);
 node.start(Math.max(sound.currentTime,clock0+(t-tick0/20)/speed));
 actors.push({key,t,node})
}



function say(msg){$('challenge').textContent=msg}
let bloodOn=true;
const help='前两次弹开由示范完成。第二次弹开后，按 D 绕向裂痕，途中点 J。砍实后再点 J。';
const inputPads=['left','right','guard','reply'];
function mark(b,t){b.classList.toggle('active',!!t);b.setAttribute('aria-pressed',String(!!t))}
function info(q){
 const hits=hitsAt(q);
 return Array.from({length:4},(_,i)=>{
   const h=hits[i];
   if(!h)return [i===2?(q.carry!==null?'已预按':q.breakGuard?'架剑':'补剑'):'下一剑',q.acts[1]?.hit?.hard?'已断连':'—',null];
   return [i===2&&h.name==='返撩'?'补返撩':h.name,(h.hit?(h.kind==='硬甲弹开'?'弹开':h.kind==='普通鲸甲'?'普通甲':'裂痕')+' '+h.percent+'%':'挥空'),h.at]
 })
}
const notes={
 crack:'右侧裂痕。补返撩打中蓝色裂痕，下一次点按出截月。截月落在完好甲面，按自己的四成结算。',
 coat:'同一步右闪，侧甲完好。补返撩有四成伤害，下一次点按从平刺重起。',
 again:'补返撩出刃后对手再次转身。第三次弹开只保留一成伤害，这套连招到此结束。',
 wrong:'裂痕在右边，剑手从左侧绕过。补返撩只打到另一侧的普通鲸甲，下一剑平刺。',
 hold:'再次绕到侧面，没点普攻就收剑。侧闪本身不会替你出招。',
 stop:'补返撩命中裂痕后不再按键。已经拿到的伤害保留，截月不会自动出招。',
 rest:'第二次被弹开后原地点普攻，平刺撞上正面极硬甲，第三次弹开后断连。',
 guard:'第二次被弹开后立即架剑，不强制追击。'
};
function statusSelect(){
 for(const b of document.querySelectorAll('[data-v]'))mark(b,+b.dataset.v===camId);
 for(const b of document.querySelectorAll('[data-h]'))mark(b,+b.dataset.h===+heavy);
 for(const b of document.querySelectorAll('[data-sc]'))mark(b,!trial&&b.dataset.sc===sceneId);
 for(const b of document.querySelectorAll('[data-manual]'))mark(b,b.dataset.manual===trial);
 $('play').textContent=playing?'暂停':tick>=order.end?'重看':started?'继续播放':'有声播放';
 $('seek').max=order.end;
 $('speed').value=speed===.25?'.25':speed===.5?'.5':'1';
 $('mute').textContent=silent?'开声音':'静音';
 $('fx').textContent=fx?'隐藏火花和刀光':'显示火花和刀光';
 $('blood').textContent=bloodOn?'隐藏血迹':'显示血迹';
 const stamps=trial?[[order.first,'一弹'],[order.since,'二弹']]:info(order).filter(v=>v[2]!==null).map(([l,s,t],i)=>[t,i===0?'一弹':i===1?'二弹':l]);
 $('ticks').innerHTML=stamps.map(([t,l])=>'<button data-jump="'+t+'" style="left:'+(100*t/order.end)+'%" '+(l==='落地'?'data-gate':'')+'>'+l+'</button>').join('');
 $('summary').textContent=trial?'前两击由示范完成。第二次弹开后用 A 或 D 侧闪，途中点 J，确认接触后再点 J。也可按 F 收手。':notes[sceneId]||'本轮回看。点招式可跳到对应时刻。';
 $('track').innerHTML=info(order).map(([l,s,t])=>'<button '+(t===null?'disabled':'data-jump="'+t+'"')+'><b>'+l+'</b><span>'+s+'</span></button>').join('');
}
function promptAt(t){
 const q=order,m=q.extra,b=q.acts[1],h=b?.hit,c=q.acts[2];
 if(t<q.since)return t<q.first?'示范 · 回刺':'示范 · 第一次弹开';
 if(q.breakGuard)return '架剑防御';
 if(c)return t<c.start?'已接'+c.label:t<(c.hit?.at??c.peak)?c.label+'出剑':'收势';
 if(b){
    if(t<(h?.at??b.peak))return b.index===2?'补返撩':'平刺';
    if(!h)return '挥空';
    if(h.hard)return '第三次弹开 · 断连';
    if(t>=h.at+SPAN_NEXT)return '收势';
    return h.crack?'点按截月':'点按平刺'
 }
 if(m){
    if(t<m.end)return q.carry===null?'途中可预按':'已预按 · 等落脚';
    return t>=m.end+STUDY.post?'收势':m.side?'点按补返撩':'点按平刺'
 }
 return retryFree(q,t)?'二次弹开 · 侧闪或防御':'收势'
}
function hud(){
 order.showBlood=bloodOn;renderAt(tick,order,camId,fx);
 $('point').textContent=(trial?'手动　·　':'')+RETRY_LABELS[order.mode];
 $('status').textContent=stateText(order,tick);
 const prompt=promptAt(tick),b=order.acts[1],c=order.acts[2],m=order.extra;
 const i=b?.hit;
 const waiting=m&&tick>=(order.carry??b?.tap??Infinity)&&tick<m.end;
 const label=waiting?'已预按　·　等落地':c&&tick>=c.start?c.label+(tick>=(c.hit?.at??c.peak)?'　·　'+hitsAt(order)[3].percent+'%':''):i&&tick>=i.at?i.hard?'断连':i.crack?'可接截月':'从平刺重起':tick<order.since?'':tick<(m?.start??order.since+3)?'第二次弹开':'';
 $('badge').textContent=trial?prompt:label;
 $('badge').classList.toggle('open',!!waiting||prompt.startsWith('点按')||prompt==='途中可预按');
 const r=info(order),buttons=$('track').children;
 let ix=r.findLastIndex(v=>v[2]!==null&&v[2]<=tick);
 for(let j=0;j<4;j++){
   const button=buttons[j],at=r[j][2];
   button.classList.toggle('now',j===ix);button.classList.toggle('past',at!==null&&at<=tick);
   if(trial&&at!==null)button.querySelector('span').textContent=tick>=at?r[j][1]:'…'
 }
 const ready=playing&&!!trial;
 for(const id of inputPads){
   const button=$(id);button.disabled=!ready;
   const can=retryFree(order,tick)||id==='reply'&&(prompt.startsWith('点按')||prompt==='途中可预按');
   button.classList.toggle('hot',!!ready&&can)
 }
 $('reply').textContent=trial&&ready?(prompt.startsWith('点按')?prompt:prompt==='途中可预按'?'预按一次':waiting?'已预按':'普攻')+'　/　J':'普攻　/　J';
 $('clock').textContent=(tick/20).toFixed(2)+' / '+(order.end/20).toFixed(2)+' s';
 $('progress').style.width=$('pin').style.left=(tick/order.end*100)+'%';$('seek').value=tick
}
function pause(){tick=readNow();playing=false;epoch++;cancelAnimationFrame(frame);halt();statusSelect()}
function fire(from=0){for(let [k,s]of soundAngle(order).slice(from))nodePlay(k,s)}
function advance(t){
 const m=order.extra;
 if(!m||m.done||t<m.end)return;
 const old=soundAngle(order).length;
 if(settleRetry(order,t)&&playing)fire(old);
 statusSelect()
}
function runFrame(){
 if(!playing)return;tick=readNow();advance(tick);hud();
 if(tick>=order.end){
  playing=false;
  if(trial)say('本轮结束。'+(hitsAt(order).map(v=>v.name+' · '+v.kind).join(' → ')||'未点按回刺')+'。点练习可以重来。');
  statusSelect();hud();return
 }
 frame=requestAnimationFrame(runFrame)
}
async function begin(reset=false){
 pause();const tag=++epoch;
 if(reset||tick>=order.end||!started)tick=0;
 started=true;
 try{const loading=loadMix();await sound.resume();await loading;announce=true}
 catch(e){announce=false;say('音频没有初始化，仍可查看动作。')}
 if(tag!==epoch)return;
 clock0=timeNow()+.074;tick0=tick;playing=true;fire();statusSelect();runFrame()
}

function playScene(tag,manual=false){
 pause();trial=manual?tag:'';sceneId=tag;
 order=manual?newRetry(tag,heavy):retryDemo(tag,heavy);tick=0;
 say(manual?'先看两次弹开。等手动提示出现再按 A 或 D，途中点一下 J。':help);begin(true)
}
function restart(){if(sceneId==='replay')begin(true);else playScene(sceneId,!!trial)}
function toggle(){if(playing){pause();hud();return}if(tick>=order.end)restart();else begin()}
function seek(t){
 pause();
 if(trial){trial='';sceneId='replay';say('正在回看本轮。点练习按钮开始新一轮。')}
 tick=clamp(t,0,order.end);started=true;advance(tick);statusSelect();hud()
}
function press7(id){
 if(!playing||!trial)return;
 const t=readNow();advance(t);
 const q=order,prior=soundAngle(q).length;
 if(t<q.since){say('前两击是示范。等第二次弹开后重新点按。');return}
 const ok=id==='guard'?breakToGuard(q,t):id==='reply'?retryTap(q,t):retryStep(q,t,id==='left'?1:-1);
 if(!ok)say(q.acts[1]?.hit?.hard&&t>=q.acts[1].hit.at?'第三次弹开，本轮已断连。':'这次输入没有排入后续。等动作提示后再按。');
 else if(q.breakGuard)say('已转为防御。');
 else if(q.carry!==null)say('记住了一次普攻，等落脚后再出。');
 else if(id!=='reply')say('侧闪中可预按一次普攻。');
 else say('已出'+q.acts.at(-1).label+'。以剑刃接触位置为准。');
 fire(prior);statusSelect();tick=t;hud()
}
for(const b of document.querySelectorAll('[data-v]'))b.onclick=()=>{camId=+b.dataset.v;statusSelect();hud()};
for(const b of document.querySelectorAll('[data-sc]'))b.onclick=()=>playScene(b.dataset.sc);
for(const b of document.querySelectorAll('[data-h]'))b.onclick=()=>{heavy=!!+b.dataset.h;playScene(sceneId==='replay'?'crack':sceneId,!!trial)};
for(const b of document.querySelectorAll('[data-manual]'))b.onclick=()=>playScene(b.dataset.manual,true);
$('blood').onclick=()=>{bloodOn=!bloodOn;statusSelect();hud()};
$('restart').onclick=restart;$('play').onclick=toggle;
$('seek').oninput=e=>seek(+e.target.value);
for(let n of ['track','ticks'])$(n).onclick=e=>{const b=e.target.closest('[data-jump]');if(b)seek(+b.dataset.jump)};
$('back').onclick=()=>seek(readNow()-1/3);$('next').onclick=()=>seek(readNow()+1/3);
$('speed').onchange=e=>{const go=playing,n=+e.target.value;pause();speed=n;statusSelect();if(go)begin();else hud()};
$('mute').onclick=()=>{silent=!silent;if(master)master.gain.setTargetAtTime(silent?0:.93,sound.currentTime,.006);statusSelect()};
$('fx').onclick=()=>{fx=!fx;statusSelect();hud()};
for(const el of [...inputPads.map(v=>$(v)),canvasEl]){
 const hit=()=>{if(trial)press7(el===canvasEl?'reply':el.id);else if(el===canvasEl)toggle()};
 el.onpointerdown=e=>{if(e.button!==0||!e.isPrimary)return;e.preventDefault();hit()};
 el.onclick=e=>{if(e.detail===0)hit()}
}
const hand={KeyJ:'reply',KeyA:'left',KeyD:'right',KeyF:'guard'},downKeys=new Set();
window.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||!hand[e.code]&&!['Space','ArrowLeft','ArrowRight'].includes(e.code))return;
 if(e.target.tagName==='SELECT'&&!hand[e.code])return;
 e.preventDefault();if(e.repeat)return;
 if(hand[e.code]){if(downKeys.has(e.code))return;downKeys.add(e.code);press7(hand[e.code]);return}
 if(e.code==='Space')toggle();else seek(readNow()+(e.code==='ArrowLeft'?-1:1)/3)
});
window.addEventListener('keyup',e=>downKeys.delete(e.code));
window.addEventListener('blur',()=>downKeys.clear());
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing){pause();hud()}});
window.bladeReady.then(()=>{statusSelect();hud();window.ready214=true});
