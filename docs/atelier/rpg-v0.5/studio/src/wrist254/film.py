"""Offline render of the local study only. Run in a copy of this folder."""
from lab import *
import imageio_ffmpeg as ff,psutil,subprocess,math
fps=40
exe=ff.get_ffmpeg_exe()
dst=e/'preview.mp4'
args=[exe,'-hide_banner','-loglevel','error','-y','-threads','1','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-x264-params','rc-lookahead=8:bframes=2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-an',str(dst)]
raw=r"""([scene,t])=>{
 cancelAnimationFrame(frame);
 if(!window.platel){window.platel=document.createElement('canvas');platel.width=1920;platel.height=868;}
 const c=platel.getContext('2d');
 c.fillStyle='#081520';c.fillRect(0,0,1920,868);
 const color='#f6c98a',white='#edf2f7',aqua='#91dfd2',grey='#aec4d2',rule='#2a4353';
 function text(s,x,y,size,col,bold=false,side='left'){
   c.fillStyle=col;c.textAlign=side;c.font=(bold?'600 ':'400 ')+size+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillText(s,x,y)
 }
  const ac=$('arena');const shift=scene===3;
 for(let n=0;n<2;n++){
   const s=newState();s.high=!!n;
   progress(s,25);
   s.night=scene===2;
   if(scene===0){progress(s,10);issue(s,'turn');progress(s,Math.max(0,t-10))}
   else if(scene===1){progress(s,t)}
   else if(scene===2){if(t>15){issue(s,'combat');progress(s,Math.min(t-15,22))}if(t>37){issue(s,'combat');progress(s,t-37)}}
   else{
     for(const [at,cmd] of [[5,'toggle'],[30,'inspect'],[74,'toggle']]){
       if(t<at)break;
       progress(s,at-(s.cursor||0));issue(s,cmd);s.cursor=at
     }
     progress(s,t-(s.cursor||0))
   }
   const camera=scene===0?4:scene===1?6:scene===2?4:0;
   const pan=scene===1?-.71*wave(0,40,t):0;
   const result=drawView(s,camera,5,pan);if(result.gl)throw Error(result.gl);
   c.drawImage(ac,160,0,960,720,960*n,70,960,720)
 }
 text('背后竖环',32,47,27,color,true);text('默认',174,45,21,aqua);
 text('头顶横环',992,47,27,color,true);text('外观可选',1134,45,21,aqua);
 text('浮光    /    同机位对照',1887,45,21,grey,false,'right');
 text(['摄影机不动，人物转身。竖环跟随朝向，横环悬停在头顶。','从斜上方观察环纹和随环流动的细光。','暗场进战时都缩至脚后，脱战恢复各自位置。','点一次收入腕间，再点一次回到选定的跟随位置。'][scene],33,840,24,white);
 text('离线光影试样    ·    无声',1887,840,21,grey,false,'right');
 const rail=t/[38,42,60,102][scene];
 c.fillStyle=rule;c.fillRect(959,70,2,720);
 c.fillRect(0,790,1920,4);c.fillStyle=aqua;c.fillRect(0,790,1920*rail,4);
 return platel.toDataURL('image/jpeg',.973).split(',')[1]
}"""
shots=[('固定机位',0,38,1,.175),('高角度',0,42,1,.175),('暗场',0,60,1,.225),('佩戴',0,102,1,.175)]
scenes=[];frames=[];errors=[]
for i,(name,lo,hi,rate,hold) in enumerate(shots):
 scenes.append(dict(name=name,start=len(frames)/fps,rate=rate,ticks=[lo,hi],hold=hold))
 for j in range(int(round((hi-lo)*fps/(20*rate)))+1):
  frames.append((i,lo+j*rate*20/fps))
 frames.extend([frames[-1]]*int(round(hold*fps)))
def room():
 for _ in range(65):
  if psutil.virtual_memory().available>=1400*2**20:return
  time.sleep(.8)
 raise RuntimeError("Low available memory. Try the interactive version first.")
room()
with sync_playwright() as driver:
 b,p=launch(driver)
 p.on('pageerror',lambda err:errors.append(str(err)))
 try:
  with subprocess.Popen(args,stdin=subprocess.PIPE) as cp:
   last=None;block=None
   for idx,f in enumerate(frames):
    if idx%60==0:print(idx,len(frames),'frames',psutil.virtual_memory().available//2**20,'MiB free',flush=True)
    if idx%20==0 and psutil.virtual_memory().available<800*2**20:room()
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
