"""Click through the offline index, filters and a real practice page."""
import os,sys
from pathlib import Path
import time
def check_event(page,js):
 deadline=time.monotonic()+10
 while time.monotonic()<deadline:
  if page.evaluate(js):return
  page.wait_for_timeout(65)
 raise TimeoutError('no media event '+js)
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve()if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
out=Path(sys.argv[2])if len(sys.argv)>2 else None
with sync_playwright()as dr:
 b=dr.chromium.launch(headless=True,executable_path=os.environ.get('BROWSER_PATH') or None,args=['--disable-background-networking','--use-angle=swiftshader','--enable-unsafe-swiftshader','--mute-audio','--renderer-process-limit=1'])
 try:
  for w,h in [(1380,902),(390,844),(320,720)]:
   ctx=b.new_context(viewport={'width':w,'height':h},locale='zh-CN',offline=True)
   p=ctx.new_page();issues=[]
   p.on('pageerror',lambda e:issues.append(str(e)[:155]))
   p.on('console',lambda m:issues.append(m.text[:155])if m.type=='error' else None)
   p.set_default_timeout(9600)
   p.goto((root/'index.html').as_uri())
   assert p.locator('#list .result').count()==290,issues
   assert p.locator('#title').inner_text().startswith('补返撩彻底挥空')
   assert p.evaluate('document.documentElement.scrollWidth')==w
   if out:p.screenshot(path=str(out/('index-'+str(w)+'.png')),full_page=True)
   p.locator('#query').fill('R260')
   assert p.locator('#list .result').count()==1
   assert '永久' in p.locator('#entry').inner_text()
   p.locator('#query').fill('没有这样的关键字')
   assert p.locator('#list .result').count()==0
   p.locator('#empty button').click()
   p.locator('#group').select_option('振刀与反击')
   assert p.locator('#list .result').count()==14
   p.locator('[data-id="R278"]').click()
   assert '弹开' in p.locator('#entry').inner_text()
   p.locator('#group').select_option('')
   p.locator('#query').fill('01')
   assert '三段普攻' in p.locator('#title').inner_text()
   p.locator('#query').fill('029')
   assert p.locator('.meta .id').inner_text()=='R29'
   p.locator('#query').fill('290')
   assert p.locator('#entry .primary').get_attribute('href')=='practice/reserve/index.html'
   p.locator('#library').click()
   assert p.locator('#films .film').count()==32
   assert p.evaluate("document.getElementById('filmPanel').scrollWidth<=document.getElementById('filmPanel').clientWidth")
   p.keyboard.press('Escape')
   assert p.evaluate('document.documentElement.scrollWidth')==w
   if w>1000:
    p.locator('#watch').click()
    assert p.evaluate("document.querySelector('video').currentSrc.endsWith('.mp4') || !!document.querySelector('video').src")
    assert p.locator('#openMovie').get_attribute('href')=='clips/D05-289-290-reserve.mp4'
    check_event(p,"document.querySelector('video').currentTime>0 || !document.querySelector('#playbackHelp').hidden")
    if p.locator('#playbackHelp').is_visible():
     print('No built-in H264 playback, verified local player fallback',flush=True)
    else:
     t=p.evaluate("let v=document.querySelector('video');[v.videoWidth,v.videoHeight,v.duration,v.currentTime]")
     assert t[:2]==[1280,812] and abs(t[2]-17.62)<.1 and t[3]>0,t
     print('Video playback',t,flush=True)
    p.keyboard.press('Escape')
    check_event(p,"document.querySelector('video').paused")
    p.locator('#entry .primary').click()
    p.wait_for_function('window.ready214===true')
    assert p.locator('[data-manual]').count()==4
   assert not issues,issues
   print(w,'PASS offline index, topic, exact ID, empty state, 32 clips',flush=True)
   ctx.close()
 finally:b.close()