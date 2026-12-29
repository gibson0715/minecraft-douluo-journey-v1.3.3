
let drawView,frame=0,active=2,stamp=0,clock=93,rate=1,lens=0,pan=0,drag=null,night=false;
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
let lo=93;
let playing=!reduce.matches,looping=!reduce.matches;
const tags=['old','lite','rich'],arena=$('arena');
let resolution=1280;
function flag(id,yes){const b=$(id);if(b.getAttribute('aria-pressed')!==String(yes))b.setAttribute('aria-pressed',yes)}
function setText(id,value){if($(id).textContent!==value)$(id).textContent=value}
function renderAt(t,level=2,angle=0,delta=0,tone=5,low=false,width=1280){
 const w=width,h=w*9/16;
 if(arena.width!==w)arena.width=w;
 if(arena.height!==h)arena.height=h;
 const s=newState();
 Object.assign(s,{clock:t,arm:wave(21,73,t)*(1-wave(110,148,t)),inspect:.74*wave(58,98,t)*(1-wave(107,143,t)),
      port:[0,0,w,h],version:2,level:2,drop:level,lens:angle,pan:delta,night:!!low});
 const r=drawView(s,0,tone,0);
 if(r.error)throw Error('WebGL '+r.error);
 return r
}
const steps=['凝镯升环','凌空蓄势','环压落下','八方落印','七环回响','同高归位'];
function stage(t){return t<124?0:t<141?1:t<154?2:t<157?3:t<179?4:5}
function sceneName(t){return t<23?'背环分光':t<49?'四周入体':t<85?'星芒归腕':active===0?(t<105?'凝镯':t<127?'展开':t<154?'旧版落环':'旧版归位'):steps[stage(t)]}
function syncFrame(){
 const tone=Number($('tone').value);
 window.shot=renderAt(clock,active,lens,pan,tone,night,resolution);
 const idx=stage(clock);
 setText('phase',sceneName(clock));
 $('seek').value=String(Math.round(clock*2));
 $('seek').style.setProperty('--pct',(clock/206*100).toFixed(3)+'%');
 setText('clock',(clock/20).toFixed(2)+' / 10.30 秒');
 setText('play',playing?'暂停':'播放');
 flag('repeat',looping);flag('dark',night);
 tags.forEach((id,i)=>flag(id,active===i));
 Array.from($('jumps').children).forEach((el,i)=>{
   const v=String(clock>=85&&idx===i);if(el.getAttribute('aria-current')!==v)el.setAttribute('aria-current',v)
 })
}
function paint(){
 resolution=Math.max(480,Math.min(active===1?864:1344,Math.ceil(arena.clientWidth*Math.max(1.12,Math.min(1.6,devicePixelRatio))/16)*16));
 syncFrame()
}
function setTime(v){cancelAnimationFrame(frame);playing=false;clock=cap(v,0,206);stamp=0;syncFrame()}
function start(v){
 if(v&&clock>=206)clock=lo;playing=v;stamp=0;syncFrame();
 cancelAnimationFrame(frame);if(v)frame=requestAnimationFrame(update)
}
function update(ts){
 if(!playing||document.hidden)return;
 let dt=stamp?ts-stamp:0;
 if(!stamp||dt>=21){
    stamp=ts;clock+=Math.min(90,Math.max(0,dt))*.02*rate;
    if(clock>206) {if(looping)clock=lo+(clock-206)%(206-lo);else{clock=206;playing=false}}
    syncFrame()
 }
 if(playing)frame=requestAnimationFrame(update)
}
try{
 drawView=make(arena);
 for(const a of DATA.palette.slice(1))$('tone').add(new Option(a.label,''+a.id));
 $('tone').value='5';
 tags.forEach((id,i)=>$(id).onclick=()=>{active=i;paint()});
 $('play').onclick=()=>start(!playing);
 $('restart').onclick=()=>{lo=0;clock=0;start(true)};
 $('replay').onclick=()=>{lo=93;clock=93;start(true)};
 $('prev').onclick=()=>setTime((Math.ceil(clock*2)-1)/2);
 $('next').onclick=()=>setTime((Math.floor(clock*2)+1)/2);
 $('repeat').onclick=()=>{looping=!looping;flag('repeat',looping)};
 $('speed').onchange=()=>{rate=Number($('speed').value);stamp=0};
 $('seek').oninput=()=>setTime($('seek').valueAsNumber/2);
 $('dark').onclick=()=>{night=!night;syncFrame()};
 $('tone').onchange=syncFrame;
 $('lens').onchange=()=>{lens=Number($('lens').value);pan=0;syncFrame()};
 $('align').onclick=()=>{pan=0;syncFrame()};
 for(const b of $('jumps').children)b.onclick=()=>setTime(Number(b.dataset.t));
 arena.onpointerdown=e=>{drag={x:e.clientX,a:pan};arena.setPointerCapture(e.pointerId)};
 arena.onpointermove=e=>{if(drag){pan=drag.a-(e.clientX-drag.x)*5.8/arena.clientWidth;syncFrame()}};
 arena.onlostpointercapture=()=>{drag=null};
 document.addEventListener('keydown',e=>{
   if(e.target.matches('input,select,textarea')||e.altKey||e.ctrlKey||e.metaKey||e.isComposing)return;
   if(e.code==='Space'){if(e.target.matches('button')&&e.target.matches(':focus-visible'))return;
     e.preventDefault();if(!e.repeat)start(!playing)}
   if(e.code==='ArrowLeft'||e.code==='ArrowRight'){e.preventDefault();$(e.code==='ArrowLeft'?'prev':'next').click()}
 });
 document.addEventListener('visibilitychange',()=>{stamp=0;cancelAnimationFrame(frame);if(!document.hidden&&playing)frame=requestAnimationFrame(update)});
 window.addEventListener('resize',()=>{stamp=0;paint()});
 if(location.hash==='#wrist'){playing=false;clock=73}
 if(location.hash==='#body'){playing=false;clock=36}
 if(location.hash==='#seal'){playing=false;clock=160}
 if(location.hash==='#full'){clock=lo=0}
 if(reduce.matches&&!location.hash)clock=159;
 paint();window.ready214=true;if(playing)frame=requestAnimationFrame(update);
}catch(ex){$('problem').hidden=false;playing=false;throw ex}
