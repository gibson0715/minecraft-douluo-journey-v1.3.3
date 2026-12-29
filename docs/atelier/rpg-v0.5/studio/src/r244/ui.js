const presets=[
 ['十万年 · 斩击',{result:'break',finish:'cut',final:'crit'},7],
 ['十万年 · 雷击',{result:'crit',finish:'shock',final:'normal'},7],
 ['十万年 · 锤击',{result:'normal',stage:'front',finish:'hammer',final:'break'},7],
 ['百年 · 黄环',{result:'break',finish:'cut',age:'100'},7],
 ['万年 · 黑环',{result:'break',finish:'cut',age:'10000'},7],
 ['百万年 · 金环',{result:'break',finish:'cut',age:'1000000'},7],
 ['无掉落对照',{result:'break',finish:'cut',dropRing:false},9],
 ['挥空对照',{result:'break',finish:'cut',avoid:'three'},9]
];
const choices={
 age:['魂环年份',{25:'25 年',100:'100 年',999:'999 年',8500:'8,500 年',10000:'10,000 年',90000:'90,000 年',100000:'100,000 年',399900:'399,900 年',1000000:'1,000,000 年'}],
 grade:['材质校对',{auto:'按实际年份',1:'只改为白色',2:'只改为黄色',3:'只改为紫色',4:'只改为黑色',5:'只改为红色',6:'只改为金色'}],
 final:['本次结果',{normal:'普通',crit:'暴击',break:'本次破韧',both:'兼有两者'}],
 strength:['血迹强度',{full:'强烈',mid:'适中',off:'关闭'}]
};
let S=scene(),T=0,camera=7,raf=0,playing=false,drawView,preset=0;
function button(parent,label,fn){const el=document.createElement('button');el.textContent=label;el.onclick=fn;$(parent).appendChild(el);return el}
function selected(group,id){for(let el of $(group).children)el.setAttribute('aria-pressed',String(+el.dataset.id===id))}
function stop(){playing=false;cancelAnimationFrame(raf);$('play').textContent='播放'}
function finalTick(q){const x=ringTimes(q);return x.valid?Math.min(END,x.full+9):q.v.fatal?q.v.burst+31:39}
function play(){
 if(playing){stop();return}if(T>=finalTick(S)-.001)T=0;
 if(S.c.finish==='hammer'&&T<18)T=18;
 const st=T,clock=performance.now(),rate=Number($('speed').value)*.02;
 playing=true;$('play').textContent='暂停';
 function go(tm){if(!playing)return;const end=finalTick(S);T=clamp(st+rate*(tm-clock),st,end);paint();if(T>=end){stop();return}raf=requestAnimationFrame(go)}
 raf=requestAnimationFrame(go)
}
function seek(t){stop();T=clamp(t,0,finalTick(S));paint()}
function setCamera(c){camera=c;selected('cams',c);paint()}
function events(q){
 let ev=[[q.hit3?'末击':'挥空',q.third]];
 if(q.v.fatal)ev.push(['消散',q.v.burst+10.4]);
 const x=ringTimes(q);
 if(x.valid)ev.push(['余灰回落',x.wash+3.7],['内圈',x.settle+10.66],['交织',x.settle+15.8],['合拢',x.joined-.749],['升起',x.joined+x.travel*.5],['悬停',x.full+1]);
 return ev
}
function sync(){
 $('marks').replaceChildren();$('events').replaceChildren();
 for(const [label,t]of events(S)){
   const el=document.createElement('div');el.className='event';el.dataset.time=t;
   el.innerHTML='<span>'+label+'</span><em>'+(t/20).toFixed(2)+' s</em>';$('events').appendChild(el);
   button('marks',label,()=>seek(t))
 }
 $('blood').checked=S.c.split;$('dropRing').checked=S.c.dropRing;
 for(const k in choices)$(k).value=S.c[k];
 $('time').max=finalTick(S);selected('presets',preset);selected('cams',camera)
}
function paint(){
 if(!drawView)return;
 drawView(T,S,camera);$('time').value=T;
 const [name,desc]=ringLabel(T,S);$('action').textContent=name;$('desc').textContent=desc;
 $('stageClock').textContent=(T/20).toFixed(2)+' s　/　'+(finalTick(S)/20).toFixed(2)+' s';
 for(const el of $('events').children)el.classList.toggle('done',T>=+el.dataset.time);
 const r=ringRead;
 $('damage').textContent=r.valid?r.year.toLocaleString('zh-CN')+' 年　 · 　'+(r.travel/20).toFixed(2)+' 秒':'本轮无环';
 $('note').textContent=!r.valid?'无环状态不会启动织纹或上升。':S.c.grade!=='auto'?'仅换材质，年份未变，上升耗时应当相同。':'时间仅指外沿闭合后的上升段。切换年份可比较同色不同年的升起速度。'
}
function selectPreset(i,start=true){
 stop();preset=i;const [,opts,cam]=presets[i];S=scene({field:'solo',...opts,split:$('blood').checked,strength:S.c.strength});
 camera=cam;T=start?(S.c.finish==='hammer'?18:11.25):i===7?22:i===6?31:ringTimes(S).joined+4;sync();paint();if(start)play()
}
function update(opts){
 stop();S=scene({...S.c,...opts});T=Math.min(T,finalTick(S));sync();paint()
}
function setup(){
 drawView=make($('arena'));
 presets.forEach(([label],i)=>{button('presets',label,()=>selectPreset(i)).dataset.id=i});
 for(const [i,v]of [[7,'随环近景'],[8,'固定俯视'],[9,'固定侧视'],[4,'全身'],[6,'迎击']])button('cams',v,()=>setCamera(i)).dataset.id=i;
 for(const [key,[name,dict]] of Object.entries(choices)){
  const label=document.createElement('label');label.className='line';label.textContent=name;
  const sel=document.createElement('select');sel.id=key;label.htmlFor=key;
  Object.entries(dict).forEach(([v,n])=>sel.add(new Option(n,v)));sel.onchange=()=>{preset=-1;update({[key]:sel.value})};
  label.appendChild(sel);$('opts').appendChild(label)
 }
 $('play').onclick=play;$('restart').onclick=()=>{stop();T=0;play()};$('time').oninput=e=>seek(+e.target.value);
 $('prior').onclick=()=>seek(T-.25);$('next').onclick=()=>seek(T+.25);
 $('speed').onchange=()=>{if(playing){stop();play()}};
 $('blood').onchange=e=>update({split:e.target.checked});$('dropRing').onchange=e=>{preset=-1;update({dropRing:e.target.checked})};
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 document.addEventListener('keydown',e=>{if(['BUTTON','INPUT','SELECT'].includes(e.target.tagName))return;if(e.code==='Space'){e.preventDefault();play()}if(['ArrowLeft','ArrowRight'].includes(e.code)){e.preventDefault();seek(T+(e.code==='ArrowLeft'?-.25:.25))}});
 selectPreset(0,false);window.ready214=true
}
try{setup()}catch(e){$('error').textContent='WebGL 2 载入失败　'+e.message;$('error').hidden=false;throw e}