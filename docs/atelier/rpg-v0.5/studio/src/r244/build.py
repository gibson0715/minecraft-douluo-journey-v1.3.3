from pathlib import Path
import json,hashlib
e=Path(__file__).resolve().parent;m=e.parent/'shared'
def read(f):return f.read_text('utf-8-sig')
def block(s,begin,end):return s[s.index(begin):s.index(end,s.index(begin))]
s=read(m/'stage.js')
q={'rig':json.loads(read(m/'rig.json'))}
model={'rig':q['rig'],'acts':json.loads(read(e/'acts.json'))}
del q
engine=s[:s.index('const tr=')]+block(s,'const mesh=',' function setCamera(c,frame)').replace('const playAtlas=celestial(g,canvas);','')
engine=engine.replace('vec2(0,3.8)','vec2(0,2.1)').replace('float r=length(p*.97)','float r=length((p-vec2(0.,1.08))*.615)').replace('abs(p.x)-1.8','abs(p.x)-2.85')
engine=engine.replace('col+=vec3(.26,.35,.36)*(1.-smoothstep(.003,.012,edge))*.72;','').replace('col*=1.-.49*exp(-dot(p-vec2(0,2.1),p-vec2(0,2.1))*3.);','')
ground=block(s,' function ground','  for(let k=0;k<targets.length;k++){')+' }\n'
hero=block(s,' function hero',' return (version,cam,frame,fx)=>{')
engine=engine.replace('uniform vec3 eye,tint;', 'uniform vec3 eye,tint;uniform vec4 storm;')
engine=engine.replace("col=mix(col,vec3(.089",read(e/'light.glsl')+'\\ncol=mix(col,vec3(.089'.replace('\\n',chr(10)))
engine=engine.replace("'tint','kind'","'tint','kind','storm'")
engine=engine.replace('out vec3 vertex;', 'out vec3 vertex; out vec3 localP;').replace(' vertex=(model*vec4(pt,1.)).xyz;', ' vertex=(model*vec4(pt,1.)).xyz;localP=pt;')
engine=engine.replace('out vec4 pixel;',read(e/'noise.glsl')+'\\nout vec4 pixel;'.replace('\\n',chr(10)))
engine=engine.replace('col=mix(col,vec3(.089',read(e/'erosion.glsl')+'\\ncol=mix(col,vec3(.089'.replace('\\n',chr(10)))
engine=engine.replace("'tint','kind','storm'","'tint','kind','storm','ashGate','ridges[0]','ridgeCount','remnant','contour'")
hero=hero.replace('function hero(dat,first,frame) {','function hero(dat,first,frame,club=false){').replace('draw(o.v,m)','if(!club||id!==15)draw(o.v,m)')
st=engine.index('function make(canvas) {')
engine=engine.replace('function draw(ar,m,tint=0xffffff,kind=0) {','let gather=null; function draw(ar,m,tint=0xffffff,kind=0){if(gather){gather(ar,m,tint,kind);return}')
render=read(e/'render.js').replace('/*ASH*/',read(e/'fall.js')+read(e/'hammer.js')+read(e/'ash.js'))
render=render.replace('/*DEER*/',read(e/'deer.js')).replace('/*RIM*/',read(e/'rim.js').replace('/*WEAVE*/',read(e/'weave.js')).replace('/*LAST*/',read(e/'last.js')).replace('/*SOURCE*/',read(e/'ring.vert')).replace('/*MATERIAL*/',read(e/'aureole.fsh').replace('#version 150', '#version 300 es\nprecision highp float;precision highp int;uniform float forming;uniform int mode;').replace('if(a<.003)discard;',read(e/'reveal.glsl'))))
for tag in ['fracture' ,'volt','slash','liquid']:
 render=render.replace('/*'+tag.upper()+'*/',read(e/(tag+'.js')))
out=engine[:st]+read(e/'routes.js') +read(e/'fight.js')+read(e/'sequence.js')+'\n'+engine[st:]+ground+hero+render+'\n'+read(e/'ui.js')
raw=read(e/'sheet.html').replace('/*DATA*/',json.dumps(model,separators=(',',':'))).replace('/*JS*/',out)
assert '/*DATA*/' not in raw and '/*JS*/' not in raw
(e/'index.html').write_text(raw,encoding='utf8',newline='\n')
print(len(raw),hashlib.sha256(raw.encode('utf8')).hexdigest())
