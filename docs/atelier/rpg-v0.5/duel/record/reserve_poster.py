from lab import *
with sync_playwright() as dr:
 b,p=launch(dr)
 try:
  frame=p.evaluate(r'''()=>{
   const el=document.createElement('canvas');el.width=1998;el.height=935;const c=el.getContext('2d'),g='#f1c175',blue='#8ee1d4',w='#eff4f7',m='#aec4d2';
   function text(line,x,y,n,color,bold=true,right=false){c.font=(bold?'600 ':'400 ')+n+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillStyle=color;c.textAlign=right?'right':'left';c.fillText(line,x,y)}
   c.fillStyle='#081420';c.fillRect(0,0,el.width,el.height);
   text('追隙',24,45,30,g);text('七杀剑   /   同一次预按，四种结果',126,44,24,w);
   text('右闪后补返撩     →     出刃时按一下 J     →     等剑锋扫过',1974,42,20,blue,true,true);
   ['crack','coat','again','miss'].forEach((tag,j)=>{
    const q=retryDemo(tag),mvt=q.extra,k=q.acts[1],cNext=q.acts[2],x=16+j*494;
    const hues=[blue,g,'#b7befd','#e4a190'],ink=hues[j];
    text(['01   外露裂痕','02   普通鲸甲','03   极硬头冠','04   对手后撤'][j],x+10,98,23,ink);
    text('补返撩  × '+(hitsAt(q)[2].percent/100).toFixed(2),x+469,97,18,w,false,true);
    renderAt(outcomeTime(k)+(j===0?.78:.4),q,7,true);c.drawImage(canvasEl,239,152,760,529,x,118,483,337);
    renderAt(cNext?cNext.peak-(j===0?.48:.11):outcomeTime(k)+(j===3?6.8:1.772),q,7,true);c.drawImage(canvasEl,199,29,855,624,x,459,483,358);
    text(cNext?cNext.label:(j===3?'收剑':'断连'),x+12,856,26,ink);
    text(cNext?(j===0?'击中裂痕    /    接第三剑':'命中侧甲    /    重起'):(j===3?'挥空    /    清除预按':'第三次弹开    /    清除预按'),x+466,856,21,w,true,true)
   });
   c.fillStyle='#203340';c.fillRect(19,881,1957,1);
   text('上排看剑锋是否碰到目标，下排看预按后的动作。挥空后必须重新点按才出平刺。',24,917,18,m,false);
   text('R289 – 290     /     离线动作试样',1974,917,17,m,false,true);
   return el.toDataURL('image/jpeg',.971).split(',')[1]
  }''')
  (e/'poster.jpg').write_bytes(base64.b64decode(frame))
 finally:b.close()
