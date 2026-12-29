from lab import *
import psutil,imageio_ffmpeg as ff,subprocess,math
exe=ff.get_ffmpeg_exe()
assert psutil.virtual_memory().available>1000*1048576
fn=e/'照阶.mp4'
checks=json.loads((e/'checks.json').read_text('utf8'))
assert checks['html']==hashlib.sha256((e/'index.html').read_bytes()).hexdigest()
fps=40
picks=[('blade',6.65),('maul',2.36),('thunder',2.65)]
source="""([v,sec,idx])=>{
 const t=Math.min(beats.tail,playClock(sec));paint(t,v,true,0);
 const clip=window.film||(window.film=Object.assign(document.createElement('canvas'),{width:1280,height:812}));
 const c=clip.getContext('2d');c.fillStyle='#100f17';c.fillRect(0,0,1280,812);
 c.drawImage($('arena'),0,46,1280,720);
 const label=(s,x,y,n,color,anchor='left')=>{c.font='500 '+n+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';c.fillStyle=color;c.textAlign=anchor;c.fillText(s,x,y)};
 label('照 阶     /     '+['壹    剑斩 · 完整败退','贰    重锤 · 护体特写','叁    雷爆 · 护体特写'][idx],28,31,20,'#ffdbb5');
 label('离线 CG 分镜     ·     训练偶占位     /     无声',1251,31,17,'#cbbaca','right');
 const info=takeInfo,ph=outcome(t,v,true);
 label(ph[0]+'　 '+ph[1],28,799,19,'#e8d7c5');
 label(info.lens.shot,1251,799,17,'#dfb8a3','right');
 if(t>=beats.talk){
   const grad=c.createLinearGradient(0,614,0,766);grad.addColorStop(0,'rgba(5,6,12,0)');grad.addColorStop(1,'rgba(5,6,12,0.83)');
   c.fillStyle=grad;c.fillRect(0,614,1280,152);
   label('对白占位',640,686,15,'#ecbc84','center');label('这一招，我记下了。',640,726,25,'#ffffff','center')
 }
 return clip.toDataURL('image/jpeg',.978).split(',')[1]
}"""
args=[exe,'-loglevel','error','-y','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-threads','2','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','faststart',str(fn)]
count=0;shots=[];errors=[]
with sync_playwright() as driver:
 b,p=launch(driver);p.on('pageerror',lambda x:errors.append(str(x)))
 try:
  with subprocess.Popen(args,stdin=subprocess.PIPE) as cp:
   for idx,(v,dt)in enumerate(picks):
    print(v,count/fps,flush=True)
    shots.append([v,count/fps])
    for j in range(round(fps*dt)):
     if count%60==0:assert psutil.virtual_memory().available>725*1048576
     out=base64.b64decode(p.evaluate(source,[v,j/fps,idx]))
     cp.stdin.write(out);count+=1
     if j in (27,36,49,59,94,123,150,202,261):(e/(v+'-film'+str(j)+'.jpg')).write_bytes(out)
   cp.stdin.close();assert cp.wait()==0
 finally:b.close()
assert not errors
subprocess.run([exe,'-v','error','-xerror','-threads','2','-i',str(fn),'-f','null','-'],check=True)
n,secs=ff.count_frames_and_secs(str(fn));assert n==count and abs(secs-n/fps)<.04
result={'frames':n,'duration':n/fps,'fps':fps,'scenes':shots,'filmSha':hashlib.sha256(fn.read_bytes()).hexdigest(),'html':checks['html']}
(e/'movie.json').write_text(json.dumps(result,indent=2),'utf8')
print(result)