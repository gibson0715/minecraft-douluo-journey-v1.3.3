from lab import *
import psutil,subprocess
checks={}
def check(key,value):
 if not value:raise AssertionError(key)
 checks[key]=bool(value)
if psutil.virtual_memory().available<875*1048576:raise SystemExit("low free RAM")
run=subprocess.run(['node',str(e/'path_test.cjs')],capture_output=True,encoding='utf-8',check=True)
stats=json.loads(run.stdout)
with sync_playwright() as driver:
 b,p=launch(driver);errors=[]
 p.on('pageerror',lambda ex:errors.append(str(ex)))
 try:
  check('default',p.evaluate("Q.route.total===24&&!Q.far&&T===39"))
  def js(s,*args):return p.evaluate(s,*args)
  def press(selector):p.locator(selector).click()
  def key(k):return '#cases button:nth-child('+str(k+1)+')'
  snap=js("()=>[T,trailRead.camera,trailRead.point,trailRead.turn]")
  press('#old');old=js("()=>[T,trailRead.camera,trailRead.point,trailRead.turn]")
  check('same tick and fixed view',snap[:2]==old[:2] and snap[3]==old[3] and js("trailRead.classic"))
  press('#silk');check('restore same render state',js("()=>[T,trailRead.camera,trailRead.point,trailRead.turn]")==snap)
  p.keyboard.down('v');check('hold V',js("trailRead.classic"))
  p.keyboard.up('v');check('release V',js("!trailRead.classic"))
  for dist,state in [(2399,'完整绕行'),(2400,'完整绕行'),(2401,'短光回位'),(2600,'短光回位')]:
   js("v=>{let e=$('adjust');e.value=String(v);e.dispatchEvent(new Event('input'))}",dist)
   check('slider '+str(dist),js("$('mode').textContent") == state and js('Q.straight===12'))
  for j in range(5):
   press(key(j));js('down()')
   v=js('''()=>{let rec=[];for(let step of [0,.25,.51,.81,1]){
   seek(Q.end*step);rec.push([trailRead.gl,...trailRead.camera])}return rec}''')
   check('fixed camera '+str(j),all(r==v[0] and not r[0] for r in v))
   check('button '+str(j),js('Q.id')==j)
  press('#events button:nth-child(2)')
  check('close view',js("T===45&&cam===2&&trailRead.r<.24&&trailRead.y<.29"))
  press('#cams button:nth-child(2)');check('full wall',js("cam===1&&!trailRead.cut&&T===45"))
  press('#trace');check('optional trail',js('T===45&&$("trace").checked'))
  for i in [1,2,4]:
   stats0=js('''i=>{let q=study(i),a=[],b=[];const at=i===1?39:i===2?13:45,k=i===4?2:0,el=$('arena');
   for(let c of [false,true,false]){const st=drawView(q,at,k,false,0,c);a.push(el.toDataURL());b.push(st.gl)}return [a[0]!==a[1],a[0]===a[2],b.every(v=>!v)]}''',i)
   check('visual A B A '+str(i),all(stats0))
  press('#trace');press(key(3));js('seek(49)');press('#mirror');check('mirror',js('T===49&&trailRead.point[0]>trailRead.hero[0]'))
  press('#prev');press('#next');check('step',js('T===49'))
  press('#all');p.wait_for_function('cycle&&playing&&Q.id===0&&T>1',timeout=4200)
  press('#play');check('play pause',js('!playing&&!cycle&&T>0'))
  for w in [1440,1024,800,390,320]:
   p.set_viewport_size({'width':w,'height':840})
   check('width '+str(w),js('document.documentElement.scrollWidth<=innerWidth'))
  p.set_viewport_size({'width':1280,'height':810})
  for i in [3,4]:
   rec=js("""id=>{window.verifyMesh=true;let q=study(id),contacts=0,n=0;
      for(let t=0;t<=q.end;t+=2){let x=drawView(q,t,1,false);contacts+=x.bodyCross;n++}
      window.verifyMesh=false;return [contacts,n]}""",i)
   check('posed vertices outside wall '+str(i),rec[0]==0 and rec[1]>=51)
  check('browser',not errors)
  print(len(checks),'checks')
 finally:b.close()
(e/'verified.json').write_text(json.dumps(dict(html=hashlib.sha256((e/'index.html').read_bytes()).hexdigest(),scope='WebGL 2 reference with authored breadcrumbs, not Minecraft',checks=checks,route=stats),ensure_ascii=False,indent=2),'utf8')