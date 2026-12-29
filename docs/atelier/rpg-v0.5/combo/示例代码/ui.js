
const presets=[
 ['挑空压落',{stage:'auto'},0,21.5],['侧身横斩',{result:'normal',stage:'auto',field:'solo'},0,23],['正面斜劈',{part:'chest',result:'normal',stage:'auto',field:'solo'},0,23],
 ['晚按一刻',{input:'late',field:'solo'},0,22.5],['擦身未撞',{field:'miss'},3,22.75],['只撞第一对',{field:'chain',profile:'mixed'},3,23.5]
];
const choices={
 part:['平刺部位',{left:'左肩',right:'右肩',belly:'腹部',chest:'胸口'}],
 result:['返撩结果',{normal:'普通命中',crit:'暴击',break:'本击破韧',both:'暴击且破韧'}],
 force:['返撩方向',{auto:'顺势',left:'手动向左',right:'手动向右'}],
 input:['接第三剑',{pre:'提前预按',tap:'命中后 2 刻',edge:'命中后 5 刻',late:'命中后 6 刻',both:'预按再补按',none:'不接第三剑'}],
 stage:['地面姿势',{auto:'沿用受力姿势',side:'侧身',front:'正面站稳'}],
 avoid:['闪开时机',{no:'不闪开',two:'返撩出刃后',three:'截月出刃后'}],
 field:['邻近轻敌',{solo:'只有甲',pair:'甲撞乙，丙在旁',miss:'擦身，未碰撞',chain:'乙丙先后在路径上'}],
 profile:['伤害算例',{equal:'100 剑伤 · 等血',mixed:'500 剑伤 · 异血',swap:'100 剑伤 · 反向异血'}]};
let S=scene(),T=0,camera=0,raf=0,playing=false,drawView,preset=0;
function button(parent,label,fn){let el=document.createElement('button');el.textContent=label;el.onclick=fn;$(parent).appendChild(el);return el}
function pressGroup(id,i){Array.from($(id).children).forEach((el,j)=>el.setAttribute('aria-pressed',j===i?'true':'false'))}
function stop(){playing=false;cancelAnimationFrame(raf);$('play').textContent='播放'}
function play(){
 if(playing){stop();return} if(T>=END-.001)T=0;
 const st=T,clock=performance.now(),rate=Number($('speed').value)*.02;
 playing=true;$('play').textContent='暂停';
 function go(tm){if(!playing)return;T=clamp(st+rate*(tm-clock),st,END);paint();if(T>=END){stop();return}raf=requestAnimationFrame(go)}
 raf=requestAnimationFrame(go)
}
function seek(t){stop();T=clamp(t,0,END);paint()}
function setCamera(c){camera=c;pressGroup('cams',c);paint()}
function tick(t){return Number.isFinite(t)?Number(t.toFixed(2))+' 刻':'—'}
function events(Q){
 const list=[['平刺命中',4],[Q.hit2?'返撩命中':'返撩挥空',13]];
 if(Q.lift)list.push(['挑空最高点',(NATURAL+13)/2]);
 if(Q.do3)list.push([!Q.hit3?'截月落空':Q.quick?'加速截月':Q.side?'侧身横斩':'正面斜劈',Q.third]);
 if(Q.pair)list.push(['甲乙相撞',Q.pair.t]);
 if(Q.lift)list.push([Q.drop?'触地裂痕':'自然落地',Q.floor]);return list.sort((a,b)=>a[1]-b[1])
}
function sync(){
 $('marks').replaceChildren();$('events').replaceChildren();
 const list=events(S);
 for(let [label,t] of list){
  let el=document.createElement('div');el.className='event';el.dataset.time=t;el.innerHTML='<span>'+label+'</span><em>'+tick(t)+'</em>';$('events').appendChild(el);
  let short=label.replace('命中','').replace('自然','').replace('触地','').replace('甲乙','').replace('挑空最高点','最高点');
  button('marks',short,()=>seek(t))
 }
 $('blood').checked=S.c.blood;
 for(let key in choices)$(key).value=S.c[key];
 pressGroup('presets',preset);pressGroup('cams',camera)
}
function paint(){
 if(!drawView)return;
 drawView(T,S,camera);$('time').value=T;
 const [name,desc]=explain(T,S);
 $('action').textContent=name;$('desc').textContent=desc;
 $('stageClock').textContent=tick(T)+'　'+(T/20).toFixed(3)+' s';
 for(let el of $('events').children)el.classList.toggle('done',T>=Number(el.dataset.time));
 const h=score(T,S);
 $('damage').innerHTML=['甲','乙','丙'].map((x,j)=>'<div><small>'+x+'　'+(j>0&&!S.crowd.length?'—':S.numbers[j+1]+' 血')+'</small><b>'+(j>0&&!S.crowd.length?'—':h[j])+'</b></div>').join('');
 $('note').textContent=!S.do3?'没有接第三剑。':!S.hit3?'第三剑挥空，不产生撞击。':T<S.third?'截月本体按 '+S.numbers[0]+' 点演示。列表不含前两剑。':S.pair&&T>=S.pair.t?'甲加 '+S.numbers[1]*.05+'，乙加 '+S.numbers[2]*.05+'。只算第一对，各按自身最大生命的 5%。':S.drop&&T<S.floor?'剑刃已命中，尚未发生身体接触。':'只有截月本体命中。';
}
function selectPreset(i,start=true){
 stop();preset=i;const [,options,cam,t]=presets[i];S=scene({...options,blood:$('blood').checked});camera=cam;T=start?0:t;sync();paint();if(start)play()
}
function setup(){
 drawView=make($('arena'));
 presets.forEach(([n],i)=>button('presets',n,()=>selectPreset(i)));
 ['全身','受击近景','背侧','落点俯看','剑手侧面'].forEach((v,i)=>button('cams',v,()=>setCamera(i)));
 for(const [key,[name,dict]] of Object.entries(choices)){
  let l=document.createElement('label');l.className='line';l.htmlFor=key;l.textContent=name;
  let sel=document.createElement('select');sel.id=key;Object.entries(dict).forEach(([v,n])=>sel.add(new Option(n,v)));
  sel.onchange=()=>{stop();preset=-1;S=scene({...S.c,[key]:sel.value});sync();paint()};
  l.appendChild(sel);$('opts').append(l)
 }
 $('play').onclick=play;$('restart').onclick=()=>{stop();T=0;play()};$('time').oninput=e=>seek(+e.target.value);
 $('prior').onclick=()=>seek(T-.25);$('next').onclick=()=>seek(T+.25);
 $('speed').onchange=()=>{if(playing){stop();play()}};
 $('blood').onchange=e=>{S.c.blood=e.target.checked;paint()};
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 document.addEventListener('keydown',e=>{if(['INPUT','SELECT'].includes(e.target.tagName))return;if(e.code==='Space'){e.preventDefault();play()}if(['ArrowLeft','ArrowRight'].includes(e.code)){e.preventDefault();seek(T+(e.code==='ArrowLeft'?-.25:.25))}});
 selectPreset(0,false);seek(0);window.ready214=true
}
try{setup()}catch(e){$('error').textContent='载入失败，请检查浏览器 WebGL 2 支持。'+e.message;$('error').hidden=false;throw e}
