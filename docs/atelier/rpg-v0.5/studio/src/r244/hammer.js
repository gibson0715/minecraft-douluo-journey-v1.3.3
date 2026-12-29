function spotM(M){return [M[12],M[13],M[14]]}
 function link(a,b,r,d,t,kind=0){
  const D=sub(b,a);if(len(D)<.001)return;
  box(withDir(modify(I,...mv(a,b,.5)),D),t,0,0,0,r,d,len(D)*1.036,kind)
 }
 function hammer(rig,t){
   const h=rig.g,goal=[.015,1.255,1.339];
   const weight=sm(-4.51,-.2,t)*(1-sm(3.55,8.64,t));
   const prepared=norm(mv(rig.axis,unitOr(sub(goal,h),[0,0,1]),weight));
   const dir=norm(mv(prepared,[-.43,.43,-.82],sm(4.83,9.82,t)));
   const reach=mix(1.073,Math.max(.29,len(sub(goal,h))-.235),weight);
   const M=withDir(modify(I,...h),dir);
   const f=rot(modify(M,0,0,reach),2,.229+.577*sm(-5,1,t));
   const press=bell(t,-.1,3.47,7.91);
   f[12]=mix(f[12],-.27,weight);f[13]=mix(f[13],1.287-.433*press,weight);f[14]=mix(f[14],1.551+.292*press,weight);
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
 function maulMark(t,q){
   if(!q.hit3)return;
   const age=t-q.third;if(age<0||age>6.9)return;
   const p=add(q.q,[-.16,-.112,-.094]),a=bell(age,-.08,.292,2.06);
   bloom(p,.704,a,[1,.419,.136]);bloom(p,.338,a*.64,[1,.818,.418]);
   const base=[p[0],.024,p[2]+.18];
   const scale0=1-Math.exp(-age*.487);
   for(let k=0;k<15;k++){
     const angle=k*.41888,r=scale0*(.861+dice(k+17.36)*.367),d=[Math.cos(angle),0,Math.sin(angle)];
     const g0=add(base,scale(d,r)),mark=1-sm(1.5,5.39,age);
     const path=branchPath(base,g0,k+12.9,0,3,true,.746);
     chargeLine(scratches,path,.029,[[-1,[.219,.159,.109],0],[0,[.013,.019,.014],mark],[1,[.226,.173,.12],0]],.813);
     const dust=add(g0,[0,.046+.36*scale0*dice(k+.713),0]);
     ellipse(fog,dust,scale(viewRight,.293*scale0),scale(viewUp,.211*scale0),[.645,.43,.218],.64*sm(.07,1.6,age)*(1-sm(1.736,6.299,age)),undefined,undefined,.5);
     if(age<3.12){
       const end=add(p,scale(d,1.34*scale0*(.531+.452*dice(k*2.3))));end[1]+=scale0*(.791*dice(k+1.56)-.384)-age*.105;
       const start=mv(p,end,.594+.316*scale0);
       chargeLine(glow,[start,end],.023,[[-1,[1,.361,.091],0],[0,[1,.75,.29],.922],[1,[1,.332,.068],0]],.824,x=>(1-sm(.82,3.12,age)))
     }
   }
 }