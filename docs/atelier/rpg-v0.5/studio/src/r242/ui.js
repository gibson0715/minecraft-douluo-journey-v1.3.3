
const presets=[
 ['暴击跳劈',{field:'solo'},0,18],
 ['破韧前翻',{result:'break',field:'solo'},0,18],
 ['压线侧翻',{result:'break',input:'edge',field:'solo'},4,19.75],
 ['普通两段',{result:'break',finish:'cut',field:'solo'},4,24.8],
 ['暴击切口',{result:'break',final:'crit',finish:'cut',field:'solo'},4,25.1],
 ['附雷切开',{result:'crit',final:'normal',finish:'charged',field:'solo'},4,25.25],
 ['雷爆收尾',{result:'crit',final:'normal',finish:'shock',field:'solo'},1,29.249],
 ['破韧切口',{result:'break',final:'break',finish:'cut',field:'solo'},4,25.69],
 ['双触发',{result:'break',final:'both',finish:'cut',field:'solo'},4,25.69],
 ['压落相撞',{result:'both',final:'both',finish:'cut',field:'chain'},3,24.63],
 ['剑芒 · 中一道',{result:'normal',stage:'front',final:'break',finish:'volley',field:'solo',edges:'1'},5,25.83],
 ['剑芒 · 中六道',{result:'normal',stage:'front',final:'break',finish:'volley',field:'solo',edges:'6'},5,28.26],
 ['重锤崩地',{result:'normal',field:'solo',stage:'front',finish:'hammer',final:'break'},6,30.271],
 ['单刀化灰',{result:'break',field:'solo',finish:'cut',final:'crit'},5,32.815],
 ['雷爆焦边',{result:'crit',field:'solo',finish:'shock',final:'normal'},1,37.62]
];
const choices={
 edges:['实中剑路',{1:'一道',2:'两道',3:'三道',4:'四道',5:'五道',6:'六道'}],
 part:['平刺部位',{left:'左肩',right:'右肩',belly:'腹部',chest:'胸口'}],
 result:['返撩结果',{normal:'普通命中',crit:'暴击',break:'本击破韧',both:'暴击且破韧'}],
 final:['截月结果',{normal:'普通',crit:'暴击',break:'本击破韧',both:'暴击兼破韧'}],
 finish:['致命来源',{live:'存活',hammer:'重锤',cut:'直接剑斩',volley:'同批剑芒',charged:'附雷剑斩',shock:'后续雷爆',burn:'后续灼烧',toxin:'后续毒伤',frost:'独立冰爆'}],
 strength:['血迹强度',{full:'强烈',mid:'适中',off:'关闭'}],
 input:['接第三剑',{pre:'提前预按',tap:'命中后 2 刻',edge:'命中后 5 刻',late:'命中后 6 刻',both:'预按再补按',none:'不接第三剑'}],
 stage:['地面姿势',{auto:'沿用受力姿势',side:'侧身',front:'正面站稳'}],
 avoid:['闪开时机',{no:'不闪开',two:'返撩出刃后',three:'截月出刃后'}],
 field:['邻近轻敌',{solo:'只有甲',pair:'甲撞乙，丙在旁',miss:'擦身，未碰撞',chain:'乙丙先后在路径上'}],
 };
