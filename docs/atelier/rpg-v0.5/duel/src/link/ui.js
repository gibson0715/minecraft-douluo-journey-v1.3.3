
const canvasEl=$('arena'),renderAt=make(canvasEl);
let sceneId='through',heavy=true,order=demoRoute(sceneId,heavy),camId=0,fx=true,blood='full',speed=.5,tick=28.94,frame=0,playing=false,started=false,silent=false,sound=null,readyMix=null,master=null,actors=[],clock0=0,tick0=0,epoch=0,trial='',announce=false,held=false;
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
const help='点一下出一剑。练习自动接刀，等对方刀尖弹开再按 J 或点画面。建议先用四分之一速。';
function eventsOf(q){
 let r=[];
 if(q.valid)r.push({name:'回刺',at:q.first,hit:q.connects,idx:q.connects?'一':'空',start:CONTACT+q.down});
 for(const v of q.acts)r.push({name:v.label,at:v.hit?.at??v.peak,hit:!!v.hit,idx:['','一','二','三'][v.index],start:v.start});
 return r
}
function mark(b,t){b.classList.toggle('active',!!t);b.setAttribute('aria-pressed',String(!!t))}
function statusSelect(){
 for(const b of document.querySelectorAll('[data-v]'))mark(b,+b.dataset.v===camId);
 for(const b of document.querySelectorAll('[data-h]'))mark(b,+b.dataset.h===+heavy);
 for(const b of document.querySelectorAll('[data-sc]'))mark(b,!trial&&b.dataset.sc===sceneId);
 mark($('practiceHit'),trial==='through');mark($('practiceMiss'),trial==='missed');
 $('play').textContent=playing?'暂停':tick>=order.end?'重看':started?'继续播放':'有声播放';
 $('seek').max=order.end;
 $('speed').value=speed===.25?'.25':speed===.5?'.5':'1';
 $('mute').textContent=silent?'开声音':'静音';
 $('blood').value=blood;$('fx').textContent=fx?'隐藏火花和刀光':'显示火花和刀光';
 const m=[[11,'振刀'],[11+order.open,'弹开']],hits=eventsOf(order);
 if(!trial)hits.forEach(v=>m.push([v.at,v.name]));
 $('ticks').innerHTML=m.map(([t,l])=>'<button data-jump="'+t+'" style="left:'+(100*t/order.end)+'%" '+(l==='弹开'?'data-gate':'')+'>'+l+'</button>').join('');
 $('track').innerHTML=hits.length?hits.map((v,i)=>'<button data-jump="'+v.at+'">'+v.idx+'　'+v.name+'<span class="'+(v.hit?'ok':'no')+'">'+(v.hit?'命中':'挥空')+'　'+(v.at/20).toFixed(2)+' s</span></button>').join(''):'<button data-jump="11">振刀<span>没有后续输入</span></button>';
 if(trial)$('summary').textContent='接刀自动完成。每个动作最多预按一次后续普攻。连续按住不会追击。';
 else $('summary').textContent=({
  through:'回刺已经打中。抽剑时压低手腕，补步返撩，再从肩头斜劈收招。',
  missed:'回刺扎空，没有命中声。再次点按后先转身找准位置，从平刺重新起手。',
  stop:'只点一次回刺。轻敌收胸后滑，拔剑时肩膀略向前带，双方各自站稳。',
  two:'只点两次。回刺后返撩，未收到第三次输入就收剑。',
  escape:'回刺打中，返撩时对手闪开。能接下一剑不代表下一剑一定命中。',
  before:'碰刀时按住不放。刀尖分离后没有新按键，保留振刀，收势不追。'
 })[sceneId]||'逐帧看实际练习。';
 $('reply').disabled=!trial;
}
function promptAt(t){
 const q=order;
 if(!trial)return '';
 if(!q.valid){
   if(t<CONTACT)return '准备接刀';
   if(t<CONTACT+q.open)return '先等刀弹开';
   return t<CONTACT+BUFFER?'点按回刺':'收势'
 }
 const slot=nextSlot(q);
 if(!slot)return '最后一剑';
 if(t<slot.open)return q.acts.length?'已接 '+q.acts.at(-1).label:'回刺出剑';
 return t>=slot.close?'收势':'点按'+STEP_NAME[slot.index]
}
function hud(){
 renderAt(tick,order,camId,fx,blood);
 const ev=eventsOf(order);let i=ev.findLastIndex(v=>tick>=v.start),v=ev[i],count=ev.filter(a=>a.hit&&a.at<=tick).length;
 $('point').textContent=trial?'手动练习　·　'+(trial==='missed'?'对手侧闪':'正面接招'):PLAY[sceneId]||'回看';
 $('status').textContent=(tick<11?'来刀':tick<11+order.open?'振刀':!v?'弹开':tick<v.at?v.name+'出剑':tick-v.at<3.68?v.name+(v.hit?'命中':'挥空'):'收势')+'　/　命中 '+count+' 次';
 const b=promptAt(tick);
 $('badge').textContent=trial?b:!order.valid&&tick>11?'早按不留　·　不追击':v&&tick>=v.at&&tick<v.at+3.47?v.name+(v.hit?'　·　命中':'　·　挥空'):'';
 const hot=b.startsWith('点按');$('reply').classList.toggle('hot',hot);
 $('badge').classList.toggle('open',hot);$('badge').classList.toggle('miss',!trial&&v&&!v.hit);
 $('reply').textContent=trial?b+'　/　J':'普攻　/　J';
 const buttons=$('track').children;
 for(let j=0;j<ev.length;j++){
  buttons[j].classList.toggle('now',i===j);buttons[j].classList.toggle('past',tick>=ev[j].at);
  if(trial&&tick<ev[j].at)buttons[j].querySelector('span').textContent='待出剑';
  else if(trial)buttons[j].querySelector('span').textContent=ev[j].hit?'命中':'挥空'
 }
 $('clock').textContent=(tick/20).toFixed(2)+' / '+(order.end/20).toFixed(2)+' s';
 $('progress').style.width=$('pin').style.left=(tick/order.end*100)+'%';$('seek').value=tick
}
function pause(){tick=readNow();playing=false;epoch++;cancelAnimationFrame(frame);halt();statusSelect()}
function runFrame(){
 if(!playing)return;tick=readNow();hud();
 if(tick>=order.end){
  playing=false;if(trial){say('本轮结束。'+(eventsOf(order).map(v=>v.name+(v.hit?'命中':'挥空')).join(' → ')||'没有反击')+'。再点练习可以重来。')}
  statusSelect();hud();return
 }
 frame=requestAnimationFrame(runFrame)
}
function fire(from=0){for(let [k,s]of scoreRoute(order).slice(from))nodePlay(k,s)}
async function begin(reset=false){
 pause();const tag=++epoch;
 if(reset||tick>=order.end||!started)tick=0;
 started=true;
 try{const loading=loadMix();await sound.resume();await loading;announce=true}
 catch(e){announce=false;say('音频没有初始化，仍可查看动作。')}
 if(tag!==epoch)return;
 clock0=timeNow()+.074;tick0=tick;playing=true;fire();statusSelect();runFrame()
}
function playScene(kind,interactive=false){
 pause();trial=interactive?kind:'';sceneId=kind;
 order=interactive?newRoute('still',heavy,100,true):demoRoute(kind,heavy);
 tick=0;
 say(interactive?'先等金色火花退开。看到「点按回刺」开始，每剑松开再点。':help);
 begin(true)
}
function restart(){if(sceneId==='replay')begin(true);else playScene(sceneId,!!trial)}
function toggle(){
 if(playing){pause();hud();return}
 if(tick>=order.end)restart();else begin()
}
function seek(t){
 pause();tick=clamp(t,0,order.end);started=true;
 if(trial){trial='';sceneId='replay';say('正在回看本轮。点练习按钮开始新一轮。')}
 statusSelect();hud()
}
function tap(){
 if(!playing||!trial)return;
 const t=readNow(),prior=scoreRoute(order).length;
 if(!order.valid){
  const d=t-CONTACT;
  if(d<order.open||tick<CONTACT+order.open){say('太早了。松开，等刀刃分开后再点。');return}
  if(d>=BUFFER)return;
  order=newRoute(trial,heavy,d,true);say('已经出回刺，收剑时再点普攻。');
 }else{
  if(!addTap(order,t)){say('这一下没有排进连招。等新的点按提示再出剑。');return}
  say('接上「'+order.acts.at(-1).label+'」。'+(nextSlot(order)?'松开，等下一个提示再点。':'这套连招到这里收势。'))
 }
 fire(prior);statusSelect();hud()
}
for(const b of document.querySelectorAll('[data-v]'))b.onclick=()=>{camId=+b.dataset.v;statusSelect();hud()};
for(const b of document.querySelectorAll('[data-sc]'))b.onclick=()=>playScene(b.dataset.sc);
for(const b of document.querySelectorAll('[data-h]'))b.onclick=()=>{heavy=!!+b.dataset.h;playScene(sceneId==='replay'?'through':sceneId,!!trial)};
$('practiceHit').onclick=()=>playScene('through',true);$('practiceMiss').onclick=()=>playScene('missed',true);
$('restart').onclick=()=>sceneId==='replay'?begin(true):restart();$('play').onclick=toggle;
$('seek').oninput=e=>seek(+e.target.value);
for(let n of ['track','ticks'])$(n).onclick=e=>{const b=e.target.closest('[data-jump]');if(b)seek(+b.dataset.jump)};
$('back').onclick=()=>seek(readNow()-1/3);$('next').onclick=()=>seek(readNow()+1/3);
$('blood').onchange=e=>{blood=e.target.value;hud()};
$('speed').onchange=e=>{const go=playing,n=+e.target.value;pause();speed=n;statusSelect();if(go)begin();else hud()};
$('mute').onclick=()=>{silent=!silent;if(master)master.gain.setTargetAtTime(silent?0:.93,sound.currentTime,.006);statusSelect()};
$('fx').onclick=()=>{fx=!fx;statusSelect();hud()};
for(const el of [$('reply'),canvasEl]){
 el.onpointerdown=e=>{if(e.button!==0||!e.isPrimary)return;e.preventDefault();if(trial)tap();else toggle()};
 el.onclick=e=>{if(e.detail===0){if(trial)tap();else toggle()}}
}
window.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||!['KeyJ','Space','ArrowLeft','ArrowRight'].includes(e.code))return;
 if(e.target.tagName==='SELECT'&&e.code!=='KeyJ')return;
 e.preventDefault();if(e.repeat)return;
 if(e.code==='KeyJ'){if(held)return;held=true;tap();return}
 if(e.code==='Space')toggle();else seek(readNow()+(e.code==='ArrowLeft'?-1:1)/3)
});
window.addEventListener('keyup',e=>{if(e.code==='KeyJ')held=false});
window.addEventListener('blur',()=>held=false);
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)pause()});
window.bladeReady.then(()=>{statusSelect();hud();window.ready214=true});
