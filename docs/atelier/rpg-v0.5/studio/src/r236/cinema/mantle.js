 // An original translucent vulpine ward. Its triangles are independent
 // of the sparring rig: neither the face nor the limbs of the actor are cut.
 function foxWard(t,variant){
   if(t< -6.5||t>19)return 0;
   const axe=variant==='maul',bolt=variant==='thunder',blade=!axe&&!bolt;
   const unseal=sm(-6.5,-1.65,t),b=sm(5.58,13.38,t),spread=1-Math.exp(-Math.max(0,t-5.58)*.261);
   const fade=unseal*(1-sm(9.35,16.38,t));
   const hit=bell(t,-.11,3.42,7.2),hot=bell(t,4.97,6.43,10.05);
   const press=axe?hit:bolt?.47*hit:.16*hit;
   const size=.68+.245*unseal-.17*press;
   const Y=1.297-.093*press+.03*Math.sin(t*.212),Z=1.669+.127*press;
   const R0=.53*(1-sm(1.5,11.1,t)),sa=Math.sin(R0),ca=Math.cos(R0);
   const place=(x,y,z)=>[x*ca+z*sa,Y+y,Z-x*sa+z*ca];
   const gold=[1,.654,.256],pearl=[1,.776,.793],rose=[.937,.068,.241],hotPink=[.972,.272,.512],iris=[.413,.062,.252],shadow=[.182,.019,.132],lav=[.567,.196,.464];
   const layer=[],rims=[];
   const xy=([x,y,z=0])=>[x*size,y*size,z*size];
   const key=a=>.741*a[0]+.651*a[1]-.029;
   function pose(p,s,part){
     const [x,y,z]=xy(p);
     const dent=.322*press*Math.exp(-4.9*(x*x+y*y));
     const twist=(1-1.736*dice(part*31.44))*.179*b;
     let u=x*Math.cos(twist)-y*Math.sin(twist),h=x*Math.sin(twist)+y*Math.cos(twist);
     if(blade){u+=s*spread*.515;h+=s*spread*.418}
     else{
      const m=(.47+.59*dice(part+6.37))*spread;
      const d=unitOr([u,h,0],[.7*s,.4,0]);
      u+=d[0]*m+s*.096*b;h+=d[1]*m
     }
     h+=.189*spread+.143*b*Math.sin(part*4)-.151*b*b;
     return place(u,h,z+dent+b*.335*Math.cos(part*9.13))
   }
   function clip(tri,s){
     const out=[];
     for(let i=0;i<tri.length;i++){
       const a=tri[i],p=tri[(i+1)%tri.length],A=s*key(a),B=s*key(p);
       if(A>=0)out.push(a);
       if((A>=0)!==(B>=0))out.push(mv(a,p,A/(A-B)))
     }
     return out
   }
   const face=(tri,c,alpha,id,edge=false)=>{
     for(const side of [-1,1]){
       const q=blade?clip(tri,side):side<0?[]:tri;
       if(q.length<3)continue;
       const p=q.map(a=>pose(a,side,id));
       const tint=mv(c,[1,.672,.73],.17*hot);
       const a=alpha*fade*(1-.36*b);
       for(let i=1;i+1<p.length;i++)for(const j of [0,i,i+1])layer.push(...p[j],...tint,a);
       if(edge&&fade>.013)chargeLine(rims,p.concat([p[0]]),.014,[[-1,rose,0],[0,gold,.641*fade],[1,hotPink,0]],.125)
     }
   };
   // Seven tapered trails fold into a fan behind the mask. Each bends
   // in depth and splits at the very same plane as the central facets.
   for(let i=-3;i<=3;i++){
    const j=i+3,spread0=i*.536,dir=Math.sign(i||1);
    const x0=.147*dir,z0=.055,sx=Math.sin(spread0),cy=Math.cos(spread0);
    let prev=null;
    for(let k=0;k<=20;k++){
     const f=k/20,h=Math.sin(f*Math.PI);
     const x=x0*(1-f)+1.623*sx*f+dir*.312*h*h+.121*Math.sin(5.58*f+i*3.5+t*.176)*f;
     const y=-.639+.486*f+1.432*cy*f+.321*h-.144*Math.sin(f*5.9+i*1.8)*f;
     const z=z0+.311*h+.217*f+.228*Math.sin(f*3.577+i)*f;
     const w=(.081+.185*h)*Math.pow(Math.max(0,h),.51)*(.716+.25*Math.cos(i*2));
     const q=[-1,-.61,.156,.81,1].map((v,h0)=>[x+cy*w*v,y-sx*w*v,z-.136*(1-Math.abs(v))]);
     if(prev){
       for(let h0=0;h0<4;h0++){
        const A=[prev[h0],prev[h0+1],q[h0+1],q[h0]];
        face(A,[hotPink,iris,rose,pearl][h0],(.45+.31*f)*(h0===1?.724:1),j+1)
       }
       const p1=pose(prev[4],key(prev[4])>0?1:-1,j+1),p2=pose(q[4],key(q[4])>0?1:-1,j+1);
       if(!blade||key(q[4])*key(prev[4])>=0)chargeLine(rims,[p1,p2],.013,[[-1,rose,0],[0,gold,fade*.631],[1,iris,0]])
     }
     prev=q
    }
   }
   for(let s of [-1,1]){
     const half=p=>[s*p[0],p[1],p[2]],tri=(pts,c,a,n,edge=false)=>face(pts.map(half),c,a,n+(s<0?19:0),edge);
     const tip=[.743,.957,-.072],outer=[.599,.091,-.133],base=[.185,.392,-.123];
     const center=[0,.169,-.362],brow=[.292,.328,-.274],nose=[0,-.592,-.434],muzzle=[.219,-.438,-.322],cheek=[.697,-.178,-.171];
     tri([tip,outer,base],rose,.923,11,true);
     tri([[.658,.769,-.088],[.532,.186,-.162],[.281,.341,-.164]],shadow,.937,11);
     tri([[.645,.782,-.109],[.424,.373,-.198],[.372,.352,-.181]],gold,.876,11);
     tri([base,outer,brow],pearl,.794,12);
     tri([[0,.478,-.219],base,brow,center],iris,.926,13,true);
     tri([center,brow,outer,cheek],rose,.874,14);
     tri([center,cheek,muzzle],lav,.902,15,true);
     tri([cheek,[.49,-.35,-.176],muzzle],hotPink,.917,15);
     tri([muzzle,[.432,-.387,-.251],nose],gold,.958,16);
     tri([center,muzzle,nose],pearl,.922,17);
     tri([[0,.289,-.38],[.102,-.203,-.375],nose],hotPink,.864,17);
     tri([[.091,-.139,-.371],[.314,.012,-.342],[.556,.099,-.23],[.334,-.162,-.345],[.216,-.211,-.365]],shadow,.997,18);
     tri([[.112,-.143,-.393],[.489,.02,-.311],[.293,-.141,-.367],[.238,-.165,-.391]],gold,1,18,true);
     tri([[.782,-.183,-.175],[.444,-.052,-.245],[.656,-.249,-.198]],gold,.919,18);
     tri([[.809,-.274,-.093],[.377,-.224,-.327],[.582,-.323,-.206]],hotPink,.837,18);
     tri([[0,-.594,-.462],[.078,-.492,-.456],[0,-.483,-.463]],shadow,1,17)
   }
   face([[0,.482,-.281],[.088,.271,-.378],[0,.106,-.421],[-.088,.271,-.378]],gold,1,29,true);
   face([[0,.409,-.309],[.032,.273,-.394],[0,.168,-.436],[-.032,.273,-.394]],pearl,.954,29);
   sheet(layer);sheet(rims,true);
   const core=place(.0,.008,-.421+.31*press);
   bloom(core,.901,.23*fade,[.943,.052,.233]);bloom(core,.328,.4*hot,gold);
   if(blade&&t>=-.44&&t<8.953){
     const a=place(-.823,.938,-.526),d=place(.819,-.929,-.532);
     const z0=sm(-.51,1.13,t),f=1-sm(5.8,8.93,t);
     chargeLine(glow,Array.from({length:21},(_,j)=>mv(a,d,z0*j/20)),.032,[[-5,hotPink,0],[-1,rose,.77],[0,pearl,1],[.626,gold,.809],[4,gold,0]],.2,i=>f*Math.sin(i*Math.PI)**.51);
     bloom(mv(a,d,z0),.328,f*.738,pearl)
   }
   if(axe&&t>=0&&t<9.81){
    for(let h=0;h<11;h++){
      const a=2.4*h+.28,L=.478+.478*dice(h+5.23),path=[];
      for(let i=0;i<=7;i++){
       const f=i/7,angle=a+.187*(dice(i*7+h*.79)-.5);
       path.push(place(Math.cos(angle)*f*L,Math.sin(angle)*f*L,-.548+.036*f))
      }
      const x=sm(.1+h*.149,3+h*.108,t);
      chargeLine(glow,trim(path,0,x),.019,[[-2,rose,0],[0,gold,1],[2,rose,0]],.78,f=>(1-sm(6.57,9.81,t))*.947);
    }
    bloom(core,.557,hit,gold)
   }
   if(bolt&&t>=-1.73&&t<13.98){
    const entry=place(-.58,.369,-.418),tm=t-5.58;
    if(t<6.6){
      current([-.32,1.418,.564],entry,54,t,.034,.878*(1-sm(1,4.57,t)),{forks:3,high:sm(-1.73,.0,t)});
      current(entry,core,545,t,.042,.865*(1-sm(5.36,6.6,t)),{high:sm(0,2.3,t),forks:2})
    }
    for(let j=0;j<9;j++){
      const d=j*2.4,L=.686+.541*dice(5*j+1.53),a=place(Math.cos(d)*L,Math.sin(d)*L,-.397-.096*dice(j-8.1));
      const r=tm<0?sm(.412+.196*j,3.08+.119*j,t):.83*(1-sm(1.36,5.87,tm));
      if(tm<0)current(a,core,51+j,t,.021,r*.68,{high:r,forks:1});
      else current(core,add(a,scale(sub(a,core),.39)),51+j,t,.03+.014*(j%2),r,{high:sm(-.12,.73,tm),low:.61*sm(1.1,4.6,tm),forks:2});
    }
    glowKnot(core,.639,hit*.383+hot*.667);
    if(tm>=.2){
     const floor=[0,.021,1.594];hotSurface(floor,4,.933,tm,sm(.1,1,tm)*(1-sm(4,8,tm)));
     for(let j=0;j<5;j++)current(floor,add(floor,[Math.cos(j*2.4),0,Math.sin(j*2.4)]),719+j,tm,.024,(1-sm(2.9,7.84,tm))*.697,{ground:true,high:sm(.1,1.381,tm),forks:2})
    }
   }
   if(t>5.58){
    for(let j=0;j<41;j++){
      const a=j*2.4+.177,r=dice(j+13.11),f=clamp((t-5.58-j%3*.195)/(5+7*dice(j+67)));
      if(f<=0||f>=1)continue;
      const u=1-(1-f)**2,L=.365+r*.976;
      const dir=blade?norm([.872*(j%2?1:-1)+Math.cos(a)*.37,.684*(j%2?1:-1)+Math.sin(a)*.77,.251*Math.sin(j)]):[Math.cos(a),Math.sin(a),Math.sin(j*.482)*.735];
      const P=add(core,scale(dir,.17+u*L));P[1]=Math.max(.081,P[1]+.716*f-1.183*f*f);
      const s=.073*(1-f)*(.5+r*.723),m=poseAt(P,7.17*f+j,a+f*7.2,j);
      draw(gem,modify(m,0,0,0,s*.48,s*1.41,s*.657),bolt?0x9adbff:j%3?0xf585ae:0xffd386,3);
      bloom(P,2.83*s,.446*(1-f),bolt?iceColor:j%2?gold:hotPink)
    }
   }
   return layer.length/21
 }