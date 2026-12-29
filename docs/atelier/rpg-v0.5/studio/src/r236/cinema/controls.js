let paint,cut='blade',hit=true,clock=-9,camera=0,running=false,raf=0;
function display(){
 paint(clock,cut,hit,camera);
 const info=window.takeInfo,[name,detail]=outcome(clock,cut,hit);
 $('phase').textContent=clock<=-9?'准备出手':name;
 $('desc').textContent=clock<=-9?'先选剑、锤或雷，再主动打出最后一击':detail;
 $('shot').textContent=info.lens.shot+'　'+(clock>=0?'+':'')+(clock/20).toFixed(2)+' 秒';
 $('dialog').hidden=!info.dialogue;
 $('time').value=clock;$('skip').disabled=!info.controlled;
 for(const k of ['blade','maul','thunder'])$(k).setAttribute('aria-pressed',k===cut?'true':'false');
 for(const el of $('marks').children)el.disabled=!hit;
}
function stopFilm(){cancelAnimationFrame(raf);running=false;$('play').textContent='播放'}
function seekFilm(t){stopFilm();clock=clamp(t,-9,hit?beats.tail:12);display()}
function secondsFor(t){
 let lo=0,hi=7.55;
 for(let i=0;i<23;i++){const m=(lo+hi)/2;if(playClock(m)<t)lo=m;else hi=m}
 return (lo+hi)/2
}
function startFilm(){
 if(running){stopFilm();return}
 const end=hit?beats.tail:12;
 if(clock>=end-.001)clock=-9;
 const from=hit?secondsFor(clock):(clock+9)/20,rate=Number($('rate').value);
 running=true;$('play').textContent='暂停';
 let begin;
 function tick(s){
  if(!running)return;
  if(begin===undefined)begin=s;
  const tm=from+(s-begin)*rate*.001;
  clock=Math.min(end,hit?playClock(tm):tm*20-9);
  display();
  if(clock>=end){stopFilm();return}
  raf=requestAnimationFrame(tick)
 }
 raf=requestAnimationFrame(tick)
}
function reset(kind,confirmed,start){
 cut=kind;hit=confirmed;$('time').max=hit?beats.tail:12;
 seekFilm(-9);if(start)startFilm()
}
function skipFilm(){if(hit&&clock>=0&&clock<beats.talk)seekFilm(beats.talk)}
function initCinema(){
 paint=make($('arena'));
 for(const k of ['blade','maul','thunder'])$(k).onclick=()=>reset(k,true,false);
 $('miss').onclick=()=>reset(cut,false,true);
 $('start').onclick=()=>reset(cut,true,true);$('startOver').onclick=()=>reset(cut,true,false);
 $('skip').onclick=skipFilm;$('play').onclick=startFilm;$('arena').onclick=startFilm;
 $('prev').onclick=()=>seekFilm(clock-.25);$('next').onclick=()=>seekFilm(clock+.25);
 $('time').oninput=e=>seekFilm(+e.target.value);
 $('camera').onchange=e=>{camera=Number(e.target.value);display()};
 $('rate').onchange=()=>{if(running){stopFilm();startFilm()}};
 for(const [name,t]of [['命中',0],['承力',3.7],['破裂',6.47],['侧移',14],['落膝',32],['抬眼',54],['对白',89]]){
   const el=document.createElement('button');el.textContent=name;el.dataset.tick=t;el.onclick=()=>seekFilm(t);$('marks').appendChild(el)
 }
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stopFilm()});
 document.addEventListener('keydown',e=>{if(e.code==='Escape'){skipFilm();return}
   if(e.repeat||['BUTTON','INPUT','SELECT'].includes(e.target.tagName))return;
   if(e.code==='Space'){e.preventDefault();startFilm()}
 });
 reset('blade',true,false);window.ready214=true
}
try{initCinema()}catch(e){$('notice').textContent='无法载入预览。'+e.message;throw e}
