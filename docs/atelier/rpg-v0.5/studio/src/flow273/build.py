from pathlib import Path
import hashlib
p=Path(__file__).parent
def read(q):return q.read_text('utf-8')
base=read(p.parent/'wrist254'/'index.html')
assert 'const state=newState(),views' in base
js=base.split('<script>const DATA=',1)[1].split('const state=newState(),views',1)[0]
js='const DATA='+js
def put(x,y,n=1):
 global js
 assert js.count(x)==n,(x,js.count(x),n)
 js=js.replace(x,y)
put('*.5625','*.75',6)
put('uniform vec4 photo;', 'uniform vec4 photo;uniform vec4 flow,trackLight;')
put("'lobe','photo','beadA'","'lobe','photo','flow','trackLight','beadA'")
put(' col=mix(col,vec3(.046',read(p/'body.glsl')+'\n col=mix(col,vec3(.046')
put("uniform float forming;", "uniform float forming;uniform vec3 ribbons;")
put("'mode','ornament','ringU'", "'mode','ornament','ribbons','ringU'")
put("g.uniform1f(u.forming,x.glow);", "g.uniform1f(u.forming,x.glow);g.uniform3f(u.ribbons,x.release||0,x.sections||0,x.tail||0);")
put("    if(a<.003)discard;",read(p/'rim.glsl')+'\n    if(a<.003)discard;')
put(' function perspective(cam,spin,bearing){',read(p/'weave.js')+'\n function perspective(cam,spin,bearing){')
put('   let w=sub(eye0,aim)', '   if(flowLens){[eye0,aim,fov]=flowLens}\n   let w=sub(eye0,aim)')
put('   const t=state.clock;\n   g.clear(', """   const t=state.clock;
   const port=state.port;
   g.enable(g.SCISSOR_TEST);g.viewport(...port);g.scissor(...port);
   g.clear(""")
put('const W=motionState(state,cam),k=W.amount;', '''const W=motionState(state,cam),isFirst=state.version===1;
   W.amount=wave(74,95,t);const k=W.amount;
   const scene=choreograph(state,W,tone);
   flowLens=scene.lens;
   const originalN=norm(cross(W.rz,W.ru));
   const origA=W.angle;
   W.angle=scene.turn;
   g.uniform4f(loc.flow,t,state.version,0,0);
   g.uniform4f(loc.trackLight,...scene.light,scene.power);''')
put("g.uniform3fv(loc.ringPoint,W.path);","g.uniform3fv(loc.ringPoint,blend(W.path,W.ctr,wave(27,71,t)));")
put('g.uniform4f(loc.photo,W.radius,power,lights?flare*falloff:0,night?1:0);','g.uniform4f(loc.photo,mix(W.radius,.268,power),power,lights?flare*falloff:0,night?.87:.31);')
put('if(W.ring>.71&&k>.06){','if(k>.06){')
put("   hero(W.mats,cam===2,t*4,0);","   g.uniform4f(loc.flow,t,state.version,scene.body,scene.flash);\n   hero(W.mats,cam===2,t*4,0);")
put('   return pose\n }','''   const lean=wave(4,33,t)*(1.-wave(39,82,t));
   const bow=.12*lean+.19*wave(46,83,t);
   const turnHead=frameAt(...xyz(pose.slice(32,48)),.31*wave(26,79,t),bow);
   const baseHead=xyz(pose.slice(32,48));
   pose.set(relative(modify(turnHead,...mul(baseHead,-1)),pose.slice(32,48)),32);
   const gather=wave(12,35,t)*(1-wave(42,74,t));
   const shoulder=xyz(pose.slice(96,112));
   const inward=frameAt(...shoulder,-.18*gather,.34*gather,.22*gather);
   for(let n=6;n<=8;n++){let m=pose.subarray(n*16,n*16+16);m.set(relative(modify(inward,...mul(shoulder,-1)),m))}
   return pose
 }''')
i=js.index('   const opening=1-wave')
j=js.index('\n }',js.index('   return {gl:g.getError()',i))
js=js[:i]+"""
   if(scene.release<1){
     drawSigil({hub:W.path,u:W.ru,v:W.rz,turn:origA,radius:W.radius,pulse:.10+scene.ignite*.44,style:12,
       small:0,width:.067,glow:1,strength:.995,t,tone,release:scene.release,sections:isFirst?1:16,tail:scene.ignite});
     if(scene.release<.004)drift(W,state,cam,tone);
   }
   const count=flushGlow(tone);
   g.disable(g.SCISSOR_TEST);
   return {error:g.getError(),count,view,body:scene.body,release:scene.release,wear:k,centre:W.ctr,axis:W.axis,
      hand:xyz(W.mats.subarray(112,128)),phase:scene.phase,loops:ghost.length,time:t,light:scene.light,energy:scene.power};
"""+js[j:]
out=read(p/'sheet.html').replace('/*SOURCE*/',js+'\n'+read(p/'controls.js'))
assert '/*SOURCE*/' not in out and '/*JS*/' not in out
(p/'index.html').write_text(out,'utf-8',newline='\n')
print('Built',len(out),'chars',hashlib.sha256(out.encode('utf-8')).hexdigest())
