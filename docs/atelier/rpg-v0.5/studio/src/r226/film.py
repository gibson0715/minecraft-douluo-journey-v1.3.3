from lab import *
import psutil,subprocess,imageio_ffmpeg as ff,math
from pathlib import Path
fn=e/'R226-235.mp4'
exe=ff.get_ffmpeg_exe()
def guard(m):
 if psutil.virtual_memory().available//1048576<m:raise RuntimeError('memory guard')
guard(1050)
shots=[
 ('破韧前翻 · 原速',dict(result='break',field='solo',finish='cut',final='break'),0,0,35,1,7),
 ('暴击返撩 · 腾身跳劈',dict(result='crit',field='solo'),0,6,27,3,6),
 ('破韧返撩 · 整圈前翻',dict(result='break',field='solo'),0,8,25,4,7),
 ('最后一刻接剑 · 侧翻',dict(result='break',input='edge',field='solo'),4,12.5,25,4,5),
 ('普通致命 · 斜切两段',dict(result='break',field='solo',finish='cut',final='normal'),4,19,30,4,4),
 ('暴击斩杀 · 短蓄细碎',dict(result='break',field='solo',finish='cut',final='crit'),4,19,30,4,4),
 ('破韧斩杀 · 收紧崩开',dict(result='break',field='solo',finish='cut',final='break'),4,19,30,4,4),
 ('双触发 · 压落后一次爆开',dict(result='both',field='chain',finish='cut',final='both'),3,19.5,30,4,6),
 ('附雷斩杀 · 切面留电',dict(result='crit',field='solo',finish='charged',final='normal'),1,20,32,3,5),
 ('后续雷爆 · 由内向外',dict(result='crit',field='solo',finish='shock',final='normal'),1,21,35,3,7),
 ('关掉血迹 · 保留碎裂',dict(result='break',field='solo',finish='cut',final='break',strength='off'),4,19,31,3,8)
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
 txt('七杀剑',27,37,26,white,true);
 txt('0'+idx+'   /   '+name,141,36,21,ice,true);
 txt('离线动作试样    ·    无声      /      '+(rate===1?'原速':'1 / '+rate+' 速'),1252,35,18,grey,false,true);
 const [main,detail]=contactPhase(t,q);
 const [a,b,c]=score(t,q);
 txt(main,28,823,24,gold,true);
 txt(detail,246,823,20,white);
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
     if abs(t-(25 if idx in [1,5,6,7,8,9,11] else 20))<.025:(e/('shot-%d.jpg'%idx)).write_bytes(img)
     if idx in [2,3,4] and t in [14.5,17.75,19.5,20.875,21.75,24] or idx in [5,6,7,8,9,10,11] and t in [22,23.75,24.5,25,26,28,29]:(e/('s%d-%s.jpg'%(idx,t))).write_bytes(img)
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
