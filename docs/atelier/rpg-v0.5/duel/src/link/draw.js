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

 function cameraFollow(t,q,k){
  let a=t-CONTACT;
  // The travel curve drives the follow camera, never weapon shake or the target's hit point.
  const {progress:f,turn}=excursion(a,q);
  const hip=about([0,0,-1.39+(q.dir?.58:.78)*f],turn);
  const a1=q.acts[0];
  let advance=0;
  for(const k of q.acts){
    advance+=(k.goal-k.entry)*sm(k.start+.2,k.peak+.84,t)
  }
  const look=a1?q.dirY*sm(a1.start,a1.start+2.6,t):0;
  const drift=worldStep([.099,1.692,advance-.181],look);
  const eye1=mv(about([.112,1.714,-1.51+.78*f],turn),drift,a1?sm(a1.start,a1.start+3,t):0);
  const gaze=add(eye1,aroundY([-.095,-.496,1.78],look));
  const user=q.pattern==='manual';const isSide=false;
  const vx=user?-1:q.dir<0?-1:1;
  const orbit=turn*.91;
  const orbitSide=user?-1:q.dir<0?1:-1;
  const pairs=[
     isSide?[[vx*3.21,3.27,-3.93],[.19*vx,1.064,.36],35.14]:[[-4.813,1.731,-2.11],[.012,1.265,.289],35.53],
     isSide?[[vx*2.462,1.944,-2.69],[.243*vx,1.223,.546],31.68]:[[-3.146,1.897,-1.843],[.049,1.342,.64],35.95],
     [eye1,gaze,75],
     [worldStep([-1.744,2.387,-2.189+advance*.71],look*.98),[q.kind==='miss'?mix(.02,.546,sm(q.first-3.16,q.first+1.51,t)):.02,1.14,.915],48.6],
     [[.22,6.748,-1.54],[.239,.36,.597],46],
     [[-2.394,1.585,.08],[-.155,1.16,1.279],27.1],
     [[-5.09,1.386,.158],[.0,1.306,.639],34.6]
  ];
  const [eye,tar,fov]=pairs[k],front=norm(sub(tar,eye)),r=norm(cross(front,[0,1,0])),u=cross(r,front);
  viewEye=eye;viewRight=r;viewUp=u;g.uniform3fv(loc.eye,eye);g.uniform3fv(loc.front,front);g.uniform3fv(loc.rightward,r);g.uniform3fv(loc.upward,u);
  g.uniform1f(loc.invtan,1/Math.tan(fov*Math.PI/360));return [eye,tar,fov]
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
 function cutContact(t,q,view,blood){
   const a=t-CONTACT-q.contact;
   if(!q.connects||a<0||a>4.4)return;
   const C=q.point,side=q.dir||1;
   const Y=vecunit(rotateV(q.dir===1?[.96,-.43,.012]:q.dir===-1?[-.64,.905,.04]:[-.31,.26,-.39],[0,1,0],-q.dir*flankAngle));
   const X=vecunit(sub(view[0],C)),N=vecunit(cross(X,Y)),O=add(C,scale(X,.072));
   const main=1-sm(.12,1.19,a);
   if(main>.01){
    planeFlash('s01003',O,scale(Y,.42),scale(N,.159),0,main*.8,[.66,.96,1]);
    seg(sub(O,scale(Y,.136)),add(O,scale(Y,.271)),.012*main,.013*main,0xbeebff)
   }
   if(blood==='old')for(let j=0;j<9;j++){
    const r=i=>randF(j,q.aim,i);
    const u=a/(1.96+2.34*r(6));if(u>=1)continue;
    const end=add(scale(Y,(.199+.32*r(8))*(q.dir===0?.735:1)),scale(N,.406*(r(4)-.45)));
    const path=f=>add(O,add(scale(end,f),[0,-.25*f*f,0]));
    const tone=j===0?0xaa2f35:j<5?0x8c1f2d:0xab4b45;
    seg(path(Math.max(0,u-.36*r(2))),path(u),(.008+.02*r(3))*(1-u),.011*(1-u),tone)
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
      const pose=linkedHero(tack,q),a=pose.g,d=pose.axis;
      const weight=gain*u*u;
      const v=(l,c,g)=>[...add(a,scale(d,l)),...c,weight*g];
      rows.push([v(.26,[.057,.246,.67],0),v(.935,[.067,.319,.95],.058),v(1.32,[.062,.453,.995],.226),v(1.49,[.098,.517,1],.32),v(1.531,[.162,.755,1],.6),v(1.556,[.71,.944,1],.852),v(1.568,[.924,1,1],.655),v(1.604,[.139,.71,1],.063),v(1.709,[.109,.53,1],0)]);
      trace.push([v(1.114,[.406,.73,1],0),v(1.137,[.556,.873,1],.28),v(1.151,[.653,.959,1],0)]);
    }
    strip(verts,rows);strip(verts,trace);sheet(verts,true)
 }
 return (t,q,camId,fx=true,blood='full',grade='normal',method='pull')=>{
   const a=t-CONTACT,j=q.tip;
   const ac=linkedHero(t,q),op=linkedEnemy(t,q),view=cameraFollow(t,q,camId);
   g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
   g.uniform4f(loc.storm,...guards[j].c,fx&&a>=0?(1-sm(.02,1.93,a))*(q.blue?1.38:.56):0);
   ground([],1,4*t);stage();if(q.wall)wallStudy();
   shadow([ac.root[0],0,ac.root[2]]);shadow([op.root[0],0,op.root[2]]);
   if(fx)impactGround(a,q);
   curSide=1;hero(op.dat,false,t*4);curSide=0;hero(ac.dat,camId===2,t*4);
   if(fx){
     const r=bell(a,-2.9,-.55,.74)+.74*bell(a,.88,2.62,4.7);
     const sweep=q.valid?bell(a,q.hit-2.8,q.hit+.26,q.hit+1.92)+.81*bell(a,q.hit+1.55,q.hit+3.5,q.hit+5.67):0;
     lineV(u=>linkedHero(u,q),t,CONTACT,[.23,.71,.995],r+1.04*sweep);
     lineV(u=>enemyRig(u,q),t,CONTACT,[1,.555,.26],r*.85);
     if(a>=0&&a<=10.75){
      const rig=guardRig(QT[j]+Math.min(a,3.1),q.blue?'parry':'catch',2,true);
      hotIron(guards[j].c,a,j,q.blue?'parry':'catch',view,camId,rig)
     }
     cutContact(t,q,view,blood);
     for(const k of q.acts){
       const u=t-k.peak;
       if(u>=-2.83&&u<5.61)riposteArc(t,q,k,camId);
       if(k.hit&&t-k.hit.at>=0&&t-k.hit.at<1.47){
         const it=k.hit,point=it.pt,r=t-it.at;
         const e=vecunit(it.wound.tangent),l=vecunit(cross(e,sub(viewEye,point))),n=1-sm(.08,1.44,r);
         const a=add(point,scale(vecunit(sub(viewEye,point)),.048));
         planeFlash('s01003',a,scale(e,.406),scale(l,.163),0,n*.81,[.668,.882,1]);
         seg(add(a,scale(e,-.178*n)),add(a,scale(e,.26*n)),.011*n,.014*n,0xd6faee)
       }
     }
   }
   const pigment=[];
   const age=a-q.contact;
   if(q.connects&&age>=0&&age<=67&&blood!=='off'&&blood!=='old'){
     if(q.extraction&&grade==='normal'&&method==='pull')returnBlood(t,q,ac,op,blood,pigment);
     else bladeBlood(age,{wound:q.wound,aim:q.aim,c:{strength:blood},v:{volley:false},grade},pigment);
   }
   if(blood!=='off'){
     for(const k of q.acts){
       if(!k.hit)continue;
       const x=t-k.hit.at;
       if(x<0||x>17)continue;
       bladeBlood(x,{wound:k.hit.wound,aim:k.index-1,c:{strength:blood},v:{volley:false},grade:'normal'},pigment)
     }
   }
   if(pigment.length)sheet(pigment);
   return {ac,op,view,wet:pigment.length/7}
 }
}