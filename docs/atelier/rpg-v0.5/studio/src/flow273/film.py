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
  const shotsHere=renderPair(t,0,scene===0?0:2,0,5,false,960,false);
 c.drawImage(arena,0,70,1920,720);
 text('壹   游龙缠身',32,47,27,color,true);text(shotsHere[0].phase,218,46,24,aqua);
 text('贰   星芒归腕',992,47,27,color,true);text(shotsHere[1].phase,1178,46,24,aqua);
 text(scene===0?'原速   /   同步跟拍':'半速   /   固定侧前',1887,45,21,grey,false,'right');
 let subline=t<9?'同一枚十万年红环，比较两种收腕过程。':t<31?'左边由环纹抽出一束流光，右边从十六个位置分开。':
 t<48?'左边沿腰背盘旋上行，右边的光束依次进入衣甲。':
 t<73?'左边绕过肩头，右边从不同部位重新聚向手腕。':
 t<95?'两版都沿着手腕的弧线，一段一段凝成手镯。':'环纹合拢，腕侧两道小环继续悬转。';
 text(subline,33,840,24,white);
 text('归腕    /    离线演出试样    ·    无声',1887,840,21,grey,false,'right');
 const rail=t/112;
 c.fillStyle=rule;c.fillRect(959,70,2,720);
 c.fillRect(0,790,1920,4);c.fillStyle=aqua;c.fillRect(0,790,1920*rail,4);
 return platel.toDataURL('image/jpeg',.973).split(',')[1]
}"""
shots=[('原速跟拍',0,112,1,.45),('半速固定',0,112,.5,.475)]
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
