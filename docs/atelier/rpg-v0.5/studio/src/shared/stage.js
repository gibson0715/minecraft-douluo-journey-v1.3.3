'use strict';
const $=s=>document.getElementById(s);
const floats=x=>new Float32Array(Uint8Array.from(atob(x),a=>a.charCodeAt(0)).buffer);
const tr=DATA.tracks.map(v=>v.cam.map(av=>av.map(floats)));
const decoded=[];
const unpack=i=>{
 if(i===undefined)return null;
 if(decoded[i])return decoded[i];
 const bytes=Uint8Array.from(atob(DATA.bundle[i]),c=>c.charCodeAt(0));
 const view=new DataView(bytes.buffer),out=new Float32Array(7*bytes.length/10);
 for(let z=0,j=0;z<bytes.length;z+=10){
  out[j++]=view.getInt16(z,true)/8192;
  out[j++]=view.getInt16(z+2,true)/8192;
  out[j++]=view.getInt16(z+4,true)/1536;
  for(let c=6;c<=9;c++)out[j++]=view.getUint8(z+c)/255
 }
 return decoded[i]=out
};
const wind=DATA.wind,impact=DATA.impact;
const stepFor=d=>d<=5?0:d<=10.25?1:d<=15.75?2:3;
const ranks=[64,48,32,24,16];
const scenes=[[],[4],[4,15],[3,6.7,9.1,13.5,15,18.5],[3,6.7,9.1,13.5,15,18.5]];
let scenario=2;
const orderAt=(k,scene=scenario)=>scene===4?(k===1?-1:k>1?k-1:k):k;
function receipts(f,scene=scenario){
 return scenes[scene].map((z,k)=>({z,k,h:32+4*stepFor(z),power:ranks[orderAt(k,scene)]||0})).filter(a=>a.power&&a.h<=f);
}

