"""Offline checks of the included visual study. Requires Playwright with Chromium and local WebGL 2."""
from lab import *
import math
checks=[]
errors=[]
def ok(name,result):
 if not result:raise AssertionError(name)
 checks.append(name)
def check(name,expr):ok(name,J(expr))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(report):
 report.update(html=sha(e/'index.html'),checks=checks,scope='Offline WebGL 2 trial. No Minecraft, real inventory, packet delivery or GPU benchmarks.')
 (e/'verified.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n','utf-8')
 print('PASS',len(checks))
def layout(width):
 p.set_viewport_size({'width':width,'height':852})
 p.wait_for_timeout(66)
 check('layout '+str(width),"document.documentElement.scrollWidth<=innerWidth&&$('arena').clientWidth>240&&$('seek').offsetWidth>=Math.min(220,.65*$('arena').clientWidth)")
with sync_playwright() as drv:
 b,p=launch(drv)
 p.on('pageerror',lambda ex:errors.append(str(ex)))
 J=p.evaluate
 def press(id):p.click('#'+id)
 def jump(t):p.click('[data-t="'+str(t)+'"]')
 try:
  jump(62)
  check('same step, two paths',"!playing&&shots.length===2&&shots[0].phase==='游臂'&&shots[1].phase==='聚腕'")
  press('prev');check('previous half tick','clock===61.5')
  press('next');check('next half tick','clock===62')
  press('onlyA');check('only wear','shots.length===1&&shots[0].phase==="游臂"')
  press('onlyB');check('only channel','shots.length===1&&shots[0].phase==="聚腕"')
  press('both');press('dark');check('night view, no state change','night&&shots.length===2&&clock===62')
  p.select_option('#tone','4')
  p.select_option('#lens','1')
  check('camera and hue',"""lens===1&&$('tone').value==='4'&&clock===62""")
  p.focus('#arena') if p.locator('#arena').get_attribute('tabindex') else J("document.activeElement.blur()")
  p.keyboard.press('ArrowLeft');check('keyboard step','clock===61.5')
  p.select_option('#speed','.5');press('restart');p.wait_for_function('clock>1')
  press('play');check('restart / pause','rate===.5&&!playing&&clock<60')
  jump(107);check('wrist keeps two small rotating rings in both trials','shots.every(x=>x.wear===1&&x.loops===2&&x.release===1)')
  jump(0);check('rewind clears the cuff','shots.every(x=>x.wear===0&&x.loops===0&&x.release===0)')
  for w in [1380,768,390,320]:layout(w)
  p.focus('#seek');p.keyboard.press('End');check('mobile seek reaches end', 'clock===112&&shots.every(s=>s.wear===1)')
  p.keyboard.press('Home');check('mobile seek returns to start','clock===0&&!playing')
  check('mobile stack','arena.height===arena.width*1.5')
  samples=J("""()=>[0,16,22,30,36,54,62,74,84,95,107,112].map(t=>renderPair(t,0,0,0,5,false,400,false))""")
  ok('no duplicate arm or camera track',all(a['hand']==c['hand'] and a['view']==c['view'] and a['centre']==c['centre'] for a,c in samples))
  ok('separate coil and intake when requested',samples[4][0]['phase']=='绕身' and samples[4][1]['phase']=='入体' and samples[4][0]['count']!=samples[4][1]['count'])
  ok('end shape matches',samples[-1][0]==samples[-1][1])
  ok('both layers under buffer limit',all(0<=s['count']<38000 and s['error']==0 for r in samples for s in r))
  check('render at the same time regardless of reverse scrub',"""()=>{const snap=()=>{renderPair(42,0,0,0,5,false,480);return arena.toDataURL()};const a=snap();renderPair(95,0,0,0,5,false,480);return snap()===a}""")
  check('all twelve color samples',"""()=>DATA.palette.slice(1).length===12&&DATA.palette.slice(1).every(a=>renderPair(98,0,0,0,a.id,false,416,false).every(s=>s.loops===2&&!s.error))""")
  ok('no page errors',not errors)
 finally:b.close()
write({'frames':[a['time'] for a,c in samples],'peakVerticesAtSamples':max(s['count'] for r in samples for s in r)})
