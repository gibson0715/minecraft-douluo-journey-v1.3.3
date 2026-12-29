from pathlib import Path
import os,sys,time,json,base64,hashlib
from playwright.sync_api import sync_playwright
e=Path(sys.argv[1]).resolve()/'reserve'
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
  for mode,result in [('crack','截月'),('coat','平刺'),('again',None),('miss',None),('miss','平刺')]:
   p.locator('[data-manual="'+mode+'"]').click()
   p.wait_for_function('playing&&order.acts[1]&&tick>order.acts[1].start+.41')
   if mode=='coat':p.locator('#reply').click()
   else:p.keyboard.press("j")
   held=p.evaluate('[order.reserve, order.acts.length, order.resolved, tick, outcomeTime(order.acts[1])]')
   print(mode,held,flush=True)
   assert held[0] is not None and held[1]==2 and not held[2] and held[3]<held[4]
   p.keyboard.down("j");p.keyboard.down("j")
   assert p.evaluate('order.reserve')==held[0]
   p.wait_for_function("order.resolved && tick>=outcomeTime(order.acts[1])+.32")
   assert p.evaluate('order.reserve===null')
   p.keyboard.up("j")
   if mode=='miss':
    assert p.evaluate('order.acts.length===2&&!order.acts[1].hit')
    if result:p.keyboard.press('j')
   p.wait_for_function('!playing')
   v=p.evaluate('[order.acts[2]?.label??null,order.acts.length,actors.map(x=>x.key),hitsAt(order).map(x=>x.percent)]')
   print(mode,result,v,flush=True)
   assert v[0]==result and v[1]==(3 if result else 2)
   assert len([key for key in v[2] if key.startswith(('iron','flesh'))])==len([x for x in v[3][1:] if x])
   if mode=='miss':assert v[3]==([10,10,0,0] if result else [10,10,0])
  p.locator('[data-sc="crack"]').click()
  p.locator('#fast').uncheck()
  p.locator('[data-manual="crack"]').click()
  p.wait_for_function('playing&&tick>order.since+.44')
  p.keyboard.press('d')
  p.wait_for_function('order.extra&&tick>order.extra.start+.67')
  p.keyboard.press("j")
  assert p.evaluate('order.carry!==null&&order.acts.length===1')
  p.wait_for_function('order.acts[1]&&tick>order.acts[1].start+.4')
  p.keyboard.press("j")
  p.wait_for_function('order.resolved')
  assert p.evaluate('order.acts.length===3 && order.acts[2].label==="截月"')
  p.locator('[data-sc="miss"]').click()
  p.locator('#track button:not([disabled])').last.click()
  assert p.evaluate('!playing && actors.length===0')
  t=p.evaluate('tick')
  for n in [0,1,2,3,4,6,7]:
   p.locator('[data-v="'+str(n)+'"]').click()
   assert p.evaluate('camId')==n and p.evaluate('tick')==t
  p.locator('#blood').click();p.locator('#fx').click()
  assert p.evaluate('!fx && !bloodOn && !playing && !order.acts[1].hit')
  p.set_viewport_size({'width':393,'height':854})
  assert p.evaluate('document.body.scrollWidth')==393
  assert not errs,errs
  print("PASS R289 R290 actual controls, duplicate keydown, fresh key after miss, independent buffers, camera, narrow screen",flush=True)
 finally:b.close()
