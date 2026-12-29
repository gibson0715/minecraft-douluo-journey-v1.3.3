
const state=newState(),views=['第三人称','绕腕近景','第一人称','俯视','身后','路线全景','斜上方'];
let paused=false;
let drawView,cam=0,spin=0,drag=null,binding=false,hotkey='KeyH',frame=0,prev=0,pressed=new Set(),lastPaint=0;
const codeText=code=>code.replace(/^(Key|Digit)/,'');
const textAt=(id,value)=>{const el=$(id);if(el.textContent!==value)el.textContent=value};
function mark(button,active){const b=String(active);if(button.getAttribute('aria-pressed')!==b)button.setAttribute('aria-pressed',b)}
function refresh(){
 const r=stateLabels(state),label=codeText(hotkey),have=state.wear>0||state.want;
 textAt('key',label);textAt('toggleText',r.hint);textAt('place',r.text);
 textAt('task',state.waiting?'已预约':state.arrival<1?'尚未到达':state.wear===1?'左腕悬绕':'已到身边');
 textAt('cue',r.move|| (state.route>=0&&state.arrival<1?'追赶中':'可重试'));
 textAt('note',binding?'按下新字母或数字键，Esc 取消。':r.note);
 textAt('help','点上方按钮重演战斗中追赶。按 '+label+' 预约，再按可取消。追到时若还在出剑，等整套收势再戴。');
 textAt('freeze',paused?'继续转动':'定格对照');mark($('freeze'),paused);
 textAt('bind',binding?'取消改键':'改键');mark($('bind'),binding);
 [...$('swatches').children].forEach((b,n)=>mark(b,n+1===Number($('tone').value)));mark($('wear'),state.want);$('wear').setAttribute('aria-keyshortcuts',label);
 for(const k of ['combat','narrow','ceiling','night','light','halos','sparks'])mark($(k),state[k]);
 mark($('vertical'),!state.high);mark($('overhead'),state.high);
 textAt('poseHint',state.wear===1?'已佩戴，切换只改变下次展开的位置。':state.combat||state.narrow?'先保持脚后小环，脱战且空间足够时恢复所选位置。':state.high?(state.ceiling?'头顶净空不足，临时转到背后。':'横环悬浮在头顶。'):'环面保持竖立，跟着人物转向。');
 for(let b of $('chain').children)b.classList.toggle('on',b.textContent===r.move);
 $('turn').disabled=state.turnT>=0||state.route>=0||cam===2;
 $('combo').disabled=state.strike>=0;
 $('inspect').disabled=state.strike>=0;
 textAt('chapter',views[cam]+(r.move?'　/　'+r.move:state.tour>=0?'　/　翻腕':''));
 textAt('projection',cam===2?'固定准星':cam===1&&!have?'手腕近景，跟随环位于身后':cam===4?'固定观察 · 再点身后可对齐':'横拖画面旋转');
 $('reticle').hidden=cam!==2;
 [...$('cams').children].forEach((b,n)=>mark(b,n===cam));
}
function paint(){
 window.lastWrist=drawView(state,cam,Number($('tone').value),spin);
 refresh()
}
function changeCamera(n){cam=n;spin=0;state.bearing=state.yaw;paint()}
function act(id){
 binding=false;paused=false;issue(state,id);
 if(id==='route'){cam=5;spin=0}
 paint()
}
function loop(stamp){
 if(document.hidden)return;
 if(paused){prev=lastPaint=0;frame=requestAnimationFrame(loop);return}
 const changing=state.crown!==(state.high&&!state.ceiling&&!state.combat&&!state.narrow?1:0)||state.turnT>=0||state.tour>=0||state.strike>=0||state.route>=0||state.wear!==(state.want?1:0)||state.small!==(state.combat||state.narrow?1:0)||state.arm!==(state.want?1:0)||drag;
 if(!prev)prev=stamp;
 if(stamp-lastPaint>=(changing?15:40)){
   const dt=cap(stamp-prev,0,120);prev=lastPaint=stamp;
   progress(state,dt*.02);paint()
 }
 frame=requestAnimationFrame(loop)
}
function cancelBind(){if(binding){binding=false;refresh()}}
function handleKey(e){
 if(e.isComposing||e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.repeat||pressed.has(e.code)){
    if(binding||e.code===hotkey||e.code==='Enter'&&e.target.tagName==='BUTTON')e.preventDefault();
    return;
 }
 pressed.add(e.code);
 if(binding){
    if(e.code==='Escape'){e.preventDefault();cancelBind();return}
    if(/^(Key[A-Z]|Digit[0-9])$/.test(e.code)){
      hotkey=e.code;e.preventDefault();cancelBind();return
    }
    if(e.code==='Tab'){cancelBind();return}
    e.preventDefault();return
 }
 if(e.target.matches('input,select,textarea,[contenteditable="true"]'))return;
 if(e.code===hotkey){e.preventDefault();act('toggle')}
}
try{
 drawView=make($('arena'));
 for(const a of DATA.palette.slice(1)){
  const option=new Option(a.label,String(a.id));$('tone').add(option);
  const b=document.createElement('button'),i=document.createElement('i');
  b.title=a.label;b.setAttribute('aria-label',a.label);
  i.style.background='linear-gradient(135deg,#'+a.swatch[3]+' -22%,#'+a.swatch[1]+' 49%,#'+a.swatch[0]+' 100%)';
  b.append(i);b.onclick=()=>{$('tone').value=String(a.id);paint()};
  $('swatches').append(b)
 }
 $('tone').value='5';
 views.forEach((s,i)=>{const b=document.createElement('button');b.textContent=s;b.onclick=()=>changeCamera(i);$('cams').append(b)});
 for(const [id,want] of [['vertical',false],['overhead',true]])$(id).onclick=()=>{
    if(state.high!==want)issue(state,'altitude');
    if(paused)state.crown=state.high&&!state.ceiling&&!state.combat&&!state.narrow?1:0;
    paint()
 };
 $('wear').onclick=()=>act('toggle');
 for(let name of ['inspect','combo','combat','narrow','ceiling','route','turn'])$(name).onclick=()=>act(name);
 for(let mode of ['night','light','halos','sparks'])$(mode).onclick=()=>{state[mode]=!state[mode];paint()};
 $('freeze').onclick=()=>{paused=!paused;prev=lastPaint=0;paint()};
 $('bind').onclick=()=>{binding=!binding;refresh()};
 $('tone').onchange=event=>{paint();event.target.blur()};
 document.addEventListener('pointerdown',e=>{if(!$('bind').contains(e.target))cancelBind()});
 document.addEventListener('keydown',handleKey,true);document.addEventListener('keyup',e=>pressed.delete(e.code),true);
 window.addEventListener('blur',()=>{pressed.clear();cancelBind()});
 $('arena').onpointerdown=e=>{drag=[e.clientX,spin];$('arena').setPointerCapture(e.pointerId)};
 $('arena').onpointermove=e=>{if(!drag||cam===2)return;spin=drag[1]-(e.clientX-drag[0])*.008;paint()};
 $('arena').onlostpointercapture=()=>drag=null;
 document.addEventListener('visibilitychange',()=>{cancelAnimationFrame(frame);prev=lastPaint=0;pressed.clear();if(!document.hidden)frame=requestAnimationFrame(loop)});
 // An explicit close-up review link starts with the same ring already on the wrist.
 if(location.hash==='#back'||document.body.dataset.entry==='back'){cam=4;}
 if(location.hash==='#top'||document.body.dataset.entry==='top'){state.high=true;state.crown=1;cam=6;}
 if(location.hash==='#wrist'||document.body.dataset.entry==='wrist'){
   state.want=true;progress(state,23);cam=1;
 }
 paint();window.ready214=true;frame=requestAnimationFrame(loop);
}catch(err){$('error').hidden=false;throw err}
