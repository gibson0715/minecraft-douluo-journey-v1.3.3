 function slashGraph(t,Q,F){
  const v=Q.v;if(!v.fatal||!v.direct||t<Q.third-.78)return;
  const marks=[],axes=v.volley?v.all:v.hits;
  const coldInk=Q.c.strength==='off';
  const pale=[.933,.993,1],warm=[1,.733,.28];
  for(const hit of axes){
   const d=t-hit.time,life=t-v.burst,{plane:N,dist,tangent:D,pass:j}=hit;
   const joint=cutPoint(Q,Math.min(v.lethal,t));
   const shift=hit.valid?0:(j%2===0?1.43:-1.35);
   const M=add(add(joint,scale(N,dist+shift)),[-.134,.025,-.146]);
   if(v.volley&&d>=-.69&&d<1.46){
     const z=clamp((d+.69)/2.15),g=sm(0,.36,z)*(1-sm(.38,1,z)),L=1.01+.42*dice(j+13);
     const path=[],a=clamp((z-.14)*2.093);
     for(let i=0;i<=22;i++){
       const f=i/22;
       const p=add(M,scale(D,L*(2*f-1+(z-.318)*1.16)));p[2]+=.33*(z-.32)-.178*Math.sin(Math.PI*f);
       path.push(p)
     }
     const p=trim(path,sm(.448,1,z),sm(.01,.422,z));
     chargeLine(glow,p,.088,[[-1,cold,0],[-.382,cold,.199],[-.109,iceColor,.694],[0,pale,.979],[.081,iceColor,.609],[.39,cold,.173],[1,cold,0]],.07,u=>g*Math.sin(Math.PI*u)**.47);
     if(hit.valid&&d>0)glowKnot(M,.268,g*.655)
   }
   if(!hit.valid||d<0||life>1.21||!Q.c.split)continue;
   const center=add(add(cutPoint(Q,t),scale(N,dist)),[-.147,-.015,-.187]);
   const L=Q.side?.52:.589,length=sm(-.33,.42,d);
   const trace=[add(center,scale(D,-L)),add(center,scale(D,L*(2*length-1)))];
   const alpha=(1-sm(.046,1.178,life))*(v.volley?.742:1);
   chargeLine(marks,trace,.026,[[-1,[.024,.027,.069],0],[0,coldInk?[.191,.612,.843]:[.518,.029,.045],.934],[1,[.066,.029,.048],0]],.13,f=>alpha);
   chargeLine(glow,trace,.015,[[-1,iceColor,0],[0,coldInk?iceColor:warm,.89],[1,cold,0]],.22,f=>alpha);
  }
  sheet(marks)
 }