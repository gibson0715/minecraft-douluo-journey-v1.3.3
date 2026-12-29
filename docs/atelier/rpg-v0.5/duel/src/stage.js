function make(canvas) {
 const g=canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:true});
 if(!g)throw Error('WebGL 2');
 const prog=g.createProgram();
 for(let [type,src]of[[g.VERTEX_SHADER,V],[g.FRAGMENT_SHADER,F]]){const sh=g.createShader(type);g.shaderSource(sh,src);g.compileShader(sh);if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));g.attachShader(prog,sh)}
 g.linkProgram(prog);if(!g.getProgramParameter(prog,g.LINK_STATUS))throw Error(g.getProgramInfoLog(prog));g.useProgram(prog);
 g.useProgram(prog);
 const loc=Object.fromEntries(['model','eye','front','rightward','upward','invtan','tint','kind','storm'].map(n=>[n,g.getUniformLocation(prog,n)]));
 const pos=g.getAttribLocation(prog,'pt'),rgb=g.getAttribLocation(prog,'rgb');g.enableVertexAttribArray(pos);g.enableVertexAttribArray(rgb);
 g.clearColor(.072,.133,.181,1);g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);
 const buffers=new Map();
 let curSide=0;let gather=null; function draw(ar,m,tint=0xffffff,kind=0){if(gather){gather(ar,m,tint,kind);return}
  if(!ar||ar.length===0)return;
  if(curSide===1){
   const pal={0x162b46:0x502939,0x1b375c:0x602937,0x253b54:0x5c2930,0x203247:0x91372d,0x22446a:0x581f29,0x152b44:0x41202d,0x102039:0x331f29,0x263c54:0x321929,0x19273a:0x271622,0x273d55:0x80302b,0x86dfef:0xf7b85e,0x8ee2f5:0xffad66,0x193449:0xa2442b};
   tint=pal[tint]??tint;
  }
  let b=buffers.get(ar);
  if(!b){b=g.createBuffer();buffers.set(ar,b);g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,ar,g.STATIC_DRAW)}else g.bindBuffer(g.ARRAY_BUFFER,b);
  const w=kind===2?7:6;
  g.vertexAttribPointer(pos,3,g.FLOAT,false,w*4,0);g.vertexAttribPointer(rgb,w-3,g.FLOAT,false,w*4,12);
  g.uniform3f(loc.tint,(tint>>16&255)/255,(tint>>8&255)/255,(tint&255)/255);
  g.uniform1i(loc.kind,kind);g.uniformMatrix4fv(loc.model,false,m);g.drawArrays(g.TRIANGLES,0,ar.length/w);
 }
 function asset(points,idx){return new Float32Array(idx.flatMap(i=>[...points[i],1,1,1]))}
 const cube=asset(Array.from({length:8},(_,i)=>[i&1? .5:-.5,i&2? .5:-.5,i&4? .5:-.5]),[0,1,3,0,3,2,4,6,7,4,7,5,0,2,6,0,6,4,1,5,7,1,7,3,0,4,5,0,5,1,2,3,7,2,7,6]);
 const gem=asset([[0,1,0],[0,-1,0],[1,0,0],[-1,0,0],[0,0,1],[0,0,-1]],[0,2,4,0,4,3,0,3,5,0,5,2,1,2,4,1,4,3,1,3,5,1,5,2]);
 function box(m,c,x,y,z,w,h,d,k=0){draw(cube,modify(m,x,y,z,w,h,d),c,k)}
 function ground(targets,version,frame){
  box(I,0x254257,0,-.11,8,36,.22,45,1);
  for(let z of [-6,25]){box(I,0x142131,0,1.18,z,42,2.36,.32);box(I,0x344f5c,0,2.39,z,42,.12,.41)}
  for(let x of [-7,7]){
   box(I,0x152534,x,.46,8,.45,.92,34);
   box(I,0x365161,x,.94,8,.55,.06,34);
   for(let z=-4;z<=24;z+=4){box(I,0x223448,x,1.52,z,.54,3.04,.6);box(I,0x83cdc9,x,2.45,z,.56,.09,.62,3);box(I,0x3d5266,x,3.09,z,.77,.1,.77)}
  }
  for(let x=-6;x<7;x+=2){box(I,0x263645,x,1.6,24.7,.48,3.2,.53);box(I,0xffc47c,x,2.69,24.39,.16,.42,.14,3)}
 }
 function hero(dat,first,frame) {
  const B=Array.from({length:17},(_,i)=>dat.subarray(i*16,16*i+16));
  if(!first){
   const head=B[2];
   box(head,0xe1b087,0,.25,0,.5,.5,.5);box(head,0x19273a,0,.452,0,.546,.156,.55);
   box(head,0x263c54,0,.261,-.21,.546,.413,.123);box(head,0x193449,0,.434,.267,.531,.079,.022);
   box(head,0xd3a762,0,.406,.284,.51,.019,.011);draw(gem,modify(head,0,.438,.285,.038,.061,.024),0x86dfef);
   for(let k of [-1,1]){
    box(head,0x193044,k*.231,.344,.125,.076,.199,.259);box(head,0x192732,k*.113,.244,.254,.08,.042,.012);
    box(head,0x1f394f,k*.111,.286,.253,.114,.016,.012);box(head,0x8ee2f5,k*.109,.244,.264,.025,.04,.012);
   }
   box(head,0x273d55,0,.071,.187,.509,.13,.18);box(B[1],0x203247,0,.375,0,.50,.75,.25);
   for(let j of [9,12]){
    box(B[j],0x22446a,0,-.1875,0,.251,.375,.251);
    box(B[j+1],0x152b44,0,-.125,0,.255,.25,.255);box(B[j+2],0x102039,0,-.0625,.032,.26,.124,.335);
    box(B[j+2],0x956f45,0,-.119,.032,.262,.014,.337);
   }
  }
  for(let j of [3,6]){
   const w=first?.1925:.25;
   box(B[j],0x162b46,0,-.125,0,w,.375,w);
   box(B[j+1],0x1b375c,0,-.125,0,w,.25,w);
   if(!(j===6&&first))box(B[j+2],0x253b54,0,-.0625,0,w,.125,w);
  }
  let prev=[];
  for(let [n,o] of mesh.entries()){
   const id=o.i;
   let m=id>=0?B[id]:modify(prev[o.p],o.x,o.y,o.z);
   if(o.i<0){let a=Math.sin(frame*.25*.093-n*.31)*.19;let c=Math.cos(a),s=Math.sin(a);for(let i=0;i<3;i++){let uy=m[i+4],uz=m[i+8];m[i+4]=c*uy+s*uz;m[i+8]=c*uz-s*uy}}
   prev[n]=m;
   if(first&&!(id>=3&&id<=7||id===15))continue;
   if(first&&(id===3||id===6))m=modify(m,0,0,0,.72,1,.72);
   if(first&&(id===4||id===7))m=modify(m,0,0,0,.76,1,.76);
   draw(o.v,m,curSide===1?(id===15?0xffba7a:0xf09071):0xffffff)
  }
  if(first)for(let p=272;p<dat.length;p+=24){
   let v=dat.subarray(p,p+16),[col,isGem,x,y,z,w,h,d]=dat.subarray(p+16,p+24);
   if(isGem)draw(gem,modify(v,x,y,z,w,h,d),col);else box(v,col,x,y,z,w,h,d)
  }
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
