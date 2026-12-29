 function hammer(rig,t){
   const h=rig.g,goal=[.015,1.255,1.339];
   const weight=sm(-4.51,-.2,t)*(1-sm(3.55,8.64,t));
   const dir=norm(mv(rig.axis,unitOr(sub(goal,h),[0,0,1]),weight));
   const reach=mix(1.073,Math.max(.29,len(sub(goal,h))-.235),weight);
   const M=withDir(modify(I,...h),dir);
   const f=rot(modify(M,0,0,reach),2,.229+.577*sm(-5,1,t));
   const press=bell(t,-.1,3.47,7.91);
   f[12]=mix(f[12],-.27,weight);f[13]=mix(f[13],1.354-.196*press,weight);f[14]=mix(f[14],1.013+.209*press,weight);
   const bar=spotM(f);
   link(add(h,scale(dir,-.233)),bar,.103,.109,0x182b46);
   for(let j=-2;j<=5;j++)link(mv(h,bar,j*.123),mv(h,bar,j*.123+.053),.116,.118,j%2===0?0xdb9840:0x475274);
   box(f,0x26314b,0,0,0,.886,.48,.431);box(f,0x966535,0,0,0,.435,.523,.485);
   box(f,0x293452,0,0,0,.301,.555,.502);
   for(let k of [-1,1]){
    box(f,0x405174,k*.372,0,0,.203,.59,.565);
    box(f,0xeab464,k*.303,0,0,.05,.61,.588);
    box(f,0x131e35,k*.467,0,0,.053,.536,.511);
    box(f,0x805734,k*.507,0,0,.036,.419,.455);
    box(f,0xffb352,k*.377,0,0,.03,.596,.575,3);
    for(let i of [-1,1])box(f,0xcf9148,k*.194,.184*i,-.213,.074,.066,.054);
    draw(gem,modify(f,0,0,k*.274,.11,.145,.048),0xffd180,3)
   }
 }
 function setupLens(cs){
  const {eye,look:tar,fov}=cs;
  const f=norm(sub(tar,eye)),r=norm(cross(f,[0,1,0])),u=cross(r,f);
  viewEye=eye;viewRight=r;viewUp=u;
  g.uniform3fv(loc.eye,eye);g.uniform3fv(loc.front,f);g.uniform3fv(loc.rightward,r);g.uniform3fv(loc.upward,u);
  g.uniform1f(loc.invtan,1/Math.tan(fov*Math.PI/360))
 }
 const actionShape=scene({field:'solo',stage:'front',result:'normal',finish:'live'});
 let lastMemory=0;
 return (t,variant,yes,cam=0)=>{
   const view=lens(t,yes,cam);setupLens(view);
   g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
   const spark=variant==='thunder',maul=variant==='maul',dt=t-5.6;
   glow.length=fog.length=scratches.length=0;
   const pulse=yes?bell(t,-3,1.46,8.3)*.629+bell(dt,-.87,.63,4.26):0;
   g.uniform4f(loc.storm,.06,1.273,1.436,(spark?1.323:-.846)*pulse);
   ground([],1,0);court();lanterns(t);
   const tm=actionShape.third+(t<0?t*.601:Math.min(t*.501,9.675));
   const ar=aero(tm,actionShape);
   shadow([ar.dat[12],0,ar.dat[14]]);
   const st=poseDefender(yes?t:-6);
   if(!yes){st.p=[1.51*bell(t,-6,-.71,12),0,2.136];st.roll=-.262*bell(t,-6,-.71,8)}
   shadow(st.p);
   hero(ar.dat,false,tm*4,spark||maul);
   if(maul)hammer(ar,t);else if(!spark&&t<5.27)trail(tm,actionShape);
   if(spark&&t<2.67){
    let palm=[ar.dat[5*16+12],ar.dat[5*16+13],ar.dat[5*16+14]];
    glowKnot(palm,.329,bell(t,-7,-1.95,2.6));
    for(let j=0;j<4;j++){
      const angle=j*1.57+.37*t;
      const a=add(palm,[.172*Math.cos(angle),.136*Math.sin(angle),.137]);
      current(palm,a,515+j,t,.021,bell(t,-6,-1.958,1.1),{depth:3})
    }
    if(!yes&&t>=-1.733)current(palm,[0,1.172,4.372],88,t,.032,bell(t,-1.71,-.11,1.9),{forks:2})
   }
   spar(st,0,-1);
   const tris=yes?foxWard(t,variant):0;
   if(yes&&t>8.33&&t<42.2){
     for(let k=0;k<17;k++){
      const j=9+k*.856,life=clamp((t-j)/11);
      if(life<=0||life>=1)continue;
      const p=poseDefender(j).p;
      const a=add(p,[(k%2?.28:-.29)*(.49+1.32*life),.047+.18*life,-.079*life]);
      ellipse(fog,a,scale(viewRight,.086+.21*life),scale(viewUp,.111+.113*life),[.615,.482,.371],.384*Math.sin(life*Math.PI))
     }
   }
   if(yes&&t>=25.6&&t<38){
    const v=bell(t,25.63,29.95,37.21);
    for(let i=0;i<18;i++){
     const p=add(st.p,[.281*Math.cos(2.403*i)+(i%4===0?-.33:.19),.035+.047*v,-.266+.283*Math.sin(2.403*i)]);
     bloom(p,.054,v*.437,[1,.433,.186])
    }
   }
   sheet(scratches);sheet(fog);sheet(glow,true);
   window.takeInfo={time:t,lens:view,wardFaces:tris,ground:t>=29&&t<=58&&yes,brace:st.knee,actor:st.p,controlled:yes&&t>=0&&t<beats.talk,dialogue:yes&&t>=beats.talk,arcs:arcCount,fragments:debugParts,meshes:buffers.size};
   arcCount=0
 }
}