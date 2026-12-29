from pathlib import Path
import hashlib
e=Path(__file__).resolve().parent
def r(p):return p.read_text('utf-8')
source=r(e.parent/'flow273'/'index.html')
js='const DATA='+source.split('<script>const DATA=',1)[1].split('let drawView,frame=0,active=',1)[0]
def put(a,b,num=1):
 global js
 if js.count(a)!=num:raise ValueError((a,js.count(a)))
 js=js.replace(a,b)
put('*invtan*.75','*invtan*.5625',5)
put('function choreograph(state,W,tone){',r(e/'inward.js')+'\n function choreograph(state,W,tone){')
put('const W=motionState(state,cam),isFirst=state.version===1;','const W=motionState(state,cam),isFirst=state.version===1;')
put('W.amount=wave(74,95,t);','W.amount=wave(74,95,t)*(1-wave(101,109,t));')
put("const lens=[eye,aim,fov];",'''const lens=stageCamera(t,focus,state.pan||0,W);
   const flocks=[0,0,0];
   if(state.level){
     for(const a of [true,false]){
       const r=intake(t,W,state.level,focus,a);
       for(let i=0;i<3;i++)flocks[i]+=r[i]
     }
   }''')
put('return {release,lens,light,power,turn,body,ignite:ready,flash,phase:',"""return {flocks,release,lens,light,power,turn,body,ignite:ready,flash,phase:""")
put('const count=flushGlow(tone);','const received=eighth(t,W,tone);const count=flushGlow(tone);')
put('energy:scene.power};','energy:scene.power,flocks:scene.flocks,received};')
put('   draw(o.v,m)','   if(id!==15)draw(o.v,m)')
put('const tilt=frameAt(.396,1.35,.15,.53*aim,-.574*aim,-.1*twist);',
    'const tilt=frameAt(.396,1.35,.15,.53*aim,-.574*aim,-.1*twist);')
put('     m.set(relative(motion,m))','''     if(b>=3&&b<=5){
       const open=wave(9,35,t)*(1-wave(45,74,t));
       const right=frameAt(-.24,1.41,-.211,-.17+open*.41,-.27-open*.61,-.18-open*.36);
       m.set(relative(modify(right,.24,-1.41,.211),m))
     }
     m.set(relative(motion,m))''')
put('   const bow=.12*lean+.19*wave(46,83,t);','   const bow=.12*lean+.19*wave(46,83,t)-.32*wave(106,126,t)+.21*wave(127,153,t);')
put('.31*wave(26,79,t),bow','.31*wave(26,79,t)*(1-wave(105,130,t)),bow')
put('   g.uniform4f(loc.flow,t,state.version,0,0);','   g.uniform4f(loc.flow,t,state.level,0,0);')
put("g.uniform3fv(loc.ringPoint,blend(W.path,W.ctr,wave(27,71,t)));","g.uniform3fv(loc.ringPoint,blend(blend(W.path,W.ctr,wave(27,71,t)),[0,.128,0],wave(111,154,t)));")
put("   const power=wave(0,1,k),q=W.angle*2.29;","   const power=wave(0,1,k),q=W.angle*2.29;")
put('g.uniform4f(loc.photo,mix(W.radius,.268,power),power,lights?flare*falloff:0,night?.87:.31);','g.uniform4f(loc.photo,mix(mix(W.radius,.268,power),2.62,wave(118,153,t)),power,lights?flare*falloff:0,night?.91:.40);')
put(' // Body-space tracery',r(e/'floor.glsl')+'\n // Body-space tracery')
put(' const angle=-rad',' const angle=-rad')
js+=r(e/'stage.js')
out=r(e/'sheet.html').replace('/*SOURCE*/',js)
(e/'index.html').write_text(out,'utf-8',newline='\n')
print('absorb275',hashlib.sha256(out.encode('utf-8')).hexdigest())
