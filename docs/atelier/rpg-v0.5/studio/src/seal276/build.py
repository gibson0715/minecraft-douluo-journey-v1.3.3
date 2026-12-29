"""Compile a self-contained client-side study. No external assets, no save hooks."""
from pathlib import Path
import hashlib
e=Path(__file__).resolve().parent
r=lambda f:f.read_text('utf8')
src=r(e.parent/'absorb275'/'index.html')
js='const DATA='+src.split('<script>const DATA=',1)[1].split('let drawView,frame=0,active=',1)[0]
def insert(a,b):
 global js
 if js.count(a)!=1:raise RuntimeError((a,js.count(a)))
 js=js.replace(a,b)
insert('  return pose\n }',r(e/'hands.js')+'\n  return pose\n }')
insert('uniform vec4 flow,trackLight;','uniform vec4 flow,trackLight,seal;')
insert("'flow','trackLight'","'flow','trackLight','seal'")
insert(' // Body-space tracery',r(e/'altar.glsl')+'\n // Body-space tracery')
insert('   g.uniform4f(loc.flow,t,state.level,0,0);','''   g.uniform4f(loc.flow,t,state.level,0,0);
   const sealPose=ascend(t,W);
   const enhanced=state.drop>0&&t>100;
   g.uniform4f(loc.seal,enhanced?state.drop:0,sealPose.center[1],sealPose.radius,sealPose.beat);''')
insert('   const received=eighth(t,W,tone);','''   const received=enhanced?install(t,W,tone,state.drop,sealPose):eighth(t,W,tone);''')
insert('   const lens=stageCamera(t,focus,state.pan||0,W);','''   const lens=state.drop>0&&t>100?liftCamera(t,focus,state.pan||0,W):stageCamera(t,focus,state.pan||0,W);''')
insert(' function eighth(t,W,tone,finish){','\n'+r(e/'curtain.js')+'\n'+r(e/'land.js')+'\n function eighth(t,W,tone,finish){')
js+=r(e/'stage.js')
out=r(e/'sheet.html').replace('/*SOURCE*/',js)
(e/'index.html').write_text(out,'utf-8',newline='\n')
print('seal276',hashlib.sha256(out.encode('utf8')).hexdigest())
