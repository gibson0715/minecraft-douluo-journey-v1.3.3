   // At the end of the erosion keep only one filament. Every thread ends at
   // the same support point, and no part of the hoop exists before that.
   const launch=X.settle;
   if(t<X.settle+4.9){
      const seeds=survivors(Q);
      for(const [j,pt] of seeds.entries()){
       if(t<pt.born)continue;
       const residue=sm(X.wash+1.36,X.settle+.5,t),c=sm(X.wash-4,X.wash+1.2,t);
       const fading=(1-sm(X.settle-.07,X.settle+3.65,t))*sm(pt.born,pt.born+1.22,t)*(j===0?1:1-.88*c);
       const ink=mv(coal,rgb,residue*.901);
       const phi=pt.seed*4.129,side=(j%2===0?1:-1),gain=j===0?1:.64;
       const trace=ts=>{
         const u=sm(pt.born,X.wash+2,ts),v=sm(X.wash-5,X.wash+1.31,ts);
         const f=sm(X.wash-.86,X.settle,ts);
         const from=add(pt.from,[.158*u+.147*Math.sin(4.27*u+phi)*u,(.212+.245*dice(pt.seed+.367))*u,.206*u*Math.cos(2.91*u+phi)]);
         const lock=polar(floor,(.355+.082*Math.cos(f*6.283))*(1-f),.81-3.872*f,.516*(1-f)+.115*Math.sin(f*Math.PI));
         const path=mv(from,lock,v),loop=Math.sin(Math.PI*v);
         path[0]+=(.106+.196*Math.sin(phi))*loop;path[2]+=.171*side*loop;
         path[1]+=.134*loop;
         return path
       };
       const width=(.014+.026*c-.015*residue)*gain,tail=2.62+.525*c;
       const path=Array.from({length:14},(_,j0)=>trace(Math.max(pt.born,t-tail*(1-j0/13))));
       const f=path[13],opacity=(.682+.318*c)*fading;
       chargeLine(fog,path,width,[[-1,ink,0],[-.29,ink,.493],[0,ink,.942],[.36,ink,.62],[1,ink,0]],0,k=>k*opacity);
       chargeLine(glow,path,width*1.581,[[-1,rgb,0],[0,ink,.548],[1,rgb,0]],0,k=>k*(.32+.63*residue)*opacity);
       if(j===0)for(let i=2;i<14;i+=2)bloom(path[i],width*3.416,.321*opacity*i/14,ink);
       bloom(f,width*2.611,.84*opacity,mv(ink,white,residue*.79));
       X.last++
      }
   }
   if(t<X.settle)return X;
   if(t<launch+10.18){
     const f=sm(launch-.04,launch+6.37,t),fade=1-sm(launch+5.29,launch+9.63,t);
     const x=sm(launch,launch+1,t);
     bloom(floor,.143,.865*(1-f)*x,rgb);bloom(floor,.041,.715*(1-f)*x,white);
     for(let j=0;j<8;j++){
       const ribbon=[];
       for(let k=0;k<18;k++){
          const v=f*k/17;
          const a=turn+j*TCIRCLE/8+.974*(1-v);
          const y=.041*Math.sin(Math.PI*v);
          ribbon.push(polar(floor,r*.924*v,a,y))
       }
       const mask=x*fade;
       chargeLine(glow,ribbon,.0185,[[-1,rgb,0],[-.36,rgb,.31],[0,white,.95],[.36,rgb,.31],[1,rgb,0]],0,k=>mask*Math.pow(k,.67)*(1-sm(launch+4,launch+7.4,t)*(1-k)));
       bloom(ribbon.at(-1),.063,.648*mask,white)
     }
   }
   const pulse=Math.sin(Math.PI*lift),p=sm(X.settle+3,X.settle+15,t);
