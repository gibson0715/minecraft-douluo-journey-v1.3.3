
const canvasEl=$('arena'),renderAt=make(canvasEl);
let response='follow',method='pull',grade='normal',blood='full',kind='front',heavy=true,order=fixedOrder(kind,heavy,undefined,response),camId=6,burn=true,speed=.5,tick=22.47,frame=0,playing=false,started=false,silent=false,sound=null,readyMix=null,master=null,actors=[],clock0=0,tick0=0,epoch=0,trial=null,announce=false;
const buffers0={},heldKeys=new Set();

function scoreClips(q){
 const prep=[['attack'+(q.tip+1),CONTACT/20-(q.heavy?.178:.145)],[(q.blue?'parry':'catch')+(q.tip+1),CONTACT/20]];
 if(q.blue&&q.heavy)prep.push(['wind_groundHeel',(CONTACT+2.14)/20]);
 const follow=[];
 if(q.valid){
   if(q.dir)follow.push([q.dir>0?'wind_clothL':'wind_clothR',(CONTACT+q.elapsed+.44)/20]);
   const hit=CONTACT+q.contact;
   follow.push(['wind'+(q.aim+1),hit/20-[.134,.113,.126][q.aim]]);
   if(q.connects)follow.push(['flesh'+(q.aim+1),hit/20]);
 }
 return {prep,follow}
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

const instruct='点「只练反击」，等对方刀尖弹开再按 J 或点画面。想自己接刀就选「振刀接反击」，先按 F。按住 A 或 D 可绕侧。';
function notice(msg){$('challenge').textContent=msg}
function syncMode(){
 for(let b of document.querySelectorAll('[data-h],[data-m],[data-v]')){
  const d=b.dataset;let on=d.h!==undefined?+d.h===+heavy:d.m!==undefined?d.m===order.kind&&!trial:+d.v===camId;
  b.classList.toggle('active',!!on);b.setAttribute('aria-pressed',String(!!on))
 }
 $('mute').textContent=silent?'打开声音':'静音';$('fx').textContent=burn?'隐藏火花和刀光':'恢复火花和刀光';
 $('play').textContent=playing?'暂停':tick>=order.end?'重新播放':started?'继续播放':'有声播放';
 $('seek').max=order.end;
 const marks=[[CONTACT,order.blue?'振刀':'格挡']];
 if(order.blue)marks.push([CONTACT+order.open,'弹开']);
 for(const b of document.querySelectorAll('[data-g]')){
   b.classList.toggle('active',b.dataset.g===grade);b.setAttribute('aria-pressed',String(b.dataset.g===grade))
 }
 $('jump').disabled=!order.connects;
 $('release').textContent=order.blue?'+'+order.open*50+' ms':'无';
 $('blood').value=blood;
 $('speed').value=speed===.5?'.5':speed===.25?'.25':'1';
 const canPull=!!(order.extraction&&grade==='normal'&&blood!=='off'&&blood!=='old');
 for(const n of ['single','dual','pinIn','pinOut','snap'])$(n).disabled=!canPull;
 for(const [n,m] of [['single','arc'],['dual','pull']]){
   $(n).classList.toggle('active',method===m&&canPull);
   $(n).setAttribute('aria-pressed',String(method===m&&canPull))
 }
 if(canPull&&method==='pull')marks.push([CONTACT+order.contact+order.extraction.release,'拔剑']);
 if(order.valid)marks.push([CONTACT+order.contact,order.connects?'切入':'挥空']);
 $('ticks').innerHTML=marks.map(([x,l])=>'<button '+(l==='弹开'?'data-gate ':'')+'data-pos="'+x+'" style="left:'+(100*x/order.end)+'%">'+l+'</button>').join('');
 $('m0').textContent='0.550 s　'+(order.blue?'振刀':'普通挡');
 $('m1').textContent=order.valid?'+'+Math.round(50*order.start)+' ms':'—';
 $('m2').textContent=order.connects?'出刃后 '+Math.round(50*(order.contact-order.start))+' ms':order.valid?'未接触':'—';
 $('explain').innerHTML=trial?'<b>正在练习</b>　等刀尖弹开再点一次。早按不保留，松开后可以重按。点慢放会等比延长练习时间。':({
  front:canPull&&method==='pull'?'<b>入与出</b>　命中后 '+Math.round(order.extraction.release*50)+' 毫秒剑尖脱离。暗红留在切口，短弧牵住剑尖。只有一次切入声。':'<b>顺势直刺</b>　先看接触，再对照普通、暴击和破韧表现。',
  left:'<b>左绕回切</b>　先卸开，再贴身绕过对方的持剑侧，转髋横切。俯视可以检查路线。',
  right:'<b>右绕反撩</b>　下潜、错步，从对方另一侧向上挑肋。第一人称保持地平线稳定。',
  early:'<b>按早了</b>　碰剑同时只按一次，后面没有补按。保留振刀，绝不自动追击。',
  rest:'<b>只接不追</b>　回魂收益仍在。不给攻击输入，不自动突进或补一剑。',
  miss:'<b>对手闪开</b>　起手后不吸附目标。剑路保留，切入声和受力全部取消。',
  wall:'<b>左路受阻</b>　演示场沿左侧路径检测到石墙，保留原地出剑。游戏里还要检查落脚点和高度。',
  block:'<b>提前举剑</b>　普通格挡屈肘后退。没有振刀反击的提示、刃鸣和奖励。'
 })[order.kind];
 $('speed').disabled=!!trial&&playing;
 document.querySelector('[data-v="5"]').disabled=!!order.dir||order.wall||order.kind==='miss'||!!trial;
 document.querySelector('[data-v="6"]').disabled=!!order.dir||order.wall||order.kind==='miss'||!!trial;
 const review=reviewEnabled();
 for(const n of ['older','newer','sink','slip','lead','settled'])$(n).disabled=!review;
 for(const [id,r] of [['older','old'],['newer','follow']]){
   const sel=review&&order.response===r;
   $(id).classList.toggle('active',sel);$(id).setAttribute('aria-pressed',String(sel))
 }
 if(review&&camId===6)$('explain').innerHTML='<b>受力对照</b>　点「收胸」至「站稳」可以直接看动作。切换新旧版本时停在同一帧，留意红方的肩膀和脚跟。';
}
function reviewEnabled(){return !trial&&order.kind==='front'&&!!order.extraction}
function hud(){
 const q=order,a=tick-CONTACT;
 renderAt(tick,q,camId,burn,blood,grade,method);
 const title=trial?(trial.auto?'练习反击':'手动接刀'):txtKind[q.kind];
 $('point').textContent=(heavy?'重纵劈':'轻斜斩')+'　/　'+title;
 $('status').textContent=a<0?'来刀':!q.blue?'普通格挡':a<q.open?'两刃相扣':q.valid&&a>=q.contact?(a<q.contact+3?(q.connects?'切入':'挥空'):'回势'):q.valid&&a>=q.start?'出刃':q.valid&&a>=q.elapsed&&q.dir?'绕侧':a<q.open+1.4?'刀已弹开':'收势';
 if(q.extraction&&grade==='normal'&&method==='pull'&&a>=q.contact){
    const u=a-q.contact-q.extraction.release;
    $('status').textContent=u<0?'刺入　/　一次命中':u<1.26?'拔剑　/　牵丝':u<4?'断开　/　甩落':'收势'
 }
 if(reviewEnabled()&&camId===6){
   const v=a-q.contact;
   $('point').textContent+=(q.response==='follow'?'　/　新动作':'　/　原动作');
   if(v>=0)$('status').textContent=q.response==='follow'?(v<1.4?'刺入　·　收胸':v<2.53?'脚跟后滑':v<5.2?'肩随剑走':v<9.32?'收势':'站稳'):(v<3.6?'向后仰身':'复位');
 }
 let tag='';
 if(trial){
   if(a<0)tag=trial.auto?'准备接反击':trial.armed?'已经起架':'按 F 接刀';
   else if(!q.blue)tag='普通格挡';
   else if(trial.used)tag=txtKind[q.kind]+(a>q.contact?'　·　已接上':'');
   else if(a<q.open)tag=trial.early?'过早　·　松开再按':'等刀弹开';
   else if(a<FLANK)tag='点按反击　·　可左右绕侧';
   else if(a<BUFFER)tag='可正面反击';
   else tag='已收势';
   if(tick>=q.end)tag=trial.used?'完成　·　'+txtKind[q.kind]:trial.early?'早按未缓存　·　未追击':q.blue?'收剑　·　未追击':'普通格挡';
 }
 const gated=q.blue&&a>=q.open&&a<BUFFER&&(!q.valid||a<q.down);
 if(!trial&&q.blue&&a>=0){
   if(q.kind==='early')tag=a<q.open?'按早了　·　未缓存':'没有第二次输入　·　收势';
   else if(q.kind==='rest')tag='只振刀　·　不追击';
   else if(a<q.open)tag='第一拍　·　接刀';
   else if(gated)tag='第二拍　·　弹开';
   else if(q.valid&&a>=q.down&&a<q.down+1.8)tag='点按　·　'+txtKind[q.kind]
 }
 $('badge').classList.toggle('open',gated&&q.kind!=='early'&&(!trial||!trial.used));
 $('badge').classList.toggle('miss',q.kind==='early'||!!trial?.early&&a<q.open);
 $('badge').textContent=tag;
 $('progress').style.width=$('pin').style.left=(tick/q.end*100)+'%';$('seek').value=tick;
 $('clock').textContent=(tick/20).toFixed(3)+' / '+(q.end/20).toFixed(2)+' s';
}
function stopPlay(){
 tick=readNow();playing=false;epoch++;cancelAnimationFrame(frame);halt();syncMode()
}
function runFrame(){
 if(!playing)return;tick=readNow();hud();
 if(tick>=order.end){playing=false;syncMode();return}
 frame=requestAnimationFrame(runFrame)
}
function playNotes(pairs){for(const [name,sec] of pairs)nodePlay(name,sec)}
async function begin(reset=false){
 stopPlay();const tag=++epoch;
 if(reset||tick>=order.end||!started)tick=0;
 started=true;
 if(!readyMix||sound?.state!=='running'||!announce){
  try{const loading=loadMix();await sound.resume();await loading;announce=true}
  catch(e){announce=false;notice('声音未初始化，可以直接看动作或打开有声样片。')}
 }
 if(tag!==epoch)return;
 clock0=timeNow()+.085;tick0=tick;playing=true;const notes=scoreClips(order);
 playNotes(notes.prep);playNotes(notes.follow);syncMode();runFrame()
}
function adapt(k){if((camId===5||camId===6)&&['left','right','wall','miss'].includes(k))camId=0}
function demo(name){
 adapt(name);
 stopPlay();trial=null;kind=name;order=fixedOrder(kind,heavy,undefined,response);tick=0;notice(instruct);begin(true)
}
function practice(auto=false){
 response='follow';if(camId===5||camId===6)camId=0;
 stopPlay();trial={auto,armed:auto,used:false,attempted:false};
 order=makeOrder(auto?'rest':'block',heavy,100,'manual');tick=0;
 notice(auto?'系统演示一次振刀。等剑尖弹开再按 J 或点画面，见到第一下火花别急着按。':'看对方剑锋接近时按 F。每轮只有一次起架机会，没按准就保持普通格挡。');
 begin(true)
}
function guardTap(){
 if(!trial||trial.auto||!playing)return;
 const t=readNow();if(t>=CONTACT||trial.attempted)return;
 trial.attempted=true;
 const age=CONTACT-Math.floor(t);
 if(age>=BOXEARLY){notice('起架早了。这一刀按普通格挡处理，点「振刀接反击」可以再练。');return}
 trial.armed=true;
 actors=actors.filter(e=>{if(!e.key.startsWith('catch'))return true;e.node.stop();e.node.disconnect();return false});
 order=makeOrder('rest',heavy,100,'manual');syncMode();
 playNotes(scoreClips(order).prep.filter(([k])=>!k.startsWith('attack')));
 notice('剑已架起，刀弹开后按 J 或点画面反击。左右键位是 A 和 D。')
}
function attempt(side){
 if(!trial||!playing||trial.used)return;
 const age=readNow()-CONTACT;
 if(!trial.armed||age>=BUFFER)return;
 trial.lastDown=age;
 trial.displayed=tick-CONTACT;
 if(age<order.open||tick<CONTACT+order.open){
   trial.early=true;
   notice('早按不排队。等刀刃分开，松开后重新点一下攻击。振刀收益仍然保留。');
   return
 }
 const take=age<FLANK?side:0;
 order=makeOrder(take===1?'left':take===-1?'right':'front',heavy,age,'manual');
 if(!order.valid)return;
 adapt(order.kind);trial.used=true;
 playNotes(scoreClips(order).follow);syncMode();
 notice('接触后 '+Math.round(50*age)+' 毫秒出指令。'+(side&&!take?'已过绕侧窗口，接正面反击。':txtKind[order.kind]+'，本次只结算一个动作。'))
}
function pickSide(){return Number(heldKeys.has('KeyA'))-Number(heldKeys.has('KeyD'))}
function startOver(){if(trial)practice(trial.auto);else demo(kind)}
function toggle(){
 if(playing){stopPlay();hud();return}
 if(tick>=order.end)startOver();else begin()
}
function position(x){
 stopPlay();started=true;
 tick=clamp(x,0,order.end);
 if(trial){trial=null;kind=order.kind;notice('正在逐帧回看刚才的练习。点练习按钮可重新开始。')}
 syncMode();hud()
}
for(const b of document.querySelectorAll('[data-v]'))b.onclick=()=>{camId=+b.dataset.v;syncMode();hud()};
for(const b of document.querySelectorAll('[data-h]'))b.onclick=()=>{heavy=!!+b.dataset.h;demo(kind)};
for(const b of document.querySelectorAll('[data-m]'))b.onclick=()=>demo(b.dataset.m);
$('play').onclick=toggle;$('restart').onclick=startOver;
$('easy').onclick=()=>practice(true);$('live').onclick=()=>practice(false);
function quick(el,fn){
 el.onpointerdown=e=>{if(e.button===0){e.preventDefault();fn()}};
 el.onclick=e=>{if(e.detail===0)fn()}
}
quick($('guard'),guardTap);quick($('aL'),()=>attempt(1));quick($('aF'),()=>attempt(0));quick($('aR'),()=>attempt(-1));
quick(canvasEl,()=>{if(trial)attempt(pickSide());else toggle()});
$('fx').onclick=()=>{burn=!burn;syncMode();hud()};
$('mute').onclick=()=>{silent=!silent;if(master)master.gain.setTargetAtTime(silent?0:.93,sound.currentTime,.006);syncMode()};
$('seek').oninput=e=>position(+e.target.value);
$('ticks').onclick=e=>{const v=e.target.dataset.pos;if(v!==undefined)position(+v)};
$('speed').onchange=e=>{const nav=playing,next=+e.target.value;stopPlay();speed=next;syncMode();if(nav)begin();else hud()};
$('back').onclick=()=>position(readNow()-1/3);$('next').onclick=()=>position(readNow()+1/3);
for(const b of document.querySelectorAll('[data-g]'))b.onclick=()=>{
 grade=b.dataset.g;syncMode();hud()
};
$('blood').onchange=e=>{blood=e.target.value;syncMode();hud()};
for(let [n,m] of [['single','arc'],['dual','pull']])$(n).onclick=()=>{method=m;syncMode();hud()};
for(let [n,v] of [['pinIn',null],['pinOut',1.01],['snap',2.11]])$(n).onclick=()=>{
 if(!order.extraction)return;
 position(CONTACT+order.contact+(v===null?1.41:order.extraction.release+v))
};
$('jump').onclick=()=>{if(order.connects)position(CONTACT+order.contact+1.44)};
function swapReaction(r){
 if(!reviewEnabled())return;
 stopPlay();const prev=order;response=r;
 order=prev.pattern==='manual'?makeOrder('front',heavy,prev.down,'manual',response):fixedOrder(kind,heavy,undefined,response);
 tick=clamp(tick,0,order.end);started=true;
 syncMode();hud()
}
$('older').onclick=()=>swapReaction('old');$('newer').onclick=()=>swapReaction('follow');
for(const [n,a] of [['sink',1.1],['slip',2.36],['lead',null],['settled',9.9]])$(n).onclick=()=>{
 if(!reviewEnabled())return;
 const next=order.pattern==='manual'?makeOrder('front',heavy,order.down,'manual','follow'):fixedOrder(kind,heavy,undefined,'follow');
 const offset=a===null?next.extraction.release+1.86:a;
 camId=6;position(CONTACT+order.contact+offset)
};
let heldAttack=false;
window.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey)return;
 const c=e.code;if(c==='KeyA'||c==='KeyD')heldKeys.add(c);
 if(!['Space','ArrowLeft','ArrowRight','KeyF','KeyJ'].includes(c))return;
 if(e.target.tagName==='SELECT'&&!['KeyF','KeyJ'].includes(c))return;
 e.preventDefault();if(e.repeat)return;
 if(c==='KeyJ'){if(heldAttack)return;heldAttack=true}
 if(c==='Space')toggle();else if(c==='KeyF')guardTap();else if(c==='KeyJ')attempt(pickSide());else position(readNow()+(c==='ArrowLeft'?-1:1)/3)
});
window.addEventListener('keyup',e=>{heldKeys.delete(e.code);if(e.code==='KeyJ')heldAttack=false});
window.addEventListener('blur',()=>{heldKeys.clear();heldAttack=false});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing){stopPlay();hud()}});
window.bladeReady.then(()=>{notice(instruct);syncMode();hud();window.ready214=true});