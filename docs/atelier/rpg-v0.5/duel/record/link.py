"""Offline render of the local study only. Run in a copy of this folder."""
from lab import *
import imageio_ffmpeg as ff,psutil,subprocess,math
fps=60
exe=ff.get_ffmpeg_exe()
dst=e/'silent.mp4'
args=[exe,'-hide_banner','-loglevel','error','-y','-threads','1','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-x264-params','rc-lookahead=8:bframes=2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-an',str(dst)]
raw=r"""([scene,t])=>{
 cancelAnimationFrame(frame);
 const shots=[["回刺接三连", 0, 49, 1, 0.12, "through", 0, 1, "回刺算第一剑，抽剑时再按，顺势返撩、截月"], ["挥空重起", 0, 58, 1, 0.17, "missed", 4, 1, "回刺扎空后再点，从第一剑平刺起手"], ["从低到高", 16, 45, 0.25, 0.12, "through", 6, 1, "压腕补步，返撩挑起一侧，截月从肩上劈下"], ["重新瞄准", 16, 54, 0.5, 0.14, "missed", 4, 1, "先看空剑，再看新一剑起手前的转身"], ["第一人称", 0, 49, 1, 0.12, "through", 2, 0, "从交刃到收剑　 /　 轻斜斩来刀"], ["对手闪开", 15, 38, 0.5, 0.11, "escape", 4, 1, "回刺命中，返撩被躲开　 /　 第二剑只留风声"], ["只点一次", 0, 32, 1, 0.18, "stop", 6, 1, "拔剑时不再输入，双方站稳收势"]];
 if(!window.platel){window.platel=document.createElement('canvas');platel.width=1280;platel.height=812}
 const c=platel.getContext('2d'),v=document.getElementById('arena');
 c.fillStyle='#08131e';c.fillRect(0,0,1280,812);
 const color='#f6c98a',white='#edf2f7',aqua='#91dfd2',grey='#aec4d2',rule='#2a4353';
 function text(s,x,y,size,col,bold=false,side='left'){
   c.fillStyle=col;c.textAlign=side;c.font=(bold?'600 ':'400 ')+size+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillText(s,x,y)
 }
 const [label,lo,hi,rate,hold,tag,cam,hvy,hint]=shots[scene];
 if(!window.replays)window.replays=shots.map(r=>demoRoute(r[5],!!r[7]));
 const q=replays[scene],rail=clamp((t-lo)/(hi-lo));
 renderAt(t,q,cam,true,'full');
 c.drawImage(v,0,52,1280,720);
 text('连锋',20,35,25,color,true);text('／  '+label,113,35,23,white,true);
 text(hint,366,34,19,grey);text(rate===1?'正常速度':rate===.25?'四分之一速':'半速',1253,35,20,aqua,true,'right');
 const actions=eventsOf(q);
 const count=actions.filter(e=>e.hit&&e.at<=t).length;
 const idx=actions.findLastIndex(e=>e.start<=t);
 const active=actions[idx];
 const g=c.createLinearGradient(0,52,0,148);g.addColorStop(0,'#03131bd9');g.addColorStop(1,'#03131b00');c.fillStyle=g;c.fillRect(0,52,1280,96);
 const begin=t<11?'对手起手':t<11+q.open?'振刀':'刀刃弹开';
 const step=active?(t<active.at?active.name+'出刃':t-active.at<3.6?active.name+(active.hit?'命中':'挥空'):q.acts[idx]?'准备接招':'收势'):begin;
 text(step,24,91,22,active&&!active.hit&&t>=active.at?'#ffa48b':color,true);
 text('命中  '+count+'  次',1256,91,19,white,true,'right');
 c.fillStyle=rule;c.fillRect(0,772,1280,3);c.fillStyle=aqua;c.fillRect(0,772,1280*rail,3);
 text((scene+1)+' / '+shots.length+'    ·    七杀剑',21,801,16,grey);
 const space=172,origin=640-space*(actions.length-1)/2;
 actions.forEach((ev,i)=>{
   const x=origin+i*space;
   const name=(ev.idx==='空'?'':ev.idx+'  ')+ev.name+(t>=ev.at&&!ev.hit?'  ×':'');
   text(name,x,801,17,t>=ev.at?(ev.hit?aqua:'#ffab98'):t>=ev.start?color:grey,true,'center');
   if(i<actions.length-1)text('→',x+space*.5,801,16,'#5a7788',false,'center');
   if(ev.at>=lo&&ev.at<=hi){c.fillStyle=t>=ev.at?(ev.hit?white:'#ffa48b'):grey;c.fillRect(1280*(ev.at-lo)/(hi-lo)-1.5,768,3,10)}
 });
 text('离线试样     /     模拟按键',1256,801,16,grey,false,'right');
 return platel.toDataURL('image/jpeg',.966).split(',')[1]
}"""
shots=[["回刺接三连", 0, 49, 1, 0.12], ["挥空重起", 0, 58, 1, 0.17], ["从低到高", 16, 45, 0.25, 0.12], ["重新瞄准", 16, 54, 0.5, 0.14], ["第一人称", 0, 49, 1, 0.12], ["对手闪开", 15, 38, 0.5, 0.11], ["只点一次", 0, 32, 1, 0.18]]
scenes=[];frames=[];errors=[]
for i,(name,lo,hi,rate,hold) in enumerate(shots):
 scenes.append(dict(name=name,start=len(frames)/fps,rate=rate,ticks=[lo,hi],hold=hold))
 for j in range(int(round((hi-lo)*fps/(20*rate)))+1):
  frames.append((i,lo+j*rate*20/fps))
 frames.extend([frames[-1]]*int(round(hold*fps)))
def room():
 for _ in range(128):
  if psutil.virtual_memory().available>=845*2**20:return
  time.sleep(.5)
 raise RuntimeError("Low available memory. Try the interactive version first.")
room()
with sync_playwright() as driver:
 b,p=launch(driver)
 p.on('pageerror',lambda err:errors.append(str(err)))
 try:
  with subprocess.Popen(args,stdin=subprocess.PIPE) as cp:
   last=None;block=None
   for idx,f in enumerate(frames):
    if idx%60==0:(e/'progress.txt').write_text(str(idx)+' / '+str(len(frames)));print(idx,len(frames),'frames',psutil.virtual_memory().available//2**20,'MiB free',flush=True)
    if idx%12==0 and psutil.virtual_memory().available<600*2**20:room()
    if f!=last:
     block=base64.b64decode(p.evaluate(raw,list(f)))
     assert len(block)>5000 and block[-2:]==bytes([255,217])
    cp.stdin.write(block);last=f
   cp.stdin.close();assert cp.wait()==0
 finally:b.close()
assert not errors,errors
subprocess.run([exe,'-v','error','-xerror','-threads','2','-i',str(dst),'-f','null','-'],check=True)
n,secs=ff.count_frames_and_secs(str(dst))
assert n==len(frames) and abs(secs-n/fps)<.05,(n,secs)
def sha256(f):return hashlib.sha256(f.read_bytes()).hexdigest()
meta=dict(samples=n,duration=n/fps,fps=fps,size=dst.stat().st_size,scenes=scenes,preview=sha256(e/'index.html'),sha=sha256(dst),scope='Offline WebGL study only, no sound')
(e/'movie.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n','utf-8')
print(meta,flush=True)
