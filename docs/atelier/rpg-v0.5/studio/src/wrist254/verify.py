from lab import *
# The UI suite opens the actual standalone file and sends physical-style key and pointer events.
checks=[]
import re
data=(e/'index.html').read_text('utf-8')
if not all(k in data for k in ['handVAO','cuff(','uniform vec3 shade,ember,trim,shine;']):raise AssertionError('missing coloured bangle')
if any(k in data for k in ['vec3 gold=','[1,.716,.298]','vec3(.79,.65,.48)']):raise AssertionError('hardcoded dark gold')
if not (e/'review.html').read_text('utf8')==data.replace('<body>','<body data-entry="wrist">'):raise AssertionError('review page drift')
checks.append('colour-dependent material and identical review engine')
def ok(k,x):
 if not x:raise AssertionError(k)
 checks.append(k)
with sync_playwright() as driver:
 b,p=launch(driver)
 errors=[]
 p.on('pageerror',lambda ex:errors.append(str(ex)))
 try:
  js=p.evaluate
  def check(label,meaning):ok(label,js(meaning))
  def button(k):p.locator('#'+k).click()
  def wait(cond):p.wait_for_function(cond,timeout=15000)
  check('following has no accessory loops','lastWrist.loops===0')
  check('starts following',"!state.want && state.wear===0 && state.arrival===1 && $('place').textContent==='身后竖环'")
  check('upright follow plane', 'Math.abs(lastWrist.normal[1])<1e-5&&lastWrist.bandY[1]>.999&&lastWrist.path[2]<0')
  button('turn');wait('state.turnT<0')
  check('world position behind turned player','Math.abs(state.yaw-Math.PI*.5)<1e-5&&lastWrist.path[0]<-.70&&Math.abs(lastWrist.path[2])<.001')
  p.locator('#cams button').nth(4).click()
  check('rear camera looks along player yaw','Math.abs(lastWrist.view[3])>.97 && Math.abs(lastWrist.view[5])<.005')
  stats=js('''()=>{let min=10,err=0,turnRate=0,s=newState(),n=0;for(let i=0;i<4;i++){
      issue(s,'turn');let prev=s.lead;
      for(let j=0;j<=60;j++){if(j)progress(s,.25);const r=trailAt(1,[0,1.081,-.775]);
        let diff=Math.atan2(Math.sin(s.lead-prev),Math.cos(s.lead-prev));prev=s.lead;
        turnRate=Math.max(turnRate,Math.abs(diff));err=Math.max(err,Math.abs(Math.sin(s.yaw-s.lead)));n++
      }
    }
    return [n,turnRate,s.yaw,s.lead,err]}''')
  ok('four continuous turns return home without angle snap',stats[0]==244 and 0<stats[1]<.05 and abs(stats[2])+abs(stats[3])<1e-6 and stats[4]>0)
  js("()=>{Object.assign(state,newState());changeCamera(0)}")
  p.keyboard.down('h')
  for _ in range(7):p.keyboard.down('h')
  wait('state.wear===1')
  check('one event per press, autorepeat ignored','state.want && state.flips===1')
  p.keyboard.up('h');p.wait_for_timeout(130)
  check('release holds preference','state.flips===1 && state.wear===1 && !lastWrist.gl')
  p.locator('#cams button').nth(2).click()
  check('same cuff across cameras',"state.flips===1 && state.wear===1 && !$('reticle').hidden && lastWrist.k===1")
  button('combo');wait('state.strike>4')
  check('three cuts keep wrist','state.want && state.wear===1 && state.strike>=0')
  wait('state.strike===-1')
  p.keyboard.press('h');wait('state.wear===0')
  check('second tap takes off','state.flips===2 && !state.want')
  button('combat');wait('state.small===1')
  check('combat mini', 'lastWrist.radius<.24 && state.wear===0')
  check('combat ring is vertical and above ground', 'Math.abs(lastWrist.normal[1])<1e-5 && lastWrist.path[1] > lastWrist.radius*(1+6.51*.045)')
  button('narrow');button('combat')
  check('tunnel keeps mini after combat','state.narrow && !state.combat && state.small===1')
  button('narrow');wait('state.small===0')
  check('both cleared','lastWrist.radius>.63')
  check('full halo clears floor', 'lastWrist.path[1]>lastWrist.radius*(1+6.51*.075)')
  button('bind');p.keyboard.press('j')
  check('rebinding never counts as a wear action',"""hotkey==='KeyJ'&&!binding&&state.flips===2&&$('key').textContent==='J'&&$('help').textContent.includes('按 J')""")
  p.keyboard.press('h');check('old key is inert','state.flips===2')
  p.keyboard.press('j');check('new key works','state.flips===3 && state.want')
  button('wear');wait('state.wear===0')
  check('mouse reverses in flight','!state.want && state.flips===4')
  button('bind');p.keyboard.press('Escape');check('cancel rebinding',"!binding&&hotkey==='KeyJ'&&state.flips===4")
  button('route');p.keyboard.press('j')
  check('queue while chasing','state.arrival<1&&state.combat&&state.small===1&&state.waiting&&state.wear===0&&state.flips===1')
  p.keyboard.press('j');check('cancel while chasing','state.arrival<1&&!state.waiting&&!state.want&&state.wear===0')
  wait('state.arrival===1 && state.strike===-1')
  check('cancelled queue stays off after combo','!state.want&&!state.waiting&&state.wear===0&&state.flips===2')
  button('route');button('wear')
  wait('state.arrival===1 && state.strike>=0')
  check('arrived during combo, remains mini',"state.waiting && state.wear===0 && state.small===1 && $('task').textContent==='已预约'")
  wait('state.wear===1')
  check('auto-wear once after recovery','state.strike===-1 && state.flips===1 && !state.waiting && state.want')
  for i in range(7):
   p.locator('#cams button').nth(i).click();check('camera '+str(i),'cam==='+str(i)+' && !lastWrist.gl && state.wear===1')
  for size in [1380,1024,850,768,390,320]:
   p.set_viewport_size({'width':size,'height':850})
   check('screen '+str(size),'document.documentElement.scrollWidth<=innerWidth')
  ok('page exception free',not errors)
  p.goto((e/'back.html').as_uri());p.wait_for_function('window.ready214===true')
  check('back entry defaults to following','cam===4 && state.wear===0 && !state.want && lastWrist.gl===0')
  button('freeze')
  check('starts with motes and full vertical', 'lastWrist.motes===128 && !state.high')
  frozen=js('state.clock')
  button('overhead')
  check('freeze permits crown comparison', 'state.high && lastWrist.crown===1 && lastWrist.normal[1]>.999 && lastWrist.path[1]>2.19 && !lastWrist.gl')
  button('sparks')
  ok('particle toggle keeps time, ring and selection',frozen==js('state.clock') and js('!lastWrist.motes&&state.high&&!state.flips&&lastWrist.crown===1'))
  button('sparks');button('ceiling');wait('state.crown===0')
  check('no head room, stay vertical but keep preference','state.high && lastWrist.path[2]<-.7 && lastWrist.radius>.6 && Math.abs(lastWrist.normal[1])<1e-5')
  button('combat');wait('state.small===1')
  check('combat overrides high choice', 'lastWrist.motes===24 && lastWrist.radius<.24 && state.high && state.crown===0')
  button('ceiling')
  check('combat priority above roof clearance', 'state.combat&&state.small===1&&state.crown===0')
  button('combat');wait('state.crown===1')
  check('automatic return to top','lastWrist.path[1]>2.19 && state.high && state.small===0')
  button('wear');wait('state.wear===1')
  button('freeze')
  pose=js('[lastWrist.ctr,lastWrist.k,state.flips]')
  button('vertical')
  ok('changing follow style does not unequip bracelet',pose==js('[lastWrist.ctr,lastWrist.k,state.flips]') and js('state.want&&lastWrist.motes===0&&lastWrist.loops===2'))
  p.goto((e/'top.html').as_uri());p.wait_for_function('window.ready214===true')
  check('crown direct entry','cam===6 && state.high && lastWrist.crown===1 && lastWrist.normal[1]>.999 && !lastWrist.gl')
  p.locator('#cams button').nth(2).click()
  check('no foreground ember overlay at first person','lastWrist.motes===0&&state.high&&state.wear===0')
  p.goto((e/'review.html').as_uri());p.wait_for_function('window.ready214===true')
  check('review link opens on wrist','cam===1 && state.wear===1 && state.want && lastWrist.k===1')
  button('freeze')
  check('freeze at first matched pose','paused && lastWrist.loops===2')
  button('night')
  frozen=js("state.clock")
  check('dark scene preserves wrist','state.night && state.wear===1')
  a0=js("()=>$('arena').toDataURL()")
  button('light')
  ok('lighting changes image at unchanged time',a0!=js("()=>$('arena').toDataURL()") and frozen==js('state.clock'))
  check('no light retains two accents','!state.light && lastWrist.loops===2')
  button('halos')
  check('no accents retains same bracelet','lastWrist.loops===0 && state.wear===1 && state.want')
  for ident in ['light','halos','night']:button(ident)
  ok('restored still at same time',frozen==js('state.clock') and js('state.light&&state.halos&&!state.night'))
  p.evaluate('cancelAnimationFrame(frame)')
  hashes=set()
  for n in range(1,13):
   p.locator('#swatches button').nth(n-1).click()
   vals=js('''()=>{paint();return [Number($('tone').value),$('swatches').querySelectorAll('[aria-pressed=true]').length,
     lastWrist.gl,state.flips,state.wear,canvasData()];function canvasData(){return $('arena').toDataURL('image/jpeg',.90)}}''')
   ok('sample '+str(n)+' selected, one ring, no GL error',vals[:5]==[n,1,0,0,1])
   hashes.add(hashlib.sha256(vals[5].encode()).hexdigest())
  ok('twelve different rendered palettes',len(hashes)==12)
  p.keyboard.press('h');check('one tap returns from review','!state.want&&state.flips===1&&!paused')
  print('Input checks',len(checks),flush=True)
  # Sweep the complete three-cut view, including the moving wrist and the sight line.
  metrics=js('''()=>{cancelAnimationFrame(frame);const st=newState();st.want=true;progress(st,45);issue(st,'combo');
    let err=0,min=1e9,edge=1e9,count=0,gl=0,cam=null,clear=true,badJoint=0;
    for(let j=0;j<=68;j++){
      st.strike=j*.5;
      const w=drawView(st,2,5,0);gl|=w.gl;count++;
      const a=JSON.stringify(w.view);if(cam===null)cam=a;else if(cam!==a)clear=false;
      if(!w.ctr.every(Number.isFinite))badJoint++;
      err=Math.max(err,Math.hypot(...w.ctr.map((v,k)=>v-w.anchor[k]+.146*w.axis[k])));
      for(let [u,v]of w.bandPixels){min=Math.min(min,Math.hypot(1280*(u-.5),720*(v-.5)));edge=Math.min(edge,1280*(.5-u))}
    }
    return {err,min,edge,count,gl,clear,badJoint}
  }''')
  print('Sweep',metrics,flush=True)
  ok('first person sight clearance',metrics['min']>39 and metrics['edge']>20)
  ok('wrist follows forearm',metrics['badJoint']==0 and metrics['err']<1e-5)
  ok('camera remains fixed and no GL errors',metrics['clear'] and metrics['gl']==0 and not errors)
 finally:b.close()
(e/'verified.json').write_text(json.dumps(dict(html=hashlib.sha256((e/'index.html').read_bytes()).hexdigest(),scope='Offline WebGL2 wrist interaction only',checks=checks,screen=metrics),indent=2),'utf-8')
print('PASS',len(checks))
