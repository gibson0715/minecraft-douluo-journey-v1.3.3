"""Mix game-independent timing from a local render. No audio is distributed with this script."""
from pathlib import Path
import hashlib, json, wave, sys, subprocess, os
import imageio_ffmpeg as ff
import numpy as np
src=Path(__file__).resolve().parent
sounddir=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else src.parent/'mix'
rate=48000
d=json.loads((src/'movie.json').read_text(encoding='utf8'))
old=json.loads((src/'cues.json').read_text('utf8'))
assert d['samples']==old['samples'] and d['scenes']==old['scenes']
video=src/'preview.mp4'
out=src/'cut.mp4'
assert d['sha']==hashlib.sha256(video.read_bytes()).hexdigest()
assert d['preview']==hashlib.sha256((src/'index.html').read_bytes()).hexdigest()
trace=[];aud=np.zeros(round(d['duration']*rate),dtype=np.float64)
for entry in old['cues']:
 i=entry['ch']-1
 sc=d['scenes'][i]
 assert sc['name']==entry['scene']
 a=entry['time']
 start=round(rate*a)
 t1=d['scenes'][i+1]['start'] if i+1<len(d['scenes']) else d['duration']
 key=entry['sample']
 assert key.isidentifier()
 with wave.open(str(sounddir/(key+'.wav')),'rb')as w:
  assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==rate
  samples=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
 end=min(round(rate*t1),start+len(samples))
 assert end>start
 f=samples[:end-start].copy()
 fade=min(605,len(f));f[-fade:]*=np.cos(np.linspace(0,np.pi/2,fade))**2
 aud[start:end]+=f
 trace.append({k:v for k,v in entry.items() if k!='arrival_ms'})
if np.max(np.abs(aud))>.94:aud*=.94/np.max(np.abs(aud))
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
 if e['sample'].startswith(('iron','parry','flesh','catch')):
  j=round(rate*e['time']);a=decoded[j:j+2400]
  assert np.max(abs(a))>.08
  lag=np.flatnonzero(np.abs(a)>.08)[0]/48
  e['arrival_ms']=round(float(lag),3)
  lags.append(lag)
assert lags and len(trace)==len(old["cues"])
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
