from lab import *
import psutil,subprocess,imageio_ffmpeg as ff,math
from pathlib import Path
fn=e/'R251.mp4'
exe=ff.get_ffmpeg_exe()
def guard(m):
 if psutil.virtual_memory().available//1048576<m:raise RuntimeError('memory guard')

shots=[
 ('柔光过弯',1,0,1,86,1,5),
 ('环纹内卷',2,0,5,27,2,3),
 ('短光重展',2,3,27,56,2,7),
 ('低悬旋纹',4,2,30,62,2,4),
 ('出洞复原',4,3,59,117,1,7)
]
raw=r"""([idx,name,opts,cam,t,rate])=>{
 if(window.lastShot!==idx){window.lastShot=idx;window.activeQ=study(opts)} const q=window.activeQ;
 const x=drawView(q,t,cam,false,0,true);
 if(x.gl)throw Error('GL '+x.gl);
 if(!window.video214){window.video214=document.createElement('canvas');video214.width=1600;video214.height=588}
 const ctx=video214.getContext('2d');
 ctx.fillStyle='#091522';ctx.fillRect(0,0,1600,588);
 function txt(s,x,y,sz,col,bold=false,right=false){
  ctx.textAlign=right?'right':'left';ctx.fillStyle=col;ctx.font=(bold?'600 ':'400 ')+sz+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';ctx.fillText(s,x,y)
 }
 const white='#eaf3f5',ice='#92ddd4',gold='#f9c887',grey='#9cb8ce';
 const [x0,y0,sw,sh]=(idx===2?[0,255,688,387]:idx===3?[378,144,896,504]:idx===4?[234,239,752,423]:idx===5?[335,104,928,522]:[0,0,1280,720]);
 const drawPanel=(where)=>ctx.drawImage($('arena'),x0,y0,sw,sh,where,65,792,445.5);
 drawPanel(4);const newer=drawView(q,t,cam,false,0,false);if(newer.gl)throw Error('GL');
 drawPanel(804);
 txt('引光成丝',20,39,24,white,true);txt('0'+idx+'   /   '+name,182,39,21,ice,true);
 txt('上一版',770,40,22,grey,true,true);txt('新版',824,40,22,ice,true,false);
 txt('离线对照    ·    无声      /      '+(rate===1?'原速':'半速'),1574,38,18,grey,false,true);
 txt(newer.stage,27,560,24,gold,true);
 txt(['','沿走过的路线转弯。柔光只铺在地面，边缘慢慢散开。','同一枚环的八道纹路向内收束，原地化成短光。','保留旋向和角度，从身后的光印舒展开。','低悬时只提亮局部环纹，保留中间的空隙。','先让外沿走出狭窄处，再平滑恢复大小和高度。'][idx],209,560,21,white);
 txt(idx<4?'直线 12 格     /     绕行 '+q.route.total+' 格':'通道宽度  1 格     /     侧面剖视',1571,559,18,grey,false,true);
 ctx.fillStyle='#284054';ctx.fillRect(0,512,1600,3);
 ctx.fillStyle='#7bcfca';ctx.fillRect(0,512,1600*t/q.end,3);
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
