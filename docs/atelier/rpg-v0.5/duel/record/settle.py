"""Offline render of the local study only. Run in a copy of this folder."""
from lab import *
import imageio_ffmpeg as ff,psutil,subprocess,math
fps=60
exe=ff.get_ffmpeg_exe()
dst=e/'silent.mp4'
args=[exe,'-hide_banner','-loglevel','error','-y','-threads','1','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-x264-params','rc-lookahead=8:bframes=2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-an',str(dst)]
raw=r"""([scene,t])=>{
 cancelAnimationFrame(frame);
 const shots=[["正面回刺", 0, 35, 1, 0.1, "front", 0, 1, "先振开来刀，再点按反击　 /　 正常速度", "normal", "full"], ["同帧对照", 16, 30, 0.25, 0.19, "front", 6, 1, "左侧原动作　 /　 右侧新动作　 ·　 留意肩膀与脚跟", "normal", "full"], ["轻敌受力", 17, 29.75, 0.125, 0.15, "front", 6, 1, "收胸后滑，肩随剑尖稍向前，再稳住重心", "normal", "full"], ["剑尖离身", 17, 27, 0.25, 0.11, "front", 5, 1, "胸口的血点与拔剑短弧共用一次命中", "normal", "full"], ["第一人称", 0, 35, 1, 0.09, "front", 2, 0, "轻斩后回刺　 /　 镜头保持平稳", "normal", "full"], ["对手闪开", 0, 35, 1, 0.15, "miss", 4, 1, "未接触　 /　 无后滑，无血迹，无切入声", "normal", "full"]];
 if(!window.platel){window.platel=document.createElement('canvas');platel.width=1280;platel.height=812}
 const c=platel.getContext('2d'),v=document.getElementById('arena');
 c.fillStyle='#08131e';c.fillRect(0,0,1280,812);
 const color='#f6c98a',white='#edf2f7',aqua='#91dfd2',grey='#aec4d2',rule='#2a4353';
 function text(s,x,y,size,col,bold=false,side='left'){
   c.fillStyle=col;c.textAlign=side;c.font=(bold?'600 ':'400 ')+size+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillText(s,x,y)
 }
 const [label,lo,hi,rate,hold,tag,cam,hvy,hint,grade,blood]=shots[scene];
 const q=fixedOrder(tag,!!hvy),rail=clamp((t-lo)/(hi-lo)),a=t-11;
 renderAt(t,q,cam,true,blood,grade);
 if(scene===1){
   c.drawImage(v,502,0,640,720,640,52,640,720);
   renderAt(t,fixedOrder('front',true,undefined,'old'),cam,true,blood,grade);
   c.drawImage(v,502,0,640,720,0,52,640,720);
   c.fillStyle=rule;c.fillRect(638,52,4,720);
   for(let i=0;i<2;i++){
    c.fillStyle='#06121eef';c.fillRect(18+i*640,68,136,37);
    text(i?'新动作':'原动作',86+i*640,94,20,i?aqua:white,true,'center');
   }
 }else c.drawImage(v,0,52,1280,720);
 text('承势',19,35,24,color,true);text('／  '+label,116,35,23,white,true);
 text(hint,375,34,19,grey);
 text(rate===1?'正常速度':rate===.125?'1 / 8  速':'1 / 4  速',1254,35,20,aqua,true,'right');
 c.fillStyle=rule;c.fillRect(0,772,1280,3);c.fillStyle=aqua;c.fillRect(0,772,1280*rail,3);

 const markers=[[11,'接刀',color],[11+q.open,'弹开',aqua]];
 if(q.valid)markers.push([11+q.contact,q.connects?'刺入':'挥空',color]);
 if(q.extraction&&scene!==1)markers.push([11+q.contact+q.extraction.release,'拔剑',aqua]);
 if(scene===1||scene===2)markers.push([11+q.contact+3.66,'回肩',aqua],[11+q.contact+8.9,'站稳',white]);
 for(const [h,word,tint] of markers){
    const px=1280*(h-lo)/(hi-lo);
    if(px<160||px>1001)continue;
    c.fillStyle=tint;c.fillRect(px-2,768,4,11);
    text(word,px,801,17,t>=h?tint:grey,false,'center')
 }
 if(a>=-.07){
   let msg=tag==='early'?a<q.open?'按键过早':'无缓存　/　未追击':tag==='rest'?'无攻击输入':a<q.open?'接刀　·　等待':a<q.down?'刀刃弹开':a<q.down+3.18?'点按反击':a<q.contact?'出剑':a<q.contact+3.77?q.connects?'切入':'挥空':'';
   if(q.extraction&&a>=q.contact){
     let u=a-q.contact-q.extraction.release;
     msg=u<0?'刺入　·　仅此一次命中':u<1.26?'拔剑　·　拉丝':u<4.05?'甩落':'';
     if(scene===1||scene===2){
        const x=a-q.contact;
        msg=x<1.45?'收胸':x<2.57?'脚跟后滑':x<5.32?'肩膀随剑前带':x<8.9?'重心回正':'站稳'
     }
   }
   if(msg){
     const col=tag==='early'?'#ffb09e':a<q.open?color:aqua;
     c.font='600 20px "Microsoft YaHei UI", "Microsoft YaHei",sans-serif';
     const w=c.measureText(msg).width+37;
     c.fillStyle='#06121ee6';c.fillRect(640-w/2,scene===2?80:698,w,42);
     c.fillStyle=col;c.fillRect(640-w/2,scene===2?80:698,3,42);
     text(msg,640,scene===2?109:727,20,col,true,'center')
   }
 }
 text((scene+1)+' / '+shots.length+'    ·    七杀剑',21,801,16,grey);
 text('离线试样     /     模拟按键',1256,801,16,grey,false,'right');
 return platel.toDataURL('image/jpeg',.966).split(',')[1]
}"""
shots=[["正面回刺", 0, 35, 1, 0.1], ["同帧对照", 16, 30, 0.25, 0.19], ["轻敌受力", 17, 29.75, 0.125, 0.15], ["剑尖离身", 17, 27, 0.25, 0.11], ["第一人称", 0, 35, 1, 0.09], ["对手闪开", 0, 35, 1, 0.15]]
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
