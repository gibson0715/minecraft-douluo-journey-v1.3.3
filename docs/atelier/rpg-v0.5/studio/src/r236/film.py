from lab import *
import psutil,subprocess,imageio_ffmpeg as ff,math
from pathlib import Path
fn=e/'R236-238.mp4'
exe=ff.get_ffmpeg_exe()
def guard(m):
 if psutil.virtual_memory().available//1048576<m:raise RuntimeError('memory guard')
guard(1050)
shots=[
 ('先看原速 · 雷流内爆',dict(result='crit',field='solo',finish='shock'),4,4,39,1,4),
 ('返撩命中 · 从刃带到飞沫',dict(result='crit',field='solo'),1,10,19.5,4,4),
 ('斜劈 · 普通两段',dict(result='break',field='solo',finish='cut'),4,19,29.5,3,5),
 ('暴击 · 只细分切口',dict(result='break',field='solo',finish='cut',final='crit'),5,20,29,4,4),
 ('破韧 · 先绷紧再崩开',dict(result='break',field='solo',finish='cut',final='break'),5,20,29,4,4),
 ('同一批剑芒 · 只中一道',dict(result='normal',field='solo',stage='front',finish='volley',final='break',edges='1'),5,21,31,4,4),
 ('同一批剑芒 · 实中六道',dict(result='normal',field='solo',stage='front',finish='volley',final='break',edges='6'),5,21,31,5,6),
 ('附雷剑直接收尾 · 切口留电',dict(result='crit',field='solo',finish='charged'),1,20,29,4,6),
 ('后续雷爆 · 触点导入与绷紧',dict(result='crit',field='solo',finish='shock'),1,21,31,5,1),
 ('雷爆俯看 · 余电爬过地面',dict(result='crit',field='solo',finish='shock'),3,28,38,4,8),
 ('关闭血迹和碎裂 · 保留放电',dict(result='crit',field='solo',finish='shock',strength='off',split=False),1,23.5,37.5,3,6)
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
 txt('入刃与回雷',25,37,22,white,true);
 txt(String(idx).padStart(2,'0')+'   /   '+name,183,36,21,ice,true);
 txt('离线动作试样    ·    无声      /      '+(rate===1?'原速':'1 / '+rate+' 速'),1252,35,18,grey,false,true);
 const [main,detail]=contactPhase(t,q);
 const [a,b,c]=score(t,q);
 txt(main,28,823,24,gold,true);
 txt(detail,248,823,19,white);
 if(false){
   const bl='第三剑与撞击     ';
   txt(bl,932,822,17,grey,false,true);txt('甲  '+a,940,823,21,gold,true);
   txt('乙  '+b,1055,823,21,ice,true);txt('丙  '+c,1166,823,21,'#c4c2fa',true)
 }else txt('第 '+Number(t.toFixed(2))+' 刻    /    '+(t/20).toFixed(3)+' 秒',1250,823,18,grey,false,true);
 ctx.fillStyle='#284054';ctx.fillRect(0,775,1280,4);
 ctx.fillStyle='#7bcfca';ctx.fillRect(0,775,1280*t/40,4);
 const marks=[4,13,q.third,q.floor];for(let h of marks)if(h) {ctx.fillStyle=t>=h?gold:'#536879';ctx.fillRect(Math.round(h*1280/40),773,3,8)}
 return video214.toDataURL('image/jpeg',.975).split(',')[1]
}"""
args=[exe,'-hide_banner','-loglevel','error','-y','-f','image2pipe','-vcodec','mjpeg','-framerate','40','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(fn)]
scenes=[];ct=0;errors=[]
with sync_playwright() as driver:
 b,p=launch(driver);p.on('pageerror',lambda x:errors.append(str(x)))
 try:
  with subprocess.Popen(args,stdin=subprocess.PIPE) as cp:
   for idx,(name,o,c,lo,hi,r,hold) in enumerate(shots,1):
    print(idx,name,ct,flush=True)
    scenes.append({'name':name,'sec':ct/40,'rate':1/r,'from':lo,'to':hi,'hold_frames':hold})
    for j in range(round((hi-lo)*2*r)+1):
     t=lo+j*.5/r
     if j%40==0:guard(750)
     img=base64.b64decode(p.evaluate(raw,[idx,name,o,c,t,r]))
     if abs(t-(lo+hi)/2)<.045:(e/('shot-%d.jpg'%idx)).write_bytes(img)
     cp.stdin.write(img);ct+=1
    for j in range(hold):cp.stdin.write(img);ct+=1
   cp.stdin.close()
   assert cp.wait()==0
 finally:b.close()
assert not errors,errors
subprocess.run([exe,'-v','error','-xerror','-threads','2','-i',str(fn),'-f','null','-'],check=True)
n,secs=ff.count_frames_and_secs(str(fn))
assert n==ct and abs(secs-ct/40)<.05,(n,ct,secs)
meta=dict(samples=n,duration=ct/40,fps=40,size=fn.stat().st_size,scenes=scenes,preview=hashlib.sha256((e/'index.html').read_bytes()).hexdigest(),sha=hashlib.sha256(fn.read_bytes()).hexdigest())
(e/'movie.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
print(meta,flush=True)
