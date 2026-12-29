from lab import *
import psutil
meta=json.loads((e/'movie.json').read_text('utf8'));assert meta['preview']==hashlib.sha256((e/'index.html').read_bytes()).hexdigest()
if (e/'R236-238.mp4').is_file():assert meta['sha']==hashlib.sha256((e/'R236-238.mp4').read_bytes()).hexdigest()
results=[]
with sync_playwright() as driver:
 b,p=launch(driver);errors=[]
 p.on('pageerror',lambda v:errors.append(str(v)))
 try:
  for i in [3,4,7,8,10,11,6,5]:
   p.locator('[data-order="'+str(i)+'"]').click()
   p.locator('#marks').get_by_text('雷爆' if i==6 else '分离',exact=True).click()
   a=p.evaluate("""()=>{let state=diag236;return [T, S.v.burst, S.v.source, state.detail,state.lightVerts,state.branches,$('arena').getContext('webgl2').getError(),playing]}""")
   print(i,a)
   assert a[0]>a[1] and a[6:]==[0,False]
   if i in (3,5):assert a[3]==['half','half']
   if i in (4,7,8,10):assert a[3].count('lip')==4 and a[3].count('half')==2
   if i==11:assert len(a[3])>=8 and set(a[3])=={'cross'}
   if i==6:assert a[5]>4 and a[3].count('node')>=4
   results.append([i,a])
  p.locator('[data-order="11"]').click()
  for i in range(1,7):
   p.select_option('#edges',str(i))
   p.locator('#marks').get_by_text('分离',exact=True).click()
   assert p.evaluate('()=>diag236.cutHits')==i
  p.select_option('#avoid','three');p.evaluate('()=>seek(29.75)')
  assert p.evaluate("()=>!S.v.fatal&&diag236.pieces===0&&diag236.cutHits===0&&diag236.lightVerts===0")
  p.locator('[data-order="6"]').click()
  p.locator('#marks').get_by_text('雷爆',exact=True).click()
  for split in (True,False):
   p.locator('#blood').set_checked(split)
   for strength in ('full','mid','off'):
    p.select_option('#strength',strength)
    a=p.evaluate("()=>{seek(S.v.burst+.72);return [diag236.pieces>0,diag236.branches>3,diag236.soot>0,$('arena').getContext('webgl2').getError()]}")
    assert a==[split,True,True,0]
  assert p.evaluate("""()=>{const r={castId:3,lifeId:'T',method:'cut',valid:true,pass:1,time:1};
   const rows=[r,r,{...r,pass:2,valid:false},{...r,pass:3,castId:1},{...r,pass:4,lifeId:'X'},{...r,pass:5,method:'shock'},{...r,pass:6,time:2,lethal:true},{...r,pass:7,time:3}];
   return realCuts(rows,3,'T').map(a=>a.pass)}""")==[1,6]
  p.select_option('#avoid','three')
  assert p.evaluate('()=>{seek(29);return !diag236.pieces&&!diag236.soot&&!diag236.branches}')
  p.select_option('#input','none')
  assert p.evaluate("()=>{seek(26);return !S.do3&&!S.v.fatal&&aero(26,S).dat.every(Number.isFinite)}")
  for i in [3,4,7,8,10,11]:
   state=p.evaluate("""i=>{selectPreset(i,false);let q=S;const snap=JSON.stringify(score(32,q));for(const x of [false,true])for(const y of ['full','off']){const q2=scene({...q.c,split:x,strength:y});if(JSON.stringify(score(32,q2))!==snap)return false}return true}""",i);assert state
  p.set_viewport_size({'width':390,'height':815})
  assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
  assert not errors,errors
 finally:b.close()
(e/'verified.json').write_text(json.dumps(dict(sha=meta['preview'],presets=results,invalidAndLateBladePass='PASS',miss='PASS',powerSwitches='PASS',noFollowup='PASS',damageInvariance='PASS',narrow='PASS'),indent=2),'utf8')
