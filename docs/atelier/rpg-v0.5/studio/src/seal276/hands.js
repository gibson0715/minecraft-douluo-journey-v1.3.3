
   // The toes are not translated. Torso rotations share the waist pivot.
   if(state.drop&&t>101){
     const hold=soft(101,128,t)*(1-soft(139,155,t));
     const pull=soft(134,148,t)*(1-soft(148,158,t));
     const recoil=soft(150,156,t)*(1-soft(157,184,t));
     const softness=soft(155,165,t)*(1-soft(169,193,t));
     function pivot(sel,ctr,y,x,z){
       const rot=modify(frameAt(...ctr,y,x,z),...mul(ctr,-1));
       for(const n of sel){const m=pose.subarray(n*16,n*16+16);m.set(relative(rot,m))}
     }
     pivot([3,4,5],xyz(pose.slice(48,64)),.091*hold,-.365*hold-.21*pull+.13*recoil,-1.15*hold-.31*recoil-.18*softness);
     pivot([6,7,8],xyz(pose.slice(96,112)),-.04*hold,-.31*hold-.22*pull+.12*recoil,1.14*hold+.26*recoil+.15*softness);
     pivot([2],xyz(pose.slice(32,48)),0,-.28*hold+.32*recoil,0);
     pivot([0,1,2,3,4,5,6,7,8],[0,.834,.025],-.045*hold,-.087*hold+.302*recoil-.042*softness,.04*pull);
   }