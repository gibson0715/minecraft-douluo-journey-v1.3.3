"""Offline render of the local study only. Run in a copy of this folder."""
from lab import *
import imageio_ffmpeg as ff,psutil,subprocess,math
fps=40
exe=ff.get_ffmpeg_exe()
dst=e/'preview.mp4'
args=[exe,'-hide_banner','-loglevel','error','-y','-threads','1','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-tune','zerolatency','-threads','1','-x264-params','rc-lookahead=0:bframes=0','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-an',str(dst)]
raw=r"""([scene,t])=>{
 cancelAnimationFrame(frame);
 if(!window.platel){window.platel=document.createElement('canvas');platel.width=1280;platel.height=848;}
 const c=platel.getContext('2d');
 c.fillStyle='#081520';c.fillRect(0,0,1280,848);
 const color='#f6c98a',white='#edf2f7',aqua='#91dfd2',grey='#aec4d2',rule='#2a4353';
 function text(s,x,y,size,col,bold=false,side='left'){
   c.fillStyle=col;c.textAlign=side;c.font=(bold?'600 ':'400 ')+size+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillText(s,x,y)
 }
 
 const solo=scene===0,w=1280,h=720;
 const rail=solo?(t-93)/(206-93):(t-126)/(179-126);
 renderAt(t,2,0,0,5,false,w);
 c.drawImage(arena,0,60,w,h);
 text('天衡   /   第八环落印',23,40,25,color,true);
 text(solo?'凝镯至归位    ·    正常速度':'悬停至回响    ·    0.5 倍慢放',310,39,18,white);
 text('斗罗之旅   /   离线光影试样',1256,39,17,grey,false,'right');
 const desc=['凝镯升环','凌空蓄势','环压落下','八方落印','七环回响','同高归位'][stage(t)];
 const note=['手镯展开，红环升至头顶','环纹向内收紧，抬臂承托','由慢到快压向地面','新环落地，八道光纹绽开','七枚旧环由外向内依次亮起','余光散尽，八环回到脚边'][stage(t)];
 text(desc,24,823,22,aqua,true);
 text(note,193,822,18,white);
 text('演出时间   '+(t/20).toFixed(2)+' 秒',1256,822,18,grey,false,'right');

 c.fillStyle=rule;
 c.fillRect(0,780,1280,4);c.fillStyle=aqua;c.fillRect(0,780,1280*rail,4);
 return platel.toDataURL('image/jpeg',.973).split(',')[1]
}"""
shots=[("升环至落印",93,206,1,.48),("半速慢放",126,179,.5,.65)]
scenes=[];frames=[];errors=[]
for i,(name,lo,hi,rate,hold) in enumerate(shots):
 scenes.append(dict(name=name,start=len(frames)/fps,rate=rate,ticks=[lo,hi],hold=hold))
 for j in range(int(round((hi-lo)*fps/(20*rate)))+1):
  frames.append((i,lo+j*rate*20/fps))
 frames.extend([frames[-1]]*int(round(hold*fps)))
def room():
 for _ in range(154):
  if psutil.virtual_memory().available>=1120*2**20:return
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
    if idx%15==0 and psutil.virtual_memory().available<800*2**20:room()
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
