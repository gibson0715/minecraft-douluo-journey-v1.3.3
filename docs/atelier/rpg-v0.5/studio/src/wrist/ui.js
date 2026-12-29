let drawView,cam=1,T=54,orbit=0,drag=null,playing=false,cycle=false,last=0,raf=0,id=1,end=137;
const marks=[
 ['魂环入腕',0,0,44],['抬手翻腕',1,28,77],['第一人称',2,26,110],['平刺检验',0,67,105],['展回身后',4,103,137]
];
const labels=['第三人称','护腕近景','第一人称','俯视','身后'];
function step(t){return t<5?['身后跟随','仍是原来的魂环。']:t<28?['向腕收束','从身后绕向非持剑手，靠近时顺着前臂转正。']:t<40?['环纹贴合','外环收小，纹路沿护腕合拢。']:t<75?['翻腕','环纹随前臂一起转动，内侧保持中空。']:t<105?['平刺','前臂跟着出招收放。镜头与准星保持稳定。']:t<109?['收势','回到持剑姿势。']:t<133?['舒展离腕','纹路顺着原来的旋向展开，回到身后。']:['恢复跟随','只换一种佩戴方式，仍是同一枚魂环。']}
function down(){playing=cycle=false;cancelAnimationFrame(raf);$('play').textContent='播放';$('all').textContent='轮播视角'}
function press(box,n){[...$(box).children].forEach((k,j)=>k.setAttribute('aria-pressed',String(n===j)))}
function paint(){
 let X=drawView(T,cam,Number($('tone').value),orbit);
 window.lastWrist=X;
 $('time').value=T;$('stamp').textContent=(T/20).toFixed(2)+' / 6.85 s';
 const info=step(T);$('stage').textContent=info[0];$('message').textContent=info[1];
 $('reticle').hidden=cam!==2;
 $('chapter').textContent='魂环手环   /   '+labels[cam];$('projection').textContent=cam===2?'固定准星 · 第一人称手部模型':'固定机位 · 拖动可转动';
 $('form').textContent=X.k>=.998?'护腕':X.up<=.001?'整环':'收展中';
 $('prev').disabled=T<=0;$('next').disabled=T>=137;
 press('cams',cam);press('cases',id)
}
function seek(t){down();end=137;T=cap(t,0,137);id=marks.findIndex((v,k)=>t>=v[2]&&t<v[3]&&v[1]===cam);paint()}
function setCamera(v){cam=v;orbit=0;paint()}
function btn(box,text,fn){const b=document.createElement('button');b.textContent=text;b.onclick=fn;$(box).appendChild(b);return b}
function jump(i){id=i;const r=marks[i];T=r[2];end=r[3];cam=r[1];orbit=0;paint()}
function advance(tm){
 if(!playing)return;
 const dt=cap(tm-last,0,110);last=tm;T=Math.min(end,T+dt*.02*Number($('rate').value));paint();
 if(T>=end){
   if(cycle&&id<4)jump(id+1);
   else{down();return}
 }
 raf=requestAnimationFrame(advance)
}
function play(all=false){
 if(playing){down();if(!all)return}
 if(all)jump(0);if(T>=end){if(id>=0&&end<137)jump(id);else T=0}
 cycle=all;playing=true;last=performance.now();$('play').textContent='暂停';if(cycle)$('all').textContent='正在轮播';
 raf=requestAnimationFrame(advance)
}
try{
 drawView=make($('arena'));
 labels.forEach((v,i)=>btn('cams',v,()=>setCamera(i)));
 marks.forEach(([name,view,start],j)=>{
  const b=btn('cases',name,()=>{down();jump(j);play()});
  const s=document.createElement('span'),sm=document.createElement('small');
  s.textContent='0'+(j+1);sm.textContent=(start/20).toFixed(2)+' s';b.prepend(s);b.append(sm)
 });
 for(const [label,t] of [['跟随',1],['引至手边',23],['合环',39],['转腕',54],['出剑',87],['展开',126]])btn('events',label,()=>seek(t));
 $('time').max=137;$('restart').textContent='全程重看';$('restart').onclick=()=>{seek(0);setCamera(0);play()};
 $('prev').onclick=()=>seek(T-1);$('next').onclick=()=>seek(T+1);$('all').onclick=()=>play(true);
 $('play').onclick=()=>play();$('time').oninput=e=>seek(Number(e.target.value));$('tone').onchange=paint;
 document.addEventListener('keydown',e=>{
   if(e.target.matches('input,select,button')||e.altKey||e.ctrlKey||e.metaKey)return;
   if(e.code==='Space'){e.preventDefault();play()}
   if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();seek(T+(e.key==='ArrowLeft'?-1:1))}
 });
 $('arena').onpointerdown=e=>{drag=[e.clientX,orbit];$('arena').setPointerCapture(e.pointerId);$('arena').style.cursor='grabbing'};
 $('arena').onpointermove=e=>{if(!drag||cam===2)return;orbit=drag[1]-(e.clientX-drag[0])*.008;paint()};
 $('arena').onlostpointercapture=()=>{drag=null;$('arena').style.cursor='grab'};
 document.addEventListener('visibilitychange',()=>{if(document.hidden)down()});paint();window.ready214=true
}catch(err){$('error').hidden=false;throw err}