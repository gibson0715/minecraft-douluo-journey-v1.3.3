from lab import *
from pathlib import Path
import hashlib,psutil
assert psutil.virtual_memory().available>1040*1048576
fs=[(3,'ordinary'),(4,'critical-death'),(7,'break-death'),(8,'both-death'),(9,'group'),(6,'shock'),(5,'spark')]
with sync_playwright() as driver:
 b,p=launch(driver);errors=[];q=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 try:
  for idx,name in fs:
   state=p.evaluate("""([i])=>{selectPreset(i,false);setCamera(i===9?3:4);seek(S.v.burst+2.83);
    return [debugParts,T,S.v.source,S.c.final,$('arena').getContext('webgl2').getError(),$('arena').toDataURL('image/jpeg',.975).split(',')[1]]}""",[idx])
   (e/(name+'.jpg')).write_bytes(base64.b64decode(state.pop()))
   print(name,state,flush=True);q.append([name]+state)
  p.screenshot(path=e/'recent.jpg',quality=96,full_page=True)
  assert [r[1]for r in q[:5]]==[2,12,12,12,12]
  assert not errors,errors
  p.evaluate('()=>{selectPreset(7,false);seek(26.22)}')
  for strong,split in [('off',True),('off',False),('full',False),('mid',True),('full',True)]:
   p.locator('#strength').select_option(strong);p.locator('#blood').set_checked(split)
   val=p.evaluate("()=>[debugParts,$('arena').toDataURL('image/jpeg',.925).split(',')[1]]")
   (e/(strong+str(split)+'.jpg')).write_bytes(base64.b64decode(val.pop()))
   assert val[0]==(12 if split else 0)
  for idx in [0,1,2,3]:
   p.evaluate("([idx])=>{selectPreset(idx,false);seek(20.4);}",[idx])
   print(idx,p.evaluate("()=>[T,S.v.take,S.c.finish,S.v.fatal]"))
  p.locator('#result').select_option('break');p.locator('#input').select_option('none')
  assert p.evaluate('()=>{seek(13.125);return aero(T,S).dat.every(Number.isFinite)&&!S.do3&&debugParts===0}')
  assert p.evaluate('()=>{seek(21.5);return !S.do3&&!S.quick&&!S.v.fatal&&S.pair===null}')
  for i in [0,1,2,3,4,5,6,7,8,9]:
   p.locator('[data-order="'+str(i)+'"]').click()
   p.locator('#marks').get_by_text('平刺',exact=True).click()
   assert p.evaluate('()=>preset')==i
  for ix,im,tag in [(0,14.73,'critical'),(1,17.85,'flip'),(7,26.046,'break-death'),(4,25.545,'critical-death')]:
   save=p.evaluate('([i,t])=>{selectPreset(i,false);setCamera(i===0?1:i===1?0:4);seek(t);return $("arena").toDataURL("image/jpeg",.965).split(",")[1]}',[ix,im]);(e/(tag+'.jpg')).write_bytes(base64.b64decode(save))
  assert not errors
  (e/'parts.json').write_text(json.dumps(q),'utf8')
 finally:b.close()