 
 // The practice cuirass marks the hard part in gold; the wrapped flank is ordinary blue steel.
 function robe(B){
  const r=B[1],s=B[2];
  const gilt=0xdb9850,hi=0xffdb90,edge=0x7190ae,steel=0x3c5470,inset=0x13283c,sea=0x105370,cloth=0x431e31;
  const bars=(m,x1,y1,z1,x2,y2,z2,w,c,k=0)=>seg(anchor(m,x1,y1,z1),anchor(m,x2,y2,z2),w,w,c,k);
  box(r,0x1d324d,0,.386,0,.568,.706,.291);
  for(let i=0;i<6;i++){
   const y=i*.1+.179;
   box(r,i%2?steel:0x304865,0,y,-.004,.581,.096,.3);
   box(r,edge,0,y+.039,-.004,.584,.014,.301)
  }
  box(r,0x6c422e,0,.445,.216,.466,.5,.151);
  box(r,0x1b2b41,0,.445,.22,.414,.47,.149);
  for(const j of [-1,1]){
   const h=j*.201;
   for(let i=0;i<5;i++){
    let y=.238+i*.09;
    const m=rot(modify(r,.112*j,y,.272),2,j*.208);
    box(m,i%2?0x956539:0xa26932,0,0,0,.208,.085,.051);
    box(m,0xffcb73,0,.031,0,.205,.013,.055);
    box(m,0x694833,0,-.024,.02,.157,.017,.014);
    box(r,0x94ccd6,j*.291,y-.019,.006,.007,.01,.211,3);
   }
   bars(r,j*.238,.683,.297,j*.038,.515,.297,.022,hi);
   bars(r,j*.205,.422,.298,j*.034,.263,.294,.022,hi);
   bars(r,j*.225,.711,.283,j*.015,.54,.298,.051,0x905533);
   bars(r,j*.237,.708,.299,j*.016,.533,.299,.014,gilt);
   for(let y of [.244,.63])draw(gem,modify(r,h,y,.304,.019,.02,.013),hi);
   for(let i=0;i<3;i++){
      const y=.645-i*.178;
      bars(r,.295*j,y,.111,.294*j,y-.079,-.024,.02,sea);
      bars(r,.296*j,y-.011,.108,.296*j,y-.089,-.01,.011,0x66d9e9,3)
   }
  }
  draw(gem,modify(r,0,.454,.306,.078,.154,.032),hi);
  draw(gem,modify(r,0,.454,.322,.053,.116,.027),inset);
  draw(gem,modify(r,0,.454,.332,.029,.072,.027),0xffd784,3);
  box(r,cloth,0,.121,0,.594,.13,.315);
  for(let y of [.056,.186])box(r,gilt,0,y,0,.604,.018,.321);
  box(r,0x6a493e,0,.121,.174,.15,.108,.036);
  draw(gem,modify(r,0,.122,.201,.05,.069,.026),gilt);
  // Copper brows and an angular finned helm, distinct from the warm unarmoured partner.
  box(s,0x17283a,0,.293,.008,.54,.461,.536);
  box(s,steel,0,.445,.002,.565,.132,.571);
  box(s,0x1a2939,0,.508,.019,.501,.079,.486);
  box(s,gilt,0,.406,.014,.572,.027,.562);
  for(let j of [-1,1]){
   const ear=rot(modify(s,.235*j,.428,.053),2,-j*.458);
   box(ear,0x634230,0,.061,0,.093,.387,.348);
   box(ear,gilt,.026*j,.118,.034,.043,.401,.273);
   box(ear,hi,.033*j,.226,.118,.031,.255,.099);
   box(s,steel,j*.213,.185,.182,.112,.264,.216);
   bars(s,.157*j,.063,.285,.252*j,.335,.287,.038,gilt);
   bars(s,.035*j,.291,.288,.222*j,.332,.288,.024,0xffbc62,3);
   bars(s,.01*j,.32,.287,.226*j,.394,.286,.051,0xb7773b);
   bars(s,.009*j,.153,.286,.137*j,.217,.292,.041,steel);
   bars(s,.009*j,.087,.285,.112*j,.146,.29,.023,0x947549);
  }
  draw(gem,modify(s,0,.418,.305,.072,.135,.032),gilt);
  draw(gem,modify(s,0,.421,.325,.039,.082,.023),0xa1f0ed,3);
  for(let j of [3,6]){
   const u=B[j],v=B[j+1],dir=j===3?-1:1;
   box(u,0x481f2b,0,-.14,0,.236,.327,.272);
   for(let i=0;i<3;i++){
     const m=rot(modify(u,dir*.052,-.01-i*.063,.004),2,-dir*.192);
     const size=.344-.023*i;
     box(m,i%2?0x2a405a:steel,0,0,0,size,.096,size+.039);
     box(m,i===0?hi:edge,0,.033,0,size+.008,.018,size+.052)
   }
   box(v,inset,0,-.121,0,.252,.249,.256);
   for(let i=0;i<4;i++)box(v,i%3===0?gilt:0x3e5a6e,0,-.034-.056*i,0,.258,.024,.267);
   box(B[j+2],0x513448,0,-.061,0,.247,.126,.252)
  }
 }
