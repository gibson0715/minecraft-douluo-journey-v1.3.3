
 function cam(k,duel){
  const eyes=duel?[
    [[-4.69,1.615,-1.753],[0,1.17,0],34.5],
    [[-2.585,1.912,-1.728],[.015,1.362,.225],30.9],
    [[.093,1.72,-1.49],[.038,1.262,.63],67.4],
    [[-1.665,1.987,-2.886],[.027,1.203,.422],42.2],
    [[-.01,4.86,-.36],[0,1.00,.063],38.6]
   ]:[
    [[-4.255,1.566,-.445],[.0,1.07,.88],35.3],
    [[-2.91,1.834,-.62],[0,1.334,1.369],30.1],
    [[.25,1.69,-.651],[.023,1.108,2.082],69.5],
    [[-1.306,1.81,-1.984],[.0,1.136,1.65],41.9],
    [[.014,5.04,.512],[.0,1,1.172],43.9]
   ];
  const [eye,tar,fov]=eyes[k];
  const f=norm(sub(tar,eye)),r=norm(cross(f,[0,1,0])),u=cross(r,f);
  g.uniform3fv(loc.eye,eye);g.uniform3fv(loc.front,f);g.uniform3fv(loc.rightward,r);g.uniform3fv(loc.upward,u);
  g.uniform1f(loc.invtan,1/Math.tan(fov*Math.PI/360));return [eye,tar,fov]
 }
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
 function sparks(pt,t,j,mode){
    if(t<0||t>4.86)return;
    const perfect=isGuard(mode)&&parried(mode,j),n=perfect?27:9;
    const fade=1-sm(0,2.7,t);
    if(fade>.002){
     draw(gem,modify(I,...pt,.102*fade,.136*fade,.09*fade),0xffde99,3);
     for(let i=0;i<3;i++){
       const v=scale([[1,.33,-.19],[.11,1,.27],[.22,-.56,1]][i],fade*(perfect?.179:.097));
       seg(sub(pt,v),add(pt,v),.009*fade,.007*fade,0xfff6d9)
     }
    }
    for(let i=0;i<n;i++){
       const seed=Math.sin((i+1)*387.165)*145.9862,l=seed-Math.floor(seed),angle=i*2.39996+.64*j;
       const life=(1.72+2.99*l)*(perfect?1:.75),u=t/life;
       if(u>=1)continue;
       const dir=[Math.sin(angle)*.56,Math.cos(angle+.16)*.81+.24,Math.sin(angle+.09)*.78+(.14-((j%2)*.32))];
       const spot=r=>add(pt,add(scale(dir,(.07+(perfect?.29:.18)*l)*(1-Math.exp(-r*.21))/.21),[0,-.032*r*r,0]));
       seg(spot(Math.max(0,t-.52*(1-u)-.062)),spot(t+.04),(.015-.011*u)*(.52+l),.009*(1-u),u<.35?(l>.45?0xfff7df:0xffc97d):u<.65?0xffac52:0xb96528)
    }
 }
 return (t,mode,style,camera,fx,receipts=null)=>{
   const duel=isGuard(mode),cs=duel?QT:HT;
   g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);const view=cam(camera,duel);
   const j=duel?beat(t):t<8?0:t<18?1:2,h=cs[j],a=t-h;
   const now=duel?null:contactScene[mode],ok=duel||now.poss.includes(h);
   const heroAt=u=>duel?guardRig(u,mode,style,true):hitRig(u,now,style);
   const ac=heroAt(t),en=duel?guardRig(t,mode,style,false):null;
   const st=duel?null:bodyAt(t,now,style);
   const pt=duel?ac.spec.cp:[now.a,now.b,now.q][j];
   const metal=duel||mode==='iron';
   g.uniform4f(loc.storm,...pt,(ok&&metal&&fx&&a>=0?1-sm(.02,1.93,a):0)*(duel&&parried(mode,j)?1.38:.56));
   ground([],1,t*4);stage();
   shadow([ac.dat[12],0,ac.dat[14]]);
   shadow(duel?[en.root[0],0,en.root[2]]:st.p);
   if(duel){
     curSide=1;hero(en.dat,false,t*4);curSide=0
   } else {spar(st,mode==='iron'?2:0,ok&&a>=0?a:-1)}
   hero(ac.dat,camera===2,t*4);
   if(fx){
     const strength=bell(a,-2.9,-.55,.74)+.74*bell(a,.88,2.62,4.7);
     lineV(heroAt,t,h,[.23,.71,.995],strength);
     if(duel)lineV(u=>guardRig(u,mode,style,false),t,h,[1,.555,.26],strength*.85);
     if(fx===1){if(metal&&ok)sparks(pt,a,j,mode)}
     else if(metal){
       for(let i=0;i<3;i++){
         const age=t-cs[i];if(age<0||age>10.75||!duel&&!now.poss.includes(cs[i]))continue;
         const touch=duel?guards[i].c:[now.a,now.b,now.q][i];
         hotIron(touch,age,i,receipts?(receipts[i]?'parry':'catch'):mode,view,camera,ac)
       }
     }
   }
   return {view,ac,en,t,ok,j,age:a}
 }
}