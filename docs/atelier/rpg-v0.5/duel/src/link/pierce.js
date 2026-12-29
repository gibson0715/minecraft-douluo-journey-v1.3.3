 // R279. The two cosmetic phases share one hit. No call to damage, recoil, crit, hit audio or a hit stop.
 function returnBlood(t,q,hero,enemy,quality,out) {
    const pair=q.extraction,full=quality==='full';
    const age=t-CONTACT-q.contact,dt=age-pair.release;
    if(age<0||dt>4.9)return;
    const mark=enemy.dat.subarray(16,32);
    const sh=mv(pair.localIn,pair.localOut,sm(0,pair.release,age));
    const wound=fromChest(mark,sh),outward=norm(add(scale(axis(mark,0),.51),axis(mark,2)));
    const P=add(wound,scale(outward,.029));
    const scar=[.201,.004,.015],wine=[.401,.006,.016],rub=[.69,.015,.029],glow=[.967,.162,.141],tint=full?1:.7;
    function bead(pos,velocity,r,tail,alpha,seed){
      const D=unitOr(velocity,viewUp);
      const across=unitOr(cross(D,sub(viewEye,pos)),viewRight);
      if(alpha<.01||pos[1]<.016||len(sub(viewEye,pos))<.53||r<.001)return;
      const band=[],f=[0,.26,.53,.745,.9,.974,1],w=[0,.194,.55,1,.896,.564,0];
      for(let i=0;i<f.length;i++){
        const o=add(pos,scale(D,-tail*(1-f[i]))),pt=(x,c,a)=>[...add(o,scale(across,x*w[i]*r)),...c,a*alpha*tint];
        band.push([pt(-1.13,scar,0),pt(-.87,scar,.93),pt(-.29,seed%2===0?wine:rub,1),pt(.26,rub,1),pt(.46,i===3?glow:rub,.94),pt(.83,scar,.83),pt(1.11,wine,0)])
      }
      strip(out,band)
    }
    // Small dark pressure mark is bound to the moving chest. Nothing sticks to the viewer.
    if(dt<2.78){
      const a=sm(0,.158,age)*(1-sm(.31,2.78,dt));
      const R=unitOr(cross(outward,[0,1,0]),viewRight),V=axis(mark,1);
      const H=add(P,scale(V,.012)),r=.038+.013*bell(age,0,.58,1.84);
      ellipse(out,H,scale(R,r*1.41),scale(V,r*.69),scar,a*.98*tint,[0,.43,.74,1],[1,.986,.81,0],.21);
      ellipse(out,add(H,scale(outward,.007)),scale(R,r*.92),scale(V,r*.328),wine,a*.89*tint,[0,.32,.86,1],[1,.98,.76,0],.16);
      if(age<2.5){
        const axis0=scale(hero.axis,-1),r=.011;
        const streak=[add(P,scale(axis0,.039)),add(P,scale(axis0,.091)),add(P,scale(axis0,.15))];
        chargeLine(out,streak,r,[[-1,scar,0],[0,wine,.98],[.61,rub,.94],[1,wine,0]],.55,()=>a*(1-sm(.68,1.7,age)))
      }
    }
    // Ingress. Small isolated drops fly past the far side along the stab. No fan yet.
    if(age<3.81){
      const D=pair.initialAxis,side=unitOr(cross(D,[0,1,0]),[-1,0,0]);
      for(let i=0;i<(full?5:3);i++){
        const seed=i*3.079+18.003,A=age-.037-.234*dice(seed);
        if(A<0)continue;
        const base=add(q.point,scale(side,.068));
        const V=add(scale(D,.257+.226*dice(seed+7)),add(scale(side,.079+.189*dice(seed+2)),[0,.291*dice(seed+3)-.042,0]));
        const b=add(base,scale(V,A));b[1]-=.059*A*A;
        const r=(.007+.010*dice(seed+1))*sm(0,.29,A);
        bead(b,sub(V,[0,.118*A,0]),r,r*(3.21+2.47*dice(seed+2)),1-sm(1.218,2.88,A),i)
      }
    }
    if(dt<0)return;
    // During draw the endpoints are the moving mark and the actual leaving blade.
    const snap=1.26;
    const curve=(a,k)=>{
       const cut=chestAt(q,pair.release+a);
       const from=add(fromChest(cut,pair.localOut),scale(axesOut(cut),.029));
       const H=followRig(CONTACT+q.contact+pair.release+a,q);
       const tip=add(pointOnWeapon(H,pair.edge-.027*sm(0,snap,a)),scale(axesOut(cut),.021));
       return build(from,tip,a,k)
    };
    function axesOut(b){return norm(add(scale(axis(b,0),.51),axis(b,2)))}
    function build(m,n,a,f){
      const pull=sm(-.083,.943,a);
      const v=mv(m,n,f),arc=Math.sin(Math.PI*f);
      v[1]-=arc*pull*(.035+.087*sm(.47,snap,a));
      v[0]-=arc*pull*(.055+.038*Math.sin(a*3.4));
      return v
    }
    function wetLink(a,b,t0,begin,end,width,alpha,fall){
       if(end<=begin)return;
       const rows=[];
       for(let i=0;i<=20;i++){
        const f=mix(begin,end,i/20),p=build(a,b,t0,f);
        p[1]-=fall;
        const delta=sub(build(a,b,t0,f+.013),build(a,b,t0,f-.013));
        const axis0=unitOr(cross(delta,sub(viewEye,p)),viewUp);
        const neck=1-sm(.7,1.31,t0)*.91*Math.exp(-((f-.52)**2)/.008);
        const r=width*(.422+.698*Math.sin(Math.PI*i/20)**.94)*neck;
        const at=(d,c,m)=>[...add(p,scale(axis0,d*r)),...c,m*alpha*tint];
        rows.push([at(-1.29,wine,0),at(-.87,scar,.96),at(-.07,wine,1),at(.19,rub,1),at(.41,glow,.89),at(.6,rub,1),at(1.16,wine,0)])
       }
       strip(out,rows)
    }
    if(dt<=snap){
       const b=add(pointOnWeapon(hero,pair.edge-.027*sm(0,snap,dt)),scale(outward,.021));
       const a=sm(-.054,.258,dt);
       wetLink(P,b,dt,0,1,.019-.009*sm(.33,snap,dt),a,0);
       if(full&&dt<1.03)wetLink(add(P,[0,.029,0]),add(b,[-.021,-.021,.027]),dt,0,1,.009,a*(1-sm(.5,.934,dt)),0)
    }else{
       const h=dt-snap;
       if(h<.75){
         const P0=curve(snap,0),P1=curve(snap,1),u=sm(0,.67,h),width=.014-.005*u;
         wetLink(P0,P1,snap,0,.511*(1-u),width,1-u,.12*h*h);
         wetLink(P0,P1,snap,.512+.488*u,1,width,1-u,.12*h*h)
       }
       for(let j=0;j<(full?5:3);j++){
         const u=.29+j*.12,s0=curve(snap,u),H=h-j*.022;if(H<0)continue;
         const v=add(scale(pair.depart,.134+.154*dice(6*j+3)),[.128*(dice(3+j)-.72),.171*(dice(18.4*j+1)-.59),.035]);
         const p=add(s0,scale(v,H));p[1]-=.08*H*H;
         const r=.008+.0118*dice(11+j);bead(p,sub(v,[0,.16*H,0]),r,r*(2.29+2.1*dice(j+2)),1-sm(1.13,3.08,H),j)
       }
    }
 }
