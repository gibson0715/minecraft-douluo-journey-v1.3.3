
 // A sunken bronze seal, a low parapet and pairs of jade bosses. The masonry stays inside its footprint.
 function seal(rect,H,partial,main){
   if(partial)return;
   const [x0,x1,z0,z1]=rect,cx=(x0+x1)*.5,cz=(z0+z1)*.5,w=x1-x0,d=z1-z0;
   let H1=H+.205;
   for(let sg of [-1,1]){
     for(let k of [0,.144]){
       let a=sg*(d*.5-.43-k),b=sg*(w*.5-.43-k);
       box(I,k?0x82663d:0x243c46,cx,H1,cz+a,w-.74,.055,k?.037:.155);
       box(I,k?0x82663d:0x243c46,cx+b,H1,cz,k?.037:.155,.055,d-.74);
     }
     for(let u of [-1,1]){
       const m=modify(I,cx+sg*(w*.5-.42),H1,cz+u*(d*.5-.42));
       for(let [i,ww,hh,c] of [[.04,.72,.14,0x293d44],[.112,.65,.06,0xa08652],[.265,.48,.24,0x1b3741],[.389,.62,.061,0x506068],[.473,.49,.14,0xb4985e],[.551,.28,.078,0x28434a]])box(m,c,0,i,0,ww,hh,ww);
       draw(gem,modify(m,0,.679,0,.117,.218,.117),0xffda89,3)
     }
     if(H!==2.18)for(let n=0;n<=(main?4:2);n++){
       const x=cx+(w-.91)*(n/(main?4:2)-.5);
       const m=modify(I,x,0,cz+sg*(d*.5-.035));
       box(m,0x34424b,0,H*.5,0,.35,H,.074);
       box(m,0x566561,0,H*.5,0,.17,H*.84,.091);
       box(m,0x9c7947,0,H*.69,0,.33,.117,.112);
       box(m,0x172d37,0,H*.53,0,.096,H*.54,.096);
       draw(gem,modify(m,0,H*.69,sg*.071,.105,.249,.056),0xf7cb82,3)
     }
   }
   let scale=Math.min(main?1.27:.79,(d-1.37)*.44);
   const q=modify(I,cx,H1+.045,cz,scale,scale,scale);
   box(q,0x735b3f,0,0,0,2.08,.041,2.08);
   box(q,0x182d37,0,.026,0,2.03,.027,2.03);
   for(let i=0;i<48;i++){
     const n=turn(q,1,i*Math.PI/24);
     for(let t of [.648,.879])box(n,0x8c7e56,0,.055,t,t*.136,.031,.032);
     box(n,i%6?0x65787a:0xd9b166,0,.055,.757,i%6?.023:.049,.026,i%6?.07:.145)
   }
   for(let i=0;i<8;i++){
     const n=turn(q,1,i*Math.PI/4),m=turn(modify(n,0,.068,.489),1,Math.PI/4);
     box(m,0x9f8158,0,0,0,.257,.024,.257);
     box(m,0x20424b,0,.023,0,.185,.018,.185);
     box(n,0x6fa6a0,0,.075,.239,.042,.042,.283);
     draw(gem,modify(n,0,.086,.959,.049,.029,.116),0xc9ab6d,3)
   }
   const core=turn(q,1,Math.PI/4);
   box(core,0xd1aa69,0,.115,0,.397,.113,.397);
   box(core,0x32555a,0,.185,0,.299,.053,.299);
   draw(gem,modify(core,0,.239,0,.143,.17,.143),0x96dcd9,3)
 }
