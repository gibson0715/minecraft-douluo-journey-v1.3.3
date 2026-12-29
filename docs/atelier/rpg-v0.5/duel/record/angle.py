"""Offline render of the local study only. Run in a copy of this folder."""
from lab import *
import imageio_ffmpeg as ff,psutil,subprocess,math
fps=60
exe=ff.get_ffmpeg_exe()
dst=e/'silent.mp4'
args=[exe,'-hide_banner','-loglevel','error','-y','-threads','1','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-x264-params','rc-lookahead=8:bframes=2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-an',str(dst)]
raw=r"""([scene,t])=>{
 cancelAnimationFrame(frame);
 const shots=[["绕到侧面", 0, 43, 1, 0.12, "left", 7, 1, "碰甲后左闪，途中点按一次，落地从肋下接返撩"], ["原地再刺", 0, 38, 1, 0.12, "stay", 0, 1, "没有侧闪，重新平刺。正面硬甲会再次弹开剑尖"], ["剑尖折回", 15.5, 22, 0.25, 0.12, "bare", 1, 1, "先碰到硬甲，手腕才卸力。剑尖不穿过甲面"], ["同一组按键", 16, 39, 0.25, 0.21, "left", 4, 1, "俯视同步慢放　/　声音跟随左画面"], ["要看落点", 16, 39, 0.5, 0.12, "wall", 0, 1, "有墙退回正面，预按变成平刺，没有第二次闪避"], ["第一人称", 0, 44, 1, 0.15, "right", 2, 0, "右闪落地后再按，也能返撩。视角不跟着弹刀震动"], ["留手", 16, 38, 0.5, 0.11, "hold", 3, 1, "侧闪后不再按，站稳收剑。侧闪本身不造成伤害"], ["对手让开", 15, 43, 0.5, 0.16, "evade", 6, 1, "返撩照常出手，没碰到对手就只有破风声"], ["架剑", 16, 29, 0.5, 0.11, "defend", 0, 1, "弹刀后立刻防御，不必等收势结束"]];
 if(!window.platel){window.platel=document.createElement('canvas');platel.width=1280;platel.height=812}
 const c=platel.getContext('2d'),v=document.getElementById('arena');
 c.fillStyle='#08131e';c.fillRect(0,0,1280,812);
 const color='#f6c98a',white='#edf2f7',aqua='#91dfd2',grey='#aec4d2',rule='#2a4353';
 function text(s,x,y,size,col,bold=false,side='left'){
   c.fillStyle=col;c.textAlign=side;c.font=(bold?'600 ':'400 ')+size+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillText(s,x,y)
 }
 const [label,lo,hi,rate,hold,tag,cam,hvy,hint]=shots[scene];
 if(!window.replays)window.replays=shots.map(r=>angleDemo(r[5],!!r[7]));
 const q=replays[scene],rail=clamp((t-lo)/(hi-lo)),split=scene===3;
 const buddy=replays[4];
 if(split){
   for(let n of [0,1]){
     const h=n?buddy:q;
     renderAt(t,h,cam,true);
     const x=n?273:164;
     c.drawImage(v,x,0,769,720,642*n,105,638,597);
   }
   c.fillStyle=rule;c.fillRect(639,51,2,715);
   function result(h,i,label){
     const a=h.acts[0],left=i*642;
     text(label,left+23,86,21,i?color:aqua,true);
     const detail=t<h.first?'回刺出剑':t<h.move.start?'剑尖弹开':t<a.tap?'侧闪':t<h.move.end?'已预按，等落脚':i?'留在正面':'站到侧面';
     text(detail,left+613,86,18,white,false,'right');
     const seen=t>=a.start;
     const verdict=seen?(i?'一　平刺':'二　返撩'):t>=a.tap?'J　已记住一次普攻':'等待输入';
     text(verdict,left+23,748,22,seen?(i?color:aqua):grey,true);
     text(t>=a.hit.at?(i?'极硬甲 · 10%':'普通鲸甲 · 40%'):'',left+613,748,18,white,true,'right')
   }
   result(q,0,'空地');result(buddy,1,'左侧有墙');
 }else{
   renderAt(t,q,cam,true);
   c.drawImage(v,0,52,1280,720);
   const g=c.createLinearGradient(0,52,0,146);g.addColorStop(0,'#03131bd9');g.addColorStop(1,'#03131b00');c.fillStyle=g;c.fillRect(0,52,1280,96);
   text(stateText(q,t),25,93,22,color,true);
   const hit=hitsAt(q).filter(u=>u.at<=t).at(-1);
   const result=hit&&t-hit.at<4.5?(hit.name+'　'+(hit.hit?hit.percent+'%':'挥空')):'';
   text(result,1255,92,20,white,true,'right');
 }
 text('折锋',20,35,25,color,true);text('／  '+label,113,35,23,white,true);
 text(hint,356,34,19,grey);text(rate===1?'正常速度':rate===.25?'四分之一速':'半速',1253,35,20,aqua,true,'right');
 c.fillStyle=rule;c.fillRect(0,772,1280,3);c.fillStyle=aqua;c.fillRect(0,772,1280*rail,3);
 text((scene+1)+' / '+shots.length+'    ·    七杀剑',21,801,16,grey);
 const inputs=tapMoments(q),gap=174,left=640-gap*(inputs.length-1)/2;
 const actLabels={A:'左闪',D:'右闪',F:'防御'};
 inputs.forEach(([key,stamp],i)=>{
    const x=left+gap*i;
    const action=i===0?'回刺':key==='J'?(q.move&&stamp<q.move.end?'预按':'普攻'):actLabels[key];
    const col=t<stamp?'#617681':t<stamp+1.935?color:aqua;
    text(key+'   '+action,x,801,17,col,true,'center');
    if(i<inputs.length-1)text('→',x+.5*gap,801,16,'#587990',false,'center');
    if(stamp>=lo&&stamp<=hi){c.fillStyle=t>=stamp?white:grey;c.fillRect(1280*(stamp-lo)/(hi-lo)-1.5,768,3,10)}
 });
 text('离线试样     /     模拟按键',1256,801,16,grey,false,'right');
 return platel.toDataURL('image/jpeg',.966).split(',')[1]
}"""
shots=[["绕到侧面", 0, 43, 1, 0.12], ["原地再刺", 0, 38, 1, 0.12], ["剑尖折回", 15.5, 22, 0.25, 0.12], ["同一组按键", 16, 39, 0.25, 0.21], ["要看落点", 16, 39, 0.5, 0.12], ["第一人称", 0, 44, 1, 0.15], ["留手", 16, 38, 0.5, 0.11], ["对手让开", 15, 43, 0.5, 0.16], ["架剑", 16, 29, 0.5, 0.11]]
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
