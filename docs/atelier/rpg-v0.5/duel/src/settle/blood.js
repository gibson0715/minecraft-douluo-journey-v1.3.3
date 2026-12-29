 let viewEye,viewUp,viewRight;
 const glow=[],fog=[],scratches=[];
 const dice=i=>{let a=Math.sin(i*12.76312+2.14)*41322.6156;return a-Math.floor(a)};
 const unitOr=(v,backup)=>len(v)>.0001?norm(v):backup;
 function ellipse(out,o,x,y,color,intensity,rad=[0,.073,.225,.52,1],gain=[1,.91,.46,.112,0],rag=0){
   if(intensity<.006)return;
   const rows=[],steps=20;
   for(let i=0;i<=steps;i++){
    const t=i*Math.PI*2/steps,dir=add(scale(x,Math.cos(t)),scale(y,Math.sin(t)));
    const r=1+rag*(dice(i%steps+1.1)-.5);
    rows.push(rad.map((u,j)=>[...add(o,scale(dir,u*r)),...color,intensity*gain[j]]))
   }
   strip(out,rows)
 }
 function chargeLine(out,points,width,style,taper=0,weight=null){
   if(points.length<2||width<=.0001)return;
   const rows=[];let prev=null;
   for(let i=0;i<points.length;i++){
    const p=points[i],v=sub(points[Math.min(points.length-1,i+1)],points[Math.max(0,i-1)]),eye=sub(viewEye,p);
    let right=unitOr(cross(v,eye),prev||viewRight);
    if(prev&&dot(right,prev)<0)right=scale(right,-1);
    prev=right;
    const f=i/(points.length-1),r=width*(1-taper*f),G=weight?weight(f):1;
    rows.push(style.map(([s,col,k])=>[...add(p,scale(right,s*r)),...col,G*k]))
   }
   strip(out,rows)
 }
 // A fluid fan: the root stays on the edge. The lip rolls, stretches and
 // detaches. Every satellite is born at an actual point of the moving lip.
 function bladeBlood(t,Q,verts){
   if(Q.c.strength==='off')return;
   const full=Q.c.strength==='full',v=Q.v,dense=v.volley&&v.hits.length>1;
   const amplitude=(full?1:.727)*(Q.aim===0?.83:1);
   const dark=[.114,.005,.019],berry=[.321,.005,.024],red=[.566,.006,.021],hot=[.755,.021,.036],glint=[.946,.19,.147];
   
   const R=dice,asym=(i)=>R(i)*2-1;
   // R278. One authoritative torso crossing, not a new hit for every particle.
   const jobs=[{at:0,p:Q.wound.p,dir:Q.wound.tangent,index:Q.aim+1,grade:Q.grade,fin:false}];
   function droplet(p,vel,size,tail,alpha,key){
     if(size<.00046||alpha<.009||p[1]<.006)return;
     // Aligned with flight rather than a vertical cone. Very near camera
     // drops get thinner. This also eliminates sharp spinning red pyramids.
     const camD=len(sub(p,viewEye));
     const visible=sm(.64,2.21,camD);
     if(visible<.008)return;
     const D=unitOr(vel,viewRight),Rgt=unitOr(cross(D,sub(viewEye,p)),viewUp);
     const r=size*(.52+.48*visible),len0=clamp(tail,r*2.08,r*14.1),section=[];
     const pal=key%4===0?[.44,.011,.028]:key%3===0?[.359,.006,.018]:[.63,.017,.036];
     const offset=(dice(key+8)-.5)*r*.51;
     const head=[0,.294,.609,.797,.921,.979,1],width=[0,.313,.856,1,.81,.39,0];
     for(let i=0;i<head.length;i++){
       let f=head[i],M=add(add(p,scale(D,-(1-f)*len0)),scale(Rgt,offset*Math.sin(f*Math.PI)));
       let rad=r*width[i],color=mv(pal,hot,.21+.29*Math.sin(f*4)),a=alpha*(.36+.64*visible)*sm(-.09,.59,f);
       let row=(u,tint,op)=>[...add(M,scale(Rgt,rad*u)),...tint,a*op];
       section.push([row(-1.17,berry,0),row(-.771,dark,.759),row(.063,color,1),
        row(.386,i===3&&key%3===0?[.854,.106,.073]:color,.968),row(.87,berry,.722),row(1.16,berry,0)])
     }
     strip(verts,section)
   }
   function touch(P,V,r,age,k,opacity){
     if(age<0||age>60||r<.0016)return;
     const D=unitOr([V[0],0,V[2]],[1,0,0]),T=cross(D,[0,1,0]);
     const R=r*(1.28+1.35*sm(0,.875,age)),visible=(1-sm(16,60,age))*opacity;
     const O=add([P[0],.008+.00019*(k%11),P[2]],scale(D,R*.31));
     const W=clamp(len([V[0],V[2]])*1.42,.148,.72);
     ellipse(verts,O,scale(D,R*(1+W)),scale(T,R*.752),[.235,.009,.023],visible*.812,[0,.48,.86,1],[1,.962,.765,0],.463);
     if(r>.014&&age<.932){
       for(let j=-1;j<=1;j++){
        const A=add(scale(D,.042+.114*dice(k*11.62+j)),scale(T,.056*j)),sp=add(scale(A,age*1.561),[0,.24*age*(1-age),0]);
        droplet(add(P,sp),add(A,[0,.224-.49*age,0]),r*.232,r,visible*(1-age),k+j)
       }
     }
   }
   function liquidRow(p,basis,w,alpha,pos,k,tm){
     const edge=(x,col,z=1)=>[...add(p,scale(basis,x*w)),...col,z*alpha];
     const spec=Math.pow(.5+.5*Math.sin(18.4*pos-2.11*tm+k),9);
     const rim=.421+.093*Math.sin(pos*12+tm+k*3);
     const lit=mv(hot,glint,.806*spec);
     return [edge(-1.095,berry,0),edge(-.899,dark,.874),edge(-.591,berry),edge(-.142,red),
      edge(rim-.136,hot,.966),edge(rim,lit),edge(rim+.079,red),edge(.8,berry,.979),edge(1.071,dark,0)]
   }
   for(const job of jobs){
    const {at,grade,fin,dir,index,edge}=job;
    const hard=grade!=='normal',brk=grade==='break'||grade==='both';
    const seal=false,delay=brk?.838:0,age=t-at-delay;
    if(age>67)continue;
    let origin=job.p;
    const U=norm(dir),V=unitOr(cross(U,Q.wound.normal),[0,1,0]),W=norm(cross(U,V));
    const along=(x,y,z)=>add(scale(U,x),add(scale(V,y),scale(W,z)));
    const A=amplitude*(hard?brk?1.084:1:.716)*(seal?1.084:1)*(edge&&dense?.746:1);
    if(age<0){
     const squeeze=1-sm(-delay,0,age);
     const line=[add(origin,scale(U,-.108-.15*squeeze)),origin,add(origin,scale(U,.176+.145*squeeze))];
     chargeLine(verts,line,.024+.032*squeeze,[[-1,dark,0],[-.68,berry,.91],[0,hot,1],[.58,red,1],[1,dark,0]],.2);
     continue
    }
    const seed=18.215*index+7.103;
    const life=hard?(brk?4.42:3.889):2.744;
    const count=hard?(full?8:5):edge?2:3;
    for(let j=0;j<count;j++){
      const key=seed+j*1.732,large=j<3,echo=j===2&&hard||j>3&&j%3===1;
      const a0=j===0?0:.051+.183*R(key+41),tau=age-a0;
      if(tau<0)continue;
      const L=life*(large?.931+.121*R(key+14):.61+.195*R(key)),n=clamp(tau/L);
      const reach=A*(large?[1.22,.914,.718][j]:.61+.847*R(key+.4))*(echo?-1:1);
      const tilt=large?[.461,-.084,-.316][j]:asym(key+3.28)*.973;
      const depth=large?[-.32,-.498,.21][j]:-.383+.463*asym(key-.6);
      const width=A*(large?[.086,.066,.046][j]:.012+.0176*R(key+36))*(hard?1:.569);
      const G=.087+.021*R(key+3.912);
      function flow(tm,x){
        const f=clamp(tm/L),pulse=1-Math.exp(-tm*(brk?1.23:1.65)),r=sm(.127,.742,f);
        const a=reach*(pulse*(.737*x+.241*x*x)+.248*r+.158*f*x);
        const b=A*pulse*(tilt*(.66*x*x+.17*x)+.115*Math.sin(x*(2.57+j*.318)+j*.651)*x);
        const c=depth*A*(.077+.674*x*x)*pulse;
        const P=add(origin,along(a,b,c));
        P[1]+=(hard?.06:.037)*tm*x-.5*G*tm*tm*(.315+.63*x);
        return P
      }
      // Shed beads off the actual lip. Birth point, velocity and shade follow the cut, never a free particle cone.
      if(hard && large && tau>=.33 && tau<4.74){
        const m=full?8:4;
        for(let k=0;k<m;k++){
          const z=71.2*j+seed+18.23*k,born=.31+.648*R(z+2),dt=tau-born;
          if(dt<=0)continue;
          const x=.79+.206*R(z),p=flow(born,x);
          const launch=add(scale(sub(flow(born+.03,x),flow(born-.03,x)),8.81),along(.133+.189*R(z+3),.26*asym(z+4),.09*asym(z+6)));
          const d=add(p,scale(launch,dt));d[1]-=.059*dt*dt;
          const rad=A*(.007+.014*R(z+5))*sm(0,.17,dt)*(1-sm(1.38,3.14,dt));
          droplet(d,sub(launch,[0,.118*dt,0]),rad,rad*(3.55+4.2*R(z+.42)),.939,k+13*j)
        }
      }
      if(n<1){
       const rows=[],steps=large?30:14;
       const tail=sm(.139,.931,n)*.797;
       for(let i=0;i<=steps;i++){
        const x=tail+(1-tail)*i/steps,p=flow(tau,x);
        const mark=(x-tail)/(1-tail),C=Math.max(0,Math.sin(mark*Math.PI)),f=sm(.29,.908,n);
        const stretch=(.872+.167*Math.sin(x*17.52+key+tau*.413)+.088*Math.cos(x*38.27-2*key));
        const scallop=1-(.39+.54*f)*Math.pow(Math.abs(Math.sin(14.61*x+key+.42*tau)),7);
        const detach=large?sm(.11,.53,n)*sm(.42,1,mark):0;
        const neck=1-detach*Math.pow(Math.abs(Math.cos(17*x+key+tau*1.53)),5);
        const rr=width*Math.pow(C,.684)*stretch*scallop*neck*(1-.74*f)*sm(-.029,.45,tau);
        const B=norm(add(scale(V,1-.29*x),scale(W,.582*Math.sin(x*4.6+j-.394*tau))));
        const alpha=(large?.922:.758)*(1-sm(.558,1,n))*sm(0,.061,p[1]);
        p[1]=Math.max(.012,p[1]);
        rows.push(liquidRow(p,B,rr,alpha,x,key,tau))
       }
       strip(verts,rows)
      }
      const flecks=hard?(large?full?8:4:3):large?2:0;
      for(let h=0;h<flecks;h++){
        const K=key*3.347+h,drop=.274+R(K+.51)*1.087;
        if(tau<drop)continue;
        const x=.373+.612*R(K+31.76),base=flow(drop,x);
        if(base[1]<=.031)continue;
        const bias=along(.142*asym(K+10),.154*asym(K+8),.141*asym(K+6));
        const speed=add(scale(sub(flow(drop+.04,x),flow(drop-.04,x)),6.32),scale(bias,A));
        speed[1]+=.034+.051*R(K-.823);
        const vel=scale(speed,Math.min(1,.417/Math.max(.0001,len(speed))));
        const span=(vel[1]+Math.sqrt(vel[1]*vel[1]+2*G*base[1]))/G;
        const el=tau-drop,f=clamp(el,0,span),D=add(base,scale(vel,f));D[1]=Math.max(.011,D[1]-.5*G*f*f);
        const heavy=large&&h<2&&hard;
        const r=(heavy?.022+.009*R(K*4.6):.005+.011*R(K-.379))*A;
        const drift=sub(vel,[0,G*f,0]),alpha=(hard?.923:.682)*(1-sm(hard?3.59:1.22,hard?6.03:2.23,el));
        if(el>=span){if(hard&&span<5.481)touch(D,drift,r,el-span,(j+1)*17+h,.866*(1-sm(3.59,5.481,span)));continue}
        if(alpha<.018)continue;
        const size=r*sm(-.095,.361,f)*(1-.274*sm(1,4.75,f));
        droplet(D,drift,size,Math.min(f+.047,heavy?.48:.373)*len(drift),alpha,h+13*j);
        if(heavy&&n<.896&&el<.784){
         const stem=flow(tau,x),path=[stem,mv(stem,D,.33),D];
         chargeLine(verts,path,r*.746,[[-1,berry,0],[0,red,alpha],[1,berry,0]],.51,u=>(1-sm(.183,.784,el))*(1-.639*Math.sin(Math.PI*u)))
        }
      }
    }
    if(hard&&age<3.31){
     for(let j=0;j<(full?51:17);j++){
      const k=seed+13.38*j,p=age-.734*R(k+.91);
      if(p<=0)continue;
      const D=along((R(k)*1.41-.37)*.712,.35*asym(k+.59),.22*asym(k+7.12));
      const end=add(origin,scale(D,A*p*.883));end[1]-=.041*p*p;
      const w=.0034+.0083*R(k+2.13);
      droplet(end,D,w,w*(3.16+4.47*R(k+87.3)),.787*sm(-.04,.284,p)*(1-sm(.843,2.422,p)),13+j)
     }
    }
   }
 }