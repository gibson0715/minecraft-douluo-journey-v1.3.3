from lab import *
with sync_playwright() as dr:
 b,p=launch(dr)
 try:
  frame=p.evaluate(r'''()=>{
   const el=document.createElement('canvas');el.width=1504;el.height=935;const c=el.getContext('2d'),g='#f1c175',blue='#8ee1d4',w='#eff4f7',m='#aec4d2';
   function text(line,x,y,n,color,bold=true,right=false){c.font=(bold?'600 ':'400 ')+n+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillStyle=color;c.textAlign=right?'right':'left';c.fillText(line,x,y)}
   c.fillStyle='#081420';c.fillRect(0,0,el.width,el.height);
   text('追隙',24,45,30,g);text('七杀剑   /   补返撩之后，能不能接截月',126,44,24,w);
   text('二次弹开     →     右闪  D     →     途中预按  J',1480,42,20,blue,true,true);
   ['crack','coat','again'].forEach((tag,j)=>{
    const q=retryDemo(tag),mvt=q.extra,k=q.acts[1],cNext=q.acts[2],x=16+j*494;
    const hues=[blue,g,'#b7befd'],ink=hues[j];
    text(['01   外露裂痕','02   普通鲸甲','03   极硬头冠'][j],x+10,98,23,ink);
    text('补返撩  × '+(hitsAt(q)[2].percent/100).toFixed(2),x+469,97,18,w,false,true);
    renderAt(k.hit.at+(j===0?.78:.4),q,7,true);c.drawImage(canvasEl,239,152,760,529,x,118,483,337);
    renderAt(cNext?cNext.peak-(j===0?.48:.11):k.hit.at+1.772,q,7,true);c.drawImage(canvasEl,199,29,855,624,x,459,483,358);
    text(cNext?cNext.label:'断连',x+12,856,26,ink);
    text(cNext?(j===0?'击中裂痕    /    接第三剑':'命中侧甲    /    重起'):'第三次弹开    /    收势',x+466,856,21,w,true,true)
   });
   c.fillStyle='#203340';c.fillRect(19,881,1463,1);
   text('上排看补返撩的落点，下排看后续动作。只有主刃砍中外露裂痕，再点普攻才接截月。',24,917,18,m,false);
   text('R287 – 288     /     离线动作试样',1480,917,17,m,false,true);
   return el.toDataURL('image/jpeg',.971).split(',')[1]
  }''')
  (e/'poster.jpg').write_bytes(base64.b64decode(frame))
 finally:b.close()
