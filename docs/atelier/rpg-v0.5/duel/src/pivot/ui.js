const canvasEl=$('arena'),renderAt=make(canvasEl);
let sceneId='late',heavy=true,order=angleDemo(sceneId,heavy),camId=7,fx=true,speed=.5,tick=order.acts[0].hit.at+.27,frame=0,playing=false,started=false,silent=false,sound=null,readyMix=null,master=null,actors=[],clock0=0,tick0=0,epoch=0,trial='',announce=false,held=false;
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
const help='点练习，等对方的刀弹开再点 J。回刺碰甲后按 A 或 D，途中再点一次 J。';
const inputPads=['left','right','guard','reply'];
function mark(b,t){b.classList.toggle('active',!!t);b.setAttribute('aria-pressed',String(!!t))}
function info(q){
 const a=hitsAt(q),m=q.move,k=q.acts[0],j=q.pending??k?.tap;
 const empty=(title,subtitle='—')=>[title,subtitle,null];
 const out=[q.valid?['回刺','弹开 · 10%',q.first]:['振刀','等新按键',CONTACT]];
 if(m){
    out.push([m.sign>0?'左闪':'右闪',j<m.end?'途中预按':'侧闪',j<m.end?j:m.start]);
    out.push(m.done?[m.side?'落到侧面':'落在正面',m.block?'受墙阻挡':m.side?'落地': '已回身',m.end]:empty('等落地'));
 }else if(q.guard){
    out.push(['防御','架剑',q.guard],empty('保留自保'))
 }else out.push(empty('侧闪'),k?['留在正面','原地',k.tap]:empty('落点'));
 out.push(k?[k.label,a[1].hit?(a[1].percent+'% · '+(k.hit.hard?'弹开':'触甲')):'挥空',a[1].at]:empty(q.pending!==null?'已预按':'下一剑',q.guard?'不追击':'—'));
 return out
}
const notes={
 face:'你已绕到原来的侧面，金色正甲却在落地前转向你。落地选平刺，剑尖撞甲弹开。',
 late:'落地先接返撩。出刃后对手转身，金甲截住上挑的剑锋，返撩仍然成立，只造成返撩无甲伤害的 10%。',
 wait:'对手转了过来。没有预按第二次普攻，落地只收势，不自动补一剑。',
 left:'回刺碰硬甲。左闪时已按下普攻，落地在侧面，返撩从肋下掠过普通鲸甲。',
 right:'右闪后落到侧面，再点普攻同样接返撩。是否打中仍看剑刃的位置。',
 stay:'不侧闪。下一次点按从平刺重起，剑尖又碰到金色正甲，再次弹开。',
 wall:'和左闪预按使用相同的按键与时间。矮墙拦住路线，留在正面，预按只出平刺。',
 hold:'侧闪绕到一旁，没再点普攻就收剑。成功换位不会白送一次伤害。',
 defend:'剑尖刚碰甲就按防御，手臂卸力接架剑，不必等待弹刀动画放完。',
 evade:'已经成功侧闪，返撩照常出剑。对手让开，返撩只有风声。',
 bare:'只看弹刀。金色护片挡住剑尖，碰甲一次、音效一次。对手没有血迹和拔剑回肩。'
};
function statusSelect(){
 for(const b of document.querySelectorAll('[data-v]'))mark(b,+b.dataset.v===camId);
 for(const b of document.querySelectorAll('[data-h]'))mark(b,+b.dataset.h===+heavy);
 for(const b of document.querySelectorAll('[data-sc]'))mark(b,!trial&&b.dataset.sc===sceneId);
 mark($('try'),trial==='open');mark($('tryWall'),trial==='wall');mark($('tryFace'),trial==='face');mark($('tryLate'),trial==='late');
 $('play').textContent=playing?'暂停':tick>=order.end?'重看':started?'继续播放':'有声播放';
 $('seek').max=order.end;
 $('speed').value=speed===.25?'.25':speed===.5?'.5':'1';
 $('mute').textContent=silent?'开声音':'静音';
 $('fx').textContent=fx?'隐藏火花和刀光':'显示火花和刀光';
 let stamps=[[CONTACT,'振刀']];
 if(!trial){
   if(order.valid)stamps.push([order.first,'碰甲']);
   if(order.move)stamps.push([order.move.end,'落地']);
   if(order.acts.length)stamps.push([order.acts[0].hit?.at??order.acts[0].peak,order.acts[0].label]);
 }
 $('ticks').innerHTML=stamps.map(([t,l])=>'<button data-jump="'+t+'" style="left:'+(100*t/order.end)+'%" '+(l==='落地'?'data-gate':'')+'>'+l+'</button>').join('');
 $('summary').textContent=trial?'自动接刀，自己反击。看对手脚下金色短弧朝向，落地选招，剑锋触甲时结算。':notes[sceneId]||'本轮回看。点招式可跳到对应时刻。';
 $('track').innerHTML=info(order).map(([l,s,t])=>'<button '+(t===null?'disabled':'data-jump="'+t+'"')+'><b>'+l+'</b><span>'+s+'</span></button>').join('');
}
function promptAt(t){
 const q=order,m=q.move;
 if(!trial)return '';
 if(t<CONTACT)return '准备接刀';
 if(t<CONTACT+q.open)return '等刀尖弹开';
 if(!q.valid)return t<CONTACT+BUFFER?'点按回刺':'收势';
 if(t<q.first)return '回刺出剑';
 if(q.guard)return '防御';
 if(q.acts.length)return stateText(q,t);
 if(m){
  if(t<m.end)return q.pending===null?'途中可预按':'已预按 · 等落地';
  if(t>=m.end+STUDY.post)return '收势';
  return m.side?'点按返撩':'点按平刺';
 }
 return eligible(q,t)?'侧闪 / 原地再刺 / 防御':'收势'
}
function hud(){
 renderAt(tick,order,camId,fx);
 const p=stateText(order,tick),m=order.move,k=order.acts[0];
 $('point').textContent=trial?'手动练习　·　'+(trial==='wall'?'左侧有墙':trial==='face'?'提前回身':trial==='late'?'出刃后回身':'保持朝向'):SLOT[sceneId]||'练习回看';
 $('status').textContent=p;
 const prompt=promptAt(tick);
 const stamp=order.pending??k?.tap??Infinity;
 const wait=m&&tick>=stamp&&tick<m.end;
 const label=wait?'已预按　·　等落地':k?.hit&&tick>=k.hit.at&&tick<k.hit.at+3.78?k.label+(k.hit.hard?'　·　极硬甲 10%':'　·　普通甲 40%'):m&&tick>=m.end&&tick<m.end+3.25?(m.side?'侧面　·　'+(k&&tick>=stamp?'返撩':'已落地'):'正面　·　'+(k&&tick>=stamp?'平刺':'已落地')):tick>=order.first&&tick<order.first+1.51?'极硬甲　·　10%':'';
 $('badge').textContent=trial?prompt:label;
 $('badge').classList.toggle('open',!!wait||prompt.startsWith('点按')||prompt==='途中可预按');
 const r=info(order),buttons=$('track').children;
 let ix=r.findLastIndex(v=>v[2]!==null&&v[2]<=tick);
 for(let j=0;j<4;j++){
   const b=buttons[j],at=r[j][2];
   b.classList.toggle('now',j===ix);b.classList.toggle('past',at!==null&&at<=tick);
   if(trial&&at!==null)b.querySelector('span').textContent=tick>=at?r[j][1]:'…';
 }
 const ready=playing&&!!trial;
 for(const id of inputPads){
   const b=$(id);b.disabled=!ready;
   const usable=id==='reply'?(prompt.startsWith('点按')||prompt==='途中可预按'||prompt.startsWith('侧闪 /')):eligible(order,tick)&&!m;
   b.classList.toggle('hot',!!ready&&usable)
 }
 $('reply').textContent=trial&&ready?(prompt.startsWith('点按')?prompt:prompt==='途中可预按'?'预按一次':wait?'已预按':'普攻')+'　/　J':'普攻　/　J';
 $('clock').textContent=(tick/20).toFixed(2)+' / '+(order.end/20).toFixed(2)+' s';
 $('progress').style.width=$('pin').style.left=(tick/order.end*100)+'%';$('seek').value=tick
}
function pause(){tick=readNow();playing=false;epoch++;cancelAnimationFrame(frame);halt();statusSelect()}
function fire(from=0){for(let [k,s]of soundAngle(order).slice(from))nodePlay(k,s)}
function advance(t){
 if(!order.move||order.move.done||t<order.move.end)return;
 const old=soundAngle(order).length;
 const active=settleStep(order,t);
 if(active&&playing)fire(old);
 if(trial)say(order.move.side?active?'落到侧面。按过一次，接一次返撩。':'已经在侧面，点 J 接返撩。':active?(order.move.block?'墙挡住了侧闪。刚才的一按出平刺。':'落地时对方已转过来。刚才的一按出平刺。'):'仍在正面。点 J 从平刺重起。');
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
 order=manual?makePlate(tag,heavy,100,true):angleDemo(tag,heavy);tick=0;
 say(manual?'等对手刀尖弹开，看到「点按回刺」时点一下 J。':help);begin(true)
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
 const t=readNow();
 advance(t);
 const q=order,prior=soundAngle(q).length;
 if(!q.valid){
  const d=t-CONTACT;
  if(id!=='reply'||d<q.open||tick<CONTACT+q.open){say('太早了。等刀尖分开，松开再点一下普攻。');return}
  if(d>=BUFFER)return;
  order=makePlate(trial,heavy,d,true);say('看剑尖碰甲。想绕侧就按 A 或 D，想原地平刺就再点 J。')
 }else if(id==='left'||id==='right'){
  if(!tryMove(q,t,id==='left'?1:-1)){say('要先等回刺弹开。这套练习只演示一次侧闪。');return}
  say('侧闪中可点一次 J。等落地后看接哪一剑。')
 }else if(id==='guard'){
  if(!guardAfter(q,t)){say('防御演示从回刺刚弹开开始。');return}
  say('成功转为架剑，收住反击。')
 }else{
  if(!strikeAgain(q,t)){say(q.pending!==null?'已经记下这一下。再按不会多出一剑。':'这一下没有排进连招。等碰到硬甲再点。');return}
  say(q.pending!==null?'已记住这次点按，等落地决定招式。':'已接「'+q.acts[0].label+'」。')
 }
 fire(prior);statusSelect();tick=t;hud()
}
for(const b of document.querySelectorAll('[data-v]'))b.onclick=()=>{camId=+b.dataset.v;statusSelect();hud()};
for(const b of document.querySelectorAll('[data-sc]'))b.onclick=()=>playScene(b.dataset.sc);
for(const b of document.querySelectorAll('[data-h]'))b.onclick=()=>{heavy=!!+b.dataset.h;playScene(sceneId==='replay'?'left':sceneId,!!trial)};
$('try').onclick=()=>playScene('open',true);$('tryWall').onclick=()=>playScene('wall',true);
$('tryFace').onclick=()=>playScene('face',true);$('tryLate').onclick=()=>playScene('late',true);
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
