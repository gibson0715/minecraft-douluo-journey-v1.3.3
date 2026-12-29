// Ring shader is sourced from this project's own Aureole pass and adapted to WebGL2.
 const ringProg=g.createProgram(),ringVAO=g.createVertexArray();
 for(const [type,code] of [[g.VERTEX_SHADER,`/*SOURCE*/`],[g.FRAGMENT_SHADER,`/*MATERIAL*/`]]){
    const sh=g.createShader(type);g.shaderSource(sh,code);g.compileShader(sh);
    if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));
    g.attachShader(ringProg,sh);g.deleteShader(sh)
 }
 g.linkProgram(ringProg);
 if(!g.getProgramParameter(ringProg,g.LINK_STATUS))throw Error(g.getProgramInfoLog(ringProg));
 const ringLoc=Object.fromEntries(['eye','front','rightward','upward','invtan','hub','sizeTurn','state','forming','mode','ornament','ringU','ringV'].map(n=>[n,g.getUniformLocation(ringProg,n)]));
 function drawSigil(x){
   const u=ringLoc,r=x.radius,clock=x.t,turn=x.turn;
   const unit=a=>a-Math.floor(a);
   g.bindVertexArray(ringVAO);g.useProgram(ringProg);
   g.uniform3fv(u.eye,viewEye);g.uniform3fv(u.front,norm(cross(viewUp,viewRight)));
   g.uniform3fv(u.rightward,viewRight);g.uniform3fv(u.upward,viewUp);g.uniform1f(u.invtan,fovScale);
   g.uniform3fv(u.hub,x.hub);g.uniform3fv(u.ringU,x.u||[1,0,0]);g.uniform3fv(u.ringV,x.v||[0,0,1]);
   g.uniform4f(u.sizeTurn,r,r*(x.width||.106),x.tone,turn);
   g.uniform4f(u.state,x.strength??.969,x.pulse,unit(clock*.014+turn/Math.PI),unit(clock*.008));
   g.uniform1f(u.forming,x.glow);g.uniform1i(u.mode,x.style);g.uniform2f(u.ornament,x.small||0,x.fold||0);
   g.enable(g.BLEND);g.depthMask(false);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);
   g.drawArrays(g.TRIANGLES,0,72*6);
   g.depthMask(true);g.disable(g.BLEND);g.bindVertexArray(null);g.useProgram(prog)
 }
