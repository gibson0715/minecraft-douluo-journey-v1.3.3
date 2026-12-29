let drawView,frame=0,active=0,stamp=0,clock=0,rate=1,lens=0,pan=0,drag=null,night=false;
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
let playing=!reduce.matches,looping=!reduce.matches;
const tags=['both','onlyA','onlyB'],arena=$('arena'),small=matchMedia('(max-width:660px)');
let resolution=768,film=false;
function flag(id,yes){const b=$(id);if(b.getAttribute('aria-pressed')!==String(yes))b.setAttribute('aria-pressed',yes)}
function setText(id,value){if($(id).textContent!==value)$(id).textContent=value}
function renderPair(t,mode=0,angle=0,delta=0,tone=5,low=false,width=768,stack=false){
 const w=width,h=w*3/4;
 const slots=mode?[mode]:[1,2];
 const wide=stack?w:w*slots.length,high=stack?h*slots.length:h;
 if(arena.width!==wide)arena.width=wide;
 if(arena.height!==high)arena.height=high;
 const list=[];
 for(let i=0;i<slots.length;i++){
    const q=newState();
    Object.assign(q,{version:slots[i],clock:t,port:[stack?0:w*i,stack?h*(slots.length-1-i):0,w,h],
        arm:wave(21,73,t),inspect:.74*wave(58,98,t),lens:angle,pan:delta,night:!!low});
    const shot=drawView(q,0,tone,0);
    if(shot.error)throw Error('WebGL '+shot.error);
    list.push(shot);
 }
 return list
}
function syncFrame(){
 const rows=renderPair(clock,active,lens,pan,Number($('tone').value),night,resolution,small.matches);
 window.shots=rows;
 if(active!==2)setText('phaseA',rows[0].phase);
 if(active!==1)setText('phaseB',rows.at(-1).phase);
 $('seek').value=String(Math.round(clock*2));
 setText('clock',(clock/20).toFixed(2)+' / 5.60 秒');
 setText('play',playing?'暂停':'播放');
 flag('repeat',looping);flag('dark',night);
}
function paint(){
 $('deck').dataset.view=String(active);
 tags.forEach((id,i)=>flag(id,active===i));
 const wide=active===0&&!small.matches;
 const base=wide?$('deck').clientWidth/2:$('deck').clientWidth;
 resolution=Math.max(400,Math.min(active?1152:920,Math.ceil(base*Math.min(1.45,devicePixelRatio)/8)*8));
 syncFrame()
}
function setTime(v){playing=false;clock=cap(v,0,112);stamp=0;syncFrame()}
function start(v){
 if(v&&clock>=112)clock=0;playing=v;stamp=0;syncFrame();
 cancelAnimationFrame(frame);if(v)frame=requestAnimationFrame(update)
}
function update(ts){
 if(!playing||document.hidden)return;
 let dt=stamp?ts-stamp:0;
 if(!stamp||dt>=22){
    stamp=ts;clock+=Math.min(80,Math.max(0,dt))*.02*rate;
    if(clock>112) {if(looping)clock%=112;else{clock=112;playing=false}}
    syncFrame()
 }
 if(playing)frame=requestAnimationFrame(update)
}
function fail(ex){$('problem').hidden=false;playing=false;throw ex}
try{
 drawView=make(arena);
 for(const a of DATA.palette.slice(1))$('tone').add(new Option(a.label,''+a.id));
 $('tone').value='5';
 tags.forEach((id,i)=>$(id).onclick=()=>{active=i;paint()});
 $('play').onclick=()=>start(!playing);
 $('restart').onclick=()=>{clock=0;start(true)};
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
 if(location.hash==='#A')active=1;
 if(location.hash==='#B')active=2;
 paint();window.ready214=true;if(playing)frame=requestAnimationFrame(update);
}catch(ex){fail(ex)}
