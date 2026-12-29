from lab import *
import psutil
if psutil.virtual_memory().available<950*1048576:raise SystemExit('insufficient free memory')
checks=[]
def ok(k,x):
 if not x:raise AssertionError(k)
 checks.append(k)
with sync_playwright() as driver:
 b,p=launch(driver);err=[]
 p.on('pageerror',lambda x:err.append(str(x)))
 try:
  js=p.evaluate
  ok('default close examination',js("cam===1&&T===54&&lastWrist.k===1"))
  p.screenshot(path=e/'view.jpg',quality=94,full_page=True)
  for w in (1360,1024,768,390,320):
   p.set_viewport_size({'width':w,'height':820})
   ok('width '+str(w),js('document.documentElement.scrollWidth<=innerWidth'))
  p.set_viewport_size({'width':1320,'height':830})
  for z in range(5):
   p.locator('#cases button').nth(z).click()
   js('down()')
   ok('scene '+str(z),js("id")==z and js("cam===marks[id][1]&&!lastWrist.gl"))
  for t in (1,2,3,4,5,6):
   p.locator('#tone').select_option(str(t))
   ok('color '+str(t),js("Number($('tone').value)") == t and js("!lastWrist.gl"))
  p.locator('#cams button').nth(2).click()
  ok('first person crosshair',js("cam===2&&!$('reticle').hidden"))
  for n in [0,39,54,87,137]:
   js("t=>seek(t)",n)
   ok('timeline '+str(n),js("T") == n and js("lastWrist.k")==int(39<n<108) if n!=39 else js("lastWrist.k>.96"))
  js("seek(54)")
  err0=js("""()=>{
   let min=Infinity,mint=0,edge=Infinity,err=0,ct=0,start=null,stable=true,gl=0;
   for(let t=28;t<=118;t+=.5){
    const w=drawView(t,2,5);gl|=w.gl;
    if(start===null)start=JSON.stringify(w.view);else if(start!==JSON.stringify(w.view))stable=false;
    const d=w.ctr.map((v,k)=>v-w.anchor[k]+.146*w.axis[k]);
    err=Math.max(err,Math.hypot(...d));
    for(const [a,b]of w.bandPixels){
      let r=Math.hypot((a-.5)*1280,(b-.5)*720);
      if(r<min){min=r;mint=t}
      edge=Math.min(edge,(.5-a)*1280)
    }
    ct++
   }
   return {min,mint,edge,err,ct,stable,gl}
  }""")
  print(err0,flush=True)
  ok('no GL errors',err0['gl']==0)
  ok('camera fixed',err0['stable'])
  ok('same forearm basis',err0['err']<1e-5)
  ok('bracelet bounds clear of crosshair',err0['min']>39 and err0['edge']>20)
  ok('return to same state',js("""()=>{setCamera(1);seek(54);const a=$('arena').toDataURL();setCamera(0);seek(21);setCamera(1);seek(54);return a===$('arena').toDataURL()}"""))
  ok('exception free',not err)
 finally:b.close()
(e/'verified.json').write_text(json.dumps({'html':hashlib.sha256((e/'index.html').read_bytes()).hexdigest(),'scope':'Original posed model, no game','checks':checks,'screenSpace':err0},ensure_ascii=False,indent=2),'utf8')
print(len(checks),'PASS')