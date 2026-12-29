"""Offline render of the local study only. Run in a copy of this folder."""
from lab import *
import imageio_ffmpeg as ff,psutil,subprocess,math
fps=40
exe=ff.get_ffmpeg_exe()
dst=e/'preview.mp4'
args=[exe,'-hide_banner','-loglevel','error','-y','-threads','1','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-x264-params','rc-lookahead=8:bframes=2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-an',str(dst)]
raw=r"""([scene,t])=>{
 cancelAnimationFrame(frame);
 if(!window.platel){window.platel=document.createElement('canvas');platel.width=1440;platel.height=956;}
 const c=platel.getContext('2d');
 c.fillStyle='#081520';c.fillRect(0,0,1440,956);
 const color='#f6c98a',white='#edf2f7',aqua='#91dfd2',grey='#aec4d2',rule='#2a4353';
 function text(s,x,y,size,col,bold=false,side='left'){
   c.fillStyle=col;c.textAlign=side;c.font=(bold?'600 ':'400 ')+size+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillText(s,x,y)
 }
 
 const solo=scene===0, w=1440,h=810;
 const rail=solo?t/168:(t-48)/42;
 const width=720;
 if(solo){
   renderAt(t,2,0,0,5,false,w);
   c.drawImage(arena,0,70,w,h);
 }else{
   for(const i of [0,1]){
     renderAt(t,i*2,0,0,5,false,w);
     c.drawImage(arena,360,0,width,h,width*i,70,width,h)
   }
   c.fillStyle=rule;c.fillRect(719,70,2,810)
 }
 text('归流   /   星芒归腕',26,46,27,color,true);
 text(solo?'正式吸收    ·    正常速度':'归腕对照    ·    0.5 倍慢放',303,45,20,white);
 text('斗罗之旅   /   离线光影试样',1414,45,19,grey,false,'right');
 if(solo){
    const desc=['背环分光','四周入体','星芒归腕','双环凝镯','离腕展开','第八环落位'][stage(t)];
    const details=['背环解开，细光沿环纹游走','亮点在前，光尾留在外侧','第二股光束加速收向手腕','镯身显色，小环仍在绕腕转动','从手腕升至头顶，再向外展开','第八环与原有七环一同停在脚边'][stage(t)];
    text(desc,28,930,24,aqua,true);
    text(details,221,929,20,white);
    text((t/20).toFixed(2)+'   /   8.40 秒',1412,929,19,grey,false,'right');
 }else{
    text('原细束',28,930,23,white,true);
    text('加强    /    向心光束与细小拖尾',746,930,23,aqua,true);
    text((t/20).toFixed(2)+' 秒',1412,929,19,grey,false,'right');
 }
 c.fillStyle=rule;
 c.fillRect(0,880,1440,4);c.fillStyle=aqua;c.fillRect(0,880,1440*rail,4);
 return platel.toDataURL('image/jpeg',.973).split(',')[1]
}"""
shots=[("正式吸收",0,168,1,.75),("原细束与加强对照",48,90,.5,.5)]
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
