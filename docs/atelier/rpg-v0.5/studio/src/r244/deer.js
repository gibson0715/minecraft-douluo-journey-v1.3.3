// Original practice model. Every segment is a true box with its own local transform.
// -Z points toward the swordsman. Arms and hocks close as the chest caves in.
function deer(st,impact){
 const p=st.p,l=clamp(st.air*1.9),tuck=st.fold*.65+l*.35;
 const stride=st.step2*.16+st.kick*.15;
 const pelvis=rot(rot(modify(I,p[0],p[1]+.977-.13*tuck,p[2]+.24),1,.29+st.yaw*.53),2,st.roll*.47);
 const trunk=rot(pelvis,0,st.pitch*.46);
 const blue=0x255068,night=0x132f47,pale=0xd8ded3,ivory=0xf2d293,steel=0x51989e,light=0x86ede1;
 function rod(m,a,b,r,col,k=0,d=r){
  let A=worldPos(a,m),B=worldPos(b,m);
  const v=sub(B,A);if(len(v)<.0004)return;
  box(withDir(modify(I,...mv(A,B,.5)),v),col,0,0,0,r,d,len(v)+.014,k)
 }
 box(trunk,blue,0,.04,.014,.579,.592,1.216);
 box(trunk,night,0,.207,.049,.557,.313,1.249);
 box(trunk,pale,0,-.205,-.041,.466,.171,.93);
 box(trunk,steel,0,.362,-.015,.272,.036,1.071);
 const curl=rot(modify(trunk,0,.226,.611),0,-.49+tuck*.8);
 box(curl,steel,0,.012,.154,.197,.203,.334);
 box(curl,pale,0,.009,.341,.14,.117,.153);
 for(let side of [-1,1]){
  for(const j of [-1,1]){
   const x=side*.226,z=j*.442;
   const strideDir=side*j;
   const f=st.hop*(side===1?1:.45)+stride*(.54+.46*strideDir);
   const a=rot(rot(modify(pelvis,x,.042,z),0,(j>0?.34:-.084)+strideDir*(f+.44*l)-tuck*.26),2,side*(.032+.141*tuck));
   const knee=rot(modify(a,0,-.415,0),0,j>0?-.68+f*.38:-.115+.81*tuck);
   const ankle=rot(modify(knee,0,-.259,0),0,j>0?.52:.105-.5*tuck);
   const foot=modify(ankle,0,-.249,-.027);foot[13]=Math.max(.083+p[1],foot[13]);
   if(!l&&!f&&tuck<.01)foot[13]=.086;
   box(a,blue,0,-.136,0,.194,.514,j>0?.306:.253);
   box(a,steel,.084*side,-.062,0,.053,.132,.205);
   box(knee,night,0,-.114,0,.125,.304,.146);
   box(knee,ivory,0,-.081,0,.138,.046,.155);
   box(ankle,blue,0,-.101,0,.093,.245,.108);
   box(foot,night,0,-.019,-.031,.153,.126,.205);
   box(foot,ivory,0,.04,-.046,.148,.028,.183);
  }
  for(let i=0;i<4;i++){
    const m=rot(modify(trunk,.293*side,.127,-.401+i*.238),0,i%2?.54:-.54);
    box(m,steel,0,0,0,.03,.318,.152);
    box(m,ivory,.015*side,.064,-.057,.019,.199,.031);
    box(m,light,.014*side,-.065,.045,.027,.067,.048,3)
  }
 }
 const neck=rot(modify(trunk,0,.18,-.488),0,-.426+.31*st.pitch+.46*tuck);
 box(neck,blue,0,.209,0,.426,.586,.424);
 box(neck,pale,0,.197,-.205,.258,.481,.086);
 for(let s of [-1,1])for(let j=0;j<3;j++) {
    const a=rot(modify(neck,s*.19,.107+j*.12,.074),0,-.396);
    box(a,j===1?steel:night,s*.039,0,.046,.136,.277,.193)
 }
 const head=rot(rot(modify(neck,0,.52,-.079),1,-.14-.27*st.yaw),0,.614+.144*st.kick+.3*tuck);
 box(head,blue,0,.012,-.036,.426,.392,.465);
 box(head,pale,0,-.091,-.264,.324,.207,.263);
 box(head,night,0,-.043,-.394,.291,.119,.069);
 box(head,ivory,0,.094,-.275,.064,.165,.037);
 box(head,light,0,.105,-.302,.035,.082,.035,3);
 const blink=impact>=0&&impact<.59;
 for(let s of [-1,1]){
   const ear=rot(rot(modify(head,s*.212,.127,.043),2,-s*.891),0,.27);
   box(ear,steel,0,.137,0,.142,.281,.095);box(ear,ivory,0,.113,-.049,.074,.18,.034);
   box(head,night,s*.165,.028,-.203,.108,.117,.137);
   box(head,blink?ivory:light,s*.182,.031,-.241,.079,.05,.078,3);
   const root=[s*.126,.132,.061],fork=[s*.242,.46,.176];
   rod(head,root,fork,.084,ivory);
   rod(head,fork,[s*.378,.66,.389],.063,ivory);
   rod(head,[s*.378,.66,.389],[s*.399,.845,.421],.038,light,3);
   rod(head,fork,[s*.29,.731,.133],.044,light,3);
   rod(head,[s*.322,.568,.291],[s*.496,.67,.207],.044,ivory);
   rod(head,[s*.196,.361,.13],[s*.294,.452,-.065],.045,ivory);
   rod(head,[s*.294,.452,-.065],[s*.351,.62,-.076],.032,light,3)
 }
}