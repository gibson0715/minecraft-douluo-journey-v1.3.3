 // A practice partner in cloth. No extended armour mesh over a flesh contact.
 function robe(B){
  const R=B[1],hem=0xe9bd85,lit=0xf2d5aa,ink=0x482538,cuff=0x663236,base=0xc7a78a,maroon=0x92393a;
  function band(m,u,v,w,col,z){
   const dx=v[0]-u[0],dy=v[1]-u[1],dist=Math.hypot(dx,dy);
   const x=scale(add(scale(axis(m,0),dx),scale(axis(m,1),dy)),1/dist);
   const y=scale(add(scale(axis(m,0),-dy),scale(axis(m,1),dx)),1/dist);
   box(basis(anchor(m,(u[0]+v[0])*.5,(u[1]+v[1])*.5,z),x,y,axis(m,2)),col,0,0,0,dist,w,.0038);
  }
  box(R,base,0,.45,0,.51,.598,.265);
  box(R,0xe3c5a5,0,.62,.01,.345,.246,.255);
  box(R,0x593139,0,.65,.042,.147,.176,.189);
  for(let s of [-1,1]){
   const z=s===1?.142:.149,high=[s*.194,.73],lo=s===1?[-.044,.403]:[.182,.174];
   band(R,high,lo,.086,cuff,z);
   band(R,high,lo,.063,maroon,z+.003);
   band(R,high,lo,.014,hem,z+.007);
   band(R,[s*.218,.627],[s*.159,.183],.013,0xae8265,.134);
   band(R,[s*.172,.32],[s*.12,.221],.013,0xd8bc99,.135);
  }
  box(R,ink,0,.147,0,.534,.161,.288);
  box(R,maroon,0,.147,0,.539,.077,.291);
  for(let s of [-1,1])box(R,hem,0,.147+.049*s,0,.541,.011,.296);
  box(R,hem,0,.15,.164,.133,.086,.025);
  box(R,ink,0,.15,.179,.097,.056,.016);
  draw(gem,modify(R,0,.15,.192,.026,.034,.021),0xec9955);
  for(const j of [3,6]){
   const u=B[j],v=B[j+1];
   box(u,base,0,-.129,0,.257,.37,.257);
   box(u,0x774146,0,-.251,0,.261,.097,.261);
   for(const d of [-1,1])box(u,hem,0,-.251+.030*d,0,.264,.011,.264);
   box(v,ink,0,-.133,0,.261,.253,.261);
   for(let k=0;k<4;k++){
     box(v,k===0?hem:cuff,0,-.026-.056*k,0,.266,.021,.266);
   }
   box(B[j+2],0x814b41,0,-.069,0,.253,.137,.253)
  }
 }
