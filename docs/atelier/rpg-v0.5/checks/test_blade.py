"""Check local offline pages through Chromium, without requiring any game client."""
from pathlib import Path
import os, sys, time
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
files=['blade/index.html','blade/contact.html','blade/tone.html','blade/wrist.html','combo/index.html','bracelet/r263.html','bracelet/r264.html','bracelet/r271.html']
def wait_on(pg,expr):
 deadline=time.monotonic()+12
 while time.monotonic()<deadline:
  if pg.evaluate("Boolean("+expr+")"):return
  pg.wait_for_timeout(55)
 raise TimeoutError(expr)
with sync_playwright()as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('BROWSER_PATH') or None,headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--renderer-process-limit=1','--disable-background-networking','--disable-extensions','--js-flags=--max-old-space-size=225','--mute-audio'])
 try:
  for file in files:
   no=[];req=[]
   ctx=b.new_context(viewport={'width':1345,'height':860},locale='zh-CN',offline=True)
   pg=ctx.new_page();pg.set_default_timeout(12000)
   pg.on("pageerror",lambda ex:no.append(str(ex)[:140]))
   pg.on("requestfailed",lambda r:req.append(r.url[-100:]))
   pg.on('console',lambda m:no.append(m.text[:100]) if m.type=='error' else None)
   pg.goto((root/file).as_uri())
   pg.wait_for_timeout(60)
   assert not (no or req),(file,no,req)
   if 'blade/' in file:
    assert pg.evaluate('Object.keys(DATA).length===6 && !!DATA.bundle')
    pg.locator('[data-cam="1"]').first.click()
    pg.locator('#scrub').evaluate("el=>{el.value=28;el.dispatchEvent(new Event('input',{bubbles:true}))}")
    assert pg.evaluate('i===28')
    pg.locator('#next').click()
    assert pg.evaluate('i===29')
    if file=='blade/contact.html':
     pg.locator('#sound209').click()
     wait_on(pg,'waves209.cut&&waves209.spark&&waves209.iron&&waves209.sword')
     assert pg.evaluate('!custom209 && waves209.cut.length>0')
     pg.locator('details:has(#remove209) > summary').click()
     pg.locator('#remove209').click()
     pg.locator('#sound209').click()
     wait_on(pg,'!!waves209.cut')
     assert pg.evaluate('!custom209 && waves209.cut.length>0')
    else:
     pg.locator('#targetCount').select_option('4')
     assert pg.evaluate("Number(scenario)===4")
   else:
    wait_on(pg,'window.ready214')
   assert not no and not req,(file,no,req)
   print('PASS',file,flush=True)
   ctx.close()
 finally:b.close()