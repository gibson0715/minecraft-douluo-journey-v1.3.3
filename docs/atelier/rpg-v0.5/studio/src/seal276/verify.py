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
 check('layout '+str(width),"document.documentElement.scrollWidth<=innerWidth&&$('arena').clientWidth>240&&$('seek').offsetWidth>220")
with sync_playwright() as drv:
 b,p=launch(drv)
 p.on('pageerror',lambda ex:errors.append(str(ex)))
 J=p.evaluate
 def press(id):p.click('#'+id)
 def jump(t):p.click('[data-t="'+str(t)+'"]')
 try:
  jump(134)
  check('first pause at the apex',"""clock===134&&shot.received.y>3.3&&shot.received.alpha===1&&shot.received.radius>1&&shot.wear===0&&active===2""")
  press('old')
  check('directly compare previous landing','clock===134&&shot.received.y<2.32&&active===0')
  press('rich');jump(151)
  check('falling without premature impact','shot.received.phase>0&&shot.received.phase<1&&!shot.received.tail.some(Boolean)')
  jump(154.5)
  check('eight petal launch after contact','shot.received.y<.13&&shot.received.count===8&&shot.received.tail[0]===8')
  jump(160)
  r=J('shot')
  check('energetic ground wake','shot.received.tail[1]>150&&shot.received.tail[2]===2&&shot.received.y<.13')
  press('lite')
  l=J('shot')
  ok('lower detail does not shift main pose or rings',r['count']>l['count'] and all(r[k]==l[k] for k in ('centre','axis','view','hand','wear','time'))and all(r['received'][k]==l['received'][k] for k in ('turn','heights','radius','phase','count')))
  press('rich');press('dark')
  check('dark mode keeps time','clock===160&&night&&shot.received.count===8')
  jump(197);check('all eight held at exact same low plane with no motion trails','shot.count===0&&shot.wear===0&&shot.loops===0&&shot.received.count===8&&shot.received.heights.every(h=>Math.abs(h-shot.received.y)<1e-6)&&Math.abs(shot.received.y-.128)<1e-6')
  p.select_option('#speed','.5');press('replay')
  p.wait_for_function("clock>94&&clock<130")
  press('play');check('play ending only','lo===93&&rate===.5&&clock>=93&&!playing')
  press('restart');p.wait_for_function("clock>1&&clock<45")
  press('play');check('restart is whole intake', 'lo===0&&!playing&&clock<55')
  jump(95);press('prev');check('step back','clock===94.5')
  press('next');check('step forward','clock===95')
  p.select_option('#lens','2');p.select_option('#tone','3');jump(160)
  check('rear view, purple palette',"lens===2&&$('tone').value==='3'&&shot.received.tail[2]===2")
  p.focus('#seek');p.keyboard.press('Home');check('reset to a single follow ring','shot.time===0&&shot.release===0&&shot.wear===0&&shot.received.count===0')
  p.keyboard.press('End');check('end holds eight, no bracelet','shot.time===206&&shot.loops===0&&shot.received.count===8')
  for w in [1380,1024,768,390,320]:layout(w)
  check('prior intake preserved through wrist phase',"""()=>[0,36,73,95,100].every(t=>{const draw=level=>{renderAt(t,level,0,0,5,false,432);return arena.toDataURL()};return draw(2)===draw(0)})""")
  check('new landing visually different and frame deterministic',"""()=>{const draw=(t,l)=>{renderAt(t,l,0,0,5,false,512);return arena.toDataURL()};const a=draw(159,2),b=draw(159,0);draw(1,0);return a!==b&&draw(159,2)===a}""")
  check('12 palettes and all lens options',"""()=>DATA.palette.length===13&&DATA.palette.slice(1).every((a,i)=>{const x=renderAt(156,2,i%4,0,a.id,!!(i%2),400);return !x.error&&x.received.count===8})""")
  rows=J("""()=>Array.from({length:213},(_,i)=>{const t=100+i*.5;const r=renderAt(t,2,0,0,5,false,384),z=r.received;return {t,count:r.count,y:z.y,x:z.radius,y7:z.heights,echo:z.echoes,tail:z.tail,gl:r.error,camera:r.view,turn:z.turn}})""")
  peak=max(x['count'] for x in rows)
  ok('all half ticks fit the buffer',peak<38000 and all(x['gl']==0 for x in rows))
  ok('no ground shock until t154',all(not any(x['tail']) for x in rows if x['tail'] and x['t']<154))
  high=max(rows,key=lambda x:x['y'])
  ok('apex before accelerating fall',high['t']==140 and 3.44<high['y']<3.48)
  fall=[x['y'] for x in rows if 140<=x['t']<=154]
  speed=[a-b for a,b in zip(fall,fall[1:])]
  ok('faster toward the ground at each half tick',all(0<a<b for a,b in zip(speed,speed[1:])))
  ok('no rebound in the new ring at impact',all(abs(x['y']-.128)<1e-6 for x in rows if x['t']>=154))
  ok('correct radius, only outward opening during descent',all(a['x']<=c['x'] for a,c in zip(rows[80:],rows[81:])) and abs(rows[-1]['x']-max(.48,.99*.92**7)*1.25**7)<1e-5)
  ok('rotation preserved',all(a['turn']>k['turn'] for a,k in zip(rows,rows[1:])))
  echo=[max(rows[1:],key=lambda x:x['echo'][i])['t'] for i in range(6,-1,-1)]
  ok('each prior ring responds once, outside in',len(set(echo))==7 and sorted(echo)==echo and echo[0]>154 and echo[-1]<168)
  ok('all effects fully settle',all(x['count']==0 and max(x['y7'])<.128001 for x in rows if x['t']>=193))
  margin=1.
  for x in rows:
   if x['t']<124:continue
   ex,ey,ez,dx,dy,dz,fov=x['camera']
   length=math.hypot(dx,dz)
   for n in range(80):
    angle=math.tau*n/80
    rx=x['x']*1.121*math.cos(angle)-ex;ry=x['y']-ey;rz=x['x']*1.121*math.sin(angle)-ez
    dist=dx*rx+dy*ry+dz*rz
    vert=(length*ry-(dx*rx+dz*rz)*dy/length)/(dist*math.tan(math.radians(fov/2)))
    horiz=(dx*rz-dz*rx)/length/(dist*math.tan(math.radians(fov/2)))*9/16
    margin=min(margin,1-max(abs(horiz),abs(vert)))
  ok('entire outer contour on screen at apex, fall and ground',margin>0)
  ok('no JS errors',not errors)
 finally:b.close()
write({'drawSamples':len(rows),'peakVerticesAtHalfTicksOnEnding':peak,'outerMarginNDC':round(margin,6),'peakTick':high['t'],'peakHeight':high['y'],'touchTick':154,'firstThroughLastEcho':echo})
