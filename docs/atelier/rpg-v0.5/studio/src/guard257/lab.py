from pathlib import Path
import os,sys,time,json,base64,hashlib
from playwright.sync_api import sync_playwright
e=Path(__file__).resolve().parent
def launch(d):
 exe=os.environ.get('BROWSER_PATH')
 b=d.chromium.launch(executable_path=exe if exe else None,headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--renderer-process-limit=1','--disable-background-networking','--disable-extensions','--js-flags=--max-old-space-size=215','--mute-audio'])
 ctx=b.new_context(viewport={'width':1380,'height':845},locale='zh-CN',offline=True)
 p=ctx.new_page()
 p.on('pageerror',lambda ex:print('ERROR',str(ex)[:190],flush=True))
 p.goto((e/'index.html').as_uri())
 p.wait_for_function("window.ready214===true",timeout=6000)
 return b,p
