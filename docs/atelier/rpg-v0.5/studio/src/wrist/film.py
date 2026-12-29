from lab import *
import psutil,subprocess,imageio_ffmpeg as ff,math
from pathlib import Path
fn=e/'Wrist.mp4'
exe=ff.get_ffmpeg_exe()
def guard(m):
 if psutil.virtual_memory().available//1048576<m:raise RuntimeError('memory guard')

shots=[
 ('整环收上左腕',5,0,0,41,1,5),
 ('贴腕转动 · 侧面近景',5,1,33,77,1.5,6),
 ('第一人称 · 抬手与平刺',5,2,26,105,1,6),
 ('第三人称 · 平刺与回收',5,0,70,137,1,8)
]
raw=r"""([idx,name,opts,cam,t,rate])=>{
 const x=drawView(t,cam,opts);
 if(x.gl)throw Error('GL '+x.gl);
 if(!window.video214){window.video214=document.createElement('canvas');video214.width=1280;video214.height=848}
 const ctx=video214.getContext('2d');
 ctx.fillStyle='#091522';ctx.fillRect(0,0,1280,848);
 function txt(s,x,y,sz,col,bold=false,right=false){
  ctx.textAlign=right?'right':'left';ctx.fillStyle=col;ctx.font=(bold?'600 ':'400 ')+sz+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';ctx.fillText(s,x,y)
 }
 const white='#eaf3f5',ice='#92ddd4',gold='#f9c887',grey='#9cb8ce';
 ctx.drawImage($('arena'),0,55,1280,720);
 txt('绕腕',25,37,22,white,true);
 txt(String(idx).padStart(2,'0')+'   /   '+name,129,36,21,ice,true);
 txt('离线动作试样    ·    无声      /      '+(rate===1?'原速':'2 / 3 速'),1252,35,18,grey,false,true);
 if(cam===2){
   ctx.strokeStyle='rgba(254,250,222,.92)';ctx.lineWidth=1.47;
   ctx.beginPath();ctx.arc(640,415,4.6,0,2*Math.PI);ctx.stroke();
 }
 const [title,line]=step(t);
 txt(title,28,823,24,gold,true);
 txt(line,223,823,19,white);
 txt('十万年红环    /    试戴造型',1251,823,18,grey,false,true);
 ctx.fillStyle='#284054';ctx.fillRect(0,775,1280,4);
 ctx.fillStyle='#7bcfca';ctx.fillRect(0,775,1280*t/137,4);
 return video214.toDataURL('image/jpeg',.975).split(',')[1]
}"""
args=[exe,'-hide_banner','-loglevel','error','-y','-f','image2pipe','-vcodec','mjpeg','-framerate','40','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(fn)]
scenes=[];ct=0;errors=[];jobs=[]
# Cache by both renderer and shot list so an interrupted encode resumes safely.
fingerprint=hashlib.sha256((e/'index.html').read_bytes()+Path(__file__).read_bytes()).hexdigest()[:14]
cache=e/('cache-'+fingerprint)
cache.mkdir(exist_ok=True)
marks=[]
for idx,(name,o,c,lo,hi,r,hold) in enumerate(shots,1):
 scenes.append({'name':name,'sec':ct/40,'rate':1/r,'from':lo,'to':hi,'hold_frames':hold})
 for j in range(round((hi-lo)*2*r)+1):
  t=lo+j*.5/r
  f=cache/f'{ct:05d}.jpg'
  jobs.append((f,[idx,name,o,c,t,r]))
  marks.append(f);ct+=1
 for j in range(hold):marks.append(f);ct+=1
def ready(f):
 if not f.is_file()or f.stat().st_size<4000:return False
 with f.open('rb') as handle:
  handle.seek(-2,2)
  return handle.read()==bytes([255,217])
def free():return psutil.virtual_memory().available//1048576
def hasRoom(m):
 for j in range(42):
  if free()>=m:return True
  if j%10==0:print("Waiting for memory",free(),"MiB",flush=True)
  time.sleep(1.4)
 return False
missing=[(p,x)for p,x in jobs if not ready(p)]
print(len(missing),'frames remaining',free(),'MiB',flush=True)
if missing:
 with sync_playwright() as driver:
  b=None
  try:
   for j,(f,job)in enumerate(missing):
    if b is not None and j%8==0 and free()<830:
     b.close();b=None
    if b is None:
     if not hasRoom(1390):raise RuntimeError('Low memory. Cached frames saved. Rerun when free.')
     b,p=launch(driver);p.on('pageerror',lambda x:errors.append(str(x)))
    if j%60==0:print('Rendered',j,'of',len(missing),'available',free(),'MiB',flush=True)
    img=base64.b64decode(p.evaluate(raw,job))
    assert len(img)>4000 and img[-2:]==bytes([255,217])
    tmp=f.with_suffix('.tmp');tmp.write_bytes(img);tmp.replace(f)
  finally:
   if b is not None:b.close()
assert not errors,errors
print('Encoding',len(marks),'frames',flush=True)
if not hasRoom(950):raise RuntimeError('Cached frames saved. Waiting on encoder memory.')
args[args.index('-vcodec'):args.index('-vcodec')]=['-threads','1']
args[args.index('-preset')+2:args.index('-preset')+2]=['-x264-params','rc-lookahead=8:bframes=2']
with subprocess.Popen(args,stdin=subprocess.PIPE) as cp:
 for f in marks:cp.stdin.write(f.read_bytes())
 cp.stdin.close();assert cp.wait()==0
subprocess.run([exe,'-v','error','-xerror','-threads','2','-i',str(fn),'-f','null','-'],check=True)
n,secs=ff.count_frames_and_secs(str(fn))
assert n==ct and abs(secs-ct/40)<.05,(n,ct,secs)
meta=dict(samples=n,duration=ct/40,fps=40,size=fn.stat().st_size,scenes=scenes,preview=hashlib.sha256((e/'index.html').read_bytes()).hexdigest(),sha=hashlib.sha256(fn.read_bytes()).hexdigest())
(e/'movie.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
print(meta,flush=True)
