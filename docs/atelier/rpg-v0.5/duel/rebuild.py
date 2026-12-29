"""R277-290. Read the supplied archive as data only, without extracting executable content."""
from pathlib import Path
import sys,hashlib,json,base64,zipfile,tempfile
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
if len(sys.argv)!=3:raise SystemExit('usage: python '+Path(__file__).name+' "打斗素材交接包(1).zip" "new_output_dir"')
parts=Path(sys.argv[1]).resolve()
if sha(parts)!='339fb18771337cf0d5bf40174c1d6c5f74051199a8ee01f9b0fda4adfacd9599':
 raise SystemExit('Expected the supplied second archive with 08. Verify checksum and version first.')
output=Path(sys.argv[2]).resolve()
if output.exists()and any(output.iterdir()):raise SystemExit('Choose an empty output directory.')
output.mkdir(parents=True,exist_ok=True)
import io,csv,collections
pack=zipfile.ZipFile(parts)
archRoot='打斗素材交接包/'
indexMembers=[v[len(archRoot):]for v in pack.namelist() if v.startswith(archRoot)]
def arcBytes(k):
 if k in indexMembers:return pack.read(archRoot+k)
 matches=[p for p in indexMembers if p.endswith('/'+k)]
 if len(matches)!=1:raise ValueError((k,matches[:5]))
 return pack.read(archRoot+matches[0])
def arcText(k):return arcBytes(k).decode('utf-8-sig')
def table(k):return list(csv.DictReader(io.StringIO(arcText(k))))

dest=output
hitlab=dest
sc=home/'src/contact'
ct2=home/'src/riposte'
ct3=home/'src/second'
ct4=home/'src/drawout'
ct5=home/'src/settle'
ct6=home/'src/link'
ct7=home/'src/angle'
import wave,struct,numpy as np
from scipy.signal import resample_poly
import math
audioRows=table('打击音效总表.csv')
def samples(id):
 off=next(r for r in audioRows if int(r['index'])==id)
 with wave.open(io.BytesIO(arcBytes('01_打击音效/'+off['wav'])),'rb')as f:
  rate=f.getframerate()
  assert f.getsampwidth()==2 and f.getnchannels()==int(off['channels']) and rate==int(off['sample_rate'])
  x=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float).reshape(-1,f.getnchannels()).mean(axis=1)/32768.
 return x,rate
def wavsave(p,x,hz=48000):
 with wave.open(str(p),'wb')as s:
  s.setparams((1 if x.ndim==1 else x.shape[1],2,hz,len(x),'NONE',''))
  s.writeframes(np.clip(np.round(x*32768),-32767,32767).astype('<i2').tobytes())
def res(x,hz,target=48000):
 if hz==target:return x.copy()
 g=math.gcd(hz,target)
 return resample_poly(x,target//g,hz//g)
def take(num):
 a,h=samples(num)
 return res(a,h)

from scipy.signal import butter,sosfilt
import base64
audroot=hitlab/'mix';audroot.mkdir(exist_ok=True)
# (id, offset_ms, length_ms, normalized peak, playback_rate, fade_ms, lp)
def mix1(k,ls):
 runs=[]
 for idx,off,ms,pk,rate,fout,lp in ls:
  a=take(idx);y=res(a,int(48000*rate),48000)[:round(ms*48)]
  y=sosfilt(butter(2,65 if k.startswith('wind') else 46,btype='high',fs=48000,output='sos'),y)
  y=sosfilt(butter(2,lp,btype='low',fs=48000,output='sos'),y)
  y=y*pk/max(abs(y));n=min(48*fout,len(y));y[-n:]*=np.cos(np.linspace(0,np.pi/2,n))**2
  y[:6]*=np.linspace(0,1,6)
  runs.append((off*48,y))
 out=np.zeros(max((n+len(y)for n,y in runs)))
 for start,y in runs:out[start:start+len(y)]+=y
 # bound peaks and keep differentiated physical force
 if not k.startswith(('wind','attack')):out*=([.73,.777,.843]if k.startswith('flesh')else [.79,.80,.87] if k.startswith('parry') else [.64,.66,.71])[int(k[-1])-1]/max(abs(out))
 wavsave(audroot/(k+'.wav'),out)
 return np.round(out*32768)/32768.

lay=json.loads(read(home/'data/layout.json'))
riprules=json.loads(read(home/'data/rip.json'))
for key,ls in lay['rules'].items():mix1(key,ls)
for key,ls in riprules.items():mix1('wind_'+key,ls)
main=read(home/'src/rig.js')
stage=read(home/'src/stage.js')
files0={name:base64.b64encode(arcBytes('02_刀光火花与受击贴图/PNG预览/'+name+'.png')).decode()for name in ['s31401','s11610','s01003']}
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
pack.close()
for scene,v in json.loads(read(home/'data/pages.json')).items():
 digest=sha(dest/scene/'index.html')
 print(scene,digest)
 if digest!=v['sha256']:raise ValueError('Unexpected page hash. Check versions, recipes and sources.')
print('10/10 identical pages rebuilt locally. Files in output directory are for local study only.')
