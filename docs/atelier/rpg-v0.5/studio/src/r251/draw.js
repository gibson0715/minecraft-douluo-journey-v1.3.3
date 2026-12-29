
 let baseGeometry=null,staticStage=null;
 function cameraFor(q,mode,orbit=0){
  const k=q.id,wall=q.wall,side=k===3,tunnel=k===4,depth=wall?wall.leg:0;
  let centre=side?[1.85*q.sgn,.4,-.1]:[0,.28,wall?-.5*depth+.15:0];
  let distance=wall?18.4:side?16.05:15.85,tilt=wall?68:side?62:51,yaw=0,fov=36;
  if(mode===1){tilt=89.93;distance=wall?20.16:side?17.8:16.31;fov=36.2}
  if(mode===2){
   if(side){centre=[5.0*q.sgn,1.01,.64];distance=7.85;tilt=37;yaw=-32*q.sgn}
   else if(tunnel){centre=[1.39,.7,0];distance=5.21;tilt=26;yaw=0}
   else {centre=[2.15,.98,-1.29];distance=12.65;tilt=47;yaw=31}
  }
  if(mode===3){
   centre=tunnel?[.05,.75,0]:side?[5.37*q.sgn,1.19,1.06]:[6,.96,-.45];
   distance=tunnel?12.86:side?8.2:5.81;tilt=tunnel?17:side?33:26;yaw=tunnel?0:side?-28*q.sgn:52
  }
  yaw=yaw*Math.PI/180+orbit;tilt=tilt*Math.PI/180;
  const c=Math.cos(tilt)*distance;
  const eye=[centre[0]+Math.sin(yaw)*c,centre[1]+distance*Math.sin(tilt),centre[2]+Math.cos(yaw)*c],f=norm(sub(centre,eye)),r=norm(cross(f,[0,1,0])),u=cross(r,f);
  fovScale=1/Math.tan(fov*Math.PI/360);viewEye=eye;viewRight=r;viewUp=u;
  g.uniform3fv(loc.eye,eye);g.uniform3fv(loc.front,f);g.uniform3fv(loc.rightward,r);g.uniform3fv(loc.upward,u);g.uniform1f(loc.invtan,fovScale);
  return [...eye,...f,fov]
 }
 const lines=g.createBuffer();
 function pathways(q,X,debug){
   const all=[],{route}=q;
   const v=(a,y,rgb,alpha)=>[a[0],y,a[1],...rgb,alpha];
   function ribbon(a,b,w,rgb,alpha,y=.028){
     const l=gap(a,b);if(l<.0001)return;
     const dx=(a[1]-b[1])/l*w,dz=(b[0]-a[0])/l*w;
     const m=(p,s)=>v([p[0]+dx*s,p[1]+dz*s],y,rgb,alpha);
     let aa=m(a,1),ab=m(a,-1),ba=m(b,1),bb=m(b,-1);
     all.push(...aa,...ab,...bb,...aa,...bb,...ba)
   }
   function thin(s,e,w,c,alpha,level){
     let last=route.at(s);
     for(let x of route.sums.slice(1))if(x>s&&x<e){let goal=route.at(x);ribbon(last,goal,w,c,alpha,level);last=goal}
     ribbon(last,route.at(e),w,c,alpha,level)
   }
   function whirl(p,r,c,opacity,width,y=.016){
     let a=[p[0]+r,p[1]];
     for(let i=1;i<=48;i++){
       const v=i*Math.PI/24,b=[p[0]+Math.cos(v)*r,p[1]+Math.sin(v)*r];
       ribbon(a,b,width,c,opacity,y);a=b
     }
   }
   const light=[1,.697,.40],pale=[1,.925,.682],red=[1,.083,.042],azure=[.19,.91,.834],start=route.p[0];
   if(debug){
     for(let a=0;a<route.total;a+=.35)thin(a,Math.min(a+.16,route.total),.012,azure,.34,.018);
     for(let p of route.p)whirl(p,.105,azure,.58,.016,.023)
   }
   if(X.classic&&!q.far&&X.lineEnd>X.lineStart){
     const s=X.s,e=X.lead,level=.038;
     const lit=cap((e-s)*.93);
     thin(s,e,.145,red,.055*lit,level);thin(s,e,.076,[1,.38,.06],.132*lit,level+.002);
     thin(s,e,.031,light,.57*lit,level+.004);thin(s,e,.011,pale,.93*lit,level+.005);
     for(let k=0;k<6;k++){
       const h=(X.t*.045+k/6)%1,p=lerp(s,e,h);
       thin(p,Math.min(e,p+.31),.025,pale,.87*lit,level+.02)
     }
     const f=route.at(e);
     whirl(f,.087,light,.8*lit,.022,.049);
     draw(gem,modify(I,f[0],.066,f[1],.079,.11,.079),0xffdf98,3)
   }
   if(X.t<24){
     const h=1-wave(8,24,X.t);
     whirl(start,.325+.012*X.t,light,.62*h,.016);
     whirl(start,.506+.023*X.t,red,.34*h,.013)
   }
   if(X.visible){
     const p=X.point,s=X.r/.78,u=.063+.072*Math.sin(X.t*.184);
     whirl(p,s*.699,[1,.19,.048],.25,.014*s,.024);
     whirl(p,s*.531,[1,.16,.036],.12,.044*s,.024);
     for(let k=0;k<10;k++){
       const a=2*Math.PI*(k/10)+X.turn*2,r=s*(.64+.092*Math.sin(X.t*.15+k));
       const px=p[0]+Math.cos(a)*r,pz=p[1]+Math.sin(a)*r;
       draw(gem,modify(I,px,X.y+(.08+u)*s*Math.sin(3*a+X.t*.08),pz,.017*s,.048*s,.017*s),k%2?0xffb080:0xf45a4c,3)
     }
   }
   if(X.classic&&X.dash>0){
     const v=X.dash,p=X.point;
     for(let k=0;k<7;k++){
       const m=frameAt(p[0],X.y,p[1],k*2.5,Math.PI*.21*Math.sin(k*43),.16*k);
       draw(gem,modify(m,0,0,0,.024*v,(.35+.32*Math.cos(13*k))*v,.024*v),k%2?0xff6829:0xffe6ae,3)
     }
     whirl(p,.17+.38*v,light,.69*v,.015,.079)
   }
   if(all.length){
     g.enable(g.BLEND);g.depthMask(false);g.blendFunc(g.SRC_ALPHA,g.ONE);
     g.bindBuffer(g.ARRAY_BUFFER,lines);g.bufferData(g.ARRAY_BUFFER,new Float32Array(all),g.DYNAMIC_DRAW);
     g.vertexAttribPointer(pos,3,g.FLOAT,false,28,0);g.vertexAttribPointer(rgb,4,g.FLOAT,false,28,12);
     g.uniform3f(loc.tint,1,1,1);g.uniform1i(loc.kind,2);g.uniformMatrix4fv(loc.model,false,I);
     g.drawArrays(g.TRIANGLES,0,all.length/7);
     g.depthMask(true);g.disable(g.BLEND)
   }
 }
 return (q,t,cam,debug,orbit=0,classic=false)=>{
   const X=sample(q,t,classic),cut=q.id===4&&cam!==1;
   const s=q.id+'_'+q.sgn+'_'+q.route.total+'_'+cut;
   if(s!==staticStage){
    if(baseGeometry)for(let a of baseGeometry){if(buffers.has(a))g.deleteBuffer(buffers.get(a));buffers.delete(a)}
    baseGeometry=compose(q,cut);staticStage=s
   }
   g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
   X.camera=cameraFor(q,cam,orbit);
   const hub=[X.point[0],X.y,X.point[1]];
   g.uniform3fv(loc.ringPoint,X.visible||X.dash>0?hub:[0,-100,0]);g.uniform3fv(loc.foot,[X.hero[0],0,X.hero[1]]);
   baseGeometry.forEach((v,i)=>draw(v,I,0xffffff,i));
   if(window.verifyMesh){
    const spans=[Infinity,-Infinity];let collision=0,clips={};
    baking=(ar,m,c,k)=>{
     for(let a=0;a<ar.length;a+=6){
       let x=m[0]*ar[a]+m[4]*ar[a+1]+m[8]*ar[a+2]+m[12];
       let z=m[2]*ar[a]+m[6]*ar[a+1]+m[10]*ar[a+2]+m[14];
       if(x<=2.5){spans[0]=Math.min(spans[0],z);spans[1]=Math.max(spans[1],z)}
       if(clearAt(q,[x,z])===0){collision++;let id=mesh.find(v=>v.v===ar)?.n??"base";clips[id]=[x,m[1]*ar[a]+m[5]*ar[a+1]+m[9]*ar[a+2]+m[13],z]}
     }
    };
    person(X,q.id===4,q.id===3);baking=null;X.bodyCross=collision;X.clips=clips;X.spans=spans;
   }
   person(X,q.id===4,q.id===3);pathways(q,X,debug);
   if(!X.classic)guideLight(q,X);
   if(X.visible)drawSigil({turn:X.turn,radius:X.r,tone:5,hub,pulse:.125,glow:1,style:X.classic?3:4,small:X.classic?0:X.narrow,fold:X.cone,t:X.stamp});
   X.cut=cut;X.gl=g.getError();return X
 }
}
