// Ring shader is sourced from this project's own Aureole pass and adapted to WebGL2.
 const ringProg=g.createProgram(),ringVAO=g.createVertexArray();
 for(const [type,code] of [[g.VERTEX_SHADER,`/*SOURCE*/`],[g.FRAGMENT_SHADER,`/*MATERIAL*/`]]){
    const sh=g.createShader(type);g.shaderSource(sh,code);g.compileShader(sh);
    if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));
    g.attachShader(ringProg,sh);g.deleteShader(sh)
 }
 g.linkProgram(ringProg);
 if(!g.getProgramParameter(ringProg,g.LINK_STATUS))throw Error(g.getProgramInfoLog(ringProg));
 const ringLoc=Object.fromEntries(['eye','front','rightward','upward','invtan','hub','sizeTurn','state','forming','mode'].map(n=>[n,g.getUniformLocation(ringProg,n)]));
 function drawSigil(x){
   const u=ringLoc,r=x.radius,clock=x.t,turn=x.turn;
   const unit=a=>a-Math.floor(a);
   g.bindVertexArray(ringVAO);g.useProgram(ringProg);
   g.uniform3fv(u.eye,viewEye);g.uniform3fv(u.front,norm(cross(viewUp,viewRight)));
   g.uniform3fv(u.rightward,viewRight);g.uniform3fv(u.upward,viewUp);g.uniform1f(u.invtan,fovScale);
   g.uniform3fv(u.hub,x.hub);
   g.uniform4f(u.sizeTurn,r,r*.106,x.tone,turn);
   g.uniform4f(u.state,.969,x.pulse,unit(clock*.014+turn/Math.PI),unit(clock*.008));
   g.uniform1f(u.forming,x.glow);g.uniform1i(u.mode,x.style);
   g.enable(g.BLEND);g.depthMask(false);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);
   g.drawArrays(g.TRIANGLES,0,72*6);
   g.depthMask(true);g.disable(g.BLEND);g.bindVertexArray(null);g.useProgram(prog)
 }
 function polar(P,r,a,y=0){return [P[0]+r*Math.cos(a),P[1]+y,P[2]+r*Math.sin(a)]}
 function survivors(Q){
   if(!shardSet||!shardSet.length)return [];
   if(shardSet.seeds)return shardSet.seeds;
   const pts=[];
   for(const part of shardSet){
     if(!part.field)continue;
     const a=placeShard(part,0,Q);
     for(let f of part.field.flecks){
       const born=a.when+a.span*f.frac+a.delay;
       pts.push({part,f,born})
     }
   }
   // Reconstruct a few of the last edge positions, not the centre of the pieces.
   pts.sort((a,b)=>b.born-a.born||a.f.k-b.f.k);
   return shardSet.seeds=pts.slice(0,21).filter((v,j)=>j%3===0).map(({part,f,born})=>{
     const a=placeShard(part,born,Q).pose;
     return {from:worldPos(f.pt,a),born:born+Q.v.burst,seed:f.k}
   })
 }
 function fallToRing(t,Q){
   const X=ringAt(t,Q);X.last=0;X.ribbon=0;X.threads=0;
   if(!X.valid||t<Q.v.burst+8)return X;
   const {hub:h,floor,P,glow:form,lift,turn,radius:r,color:rgb,tone}=X;
   const white=mv(rgb,[1,.956,.786],.59),coal=Q.v.source==='shock'?[.165,.198,.251]:[.426,.482,.511];
   /*LAST*/
   /*WEAVE*/
   const intensity=(.09+.115*pulse)*p*(1-.226*lift);
   const surface=[floor[0],.018,floor[2]];
   for(let j=0;j<24;j++){
     const a=turn-TCIRCLE*j/24;
     const visibility=sm(.09,.745,form);
     const q=polar(surface,r,a);
     const v=.23+.14*lift;
     ellipse(glow,q,[v,0,0],[0,0,v],rgb,intensity*visibility*.78)
   }
   const wind=sm(.63,1,form)*pulse;
   if(wind>.003)for(let arm=0;arm<4;arm++){
     const a=turn+arm*TCIRCLE/4,path=[];
     for(let k=0;k<=22;k++){
       const f=k/22,angle=a+1.51*(1-f);
       path.push(polar(h,r*(.26+.74*sm(0,1,f)),angle,-(h[1]-.069)*(1-f)))
     }
     chargeLine(glow,path,.016,[[-1,rgb,0],[-.18,rgb,.34],[0,white,.637],[.15,rgb,.41],[1,rgb,0]],.44,u=>Math.sqrt(u)*wind*.958);
     X.ribbon++
   }
   for(let j=0;j<34;j++){
      let f=t*.027+dice(j+39);f-=Math.floor(f);
      const a=turn+TCIRCLE*j/34+.387*f;
      const gate=sm(.63,.98,form)*sm(0,.25,lift)*(.273+.39*pulse);
      const q=polar(h,r*(1-.267*f+.079*Math.sin(j)),a,.029+.041*f+.329*f*f);
      bloom(q,.019+.024*dice(j+12),gate*Math.sin(Math.PI*f),j%3?rgb:white)
   }
   return X
 }