const mesh=DATA.rig.map(([n,i,p,x,y,z,b])=>({n,i,p,x,y,z,v:floats(b)}));
const sub=(a,b)=>a.map((x,i)=>x-b[i]),len=v=>Math.hypot(...v),norm=v=>v.map(x=>x/len(v)),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const I=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
const modify=(m,x=0,y=0,z=0,w=1,h=1,d=1)=>{let a=m.slice();for(let k=0;k<3;k++){a[k+12]+=x*m[k]+y*m[k+4]+z*m[k+8];a[k]*=w;a[k+4]*=h;a[k+8]*=d}return a};
const V=`#version 300 es
precision highp float;
in vec3 pt;in vec4 rgb;
uniform mat4 model;
uniform vec3 eye,front,rightward,upward;
uniform float invtan;
out vec3 vertex;
out vec4 color;
void main(){
 vertex=(model*vec4(pt,1.)).xyz;
 vec3 r=vertex-eye;
 float z=dot(r,front);
 gl_Position=vec4(dot(r,rightward)*invtan*.5625,dot(r,upward)*invtan,z*1.0015-.08006,z);
 color=rgb;
}`;
const F=`#version 300 es
precision highp float;
in vec3 vertex;in vec4 color;
uniform vec3 eye,tint;
uniform int kind;
out vec4 pixel;
float grid(vec2 v){vec2 l=abs(fract(v-.5)-.5)/max(fwidth(v),vec2(.0001));return 1.-min(1.,min(l.x,l.y));}
void main(){
 vec3 s=normalize(eye-vertex);
 float range=length(eye-vertex);
 vec3 base=color.rgb*tint;
 vec3 n=normalize(cross(dFdx(vertex),dFdy(vertex)));if(dot(n,s)<0.)n=-n;
 vec3 light=normalize(vec3(-.46,1.,.47));
 float intensity=max(0.,dot(light,n));
 float rim=pow(1.-abs(dot(n,s)),3.);
 vec3 col=base*(vec3(.64,.69,.82)+vec3(.65,.61,.54)*intensity);
 col+=vec3(.06,.14,.19)*rim+vec3(.03,.09,.1)*max(0.,dot(n,normalize(vec3(.74,.18,-.4))));
 col+=pow(max(.0,dot(normalize(s+light),n)),28.)*vec3(.22,.26,.29);
 if(kind==1){
  vec2 p=vertex.xz;
  float tiles=fract(sin(dot(floor(p),vec2(43.,17.)))*3876.);
  col=mix(vec3(.087,.148,.198),vec3(.135,.214,.264),tiles*.52+.28);
  col*=1.-.55*grid(p);
  float r=length(p*.97);float edge=abs(r-1.08);
  col+=vec3(.26,.35,.36)*(1.-smoothstep(.003,.012,edge))*.72;
  float strip=(1.-smoothstep(.009,.019,abs(abs(p.x)-1.8)))*step(.0,p.y)*step(p.y,20.);
  col+=vec3(.23,.35,.36)*strip*.67;
  col+=vec3(.04,.08,.075)*exp(-r*.8);
  col*=1.-.61*exp(-dot(p,p)*3.8);
  col*=1.-.49*exp(-dot(p-vec2(0,3.8),p-vec2(0,3.8))*3.);
 }
 if(kind==2){pixel=vec4(base*vec3(1.1,1.07,1.04),color.a);return;}
 if(kind==3)col=base;
 col=mix(col,vec3(.089,.159,.219),smoothstep(4.,21.,range)*.72);
 pixel=vec4(col,1.);
}`;
function make(canvas) {
 const g=canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:true});
 if(!g)throw Error('WebGL 2');
 const prog=g.createProgram();
 for(let [type,src]of[[g.VERTEX_SHADER,V],[g.FRAGMENT_SHADER,F]]){const sh=g.createShader(type);g.shaderSource(sh,src);g.compileShader(sh);if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));g.attachShader(prog,sh)}
 g.linkProgram(prog);if(!g.getProgramParameter(prog,g.LINK_STATUS))throw Error(g.getProgramInfoLog(prog));g.useProgram(prog);
 const playAtlas=celestial(g,canvas);g.useProgram(prog);
 const loc=Object.fromEntries(['model','eye','front','rightward','upward','invtan','tint','kind'].map(n=>[n,g.getUniformLocation(prog,n)]));
 const pos=g.getAttribLocation(prog,'pt'),rgb=g.getAttribLocation(prog,'rgb');g.enableVertexAttribArray(pos);g.enableVertexAttribArray(rgb);
 g.clearColor(.072,.133,.181,1);g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);
 const buffers=new Map();
 function draw(ar,m,tint=0xffffff,kind=0) {
  if(!ar||ar.length===0)return;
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
 function setCamera(c,frame){
  const start=Math.min(4,Math.max(0,frame/4-7)),z=Math.max(2.25,Math.min(scenario===3?15:20,start*(4.875+.125*start)));
  const focal=z-1.72;

  const [origin,tar,fov]=[[[-6.9,1.78,.78],[0,1.33,.78],27],[[0,1.701,-.186],[0,1.701,4],70],[[2.08,2.35,-3.7],[0,1.12,.65],40],[[.01,14.5,2.5],[0,.6,8.8],71],[[-7.9,2.6,2.46],[0,1.35,4.16],29],[[-13.15,5.21,10],[0,1.04,10],52],[[-3.54,5.72,focal-3.62],[0,1.30,focal],39.2]][c],
  dir=norm(sub(tar,origin)),q=norm(cross(dir,[0,1,0])),u=norm(cross(q,dir));
  g.uniform3fv(loc.eye,origin);g.uniform3fv(loc.front,dir);g.uniform3fv(loc.rightward,q);g.uniform3fv(loc.upward,u);g.uniform1f(loc.invtan,1/Math.tan(fov*Math.PI/360));return [origin,dir,q,u,1/Math.tan(fov*Math.PI/360)]
 }
 function ground(targets,version,frame){
  box(I,0x254257,0,-.11,8,36,.22,45,1);
  for(let z of [-6,25]){box(I,0x142131,0,1.18,z,42,2.36,.32);box(I,0x344f5c,0,2.39,z,42,.12,.41)}
  for(let x of [-7,7]){
   box(I,0x152534,x,.46,8,.45,.92,34);
   box(I,0x365161,x,.94,8,.55,.06,34);
   for(let z=-4;z<=24;z+=4){box(I,0x223448,x,1.52,z,.54,3.04,.6);box(I,0x83cdc9,x,2.45,z,.56,.09,.62,3);box(I,0x3d5266,x,3.09,z,.77,.1,.77)}
  }
  for(let x=-6;x<7;x+=2){box(I,0x263645,x,1.6,24.7,.48,3.2,.53);box(I,0xffc47c,x,2.69,24.39,.16,.42,.14,3)}
  for(let k=0;k<targets.length;k++){
   const z=targets[k],eligible=orderAt(k);
   const taken=eligible>=0&&(version?eligible<5&&frame>=32+4*stepFor(z):eligible<3&&frame>=20);
   const evasion=eligible<0&&frame>=(version?34:18)&&frame<=(version?40:24);
   const dt=taken?frame-(version?32+4*stepFor(z):20):-1;
   const kick=dt<0?0:.17*Math.sin(Math.PI*Math.min(1,dt/9));
   const target=modify(I,0,0,z+.287+kick);
   const lit=taken&&dt<10;
  box(target,0x344955,0,.08,0,1.12,.16,.85);box(target,0x455363,0,1.06,0,.36,1.91,.31);
  box(target,evasion?0x7081a7:lit?0x8ab1b9:0x354759,0,1.35,0,.88,.97,.53);
  box(target,0x51606b,0,2.04,0,.49,.42,.49);
  box(target,0xc5b38f,0,1.42,-.275,.12,.63,.028);
  box(target,0xbaa47b,0,1.42,-.276,.65,.045,.028);
  draw(gem,modify(target,0,1.42,-.31,.14,.21,.061),lit?0xf8f0cf:0xf4c379,3);
  for(let x of [-.54,.54])box(target,0x495763,x,1.38,0,.19,.65,.33);
  }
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
   draw(o.v,m)
  }
  if(first)for(let p=272;p<dat.length;p+=24){
   let v=dat.subarray(p,p+16),[col,isGem,x,y,z,w,h,d]=dat.subarray(p+16,p+24);
   if(isGem)draw(gem,modify(v,x,y,z,w,h,d),col);else box(v,col,x,y,z,w,h,d)
  }
 }
 return (version,cam,frame,fx)=>{
  g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
  const camera=setCamera(cam,frame),targets=scenes[scenario];
  ground(targets,version,frame);
  hero(tr[1][cam===1?1:0][Math.min(48,frame)],cam===1,Math.min(frame,48));
  if(fx)playAtlas(prog,version,cam,frame,camera,targets.filter((_,k)=>orderAt(k)>=0));
  if(fx){
   g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);g.depthMask(false);
   draw(unpack(wind[version-1][cam===1?1:0][scenario][frame]),I,0xffffff,2);
   for(let e of receipts(frame))draw(unpack(impact[version-1][32+frame-e.h]),modify(I,0,1.62,e.z),0xffffff,2);
   g.depthMask(true);g.disable(g.BLEND)
  }
 };
}
let c=6,i=34,both=true,fx=true,playing=false,t0=0,raf=0;
const hints=['侧面看前脚抬起、探出与收回。地面圆心是施法原点，前脚探出不改变角色坐标。','先看左手引剑，再看右手挑剑到耳侧。拖到 0.40 秒，对照剑刃扫过画面下方时靶心是否清楚。','从肩后观察双手、剑尖与前脚。新版先压肩蓄势，脚落定后再把剑送出去。','地面两条平行线标出 3.6 格全宽。薄气浪不扩大伤害范围。','近看剑身、亮刃和收束。挥空时没有接触弧光，前版在飞行中就能看见弧光。','沿整条剑路看伤害顺序。20 格是最大距离，六靶模式下剑锋在第 5 靶收束。'];
hints[6]='看右侧刃光怎样沿锋移动。下方「触点收束」与「错锋展开」可逐帧对比。试验机位不会强制接管游戏视角。';
hints[4]='近看命中时沿刃口展开的弧光。选择挥空后，这些弧光应消失。';
let render;
try{render=[make($('prev')),make($('current'))]}catch(e){$('fail').style.display='block';throw e}
function paint(){
 const a=i*.0125;
 $('stamp').textContent=a.toFixed(4).replace(/0{1,2}$/,'').padEnd(4,'0')+' s';
 $('tick').textContent='第 '+(i/4).toFixed(2).replace(/\.00$/,'')+' 刻';
 $('scrub').value=i;
 $('hint').textContent=scenario===4?'第二靶在第 9 刻闪避无敌。看第六靶能否接到最后的 16 点，第二靶不能绽开弧光。':hints[c];
 const marks=receipts(i);
 $('score').innerHTML=scenes[scenario].map((z,k)=>{
  const received=marks.find(e=>e.k===k),dodge=orderAt(k)<0,skipped=marks.length===5&&!received;
  const status=dodge&&i>=36?'闪避':received?received.power:skipped?'0':'—';
  return '<span class="'+(received?'lit':skipped||dodge?'off':'')+'"><small>'+z+' 格</small> '+status+'</span>'
 }).join('') || '<span class="off">挥空 · 无命中弧光</span>';
 $('total').textContent='合计 '+marks.reduce((s,e)=>s+e.power,0);


 $('nLabel').textContent=i<8?'抽剑':i<15?'低挑':i<24?'提至耳侧':i<32?'跨步送剑':i<36?'第一段剑路':i<40?'第二段剑路':i<44?'第三段剑路':i<48?'第四段剑路':'收势';
 $('oLabel').textContent=$('nLabel').textContent;
 $('desc').textContent=(fx?'剑气开启　·　':'')+(both?'同一时间对照':'仅看新版');
 $('play').textContent=playing?'暂停':'播放';
 if(both)render[0](1,c,i,fx);render[1](2,c,i,fx)
}
function stop(){playing=false;cancelAnimationFrame(raf);$('play').textContent='播放'}
$('targetCount').onchange=e=>{scenario=Number(e.target.value);paint()};
function seek(v){stop();i=Math.max(0,Math.min(60,v));paint()}
function go(){
 if(playing){stop();return}if(i===60)i=0;
 const dt=12.5/Number($('speed').value);t0=performance.now()-dt*i;playing=true;paint();
 function step(t){
  if(!playing)return;
  let f=Math.max(0,Math.round((t-t0)/dt));
  if(f>60){
   if(!$('loop').checked)return seek(60);
   if(f>60+Math.round(360/dt)){t0=t;f=0}else f=60
  }
  if(i!==f){i=f;paint()}
  raf=requestAnimationFrame(step)
 }raf=requestAnimationFrame(step)
}
$('play').onclick=go;
$('back').onclick=()=>seek(i-1);$('next').onclick=()=>seek(i+1);
$('scrub').oninput=e=>seek(+e.target.value);
$('speed').onchange=()=>{if(playing){stop();go()}};
for(let b of document.querySelectorAll('[data-cam]'))b.onclick=()=>{
 c=+b.dataset.cam;for(let t of document.querySelectorAll('[data-cam]'))t.setAttribute('aria-pressed',t===b);paint()
};
for(let b of document.querySelectorAll('[data-jump]'))b.onclick=()=>seek(+b.dataset.jump);
$('compare').onclick=()=>{both=!both;$('old').hidden=!both;$('new').classList.toggle('solo',!both);$('compare').setAttribute('aria-pressed',both);paint()};
$('effect').onclick=()=>{fx=!fx;$('effect').setAttribute('aria-pressed',fx);paint()};
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey||e.target.tagName==='SELECT')return;
 if(e.code==='Space'){if(e.target.tagName==='BUTTON'||e.target.type==='checkbox')return;e.preventDefault();go()}
 if(['ArrowLeft','ArrowRight'].includes(e.code)){e.preventDefault();seek(i+(e.code==='ArrowLeft'?-1:1))}
});
function focusOn(view,target,tick){
 let b=document.querySelector('[data-cam="'+view+'"]');
 if(!fx)$('effect').click();
 scenario=target;$('targetCount').value=''+target;i=tick;b.click();seek(tick)
}
$('ignite').onclick=()=>focusOn(6,0,31);
$('touch').onclick=()=>focusOn(6,2,32);
$('unfold').onclick=()=>focusOn(4,2,35);
$('empty').onclick=()=>focusOn(4,0,35);
$('last').onclick=()=>focusOn(5,3,41);
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});paint();
