// Pure offline rules. Authoritative game processing must validate the sender and damage source.
// 120 units per shield/HP and 960 per soul point. A shield unit costs 5 or 10 integer units.
// These are worked-example scales for the 100 HP trial, not a rounding mandate for the game.
const HP=120, MP=960;
function makeTrial(n=1){
 return {n,step:'review',site:'field',safe:'safe',hp:100*HP,temp:0,ward:0,seq:0,spent:0,
         ring:{id:'A/'+n,status:'held'},other:'B/'+n,equipped:7,progress:0,processed:new Set(),
         guards:[false,true,false].map((aux,id)=>({id,aux,joined:false,upkeep:false,pool:100*MP,order:0}))}
}
const canPlan=s=>s.step==='review'||s.step==='channel';
const capFor=s=>[0,25,40,50][s.guards.filter(x=>x.joined).length]*HP;
const costOf=g=>g.aux?5:10;
function enlist(s,id){
 const g=s.guards[id];
 if(!canPlan(s)||!g||g.joined)return false;
 g.joined=true;return true
}
function changeMode(s,id){
 const g=s.guards[id];
 if(!canPlan(s)||!g?.joined)return false;
 g.upkeep=!g.upkeep;
 g.order=g.upkeep?++s.seq:0;
 return true
}
function addShield(s,id){
 const g=s.guards[id];
 if(!canPlan(s)||!g?.joined)return 0;
 const price=costOf(g);
 const fill=Math.min(capFor(s)-s.ward,Math.floor(Math.min(10*MP,g.pool)/price));
 if(fill<=0)return 0;
 s.ward+=fill;g.pool-=fill*price;s.spent+=fill*price;
 return fill
}
function begin(s,ringId,session){
 if(s.step!=='review'||s.safe!=='safe'||s.ring.id!==ringId||s.n!==session||s.ring.status!=='held')return false;
 s.step='channel';s.ring.status='locked';s.progress=80;
 return true
}
function finish(s,ringId,session){
 if(s.step!=='channel'||s.ring.status!=='locked'||s.ring.id!==ringId||s.n!==session)return false;
 s.step='done';s.ring.status='equipped';s.equipped+=1;s.progress=100;return true
}
function hit(s,identity,damage,ringId,session){
 if(s.step!=='channel'||s.ring.status!=='locked'||s.ring.id!==ringId||s.n!==session||
    !identity||s.processed.has(identity)||!Number.isSafeInteger(damage)||damage<=0||damage>100*HP)return null;
 // Existing shield counts towards the per-hit cap. No deduction while merely aiming or waiting.
 const already=Math.min(damage,s.ward),limit=capFor(s);
 const need=Math.min(damage-already,Math.max(0,limit-already));
 const active=s.guards.filter(g=>g.joined&&g.upkeep&&g.pool>0);
 const paid=share(active,need);
 if(!paid)return {pending:true};
 let extra=0;
 for(const [id,amount] of paid.entries()){
   const g=s.guards[id],debit=amount*costOf(g);
   if(!Number.isSafeInteger(amount)||amount<0||debit>g.pool||amount&&(!g.upkeep||!g.joined))throw Error('Invalid contribution');
   extra+=amount;
 }
 if(extra>need)throw Error('Over cap');
 const charges=paid.map((amount,id)=>amount*costOf(s.guards[id]));
 s.processed.add(identity);
 s.ward-=already;
 charges.forEach((charge,id)=>{s.guards[id].pool-=charge;s.spent+=charge});
 const through=damage-already-extra;
 const onTemp=Math.min(through,s.temp),onLife=Math.min(s.hp,through-onTemp);
 if(through>0){
    s.hp-=onLife;s.temp-=onTemp;s.progress=0;
    s.step='lost';s.ring.status='lost';
 }
 return {already,extra,paid,charges,through,onTemp,onLife,damage}
}
// R272. Support first. Equal efficiency uses activation order only as a trial tie-break.
function share(active,need){
 const parts=[0,0,0];
 for(const g of active.slice().sort((a,b)=>costOf(a)-costOf(b)||a.order-b.order||a.id-b.id)){
   const shield=Math.min(need,Math.floor(g.pool/costOf(g)));
   parts[g.id]=shield;need-=shield;if(!need)break;
 }
 return parts
}
// The controls below manipulate an isolated scenario only. No save or network bridge.
const $=id=>document.getElementById(id),fmt=x=>String(Number(x.toFixed(5))),hp=u=>fmt(u/HP),mp=u=>fmt(u/MP);
const letters=['甲','乙','丙'],label=g=>letters[g.id]+(g.aux?' · 辅助':' · 普通');
const reasons={aggro:'仍被追击',combat:'尚未脱战',moving:'需要站稳',level:'等级不足',full:'环位已满',unknown:'等待同步'};
let test=makeTrial(),attacks=0;
for(let i=0;i<12;i++){
 const rune=document.createElementNS("http://www.w3.org/2000/svg","use");
 rune.setAttribute('href','#rune');rune.setAttribute('transform','rotate('+30*i+' 100 100)');$('teeth').append(rune)
}
$('skill').textContent='示例第八魂技「'+skill.name+'」 · 基础伤害 '+skill.damage.perHit+'，消耗 '+skill.mp+' 魂力，冷却 '+skill.cdTicks/20+' 秒。前方 '+skill.geometry.angleDeg+'° 扇形，半径 '+skill.geometry.radius+' 格，最多 '+skill.targetCap+' 个目标。'+skill.effects+'。';
function tell(message,tone='note'){
 $('outcome').textContent=message;$('outcome').dataset.tone=tone;
 const li=document.createElement('li');li.textContent=message;$('log').prepend(li);
 if($('log').childElementCount>40)$('log').lastElementChild.remove()
}
function amountOK(){return $('damage').validity.valid&&Number.isInteger($('damage').valueAsNumber)&&$('damage').valueAsNumber>0}
function refresh(){
 const s=test,review=s.step==='review',working=s.step==='channel',isOpen=canPlan(s);
 const count=s.guards.filter(x=>x.joined).length,limit=capFor(s);
 const held=s.step==='back',win=s.step==='done',lost=s.step==='lost';
 $('sigil').dataset.state=s.step;
 $('field').disabled=$('shrine').disabled=$('safe').disabled=$('temp').disabled=!review;
 $('field').setAttribute('aria-pressed',s.site==='field');$('shrine').setAttribute('aria-pressed',s.site!=='field');
 $('slot').textContent=s.safe==='unknown'?'七杀剑　·　环位待同步':s.safe==='full'?'七杀剑　·　无可用环位':'七杀剑　·　第八环';
 $('eligibility').textContent=lost?'已永久失去本枚魂环':win?'已吸收至第八环':working?'正在吸收':held?'已退出确认，未消耗':s.safe==='safe'?'可以吸收':'不可吸收 · '+reasons[s.safe];
 $('eligibility').dataset.bad=lost||(review&&s.safe!=='safe');
 $('back').textContent=held?'再次查看':'返回';$('back').hidden=!review&&!held;
 $('confirm').hidden=!review;$('confirm').disabled=s.safe!=='safe';
 $('finish').hidden=!working;
 $('caption').textContent=s.site==='field'?'野外 · 简式入定':'修炼点 · 完整仪式';
 $('pct').textContent=s.progress+'%';$('progressFill').style.width=s.progress+'%';
 $('phase').textContent=held?'环 A 仍由你持有。':lost?'本次吸收已中断。只能重新猎取，其他魂环不受影响。':win?'模拟完成。两种入口给予同一枚第八环。':working?'演示暂停在 80%。现在可以模拟一次受击，或完成吸收。':'确认后快进至 80% 并停住，不代表实际吸收时长。';
 $('risk').hidden=!isOpen;
 $('bar').style.width=limit?100*s.ward/limit+'%':'0%';
 $('capacity').textContent=hp(s.ward)+' / '+hp(limit);
 $('count').textContent=(count?count+' 人已护法':'尚未护法')+(!isOpen?' · 结算快照':'');
 for(const g of s.guards){
   const i=g.id;
   $('pool'+i).textContent='魂力 '+mp(g.pool)+' / 100';
   $('class'+i).disabled=!isOpen||g.joined;
   $('class'+i).value=g.aux?'aux':'normal';
   $('join'+i).textContent=g.joined?'已护法':'护法';$('join'+i).disabled=g.joined||!isOpen;
   $('tap'+i).disabled=!isOpen||!g.joined||g.pool<costOf(g)||s.ward>=limit;
   $('stay'+i).disabled=!isOpen||!g.joined;
   $('stay'+i).setAttribute('aria-pressed',g.upkeep);
   $('stay'+i).textContent=g.upkeep?'持续中':'持续撑盾'
 }
 $('attack').disabled=!working||!amountOK();$('damage').disabled=!isOpen;
 $('me').textContent='80 级七杀剑　/　无魂骨　/　'+(s.safe==='full'?'九环':s.safe==='unknown'?'环位待同步':s.equipped===7?'七环':'八环')+'　/　生命 '+hp(s.hp)+'　/　临时 '+hp(s.temp);
 $('stock').textContent='当前环 A '+(lost?'永久消失':working?'吸收中':win?'已吸收':'保留')+'　·　同源环 B 保留';
 $('hint').textContent='累计消耗 '+mp(s.spent)+' 点魂力。'+(s.guards.some(g=>g.upkeep)&&isOpen?'持续撑盾在受击瞬间按缺口付费，优先由辅助补足。':'自主护盾不参与本次吸收判定。')
}
for(let id=0;id<3;id++){
 const row=document.createElement('div');row.className='teams';
 row.innerHTML='<div><label><strong>队友 '+letters[id]+'</strong><select id="class'+id+'"><option value="normal">普通</option><option value="aux">辅助</option></select></label><span class="soft" id="pool'+id+'"></span></div><div class="btns"><button id="join'+id+'">护法</button><button id="tap'+id+'">补盾</button><button id="stay'+id+'" aria-pressed="false">持续撑盾</button></div>';
 $('party').append(row);
 $('class'+id).onchange=()=>{if(!test.guards[id].joined)test.guards[id].aux=$('class'+id).value==='aux';refresh()};
 $('join'+id).onclick=()=>{
   if(enlist(test,id))tell(label(test.guards[id])+' 加入护法。只登记队友，未花魂力，当前护法盾 '+hp(test.ward)+'。');
   refresh()
 };
 $('tap'+id).onclick=()=>{
   const g=test.guards[id],add=addShield(test,id);
   if(add)tell(label(g)+' 补了 '+hp(add)+' 点盾，消耗 '+mp(add*costOf(g))+' 点魂力。'+(test.ward===capFor(test)?'已满盾。':''),'ok');
   refresh()
 };
 $('stay'+id).onclick=()=>{
   if(changeMode(test,id))tell(label(test.guards[id])+(test.guards[id].upkeep?' 开启持续撑盾，遇袭时按缺口补。':' 已停止持续撑盾，已有护法盾不变。'));
   refresh()
 }
}
for(const site of ['field','shrine'])$(site).onclick=()=>{if(test.step==='review')test.site=site;refresh()};
$('safe').onchange=()=>{if(test.step==='review'){test.safe=$('safe').value;tell(test.safe==='safe'?'已复核现场，可以确认。':'当前无法确认。'+reasons[test.safe]+'。')}refresh()};
$('temp').onchange=()=>{if(test.step==='review')test.temp=Number($('temp').value)*HP;refresh()};
$('back').onclick=()=>{
 if(test.step==='review'){test.step='back';tell('关闭确认，没有发生吸收。')}
 else if(test.step==='back'){test.step='review';tell('重新查看，确认前再次检查现场。')}
 refresh()
};
$('confirm').onclick=()=>{
 if(begin(test,test.ring.id,test.n))tell('已入定。自身护盾暂停，当前护法盾 '+hp(test.ward)+' 点。');
 refresh()
};
$('finish').onclick=()=>{
 if(finish(test,test.ring.id,test.n))tell('第八环已吸收。本次演示至此结束。','ok');
 refresh()
};
$('damage').oninput=refresh;
$('attack').onclick=()=>{
 if(!amountOK())return;
 const out=hit(test,'impact'+(++attacks),$('damage').valueAsNumber*HP,test.ring.id,test.n);
 if(!out)return;
 const line=out.charges.map((amt,i)=>amt?letters[i]+'补 '+hp(out.paid[i])+'，扣 '+mp(amt)+' 魂力':'').filter(Boolean);
 const init='来袭 '+hp(out.damage)+' 点，已存盾挡 '+hp(out.already)+' 点。'+(line.length?line.join('。')+'。':'');
 if(out.through>0){
   const losses=[out.onTemp?'临时生命减 '+hp(out.onTemp):'',out.onLife?'生命减 '+hp(out.onLife):''].filter(Boolean).join('，');
   tell(init+losses+'。吸收中断，环 A 永久消失。','lost')
 }else tell(init+'完全挡住，吸收继续，进度仍为 80%。','ok');
 refresh()
};
$('reset').onclick=()=>{
 test=makeTrial(test.n+1);attacks=0;
 $('temp').value='0';$('safe').value='safe';$('damage').value='20';$('more').open=false;
 $('log').replaceChildren();tell('已创建独立试例 '+test.n+'。可以先让队友备盾。');refresh()
};
refresh();window.ready214=true;
