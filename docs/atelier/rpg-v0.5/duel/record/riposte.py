"""Offline render of the local study only. Run in a copy of this folder."""
from lab import *
import imageio_ffmpeg as ff,psutil,subprocess,math
fps=60
exe=ff.get_ffmpeg_exe()
dst=e/'preview.mp4'
args=[exe,'-hide_banner','-loglevel','error','-y','-threads','1','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-x264-params','rc-lookahead=8:bframes=2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-an',str(dst)]
raw=r"""([scene,t])=>{
 cancelAnimationFrame(frame);
 const shots=[["顺势直刺",0,34,1,0.08,"front",0,0,"轻斜斩　·　卸腕，顺着开口送剑"],["左绕回切",0,35,1,0.08,"left",0,0,"轻斜斩　·　向左绕步，转髋横切"],["右绕反撩",0,35,1,0.08,"right",0,1,"重纵劈　·　沉肩，绕过剑锋，挑肋"],["重劈接刺",6.9,24.9,0.3333333333333333,0.09,"front",1,1,"接住来刀　/　手腕下沉　/　反击"],["第一人称",0,35,1,0.11,"front",2,1,"稳住地平线，反击交给手腕"],["绕侧路线",6,34,0.5,0.085,"left",4,1,"先卸力，再侧移，出刃后不改方向"],["越肩跟拍",6,34,0.5,0.08,"right",3,1,"接触时不抖动，镜头跟随脚步"],["左侧有墙",0,34,1,0.06,"wall",4,0,"绕行路线被截断，改为正面出剑"],["对手闪开",0,35,1,0.05,"miss",4,1,"原路出剑，挥空只有破风"],["不追击",0,35,1,0.11,"rest",0,1,"不按攻击键，回到守势"]];
 if(!window.platel){window.platel=document.createElement('canvas');platel.width=1280;platel.height=812}
 const c=platel.getContext('2d'),v=document.getElementById('arena');
 c.fillStyle='#08131e';c.fillRect(0,0,1280,812);
 const color='#f6c98a',white='#edf2f7',aqua='#91dfd2',grey='#aec4d2',rule='#2a4353';
 function text(s,x,y,size,col,bold=false,side='left'){
   c.fillStyle=col;c.textAlign=side;c.font=(bold?'600 ':'400 ')+size+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillText(s,x,y)
 }
 const [label,lo,hi,rate,hold,tag,cam,hvy,hint]=shots[scene];
 const q=fixedOrder(tag,!!hvy),rail=clamp((t-lo)/(hi-lo)),a=t-11;
 renderAt(t,q,cam,true,true);
 c.drawImage(v,0,52,1280,720);
 text('卸锋',19,35,25,color,true);text('／  '+label,92,35,23,white,true);
 text(hint,375,34,19,grey);
 text(rate===1?'正常速度':rate===.5?'半速':'1 / 3  速',1254,35,20,aqua,true,'right');
 c.fillStyle=rule;c.fillRect(0,772,1280,3);c.fillStyle=aqua;c.fillRect(0,772,1280*rail,3);
 const names=q.valid?['振刀',q.connects?'命中':'挥空']:['振刀'];
 let i=0;for(let h of q.valid?[11,11+q.contact]:[11]){
    const px=1280*(h-lo)/(hi-lo);
    c.fillStyle=color;c.fillRect(px-2.1,768,4.2,11);
    text(names[i++],px,801,17,t>=h?color:grey,false,'center')
 }
 text((scene+1)+' / '+shots.length+'    ·    七杀剑',21,801,16,grey);
 text('离线动作试样     /     手动反击演示',1256,801,16,grey,false,'right');
 return platel.toDataURL('image/jpeg',.966).split(',')[1]
}"""
shots=[["顺势直刺",0,34,1,0.08],["左绕回切",0,35,1,0.08],["右绕反撩",0,35,1,0.08],["重劈接刺",6.9,24.9,0.3333333333333333,0.09],["第一人称",0,35,1,0.11],["绕侧路线",6,34,0.5,0.085],["越肩跟拍",6,34,0.5,0.08],["左侧有墙",0,34,1,0.06],["对手闪开",0,35,1,0.05],["不追击",0,35,1,0.11]]
scenes=[];frames=[];errors=[]
for i,(name,lo,hi,rate,hold) in enumerate(shots):
 scenes.append(dict(name=name,start=len(frames)/fps,rate=rate,ticks=[lo,hi],hold=hold))
 for j in range(int(round((hi-lo)*fps/(20*rate)))+1):
  frames.append((i,lo+j*rate*20/fps))
 frames.extend([frames[-1]]*int(round(hold*fps)))
def room():
 for _ in range(65):
  if psutil.virtual_memory().available>=1050*2**20:return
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
    if idx%20==0 and psutil.virtual_memory().available<725*2**20:room()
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
