
 let viewEye,viewRight,viewUp,fovScale;
 const v3=(x,y,z)=>[x,y,z];
 function turn(m,axis,r){
  const a=m.slice(),p=(axis+1)%3*4,q=(axis+2)%3*4,c=Math.cos(r),s=Math.sin(r);
  for(let j=0;j<3;j++){a[p+j]=m[p+j]*c+m[q+j]*s;a[q+j]=-m[p+j]*s+m[q+j]*c}return a
 }
 const frameAt=(x,y,z,ry=0,rx=0,rz=0)=>turn(turn(turn(modify(I,x,y,z),1,ry),0,rx),2,rz);
 const rest=floats(DATA.rest);
 function person(X,tunnel,back=false){
   const a=rest.slice(),step=X.drift*4,side=Math.sin(step),weight=X.motion;
   const bob=.031*weight*(1-Math.cos(step*2))+.008*Math.sin(X.t*.136);
   const base=frameAt(X.hero[0],bob,X.hero[1],X.face);
   function relative(B,M){
     const v=M.slice();
     for(let u of [0,4,8,12])for(let i=0;i<3;i++)
       v[u+i]=B[i]*M[u]+B[4+i]*M[u+1]+B[8+i]*M[u+2]+(u===12?B[i+12]:0);
     return v
   }
   function limb(i,sign){
     let u=weight*sign,ph=step+(sign<0?Math.PI:0),lift=cap(Math.cos(ph));
     let thigh=turn(modify(I,sign*-.135,.759,0),0,-.60*Math.sin(ph)+.06),
         leg=turn(modify(thigh,0,-.375,0),0,-.18-.75*lift),
         foot=turn(modify(leg,0,-.25,0),0,.12+.60*Math.sin(ph)+.48*lift);
     foot[13]=.14+Math.max(0,lift*.148);
     const knee=.18+.17*lift-.05*Math.abs(Math.sin(ph));leg[13]=lerp(leg[13],foot[13]+knee,.52);
     for(let [n,arr] of [[i,thigh],[i+1,leg],[i+2,foot]])for(let j=0;j<16;j++)a[n*16+j]=lerp(a[n*16+j],arr[j],weight)
   }
   limb(9,1);limb(12,-1);
   for(let i=0;i<17;i++){
      let mat=a.subarray(i*16,i*16+16);
      // Draw the weapon inline with the corridor. Rotate the entire arm at the
      // shoulder, never the blade alone. Unfold only after the elbow clears.
      const tuck=tunnel?1-wave(3.19,4.36,X.hero[0]):0;
      if(tuck>0&&(i>=3&&i<=5||i===15)){
         let reach=frameAt(-.241+.082*tuck,1.413,-.211,.75*tuck);
         reach=modify(reach,.241,-1.413,.211);
         mat.set(relative(reach,mat))
      }
      if(tuck>0&&i>=6&&i<=8)mat[12]-=.205*tuck;
      
      if(i===1||i===2||i===0||i>=3&&i<=8||i===15){
       let shift=turn(I,1,weight*.092*side*(1-tuck));
       if(i>=3&&i<=8||i===15){
         const sideId=i>=6&&i<=8?6:3,sign=sideId===6?-1:1,angle=.31*side*weight*sign;
         let arm=frameAt(0,1.41,0,0,angle);
         arm=modify(arm,0,-1.41,0);
         shift=relative(shift,arm)
       }
       mat.set(relative(shift,mat))
      }
      mat.set(relative(base,mat))
   }
   hero(a,false,X.t*4,back?.62*(1-wave(.24,1.1,X.drift)):tunnel?-.55*(1-wave(3.19,4.36,X.hero[0])):0)
 }
 function tallLamp(x,z,scale=1){
   const m=modify(I,x,0,z,scale,scale,scale);
   for(const [y,w,h,c] of [[.115,.79,.23,0x234151],[.267,.62,.087,0x556a71],[.85,.33,1.14,0x183039],[1.4,.53,.08,0x9e7951],[1.48,.72,.116,0x344b57],[1.8,.36,.56,0xf5cb88],[2.08,.72,.1,0x96794e],[2.179,.85,.12,0x224150],[2.28,.53,.12,0x355361],[2.39,.28,.1,0x273e47]]){
     box(m,c,0,y,0,w,h,w,c===0xf5cb88?3:0)
   }
   for(let a of [-1,1])for(let b of [-1,1])box(m,0x342d2a,a*.22,1.79,b*.22,.052,.57,.052);
   draw(gem,modify(m,0,2.57,0,.08,.19,.08),0xffca7f,3)
 }
 function blockWall(rect,height,half){
   const [x0,x1,z0,z1]=rect,cx=(x0+x1)*.5,cz=(z0+z1)*.5,w=x1-x0,d=z1-z0;
   const h=half?.115:height;
   box(I,0x152b3b,cx,h*.47,cz,w*.995,h*.935,d*.995);
   if(!half){
    const rows=Math.max(2,Math.round(h/.41)),tile=h/rows;
    for(let j=0;j<rows;j++){
     const tint=[0x223c4b,0x304856,0x2a434e,0x243c4c,0x213641];
     for(let k of [-1,1]){
       for(let a=0,x=x0;x<x1-.01;a++){
         const n=Math.min(x1-x,a===0&&j%2?.598:1.20);
         box(I,tint[(j+a*3)%5],x+n/2,(j+.5)*tile,cz+k*(d/2-.02),Math.max(.01,n-.016),tile-.019,.04);x+=n
       }
       for(let a=0,z=z0;z<z1-.01;a++){
         const n=Math.min(z1-z,a===0&&j%2?.56:1.13);
         box(I,tint[(j*2+a)%5],cx+k*(w/2-.027),(j+.5)*tile,z+n/2,.05,tile-.018,Math.max(.01,n-.017));z+=n
       }
     }
    }
   }
   box(I,0x152d36,cx,h+.005,cz,w,.09,d);
   for(let j of [-1,1]){
     box(I,0xa28e61,cx,h+.057,cz+j*(d*.5-.084),w-.095,.018,.055);
     box(I,0x7f8058,cx+j*(w*.5-.084),h+.058,cz,.055,.018,d-.116)
   }
   const cols=Math.ceil((w-.31)/1.025),rows=Math.ceil((d-.31)/.904),
      sw=(w-.32)/cols,sd=(d-.32)/rows;
   for(let x=0;x<cols;x++)for(let y=0;y<rows;y++){
    const salt=(11*x+7*y)%7;
    box(I,[0x334655,0x365365,0x284354,0x2c4354,0x344b54,0x3a5360,0x344750][salt],
     x0+.16+sw*(x+.5),h+.064+.009*(salt%4),z0+.16+sd*(y+.5),sw-.02,.089,sd-.02)
   }
   for(let x of [x0+.226,x1-.226])for(let z of [z0+.226,z1-.226]){
     box(I,0x50636a,x,h+.131,z,.35,.081,.35);
     box(I,0xb69a5f,x,h+.177,z,.203,.026,.203);
     if(!half)draw(gem,modify(I,x,h+.249,z,.092,.148,.092),0x82ced2,3)
   }
 }
 function compose(q,cutaway){
  const bins=[[],[],[],[]];
  baking=(ar,m,c,kind)=>{
   const out=bins[kind],t=[(c>>16&255)/255,(c>>8&255)/255,(c&255)/255];
   for(let j=0;j<ar.length;j+=6){
    for(let i=0;i<3;i++)out.push(ar[j]*m[i]+ar[j+1]*m[i+4]+ar[j+2]*m[i+8]+m[i+12]);
    for(let i=0;i<3;i++)out.push(t[i]*ar[j+i+3])
   }
  };
  const plaza=0x244052;
  box(I,plaza,0,-.128,-1.7,26,.25,22,1);
  for(let x of [-10,10])for(let v of [0,.13])box(I,0x786d4d,x+v,.007,-2,.024,.012,17);
  for(let z of [-10,6])for(let v of [0,.13])box(I,0x786d4d,0,.007,z+v,20,.012,.024);
  for(let x of [-10.6,10.6]){
    for(let z of [-8,-4,0,4])tallLamp(x,z,1.16);
    for(let z of [-6,-2,2]){box(I,0x2a4250,x,.48,z,.22,.96,3.6);box(I,0x746549,x,1.01,z,.26,.062,3.6)}
  }
  for(let x=-8;x<=8;x+=4){
   tallLamp(x,-10.68);tallLamp(x,6.72,.9)
  }
  for(let z of [-10.71,6.72]){
    box(I,0x19344a,0,.18,z,20,.36,.3);
    box(I,0x385567,0,.912,z,20,.12,.25);
    for(let j=-10;j<=10;j+=.5)box(I,0x253946,j,.6,z,.12,.62,.12)
  }
  for(let j=0;j<q.obs.length;j++)blockWall(q.obs[j],q.id===4?2.18:q.id===3?2.57:2.02,cutaway&&q.id===4&&j===1);
  q.obs.forEach((r,i)=>seal(r,q.id===4?2.18:q.id===3?2.57:2.02,cutaway&&q.id===4&&i===1,!!q.wall));
  baking=null;return bins.map(row=>new Float32Array(row))
 }
