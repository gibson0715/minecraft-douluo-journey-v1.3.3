from pathlib import Path
import os,sys,time,json,base64,hashlib
from playwright.sync_api import sync_playwright
e=Path(sys.argv[1]).resolve()/'settle'
def launch(d):
 exe=os.environ.get('BROWSER_PATH')
 b=d.chromium.launch(executable_path=exe if exe else None,headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--renderer-process-limit=1','--disable-background-networking','--disable-extensions','--js-flags=--max-old-space-size=215','--mute-audio'])
 ctx=b.new_context(viewport={'width':1380,'height':845},locale='zh-CN',offline=True)
 p=ctx.new_page()
 p.on('pageerror',lambda ex:print('ERROR',str(ex)[:190],flush=True))
 p.goto((e/'index.html').as_uri())
 p.wait_for_function("window.ready214===true",timeout=6000)
 return b,p

with sync_playwright() as dr:
 b,p=launch(dr);errors=[]
 p.on('pageerror',lambda ex:errors.append(str(ex)))
 try:
  assert p.evaluate("camId===6&&response==='follow'&&order.kind==='front'")
  times=[]
  for k in ['sink','slip','lead','settled']:
   p.locator('#'+k).click()
   t=p.evaluate('tick');times.append(t)
   assert p.evaluate("camId===6&&!playing&&order.response==='follow'")
   new=p.locator('#arena').screenshot()
   p.locator('#older').click()
   assert p.evaluate("tick")==t and p.evaluate("order.response==='old'&&!playing")
   assert new!=p.locator('#arena').screenshot()
   p.locator('#newer').click()
   assert p.evaluate("tick")==t and p.evaluate("order.response==='follow'&&!playing")
   assert new==p.locator('#arena').screenshot()
  assert times==sorted(set(times))and len(times)==4
  print('R280 same frame toggle, matching after return',times)
  p.locator('#blood').select_option('off')
  assert p.locator('#lead').is_enabled()
  p.locator('#lead').click()
  assert p.evaluate("tick")==times[2]
  p.locator('#blood').select_option('full')
  p.locator('[data-m="miss"]').click()
  assert p.locator('#lead').is_disabled()and p.locator('#older').is_disabled()
  p.locator('[data-m="front"]').click()
  p.locator('[data-v="5"]').click()
  for name in ['pinIn','pinOut','snap']:
   p.locator('#'+name).click()
   print(name,p.evaluate('[tick,camId,order.kind,document.getElementById("status").textContent,order.extraction.release]'))
   u=p.evaluate('tick')
   p.locator('#single').click();p.locator('#dual').click();assert p.evaluate("tick")==u
  assert p.evaluate("camId===5&&order.extraction&&method==='pull'")
  p.locator('[data-m=left]').click()
  assert p.evaluate("camId===0&&!order.extraction&&!document.querySelector('#pinIn').matches(':enabled')")
  p.locator('[data-m=front]').click()
  p.locator('[data-v="5"]').click()
  p.locator("#jump").click()
  wet=p.evaluate('''()=>{const q=order,t=11+q.contact+q.extraction.release+1.01,at=(x,mode='full',k=q)=>renderAt(x,k,5,true,mode,'normal','pull').wet;
   return [at(11),at(11+q.contact-.01),at(t),at(t,'off'),at(t,'mid'),at(t,'full',fixedOrder('miss',true)),at(t+6)]}''')
  print('pigment',wet);assert wet[0]==wet[1]==wet[3]==wet[5]==wet[6]==0 and wet[2]>wet[4]>0
  p.locator("#blood").select_option('off')
  assert p.locator('#pinOut').is_disabled()
  p.locator("#blood").select_option('full')
  for x in ['1','.5','.25']:
   p.locator('#speed').select_option(x)
   assert p.evaluate('speed')==float(x)
  print('checked three speeds')
  p.locator('#easy').click()
  p.wait_for_function("trial&&playing&&readNow()>=9.8")
  p.keyboard.down('j')
  p.wait_for_function("readNow()>16")
  early=p.evaluate('[order.kind,trial.early,trial.used,actors.map(a=>a.key),sound.state,trial.lastDown,trial.displayed]')
  print('too early',early)
  assert early[5]<3 and early[:3]==['rest',True,False] and not any(i.startswith('flesh')for i in early[3])
  p.keyboard.up('j');p.keyboard.down('a');p.keyboard.press('j');p.keyboard.up('a')
  one=p.evaluate('[order.kind,trial.used,order.down,actors.map(a=>a.key)]')
  print('then left',one);assert one[0]=='left' and one[1] and len([x for x in one[3] if x.startswith('flesh')])==1
  p.keyboard.press('j');assert one==p.evaluate('[order.kind,trial.used,order.down,actors.map(a=>a.key)]')
  p.locator('#live').click()
  p.wait_for_function('playing&&trial&&!trial.auto&&readNow()>8.15')
  p.keyboard.press('f');p.wait_for_function("tick>14.2");p.keyboard.press('j')
  u=p.evaluate('[order.kind,trial.armed,order.connects,order.down,actors.map(a=>a.key)]')
  print('manual',u);assert u[0]=='front' and u[1] and u[2] and u[3]>=3 and 'catch3' not in u[4]
  p.locator('[data-m=left]').click();p.locator('[data-g=break]').click();p.locator('#jump').click()
  x=p.evaluate('[tick,order.contact,grade,order.kind,playing]');assert not x[-1]
  for val in ['old','off','mid','full']:
   p.locator('#blood').select_option(val)
   assert x==p.evaluate('[tick,order.contact,grade,order.kind,playing]')
  print('comparison locked',x,'errors',errors);assert not errors
 finally:b.close()
