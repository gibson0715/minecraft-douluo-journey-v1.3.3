from lab import *
checks=[];errors=[]
def ok(label,x):
 if not x:raise AssertionError(label)
 checks.append(label)
with sync_playwright()as drv:
 b,p=launch(drv)
 p.on('pageerror',lambda x:errors.append(str(x)))
 try:
  js=p.evaluate
  def step(*names):
   for name in names:p.locator('#'+name).click(timeout=3500)
  def check(name,expr):ok(name,js(expr))
  def select(name,val):p.locator('#'+name).select_option(str(val))
  def amount(x):p.locator('#damage').fill(str(x))
  check('eligibility + four fields + irreversible warning in base view',
   """document.body.innerText.includes('泰坦巨猿')&&document.body.innerText.includes('100,000 年')&&$('slot').innerText.includes('第八环')&&$('eligibility').innerText==='可以吸收'&&!$('risk').hidden&&$('risk').innerText.includes('永久')&&!$('more').open&&!$('confirm').disabled""")
  step('back')
  check('return before commit is safe',"test.step==='back'&&test.ring.status==='held'&&test.progress===0")
  step('back');p.locator('#more summary').click()
  check('real skill data shown without consuming',"""['移山填海','248','31','22 秒','100°','16 格','6 个'].every(x=>$('skill').innerText.includes(x))&&test.ring.status==='held'""")
  p.locator('#more summary').click()
  for reason in ['aggro','combat','moving','full','unknown','level']:
   select('safe',reason);check('reject '+reason,"$('confirm').disabled&&!begin(test,test.ring.id,test.n)&&test.ring.status==='held'")
  select('safe','safe')
  step('confirm');check('explicit confirmation, not auto-absorption',"test.step==='channel' && test.progress===80 && test.equipped===7")
  for val in ['','-1','0','0.5','101']:amount(val);check('invalid input '+val,"$('attack').disabled&&test.spent===0")
  amount(15);step('attack')
  check('own ward ignored, permanent loss without a guard',"test.hp===85*HP&&test.ring.status==='lost'&&test.progress===0&&test.equipped===7&&test.other==='B/1'&&$('stock').innerText.includes('B 保留')")
  check('late finish and repeated hit are inert',"!finish(test,test.ring.id,test.n)&&!hit(test,'late',12*HP,test.ring.id,test.n)&&test.hp===85*HP")
  step('reset','shrine','join1')
  check('guard registration is not shield',"test.site==='shrine'&&!$('risk').hidden&&test.spent===0&&test.ward===0&&capFor(test)===25*HP")
  step('tap1');check('support 10 for 16','test.ward===16*HP&&test.spent===10*MP')
  step('tap1');check('only 5.625 extra to cap',"test.ward===25*HP&&test.spent===15.625*MP&&$('pool1').innerText.includes('84.375')&&$('tap1').disabled")
  check('extra attempt at cap costs zero','addShield(test,1)===0&&test.spent===15.625*MP')
  step('confirm','attack');check('leftover stored shield 5 after 20',"test.ward===5*HP&&test.step==='channel'&&test.hp===100*HP")
  step('finish');check('full and simple entry result matches',"test.equipped===8&&test.progress===100&&test.ring.status==='equipped'&&!finish(test,test.ring.id,test.n)&&!hit(test,'late',HP,test.ring.id,test.n)")
  step('reset','join0','tap0','stay0','join1','stay1','confirm')
  check('no spend for idling or mode switch','test.spent===10*MP&&test.ward===8*HP&&capFor(test)===40*HP')
  step('attack')
  check('20 incoming, 8 stored, auxiliary first even when registered later',
    "test.spent===17.5*MP&&test.ward===0&&test.guards[0].pool===90*MP&&test.guards[1].pool===92.5*MP&&test.hp===100*HP&&test.progress===80&&$('outcome').innerText.includes('7.5')")
  check('one charge for one event',"!hit(test,'impact1',20*HP,test.ring.id,test.n)&&test.spent===17.5*MP")
  check('no stale session and no same-origin ring substitution',"!hit(test,'a',HP,test.other,test.n)&&!hit(test,'b',HP,test.ring.id,test.n-1)&&test.spent===17.5*MP")
  step('finish');check('field completion also uses just one ring',"test.equipped===8&&test.progress===100&&test.ring.status==='equipped'")
  step('reset','join0','tap0','stay0','confirm','attack')
  check('normal pays 15 for missing 12','test.guards[0].pool===75*MP&&test.ward===0&&test.hp===100*HP')
  step('reset','join1','tap1','stay1');select('temp',10);step('confirm');amount(26);step('attack')
  check('one over cap spills to temporary life, guard cannot count twice',"test.step==='lost'&&test.hp===100*HP&&test.temp===9*HP&&test.spent===15.625*MP&&test.ward===0")
  step('reset','join0','join1','join2','stay1','confirm')
  amount(50);step('attack')
  check('three guardians cap exactly 50','test.hp===100*HP&&test.spent===31.25*MP&&capFor(test)===50*HP')
  step('reset','join1','stay1','stay1','confirm');amount(1);step('attack')
  check('turned off continuous never charges',"test.spent===0&&test.step==='lost'&&test.hp===99*HP")
  check('support depleted, normal makes up remaining 4',"""()=>{const s=makeTrial();for(const n of [0,1]){enlist(s,n);changeMode(s,n)}
  s.guards[1].pool=5*MP;begin(s,s.ring.id,s.n);
  const x=hit(s,'1',12*HP,s.ring.id,s.n);return x.paid[1]===8*HP&&x.paid[0]===4*HP&&s.spent===10*MP&&s.hp===100*HP}""")
  check('10 guard against 15 loses 5, no own ward',"""()=>{const s=makeTrial();enlist(s,0);s.ward=10*HP;begin(s,s.ring.id,s.n);
  const x=hit(s,'1',15*HP,s.ring.id,s.n);return x.through===5*HP&&s.hp===95*HP&&s.ring.status==='lost'}""")
  check('preconfirm, zero damage and changing session are safe',"""()=>{const s=makeTrial();
  return !hit(s,'1',HP,s.ring.id,s.n)&&!begin(s,s.other,s.n)&&begin(s,s.ring.id,s.n)&&!hit(s,'zero',0,s.ring.id,s.n)&&!begin(s,s.ring.id,s.n)&&s.progress===80}""")
  step('reset','join1','tap1','tap1')
  for size in [1380,1024,768,390,320]:
   p.set_viewport_size({'width':size,'height':850})
   check('layout '+str(size),"document.documentElement.scrollWidth<=innerWidth&&$('risk').offsetHeight>0")
  ok('no JS errors',not errors)
 finally:b.close()
result={'html':hashlib.sha256((e/'index.html').read_bytes()).hexdigest(),'checks':checks,'scope':'Offline absorption decision card. No live game, storage or network.'}
(e/'verified.json').write_text(json.dumps(result,indent=2)+'\n','utf-8')
print('PASS',len(checks))
