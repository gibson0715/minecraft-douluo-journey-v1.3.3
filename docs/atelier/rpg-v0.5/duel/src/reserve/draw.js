let viewEye,viewRight,viewUp;
 function lineV(lookup,t,h,tint,strong){
   if(!strong)return;
   const rows=[],out=[];
   for(let i=0;i<=9;i++){
     const l=i/9,p=lookup(t-(1-l)*.935);
     const a=(x,c,op)=>[...add(p.g,scale(p.axis,x)),...c,op*l*l*strong];
     rows.push([a(.26,tint,0),a(1.13,tint,.09),a(1.52,tint,.235),a(1.56,[1,1,.97],.38),a(1.59,tint,0)])
   }
   strip(out,rows);sheet(out,true)
 }

 function impactGround(a,q){
   if(!q.heavy||!q.blue||a<1.2||a>17.1)return;
   const e=a-1.2,live=sm(0,.9,e)*(1-sm(9,15.9,e));
   for(let i=0;i<7;i++){
     let fr=[.225,.014,-1.766];
     for(let j=0;j<4;j++){
       let angle=i*2.399+.36*Math.sin(j*8+i);
       let L=(.082+.033*Math.sin(i*11))*sm(.336*j,.336*j+.53,e);
       let to=add(fr,[Math.cos(angle)*L,0,Math.sin(angle)*L]);
       seg(fr,to,.038*live,.028*live,0x09141c,3);
       if(j<2)seg(add(fr,[0,.011,0]),add(to,[0,.011,0]),.009*live,.009*live,0x7296a1);
       fr=to
     }
   }
   for(let i=0;i<13;i++){
     const dur=3.18+.85*Math.sin(i*2.38),u=e/dur;
     if(u>=1)continue;const angle=11*i;
     let m=poseAt([.208+.39*u*Math.cos(angle),.026+(1-u)*u*.72,-1.78+.42*u*Math.sin(angle)],u*5,angle,u*3.6);
     box(m,i%3?0x354c60:0x718b93,0,0,0,.038,.025,.058,0)
   }
 }
 function wallStudy(){
  for(let j=0;j<4;j++){
   box(I,0x29384b,1.138,.662,-.709+j*.63,.216,1.324,.62);
   box(I,0x465e6d,1.138,1.346,-.709+j*.63,.244,.048,.633);
   box(I,0x966742,1.014,1.24,-.709+j*.63,.031,.035,.632)
  }
 }
 function riposteArc(t,q,k,camId){
    const i=k.index,t0=t-k.peak;
    const alpha=(i===1?.56:i===2?.96:1.16)*(camId===2?.67:1);
    const gain=alpha*sm(-2.65,-.575,t0)*(1-sm(2.15,5.1,t0));
    if(gain<=.002)return;
    const rows=[],verts=[],trace=[],lengths=[0,.76,1.26,1.52];
    // The outer line and the faint inner veil come from past positions of the actual blade.
    for(let j=0;j<=12;j++){
      const u=j/12,tack=t-(1-u)*lengths[i];
      const pose=studyHero(tack,q),a=pose.g,d=pose.axis;
      const weight=gain*u*u;
      const v=(l,c,g)=>[...add(a,scale(d,l)),...c,weight*g];
      rows.push([v(.26,[.057,.246,.67],0),v(.935,[.067,.319,.95],.058),v(1.32,[.062,.453,.995],.226),v(1.49,[.098,.517,1],.32),v(1.531,[.162,.755,1],.6),v(1.556,[.71,.944,1],.852),v(1.568,[.924,1,1],.655),v(1.604,[.139,.71,1],.063),v(1.709,[.109,.53,1],0)]);
      trace.push([v(1.114,[.406,.73,1],0),v(1.137,[.556,.873,1],.28),v(1.151,[.653,.959,1],0)]);
    }
    strip(verts,rows);strip(verts,trace);sheet(verts,true)
 }
 
 function setView(t,q,n){
  const a=t-CONTACT;
  const m=q.move,side=m?(m.sign>0?1:-1):1;
  const yaw=aimPath(t,q);
  const f=excursion(a,q).progress;
  const top=m?sm(m.start-.48,m.end+.63,t):0;
  const eye1=about([.072,1.713,-1.522+.762*f],yaw),eye3=about([q.wall?-2.11:2.231,2.645,-2.835],yaw);
  const aim=about([0,1.23,1.32],yaw);
  const eyeWide=[-3.425,2.257,-3.264];
  const shots=[
   [eyeWide,mv([.017,1.165,.351],[.938*side,1.102,1.271],m&&!m.block?top:0),38.35],
   [[-2.167,1.49,-1.193],[.012,1.22,.768],32.34],
   [eye1,aim,75],
   [eye3,about([.064,1.19,.876],yaw),46.26],
   [[.012,6.43,-1.615],[0,.057,.521],43.8],
   [[-4.82,1.818,-1.12],[0,1.18,.517],36.44],
   [[-.071,1.927,-4.754],[.072,1.169,.583],33.64],
   [[3.735,2.281,-3.657],mv([.024,1.165,.461],[.938*side,1.112,1.262],m&&!m.block?top:0),36.87],[[.015,1.704,-3.497],[0,1.202,1.031],30.13]
  ];
  if(q.extra){
    const s=sm(q.extra.start,q.extra.end+.58,t),later=about([0,1.125,.62],aimPath(q.extra.end,q));
    for(let n of [0,1,6,7])shots[n][1]=mv(shots[n][1],later,s);
    if(q.extra.sign===1){
      shots[7][0]=mv(shots[7][0],[4.736,2.567,2.428],s);
      shots[0][0]=mv(shots[0][0],[-4.735,2.3,2.33],s);
      shots[4][1]=mv(shots[4][1],[0,.68,2.12],s)
    }
  }
  const [eye,tar,fov]=shots[n],front=norm(sub(tar,eye)),r=norm(cross(front,[0,1,0])),u=cross(r,front);
  viewEye=eye;viewRight=r;viewUp=u;g.uniform3fv(loc.eye,eye);g.uniform3fv(loc.front,front);g.uniform3fv(loc.rightward,r);g.uniform3fv(loc.upward,u);
  g.uniform1f(loc.invtan,1/Math.tan(fov*Math.PI/360));return [eye,tar,fov]
 }
 function wake(t,q,n,m=q.move){
  if(!m||t<m.start||t>m.end+5.6)return;
  const f=clamp((t-m.start)/(m.end-m.start)),vanish=1-sm(m.end,m.end+4.9,t);
  const power=(n===2?.315:.82)*vanish*sm(0,.197,f);
  // Narrow ribbons follow the fighter's own arc, leaving the centre and the shoulder sightline clear.
  for(let lane=0;lane<3;lane++){
    const out=[],rows=[];
    for(let j=0;j<=19;j++){
     const u=j/19;
     const tm=t-(1-u)*(lane===0?5.1:3.63);
     const w=clamp((tm-m.start)/(m.end-m.start));
     const yaw=aimPath(tm,q);
     const z=-.584-.224*lane+.042*Math.sin(7*w+3*lane);
     const amp=(m.block?.44:1)*power*Math.sin(Math.PI*u)**.48*sm(0,.154,w);
     const y=.023+.052*lane+.095*Math.sin(Math.PI*w)+.011*Math.sin(10*w+lane*1.61);
     const at=(h,d,c,l)=>[...about([-.021*m.sign,y+h,z+d],yaw),...c,l*amp];
     rows.push([at(0,-.087,[.025,.163,.848],0),at(.001,-.014,[.166,.581,1],.472),at(.006,0,[.764,.968,1],.851),at(.012,.027,[.095,.58,.994],.296),at(.043,.081,[.05,.41,.977],0)])
    }
    strip(out,rows);sheet(out,true)
  }
  if(!m.block)for(let i=0;i<12;i++){
    const u=(t-m.start-.52*i)/5.1;if(u<0||u>=1)continue;
    const r=m.sign*(i*.048+u*.21);
    const p=about([.036*Math.sin(i),.012+.408*u*(1-u),-.88-.131*Math.sin(i*7)-.292*u],r);
    const R=.019*vanish*(1-u);
    box(poseAt(p,i+u*7,i*1.31,u*6),i%2?0x607789:0x345067,0,0,0,R,R*.81,R*1.5);
  }
 }
 // Small gilt arc indicates the actual forward direction of the plate, never the camera.
 function plateBearing(t,q,op,n){
   if(!q.move||t<q.move.start-.46||n===2||n===1)return;
   const a=q.move,last=q.extra??a,weight=sm(a.start-.46,a.start+.52,t)*(1-sm(last.end+4.57,last.end+7.5,t));
   if(weight<=.016)return;
   const p=op.dat.subarray(16,32),v=axis(p,2),f=vecunit([v[0],0,v[2]]),s=[-f[2],0,f[0]];
   const center=[p[12],p[13],p[14]];
   const at=(len,theta)=>add([center[0],.022,center[2]],add(scale(f,len*Math.cos(theta)),scale(s,len*Math.sin(theta))));
   const ink=0xffca76;
   for(let i=-10;i<10;i++)seg(at(.727,i*.055),at(.727,(i+1)*.055),.022*weight,.025*weight,ink,3);
   for(const b of [-1,1])seg(at(.71,.15*b),at(.86,0),.037*weight,.024*weight,ink,3)
 }
 // A band of exposed spirit on one flank. The same chest frame defines the hit patch.
 function reveal(t,q,op){
   if(!q.gap||t<q.since)return;
   const b=op.dat.subarray(16,32),side=q.gap;
   const growth=sm(q.since+.12,q.since+2.71,t);
   if(growth<=.004)return;
   const at=(z,y,d)=>anchor(b,side*(.301+d),seamLocal(z)+y,z);
   for(let i=-5;i<5;i++){
     const z=.0226*i*growth,z2=z+.0226*growth;
     const y=.014*Math.sin(i*7.43),y2=.014*Math.sin((i+1)*7.43);
     seg(at(z,y,.001),at(z2,y2,.001),.118*growth,.117*growth,0x142b56);
     seg(at(z,y,.013),at(z2,y2,.013),.07*growth,.065*growth,0x147afc,3);
     seg(at(z,y,.033),at(z2,y2,.033),.03*growth,.029*growth,0x71efff,3);
     seg(at(z,y,.046),at(z2,y2,.046),.011*growth,.009*growth,0xe6faff,3);
     if(i%2===0)seg(at(z,y,.025),at(z+.011,(i%4===0?1:-1)*.091*growth,.019),.014,.003,0x3cb6ff,3)
   }
 }
 function seamHit(t,k,q,cam){
  const h=k.hit,age=t-h.at;if(age<0||age>=8)return;
  const origin=h.pt,rig=studyHero(h.at,q),up=[0,1,0];
  const n=vecunit(sub(rig.g,origin)),r=vecunit(cross(n,up));
  const s=cam===2?.58:1;
  if(q.showBlood!==false&&age<2.85){
    for(let j=0;j<3;j++){
      let prev=origin;
      for(let i=1;i<=9;i++){
        const u=i/9,x=(age+.56)*.33*u;
        const a=add(origin,add(scale(r,x*(.34+j*.074)),add(scale(up,.44*x-.18*x*x-.03*j),scale(n,.31*x))));
        seg(prev,a,s*.026*(1-u*.55)*(1-age/2.85),.011*(1-u),j===1?0x8a1e31:0xa72c3d);prev=a
      }
    }
  }
  const u=clamp((age-.22)/7.0),strength=s*sm(.14,.45,age)*(1-sm(.18,1,u));
  if(strength<=.008)return;
  const focus=add(origin,scale(n,.059));
  planeFlash('s01003',focus,scale(viewRight,.72),scale(viewUp,.345),.49,strength,[.33,.825,1]);
  for(let j=0;j<12;j++){
    const th=j*2.4,stream=vecunit(add(scale(r,Math.sin(th)),add(scale(n,.51+.22*Math.cos(j)),scale(up,.65+Math.cos(th)))));
    let prev=focus;
    for(let i=1;i<=6;i++){
      const v=i/6,x=(.16+u*1.1)*v*(.59+.19*Math.sin(j*2.34));
      const p=add(focus,add(scale(stream,x),add(scale(up,x*x*.37),scale(n,.042*Math.sin(i*1.59+j)))));
      seg(prev,p,(.018+((j%4)===1?.015:0))*strength,(.018-.011*v)*strength,i===1?0xe1fcff:j%3===0?0x2786fc:0x54dfff,3);prev=p
    }
  }
 }
 function hardFlash(it,t,q,cam,view,lead){
   const age=t-it.at;
   if(age<0||age>7.4)return;
   const b=studyHero(it.at,q),dir=b.axis,at=it.pt;
   const scl=(cam===2?.71:1)*(it.hard?1:.76);
   hotIron(at,age,lead?0:1,'iron',view,cam,b);
   const v=vecunit(sub(viewEye,at)),towards=vecunit(cross(v,[0,1,0])),up=vecunit(cross(towards,v));
   const start=add(at,scale(v,.104));
   const alive=(1-sm(.07,2.57,age))*scl;
   if(alive>0){
     const d=vecunit(add(towards,scale(up,it.hard?-.26:.98)));
     const w=vecunit(cross(d,v));
     const hue=it.hard?[1,.568,.136]:[.21,.769,1];
     planeFlash('s01003',start,scale(d,.647),scale(w,.184),0,alive*.96,hue);
     const u=sm(.05,1.44,age);
     const end=add(start,scale(dir,-(.128+.783*u)));
     seg(end,start,.013*alive,.011*alive,it.hard?0xffcb75:0x93faff);
     for(let j=0;j<7;j++){
       const spin=Math.sin(j*4.524)*.438+(j%2?0:Math.PI);
       const z=rotateV(d,v,spin);
       const r=.055+(.14+.049*j)*u;
       seg(add(start,scale(z,r)),add(start,scale(z,r+.117*alive)),.012*alive,.011*alive,it.hard?0xffda89:0xb7f5ff)
     }
   }
 }
 return (t,q,camId,fx=true)=>{
   const a=t-CONTACT,j=q.tip;
   const ac=studyHero(t,q),op=partner(t,q),view=setView(t,q,camId);
   g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
   const it=q.acts.findLast(k=>k.hit&&k.hit.at<=t)?.hit;
   const flash=it&&t>=it.at?it:q.valid&&t>=q.first?q.impact:null;
   const when=flash?t-flash.at:a;
   g.uniform4f(loc.storm,...(flash?flash.pt:guards[j].c),fx&&when>=0?(1-sm(.02,1.78,when))*(flash?.813:1.38):0);
   ground([],1,4*t);stage();if(q.wall)wallStudy();
   shadow([ac.root[0],0,ac.root[2]]);shadow([op.root[0],0,op.root[2]]);
   if(fx){impactGround(a,q);plateBearing(t,q,op,camId)}
   curSide=1;hero(op.dat,false,t*4);curSide=0;hero(ac.dat,camId===2,t*4);reveal(t,q,op);
   if(fx){
     const r=bell(a,-2.9,-.55,.74)+.74*bell(a,.88,2.62,4.7);
     const sweep=q.valid?bell(a,q.contact-2.36,q.contact+.172,q.contact+1.045)+.778*bell(a,q.contact+.21,q.contact+1.186,q.contact+3.867):0;
     lineV(u=>studyHero(u,q),t,CONTACT,[.23,.71,.995],r+sweep);
     lineV(u=>partner(u,q),t,CONTACT,[1,.555,.26],r*.85);
     if(a>=0&&a<=10.75){
      const rig=guardRig(QT[j]+Math.min(a,3.1),'parry',2,true);
      hotIron(guards[j].c,a,j,'parry',view,camId,rig)
     }
     if(q.valid)hardFlash(q.impact,t,q,camId,view,true);
     wake(t,q,camId);if(q.extra)wake(t,q,camId,q.extra);
     for(const k of q.acts){
       const u=t-k.peak;
       if(u>=-2.83&&u<5.61)riposteArc(t,q,k,camId);
       if(k.hit?.crack)seamHit(t,k,q,camId);else if(k.hit)hardFlash(k.hit,t,q,camId,view,false);
     }
   }
   return {ac,op,view,wet:0}
 }
}
