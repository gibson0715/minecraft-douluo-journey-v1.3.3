from lab import *
with sync_playwright() as dr:
 b,p=launch(dr)
 try:
  frame=p.evaluate(r'''()=>{
   const el=document.createElement('canvas');el.width=1504;el.height=935;const c=el.getContext('2d'),g='#f1c175',blue='#8ee1d4',w='#eff4f7',m='#aec4d2';
   function text(line,x,y,n,color,bold=true,right=false){c.font=(bold?'600 ':'400 ')+n+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillStyle=color;c.textAlign=right?'right':'left';c.fillText(line,x,y)}
   c.fillStyle='#081420';c.fillRect(0,0,el.width,el.height);
   text('转锋',24,45,30,g);text('七杀剑   /   同一落点，三种转身时机',126,44,24,w);
   text('回刺  J     →     侧闪  A     →     途中预按  J',1480,42,20,blue,true,true);
   ['left','face','late'].forEach((tag,j)=>{
    const q=angleDemo(tag),mvt=q.move,k=q.acts[0],x=16+j*494;
    const hues=[blue,g,'#b7befd'],ink=hues[j];
    text(['01   保持朝向','02   落地前转身','03   出刃后转身'][j],x+10,98,23,ink);
    text(mvt.side?'落地在侧面':'落地在正面',x+469,97,18,w,false,true);
    renderAt(mvt.end,q,4,true);c.drawImage(canvasEl,174,0,691,482,x,118,483,337);
    renderAt(k.hit.at+.216,q,7,true);c.drawImage(canvasEl,222,77,740,548,x,459,483,358);
    text(k.label,x+12,856,26,ink);
    text(k.hit.hard?'极硬甲弹开    × 0.10':'普通鲸甲    × 0.40',x+466,856,21,w,true,true)
   });
   c.fillStyle='#203340';c.fillRect(19,881,1463,1);
   text('上排看落地时的正甲朝向，下排看剑锋真正碰到的部位。倍率按各自这一剑的无甲伤害计算。',24,917,18,m,false);
   text('R285 – 286     /     离线动作试样',1480,917,17,m,false,true);
   return el.toDataURL('image/jpeg',.971).split(',')[1]
  }''')
  (e/'poster.jpg').write_bytes(base64.b64decode(frame))
 finally:b.close()
