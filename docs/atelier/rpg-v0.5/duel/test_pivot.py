from pathlib import Path
import os,sys,time,json,base64,hashlib
from playwright.sync_api import sync_playwright
e=Path(sys.argv[1]).resolve()/'pivot'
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
  for env,side,exp,hard in [('try','a','返撩',False),('tryFace','a','平刺',True),('tryLate','a','返撩',True),('tryFace','d','平刺',True),('tryLate','d','返撩',True),('tryWall','a','平刺',True)]:
   p.locator('#'+env).click()
   if env=='try' and side=='a':
    p.wait_for_function("playing&&tick>10.4");p.keyboard.down("j")
    p.wait_for_function('tick>14.47')
    assert p.evaluate('!order.valid')
    p.keyboard.up('j')
   p.wait_for_function("tick>14.67")
   if side=='d': p.locator('#arena').click()
   else:p.keyboard.press('j')
   p.wait_for_function('order.valid&&tick>=order.first+.23')
   if side:
    if side=='d':p.locator('#right').click()
    else:p.keyboard.press(side)
    p.wait_for_function('order.move&&tick>order.move.start+1')
    if side=='d':p.locator('#reply').click()
    else:p.keyboard.press('j')
    p.keyboard.press('j')
    v=p.evaluate('[order.pending,order.acts.length,order.move.done,tick,order.move.end,actors.filter(a=>a.key.startsWith("iron")).length]')
    assert v[0]!=None and v[1]==0 and not v[2] and v[3]<v[4] and v[5]==1,v
   else:p.keyboard.press("j")
   p.wait_for_function('order.acts.length&&tick>order.acts[0].peak+1')
   p.keyboard.press("j")
   v=p.evaluate('[order.acts.map(k=>k.label),order.acts[0].hit.hard,actors.map(a=>a.key),document.getElementById("status").textContent]')
   print('manual',env,side,v,flush=True)
   assert v[0]==[exp] and v[1]==hard
   if env=='tryLate':assert p.evaluate("order.move.side && order.move.cos<.5 && order.acts[0].index===2")
   if env=='tryFace':assert p.evaluate("!order.move.side && !order.move.block && order.move.cos>.95")
   assert [k for k in v[2] if k.startswith('iron')]==['iron3','iron1' if hard else 'iron2']
   assert not [k for k in v[2] if k.startswith('flesh')]
   p.keyboard.press('Space')
   assert p.evaluate("!playing")
  p.locator('#try').click();p.wait_for_function("tick>14.7");p.keyboard.down('j')
  p.wait_for_function("tick>=order.first+.24");p.keyboard.press('a')
  p.wait_for_function('order.move&&tick>order.move.end+.6')
  assert p.evaluate('order.move.done && order.move.side && !order.acts.length && order.pending===null')
  p.keyboard.up('j');p.keyboard.press('j')
  assert p.evaluate('order.acts.length===1&&order.acts[0].label==="返撩"')
  print('held through dash / press after landing OK',flush=True)
  p.locator('#try').click();p.wait_for_function('tick>14.66');p.keyboard.press('j')
  p.wait_for_function('tick>=order.first+.176');p.keyboard.press('f')
  p.keyboard.press('j')
  assert p.evaluate('order.guard&&!order.acts.length')
  p.locator('#back').click()
  assert p.evaluate("!trial&&sceneId==='replay'&&!playing")
  for row,answer in [('left','返撩'),('face','平刺'),('late','返撩'),('wall','平刺'),('stay','平刺'),('evade','返撩')]:
   p.locator('[data-sc="'+row+'"]').click()
   p.locator('#track button').last.click()
   assert p.evaluate('order.acts[0].label')==answer
   assert p.evaluate('!playing && actors.length===0')
   if row=='evade':assert p.evaluate('!order.acts[0].hit')
  p.locator('[data-sc="wait"]').click()
  p.locator('#track button').nth(2).click()
  assert p.evaluate('!order.move.side && !order.acts.length && order.move.cos>.95 && !playing')
  u=p.evaluate("tick")
  for v in [0,1,3,6,2,4,7]:
   p.locator('[data-v="'+str(v)+'"]').click()
   assert p.evaluate("camId")==v and p.evaluate("tick")==u
  p.locator('#fx').click()
  assert p.evaluate("!fx && !playing")
  p.set_viewport_size({'width':393,'height':854})
  assert p.evaluate('document.body.scrollWidth')==393
  assert not errs,errs
  print('guard, seek, scenarios, 7 cameras, 393px layout OK')
 finally:b.close()
