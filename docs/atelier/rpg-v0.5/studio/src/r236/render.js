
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
 /*FRACTURE*/
 /*VOLT*/
 /*SLASH*/
 function scatter(t,q,F){
   const v=q.v,hard=v.strong||!v.direct,life=t-v.burst;
   if(!F.active)return;
   const o=originOf(q);
   const spark=['shock','charged'].includes(v.source);
   const fire=v.source==='burn',toxin=v.source==='toxin',ice=v.source==='frost';
   if(life<0)return;
   const piecesOn=F.details;
   if(piecesOn){
    const key=q.c.strength==='off'?0:1;
    if(shardFor!==q||piecesShade!==key){
     disposePieces();shardSet=partition(q);shardFor=q;piecesShade=key
    }
    for(let piece of shardSet){
     const {pose:u,fade}=placeShard(piece,life,q);
     const core=v.source==='shock',j=piece.id;
     const ink=core?life<.47?0x82b0cc:life<1.24?0x7f7176:0x493c4b:fire?0xb64420:toxin?0x8bc064:ice?0xa6deff:0xfff0e8;
     if(fade>.007)draw(piece.mesh,modify(u,0,0,0,fade,fade,fade),ink);
     if(spark&&fade>.013&&life<7)liveNode(q,piece,u,fade,life);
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
   if(v.direct||v.source==='shock')return;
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

 }
 let piecesShade=-1;


 // Coherent sheets, stretched ligaments, tumbling globs and splashes share
 // one deterministic flight per contact. No camera coordinates enter the path.
 /*LIQUID*/
 function edgeFx(t,Q,F){
  const v=Q.v,all=[];
  slashGraph(t,Q,F);
  electricGraph(t,Q,F);
  if(v.fatal&&v.source!=='shock'&&!v.direct&&t>=Q.third+1.41&&t<v.burst){
   const M=add(body(t,Q).p,[-.036,.946,-.118]),w=sm(Q.third+1.41,v.burst,t);
   for(let j=0;j<6;j++){
    const A=j*2.40+t*.09,origin=add(M,scale([Math.cos(A),Math.sin(2.316*A),Math.sin(A)],.71-.362*w));
    {const r=poseAt(origin,A,0,t*.44);draw(gem,modify(r,0,0,0,.047,.119,.062),v.source==='burn'?0xff8037:v.source==='toxin'?0x9bd145:0xa1dfff,3)}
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
 function sheet(points,additive=false){
  if(!points.length)return;
  g.bindBuffer(g.ARRAY_BUFFER,batch);g.bufferData(g.ARRAY_BUFFER,new Float32Array(points),g.STREAM_DRAW);
  g.vertexAttribPointer(posAttr,3,g.FLOAT,false,28,0);g.vertexAttribPointer(rgb,4,g.FLOAT,false,28,12);
  g.uniform3f(loc.tint,1,1,1);g.uniform1i(loc.kind,2);g.uniformMatrix4fv(loc.model,false,I);
  g.enable(g.BLEND);g.depthMask(false);g.blendFunc(g.SRC_ALPHA,additive?g.ONE:g.ONE_MINUS_SRC_ALPHA);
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
    [[-5.77,2.44,-1.45],[0,1.81,1.16],40.32],
    [[-3.05,1.80,-1.216],[.0,1.219,2.501],35.2]
  ][k];
  const f=norm(sub(tar,eye)),r=norm(cross(f,[0,1,0])),u=cross(r,f);
  viewEye=eye;viewRight=r;viewUp=u;
  g.uniform3fv(loc.eye,eye);g.uniform3fv(loc.front,f);g.uniform3fv(loc.rightward,r);g.uniform3fv(loc.upward,u);
  g.uniform1f(loc.invtan,1/Math.tan(fov*Math.PI/360))
 }
 return (t,S,camera)=>{
   g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);cam(camera);beginDischarge(t,S);
   ground([],1,t*4);stage();
   const ac=aero(t,S);
   shadow([ac.dat[12],0,ac.dat[14]]);
   const F=deathClock(t,S);if(!F.breakNow||F.age<4)shadow(body(t,S).p);for(const o of S.crowd)shadow(observer(t,S,o).p);
   hero(ac.dat,false,t*4);
   let st=body(t,S),marks=contacts(t,S);
   for(const o of S.crowd)spar(observer(t,S,o),o.id,S.pair?.id===o.id?t-S.pair.t:-1);
   if(!F.breakNow||!F.details||!F.active)debugParts=0;
   if(shardFor&&(shardFor!==S||!F.details||!F.active))disposePieces();
   if(!F.breakNow)spar(F.ready?body(Math.min(t,S.v.source==='shock'?S.v.burst:S.v.floorStart),S):st,0,marks.length?t-marks[marks.length-1][0]:-1);
   else scatter(t,S,F);
   crease(t,S);trail(t,S);flash(t,S);edgeFx(t,S,F);finishDischarge(t,S);
 }
}
