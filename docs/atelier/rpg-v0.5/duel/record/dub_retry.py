"""Mix game-independent timing from a local render. No audio is distributed with this script."""
from pathlib import Path
import hashlib, json, wave, sys, subprocess, os
import imageio_ffmpeg as ff
import numpy as np
src=Path(__file__).resolve().parent
sounddir=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else src.parent/'mix'
rate=48000
d=json.loads((src/'movie.json').read_text(encoding='utf8'))
m=json.loads((src/'marks.json').read_text(encoding='utf8'))
cuts=json.loads((src/'cuts.json').read_text(encoding='utf8'))
video=src/'silent.mp4'
out=src/'cut.mp4'
assert len(d['scenes'])==len(m)==len(cuts)
assert d['sha']==hashlib.sha256(video.read_bytes()).hexdigest()
assert d['preview']==hashlib.sha256((src/'index.html').read_bytes()).hexdigest()
trace=[];aud=np.zeros(round(d['duration']*rate),dtype=np.float64)
for i,(sc,k,cut) in enumerate(zip(d['scenes'],m,cuts)):
 t0=sc['start'];t1=d['scenes'][i+1]['start'] if i+1<len(m) else d['duration']
 assert sc['name']==cut[0] and k['tag']==cut[5]
 new=[]
 for key,rel in k['audio']:
  a=t0+(rel-sc['ticks'][0]/20)/sc['rate']
  if a<t0 or a>t1:continue
  with wave.open(str(sounddir/(key+'.wav')),'rb')as w:
   assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==rate
   f=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
  start=round(rate*a);end=min(round(rate*t1),start+len(f));n=end-start
  fade=min(605,n)
  if n<=0:continue
  f=f[:n].copy()
  f[-fade:]*=np.cos(np.linspace(0,np.pi/2,fade))**2
  aud[start:end]+=f
  new.append(key)
  trace.append(dict(shot=i+1,tag=sc['name'],sample=key,time=round(a,6),deltaFrame=round(a*d['fps']-round(a*d['fps']),4)))
 assert sum(t.startswith(('iron','flesh'))for t in new)==sum(p['hit'] for p in k['strikes'] if sc['ticks'][0]<=p['at']<=sc['ticks'][1]),new
 assert sum(t.startswith('parry')for t in new)==int(bool(k['blue'] and cut[1]<=11)),new
assert np.max(np.abs(aud))<1
with wave.open(str(src/'master.wav'),'wb')as w:
 w.setparams((1,2,rate,len(aud),'NONE',''));w.writeframes((aud*32767).round().astype('<i2').tobytes())
def call(*cmd):
 return subprocess.check_output([ff.get_ffmpeg_exe(),'-hide_banner','-v','error','-nostdin','-xerror','-threads','1',*map(str,cmd)],stderr=None)
call('-y','-i',video,'-i',src/'master.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','176k','-ar','48000','-movflags','+faststart',out)
raw=call('-i',out,'-vn','-ac','1','-ar',rate,'-f','f32le','-')
decoded=np.frombuffer(raw,'<f4')
assert len(aud)<=len(decoded)<len(aud)+1540
lags=[]
for e in trace:
 if e['sample'].startswith(('iron','parry','flesh')):
  j=round(rate*e['time']);a=decoded[j:j+2400]
  assert np.max(abs(a))>.08
  lag=np.flatnonzero(np.abs(a)>.08)[0]/48
  e['arrival_ms']=round(float(lag),3)
  lags.append(lag)
assert len(lags)==sum(sum(p['hit'] for p in k['strikes'] if c[1]<=p['at']<=c[2]) for k,c in zip(m,cuts))+sum(c[1]<=11 for c in cuts)
assert max(lags)<1000/60
def picturehash(f):
 return call('-i',f,'-map','0:v:0','-an','-f','hash','-hash','sha256','-').decode().strip()
orig=picturehash(video);assert orig==picturehash(out)
n,secs=ff.count_frames_and_secs(str(out));assert n==d['samples'] and abs(secs-d['duration'])<.04
e=dict(**d)
e.update(size=out.stat().st_size,scope='Offline WebGL and simulated inputs. Real-time SFX rescheduled on slow replay.',sha=hashlib.sha256(out.read_bytes()).hexdigest(),events=trace,sameDecodedVideo=orig,peak=float(np.max(abs(decoded))),onsetMs=float(max(lags)),aacSamples=len(decoded))
(src/'finalmovie.json').write_text(json.dumps(e,ensure_ascii=False,indent=2)+'\n','utf8')
print(n,secs,'s',e['size'],'B',e['sha'],len(lags),'hits',e['onsetMs'],'ms',e['peak'],'peak')
print([(s['name'],s['start'])for s in d['scenes']])
