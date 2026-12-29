// Reference snippet for the existing material, not a standalone shader.
// Pass the original object-space pt from the vertex shader as swordLocal.
// The original fragment shader has vec3 col, base, float intensity, rim.
// Only the selected sword mesh (bone 15) has kind=4, only when 16 < bladeFrame < 32.
// bladeFrame = 4.0 * localAnimationTicks. Leave it fractional in a real renderer.
// The surrounding fog calculation runs after this block.
 if(kind==4){
   float z=swordLocal.z;
   float eligible=smoothstep(.283,.354,z)*smoothstep(.0,.080,base.b-base.r);
   float u=clamp((z-.295)/1.275,0.,1.);
   float temper=smoothstep(16.,24.,bladeFrame);
   float power=temper*eligible;
   float t=clamp((bladeFrame-25.)/6.,0.,1.);
   float pulse=smoothstep(24.,26.5,bladeFrame);
   float dx=abs(swordLocal.x);
   float bladeWidth=.071*clamp((1.01-u)*6.,.065,1.);
   float spine=1.-smoothstep(.002,.010+fwidth(swordLocal.x)*.55,dx);
   float edge=smoothstep(.675,1.,dx/bladeWidth);
   float ice=clamp((base.g-.12)*1.30,.0,1.);
   vec3 cold=mix(vec3(.038,.065,.158),vec3(.27,.53,.99),ice);
   cold*=.64+.45*intensity;
   cold+=vec3(.09,.138,.19)*rim+vec3(.12,.15,.19)*edge;
   float frontDiff=u-t;
   float lead=exp(-frontDiff*frontDiff*112.)*pulse;
   float wake=(1.-smoothstep(-.005,.065,frontDiff))*pulse;
   float gold=exp(-frontDiff*frontDiff*1150.);
   vec3 silver=vec3(.86,.954,1.);
   cold=mix(cold,silver,clamp(wake*(.82*spine+.40*edge)+lead*(.54+.28*spine),0.,1.));
   cold+=vec3(.18,.22,.27)*lead+vec3(.20,.101,.008)*pulse*gold*spine;
   col=mix(col,cold,power);
 }
