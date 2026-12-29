from pathlib import Path
import json,hashlib
e=Path(__file__).resolve().parent
m=e.parent/'shared'
def r(p):return p.read_text('utf8')
def bit(s,start,end):return s[s.index(start):s.index(end,s.index(start))]
s=r(m/'stage.js')
a=s[:s.index('const tr=')]+bit(s,'const mesh=',' function setCamera(c,frame)').replace('const playAtlas=celestial(g,canvas);','')
a=a.replace('vec3 eye,tint;', 'vec3 eye,tint,ringPoint,foot;').replace("'tint','kind'","'tint','kind','ringPoint','foot'")
a=a[:a.index('  float r=length(p*.97)')]+r(e/'stone.glsl')+a[a.index(' pixel=vec4(col,1.);'):]
a=a.replace('function draw(ar,m,tint=0xffffff,kind=0) {','let baking=null;function draw(ar,m,tint=0xffffff,kind=0) {if(baking){baking(ar,m,tint,kind);return}')
a+=bit(s,' function hero',' return (version,cam,frame,fx)=>{')
a=a.replace('id<=7||id===15','id<=8||id===15').replace('if(!(j===6&&first))','')
a=a.replace('function hero(dat,first,frame) {','function hero(dat,first,frame,fold=0) {').replace('prev[n]=m;', '''if(id<0&&(fold>0||fold<0&&o.x>0)){
     // Let the lower fabric slide away from a nearby wall, keeping its belt attachment.
     for(let k of [0,4,8])m[k+2]-=m[k+1]*Math.abs(fold);
   }
   prev[n]=m;''')
fog=r(e/'aureole.fsh').replace('#version 150','#version 300 es\nprecision highp float;precision highp int;uniform float forming;uniform int mode;uniform vec2 ornament;').replace('if(a<.003)discard;',r(e/'reveal.glsl'))
a+=r(e/'rim.js').replace('/*SOURCE*/',r(e/'ring.vert')).replace('/*MATERIAL*/',fog)
a+=r(e/'court.js')+r(e/'wrist.js')+r(e/'draw.js')+'\n'
model={'rig':json.loads(r(m/'rig.json')),'rest':json.loads(r(e/'pose.json')),'sword':json.loads(r(e/'sword.json'))}
source=r(e/'path.js')+'\n'+a+r(e/'ui.js')
page=r(e/'sheet.html').replace('/*JS*/',source).replace('/*DATA*/',json.dumps(model,separators=(',',':')))
assert '/*SOURCE*/' not in page
(e/'index.html').write_text(page,'utf-8',newline='\n')
print(len(page),hashlib.sha256(page.encode('utf-8')).hexdigest())
