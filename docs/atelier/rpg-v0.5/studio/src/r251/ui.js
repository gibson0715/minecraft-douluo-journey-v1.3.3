let classic=false,previewOld=false;
let drawView,Q,T=0,cam=0,orbit=0,drag=null,playing=false,cycle=false,last=0,raf=0;
function down(){playing=cycle=false;cancelAnimationFrame(raf);$('play').textContent='播放';$('all').textContent='连播五段'}
function press(box,n){[...$(box).children].forEach((k,j)=>k.setAttribute('aria-pressed',String(n===j)))}
function paint(){
 press('versions',classic||previewOld?1:0);
 const a=drawView(Q,T,cam,$('trace').checked,orbit,classic||previewOld);
 window.trailRead=a;
 $('time').value=T;
 $('stamp').textContent=(T/20).toFixed(2)+' / '+(Q.end/20).toFixed(2)+' s';
 $('stage').textContent=a.stage;$('message').textContent=a.line;
 $('projection').textContent=(classic||previewOld?'上一版　':'新版　')+(a.cut?'近墙剖开 · 通道宽一格':cam===1?'正俯视 · 墙体完整':'固定机位 · 鼠标可转动');
 $('prev').disabled=T<.001;$('next').disabled=T>=Q.end;
}
function seek(t){down();T=cap(t,0,Q.end);paint()}
function setCamera(k){cam=k;orbit=0;press('cams',k);paint()}
function btn(box,text,fn){const b=document.createElement('button');b.textContent=text;b.onclick=fn;$(box).appendChild(b);return b}
function neat(v){return Number(v.toFixed(2)).toString()+' 格'}
function jump(id,custom,auto=false,from=0,resetView=true){
 if(!auto)down();
 Q=study(id,custom,$('mirror').checked);
 if(resetView){cam=id===4?3:0;orbit=0}
 T=cap(from,0,Q.end);
 press('cams',cam);press('cases',id);
 $('chapter').textContent=Q.meta.id+'　/　'+(custom!=null&&custom!==Q.meta.route?'自定路程':Q.meta.name);
 $('time').max=Q.end;
 $('bird').textContent=neat(Q.straight);$('route').textContent=neat(Q.route.total);$('total').textContent=neat(Q.route.total);
 $('mode').textContent=Q.far?'短光回位':id===3?'侧后让位':id===4?'缩小跟随':'完整绕行';
 $('tune').hidden=id>=3;$('mirrorbox').hidden=id!==3;
 if(id<3)$('adjust').value=Math.round(Q.route.total*100);
 $('sub').textContent=id===4?'点击「低悬」会切近景。侧向机位剖开近处墙体，俯视保留两面完整的墙。':id===3?'标准后位只剩半格。左右对换可检查另一侧。':'路程从环心沿足迹量到玩家脚下。恰好 24 格仍绕路，超过才收光。';
 const list=Q.far?[['静候',3],['收拢',14],['短光',23],['重展',39,3],['身后',56,3]]:id===4?[['入洞',19,0],['低悬',45,2],['俯视',55,1],['出洞',84,3],['复原',115,3]]:id===3?[['靠近',24],['让位',46,2],['腾空位',72,3],['回正',100,3]]:[['引光',7],['弯道引光',9+(Q.end-20)*.421],['越过墙后',9+(Q.end-20)*.572],['停稳',Q.end-3,3]];
 $('events').replaceChildren();
 for(const [title,u,c] of list)btn('events',title,()=>{if(c!==undefined)setCamera(c);else if(cam>1)setCamera(0);seek(u)});
 paint()
}
function advance(tm){
 if(!playing)return;
 const dt=cap(tm-last,0,120);last=tm;T=Math.min(Q.end,T+dt*.02*Number($('rate').value));paint();
 if(T>=Q.end){
   if(cycle&&Q.id<studies.length-1)jump(Q.id+1,undefined,true);
   else{down();return}
 }
 raf=requestAnimationFrame(advance)
}
function play(all=false){
 if(playing){down();if(!all)return}
 if(all)jump(0);if(T>=Q.end)T=0;
 cycle=all;playing=true;last=performance.now();$('play').textContent='暂停';if(cycle)$('all').textContent='正在连播';
 raf=requestAnimationFrame(advance)
}
try{
 $('silk').onclick=()=>{classic=false;previewOld=false;paint()};$('old').onclick=()=>{classic=true;paint()};
 document.addEventListener('keydown',e=>{if(e.code==='KeyV'&&!e.repeat&&!e.metaKey&&!e.ctrlKey&&!e.altKey){previewOld=true;paint()}});
 document.addEventListener('keyup',e=>{if(e.code==='KeyV'){previewOld=false;paint()}});
 window.addEventListener('blur',()=>{if(previewOld){previewOld=false;paint()}});
 drawView=make($('arena'));
 ['全景','俯视','近景','侧看'].forEach((v,i)=>btn('cams',v,()=>setCamera(i)));
 studies.forEach(({id,name,seconds},j)=>{
  const b=btn('cases',name,()=>{jump(j);play()});const s=document.createElement('span'),sm=document.createElement('small');
  s.textContent='0'+(j+1);sm.textContent=['绕 20 格','临界','过远','半格','一格宽'][j];b.prepend(s);b.append(sm)
 });
 $('restart').onclick=()=>{seek(0);play()};$('prev').onclick=()=>seek(T-1);$('next').onclick=()=>seek(T+1);$('all').onclick=()=>play(true);
 $('play').onclick=()=>play();$('time').oninput=e=>seek(Number(e.target.value));
 $('adjust').oninput=e=>jump(Q.id,+e.target.value/100,false,T,false);
 $('trace').onchange=paint;$('mirror').onchange=()=>jump(Q.id,undefined,false,T,false);
 document.addEventListener('keydown',e=>{
   if(e.target.matches('input,select,button')||e.altKey||e.ctrlKey||e.metaKey)return;
   if(e.code==='Space'){e.preventDefault();play()}
   if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();seek(T+(e.key==='ArrowLeft'?-1:1))}
 });
 $('arena').onpointerdown=e=>{drag=[e.clientX,orbit];$('arena').setPointerCapture(e.pointerId);$('arena').style.cursor='grabbing'};
 $('arena').onpointermove=e=>{if(!drag)return;orbit=drag[1]-(e.clientX-drag[0])*.008;paint()};
 $('arena').onlostpointercapture=()=>{drag=null;$('arena').style.cursor='grab'};
 document.addEventListener('visibilitychange',()=>{if(document.hidden)down()});
 jump(1,undefined,false,39);window.ready214=true
}catch(err){$('error').hidden=false;throw err}