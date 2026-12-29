const canvasEl=$('arena'),renderAt=make(canvasEl);
let sceneId='crack',heavy=true,order=retryDemo(sceneId,heavy),camId=7,fx=true,speed=.25,tick=order.acts[1].hit.at+.27,frame=0,playing=false,started=false,silent=false,sound=null,readyMix=null,master=null,actors=[],clock0=0,tick0=0,epoch=0,trial='',announce=false,held=false;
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
const help='选练习，等补返撩出刃再按一次 J。脚未落地时按的那一下只用于补返撩。';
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
 miss:'补返撩已经出刃，下一击也已预按。对手退开，扫完剑路仍未触及，预按清空，剑手停步收势。',
 fresh:'挥空已清掉旧预按。重新点按后从平刺起手，对手仍在剑尖以外，平刺也会扑空。',
 crack:'右侧裂痕。补返撩打中蓝色裂痕，已预按的下一剑出截月。截月落在完好甲面，按自己的四成结算。',
 coat:'同一步右闪，侧甲完好。补返撩有四成伤害，预按接平刺。',
 again:'补返撩出刃后对手再次转身。第三次弹开只保留一成伤害，预按清空，连招结束。',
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
 $('summary').textContent=trial?'出刃后点一次 J 即可。裂痕接截月，普通甲重起，第三次弹开或挥空时清除预按。也可按 F 收手。':notes[sceneId]||'本轮回看。点招式可跳到对应时刻。';
 $('track').innerHTML=info(order).map(([l,s,t])=>'<button '+(t===null?'disabled':'data-jump="'+t+'"')+'><b>'+l+'</b><span>'+s+'</span></button>').join('');
}
function promptAt(t){
 const q=order,m=q.extra,b=q.acts[1],h=b?.hit,c=q.acts[2];
 if(t<q.since)return t<q.first?'示范 · 回刺':'示范 · 第一次弹开';
 if(q.breakGuard)return '架剑防御';
 if(m&&b&&t<m.end)return t<m.start?'准备右闪':'示范 · 右闪';
 if(c)return t<c.start?'已接'+c.label:t<outcomeTime(c)?c.label+'出剑':c.hit?'收势':'平刺 · 挥空';
 if(b){
    if(t<b.start)return '准备出刃';
    if(t<outcomeTime(b))return b.index!==2?'平刺':q.reserve!==null?'已预按 · 等接触':'出刃可预按';
    if(!h)return t<outcomeTime(b)+SPAN_NEXT?'点按平刺 · 挥空已清除':'收势';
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
 const inSwing=b&&order.queuedAt!==null&&tick>=order.queuedAt&&tick<outcomeTime(b);
 const cleared=b&&!b.hit&&tick>=outcomeTime(b)&&(!c||tick<c.tap);
 const label=inSwing?'已预按 · 等接触':cleared?'挥空 · 预按清除':waiting?'已预按　·　等落地':c&&tick>=c.start?c.label+(tick>=outcomeTime(c)?(c.hit?'　·　'+hitsAt(order)[3].percent+'%':' · 挥空'):''):i&&tick>=i.at?i.hard?'第三次弹开 · 预按清除':i.crack?(c?'接截月':'可接截月'):'从平刺重起':tick<order.since?'':tick<(m?.start??order.since+3)?'第二次弹开':'';
 $('badge').textContent=trial?prompt:label;
 $('badge').classList.toggle('open',!!waiting||prompt.startsWith('点按')||['途中可预按','出刃可预按'].includes(prompt));
 const r=info(order),buttons=$('track').children;
 let ix=r.findLastIndex(v=>v[2]!==null&&v[2]<=tick);
 for(let j=0;j<4;j++){
   const button=buttons[j],at=r[j][2];
   button.classList.toggle('now',j===ix);button.classList.toggle('past',at!==null&&at<=tick);
   if(trial&&j===3&&order.reserve!==null)button.querySelector('b').textContent='已预按';
   if(trial&&at!==null)button.querySelector('span').textContent=tick>=at?r[j][1]:'…'
 }
 const ready=playing&&!!trial;
 for(const id of inputPads){
   const button=$(id);button.disabled=!ready;
   const can=retryFree(order,tick)||id==='reply'&&(prompt.startsWith('点按')||['途中可预按','出刃可预按'].includes(prompt));
   button.classList.toggle('hot',!!ready&&can)
 }
 $('reply').textContent=trial&&ready?(prompt.startsWith('点按')?prompt.split(' ·')[0]:['途中可预按','出刃可预按'].includes(prompt)?'预按一次':waiting?'已预按':'普攻')+'　/　J':'普攻　/　J';
 $('clock').textContent=(tick/20).toFixed(2)+' / '+(order.end/20).toFixed(2)+' s';
 $('progress').style.width=$('pin').style.left=(tick/order.end*100)+'%';$('seek').value=tick
}
function pause(){tick=readNow();playing=false;epoch++;cancelAnimationFrame(frame);halt();statusSelect()}
function fire(from=0){for(let [k,s]of soundAngle(order).slice(from))nodePlay(k,s)}
function advance(t){
 const m=order.extra;
 const old=soundAngle(order).length;
 let refresh=false;
 if(m&&!m.done&&t>=m.end){settleRetry(order,t);refresh=true}
 const b=order.acts[1];
 if(b&&b.index===2&&!order.resolved&&t>=outcomeTime(b)){
    const held=order.reserve!==null;
    settleIntent(order,t);refresh=true;
    if(trial&&held)say(!b.hit?'整剑挥空，已清除预按。现在可重新点 J 出平刺。':b.hit.hard?'第三次弹开，已断连。预按清空。':'预按生效，接'+order.acts[2].label+'。')
 }
 if(refresh){if(playing)fire(old);statusSelect()}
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
 if(manual&&$('fast').checked){
   retryStep(order,order.since+2.84,-1);
   retryTap(order,order.extra.start+3.07);settleRetry(order,order.extra.end);
   tick=order.since-1.9;started=true;
   say('右闪与补剑已示范。等「出刃可预按」亮起，点一下 J。');
   begin(false)
 }else{
   say(manual?'等第二次弹开，按 A 或 D，途中点 J。补返撩出刃后再点一次 J。':help);begin(true)
 }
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
 if(!ok)say(q.reserve!==null?'已经记住一次，连续点按不会多出剑。':q.acts[1]?.hit?.hard&&t>=q.acts[1].hit.at?'第三次弹开，本轮已断连。':'这次输入没有排入后续。等动作提示后再按。');
 else if(q.reserve!==null)say('已预按。等这一剑碰到目标或挥空，再决定是否出招。');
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
$('fast').onchange=()=>{if(trial)playScene(trial,true);else say($('fast').checked?'点练习后，从第二次弹开接手，闪避和补剑由示范完成。':'点练习后，第二次弹开时开始自己闪避。')};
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
