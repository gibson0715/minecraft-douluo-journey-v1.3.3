 
 // WebGL equivalent of three layers: ground veil, guided filaments, inward and outward arcs.
 // Real positions, a narrow transparent ribbon and analytic falloff. No screen-space blur.
 const beamProgram=g.createProgram(),beamVA=g.createVertexArray(),beamVB=g.createBuffer();
 const beamVS=`#version 300 es
 precision highp float;
 layout(location=0) in vec3 pt;
 layout(location=1) in vec4 tex;
 layout(location=2) in float opacity;
 uniform vec3 eye,front,rightward,upward;
 uniform float invtan;
 out vec4 uv;
 out float fade;
 void main(){
   vec3 rel=pt-eye;float d=dot(rel,front);
   gl_Position=vec4(dot(rel,rightward)*invtan*.5625,dot(rel,upward)*invtan,d*1.0015-.08006,d);
   uv=tex;fade=opacity;
 }`;
 const beamFS=`#version 300 es
 precision highp float;
 in vec4 uv;
 in float fade;
 uniform float tick;
 out vec4 pixel;
 float band(float q,float w){return exp(-q*q/(w*w));}
 void main(){
   float x=uv.x, s=uv.y,t=uv.z,mode=uv.w;
   float v=s*2.55-tick*.292;
   float aa=max(.03,fwidth(x)*.64);
   float film=1.-smoothstep(.67,1.,abs(x));
   float run=.5+.5*cos(v);
   float surge=pow(max(0.,run),5.);
   float wavelet=.5+.5*sin(.82*s-.93*tick);
   vec3 tint=vec3(0.);
   if(mode<.5){
     // A diffused spine with a very weak centre and two breathing offsets.
     float a=x-.077*sin(s*2.14-tick*.191);
     float b=x+.122*cos(s*1.74-tick*.172+1.72);
     float c=x+.056*cos(s*3.77-tick*.214+2.36);
     float lobe=band(x,.49+.09*run);
     float small=band(a,.074+aa)+.67*band(b,.046+aa)+.42*band(c,.033+aa);
     float white=band(x,.162+aa)*(.26+.15*surge);
     float p=band(t-.986,.033);
     tint=vec3(.149,.037,.021)*lobe+vec3(.396,.118,.048)*band(x,.23+.029*wavelet);
     tint+=vec3(.57,.33,.133)*white;
     tint+=vec3(.248,.162,.083)*small*(.54+.61*run);
     tint+=vec3(.19,.105,.022)*p*band(x,.45);
     tint*=.60+.16*run+.14*surge;
   }else if(mode<1.5){
     float m=x-.113*sin(v*.72);
     tint=(vec3(.324,.099,.061)*band(m,.39)+vec3(.46,.327,.16)*band(m,.106+aa))*max(.0,.44+.76*surge);
   }else if(mode<2.5){
     float phase=.5+.5*cos(6.2831853*(t-.28)-tick*.13);
     tint=vec3(.59,.065,.024)*band(x,.495)+mix(vec3(.92,.241,.087),vec3(.84,.597,.227),phase)*band(x,.096+aa);
     tint*=.64+.36*phase;
   }else if(mode<3.5){
     // Soft isotropic pool, also used for the passing head and spark at the dock.
     float d=length(vec2(x,t*2.-1.));
     tint=vec3(.69,.12,.036)*band(d,.43)+vec3(.98,.664,.277)*band(d,.137);
     film*=1.-smoothstep(.46,.93,d);
   }else{
     float rose=.5+.5*sin(s*1.66+tick*.136);
     tint=vec3(.39,.056,.018)*band(x,.39)+vec3(.71,.247,.1)*band(x,.088+aa)*(.6+.4*rose);
   }
   pixel=vec4(tint*film*fade,1.);
 }`;
 for(let [type,src]of [[g.VERTEX_SHADER,beamVS],[g.FRAGMENT_SHADER,beamFS]]){
   const sh=g.createShader(type);g.shaderSource(sh,src);g.compileShader(sh);
   if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));
   g.attachShader(beamProgram,sh);g.deleteShader(sh)
 }
 g.linkProgram(beamProgram);
 if(!g.getProgramParameter(beamProgram,g.LINK_STATUS))throw Error(g.getProgramInfoLog(beamProgram));
 const beamLoc=Object.fromEntries(['eye','rightward','upward','front','invtan','tick'].map(k=>[k,g.getUniformLocation(beamProgram,k)]));
 g.bindVertexArray(beamVA);g.bindBuffer(g.ARRAY_BUFFER,beamVB);
 for(const [i,size,off]of [[0,3,0],[1,4,12],[2,1,28]]){
   g.enableVertexAttribArray(i);g.vertexAttribPointer(i,size,g.FLOAT,false,32,off)
 }
 g.bindVertexArray(null);
 const plume=new Float32Array(48800);
 function guideLight(q,X){
  let used=0;
  function vert(p,dx,dy,dz,side,s,a,kind,alpha){
    plume[used++]=p[0]+dx*side;plume[used++]=p[1]+dy*side;plume[used++]=p[2]+dz*side;
    plume[used++]=side;plume[used++]=s;plume[used++]=a;plume[used++]=kind;plume[used++]=alpha
  }
  function stripe(count,mode,calc){
    for(let i=0;i<=count;i++){
      let u=i/count,v=calc(u),[point,dx,dy,dz,s,alpha]=v;
      // Degenerate vertices join adjacent strips without visible cross-lines.
      if(i===0&&used){
        for(let n=0;n<8;n++){plume[used]=plume[used-8];used++}
        vert(point,dx,dy,dz,-1,s,u,mode,alpha)
      }
      vert(point,dx,dy,dz,-1,s,u,mode,alpha);
      vert(point,dx,dy,dz, 1,s,u,mode,alpha)
    }
  }
  function pool(p,r,b,flat=false){
   if(b<=.0004)return;
   const up=flat?[0,0,1]:viewUp,right=flat?[1,0,0]:viewRight;
   stripe(1,3,u=>[p.map((v,k)=>v+(u*2-1)*r*up[k]),right[0]*r,right[1]*r,right[2]*r,0,b])
  }
  const a=X.lineStart,b=X.lineEnd,ts=X.t,w=b-a;
  const base=X.point,p0=[base[0],X.y,base[1]],size=X.r;
  if(!q.far&&w>.002){
    const bright=wave(0,1.02,w),N=Math.min(194,Math.max(20,Math.ceil(12*w)));
    const get=(u)=>{
      const s=a+u*w,p=q.silk(s),h=q.silk(s-.026),k=q.silk(s+.026);
      const dl=Math.max(.0001,gap(h,k)),dx=(h[1]-k[1])/dl,dz=(k[0]-h[0])/dl;
      let edge=wave(0,.61,u*w)*wave(0,.32,(1-u)*w);
      return [s,p,dx,dz,edge]
    };
    stripe(N,0,u=>{
      const [s,p,dx,dz,edge]=get(u);
      const r=(.466+.042*Math.sin(s*2.2-.275*ts))*(.66+.34*edge);
      return [[p[0],.052,p[1]],dx*r,0,dz*r,s,bright*edge*.893]
    });
    for(let k of [0,1]){
      stripe(N,1,u=>{
        let [s,p,dx,dz,edge]=get(u),phase=s*1.915-ts*.217+Math.PI*k;
        const wriggle=.127*Math.sin(phase)*edge+.031*Math.sin(s*4.71-ts*.388+k);
        const r=.090+.032*Math.sin(phase+2);
        return [[p[0]+wriggle*dx,.105+.047*Math.cos(phase),p[1]+wriggle*dz],dx*r,.052*r,dz*r,s,edge*bright*(.29+.085*Math.cos(phase))]
      })
    }
    const tip=q.silk(b),glow=bright*wave(0,.51,w);
    pool([tip[0],.104,tip[1]],.42,glow*.54);
    pool([tip[0],.044,tip[1]],.67,glow*.51,true)
  }
  const turn=X.turn,live=X.swirl;
  if(X.visible){
   pool([base[0],.021,base[1]],size*1.57,.203,true);
   const small=X.narrow;
   if(small>.025){
    const k=turn+.824;
    pool([base[0]+size*Math.cos(k),X.y+.014,base[1]+size*Math.sin(k)],size*.57,.84*small);
    for(let n=0;n<8;n++){
      const w=turn+n*Math.PI*.25,h=size*(n===1?1.218:1.082);
      pool([base[0]+h*Math.cos(w),X.y+.004,base[1]+h*Math.sin(w)],size*(n===1?.346:.212),small*(n===1?.89:.42))
    }
    stripe(21,4,u=>{
      const v=k+u*1.08,d=Math.cos(v),e=Math.sin(v);
      return [[base[0]+d*size,X.y+.014,base[1]+e*size],d*size*.201,0,e*size*.201,u,.79*small*(1-u)]
    })
   }
  }
  if(live>.001){
    const guide=X.fold,cone=X.cone;
    const bloom=cap(live*1.4)*cap(.74+.26*Math.cos(.65*ts));
    const orbitRadius=size+Math.sin(cone*Math.PI)*.31;
    pool(p0,.27+.26*live,.34*live+.54*X.dash);
    pool([base[0],.043,base[1]],1.38*live,.62*bloom,true);
    const phase=turn+cone*1.12;
    // Eight curves that remember the eight motif positions of the same ring.
    for(let k=0;k<8;k++){
      const angle=turn+k*Math.PI/4;
      stripe(24,2,u=>{
       const v=angle+(1-u)*(1.47+.6*cone),dx=Math.cos(v),dz=Math.sin(v);
       const r=Math.max(.019,orbitRadius)*(.038+.958*Math.pow(u,1.38));
       const y=X.y+.197*Math.sin(Math.PI*u)*(.4+.6*cone)+.067*Math.sin(k*2.7+ts*.26)*u*(1-u);
       const w0=.017+.057*Math.sin(Math.PI*u);
       const dist=guide>.5?1-u:u;
       return [[base[0]+dx*r,y,base[1]+dz*r],dx*w0,w0*.29,dz*w0,u,
       (.28+.48*wave(0,.17,u))*wave(0,.1,1-u)*live*(.53+.47*Math.pow(Math.cos(5*dist-ts*.225),2))]
      })
    }
    for(let k of [0,1]){
     const rad=.093+Math.sin(Math.PI*cone)*.485+size*.67+k*.088;
     stripe(80,4,u=>{
       const a=phase+u*2*Math.PI,dx=Math.cos(a),dz=Math.sin(a);
       const y=X.y+.046*Math.cos(4*a)*cone;
       return [[base[0]+dx*rad,y,base[1]+dz*rad],dx*.072,.009,dz*.072,u*17,
        .67*live*(.52+.48*Math.cos(4*a-ts*.16+k))]
     })
    }
    const wavefront=(1-cone)*1.02+.138;
    stripe(78,4,u=>{
       const a=u*Math.PI*2,dx=Math.cos(a),dz=Math.sin(a);
       return [[base[0]+dx*wavefront,.034,base[1]+dz*wavefront],dx*.087,0,dz*.087,u*11,live*.42]
    })
  }
  if(!used)return;
  if(used>plume.length)throw Error('Ribbon buffer exceeded');
  g.useProgram(beamProgram);g.bindVertexArray(beamVA);
  const v=beamLoc;
  g.uniform3fv(v.eye,viewEye);g.uniform3fv(v.front,norm(cross(viewUp,viewRight)));
  g.uniform3fv(v.rightward,viewRight);g.uniform3fv(v.upward,viewUp);
  g.uniform1f(v.invtan,fovScale);g.uniform1f(v.tick,ts);
  g.bindBuffer(g.ARRAY_BUFFER,beamVB);g.bufferData(g.ARRAY_BUFFER,plume.subarray(0,used),g.DYNAMIC_DRAW);
  g.enable(g.BLEND);g.depthMask(false);g.blendFunc(g.ONE,g.ONE);
  g.drawArrays(g.TRIANGLE_STRIP,0,used/8);
  g.depthMask(true);g.disable(g.BLEND);g.bindVertexArray(null);g.useProgram(prog)
 }
