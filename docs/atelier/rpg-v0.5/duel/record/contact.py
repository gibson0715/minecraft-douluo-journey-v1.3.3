"""Offline render of the local study only. Run in a copy of this folder."""
from lab import *
import imageio_ffmpeg as ff,psutil,subprocess,math
fps=60
exe=ff.get_ffmpeg_exe()
dst=e/'preview.mp4'
args=[exe,'-hide_banner','-loglevel','error','-y','-threads','1','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-x264-params','rc-lookahead=8:bframes=2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-an',str(dst)]
raw=r"""([scene,t])=>{
 cancelAnimationFrame(frame);
 const shots=[["振刀",0,51,1,0.045,"parry",0,"蓝方振刀　·　斜斩 / 横切 / 纵劈"],["第一人称",3,49,1,0.045,"parry",2,"站稳手腕，拨开来刃"],["火花同帧",8.4,18.9,0.25,0.055,"parry",1,"旧版                                              新版"],["两种接法",17.7,29.1,0.3333333333333333,0.05,"parry",0,"普通格挡                                        振刀"],["纵劈",31,48,0.3333333333333333,0.025,"parry",1,"刃口相扣、挑开、回势"],["普通格挡",0,50,1,0.065,"catch",0,"屈肘、沉肩、退步"],["血肉",0,35,1,0.064,"flesh",0,"平刺 / 返撩 / 截月　·　55 / 70 / 90 毫秒"],["铁甲",0,35,1,0.064,"iron",0,"刃口回弹，保留金属短响"],["挥空",0,35,1,0.1,"air",0,"只有破风，不停顿"]];
 if(!window.platel){window.platel=document.createElement('canvas');platel.width=1280;platel.height=812}
 const c=platel.getContext('2d'),v=document.getElementById('arena');
 c.fillStyle='#08131e';c.fillRect(0,0,1280,812);
 const color='#f6c98a',white='#edf2f7',aqua='#91dfd2',grey='#aec4d2',rule='#2a4353';
 function text(s,x,y,size,col,bold=false,side='left'){
   c.fillStyle=col;c.textAlign=side;c.font=(bold?'600 ':'400 ')+size+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillText(s,x,y)
 }
 const [label,lo,hi,rate,hold,tag,cam,hint]=shots[scene];
 const rail=clamp((t-lo)/(hi-lo)),at=[0,1,2].map(n=>isGuard(tag)?QT[n]:HT[n]);
 if(scene===2||scene===3){
    for(let i=0;i<2;i++){
     const mat=scene===3&&!i?'catch':'parry';
     renderAt(t,mat,2,cam,i===0&&scene===2?1:2);
     const dx=i*642,sc=scene===3?1.19:1.01,sw=636*sc,sh=scene===3?609:689,off=scene===3?34:4;
     c.drawImage(v,(1280-sw)*.5,off,sw,sh,dx,52+(720-sh/sc)/2,636,sh/sc);
     c.fillStyle='#05101cd6';c.fillRect(dx+16,scene===3?175:89,130,40);
     text((scene===3?(i?'振刀':'普通格挡'):(i?'新版':'旧版')),dx+81,scene===3?203:117,22,i?color:grey,true,'center');
    }
 }else{
   renderAt(t,tag,2,cam,2);
   c.drawImage(v,0,52,1280,720);
 }
 text('接锋',19,35,25,color,true);
 text('／  '+label,92,35,23,white,true);
 if(scene===2||scene===3)text(scene===2?'同一交点，分看压刃和飞溅':'同一来刀，分看谁的重心被推开',380,34,19,grey);
 else text(hint,360,34,19,grey);
 text(rate===1?'正常速度':rate===.25?'1 / 4  速':'1 / 3  速',1254,35,20,aqua,true,'right');
 c.fillStyle=rule;c.fillRect(0,772,1280,3);c.fillStyle=aqua;c.fillRect(0,772,1280*rail,3);
 for(let h of at)if(h>lo&&h<hi){c.fillStyle=color;c.fillRect(1280*(h-lo)/(hi-lo)-1.8,770,3.6,7)}
 text((scene+1)+' / '+shots.length+'    ·    七杀剑双人对练',21,801,16,grey);
 text('离线动作试样     /     素材包本地试听',1256,801,16,grey,false,'right');
 return platel.toDataURL('image/jpeg',.965).split(',')[1]
}"""
shots=[["振刀",0,51,1,0.045],["第一人称",3,49,1,0.045],["火花同帧",8.4,18.9,0.25,0.055],["两种接法",17.7,29.1,0.3333333333333333,0.05],["纵劈",31,48,0.3333333333333333,0.025],["普通格挡",0,50,1,0.065],["血肉",0,35,1,0.064],["铁甲",0,35,1,0.064],["挥空",0,35,1,0.1]]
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
