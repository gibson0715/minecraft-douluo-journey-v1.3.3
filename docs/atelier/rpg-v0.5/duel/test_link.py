from pathlib import Path
import os,sys,time,json,base64,hashlib
from playwright.sync_api import sync_playwright
e=Path(sys.argv[1]).resolve()/'link'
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
 b,p=launch(dr);errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
 try:
  p.set_default_timeout(8500)
  p.locator('#speed').select_option('.25')
  p.locator('#practiceHit').click()
  p.wait_for_function('playing&&tick>10.2')
  p.keyboard.down('j');p.wait_for_function('tick>15.2')
  assert p.evaluate("!order.valid&&order.acts.length===0&&held")
  p.keyboard.up('j');p.keyboard.down('j');p.wait_for_function('tick>order.decision+1.8')
  assert p.evaluate("order.connects&&!order.acts.length&&held")
  p.keyboard.up('j');p.keyboard.press('j');p.keyboard.press('j')
  assert p.evaluate("order.acts.map(x=>x.label)")==['返撩']
  p.wait_for_function("tick>order.acts[0].peak-.3")
  p.keyboard.press('j')
  p.wait_for_function('tick>order.acts[1].peak+1')
  r=p.evaluate("[order.acts.map(k=>k.label),actors.map(a=>a.key),document.getElementById('status').textContent]")
  print("manual true",r,flush=True);assert r[0]==['返撩','截月'] and sum(x.startswith('flesh')for x in r[1])==3 and '命中 3 次'in r[2]
  p.locator('#practiceMiss').click()
  p.wait_for_function('playing&&tick>14.63');p.keyboard.press('j')
  p.wait_for_function('tick>order.decision+.61');p.locator('#arena').click()
  assert p.evaluate("!order.connects&&order.acts[0].label==='平刺'")
  p.wait_for_function('tick>order.acts[0].peak-.2')
  p.keyboard.press('j');p.wait_for_function('tick>order.acts[1].peak+.3');p.locator('#reply').click()
  r=p.evaluate("[order.acts.map(k=>k.label),actors.map(a=>a.key),order.acts.map(k=>!!k.hit)]")
  print("manual miss",r,flush=True);assert r[0]==['平刺','返撩','截月'] and r[2]==[True,True,True]
  assert sum(x.startswith('flesh')for x in r[1])==3
  p.locator('#play').click()
  p.locator('#back').click()
  assert p.evaluate("!trial&&sceneId==='replay'&&!playing")
  p.locator('[data-sc="escape"]').click()
  p.locator('#track button').last.click()
  assert p.evaluate("!order.acts[0].hit&&actors.length===0&&!playing")
  p.locator('[data-sc="missed"]').click();p.locator('#track button').nth(1).click()
  u=p.evaluate('tick')
  for c in [0,4,3,1,2,6]:
   p.locator('[data-v="'+str(c)+'"]').click()
   assert p.evaluate('camId')==c and p.evaluate('tick')==u
  for mode in ['through','missed','two','escape','stop','before']:
   p.locator('[data-sc="'+mode+'"]').click()
   p.locator('#track button').last.click()
   print(mode,p.evaluate('[eventsOf(order).map(a=>[a.name,a.hit]),tick]'))
  p.locator('[data-sc="through"]').click()
  p.locator('#track button').nth(1).click()
  pigment=p.evaluate("()=>{\n const tmp=document.createElement('canvas');tmp.width=1280;tmp.height=720;\n const ctx=tmp.getContext('2d',{willReadFrequently:true}),q=demoRoute('through',true);\n let x=q.acts[0].hit.at+1.17;let data=[];for(let cam of [0,6,2,4]){\n function profile(mode){\n   const r=renderAt(x,q,cam,true,mode);\n   ctx.drawImage(canvasEl,0,0);\n   return {n:r.wet,g:ctx.getImageData(0,0,1280,720).data}\n }\n const a=profile('off'),z=[];\n for(const mode of ['full','mid','off']){\n   const p=profile(mode);let count=0,energy=0;\n   for(let i=0;i<a.g.length;i+=4){let d=Math.abs(p.g[i]-a.g[i])+Math.abs(p.g[i+1]-a.g[i+1])+Math.abs(p.g[i+2]-a.g[i+2]);if(d>12)count++;energy+=d}\n   z.push([p.n,count,energy]);\n }\n data.push([cam,z]);}return data\n}")
  for cam,profiles in pigment:
   high,medium,off=profiles
   assert high[0]>=medium[0]>0 and high[1]>medium[1]>0 and high[2]>medium[2]>0 and off==[0,0,0],(cam,profiles)
  p.set_viewport_size({'width':393,'height':854})
  assert p.evaluate('document.body.scrollWidth')==393
  assert not errs,errs
  print('keyboard and pointer, single buffer, pause, cameras and blood OK',pigment)
 finally:b.close()