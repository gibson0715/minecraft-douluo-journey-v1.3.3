
 // Local, user-supplied strike atlas, plus 3-D hot metal slivers rendered at the contact.
 const atlases={};
 window.bladeReady=Promise.all(Object.entries(ATL).map(async ([id,b64])=>{
    const im=new Image();im.src='data:image/png;base64,'+b64;await im.decode();
    const tex=g.createTexture();g.bindTexture(g.TEXTURE_2D,tex);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
    g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);
    atlases[id]=tex
 }));
 function planeFlash(id,C,R,U,index,density,shade){
   if(density<.01||!atlases[id])return;
   const n=id==='s01003'?1:4,m=n===4?2:1;
   const a=(index%n+.006)/n,b=(Math.floor(index/n)+.006)/m;
   const makeP=(x,y)=>[...add(C,add(scale(R,2*x-1),scale(U,1-2*y))),a+.988*x/n,b+.988*y/m,0,density];
   const p=makeP(0,0),q=makeP(1,0),r=makeP(1,1),s=makeP(0,1);
   g.bindTexture(g.TEXTURE_2D,atlases[id]);
   g.bindBuffer(g.ARRAY_BUFFER,batch);g.bufferData(g.ARRAY_BUFFER,new Float32Array([...p,...q,...r,...p,...r,...s]),g.STREAM_DRAW);
   g.vertexAttribPointer(posAttr,3,g.FLOAT,false,28,0);g.vertexAttribPointer(rgb,4,g.FLOAT,false,28,12);
   g.uniform3f(loc.tint,...shade);g.uniform1i(loc.kind,4);g.uniformMatrix4fv(loc.model,false,I);
   g.enable(g.BLEND);g.depthMask(false);g.blendFunc(g.ONE,g.ONE);
   g.drawArrays(g.TRIANGLES,0,6);g.depthMask(true);g.disable(g.BLEND)
 }
 const randF=(i,k,n)=>{const x=Math.sin(i*48.5887+(k+1)*161.942+n*42.33)*87944.1729;return x-Math.floor(x)};
 function hotIron(cp,age,j,mode,view,camId,rig,oldCut=false){
    if(age<0||age>10.75)return;
    const duel=isGuard(mode),perf=duel&&parried(mode,j),side=guards[j].side;
    const [eye,target]=view,front=norm(sub(target,eye)),right=norm(cross(front,[0,1,0])),up=cross(right,front);
    const intensity=(perf?[1,.92,1.15][j]:duel?.68:.52),small=camId===2?.77:camId===1?.89:1;
    // A local exposure response. Avoid an overlay across the view, particularly in first person.
    const recoil=duel&&perf?HGUARD[j]:duel?HGUARD[j]*1.1:1;
    const shift=duel?sub(rig.spec.cp,cp):[0,0,0];
    const cNow=duel&&age<3.1?add(cp,scale(shift,1-sm(recoil,2.23,age))):cp;
    const at=add(cNow,scale(front,-.089)),r=small*intensity;
    const tilt=(j===1?-.46:j===0?.27:-.2),rightTilt=rotateV(right,front,tilt),upTilt=rotateV(up,front,tilt);
    if(age<3.15){
     let progress=Math.min(7,age*3.15),p=Math.floor(progress),w=progress-p;
     const size=(.56+.161*sm(0,1.57,age))*r;
     const gain=(perf?(camId===2?.83:.94):.78)*(1-sm(1.3,3.15,age)),key=perf?'s31401':'s11610';
     const tint=[1.0,.855,.572];
     planeFlash(key,at,scale(rightTilt,size),scale(upTilt,size),p,gain*(1-w),tint);
     if(w>.02&&p<7)planeFlash(key,at,scale(rightTilt,size),scale(upTilt,size),p+1,gain*w,tint);
     const sharp=(perf?.89:.47)*(1-sm(.17,1.4,age));
     planeFlash('s01003',at,scale(rightTilt,.75*r),scale(upTilt,.32*r),0,sharp,[1,.82,.5])
    }
    const glow=[],cores=[];
    // Three non-parallel strike planes keep the spray tied to the weapon instead of the screen.
    const D=norm((duel?[[-.46,.53,.98],[.87,.17,.92],[-.33,-.79,.62]]:[[.7,.14,.38],[-.1,.88,.4],[.1,-.89,.42]])[j]);
    const sn=norm(cross(D,[0,1,0])),bn=norm(cross(sn,D));
    function ray(arr,p,q,width,col,power,soft){
     if(power<.006||width<.0002)return;
     const axis=sub(q,p),outside=vecunit(cross(axis,sub(eye,p)),up),v=scale(outside,width);
     const m=mv(p,q,soft?.7:.72);
     const pv=(x,y,z)=>[...add(x,scale(v,y)),...col,z*power];
     const a=pv(p,0,0),b=pv(m,1,soft?0:.62),c=pv(m,0,1),d=pv(m,-1,soft?0:.62),e=pv(q,0,soft?.06:.87);
     arr.push(...a,...b,...c,...a,...c,...d,...c,...b,...e,...c,...e,...d)
    }
    // Unequal timing avoids three copies of a radial burst. A few dense fragments collide with the floor.
    if(perf&&age<3.23){
      const a=age-recoil*.82;
      if(a>0){
       const peel=1-sm(.08,1.82,a),ramp=sm(0,.33,a)*peel;
       // The hot contact line races along both bevels the moment the deflection releases.
       for(const unit of [rig.axis,vecunit(sub(cp,guards[j].red))]){
         const centre=add(cNow,scale(front,-.057));
         const dash=.105+.285*sm(0,1.04,a);
         for(let s of [-1,1]){
           const end=add(centre,scale(unit,dash*s));
           ray(glow,end,centre,.046*small,[1,.35,.018],.78*ramp,true);
           ray(cores,end,centre,.012*small,[1,.84,.5],ramp,false)
         }
       }
      }
    }
    // Eject a handful of hot splinters along the parry, with dark spaces in between.
    if(perf)for(let i=0;i<13;i++){
      const t=age-(i%3===0?.075:.39*recoil)-.39*randF(i,j,23);
      const T=2.9+2.12*randF(i,j,22);
      if(t<0||t>T)continue;
      const inv=(i%4===0?-1:1),u=randF(i,j,26);
      const axis0=norm(add(scale(D,inv),add(scale(sn,(randF(i,j,25)-.5)*.74),scale(bn,(u-.5)*1.68))));
      const v=scale(axis0,(.24+.30*randF(i,j,27))*r);
      const path=s=>add(cp,add(scale(v,(1-Math.exp(-s*.19))/.19),[0,-.021*s*s,0]));
      const tip=path(t),back=path(Math.max(0,t-(1.05+.59*randF(i,j,28))*(1-.61*t/T)));
      if(tip[1]<.02||dot(sub(tip,eye),front)<.71)continue;
      const f=sm(0,.245,t)*(1-sm(.28*T,T,t)),radius=(.011+.011*randF(i,j,30))*small;
      ray(glow,back,tip,radius*4.7,[1,.17,.003],.58*f,true);
      ray(cores,back,tip,radius,[1,.43+.21*(1-t/T),.055],1.25*f,false);
      ray(cores,mv(back,tip,.67),tip,radius*.61,[1,.96,.62],.95*f,false)
    }
    const count=perf?(j===2?83:66):duel?26:18;
    for(let i=0;i<count;i++){
      const rng=k=>randF(i,j+3*(perf?1:0),k),drop=i<=(perf?7:2),hot=i%6===2;
      const late=!drop&&i>count*.59;
      const birth=late?(perf?HGUARD[j]*.76:.44)+rng(0)*.71:rng(0)*.37-.081;
      const t=age-birth;if(t<0)continue;
      let life=drop?9.26+rng(1)*1.26:hot?3.31+1.5*rng(1):1.68+4.17*rng(1);
      if(t>life)continue;
      let az=6.283*rng(2),spray=i%5===0?-1:1;
      let direct=norm(add(scale(D,spray*(.42+.89*rng(3))),add(scale(sn,Math.cos(az)*(late?.53:1.04)),scale(bn,Math.sin(az)*(late?.47:1.24)))));
      if(drop)direct=norm([rng(4)*1.1-.55,-.79-rng(2)*.29,1.96*rng(6)-.92]);
      let v=scale(direct,(.096+.23*rng(4)**1.42+(hot?.14:0))*(.79+.21*intensity)*(drop?1.06:1)*(late?1.02:1.1));
      const launch=duel?add(cp,[side*.025*sm(0,.8,birth),-.043*sm(0,.9,birth),-(perf?.05:.10)*sm(0,1,birth)]):cp;
      const start=add(launch,add(scale(sn,(rng(5)-.5)*.074),scale(D,(rng(8)-.51)*.078)));
      const gravity=drop?.0265:.015,drag=.11+.06*rng(9);
      const hit=(v[1]+Math.sqrt(v[1]*v[1]+2*gravity*(start[1]-.028)))/gravity;
      const run=u=>(1-Math.exp(-u*drag))/drag;
      function atTime(u){
        let dt=Math.max(0,u-hit);
        let y=dt>0?.028+(-v[1]+gravity*hit)*(.18+.2*rng(7))*dt-.023*dt*dt:start[1]+v[1]*u-.5*gravity*u*u;
        let f=run(Math.min(hit,u))+.34*dt;
        return [start[0]+v[0]*f,Math.max(.018,y),start[2]+v[2]*f]
      }
      if(t-hit>2.88)continue;
      const head=atTime(t);
      if(dot(sub(head,eye),front)<.52)continue;
      const phase=t/life,trail=(hot?1.38:drop?.51:.35+.64*rng(0))*(1-.61*phase);
      const tail=atTime(Math.max(t>hit?hit:0,t-trail));
      const fade=(1-sm(.49,1,phase))*(1-sm(.44,2.87,t-hit))*(.74+.26*Math.cos(i*6+age*2));
      const heat=1-sm(.28,.99,phase);
      const width=(hot?.019:drop?.017:.007+.007*rng(8))*(1-.32*phase)*small*(perf?1:.83);
      const color=[1,.18+.57*heat,.012+.275*heat**2];
      ray(glow,tail,head,width*(hot?5:3.6),[1,.26,.025],fade*(hot?.50:.33),true);
      ray(cores,tail,head,width,color,fade*(hot?1.29:1.1),false);
      if(t>hit&&t-hit<1.36){
        const b=atTime(hit);
        planeFlash('s01003',b,scale(right,.118),scale(up,.067),0,(1-sm(.03,1.36,t-hit))*.94,[1,.45,.12])
      }
    }
    sheet(glow,true);sheet(cores,true)
 }
