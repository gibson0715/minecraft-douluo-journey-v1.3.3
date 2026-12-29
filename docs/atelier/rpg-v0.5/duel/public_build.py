"""Build the 10 offline WebGL practice pages with generated assets."""
from pathlib import Path
import sys,hashlib,json,base64
home=Path(__file__).resolve().parent
def read(p):return p.read_text('utf-8-sig')
def write(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(s,'utf-8',newline='\n')
def sha(p):
 digest=hashlib.sha256()
 with p.open('rb')as f:
  for block in iter(lambda:f.read(1024*1024),b''):digest.update(block)
 return digest.hexdigest()
if not __debug__:raise SystemExit('Run without -O so all checks are enabled.')
from public_media import atlases, write_sounds
if len(sys.argv)!=2:raise SystemExit('usage: python -B public_build.py NEW_OUTPUT_DIRECTORY')
output=Path(sys.argv[1]).resolve()
if output.exists() and any(output.iterdir()):raise SystemExit('Choose a new output directory')
output.mkdir(parents=True,exist_ok=True)
dest=output
hitlab=dest
sc=home/'src/contact'
ct2=home/'src/riposte'
ct3=home/'src/second'
ct4=home/'src/drawout'
ct5=home/'src/settle'
ct6=home/'src/link'
ct7=home/'src/angle'

lay=json.loads(read(home/'data/layout.json'))
write_sounds(dest/'mix')
main=read(home/'src/rig.js')
stage=read(home/'src/stage.js')
files0=atlases()
main='const ATL='+json.dumps(files0)+';\n'+main.replace('uniform vec3 eye,tint;','uniform sampler2D brush;uniform vec3 eye,tint;').replace(' vec3 s=normalize(eye-vertex);',' if(kind==4){pixel=vec4(texture(brush,color.xy).rgb*tint*color.a,1.);return;}\n vec3 s=normalize(eye-vertex);')

u=read(sc/'template.html');js=main+read(sc/'duel.js')+read(sc/'meat.js')+stage+read(sc/'spark.js')+read(sc/'draw.js')

sfxs={k:base64.b64encode((hitlab/'mix'/(k+'.wav')).read_bytes()).decode()for k in lay['rules']}
u=u.replace('/*GAME*/',js).replace('/*SOUND*/','const files='+json.dumps(sfxs)+';const timelines='+json.dumps(lay['events'])+';')
write(dest/'contact'/'index.html',u.replace('/*UI*/',read(sc/'ui.js')if(sc/'ui.js').exists()else ''))

u=read(ct2/'template.html');js=main+read(ct2/'duel.js')+read(ct2/'follow.js')+stage+read(ct2/'spark.js')+read(ct2/'draw.js')

sfxs={k:base64.b64encode((hitlab/'mix'/(k+'.wav')).read_bytes()).decode()for k in [*lay['rules'],'wind_clothL','wind_clothR','wind_groundHeel']}
u=u.replace('/*GAME*/',js).replace('/*SOUND*/','const files='+json.dumps(sfxs)+';const timelines='+json.dumps(lay['events'])+';')
write(dest/'riposte'/'index.html',u.replace('/*UI*/',read(ct2/'ui.js')if(ct2/'ui.js').exists()else ''))

u=read(ct3/'template.html');js=main+read(ct3/'duel.js')+read(ct3/'follow.js')+stage+read(ct3/'spark.js')+read(ct3/'blood.js')+read(ct3/'draw.js')

sfxs={k:base64.b64encode((hitlab/'mix'/(k+'.wav')).read_bytes()).decode()for k in [*lay['rules'],'wind_clothL','wind_clothR','wind_groundHeel']}
u=u.replace('/*GAME*/',js).replace('/*SOUND*/','const files='+json.dumps(sfxs)+';const timelines='+json.dumps(lay['events'])+';')
write(dest/'second'/'index.html',u.replace('/*UI*/',read(ct3/'ui.js')if(ct3/'ui.js').exists()else ''))

stage=stage.replace('  let prev=[];', '  if(curSide===1)robe(B);\n  let prev=[];').replace('   prev[n]=m;', '   prev[n]=m;\n   if(curSide===1&&id>0&&id<=8)continue;')
u=read(ct4/'template.html');js=main+read(ct4/'duel.js')+read(ct4/'follow.js')+stage+read(ct4/'spark.js')+read(ct4/'blood.js')+read(ct4/'cloth.js')+read(ct4/'pierce.js')+read(ct4/'draw.js')

sfxs={k:base64.b64encode((hitlab/'mix'/(k+'.wav')).read_bytes()).decode()for k in [*lay['rules'],'wind_clothL','wind_clothR','wind_groundHeel']}
u=u.replace('/*GAME*/',js).replace('/*SOUND*/','const files='+json.dumps(sfxs)+';const timelines='+json.dumps(lay['events'])+';')
write(dest/'drawout'/'index.html',u.replace('/*UI*/',read(ct4/'ui.js')if(ct4/'ui.js').exists()else ''))

u=read(ct5/'template.html');js=main+read(ct5/'duel.js')+read(ct5/'follow.js')+stage+read(ct5/'spark.js')+read(ct5/'blood.js')+read(ct5/'cloth.js')+read(ct5/'pierce.js')+read(ct5/'draw.js')

sfxs={k:base64.b64encode((hitlab/'mix'/(k+'.wav')).read_bytes()).decode()for k in [*lay['rules'],'wind_clothL','wind_clothR','wind_groundHeel']}
u=u.replace('/*GAME*/',js).replace('/*SOUND*/','const files='+json.dumps(sfxs)+';const timelines='+json.dumps(lay['events'])+';')
write(dest/'settle'/'index.html',u.replace('/*UI*/',read(ct5/'ui.js')if(ct5/'ui.js').exists()else ''))

u=read(ct6/'template.html');js=main+read(ct6/'duel.js')+read(ct6/'follow.js')+read(ct6/'chain.js')+stage+read(ct6/'spark.js')+read(ct6/'blood.js')+read(ct6/'cloth.js')+read(ct6/'pierce.js')+read(ct6/'draw.js')

sfxs={k:base64.b64encode((hitlab/'mix'/(k+'.wav')).read_bytes()).decode()for k in [*lay['rules'],'wind_clothL','wind_clothR','wind_groundHeel']}
u=u.replace('/*GAME*/',js).replace('/*SOUND*/','const files='+json.dumps(sfxs)+';const timelines='+json.dumps(lay['events'])+';')
write(dest/'link'/'index.html',u.replace('/*UI*/',read(ct6/'ui.js')if(ct6/'ui.js').exists()else ''))

main=main.replace('  col*=1.-.61*exp(-dot(p,p)*3.8);','').replace('  col*=1.-.49*exp(-dot(p-vec2(0,2.1),p-vec2(0,2.1))*3.);','')
u=read(ct7/'template.html');js=main+read(ct7/'duel.js')+read(ct7/'follow.js')+read(ct7/'chain.js')+read(ct7/'angle.js')+stage+read(ct7/'spark.js')+read(ct7/'armor.js')+read(ct7/'draw.js')

sfxs={k:base64.b64encode((hitlab/'mix'/(k+'.wav')).read_bytes()).decode()for k in [*lay['rules'],'wind_clothL','wind_clothR','wind_groundHeel']}
u=u.replace('/*GAME*/',js).replace('/*SOUND*/','const files='+json.dumps(sfxs)+';const timelines='+json.dumps(lay['events'])+';')
write(dest/'angle'/'index.html',u.replace('/*UI*/',read(ct7/'ui.js')if(ct7/'ui.js').exists()else ''))

ct8=home/'src/pivot'
u=read(ct8/'template.html');js=main+read(ct7/'duel.js')+read(ct7/'follow.js')+read(ct7/'chain.js')+read(ct8/'angle.js')+stage+read(ct7/'spark.js')+read(ct7/'armor.js')+read(ct8/'draw.js')
u=u.replace('/*GAME*/',js).replace('/*SOUND*/','const files='+json.dumps(sfxs)+';const timelines='+json.dumps(lay['events'])+';')
write(dest/'pivot'/'index.html',u.replace('/*UI*/',read(ct8/'ui.js')))
ct9=home/'src/retry'
u=read(ct9/'template.html');js=main+read(ct7/'duel.js')+read(ct7/'follow.js')+read(ct7/'chain.js')+read(ct9/'angle.js')+stage+read(ct7/'spark.js')+read(ct7/'armor.js')+read(ct9/'draw.js')
u=u.replace('/*GAME*/',js).replace('/*SOUND*/','const files='+json.dumps(sfxs)+';const timelines='+json.dumps(lay['events'])+';')
write(dest/'retry'/'index.html',u.replace('/*UI*/',read(ct9/'ui.js')))
ct10=home/'src/reserve'
u=read(ct10/'template.html');js=main+read(ct7/'duel.js')+read(ct7/'follow.js')+read(ct7/'chain.js')+read(ct10/'angle.js')+stage+read(ct7/'spark.js')+read(ct7/'armor.js')+read(ct10/'draw.js')
u=u.replace('/*GAME*/',js).replace('/*SOUND*/','const files='+json.dumps(sfxs)+';const timelines='+json.dumps(lay['events'])+';')
write(dest/'reserve'/'index.html',u.replace('/*UI*/',read(ct10/'ui.js')))

manifest=json.loads(read(home/'data/public-pages.json'))
for scene,expected in manifest.items():
 p=dest/scene/'index.html'
 digest=sha(p)
 print(scene,digest)
 if digest!=expected['sha256']:raise ValueError('Unexpected page hash. Verify the source version and Python runtime.')
print('PASS 10 offline public pages')
