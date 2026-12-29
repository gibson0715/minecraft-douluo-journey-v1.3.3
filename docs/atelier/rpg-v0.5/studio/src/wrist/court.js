
 let viewEye,viewRight,viewUp,fovScale;
 const v3=(x,y,z)=>[x,y,z];
 function turn(m,axis,r){
  const a=m.slice(),p=(axis+1)%3*4,q=(axis+2)%3*4,c=Math.cos(r),s=Math.sin(r);
  for(let j=0;j<3;j++){a[p+j]=m[p+j]*c+m[q+j]*s;a[q+j]=-m[p+j]*s+m[q+j]*c}return a
 }
 const frameAt=(x,y,z,ry=0,rx=0,rz=0)=>turn(turn(turn(modify(I,x,y,z),1,ry),0,rx),2,rz);
 const rest=floats(DATA.rest);
   function relative(B,M){
     const v=M.slice();
     for(let u of [0,4,8,12])for(let i=0;i<3;i++)
       v[u+i]=B[i]*M[u]+B[4+i]*M[u+1]+B[8+i]*M[u+2]+(u===12?B[i+12]:0);
     return v
   }
 function tallLamp(x,z,scale=1){
   const m=modify(I,x,0,z,scale,scale,scale);
   for(const [y,w,h,c] of [[.115,.79,.23,0x234151],[.267,.62,.087,0x556a71],[.85,.33,1.14,0x183039],[1.4,.53,.08,0x9e7951],[1.48,.72,.116,0x344b57],[1.8,.36,.56,0xf5cb88],[2.08,.72,.1,0x96794e],[2.179,.85,.12,0x224150],[2.28,.53,.12,0x355361],[2.39,.28,.1,0x273e47]]){
     box(m,c,0,y,0,w,h,w,c===0xf5cb88?3:0)
   }
   for(let a of [-1,1])for(let b of [-1,1])box(m,0x342d2a,a*.22,1.79,b*.22,.052,.57,.052);
   draw(gem,modify(m,0,2.57,0,.08,.19,.08),0xffca7f,3)
 }
