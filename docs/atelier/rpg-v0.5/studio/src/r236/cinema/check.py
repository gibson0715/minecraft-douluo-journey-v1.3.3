from lab import *
with sync_playwright() as driver:
 b,p=launch(driver);errors=[];checks=[]
 p.on('pageerror',lambda v:errors.append(str(v)))
 try:
  for variant in ['blade','maul','thunder']:
   p.locator('#'+variant).click()
   p.locator('#start').click()
   p.locator('#skip:enabled').wait_for(timeout=5500)
   p.locator('#skip').click()
   assert p.evaluate("()=>clock===89&&!running&&takeInfo.dialogue&&!takeInfo.controlled&&$('dialog').hidden===false&&takeInfo.fragments===0&&takeInfo.wardFaces===0")
   stage=p.evaluate("""()=>{seekFilm(89);const st=takeInfo;seekFilm(0);const a=takeInfo;seekFilm(.0001);const z=takeInfo;seekFilm(4.1);const w=takeInfo;seekFilm(35);const k=takeInfo;seekFilm(90);const d=takeInfo;
    return {first:JSON.stringify(a.lens.eye)===JSON.stringify(lens(0,false).eye),difference:len(sub(a.lens.eye,z.lens.eye)),ward:w.wardFaces,arcs:w.arcs,knee:k.brace,ground:k.ground,detail:k.fragments,dialogue:d.dialogue,same:len(sub(d.actor,st.actor))<1e-7,err:$('arena').getContext('webgl2').getError()}}""")
   print(variant,stage,flush=True)
   assert stage['first'] and stage['difference']<1e-5 and stage['ward']>200 and stage['ground'] and stage['knee']>.88 and stage['detail']==0 and stage['same']and stage['dialogue'] and stage['err']==0
   assert (stage['arcs']>0)==(variant=='thunder')
   p.locator('#miss').click();p.locator('#play',has_text='播放').wait_for(timeout=5500)
   assert p.evaluate("()=>!takeInfo.controlled&&!takeInfo.dialogue&&takeInfo.wardFaces===0&&$('skip').disabled&&$('dialog').hidden&&JSON.stringify(takeInfo.lens.eye)===JSON.stringify(lens(-.11,false).eye)")
   checks.append({'variant':variant,'actual':stage,'miss':'PASS','skip':'PASS'})
  p.locator('#startOver').click()
  for k in [0,1,2,3]:
   p.select_option('#camera',str(k));p.locator('[data-tick="32"]').click()
   assert p.evaluate("()=>clock===32&&takeInfo.brace===1")
  p.set_viewport_size({'width':390,'height':810})
  assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
  assert not errors,errors
  (e/'checks.json').write_text(json.dumps(dict(html=hashlib.sha256((e/'index.html').read_bytes()).hexdigest(),outcomes=checks),indent=2),'utf8')
 finally:b.close()