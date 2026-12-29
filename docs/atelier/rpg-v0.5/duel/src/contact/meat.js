
const contactScene={};
for(let m of ['flesh','iron','air','evade']){
 const q=scene({result:'normal',part:'left',finish:'live',field:'solo',stage:'front',strength:'soft',avoid:m==='evade'?'two':'no'});
 q.mat=m;q.poss=m==='air'?[]:m==='evade'?[4]:HT;contactScene[m]=q
}
const STICK=[1.1,1.4,1.8];
function localT(t,S,tune){
 const h=S.poss.filter(a=>t>=a).at(-1);
 if(h===undefined||!tune)return t;
 const a=t-h,end=6.3;
 if(a>end)return t;
 const L=tune===1?2:STICK[HT.indexOf(h)]*(S.mat==='iron'?.86:1),e=tune===2?.035:0;
 if(a<L)return h+a*e;
 const x=(a-L)/(end-L);
 return t-(1-e)*(1-x)*(1-x)*(L*(1+2*x)+(end-L)*x)
}
function hitRig(t,S,tune){
 const lt=localT(t,S,tune),q=aero(lt,S);
 const v=S.poss.filter(a=>t>=a).at(-1);
 if(t!==lt){
  const base=aero(t,S).dat;
  for(let j of [0,9,10,11,12,13,14])q.dat.set(base.subarray(j*16,j*16+16),j*16)
 }
 if(tune===2&&v!==undefined&&t-v<5){
   let a=t-v,j=HT.indexOf(v),p=STICK[j]*(S.mat==='iron'?.86:1),x=bell(a,0,.68,p+1.55);
   let b=Math.max(0,a-p),spring=Math.sin(b*3.2)*Math.exp(-2*b);
   const hard=S.mat==='iron';
   let shift=scale(q.axis,x*(hard?-.075:.031));
   const socket=q.dat.subarray(240,256),sw=hard?.098:.023;
   const h=add(q.g,shift);
   for(const joint of [4,5,15]){
     let m=q.dat.subarray(joint*16,joint*16+16);m.set(add(pos(m),scale(shift,joint===4?.45:1)),12);
   }
   let u=rotateV(q.axis,[1,0,0],(hard?-1:1)*([1,-1,1][j])*(x*sw+spring*.046));
   socket.set(align(socket,u));q.g=h;q.axis=u;q.tip=add(h,scale(u,1.57))
 }
 return q
}
function bodyAt(t,S,tune){
 const lt=localT(t,S,tune);
 if(S.mat==='air'){
   const b=body(0,S);b.p[0]=1.65;return b
 }
 const b=body(lt,S);
 const v=S.poss.filter(a=>t>=a).at(-1);
 if(tune===2&&v!==undefined){
   const j=HT.indexOf(v),a=t-v,F=bell(a,0,.78,2.8)*(S.mat==='iron'?.37:1);
   b.pitch+=[.075,.113,-.133][j]*F;b.yaw+=[.167,.068,-.046][j]*F;b.roll+=[-.056,-.121,.11][j]*F
 }
 return b
}
