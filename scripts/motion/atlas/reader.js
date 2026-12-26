(function(){
"use strict";
const $=s=>document.getElementById(s)
const data=JSON.parse($("data").textContent)
const W=data.weapons, B=data.bosses
let tab="spirits", own=4, slot=1, enemy=0, move=0, detail="pose"
const fmt=(n,d=2)=>Number(Number(n).toFixed(d)).toLocaleString("zh-CN",{maximumFractionDigits:d})
const clip=(x,min=0,max=100)=>Math.max(min,Math.min(max,Number(x)||0))
const esc=s=>String(s??"").replace(/[&<>"']/g,k=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[k])
const pad=n=>String(n).padStart(2,"0")
const sec=n=>fmt(n/20)
const hex=n=>"#"+Number(n).toString(16).padStart(6,"0")
const keys={R:["红","闪避或离开","#ff8d89"],B:["蓝","可挡可闪，精准防御有额外收益","#86c8ff"],Y:["黄","格挡或闪避","#f7d186"],N:["守","护体动作","#b4c7d6"]}
const glyphs=[
 "M6 11h29l3 5-3 5H6l-3-5z M12 9v14 M29 9v14 M17 21v16h6V21 M15 36h10 M17 14h6l-3 5z",
 "M7 10l8 2 5-8 5 8 9-2-4 10-7 9-3 6-4-5-7-10z M10 17l6 2M30 17l-6 2 M21 10l-5 10h6l-3 8",
 "M3 5l12 6 5 11 5-11 12-6-6 14-7 6 3 9-7-5-7 5 3-9-7-6z M8 13l9 9M32 13l-9 9 M18 10l2-4 2 4",
 "M5 5l10 5h10L35 5l-2 13-5 12-8 5-8-5-5-12z M10 15l6 4M30 15l-6 4M16 25l4 4 4-4M20 10v9M15 13l-2-3M25 13l2-3",
 "M20 2l4 9-2 16h-4l-2-16z M9 23l11 6 11-6-2 5-9 3-9-3z M20 11v12M18 30v6h4v-6M12 6l2 13M28 6l-2 13",
 "M2 6l13 7 5 16 5-16 13-7-5 11-9 6M5 17l11 6M7 23l8 3 5 9 5-9 8-3M15 7l5-4 5 4-5 2z",
 "M20 36C16 19 1 28 6 14c2 6 10 0 14 14M20 31c-2-19 13-10 14-22 4 20-11 10-14 22M19 21Q8 12 19 3q7 7 0 18M12 33l8-3 8 3",
 "M13 7Q26 2 28 11L22 16l-7-2c-8 8 22 6 14 16-5 6-20 6-22-1s12-8 17-2M13 7l-6 7 8 1M12 11h2 M24 8l5-3",
 "M5 6l11 7h8l11-7-3 20-12 8-12-8z M9 19l7 3-5 1M31 19l-7 3 5 1M18 27h4M4 29l8-2M36 29l-8-2",
 "M20 2q-9 9 0 18 9-9 0-18M38 20q-9-9-18 0 9 9 18 0M20 38q9-9 0-18-9 9 0 18M2 20q9 9 18 0-9-9-18 0 M7 7l26 26M33 7 7 33M13 20l7-7 7 7-7 7z",
 "M20 9l6 12-6 13-6-13z M14 16L7 11V4M26 16l7-5V4M14 19 5 15 2 9M26 19l9-4 3-6M14 22 6 24 3 31M26 22l8 2 3 7M16 27l-6 6v4M24 27l6 6v4",
 "M8 5l9 7h6l9-7-2 9 5 3-7 13-8 6-8-6-7-13 5-3z M11 17l5 4-5-1M29 17l-5 4 5-1M16 29l4-4 4 4M20 4v4",
 "M20 3v6L9 14h22L20 9 M13 14v5l-7 4h28l-7-4v-5M10 23v4l-6 5h32l-6-5v-4M15 32v4h10v-4M20 15v13",
 "M20 34Q-6 18 6 10q6-4 9 5c-7-15 17-15 10 0q4-10 10-4 8 8-15 23zM20 33Q1 21 15 20l5 5 5-5q14 1-5 13M20 16v5",
 "M8 11C9 36 32 36 33 11Q28 5 24 11c0 12-7 12-7 0q-4-6-9 0M10 9 7 5l7 1M31 8l3-4-7 1M9 21l-4 8M30 22l5 6",
 "M15 21C6-7 0 4 9 23L7 29l13 7 13-7-2-6c10-23 1-29-6-2zM14 25l2 2M26 25l-2 2M19 30h2"
]
function glyph(n){return '<svg viewBox="0 0 40 40" aria-hidden="true"><path d="'+glyphs[n-1]+'" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'}
function stamp(id=0){
 let d=""
 for(let i=0;i<72;i++)d+='<path transform="rotate('+i*5+' 130 130)" d="M130 25v'+(i%6?3:11)+'"/>'
 let petals=""
 for(let i=0;i<12;i++)petals+='<path transform="rotate('+i*30+' 130 130)" d="m130 31 22 57-22-19-22 19Z M130 69V39"/>'
 let mark=id?'<path stroke-width="1.1" d="'+glyphs[id-1]+'"/>':'<path stroke-width=".8" d="M20 1l5 11 12 5-10 9 2 11-9-6-9 6 2-11L3 17l12-5zM20 7v24M8 18h24L11 30l9-18 9 18Z"/>'
 return '<div class="dome"><svg class="sigil" viewBox="0 0 260 260" fill="none" stroke="currentColor" stroke-width=".8" stroke-linejoin="round" aria-hidden="true"><g opacity=".27"><circle cx="130" cy="130" r="117"/><circle cx="130" cy="130" r="111"/><circle cx="130" cy="130" r="74"/><circle cx="130" cy="130" r="63"/>'+d+petals+'</g><g opacity=".58" stroke-width="1.4"><path d="M23 130h40M197 130h40M130 23v40M130 197v40 M61 130l6-4 6 4-6 4zM187 130l6-4 6 4-6 4z"/></g><g transform="translate(76 76) scale(2.7)" stroke-linecap="round">'+mark+'</g></svg></div>'
}
function top(kicker,title,role,body,stats=[],id=0){
 return '<div class="hero"><div class="intro"><div class="kicker">'+esc(kicker)+'</div><div class="titleline"><h1>'+esc(title)+'</h1><span>'+esc(role)+'</span></div><p>'+esc(body)+'</p>'+(stats.length?'<div class="stat">'+stats.map(x=>'<span>'+esc(x[0])+'<b>'+esc(x[1])+'</b></span>').join('')+'</div>':'')+'</div>'+stamp(id)+'</div>'
}
const heading=(t,r="")=>'<div class="boxhead"><h2>'+esc(t)+'</h2><small>'+esc(r)+'</small></div>'
const more=(hash,label)=>'<a class="rowend" href="#'+hash+'">'+esc(label)+' <svg><use href="#chevron"/></svg></a>'
const nameList=(list,get)=>list.map((a,i)=>'<option value="'+i+'">'+esc(get(a,i))+'</option>').join("")
const expand=(t,s)=>'<div><b>'+esc(t)+'</b>'+esc(s)+'</div>'
function geometry(g,short=false){
 let k=g.shape
 if(k==="线"||k==="突")return (k==="线"?"直线":"突进")+(short?g.length:" "+g.length+" 格 · 半宽 "+g.halfWidth+" 格")
 if(k==="扇")return short?"扇 "+g.radius:"扇面 "+g.angleDeg+"° · 半径 "+g.radius+" 格"
 if(k==="点"||k==="友")return (k==="点"?"定点":"友方")+(short?" "+g.reach:" "+g.reach+" 格 · 半径 "+g.radius+" 格")
 if(k==="身"||k==="群")return (k==="身"?"环身":"群体")+(short?" "+g.radius:"半径 "+g.radius+" 格")
 if(k==="链")return short?"跳 "+g.reach:"首跳 "+g.reach+" 格 · 跳跃半径 "+g.jumpRadius+" 格"
 if(k==="锁")return short?"锁 "+g.reach:"锁定单体 · "+g.reach+" 格"
 return "自身"
}
function plot(g,skill={}){
 const k=g.shape,r=g.radius||0,l=g.length||g.reach||0,arc=g.angleDeg||0,theta=arc*Math.PI/360
 const centered=["身","群","自"].includes(k)
 let span=k==="扇"?Math.max(2*r*Math.sin(Math.min(Math.PI*.5,theta)),r):centered?Math.max(6,r*2):l+r
 const scale=102/span,at=centered?66:k==="扇"?63+r*scale*.5:118
 const x=70,y=at,H=r*scale,L=l*scale,F=scale*(g.halfWidth||0)
 let shape="",line="",dots=""
 const bubble=(a,b,w)=>'<circle cx="'+a+'" cy="'+b+'" r="'+w+'"/>'
 const ray=(a,b,c,d)=>'<path d="M'+a+' '+b+'L'+c+' '+d+'" stroke-dasharray="3 3" fill="none" stroke="currentColor" opacity=".75"/>'
 const point=(a,b)=>'<circle cx="'+a+'" cy="'+b+'" r="3.3" fill="#f3ca85" stroke="#101925"/>'
 if(k==="线"||k==="突"){
  shape='<rect x="'+(x-F)+'" y="'+(y-L)+'" width="'+2*F+'" height="'+L+'"/>'
  line=ray(x,y,x,y-L)
  if(k==="突")line+='<path d="M64 '+(y-L+8)+'l6-7 6 7" fill="none" stroke="currentColor" stroke-width="2"/>'
  dots=point(x+F*.3,y-L*.65)
 }else if(k==="扇"){
  let a=Math.sin(theta)*H,b=Math.cos(theta)*H
  shape='<path d="M'+x+' '+y+'l'+(-a)+' '+(-b)+'a'+H+' '+H+' 0 '+(arc>180?1:0)+' 1 '+2*a+' 0Z"/>'
  dots=point(x+.21*a,y-H*.68)
 }else if(k==="点"||k==="友"){
  shape=bubble(x,y-L,H);line=ray(x,y,x,y-L);dots=point(x,y-L)
 }else if(k==="锁"||k==="链"){
  line=ray(x,y,x,y-L);shape=bubble(x,y-L,6);dots=point(x,y-L)
  if(k==="链"){
   let q=Math.min(38,g.jumpRadius*scale)
   shape+='<circle cx="'+x+'" cy="'+(y-L)+'" r="'+q+'" stroke-dasharray="3 4"/>'
   dots+=point(x+q*.56,y-L+q*.42);line+=ray(x,y-L,x+q*.56,y-L+q*.42)
  }
 }else{
  shape=bubble(x,y,k==="自"?13:H)
  if(k!=="自")dots=point(x-.35*H,y-.56*H)
 }
 let step=scale*Math.max(1,Math.ceil(span/10))
 let grid=""
 for(let a=-8;a<=8;a++)grid+='<path d="M'+(x+a*step)+' 4V128M6 '+(y+a*step)+'H134"/>'
 let marker='<path d="M'+x+' '+(y-6)+'l5 10-5-2-5 2Z" fill="#fff5d9" stroke="#0d1926"/>'
 return '<div class="plot"><svg viewBox="0 0 140 136" role="img" aria-label="'+esc(geometry(g))+'，浅色箭头为施法者"><g stroke="#203242" opacity=".8" stroke-width=".6">'+grid+'</g><g fill="currentColor" fill-opacity=".14" stroke="currentColor" stroke-width="1.35">'+shape+'</g>'+line+dots+marker+'</svg></div>'
}
const getStage=(w,n)=>n===6?"第七魂环 · 真身":n===9?"九环与神技解锁":"第 "+(n+1)+" 魂技"
function breakdown(s){
 let d=s.damage,a=[]
 if(d.perHit>0)a.push(d.perHit+" × "+d.hits+" 段")
 if(d.dotPerSecond)a.push(d.dotPerSecond+" × "+d.dotSeconds+" 秒")
 if(s.echo)a.push(s.echo+" 回响")
 return a.join(" ＋ ")||"无直接伤害"
}
function gate(b){return b.gate?b.gate+" 级":"按进度"}
function basicRatio(w,stage){
 let accent=[1,3,4,16].includes(w)?.24:[2,8,9,11,12].includes(w)?.11:.16
 if(stage===5)return [1,5,16].includes(w)?1.88:[2,7,10].includes(w)?1.38:[13,14,15].includes(w)?1.24:1.67
 return stage===4?1.32:stage===3?1+accent:1-accent*.5
}
function normalDetails(w){
 const values=[1,2,3,5].map(n=>fmt(w.basic.base*basicRatio(w.wid,n)))
 return '<section class="band"><div><h3>普攻 · '+esc(w.meter)+' '+w.limit+' 层</h3><div class="chain">'+w.chain.map(n=>'<b>'+esc(n)+'</b>').join('<span>›</span>')+'</div><p>'+esc(w.lesson)+'</p><p class="micro">三段与满层重击基础　'+values.join(' / ')+'<br>未满层重击 '+fmt(w.basic.base*1.32)+'　·　基础间隔 '+sec(w.basic.ticks)+' 秒</p></div><div><h3>真身显化 · '+esc(w.manifest.title)+'</h3><p>'+esc(w.manifest.scene)+'</p><p>'+esc(w.manifest.sustain)+'</p><p class="micro">'+esc(w.manifest.notes)+'</p></div></section>'+
 '<section class="band sub"><div><h3>站姿与骨骼</h3><p>'+esc(w.idlePose)+'　'+esc(w.idle)+'</p><p>'+esc(w.rig)+'。'+esc(w.prop)+'</p></div><div><h3>原著取材与包内改编</h3><p>'+esc(w.adaptation)+'</p><p>'+w.chapters.map(n=>data.chapters[n]?'<a href="'+esc(data.chapters[n].url)+'" target="_blank" rel="noreferrer" title="'+esc(data.chapters[n].name)+'">第 '+n+' 章</a>':"第 "+n+" 章").join(" ")+'</p></div></section>'
}
function skillPanel(w,s){
 let d=s.damage,t=s.ticks
 const rows=detail==="pose"?'<ol class="beats">'+s.poses.map((n,i)=>'<li><b>'+esc(n)+'</b><small>'+["起手 · 第 0 刻","命中 · 第 "+s.startupTicks+" 刻","收势参考 · 第 "+t.settle+" 刻"][i]+'</small><p>'+esc(s.body[i])+'</p></li>').join("")+'</ol>':
 detail==="fx"?'<div class="subtle">'+expand("发射点 · "+s.emitter.origin,s.emitter.trajectory)+expand("水球标准 · 四层演出",s.composition.join(" → "))+expand("粒子设计",s.fx)+expand("反馈设计",s.feedback)+expand("音效方向",s.audio)+'</div>':
 '<div class="subtle">'+expand("命中与衰减",d.hits?"首段第 "+s.startupTicks+" 刻，"+(d.hits>1?"每 "+d.intervalTicks+" 刻再判一次，":"")+"最多 "+s.targetCap+" 个目标，副目标按 "+s.secondaryPct+"% 计算。":"辅助技能的回响独立锁敌，不从治疗量推算伤害。")+
 expand("施放要求",getStage(w,slot)+"，消耗 "+s.mp+" 点魂力，冷却 "+sec(s.cdTicks)+" 秒。"+(s.echo?"回响只触发一次，组队辅助可能减半。":""))+
 expand("编辑标识",s.id+" · "+s.animKey)+expand("取材说明",s.lore)+'</div>'
 return '<article class="pane" id="panel"><div class="skilltop"><h3>'+esc(s.name)+'</h3><small>'+esc(getStage(w,slot))+'</small></div>'+
 '<div class="aim">'+plot(s.geometry,s)+'<div class="formula"><div><b>'+fmt(s.base)+'</b>基础合计</div><div class="micro">'+breakdown(s)+'</div><p>'+geometry(s.geometry)+'</p><div class="micro">前摇 '+s.startupTicks+' 刻　·　上限 '+s.targetCap+' 个目标</div></div></div>'+
 '<div class="skillcopy"><p class="rule">'+esc(s.effects)+'</p><div class="tabset" role="group" aria-label="魂技详情">'+[["pose","动作"],["fx","特效"],["hit","判定"]].map(([id,label])=>'<button data-detail="'+id+'" class="'+(detail===id?"on":"")+'" aria-pressed="'+(detail===id)+'">'+label+'</button>').join("")+'</div>'+rows+
 '<div style="margin-top:14px">'+more("lab","代入角色试算")+'</div></div></article>'
}
function skillsPage(){
 const w=W[own],s=w.skills[slot]
 return top("武魂图鉴　/　"+pad(w.wid),w.name,w.role+" · "+w.style,w.guide,[["普攻",w.basic.base],["距离",w.basic.reach+" 格"],["起手",w.wind+" 刻"],["专属资源",w.meter]],w.wid)+
 heading("魂技总览","点击招式查看动作与判定　·　20 刻 = 1 秒")+
 '<div class="matrix"><div class="dataPanel"><div class="grid subhead"><span>魂技</span><span>基础合计</span><span>范围 / 格</span><span>蓝耗</span><span>冷却 / 秒</span></div>'+
 w.skills.map((a,i)=>'<button data-skill="'+i+'" class="grid choice '+(slot===i?"selected":"")+'" aria-pressed="'+(slot===i)+'"><span class="sname"><span class="sn">'+pad(i+1)+'</span><span class="name '+(i===6?'mark':'')+'">'+esc(a.name)+'</span></span><span>'+a.base+'</span><span class="range">'+geometry(a.geometry,true)+'</span><span class="mana">'+a.mp+'</span><span class="time">'+sec(a.cdTicks)+'</span></button>').join("")+
 '<div class="idbar"><span>主目标全中含持续与回响。数值未乘角色倍率。</span><span>第 7 槽显化真身</span></div></div>'+skillPanel(w,s)+'</div>'+normalDetails(w)+
 foot("动作和特效是供调试与迭代的分镜设计。实际演出会随设备预算缩减装饰层。音效方向不代表已录制语音或独立音源。")
}
function bossPanel(b,m){
 const a=keys[m.kind],multi=m.hits>1,form=b.rite
 const tag=m.rageOnly?"仅狂暴期":b.id==="deep_sea_whale"?(move<4?"鲸身限定":"化形限定"):b.id==="tang_san"&&move===2?"锤阵限定":b.id==="tang_san"&&move===0?"囚阵限定":"常规"
 return '<article class="pane" id="panel" style="--accent:'+a[2]+'"><div class="skilltop"><h3>'+esc(m.name)+'</h3><small>'+tag+'</small></div><div class="aim">'+plot(m.geom,m)+'<div class="formula"><b>'+fmt(m.pct)+'%</b> 基准生命<div class="micro">'+(multi?m.hits+' 段 · 每段 '+fmt(m.pct/m.hits)+'%':m.hits?'一次结算':'自身护体')+'</div><p>'+geometry(m.geom)+'</p><div class="micro">发动距离 '+m.startRange+' 格</div></div></div><div class="skillcopy"><p style="color:'+a[2]+'">'+a[0]+'　·　'+a[1]+'</p><div class="subtle" style="margin:13px 0">'+expand("读招与命中",m.effects)+expand("时间",m.lockTicks+' 刻前摇'+(multi?'，各段间隔 '+m.intervalTicks+' 刻':'')+'，后摇 '+m.endLagTicks+' 刻，冷却 '+sec(m.cdTicks)+' 秒。')+expand("特效 · 形、面、向、落",m.composition.join(" → "))+expand("招式标识",m.key)+'</div>'+more("lab","试算这招的受伤量")+'</div></article>'
}
function bossPage(){
 const b=B[enemy],scene=b.scene,phase=b.rite,trial=scene.number>15
 const title=scene.number<=13?"首领挑战":scene.number<=15?"宗门试炼":scene.number<=24?"杀戮之都":scene.number===25?"剧情挑战":"海神考核"
 return top(title+"　/　"+pad(scene.number),b.name,scene.title,scene.counters,[["入口",gate(b)],["参考",b.refLevel+" 级"],[b.survival?"生存":"单人总生命",b.survival?"60 秒":fmt(b.hp)],["普攻",b.basicPct+"%"]])+
 heading("首领招式","伤害以参考生命百分比表示　·　每行是整招总量")+
 '<div class="matrix"><div class="dataPanel"><div class="grid bgrid subhead"><span>应对 / 招式</span><span>占比</span><span>前摇 / 刻</span><span>冷却 / 秒</span></div>'+
 b.moves.map((x,i)=>'<button class="grid bgrid choice '+(i===move?'selected':'')+'" data-move="'+i+'" aria-pressed="'+(i===move)+'"><span class="sname"><span class="sn" style="color:'+keys[x.kind][2]+'">'+keys[x.kind][0]+'</span><b>'+esc(x.name)+'</b></span><span>'+x.pct+'%</span><span>'+x.lockTicks+'</span><span>'+sec(x.cdTicks)+'</span></button>').join("")+
 '<div class="idbar"><span>普攻　'+b.reach+' 格 · '+(10+scene.number%4)+' 刻前摇 · 正面 110°</span><span>首胜　'+esc(b.medal)+'</span></div>'+
 '<div class="ritual">'+esc(b.notes)+(phase?'<div class="phase"><span style="flex:'+phase.pct+'">'+phase.first+' '+phase.pct+'%</span><span style="flex:'+(100-phase.pct)+'">'+phase.second+' '+(100-phase.pct)+'%</span></div>'+esc(phase.task)+'。转场 '+sec(phase.ticks)+' 秒，总生命按比例分配。':'')+'</div></div>'+
 bossPanel(b,b.moves[move])+'</div>'+
 '<div class="band"><div><h3>入场与成长</h3><p>'+esc(b.requires)+'。'+(b.gate?'入口按 '+b.gate+' 级记录。':'本场没有单独的硬等级，按进度进入。')+(b.minRings?'参考 '+b.minRings+' 枚魂环，具体以进场条件为准。':'')+'</p><p>'+(b.survival?'坚持 60 秒后发放纪念品，投影不能击杀，不进入处决。':'目标时长 '+b.targetSeconds+' 秒，供调参使用。首次获胜额外得到摆件，原有掉落保留。')+'</p></div>'+
 '<div><h3>'+(b.domainRadius?esc(b.domainName)+" · 领域":"战场提示")+'</h3><p>'+(b.domainRadius?'半径 '+b.domainRadius+' 格，每次 '+b.domainPct+'%，共 3 次，每次相隔 40 刻。'+esc(b.domainEffect)+'。':'没有独立领域。'+esc(scene.counters))+'</p><p>'+(trial?'独立试炼沿用任务进场与过关流程。':'登场 '+sec(scene.intro)+' 秒，可用 Enter 跳过。')+'格挡成功不会附带控制效果。</p></div></div>'+
 foot("图示表达基础形状。移位、多重落点和安全缺口以实际每段地面预警为准。")
}
function foot(s){return '<p class="footnote">'+esc(s)+'　<a href="#manual">操作与规则</a><a href="https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3/tree/3d885b8d604efa4642fe8ff6024a61a2df39a2e5" target="_blank" rel="noreferrer">改动基线 ↗</a></p>'}

const firstBuild={own:4,slot:1,enemy:0,move:0,level:80,years:"9769,8769,9569,56791,98651,67531,98531",bone:0,attack:0,chain:0,form:false,weak:0,half:false,god:false,team:"",aux:0,scaled:false,phase:1,defense:0,resist:0,reaction:0,hp:61.5,ward:0,absorb:0,recent:0,bossWeak:0}
let player={...firstBuild}
const numberList=(s,n,hi)=>String(s).split(/[,\s，、;；/]+/).map(Number).filter(v=>Number.isFinite(v)&&v>0).slice(0,n).map(v=>Math.floor(clip(v,1,hi)))
function ring(y){
 if(y<=0)return 0
 if(y<100)return .02+.02*y/100
 if(y<1000)return .04+.04*(y-100)/900
 if(y<10000)return .08+.08*(y-1000)/9000
 if(y<100000)return .16+.14*(y-10000)/90000
 return .30+.05*Math.min(1,Math.log10(y/100000))
}
const hpAt=L=>20+.30*L+2.5*Math.min(9,Math.floor((L-1)/10))
const armor=r=>Math.min(.30,Math.max(0,r)/(80+Math.max(0,r)))
function calc(p){
 const w=W[p.own],s=w.skills[p.slot],b=B[p.enemy],m=b.moves[Math.max(0,p.move)]||b.moves[0]
 const l=Math.floor(clip(p.level,1,100)),years=numberList(p.years,9,100000000),yr=years.reduce((sum,y)=>sum+ring(y),0)
 let form=p.form&&years.length>=7&&s.slot!==7
 const extra=Math.min(.40,clip(p.attack,0,40)/100+(form?.20:0)+.04*clip(p.chain,0,3))
 const power=(1+yr)*(1+l*.025)*(1+clip(p.bone,0,25)/100)*(1+extra)*(1-clip(p.weak,0,100)/100)
 const party=[l,...numberList(p.team,7,99)].map(x=>Math.min(99,x)).sort((a,b)=>a-b)
 const n=party.length,med=Math.floor((party[Math.floor(n/2)]+party[Math.floor((n-1)/2)])/2)
 const team=Math.min(99,med,party[0]+5),ref=b.refLevel
 const level=b.scene.number<=13?(p.scaled?Math.max(ref,team):ref):(p.scaled?team:Math.min(team,ref))
 const support=[13,14,15].includes(w.wid),aux=clip(Math.floor(p.aux),0,n-1)
 const k=1+.70*(n-1)-.16*Math.min(n-1,aux+(support?1:0))
 const life=b.survival?b.hp:Math.max(1,Math.round(b.hp*k*data.referenceDps[level-1]/data.referenceDps[ref-1]/10))*10
 const first=b.rite?Math.round(life*b.rite.pct/100):life
 const echo=s.echo*(support&&n>1&&(aux<n-1||p.half)?.5:1)
 const primary=(s.base-s.echo+echo)*power, secondary=(s.base-s.echo)*s.secondaryPct*.01*power
 const pct=p.move===-1?b.basicPct:p.move===-2?b.domainPct:m.pct/Math.max(1,m.hits)
 const phase=b.id==='trial_03'||b.survival?1:clip(+p.phase,1,3),kind=p.move===-1?'W':p.move===-2?'Y':m.kind
 let frac=(+p.reaction===2||(+p.reaction===3&&kind!=="R"))?0:+p.reaction===1&&kind!=="R"?(kind==="Y"?.12:.20):1
 let raw=hpAt(level)*pct*.01*(1+.08*(phase-1))*(1-armor(clip(p.defense,0,999)))/(1-armor(.14*level))*(1-clip(p.resist,0,40)/100)*(1-clip(p.bossWeak,0,100)/100)
 const limit=Math.max(0,.45*clip(p.hp,.5,100000)-clip(p.recent,0,100000))
 const paid=Math.min(raw*frac,limit), ward=Math.min(clip(p.ward,0,.25*p.hp),paid),shield=Math.min(clip(p.absorb,0,100000),paid-ward)
 return {w,s,b,m,l,years,yr,k,extra,power,primary,secondary,echo,party,n,team,level,life,first,pct,kind,raw,frac,limit,paid,ward,shield,loss:Math.max(0,paid-ward-shield),support,aux}
}
function field(k,name,min=0,max=100,step=1){
 return '<label>'+name+'<input type="number" data-bind="'+k+'" value="'+esc(player[k])+'" min="'+min+'" max="'+max+'" step="'+step+'"></label>'
}
const toggle=(k,n)=>'<label class="tog"><input type="checkbox" data-bind="'+k+'" '+(player[k]?'checked':'')+'>'+n+'</label>'
const inputLine=(k,n,h='')=>'<label class="row">'+n+'<input type="text" data-bind="'+k+'" value="'+esc(player[k])+'" placeholder="'+h+'"></label>'
function choose(k,n,values,cls=""){
 return '<label class="'+cls+'">'+n+'<select data-bind="'+k+'">'+values.map((v,i)=>{let [val,name]=Array.isArray(v)?v:[i,v];return '<option value="'+val+'"'+(val==player[k]?' selected':'')+'>'+esc(name)+'</option>'}).join("")+'</select></label>'
}
const result=(n,text,cls='')=>'<div class="result '+cls+'"><span>'+n+'</span><b>'+text+'</b></div>'
function updateNumbers(){
 const c=calc(player),{w,s,b,m}=c
 let warnings=[]
 if(c.years.length<Math.min(9,s.slot))warnings.push("当前填入 "+c.years.length+" 枚魂环，实战需至少 "+Math.min(9,s.slot)+" 环。")
 if(s.slot===10&&!player.god)warnings.push("该槽还需解锁神技。")
 if(player.form&&s.slot===7)warnings.push("真身生效前先锁定本招倍率，开真身这一下不吃新加成。")
 if(player.form&&c.years.length<7)warnings.push("第七环尚未填入，真身加成不生效。")
 if(c.years.length>Math.floor(c.l/10))warnings.push("环数高于通常可吸收数量，下列仅为假设值。")
 if(s.slot===7&&c.years.length>=7)warnings.push("真身只由第七环解锁，需有有效的第七环记录。")
 $("castNum").innerHTML='<h3>我方攻击 · '+esc(s.name)+'</h3>'+result('魂环总加成','+'+fmt(c.yr*100)+'%')+result("增伤合计 · 上限 40%","+"+fmt(c.extra*100)+"%")+result('施放倍率','× '+fmt(c.power,5))+
 result("首次命中预估",fmt((s.damage.perHit+c.echo)*c.power))+
 result('全中主目标',fmt(c.primary),"bright")+result('单个副目标',s.targetCap>1&&s.damage.hits?fmt(c.secondary):"—")+
 result("普攻第一段",fmt(w.basic.base*basicRatio(w.wid,1)*c.power))+result("满层重击",fmt(w.basic.base*basicRatio(w.wid,5)*c.power))+
 '<div class="micro">'+breakdown(s)+'。'+(s.echo?'回响只加一次，按当前队伍为 '+fmt(c.echo)+' 基础。':'')+'全中值未加入后续元素触发、被动追击、目标护体、破势或溢出伤害。假定施法成功且全程命中。</div>'+warnings.map(k=>'<p class="warning">'+k+'</p>').join('')+
 '<div style="margin-top:10px">'+more("spirits/"+(player.own+1)+"/"+(player.slot+1),"查看魂技判定")+'</div>'
 let bossWarnings=[]
 if(b.gate&&c.l<b.gate)bossWarnings.push('未达到这场战斗标注的 '+b.gate+' 级门槛。以下仅供试算。')
 if(b.id==="trial_20"&&(c.years.length<9||!player.bone))bossWarnings.push("第八考还要点亮魂灯、九环并融合至少一骨。伤害加成为零不能判断是否已融合。")
 if(c.kind==="R"&&[1,3].includes(+player.reaction))bossWarnings.push('红招正面硬接按全额结算，选择精准防御也不能抵消。')
 if(c.kind==="N")bossWarnings.push("该招为护体，不直接造成伤害。")
 if(b.rite&&player.phase==1&&((b.id==="deep_sea_whale"&&player.move>=4)||(b.id==="tang_san"&&player.move===2)))bossWarnings.push("当前技能仅在第二形态使用，建议把阶段调到 2 或 3。")
 if(m.rageOnly&&player.move>=0&&player.phase!=3)bossWarnings.push("仅狂暴期使用，此处展示假设结果。")
 const moveTitle=player.move===-2?b.domainName:player.move===-1?"普攻":m.name
 $("foeNum").innerHTML='<h3>'+esc(b.name)+' · '+esc(moveTitle)+'</h3>'+
 result("进场快照",c.n+" 人　·　队伍 "+c.team+" 级")+
 result("战斗基准",c.level+" 级 × "+fmt(c.k))+
 result(b.survival?"考核要求":"首领总生命",b.survival?"生存 60 秒":fmt(c.life),"bright")+
 (b.rite?result("分配给两条血",fmt(c.first)+" + "+fmt(c.life-c.first)):"")+
 result("单段占基准生命",fmt(c.pct)+"%")+
 result("单段伤害 · 护甲与抗性后",fmt(c.raw))+
 result("动作防御后",fmt(c.raw*c.frac))+
 result("40 刻剩余额度",fmt(c.limit))+
 result("抵扣 · 临时血 / 盾",fmt(c.ward)+" / "+fmt(c.shield))+
 result("单段实际扣血",fmt(c.loss),"final")+
 '<div class="ratio">'+[c.ward,c.shield,c.loss].map(x=>'<span style="width:'+100*x/Math.max(c.raw,.01)+'%"></span>').join("")+'</div><div class="micro">单段先消耗临时血，再消耗吸收盾，最后扣生命。减伤、护盾和 40 刻上限作用于每次接触。多段攻击需在每次命中后更新剩余量。</div>'+
 bossWarnings.map(k=>'<p class="warning">'+k+'</p>').join('')+'<div style="margin-top:10px">'+more("bosses/"+(player.enemy+1)+"/"+(Math.max(0,player.move)+1),"查看首领招式")+'</div>'
}
function labPage(){
 let w=W[player.own],b=B[player.enemy]
 let hits=[[-1,"普通攻击"],...b.moves.map((s,i)=>[i,s.name])]
 if(b.domainRadius)hits.push([-2,"领域 · "+b.domainName])
 return top("战斗试算　/　单次接触","攻防试算","20 刻每秒","调整等级、魂环与队伍，分开比较出手倍率和受击损失。默认角色采用 80 级七杀剑、七枚魂环、单人、无魂骨。")+
 '<div class="lab"><div><section class="labpane"><h3>角色</h3><div class="labswitch"><button id="resetBuild">80 级七杀剑</button><button id="baseBuild">按当前首领入场参考</button><button id="scaledBuild">追阶对比</button></div><div class="fields">'+
 choose("own","武魂",W.map(w=>w.name))+choose("slot","技能",w.skills.map(s=>s.name))+
 field("level","魂力等级",1,100)+field("hp","生命上限",1,100000,.5)+
 inputLine("years","魂环年份 · 依次填写，逗号分隔","如 400, 750, 1600")+
 field("bone","魂骨攻击加成 %",0,25,.1)+field("attack","攻击增益 %",0,40,.5)+choose("chain","本次连招层数",["0 层","1 层","2 层","3 层"])+field("weak","自身虚弱 %",0,100,.1)+
 toggle("form","已有真身增益")+toggle("god","已解锁神技")+'</div></section>'+
 '<section class="labpane"><h3>战场与防御</h3><div class="fields">'+choose("enemy","挑战对象",B.map(b=>b.name))+
 choose("move","受到的招式",hits)+inputLine("team","队友等级 · 不含自己，最多七人","留空为单人")+
 field("aux","队友中的辅助人数",0,7)+choose("phase","战斗阶段",[[1,"1 · 常态"],[2,"2 · 强化"],[3,"3 · 狂暴"]])+
 toggle("scaled","开启追阶")+toggle("half","全辅助队中非首位")+
 choose("reaction","接触时的操作",["直接受击","正面防御","成功闪避","精准防御"],"row")+
 field("defense","护甲 + ½ 韧性",0,999,.5)+field("resist","减伤增益 %",0,40,.5)+field("ward","剩余临时血",0,100000,.5)+field("absorb","剩余吸收盾",0,100000,.5)+field("recent","前 40 刻已占额度",0,100000,.5)+field("bossWeak","首领虚弱 %",0,100,.5)+
 '</div><p class="micro">按入场参考时，魂环年份使用便于横向复算的样本值。具体角色的护甲和临时血需按面板填写。</p></section></div>'+
 '<div><section class="labpane" id="castNum"></section><section class="labpane" id="foeNum"></section></div></div>'+rulesPage()+foot("试算复用战斗表和计算规则。它不会连接存档，也不模拟走位、装备特效或仇恨变化。")
}

const guide=(title,body,wide=false)=>'<article class="guide '+(wide?"wide":"")+'"><h3>'+esc(title)+'</h3>'+body+'</article>'
const paragraphs=(...list)=>list.map(row=>'<p>'+row+'</p>').join("")
const pairs=rows=>rows.map(([k,v])=>'<div class="pair"><span>'+k+'</span><span>'+v+'</span></div>').join("")
function rulesPage(){
 return heading("数值依据","基准由入场快照决定　·　不随换装反复重算")+'<div class="guidegrid">'+
 guide("一　魂环、真身与连招",paragraphs(
 '<code>主目标 = (每段 × 段数 + 每秒持续 × 秒数 + 回响) × 施放倍率</code>',
 '<code>施放倍率 = (1 + 等级 × 2.5%) × (1 + 魂环总加成) × (1 + 魂骨攻击) × (1 + 增伤) × (1 − 虚弱)</code>',
 '普通增攻取最高有效值。真身加 20%，连续 80 刻内换招每层加 4%，最多 3 层。三者总计封顶 40%。魂骨攻击项独立封顶 25%。',
 '真身施放先锁定本次倍率，然后生效。群体招式的副目标使用表内衰减。辅助回响单独选择一个敌人，组队中只有全辅助队伍最靠近首领的首位辅助保留全额回响。'
 ))+
 guide("二　魂环年份",paragraphs('每个位置单独计算，最后相加。以下是每枚魂环的加成曲线。')+pairs([
 ['1 至 99 年','从 2% 向 4% 线性增长'],
 ['100 至 999 年','从 4% 向 8% 增长'],
 ['千年','从 8% 向 16% 增长'],
 ['万年','从 16% 向 30% 增长'],
 ['十万年以上','30% + 5% × log₁₀(年份 ÷ 100,000)，封顶 35%']
 ])+paragraphs('元素状态和年份分开处理。冰冻、霜缓、烧伤、中毒等附加效果取决于技能和已有的元素记录。试算不把持续触发当作必定命中。'))+
 guide("三　首领随队伍变化",paragraphs(
 '队伍取入场时的至多 8 人。团队等级取队伍等级中位数向下取整、最低等级加 5、99 三者中的最小值。普通或追阶由进场时距离首领最近的队员确定。',
 '前 13 个挑战在普通模式使用参考级，追阶取团队和参考中较高的等级。其余取较低的等级，追阶直接取团队等级。记这一级为 L，参考级为 R。',
 '<code>人数倍率 = 1 + 0.70 × (人数 − 1) − 0.16 × min(辅助人数, 人数 − 1)</code>',
 '<code>生命 = 参考总生命 × 人数倍率 × 基准秒伤[L] ÷ 基准秒伤[R]</code>',
 '最终生命四舍五入至十位，最低 10 点。双阶段按比例分配同一笔总量。计时生存不使用击杀血量。导出表格第 6 份可查 1 至 99 级基准秒伤。'
 ))+
 guide("四　玩家受到的每一段伤害",paragraphs(
 '<code>参考生命 = 20 + 0.3 × L + 2.5 × min(9, 向下取整((L − 1) ÷ 10))</code>',
 '<code>A(x) = min(30%, x ÷ (80 + x))</code>',
 '<code>单段 = 参考生命 × 招式总比例 ÷ 段数 × 阶段倍率 × (1 − A(护甲 + 韧性 ÷ 2)) ÷ (1 − A(0.14 × L))</code>',
 '常态、强化、狂暴倍率为 1、1.08、1.16。血修罗狂暴只提速。减伤增益最多 40%，还要依次乘首领虚弱与动作防御后的剩余比例。',
 '连续 40 刻所有接入这套规则的首领共用玩家生命上限 45% 的额度。先花临时血，再花吸收盾，最后扣真实生命。环境伤害、独立中毒等要另算。'
 ))+'</div>'
}
function manualPage(){
 return top("实战手册　/　斗罗之旅","入场之前","战斗改造测试版","先用七杀剑练一次防守，熟悉三种预警后再换武魂。愿意冒险的玩家可以抢反击窗口，稳妥地移出招式范围也能赢。",[["武魂","16 种"],["技能","160 招"],["挑战","35 场"],["成就","55 项"]])+
 heading("基本操作","默认键位　·　改过键时以游戏控制设置为准")+
 '<div class="guidegrid">'+guide("从普攻开始",pairs([
 ['<kbd>H</kbd>','打开游戏内魂师手册，可挑选条目、切到训练页练习时机。'],
 ['<kbd>I</kbd>','切换战斗姿态。手持武魂或开姿态后空手才能触发专属普攻。'],
 ['<kbd>左键</kbd>','三段连续攻击。相邻起手相隔达到 38 刻后重新从第一段开始。'],
 ['<kbd>潜行</kbd> ＋ 左键','重击。起手多 4 刻，攻击间隔多 7 刻，专属资源攒满时触发武魂各自的强化。'],
 ['<kbd>左 Alt</kbd>','面朝来招按住防御。出手前 4 刻内按下可精准防御，新一次按下才会开窗。'],
 ['<kbd>V</kbd>','翻滚。可用 Combat Roll 时以它的绑定和服务端实际翻滚事件为准。闪避保护 6 刻。'],
 ['<kbd>Enter</kbd>','申请跳过本次首领亮相，组队需全员同意。剧情对话和任务条件仍按原流程执行。']
 ]))+
 guide("看颜色，也看动作",pairs([
 ['<strong style="color:#ff918a">红　离开</strong>','离开判定区或闪避。举盾按正常命中结算，不叠加失败惩罚。命中前 3 刻内擦身可回 3 点魂力，开启侧步反击。'],
 ['<strong style="color:#8dceff">蓝　回魂</strong>','可闪可挡，普通防御承受 20%。精准防御回 5 点魂力、削 36 点架势，并开启侧步反击。'],
 ['<strong style="color:#f2cb7f">黄　守势</strong>','普通防御承受 12%，也可以闪避。精准防御削 18 点架势。'],
 ['白　普攻','正面防御承受 20%，精准防御可免伤。所有可精准防御的招式都能靠走位化解。']
 ])+paragraphs('精准防御成功后，接下来 5 秒额外回复魂力，32 刻内下一次普攻伤害提高 30%。有侧步提示时，18 刻内用 <kbd>A</kbd> 或 <kbd>D</kbd> 加左键反击。侧移路径有墙或缺乏支撑就留在原地出手。'))+
 guide("把魂环带到安全处",paragraphs(
 '靠近地面魂环，轻点一次 <kbd>,</kbd> 后松开。魂环进入背包，环影自动跟随。左侧显示年份和来源。手持已收存的环也可以点按引导。',
 '脱离战斗后停稳 0.4 秒，小窗显示「入定」再点一次。成功后才消耗一枚。受击中断保留物品，按住不重复确认。',
 '潜行加 <kbd>,</kbd> 停止引导。想先收进背包也可直接右键。旧实例若改过绑定，请在控制设置里搜索「魂环」。'
 ))+
 guide("组队与换场",paragraphs(
 '每场最多八人。发起人占一席，其余名额按距离选取 16 格内可参战的队友。正在对话、入定或观战的玩家不会被自动拉入。',
 '魔鲸王、唐三、比比东、唐晨的第二阶段换场并重开一条血条。两条血合计仍在原本的生命预算内。转场中双方免伤。',
 '恢复连接后只回到自己的有效场次。胜利后唐晨一战回杀戮之都，另外十二场回主世界。'
 ))+
 guide("第七环与首胜",paragraphs(
 '第七槽是武魂真身，只在有效第七环吸收后解锁。第十槽要九环圆满且神赐环吸收成功。护盾和技能临时血分开显示，临时血最多为生命上限的 25%。',
 '击败首领仍给原本的掉落。首胜记录成就并发放纪念品。背包满时暂存，离场并腾出一格后补发。跳过演出不改变战果。计时考核在存活过关时判定。'
 ))+
 guide("单人与联机",paragraphs(
 '游戏里的服务端负责核对魂力、冷却、命中和掉落。单人存档打开后，Minecraft 会在同一台电脑上启动内置服务端。联机时房主或独立服务器运行这部分逻辑。',
 '粒子、剑气、火焰与水球没有碰撞实体。光影质量只影响画面，招式按服务器锁定的空间与命中刻结算。',
 '使用 <code>/dlchallenge normal</code> 回到普通模式，<code>/dlchallenge scaled</code> 让下一场追阶。'
 ))+'</div>'+
 heading("画面与可读性","特效开关不改判定")+
 '<div class="guidegrid">'+guide("镜头与画质",paragraphs(
 '先用 <code>/dlscene particles balanced</code>。需要更省资源就选 <code>low</code>。<code>high</code> 始终受整屏预算和内存余量限制。',
 '输入 <code>/dlscene performance</code> 查看档位、帧间隔、折射与 Photon 播放数。在空旷处输入 <code>/dlscene water</code> 单独查看无伤害水球。',
 '以下开关接在 <code>/dlscene</code> 后面，每次输入切换一次。觉得晃眼时可先切掉 flash、camera 和 stop。'
 )+pairs([['camera / flash','演出运镜、短闪'],['heat / photon','局部折射、可选 Photon 发光层'],['stop / shoulder','命中停顿、过肩机位'],['models / skeleton','首领模型、角色骨架'],['hud / guide','战斗界面、引导'],['arms / intro','手臂演出、登场镜头']]))+
 guide("给动作与特效作者",paragraphs(
 '每招都有三段姿态和四个视觉要点。先锁定接触姿势，再核对前摇、命中点和动作末端。水球的结构标准是立体轨迹、朝向观察者的破面、交叉的空间切面和带速度的收尾。',
 '选择一招后切到“特效”，能查看平面与运动方向。Photon 提供可编辑发射层，程序绘制世界空间的轮廓和热扰动。单独在编辑器里预览无法看到所有合成层。',
 '设定改编与小说出处在各武魂页下方。专属普攻、主动防御、追阶与转场互动为本版本的玩法设计。保存好副本，再修改判定和资源。',
 '<a href="https://modrinth.com/mod/photon-editor/version/Fh02Gr1l" target="_blank" rel="noreferrer">Photon 1.1.17 ↗</a>　<a href="https://modrinth.com/shader/solas-shader/version/3.4" target="_blank" rel="noreferrer">Solas 3.4 ↗</a>'
 ))+'</div>'+rulesPage()+foot("表内目标时长用于调参。不同操作、辅助配合、减伤、控制和追击会改变战斗时长。")
}
const groupNames=["首领挑战","宗门试炼","杀戮之都","剧情挑战","海神考核"]
const sectionNo=i=>i<13?0:i<15?1:i<24?2:i<25?3:4
const bossList=B.map((b,i)=>({i,b})).sort((a,b)=>a.b.scene.number-b.b.scene.number)
const norm=s=>String(s??'').toLowerCase().replace(/[·\s、，]/g,"").replace(/胡烈娜|胡烈那|胡列那/g,"胡列娜").replace(/蓝点霸王龙/g,"蓝电霸王龙")
function directory(focus){
 const spirits=tab==="spirits",q=norm($("query").value)
 let rows=[],amount=0,last=-1
 const link=(path,color,icon,name,on,micro='',side='')=>'<a href="#'+path+'" style="--entry:'+color+'" class="entry'+(on?' on':'')+'"'+(on?' aria-current="page"':'')+'>'+icon+'<span>'+esc(name)+(micro?'<small>'+esc(micro)+'</small>':'')+'</span>'+(side?'<span class="dots">'+side+'</span>':'')+'</a>'
 if(spirits)W.forEach((w,i)=>{
    const byName=!q || norm(w.name+w.style+w.role+w.meter+pad(i+1)).includes(q)
    const ids=w.skills.map((a,n)=>norm(a.name+a.id).includes(q)?n:-1).filter(n=>n!==-1)
    if(!byName && !ids.length)return
    const which=byName?(i===own?slot:0):ids[0]
    rows.push(link('spirits/'+(i+1)+'/'+(which+1),hex(w.colors[0]),glyph(w.wid),w.name,i===own,byName?'':w.skills[which].name,!q?pad(i+1):''))
    amount++
 })
 else for(const {i,b} of bossList){
    const byName=!q || norm(b.name+b.scene.title+b.domainName+b.id+b.medal+pad(b.scene.number)).includes(q)
    const a=b.moves.findIndex(m=>norm(m.name+m.key).includes(q))
    if(!byName&&a<0)continue
    const section=sectionNo(i)
    if(section!==last){rows.push('<div class="entrygroup">'+groupNames[section]+'</div>');last=section}
    const which=byName?(enemy===i?move:0):a
    rows.push(link('bosses/'+(i+1)+'/'+(which+1),hex(b.scene.tint),'<span class="index">'+pad(b.scene.number)+'</span>',b.name,i===enemy,byName?'':b.moves[which].name,b.gate?b.gate+'级':''))
    amount++
 }
 $("entries").innerHTML=rows.join("")||'<p class="empty">没有匹配的条目。<br>可试试招式全名或简称。</p>'
 $("counts").textContent=amount+" / "+(spirits?W.length:B.length)
 $("directory").textContent=spirits?"武魂目录":"挑战目录"
 let box=$("entries"),el=box.querySelector(".on")
 if(focus && el){
    let r=el.getBoundingClientRect(),s=box.getBoundingClientRect()
    if(r.top<s.top || r.bottom>s.bottom)box.scrollTop+=r.top-s.top-s.height*.4
    if(r.right>s.right || r.left<s.left)box.scrollLeft+=r.left-s.left-s.width*.35
 }
}
let tipTimer
function toast(s){
 $("notice").textContent=s
 $("notice").className='show'
 clearTimeout(tipTimer)
 tipTimer=setTimeout(()=>$("notice").className='',2400)
}
function rerun(){
 $("reader").innerHTML=labPage()
 updateNumbers()
}
function render(){
 const [page,idx,part]=location.hash.slice(1).split("/")
 const old=tab,a=own,e=enemy,first=!$("reader").childElementCount
 tab=["spirits","bosses","lab","manual"].includes(page)?page:"spirits"
 const num=(s,n,p)=>s!=null && /^\d+$/.test(s) && +s>=1 && +s<=n ? +s-1 : p
 if(tab==="spirits"){own=num(idx,W.length,own);slot=num(part,W[own].skills.length,own===a?slot:0)}
 if(tab==="bosses"){enemy=num(idx,B.length,enemy);move=num(part,B[enemy].moves.length,enemy===e?move:0)}
 const wide=tab==="lab"||tab==="manual"
 $("desk").classList.toggle("wide",wide)
 const title=tab==="spirits"?W[own].name:tab==="bosses"?B[enemy].name:tab==="lab"?"伤害试算":"实战手册"
 document.title=title+" · 魂师战录"
 let accent=wide?"#e4ca8a":tab==="spirits"?hex(W[own].colors[0]):hex(B[enemy].scene.tint)
 document.documentElement.style.setProperty("--accent",accent)
 document.querySelectorAll("[data-tab]").forEach(el=>{
    const yes=el.dataset.tab===tab
    el.classList.toggle("current",yes)
    if(yes)el.setAttribute("aria-current","page");else el.removeAttribute("aria-current")
 })
 if(!wide){
    const str=tab==="spirits"?"搜索武魂或魂技":"搜索首领或招式"
    if(old!==tab)$("query").value=""
    $("query").setAttribute("aria-label",str);$("query").placeholder=str
    directory(true)
 }
 if(tab==="spirits")$("reader").innerHTML=skillsPage()
 if(tab==="bosses")$("reader").innerHTML=bossPage()
 if(tab==="manual")$("reader").innerHTML=manualPage()
 if(tab==="lab"){
    if(old==="spirits"){player.own=own;player.slot=slot}
    if(old==="bosses"){player.enemy=enemy;player.move=move;player.phase=1}
    rerun()
 }
 if(first||old!==tab||a!==own||e!==enemy)window.scrollTo(0,0)
 else if(!wide&&matchMedia("(max-width:1040px)").matches)$("panel").scrollIntoView({block:"start"})
}
function changePick(url){
 if(location.hash==="#"+url){
    if(matchMedia("(max-width:1040px)").matches)$("panel").scrollIntoView({block:"start"})
 }else location.hash=url
}
$("reader").addEventListener("click",ev=>{
 const btn=ev.target.closest("button")
 if(!btn)return
 const x=btn.dataset
 if(x.skill!==undefined)return changePick("spirits/"+(own+1)+"/"+(+x.skill+1))
 if(x.move!==undefined)return changePick("bosses/"+(enemy+1)+"/"+(+x.move+1))
 if(x.detail){
    detail=x.detail
    $("panel").outerHTML=skillPanel(W[own],W[own].skills[slot])
    $("panel").querySelector('[data-detail="'+detail+'"]').focus({preventScroll:true})
    return
 }
 if(btn.id==="resetBuild"){
    player={...firstBuild};rerun();toast("已恢复 80 级七杀剑与胡列娜")
 }
 if(btn.id==="baseBuild"){
    const b=B[player.enemy],l=b.refLevel
    const n=b.minRings??(b.nine?9:Math.min(9,Math.floor((l-1)/10)))
    const years=[400,750,1650,4400,12000,22000,40000,65000,95000].slice(0,n)
    player={...firstBuild,enemy:player.enemy,move:player.move,own:player.own,slot:Math.min(player.slot,Math.max(0,n-1)),level:l,years:years.join(","),hp:hpAt(l),defense:Number((l*.14).toFixed(2))}
    rerun();toast("已套用 "+l+" 级与 "+n+" 枚样本魂环")
 }
 if(btn.id==="scaledBuild"){
    const before=calc(player)
    player.scaled=!player.scaled
    const after=calc(player)
    rerun()
    toast((player.scaled?"追阶":"普通")+"　"+(after.b.survival?"生存 60 秒":fmt(before.life)+" → "+fmt(after.life)+" 生命"))
 }
})
$("reader").addEventListener("input",ev=>{
 const el=ev.target,k=el.dataset.bind
 if(!k||!(k in firstBuild))return
 player[k]=el.type==="checkbox"?el.checked:el.type==="text"?el.value:el.value===""?0:Number(el.value)
 if(k==="enemy"){player.move=0;player.phase=1}
 if(k==="own"||k==="enemy"){
    rerun()
    $("reader").querySelector('[data-bind="'+k+'"]').focus({preventScroll:true})
 }else updateNumbers()
})
$("reader").addEventListener("change",ev=>{
 const el=ev.target,k=el.dataset.bind
 if(!k||el.type!=="number")return
 const n=clip(el.value,+el.min,+el.max)
 player[k]=k==="level"||k==="aux"?Math.floor(n):n
 el.value=player[k]
 updateNumbers()
})
$("query").addEventListener('input',()=>directory(false))
$("query").addEventListener('keydown',ev=>{
 if(ev.key==="Enter")$("entries").querySelector("a")?.click()
 if(ev.key==="Escape"){$("query").value='';directory(true);$("query").blur()}
})
document.addEventListener("keydown",ev=>{
 if(ev.key==="/"&&!ev.ctrlKey&&!ev.altKey&&!ev.metaKey&&!$("download").open&&(tab==="spirits"||tab==="bosses")&&document.activeElement!==$("query")){
    ev.preventDefault();$("query").focus();$("query").select()
 }
})
$("dl").setAttribute("aria-label","导出表格")
$("dl").onclick=()=>$("download").showModal()
for(let [name,content] of Object.entries(data.csv)){
 const b=document.createElement("button")
 b.className="dl"
 b.innerHTML='<span>'+esc(name.replace(/_/g,"　").replace(/\.csv$/i,""))+'</span><svg><use href="#export"/></svg>'
 b.onclick=()=>{
    const a=document.createElement("a")
    a.href=URL.createObjectURL(new Blob(["\ufeff",content],{type:"text/csv;charset=utf-8"}))
    a.download=name;document.body.appendChild(a);a.click();a.remove()
    setTimeout(()=>URL.revokeObjectURL(a.href),5000)
 }
 $("exports").appendChild(b)
}
window.addEventListener("hashchange",render)
history.scrollRestoration="manual"
render()
})()
