"""Offline render of the local study only. Run in a copy of this folder."""
from lab import *
import imageio_ffmpeg as ff,psutil,subprocess,math
fps=60
exe=ff.get_ffmpeg_exe()
dst=e/'silent.mp4'
args=[exe,'-hide_banner','-loglevel','error','-y','-threads','1','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-x264-params','rc-lookahead=8:bframes=2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-an',str(dst)]
raw=r"""([scene,t])=>{
 cancelAnimationFrame(frame);
 const shots=[["出剑时预按", 30, 67, 0.5, 0.15, "crack", 7, 1, "补返撩刚出刃就点一次 J。剑锋触及裂痕，预按才变成截月"], ["完整侧甲", 41, 65, 0.5, 0.15, "coat", 7, 1, "同一次预按。这次只碰到普通鲸甲，下一剑从平刺重起"], ["同一预按", 42, 61, 0.25, 0.2, "crack", 7, 1, "看左右剑锋落点和后续剑路    ／    声音跟随左画面"], ["第三次弹开", 40, 59, 0.5, 0.16, "again", 7, 1, "对手转身，极硬甲震开补返撩，预按清空"], ["挥空收剑", 40, 60, 0.5, 0.18, "miss", 7, 1, "对手撤出剑路。扫完整段都没碰到，收剑，不自动平刺"], ["重新点按", 42, 69, 0.5, 0.16, "fresh", 7, 1, "挥空后再按一次才会平刺。距离过远，新一剑照样会落空"]];
 if(!window.platel){window.platel=document.createElement('canvas');platel.width=1280;platel.height=812}
 const c=platel.getContext('2d'),v=document.getElementById('arena');
 c.fillStyle='#08131e';c.fillRect(0,0,1280,812);
 const color='#f6c98a',white='#edf2f7',aqua='#91dfd2',grey='#aec4d2',rule='#2a4353';
 function text(s,x,y,size,col,bold=false,side='left'){
   c.fillStyle=col;c.textAlign=side;c.font=(bold?'600 ':'400 ')+size+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillText(s,x,y)
 }
 const [label,lo,hi,rate,hold,tag,cam,hvy,hint]=shots[scene];
 if(!window.replays)window.replays=shots.map(r=>retryDemo(r[5],!!r[7]));
 const q=replays[scene],rail=clamp((t-lo)/(hi-lo)),split=scene===2;
 const buddy=replays[1];
 if(split){
   for(let n of [0,1]){
     const h=n?buddy:q;
     renderAt(t,h,cam,true);
     const x=222;
     c.drawImage(v,x,0,769,720,642*n,105,638,597);
   }
   c.fillStyle=rule;c.fillRect(639,51,2,715);
   function result(h,i,label){
     const b=h.acts[1],a=h.acts[2],left=i*642;
     text(label,left+23,86,21,i?color:aqua,true);
     const detail=t<h.extra.start?'第二次弹开':t<h.extra.end?'向右侧闪':t<b.hit.at?(t>=h.queuedAt?'已预按 · 待判':'补返撩'):b.hit.crack?'主刃命中裂痕':'主刃命中侧甲';
     text(detail,left+613,86,18,white,false,'right');
     text(t<b.hit.at?'等待剑锋接触':b.hit.crack?'返撩　130%':'返撩　40%',left+23,748,22,i?color:aqua,true);
     text(t<h.queuedAt?'':t<b.hit.at?'已记住  J':t<a.start?'接'+a.label:a.label+'　'+(t<a.hit.at?'出剑':hitsAt(h)[3].percent+'%'),left+613,748,20,white,true,'right');
   }
   result(q,0,'右侧外露裂痕');result(buddy,1,'右侧完整鲸甲');
 }else{
   renderAt(t,q,cam,true);
   c.drawImage(v,0,52,1280,720);
   const g=c.createLinearGradient(0,52,0,146);g.addColorStop(0,'#03131bd9');g.addColorStop(1,'#03131b00');c.fillStyle=g;c.fillRect(0,52,1280,96);
   text(stateText(q,t),25,93,22,color,true);
   const hit=hitsAt(q).filter(u=>u.at<=t).at(-1);
   const result=hit&&t-hit.at<4.5?(hit.name+'　'+(hit.hit?hit.percent+'%':'挥空')):'';
   text(result,1255,92,20,white,true,'right');
 }
 text('追隙',20,35,25,color,true);text('／  '+label,113,35,23,white,true);
 text(hint,339,34,18,grey);text(rate===1?'正常速度':rate===.25?'四分之一速':'半速',1253,35,20,aqua,true,'right');
 c.fillStyle=rule;c.fillRect(0,772,1280,3);c.fillStyle=aqua;c.fillRect(0,772,1280*rail,3);
 text((scene+1)+' / '+shots.length+'    ·    七杀剑',21,801,16,grey);
 const inputs=tapMoments(q),gap=117,left=640-gap*(inputs.length-1)/2;
 const actLabels={A:'左闪',D:'右闪',F:'防御'};
 inputs.forEach(([key,stamp],i)=>{
    const x=left+gap*i;
    const action=i===0?'回刺':key==='J'?(i===2?'返撩':i===4?'补返撩':i===5?'预按':'重按'):actLabels[key];
    const col=t<stamp?'#617681':t<stamp+1.935?color:aqua;
    text(key+'   '+action,x,801,17,col,true,'center');
    if(i<inputs.length-1)text('→',x+.5*gap,801,16,'#587990',false,'center');
    if(stamp>=lo&&stamp<=hi){c.fillStyle=t>=stamp?white:grey;c.fillRect(1280*(stamp-lo)/(hi-lo)-1.5,768,3,10)}
 });
 text('离线试样     /     模拟按键',1256,801,16,grey,false,'right');
 return platel.toDataURL('image/jpeg',.966).split(',')[1]
}"""
shots=[["出剑时预按", 30, 67, 0.5, 0.15], ["完整侧甲", 41, 65, 0.5, 0.15], ["同一预按", 42, 61, 0.25, 0.2], ["第三次弹开", 40, 59, 0.5, 0.16], ["挥空收剑", 40, 60, 0.5, 0.18], ["重新点按", 42, 69, 0.5, 0.16]]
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
