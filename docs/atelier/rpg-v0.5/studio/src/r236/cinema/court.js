 // A small, original stepped courtyard. Pack the static masonry in two buffers.
 let courtyard=null;
 function spotM(M){return [M[12],M[13],M[14]]}
 function link(a,b,r,d,t,kind=0){
  const D=sub(b,a);if(len(D)<.001)return;
  box(withDir(modify(I,...mv(a,b,.5)),D),t,0,0,0,r,d,len(D)*1.036,kind)
 }
 function kneelLeg(baseM,wa,st,s,ink,base,hem){
   const v=st.knee;
   const a=spotM(modify(wa,s*.132,0,0));
   const b=spotM(modify(baseM,s*(.171+.087*v),mix(.397,s<0?.126:.416,v),mix(-.047,s<0?-.105:-.359,v)));
   const c=spotM(modify(baseM,s*(.184+.043*v),.116,mix(.013,s<0?.213:-.315,v)));
   link(a,b,.223,.228,ink);link(b,c,.21,.214,base);link(mv(b,c,.14),mv(b,c,.225),.217,.221,hem);
   box(I,ink,...b,.228,.177,.221);box(I,ink,c[0],.087,c[2]-.04,.231,.15,.309);
   box(I,0xa0703e,c[0],.023,c[2]-.041,.236,.033,.304)
 }
 function bracedArm(baseM,core,st,s,ink,base,edge,hem,skin){
   const v=st.knee,l=s<0,a=spotM(modify(core,s*.355,.625,0));
   const elbow=spotM(modify(core,s*.421,.354,-.09)),palm=spotM(modify(core,s*.392,.072,-.331));
   const b=mv(elbow,spotM(modify(baseM,s*(l?.482:.405),l?.513:.592,l?-.541:-.31)),v);
   const c=mv(palm,spotM(modify(baseM,s*(l?.475:.246),l?.11+.021*st.tilt:.561,l?-.664:-.394)),v);
   link(a,b,.192,.202,base);link(add(a,[0,.073,0]),mv(a,b,.32),.253,.294,edge);
   link(mv(a,b,.236),mv(a,b,.325),.26,.30,hem);
   link(b,c,.172,.186,ink);link(mv(b,c,.212),mv(b,c,.68),.185,.199,edge);
   link(mv(b,c,.68),mv(b,c,.766),.193,.216,hem);
   box(I,skin,...c,.157,.143,.169);
 }
 function court(){
   if(courtyard){draw(courtyard[0],I);draw(courtyard[1],I,0xffffff,3);return}
   const cache=[[],[]];gather=(a,M,h,k)=>{
    const v=cache[k===3?1:0];
    for(let i=0;i<a.length;i+=6)v.push(M[12]+M[0]*a[i]+M[4]*a[i+1]+M[8]*a[i+2],
     M[13]+M[1]*a[i]+M[5]*a[i+1]+M[9]*a[i+2],M[14]+M[2]*a[i]+M[6]*a[i+1]+M[10]*a[i+2],
     a[i+3]*(h>>16&255)/255,a[i+4]*(h>>8&255)/255,a[i+5]*(h&255)/255)
   };
   const stone=0x283747,gold=0xb27a42,aqua=0x465975,iron=0x111e30,banner=0x662838,red0=0x391d30;
   for(let j=0;j<7;j++){
    const h=.19*(j+1),z=5.576+j*.435;
    box(I,iron,0,h*.5,z,13.5,h,.45);
    box(I,stone,0,h-.044,z-.021,13.524,.096,.472);
    for(let x=-3;x<=3;x++)box(I,(x+j)%2===0?0x384a5b:0x324255,x*1.912,h+.006,z,1.898,.026,.418);
    box(I,banner,0,h+.026,z,2.59,.022,.444);box(I,red0,0,h-.061,z-.232,2.592,.163,.021);
    for(let a of [-1,1]){
     box(I,gold,a*1.257,h+.04,z,.058,.025,.467);box(I,gold,a*1.257,h-.071,z-.25,.059,.186,.026);
     box(I,stone,a*3.651,h+.111,z,.468,.264,.45);
     box(I,aqua,a*3.651,h+.263,z,.496,.047,.455);
     box(I,gold,a*3.651,h+.237,z-.233,.39,.017,.015)
    }
   }
   box(I,0x2c3546,0,.637,10.2,34,1.381,4.95);
   box(I,iron,0,4.74,11.253,34,7.54,.36);
   for(let k=0;k<4;k++){
    const radius=1.835+k*.114;
    for(let j=0;j<54;j++){
     const f=a=>[radius*Math.cos(a*Math.PI/27),3.637+radius*Math.sin(a*Math.PI/27),10.954-.051*k];
     link(f(j),f(j+1),k%2?.122:.054,k%2?.13:.066,k%2?stone:gold)
    }
   }
   for(let j=-8;j<=8;j++){
    const h=Math.sqrt(Math.max(0,1.789**2-(.213*j)**2));
    box(I,j%3===0?0xb86a49:0x783b41,j*.213,3.637,10.941,.131,2*h,.06,3)
   }
   for(const s of [-1,1]){
    for(let x of [2.39,5.57,9.53]){
     box(I,stone,s*x,3.45,9.21,.45,7,.612);
     for(let y of [1.57,1.82,4.19,5.62])box(I,gold,s*x,y,9.19,.482,.037,.65);
     box(I,red0,s*x,4.16,8.878,.318,5.25,.041)
    }
    for(let j=-2;j<=4;j++){
     const z=j*2.74,x=s*5.137;
     box(I,iron,x,2.88,z,.487,5.76,.49);
     for(let y of [.24,.395,3.046,4.217,4.38])box(I,y<.26?stone:gold,x,y,z,.518,y<.26?.482:.062,.512);
     box(I,red0,x-.26*s,2.296,z,.063,3.275,.356);
     const sx=x-.594*s;
     box(I,gold,sx,3.823,z,.143,.524,.105);
     box(I,iron,sx,3.343,z,.388,.448,.39);
     box(I,0xffad66,sx,3.343,z,.371,.29,.425,3);
     box(I,0xffb362,sx,3.343,z,.423,.29,.37,3);
     for(let k of [-1,1])box(I,gold,sx,3.343+k*.171,z,.43,.044,.439);
     for(let l=0;l<11;l++){
       const z1=z+.145+l*.256;
       box(I,l%3?0x243353:0x394260,x+.074*s,2.12,z1,.088,3.45,.057)
     }
     if(j<3)for(let h of [.332,.942,3.614,3.93])box(I,stone,x,h,z+1.362,.224,.083,2.724)
    }
    for(let j=0;j<3;j++){
     const x=s*(2.347+j*.71),z=5.743+j*.815,h=.19*(1+2*j);
     box(I,stone,x,h+.426,z,.41,.878,.43);box(I,iron,x,h+.852,z,.51,.137,.52);
     box(I,0xffb56a,x,h+1.046,z,.273,.294,.29,3);
     box(I,iron,x,h+1.237,z,.437,.081,.465);
     for(let k of [-1,1]){
      box(I,gold,x,h+.489+k*.282,z,.445,.062,.447);
      for(let m of [-1,1])box(I,gold,x+k*.148,h+1.056,z+.151*m,.028,.25,.03)
     }
    }
   }
   for(let j=0;j<3;j++)box(I,j===1?gold:stone,0,5.457+j*.13,8.83,22,.112,.473);
   gather=null;courtyard=cache.map(arr=>new Float32Array(arr));court()
 }
 function lanterns(t){
   for(const s of [-1,1]){
    for(let j=0;j<3;j++){
     const p=[s*(2.347+j*.71),.19*(1+2*j)+1.046,5.743+j*.815];
     const ink=[.922,.335,.073];
     bloom(add(p,scale(unitOr(sub(viewEye,p),viewRight),.212)),.717,.234+.042*Math.sin(t*.344+j),ink)
    }
   }
   for(let j=0;j<16;j++){
     const h=dice(j+366),v=(t*.003+h*3.57+1)%1;
     const p=[(dice(j*11.732)-.5)*8+.091*Math.sin(t*.071+j),.245+2.71*v,4+dice(j+9.165)*4.52];
     bloom(p,.017+.031*h,.49*Math.sin(v*Math.PI),[.9,.44,.122])
   }
 }