
 // Intersect the posed training dummy's actual triangles at the first
 // supported pose. Open cut edges are capped once, not on every redraw.
 let shardSet=null,shardFor=null;
 function disposePieces(){
  if(shardSet)for(let part of shardSet){let v=buffers.get(part.mesh);if(v)g.deleteBuffer(v);buffers.delete(part.mesh)}
  shardSet=null;shardFor=null
 }
 function fragment(src,plane,bias,above,inside){
   const aboveSign=above?1:-1;
   const out=[],cap=[];
   for(let k=0;k<src.length;k+=3){
    const tri=src.slice(k,k+3),s=[];
    for(let j=0;j<3;j++){
      const p=tri[j],q=tri[(j+1)%3],a=aboveSign*(dot(plane,p)-bias),b=aboveSign*(dot(plane,q)-bias);
      if(a>=0)s.push(p);
      if((a>=0)!==(b>=0)){
       const r=mv(p,q,a/(a-b));s.push(r);cap.push([...r.slice(0,3),...inside])
      }
    }
    for(let j=1;j+1<s.length;j++)out.push(s[0],s[j],s[j+1])
   }
   if(cap.length>2){
     const center=[0,1,2].map(j=>cap.reduce((v,h)=>v+h[j],0)/cap.length);
     const x=norm(cross(plane,Math.abs(plane[0])>.9?[0,1,0]:[1,0,0])),y=cross(x,plane);
     const arg=a=>{const b=sub(a.slice(0,3),center);return Math.atan2(dot(b,y),dot(b,x))};
     cap.sort((a,b)=>arg(a)-arg(b));
     for(let i=0;i<cap.length;i++)out.push([...center,...inside],cap[i],cap[(i+1)%cap.length]);
   }
   return out
 }
 function partition(Q){
  const v=Q.v;
  const target=body(v.floorStart,Q),M=target.p;
  const col=Q.c.strength==='off'?[.099,.155,.208]:[.397,.032,.047];
  const hard=v.strong||!v.direct,raw=[];
  const toModel=(ar,m,c)=>{
   const tri=[];
   for(let i=0;i<ar.length;i+=6)tri.push([...[0,1,2].map(j=>m[12+j]+ar[i]*m[j]+ar[i+1]*m[j+4]+ar[i+2]*m[j+8]),(c>>16&255)/255,(c>>8&255)/255,(c&255)/255]);
   raw.push(tri)
  };
  gather=toModel;
  try{spar(target,0,-1)}finally{gather=null}
  const c1=v.direct?norm(Q.side?[.13,1,.06]:[.604,.706,.369]):norm([.446,1,-.393]),c2=norm([1,-.264,.308]),c3=norm([-.26,-.257,1]);
  const center=add(M,[0,1.001,0]);
  const parts=[];
  for(const side of [-1,1]){
    const primary=raw.map(tri=>fragment(tri,c1,dot(c1,center),side>0,col)).filter(tri=>tri.length);
    if(!hard)parts.push({tri:primary,axis:scale(c1,side),side,ix:parts.length});
    else for(const section of [-1,1]){
      let axis=side===1?c2:c3,where=add(center,[0,side*.34,0]);
      let temp=primary.map(tri=>fragment(tri,axis,dot(axis,where),section>0,col)).filter(tri=>tri.length);
      if(temp.length)parts.push({tri:temp,axis:norm(add(scale(c1,side),scale(axis,section))),side,ix:parts.length})
    }
  }
 
  if(hard&&v.direct){
   // Four primary sectors, then eight local cuts. Weight pieces around
   // the original slash plane, split the widest remaining cluster first.
   const span=o=>{
     const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
     let ct=0;
     for(let tri of o.tri)for(let vertex of tri){
      for(let j=0;j<3;j++){lo[j]=Math.min(lo[j],vertex[j]);hi[j]=Math.max(hi[j],vertex[j])}
      ct++
     }
     const center0=mv(lo,hi,.5),near=Math.abs(dot(c1,sub(center0,center)));
     const size=sub(hi,lo),priority=size[0]*size[1]*size[2]*(1.42-Math.min(.83,near));
     return{size,center0,priority,ct}
   };
   for(let count=0;count<8;count++){
     const rank=parts.map((part,i)=>({part,i,...span(part)})).sort((a,b)=>b.priority-a.priority||a.i-b.i);
     const {part,i,size,center0}=rank[0],pick=size.indexOf(Math.max(...size)),tmp=[.228*Math.sin(count*1.77),.239*Math.cos(count*3.282),.198*Math.sin(count*1.82+.812)];
     tmp[pick]=1;
     const dir=norm(tmp),h=dot(dir,center0)+.042*size[pick]*Math.sin(count*2.506);
     const sliced=[-1,1].map(sign=>{
      let tri=part.tri.map(pts=>fragment(pts,dir,h,sign>0,col)).filter(v=>v.length);
      return {tri,axis:norm(add(part.axis,scale(dir,sign*.864))),side:part.side,ix:0}
     });
     if(sliced.some(r=>!r.tri.length))break;
     parts.splice(i,1,...sliced)
   }
   parts.forEach((part,j)=>part.ix=j)
  }
  debugParts=parts.length;
 return parts.map(o=>{
   const vert=o.tri.flat(),mid=[0,1,2].map(i=>vert.reduce((n,V)=>n+V[i],0)/vert.length);
   const arr=new Float32Array(vert.flatMap(V=>[...sub(V.slice(0,3),mid),...V.slice(3)]));
   let radius=0;
   for(let j=0;j<arr.length;j+=6)radius=Math.max(radius,Math.hypot(arr[j],arr[j+1],arr[j+2]));
   return {mesh:arr,p:mid,axis:o.axis,id:o.ix,side:o.side,radius}
  })
 }
 function originOf(Q){
  return add(body(Q.v.floorStart,Q).p,[0,1,0]);
 }
 function electric(from,to,age,id,w=.026,bright=true){
  let last=from,angle=Math.floor(age*2.6)+id*19;
  for(let k=1;k<=7;k++){
   let f=k/7;
   const next=add(mv(from,to,f),scale([Math.cos(36*k+angle*.54),Math.cos(k*42+angle*2.587),Math.sin(k*23+angle)],.081*Math.sin(Math.PI*f)));
   if(bright)seg(last,next,w,w,0x419fea);
   seg(add(last,[-.005,.003,0]),add(next,[-.005,.003,0]),w*.524,w*.584,0xc8fcff);
   last=next
  }
 }
 function scatter(t,q,F){
   const v=q.v,hard=v.strong||!v.direct,life=t-v.burst;
   if(!F.active)return;
   const o=originOf(q);
   const spark=['shock','charged'].includes(v.source);
   const fire=v.source==='burn',toxin=v.source==='toxin',ice=v.source==='frost';
   if(life<0)return;
   if(v.source==='shock'&&life<5){
    const z=clamp(life/5),m=modify(I,...o);
    draw(gem,modify(m,0,0,0,.34*(1-z),.708*(1-z),.411*(1-z)),0xe0feff,3);
    for(let j=0;j<7;j++){let a=j*2.41;electric(o,add(o,scale([Math.cos(a),.707*Math.sin(a*1.6),Math.sin(a)],.64+z*.9)),life,j,.046*(1-z))}
   }
   const piecesOn=F.details;
   if(piecesOn){
    const key=q.c.strength==='off'?0:1;
    if(shardFor!==q||piecesShade!==key){
     disposePieces();shardSet=partition(q);shardFor=q;piecesShade=key
    }
    for(let piece of shardSet){
     const j=piece.id,f=clamp(life/10),m=sm(0,hard?2.98:4.72,life),fall=sm(hard?1.3:.35,9.15,life),
           twist=sm(0,7.51,life),fade=1-sm(hard?5.7:4.16,10.77,life);
     const asc=(hard?.333:.108)*Math.sin(f*Math.PI);
     const loc=add(add(piece.p,scale(piece.axis,m*(hard?(v.direct?.735:.61):.266))),[piece.side*m*(hard?.156:.061),asc+fall*(fire?.56:-.69),m*.215]);
     const u=poseAt(loc,(.525+(j%5)*.252)*twist*piece.side,twist*.38*Math.cos(j*11),-piece.side*twist*(hard?.714:.321));
     let minY=Infinity;for(let k=0;k<piece.mesh.length;k+=6)minY=Math.min(minY,fade*(piece.mesh[k]*u[1]+piece.mesh[k+1]*u[5]+piece.mesh[k+2]*u[9]));
     u[13]=Math.max(loc[1],.014-minY);
     const ink=spark?life<.57?0xa8e2ff:0x69585a:fire?0xa4401a:toxin?0x8bc064:ice?0xa6deff:0xffe9e8;
     if(fade>.007)draw(piece.mesh,modify(u,0,0,0,fade,fade,fade),ink);
     if(spark&&fade>.013){const p=[u[12],u[13],u[14]];electric(add(p,[.074,.254*fade,0]),add(p,scale(piece.axis,-.495*fade)),life,j+45,.031*fade)}
    }
   }
   if(!piecesOn&&life<6){
    const st=body(v.floorStart,q);st.roll-=.497*sm(0,5,life);st.fold=.74*sm(0,3,life);
    const a=1-sm(1.25,5.8,life);
    gather=(pts,m,c,k)=>{const copy=m.slice();for(let j=0;j<3;j++){
      copy[12+j]=mix(st.p[j],copy[12+j],a);
      for(let n=0;n<3;n++)copy[4*n+j]*=a}
      const back=gather;gather=null;if(a>.005)draw(pts,copy,c,k);gather=back};
    try{spar(st,0,-1)}finally{gather=null}
   }
   for(let n=0;n<(hard?20:8);n++){
     const A=2.4*n+.25,span=5.9+n%5*.83,f=clamp(life/span),r=.25+Math.sin(n*36.6)*.12;
     if(f===1)continue;
     const delta=[Math.cos(A),.31+Math.sin(n*2.8)*.74,Math.sin(A)];
     const dir=scale(delta,(hard?.39:.126)+r*4*f);
     const tip=add(o,dir);tip[1]=Math.max(.015,tip[1]-f*f*(fire?-1.21:1.89));
     if(toxin)tip[1]+=.466*Math.sin(3*f+n);
     const hue=spark?n%2?0x4fc6ff:0xc0f9fa:fire?n%2?0xff8933:0xffdb67:toxin?0xbacf5c:ice?0x79d8ed:n%2?0xabccea:0xffcd80;
     const rr=(.023+n%4*.016)*(1-f*f),m=poseAt(tip,A+f*7,1-n+f*1.8,3.24*f+n);
     if(piecesOn&&n%4===1)box(m,spark?0x231e2b:0x654540,0,0,0,rr,rr*1.61,rr*1.016);
     else draw(gem,modify(m,0,0,0,rr*.57,rr*(ice?2.76:1.39),rr*.77),hue,3)
   }
   if(spark&&life<7)for(let j=0;j<3;j++){const a=j*2.05;electric(add(o,[0,-.94,0]),add(o,[(.8+life*.074)*Math.cos(a),-.976,(.85+life*.075)*Math.sin(a)]),life,j+71,.023*(1-life/7))}
 }
 let piecesShade=-1;


 // Coherent sheets, stretched ligaments, tumbling globs and splashes share
 // one deterministic flight per contact. No camera coordinates enter the path.
 function bladeBlood(t,Q,verts){
   if(Q.c.strength==='off')return;
   const full=Q.c.strength==='full';
   const rand=k=>{const j=Math.sin(k*81.271+3.114)*25387.23817;return j-Math.floor(j)};
   const amp=full?1:.626;
   function strip1(axis,normal,width,C,alpha,x,rim){
     const row=(u,c,a)=>[...add(C,scale(normal,width*u)),...c,alpha*a];
     const dark=[.18,.006,.024],edge=[.427,.004,.021],m=[.662,.008,.019],red=[.871,.033,.026];
     const g=clamp((.5+.5*Math.sin(x*14.15+rim*9.31))**4);
     return [row(-1.09,dark,.016),row(-.933,dark,.94),row(-.612,edge,1),row(.037,m,1),row(.461,red,.99),
       row(.574,[.83+g*.162,.045+g*.26,.036+g*.19],1),row(.712,[.678,.015,.036],1),row(.922,edge,.934),row(1.024,dark,.03)]
   }
   function tear(a,b,lateral,r,alpha,j){
     if(len(sub(a,b))<.001||r<.0002||alpha<.008)return;
     const axis=norm(sub(b,a)),right=norm(cross(axis,Math.abs(axis[2])<.945?[0,0,1]:[0,1,0]));
     const up=norm(cross(axis,right)),color=j%3===0?[.71,.016,.044]:[.489,.004,.021];
     const rows=[],bump=.23*Math.sin(j*2.86);
     for(let i=0;i<=5;i++){
       const f=[0,.21,.53,.77,.927,1][i],w=r*[0,.29,.79,1,.69,0][i],row=[];
       const M=add(mv(a,b,f),scale(lateral,r*bump*4*f*(1-f)));
       for(let h=0;h<=6;h++){
         const phi=h*Math.PI/3+j,pt=add(M,add(scale(up,w*Math.cos(phi)),scale(right,w*Math.sin(phi))));
         const k=.86+.47*Math.cos(phi),gloss=h===3&&i===3?.34:0;
         row.push([...pt,...color.map((v,a)=>v*k+gloss*(a?.4:.92)),alpha])
       }rows.push(row)
     }
     strip(verts,rows)
   }
   function pool(pt,r,life,key,thin=false){
    if(life<0||life>=60)return;
    const fade=(1-sm(19,60,life))*(thin?.785:.972),R=r*(.34+.75*sm(0,1.16,life));
    const K=thin?8:15;
    function ray(j,n){
      const ang=2*Math.PI*j/K,dr=(.713+.571*rand(j%K+key*2.173))*n*R;
      return [pt[0]+dr*Math.cos(ang),.009+key%4*.0006,pt[2]+dr*.684*Math.sin(ang)+dr*.27*Math.cos(ang),n?.299:.578,.012,.021,fade]
    }
    for(let h=0;h<K;h++)verts.push(...ray(0,0),...ray(h,1),...ray(h+1,1));
   }
   for(const [at,p] of contacts(t,Q)){
    const second=at===13,third=at===Q.third;
    const grade=second?Q.c.result:third?Q.c.final:'normal',hard=grade!=='normal',brk=grade==='break'||grade==='both',fin=third&&Q.v.fatal&&Q.v.direct,
    separate=fin&&Q.v.strong,age0=t-at,delay=separate?Q.v.burst-at:brk?.896:0,age=age0-delay;
    const N0=second?[-.505,.807,.385]:third?Q.side?[.73,.088,.55]:[.618,-.76,.266]:[Q.turn*.66,.183,.808];
    const U=norm(N0),V=norm(cross(U,[0,0,1])),W=norm(cross(V,U));
    const origin=separate&&age>=0?add(originOf(Q),[-.19,-.015,-.176]):add(p,[-.238,.015,-.188]);
    function world(a,b,c){return add(origin,add(scale(U,a),add(scale(V,b),scale(W,c))))}
    if(age<0){
      let shrink=1-sm(0,delay,age0);
      let o=fin?add(body(t,Q).p,[-.224,1,-.237]):origin;
      let r=.035+.075*shrink;
      for(let j=0;j<6;j++){
       let a=2*Math.PI*j/6;
       let rad=add(scale(V,Math.cos(a)),scale(U,Math.sin(a)));
       tear(add(o,scale(rad,r*3.6)),add(o,scale(rad,r*.61)),U,r*.329,.951,j)
      }
      continue;
    }
    const force=hard?(brk?1.036:1)*(separate?1.09:1):.565;
    const liquid=hard?brk?5.72:4.31:2.82;
    const f=clamp(age/liquid),fade=1-sm(.585,1,f),strike=sm(-.19,brk?1.89:1.25,age),A=amp*force;
    if(fade>.001){
      // A broad surface folds into three irregular lobes before detaching.
      const count=hard?(full?10:6):3;
      for(let j=0;j<count;j++){
       const r=rand(j*3.37+at),core=j<3,reverse=hard&&(j===2||j===5||j===9||j===11);
       const hue=rand(j+13.751),tilt=core?[.24,-.259,.51][j]:-.97+1.97*r;
       const depth=core?[-.25,-.44,-.03][j]:-.634+.721*rand(j*7.22+2);
       const length=(reverse?-1:1)*(core?[1.279,.894,.671][j]:.295+.936*r)*A;
       const width=A*(core?[.214,.173,.101][j]:.006+.0262*rand(j+51.64))*(hard?1:.443);
       const rows=[],total=core?32:15;
       for(let i=0;i<=total;i++){
        const x=i/total,bend=.683*Math.sin(x*2.061)*tilt;
        const dx=length*(.126+.806*strike+.27*f)*x+length*.24*f;
        const dy=(tilt*x*x*.29+bend)*A*(.18+.84*strike);
        const dz=depth*A*(.128+x*x*.735)*(.46+.626*strike);
        const P=world(dx,dy,dz);
        P[1]=Math.max(.026,P[1]-force*(.14+.43*f)*f*(.542+x*.7));
        const wave=4*x*(1-x),tearFactor=.31+.81*Math.abs(Math.cos(9.04*x+1.552*j-.53*f))**.5;
        const bite=rand(i*.047+j*8.13+at);
        const notch=1-.84*sm(.65,.977,bite)*x-.67*sm(.38,.925,f)*x;
        P[0]+=(bite-.5)*.046*strike;P[1]+=.044*(rand(i+17.31*j)-.35)*strike;
        P[2]+=.097*Math.sin(x*3.712+j)*(1-x);
        const rad=Math.max(.009,notch)*width*Math.pow(Math.max(0,wave),.732)*(.88+.312*Math.sin(j+8*x)+.145*Math.cos(29*x+2.74*j))*tearFactor;
        const Wd=norm(add(scale(V,1.126-.44*x),scale(W,.34*Math.sin(x*4+j))));
        const gap=core?sm(.42,.96,f)*sm(.19,.59,x):sm(.12,.86,f)*sm(.12,.37,x);
        const alpha=fade*(core?1:.87)*(1-.16*f)*(1-gap)*sm(-.07,.025,notch);
        if(i===total-2&&hard){
         const tail=add(P,scale(U,.075*length));
         tear(P,tail,V,.0287*A*(core?1:.54),alpha,j)
        }
        rows.push(strip1(U,Wd,rad*(1-.59*f),P,alpha,x,j))
       }
       strip(verts,rows)
      }
    }
    const count=hard?(full?87:38):6;
    for(let j=0;j<count;j++){
     const seed=j+at*3.87,heavy=hard&&j%7===0;
     const dir=j%5===0?-1:1,L=dir*(.073+rand(seed+3.2)*.423);
     let velocity=add(scale(U,L),add(scale(V,(rand(seed-1.52)-.51)*.465),scale(W,(rand(seed+6.13)-.756)*.452)));
     velocity=scale(velocity,A);velocity[1]+=hard?.107:.055;
     const G=.068+.024*rand(seed+3.823),d=(velocity[1]+Math.sqrt(velocity[1]**2+2*G*origin[1]))/G;
     const l=clamp(age,0,d),end=add(origin,scale(velocity,l));
     end[1]=Math.max(.019,end[1]-.5*G*l*l);
     const r=(heavy?.031+.023*rand(seed+7.83):.006+.022*(rand(seed*.99)**2))*A;
     if(age>=d){if(hard)pool(end,r*2.17,age-d,j,!heavy);continue}
     if(!hard&&age>3)continue;
     const ahead=sub(velocity,[0,G*l,0]);
     const along=heavy?.48:.084+rand(seed+8.47)*.196;
     const pr=add(end,scale(ahead,Math.min(age,along)*-.94));
     tear(pr,end,V,r*sm(-.09,.84,age),hard?.984:fade,j);
     if(heavy&&age<2.34){
      const behind=add(pr,scale(ahead,-.252));
      tear(behind,pr,U,r*.305,.844,j+2)
     }
    }
    if(hard&&age<4.33){
     const p=sm(-.1,2.39,age),fade=1-sm(2,4.33,age);
     for(let j=0;j<(full?71:20);j++){
      const a=rand(j*3.177+at)*6.283185,ux=Math.cos(a),uy=Math.sin(a),sign=ux<-.6?-1:1;
      const r=rand(41.336*j+at)*.94+rand(15.16*j)*.46+.25;
      const pos=world((.38+ux*.72)*r*p*A,uy*r*.584*p*A,(.45-rand(j*8.02))*.47*p);
      pos[1]-=.035*age*age; if(pos[1]<.04)continue;
      const R=(.0045+.018*rand(j+171))*fade*A;
      const D=norm(add(scale(U,ux),scale(V,uy*.71)));
      const tail=sub(pos,scale(D,R*(1.3+rand(j+.78)*3.41)));
      tear(tail,pos,V,R,fade*.99,j)
     }
    }
    if(hard&&age>3.25){
     const landing=add(origin,[.068,-origin[1],.151]);
     pool(landing,.164*A,age-3.25,6);
     for(let h=0;h<6;h++)pool(add(landing,[.16*Math.cos(h*2.41),0,.17*Math.sin(h*2.41)]),.073*A,age-3.53-.075*h,h)
    }
   }
 }
 function edgeFx(t,Q,F){
  const v=Q.v,all=[];
  if(F.marked&&t<v.burst+1.19){
    const a=F.ready?originOf(Q):add(body(t,Q).p,[0,1.03,0]);
    const c=add(a,[-.173,-.019,-.211]);
    if(v.direct){
     const D=Q.side?[.44,-.05,0]:[.367,-.415,.004],p=add(c,D),q=sub(c,D);
     seg(p,q,.037,.049,Q.c.strength==='off'?0xa6dcff:0xeb3c39);
     seg(add(p,[-.019,0,-.024]),add(q,[-.019,0,-.024]),.012,.017,0xffefca);
     if(v.source==='charged')electric(p,q,t,25,.035)
    }
  }
  if(v.fatal&&!v.direct&&t>=Q.third+1.41&&t<v.burst){
   const M=add(body(t,Q).p,[-.036,.946,-.118]),w=sm(Q.third+1.41,v.burst,t);
   for(let j=0;j<6;j++){
    const A=j*2.40+t*.09,origin=add(M,scale([Math.cos(A),Math.sin(2.316*A),Math.sin(A)],.71-.362*w));
    if(v.source==='shock')electric(origin,M,t,j,.025+.008*w);
    else {const r=poseAt(origin,A,0,t*.44);draw(gem,modify(r,0,0,0,.047,.119,.062),v.source==='burn'?0xff8037:v.source==='toxin'?0x9bd145:0xa1dfff,3)}
   }
  }
  if(Q.c.showFrom===undefined||t>=Q.c.showFrom)bladeBlood(t,Q,all);
  sheet(all)
 }

 const channels=[{base:0x762f33,edge:0xb3503c,hem:0xf4be69,ink:0x391e29,mark:0xffc477},
  {base:0x255754,edge:0x338274,hem:0x99dcc2,ink:0x152d36,mark:0x7aede0},
  {base:0x373c60,edge:0x626590,hem:0xc2bae1,ink:0x28263a,mark:0xd2c1ff}];
 function spar(st,id,point){
  const {base,edge,hem,ink,mark}=channels[id],skin=0xd59d77;
  const baseM=modify(I,...st.p),l=st.air;
  const waist=modify(baseM,0,.737-.085*st.fold,0);
  const core=rot(rot(rot(waist,1,st.yaw),0,st.pitch),2,st.roll);
  const head=rot(rot(modify(core,0,.737,0),0,-st.pitch*.35),1,-st.yaw*.33);
  const flash=point>=0&&point<.75;
  for(let sign of [-1,1]){
   const a=sign===1?st.hop:st.step2;
   const high=rot(rot(modify(waist,sign*.133,0,0),0,.07-sign*.165-(l*.89+.4*a)*(sign===1?.65:1.05)),2,sign*(.116+.115*l+.26*st.fold));
   box(high,ink,0,-.179,0,.233,.378,.237);
   const shin=rot(modify(high,0,-.352,0),0,.126+l*.82+.64*a+st.fold*.29);
   box(shin,base,0,-.133,0,.219,.27,.225);box(shin,hem,0,-.055,0,.223,.032,.23);
   const foot=modify(shin,0,-.25,0);
   foot[13]=Math.max(st.p[1]+.132,foot[13]);const floorY=foot[13]-.12;
   if(!l&&a===0)foot[13]=.132;
   const shoe=rot(foot,0,-.168+.138*sign);
   box(shoe,ink,0,-.06,-.049,.238,.137,.331);box(shoe,0xa07654,0,-.114,-.048,.242,.029,.335);
  }
  box(core,base,0,.356,0,.485,.716,.304);
  box(core,ink,0,.11,0,.514,.117,.322);
  box(core,hem,0,.106,-.169,.129,.091,.032);
  box(core,edge,0,.024,0,.514,.044,.328);
  box(core,ink,0,.253,.151,.368,.309,.018);
  for(let s of [-1,1])for(let k=0;k<3;k++){
   const pa=rot(modify(core,s*.086,.21+k*.079,-.155),2,s*.256);
   box(pa,ink,0,0,0,.196,.066,.021);box(pa,edge,0,-.026,0,.196,.019,.026)
  }
  box(core,ink,0,.658,0,.489,.12,.306);
  for(let s of [-1,1]){
   for(let k=0;k<3;k++){
    const pa=rot(modify(core,s*(.346-.036*k),.594+.066*k,0),2,-s*.188);
    box(pa,edge,0,0,0,.235,.056,.343);
    box(pa,hem,s*.092,.001,-.021,.036,.059,.34);
   }
   const scarf=rot(modify(core,s*.11,.52,-.161),2,-s*.54);
   box(scarf,hem,0,0,0,.044,.381,.018);
   const skirt=rot(modify(core,s*.186,.029,0),2,s*.166);
   box(skirt,base,0,-.127,0,.159,.256,.313);box(skirt,hem,0,-.248,0,.17,.028,.327);
   box(core,ink,s*.212,.348,-.156,.039,.32,.022);
   for(let i=0;i<3;i++)box(core,hem,s*.182,.278+i*.072,-.17,.03,.027,.023);
   const arm=rot(rot(modify(core,s*.352,.625,0),2,s*(.176+st.kick*.62+st.fold*.41)),0,.068-s*.16+st.kick*.21+st.fold*.27);
   box(arm,base,0,-.126,0,.191,.373,.234);
   box(arm,edge,0,.015,0,.247,.173,.319);
   box(arm,hem,0,-.044,0,.251,.029,.326);
   const br=rot(modify(arm,0,-.314,0),0,.64+st.fold*.45);
   box(br,ink,0,-.122,0,.197,.262,.204);
   box(br,edge,0,-.096,0,.199,.123,.211);
   box(br,hem,0,-.206,0,.206,.036,.21);
   box(br,skin,0,-.306,0,.177,.147,.198);
  }
  draw(gem,modify(core,0,.378,-.171,.077,.103,.042),flash?0xfff3cd:mark,3);
  box(core,ink,0,.719,0,.237,.193,.198);box(head,skin,0,.229,0,.433,.442,.419);
  box(head,ink,0,.404,.006,.465,.175,.468);
  box(head,ink,0,.245,.183,.468,.421,.151);
  box(head,edge,0,.357,-.007,.476,.068,.456);
  box(head,ink,0,.077,-.16,.461,.166,.18);box(head,base,0,.055,-.216,.463,.084,.116);
  box(head,ink,0,.547,.063,.19,.174,.181);box(head,hem,0,.494,.06,.206,.045,.198);
  for(let s of [-1,1]){
   box(head,ink,s*.192,.277,-.195,.063,.162,.072);
   box(head,0x351e26,s*.095,.227,-.219,.072,.043,.024);
   box(head,mark,s*.087,.229,-.233,.021,.022,.009);
  }
  draw(gem,modify(head,0,.358,-.244,.039,.049,.016),mark,3)
 }
 function shadow(p){
    const v=[],strength=1-clamp(p[1])*.76;
    for(let n=0;n<26;n++){
     const f=i=>[p[0]+Math.cos(i*Math.PI/13)*.53,.005,p[2]+Math.sin(i*Math.PI/13)*.46,.01,.02,.041,0];
     v.push(p[0],.005,p[2],.004,.01,.024,strength*.88,...f(n),...f(n+1))
    }
    sheet(v)
 }
 function stage(){
  // Two low wooden rails, lattice screens and lanterns. No camera movement.
  for(let s of [-1,1]){
   let x=s*6.315;
   for(let z=-4;z<=10;z+=2.65){
    box(I,0x142332,x,1.044,z,.22,2.088,.22);
    box(I,0x59606a,x,2.076,z,.31,.091,.31);box(I,0x926849,x,1.74,z,.238,.054,.238);
    box(I,0xc78a54,x,2.294,z,.156,.351,.174,3);
    box(I,0x192a3a,x,2.526,z,.345,.102,.31)
   }
   for(let y of [.34,.81])box(I,0x233746,x,y,2.5,.182,.15,14.6);
   for(let z=-3.7;z<9.5;z+=.447)box(I,0x263846,x,.55,z,.08,.56,.08)
  }
 }
 function seg(a,b,w,d,col,em=3){
  const v=sub(b,a);if(len(v)<.001)return;
  const m=withDir(modify(I,...mv(a,b,.5)),v);box(m,col,0,0,0,w,d,len(v)*1.026,em)
 }
 const batch=g.createBuffer();
 function sheet(points){
  if(!points.length)return;
  g.bindBuffer(g.ARRAY_BUFFER,batch);g.bufferData(g.ARRAY_BUFFER,new Float32Array(points),g.STREAM_DRAW);
  g.vertexAttribPointer(posAttr,3,g.FLOAT,false,28,0);g.vertexAttribPointer(rgb,4,g.FLOAT,false,28,12);
  g.uniform3f(loc.tint,1,1,1);g.uniform1i(loc.kind,2);g.uniformMatrix4fv(loc.model,false,I);
  g.enable(g.BLEND);g.depthMask(false);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);
  g.drawArrays(g.TRIANGLES,0,points.length/7);g.depthMask(true);g.disable(g.BLEND)
 }
 const posAttr=pos;
 function strip(out,rows){
  for(let j=1;j<rows.length;j++)for(let k=1;k<rows[j].length;k++){
   const a=rows[j-1][k-1],b=rows[j-1][k],c=rows[j][k],d=rows[j][k-1];out.push(...a,...b,...c,...a,...c,...d)
  }
 }
 function trail(t,S){
  const v=[],list=[];
  const h=t<8?H1:t<17?H2:S.third;
  if(!Number.isFinite(h))return;
  const strength=bell(t,h-(S.quick&&h===S.third?3.21:1.7),h+.18,h+2.43);
  if(!strength)return;
  for(let j=0;j<=14;j++){
   let dt=j/14,tm=t-(1-dt)*(h===4?.91:1.35),a=aero(tm,S);
   let r=(L,p,col)=>[...add(a.g,scale(a.axis,L)),...col,p*dt*dt*strength];
   list.push([r(.48,0,[.11,.48,.69]),r(1.14,.31,[.18,.66,.96]),r(1.451,.455,[.36,.86,1]),r(1.548,.8,[.84,1,1]),r(1.575,0,[.22,.76,1])])
  }
  strip(v,list);sheet(v)
 }
 function flash(t,S){
  const v=[];
  for(const [start,P] of contacts(t,S)){
   const f=(t-start)/2.8;if(f<0||f>1)continue;
   const m=start===4?0:start===13?1:2,u=m===0?[S.turn*.51,.14,.15]:m===1?[-.35,.66,.07]:S.side?[.865,.068,.075]:[.47,-.58,.12];
   const e=add(P,[-.233,0,-.075]);
   const tng=norm(u),normal=norm(cross(tng,[0,0,-1]));
   const levels=[[],[],[]];
   for(let j=0;j<=16;j++){
    const h=j/16,z=h*2-1,w=Math.max(0,1-z*z),alpha=(1-f)**1.33;
    let row=(origin,wide,col)=>[-1,0,1].map(k=>[...add(origin,scale(normal,wide*k)),...col,(k===0?1:0)*alpha*w]);
    const pt=add(e,scale(u,(.25+.72*f)*z));
    levels[0].push(row(pt,.147,[.35,.785,1]));
    levels[1].push(row(pt,.029,[1,.985,.855]));
    const R=add(add(e,scale(u,h*(.61+.85*f))),[-.17*h,.17*w-.32*f*f,-.088-.21*f]);
    levels[2].push(row(R,.055*w,[.928,.069,.037]));
   }
   strip(v,levels[0]);strip(v,levels[1]);
   for(const dir of [[.85,.37,-.23],[-.77,.52,.03],[.11,.918,-.51],[-.186,-.66,-.13]]){
    const l=.45*f+.02;seg(add(e,scale(dir,l)),add(e,scale(dir,l+.155*(1-f))),.014*(1-f),.011*(1-f),0xffe5b3)
   }
  }
  sheet(v)
 }
 function crease(t,S){
  if(!S.drop||t<S.floor)return;
  const dt=t-S.floor,o=S.landing,v=sm(-.12,1.31,dt)*(1-sm(5,10.1,dt));
  if(!v)return;
  const rock=(x,z)=>[o[0]+v*x,.014,o[2]+v*z];
  const lines=[[[-.8,-.33],[-.53,-.154],[-.45,-.197],[-.12,-.06],[.05,.058],[.216,.031],[.556,.19],[.78,.285]],[[.216,.031],[.286,-.1],[.47,-.18]],[[-.45,-.197],[-.51,.038],[-.639,.14]],[[.05,.058],[-.081,.20],[-.08,.32]]];
  for(const [j,path]of lines.entries())for(let h=1;h<path.length;h++){
   const a=rock(...path[h-1]),b=rock(...path[h]);
   seg(a,b,(j?.024:.056)*v,.012,0x09141d);
   seg(add(a,[0,.009,.018]),add(b,[0,.009,.018]),.011*v,.006,dt<1.05?0xffcb8e:0x79929c)
  }
  for(let j=0;j<9;j++){
   const f=clamp(dt/(2.73+j%3*.617)),theta=j*2.41,q=.24+f*(.36+.042*j);
   const rr=poseAt([o[0]+q*Math.cos(theta),.017+f*(1-f)*(.751+j%4*.258),o[2]+q*Math.sin(theta)],j+f*2,j-f,2*f);
   const w=(.073+.011*(j%3))*v*(1-f*f);
   if(w>.005)box(rr,0x526579,0,0,0,w,w*.65,w*.74)
  }
 }
 function cam(k){
  const [eye,tar,fov]=[
    [[-5.99,2.17,1.35],[0,1.88,1.14],40.9],
    [[-3.314,2.04,-1.46],[.02,1.31,2.115],32.6],
    [[-4.72,3.43,4.65],[0,1.45,1.46],38.25],
    [[3.6,4.88,.40],[0,.85,2.45],38.42],
    [[-5.77,2.44,-1.45],[0,1.81,1.16],40.32]
  ][k];
  const f=norm(sub(tar,eye)),r=norm(cross(f,[0,1,0])),u=cross(r,f);
  g.uniform3fv(loc.eye,eye);g.uniform3fv(loc.front,f);g.uniform3fv(loc.rightward,r);g.uniform3fv(loc.upward,u);
  g.uniform1f(loc.invtan,1/Math.tan(fov*Math.PI/360))
 }
 return (t,S,camera)=>{
   g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);cam(camera);
   ground([],1,t*4);stage();
   const ac=aero(t,S);
   shadow([ac.dat[12],0,ac.dat[14]]);
   const F=deathClock(t,S);if(!F.breakNow||F.age<4)shadow(body(t,S).p);for(const o of S.crowd)shadow(observer(t,S,o).p);
   hero(ac.dat,false,t*4);
   let st=body(t,S),marks=contacts(t,S);
   for(const o of S.crowd)spar(observer(t,S,o),o.id,S.pair?.id===o.id?t-S.pair.t:-1);
   if(!F.breakNow||!F.details)debugParts=0;
   if(!F.breakNow)spar(F.ready?body(S.v.floorStart,S):st,0,marks.length?t-marks[marks.length-1][0]:-1);
   else scatter(t,S,F);
   crease(t,S);trail(t,S);flash(t,S);edgeFx(t,S,F);
 }
}