let S=scene(),T=0,camera=0,raf=0,playing=false,drawView,preset=0;
function button(parent,label,fn){let el=document.createElement('button');el.textContent=label;el.onclick=fn;$(parent).appendChild(el);return el}
function pressGroup(id,i){Array.from($(id).children).forEach((el,j)=>el.setAttribute('aria-pressed',j===i?'true':'false'))}
function stop(){playing=false;cancelAnimationFrame(raf);$('play').textContent='播放'}
function play(){
 if(playing){stop();return} if(T>=END-.001)T=0; if(S.c.finish==='hammer'&&T<18)T=18;
 const st=T,clock=performance.now(),rate=Number($('speed').value)*.02;
 playing=true;$('play').textContent='暂停';
 function go(tm){if(!playing)return;T=clamp(st+rate*(tm-clock),st,END);paint();if(T>=END){stop();return}raf=requestAnimationFrame(go)}
 raf=requestAnimationFrame(go)
}
function seek(t){stop();T=clamp(t,0,END);paint()}
function setCamera(c){camera=c;pressGroup('cams',c);paint()}
function tick(t){return Number.isFinite(t)?Number(t.toFixed(2))+' 刻':'—'}
function events(Q){
 const list=Q.c.finish==='hammer'?[['起势',18]]:[['平刺命中',4],[Q.hit2?'返撩命中':'返撩挥空',13]];
 if(Q.lift)list.push(['挑空最高点',(NATURAL+13)/2]);
 if(Q.do3)list.push([Q.c.finish==='hammer'?(Q.hit3?'重锤':'锤空'):!Q.hit3?'截月落空':Q.quick?'加速截月':Q.side?'侧身横斩':'正面斜劈',Q.third]);
 if(Q.pair)list.push(['甲乙相撞',Q.pair.t]);
 if(Q.v.volley&&Q.hit3)list.push(['末道命中',Q.v.lethal]);
 if(Q.v.source==='shock')list.push(['绷紧',Q.v.burst-.43],['雷爆',Q.v.burst+.696],['落电',Q.v.burst+4.7]);
 else if(Q.v.fatal)list.push(['分离',Q.v.burst+2.075]);if(Q.v.fatal)list.push(['落片',Q.v.burst+5.3],['消融',Q.v.burst+9.722],['余灰',Q.v.burst+15.928]);if(Q.lift)list.push([Q.drop?'触地裂痕':'自然落地',Q.floor]);return list.sort((a,b)=>a[1]-b[1])
}
function sync(){
 $('marks').replaceChildren();$('events').replaceChildren();
 const list=events(S);
 for(let [label,t] of list){
  let el=document.createElement('div');el.className='event';el.dataset.time=t;el.innerHTML='<span>'+label+'</span><em>'+tick(t)+'</em>';$('events').appendChild(el);
  let short=label.replace('命中','').replace('自然','').replace('触地','').replace('甲乙','').replace('挑空最高点','最高点');
  button('marks',short,()=>seek(t))
 }
 $('blood').checked=S.c.split;
 for(let key in choices)$(key).value=S.c[key];
 $('edges').parentNode.style.display=S.v.volley?'flex':'none';
 $('final').parentNode.firstChild.textContent=S.v.volley?'末道结果':S.c.finish==='hammer'?'锤击结果':S.v.fatal&&!S.v.direct?'后续结果':'截月结果';
 for(const el of $('presets').children)el.setAttribute('aria-pressed',Number(el.dataset.order)===preset?'true':'false');pressGroup('cams',camera)
}
function paint(){
 if(!drawView)return;
 drawView(T,S,camera);$('time').value=T;
 const [name,desc]=S.c.finish==='hammer'&&T<18?['重锤演示','从第18刻起势，观察触地回弹']:contactPhase(T,S);
 $('action').textContent=name;$('desc').textContent=desc;
 $('stageClock').textContent=tick(T)+'　'+(T/20).toFixed(3)+' s';
 for(let el of $('events').children)el.classList.toggle('done',T>=Number(el.dataset.time));
 const F=deathClock(T,S);
 $('damage').textContent={hop:'腾身跳劈',front:'整圈前翻',side:'半圈侧翻切入',ground:'地面收势'}[S.v.take]+' · '+(F.marked?debugParts&&F.active?(ashResult.flecks>0?'消融中 · 余 '+debugParts+' 片':diag236.detail.includes('half')?(debugParts>2?'两大轮廓 ＋ '+(debugParts-2)+' 片切口':'两大轮廓'):S.v.volley?S.v.hits.length+' 道实中 · '+debugParts+' 块':'材质破裂'):'致命已确认':S.do3?'单次第三剑':'没有第三剑输入');
 $('note').textContent=T>=S.pair?.t?(S.v.fatal&&S.v.lethal<=S.pair.t?'甲已致命，乙额外承受 5%，丙不受影响。':'只撞第一对，甲乙各承受自身最大生命的 5%。'):S.c.finish==='live'?'当前为未击杀对照。更改截月结果可检查普通、暴击、破韧的强度。':S.v.volley?'只计当前目标实际承受的刃路。这里用同一批六道剑芒做分离试验。':S.v.source==='shock'?'先受斩击，独立雷爆随后致命。查看绷紧、雷爆与落电三个节点。':'血迹与身体分离可以独立设置，两者均不改变伤害。';
}
function selectPreset(i,start=true){
 stop();preset=i;const [,options,cam,t]=presets[i];S=scene({...options,split:$('blood').checked,strength:S.c.strength});camera=cam;T=start?(i<3?10.75:i===6?20:18.125):t;sync();paint();if(start)play()
}
function setup(){
 drawView=make($('arena'));
 [13,14,12,3,4,7,8,10,11,0,1,2,9,5,6].forEach(i=>{const el=button('presets',presets[i][0],()=>selectPreset(i));el.dataset.order=i});
 ['全身','受击近景','背侧','落点俯看','剑手侧面','切面特写','迎击近景'].forEach((v,i)=>button('cams',v,()=>setCamera(i)));
 for(const [key,[name,dict]] of Object.entries(choices)){
  let l=document.createElement('label');l.className='line';l.htmlFor=key;l.textContent=name;
  let sel=document.createElement('select');sel.id=key;Object.entries(dict).forEach(([v,n])=>sel.add(new Option(n,v)));
  sel.onchange=()=>{stop();preset=-1;S=scene({...S.c,[key]:sel.value});sync();paint()};
  l.appendChild(sel);$('opts').append(l)
 }
 $('play').onclick=play;$('restart').onclick=()=>{stop();T=0;play()};$('time').oninput=e=>seek(+e.target.value);
 $('prior').onclick=()=>seek(T-.25);$('next').onclick=()=>seek(T+.25);
 $('speed').onchange=()=>{if(playing){stop();play()}};
 $('blood').onchange=e=>{S.c.split=e.target.checked;paint()};
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 document.addEventListener('keydown',e=>{if(['BUTTON','INPUT','SELECT'].includes(e.target.tagName))return;if(e.code==='Space'){e.preventDefault();play()}if(['ArrowLeft','ArrowRight'].includes(e.code)){e.preventDefault();seek(T+(e.code==='ArrowLeft'?-.25:.25))}});
 selectPreset(13,false);window.ready214=true
}
try{setup()}catch(e){$('error').textContent='载入失败，请检查浏览器 WebGL 2 支持。'+e.message;$('error').hidden=false;throw e}
