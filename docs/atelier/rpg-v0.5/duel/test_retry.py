from pathlib import Path
import os,sys,time,json,base64,hashlib
from playwright.sync_api import sync_playwright
e=Path(sys.argv[1]).resolve()/'retry'
def launch(d):
 exe=os.environ.get('BROWSER_PATH')
 b=d.chromium.launch(executable_path=exe if exe else None,headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--renderer-process-limit=1','--disable-background-networking','--disable-extensions','--js-flags=--max-old-space-size=215','--mute-audio'])
 ctx=b.new_context(viewport={'width':1380,'height':845},locale='zh-CN',offline=True)
 p=ctx.new_page()
 p.on('pageerror',lambda ex:print('ERROR',str(ex)[:190],flush=True))
 p.goto((e/'index.html').as_uri())
 p.wait_for_function("window.ready214===true",timeout=6000)
 return b,p

from playwright.sync_api import expect
with sync_playwright() as dr:
 b,p=launch(dr);errs=[];p.on('pageerror',lambda ex:errs.append(str(ex)))
 try:
  p.set_default_timeout(9500)
  p.locator('#speed').select_option('.25')
  for mode,side,expect in [('crack','d',[130,'截月']),('coat','d',[40,'平刺']),('crack','a',[40,'平刺']),('again','d',[10,None])]:
   p.locator('[data-manual="'+mode+'"]').click()
   p.wait_for_function("playing && tick>28")
   p.keyboard.down("j")
   p.wait_for_function("tick>order.since+.2")
   p.keyboard.up("j")
   assert p.evaluate('order.acts.length===1')
   if side=='a':p.locator('#left').click()
   else:p.keyboard.press(side)
   p.wait_for_function('order.extra&&tick>order.extra.start+.67')
   if side=='a':p.locator('#reply').click()
   else:p.keyboard.press("j")
   p.keyboard.press("j")
   assert p.evaluate('order.carry!==null&&order.acts.length===1')
   p.wait_for_function('order.acts[1]&&tick>=order.acts[1].hit.at+.3')
   p.keyboard.press("j")
   p.keyboard.press("j")
   p.keyboard.press("d")
   p.wait_for_function('!playing')
   v=p.evaluate('[hitsAt(order)[2].percent,order.acts[2]?.label??null,order.acts.length,actors.map(x=>x.key),hitsAt(order).map(x=>x.name)]')
   print(mode,side,v,flush=True)
   assert v[:2]==expect and v[2]==(3 if expect[1] else 2)
   assert len([key for key in v[3] if key.startswith(('iron','flesh'))])==len(v[-1])
   assert v[3].count('flesh2')==int(expect[0]==130)
  p.locator('[data-manual="crack"]').click()
  p.wait_for_function("tick>order.since+.22")
  p.keyboard.press("f");p.keyboard.press("j")
  assert p.evaluate('order.breakGuard>0&&order.acts.length===1')
  for tag in ['crack','wrong','again','guard','rest','hold','stop']:
   p.locator('[data-sc="'+tag+'"]').click()
   p.locator('#track button:not([disabled])').last.click()
   assert p.evaluate('!playing && actors.length===0')
   if tag in ['guard','hold']:assert p.evaluate('order.acts.length===1')
   if tag=='stop':assert p.evaluate('order.acts.length===2 && order.acts[1].hit.crack')
  t=p.evaluate('tick')
  for n in [0,1,2,3,4,6,7]:
   p.locator('[data-v="'+str(n)+'"]').click()
   assert p.evaluate('camId')==n and p.evaluate('tick')==t
  p.locator('#blood').click();p.locator('#fx').click()
  assert p.evaluate('!fx && !bloodOn && !playing && order.acts[1].hit.crack')
  p.set_viewport_size({'width':393,'height':854})
  assert p.evaluate('document.body.scrollWidth')==393
  assert not errs,errs
  print("PASS R287 R288 real buttons and keys, early hold, rapid taps, hot-swapping cameras, narrow screen",flush=True)
 finally:b.close()
