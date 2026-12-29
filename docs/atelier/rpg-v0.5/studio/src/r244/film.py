from lab import *
import psutil,subprocess,imageio_ffmpeg as ff,math
from pathlib import Path
fn=e/'R244-245.mp4'
exe=ff.get_ffmpeg_exe()
def guard(m):
 if psutil.virtual_memory().available//1048576<m:raise RuntimeError('memory guard')

shots=[
 ('十万年 · 从末击到升起',dict(result='break',field='solo',finish='cut',final='crit'),7,0,148,1,5),
 ('固定俯视 · 从内圈织到外沿',dict(result='break',field='solo',finish='cut',final='crit'),8,45,87,2,1),
 ('余电入地 · 雷爆后结环',dict(result='crit',field='solo',finish='shock',final='normal'),7,22,111,1,0),
 ('重锤 · 先落定再结环',dict(result='normal',stage='front',field='solo',finish='hammer',final='break'),7,18,99,1,1),
 ('固定侧视 · 关闭血迹和碎裂',dict(result='break',field='solo',finish='cut',final='crit',strength='off',split=False),9,18,147,1,3)
]
raw=r"""([idx,name,opts,cam,t,rate])=>{
 if(window.lastShot!==idx){window.lastShot=idx; window.activeQ=scene(opts)} const q=window.activeQ;
 drawView(t,q,cam);
 if(!window.video214){window.video214=document.createElement('canvas');video214.width=1280;video214.height=848}
 const ctx=video214.getContext('2d');
 ctx.fillStyle='#091522';ctx.fillRect(0,0,1280,848);
 function txt(s,x,y,sz,col,bold=false,right=false){
  ctx.textAlign=right?'right':'left';ctx.fillStyle=col;ctx.font=(bold?'600 ':'400 ')+sz+'px "Microsoft YaHei UI","Microsoft YaHei",sans-serif';ctx.fillText(s,x,y)
 }
 const white='#eaf3f5',ice='#92ddd4',gold='#f9c887',grey='#9cb8ce';
 ctx.drawImage($('arena'),0,55,1280,720);
 txt('灰尽 · 环生',25,37,22,white,true);
 txt(String(idx).padStart(2,'0')+'   /   '+name,183,36,21,ice,true);
 txt('离线动作试样    ·    无声      /      '+(rate===1?'原速':'1 / '+rate+' 速'),1252,35,18,grey,false,true);
 const [main,detail]=ringLabel(t,q);
 const [a,b,c]=score(t,q);
 txt(main,28,823,24,gold,true);
 txt(detail,248,823,19,white);
 if(false){
   const bl='第三剑与撞击     ';
   txt(bl,932,822,17,grey,false,true);txt('甲  '+a,940,823,21,gold,true);
   txt('乙  '+b,1055,823,21,ice,true);txt('丙  '+c,1166,823,21,'#c4c2fa',true)
 }else txt('第 '+Number(t.toFixed(2))+' 刻    /    '+(t/20).toFixed(3)+' 秒',1250,823,18,grey,false,true);
 ctx.fillStyle='#284054';ctx.fillRect(0,775,1280,4);
 ctx.fillStyle='#7bcfca';ctx.fillRect(0,775,1280*t/finalTick(q),4);
 const marks=[4,13,q.third,q.floor,q.v.burst,ringRead.settle,ringRead.joined,ringRead.full];for(let h of marks)if(h) {ctx.fillStyle=t>=h?gold:'#536879';ctx.fillRect(Math.round(h*1280/finalTick(q)),773,3,8)}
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
