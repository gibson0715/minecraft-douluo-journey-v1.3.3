   // Traces advance from the real inner strand to the outer rib of each petal.
   if(form>0&&form<1){
     const bright=sm(0,.125,form)*(1-sm(.774,.992,form));
     const silk=mv(white,[.727,.769,.823],.38);
     for(let j=0;j<8;j++){
      const start=turn+TCIRCLE*j/8;
      for(const side of [-1,1]){
       const inner=(a)=>polar(h,r*.924,start+side*a*TCIRCLE/16,.004);
       const outer=(a)=>polar(h,r*1.125,start+side*(1-a)*TCIRCLE/16,.008);
       for(let f=0;f<2;f++){
         const t0=f?.64:0,t1=f?.93:.247,v=sm(t0,t1,form),b=(1-sm(t1,t1+.094,form))*sm(t0,t0+.039,form);
         if(!b)continue;
         const nodes=Array.from({length:11},(_,i)=>(f?outer:inner)(i*v/10));
         chargeLine(glow,nodes,.012,[[-1,rgb,0],[0,white,.86],[1,rgb,0]],0,u=>b*(.23+.77*u));
         bloom(nodes[10],.056,.663*b,white)
       }
       const cursor=sm(.155+.024*(j%2),.787,form);
       if(cursor>.003&&form<.93){
         const strands=[];
         for(let i=0;i<21;i++){
           const u=cursor*i/20,jewel=Math.sin(Math.PI*u);
           const rr=r*(.922+.203*u)+.047*jewel*Math.sin(Math.PI*2*u);
           const angle=start+side*TCIRCLE/16*(u+.295*jewel*Math.sin(Math.PI*2*u));
           const q=polar(h,rr,angle,(.039+.011*side)*jewel*(1-sm(.62,.855,form)));
           strands.push(q)
         }
         const tint=mv(silk,white,form);
         chargeLine(glow,strands,.016,[[-1,rgb,0],[-.36,rgb,.29],[0,tint,.87],[.36,rgb,.34],[1,rgb,0]],.04,u=>bright*(.33+.67*u));
         bloom(strands[20],.049,.61*bright,tint);
         X.threads++;
       }
      }
     }
   }
