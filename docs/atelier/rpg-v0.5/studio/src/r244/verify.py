from lab import *
from math import isclose
tests=[];errors=[]
def check(label,ok,data):
 if not ok:raise AssertionError((label,data))
 tests.append(dict(case=label,got=data))
ages=json.loads((e/'java-time.json').read_text('utf8'))
with sync_playwright() as driver:
 b,p=launch(driver)
 p.on('pageerror',lambda err:errors.append(str(err)))
 p.on('request',lambda req:errors.append(req.url) if req.url.startswith('http') else None)
 try:
  def at(t,cam=7):
   q=p.evaluate("""([dt,c])=>{camera=c;seek((S.v.fatal?S.v.burst:0)+dt);return {...ringRead, ash:ashResult.flecks,left:ashResult.remains,
    action:$('action').textContent,gl:$('arena').getContext('webgl2').getError()}}""",[t,cam]);assert not q['gl'];return q
  def chosen(i):p.evaluate('i=>selectPreset(i,false)',i)
  def pix():return hashlib.sha256(base64.b64decode(p.evaluate("()=>$('arena').toDataURL().split(',')[1]"))).hexdigest()
  p.locator('#presets').get_by_text('十万年 · 斩击',exact=True).click()
  p.locator('#marks').get_by_text('内圈',exact=True).click()
  p.locator('#cams').get_by_text('固定俯视',exact=True).click()
  r=p.evaluate('()=>[ringRead.visible,ringRead.hub[1],ringRead.glow,ringRead.lift,playing,camera]')
  check('真实点选斩击、内圈和俯视，时间轴已暂停',r[0] and 0<r[2]<.25 and r[3]==0 and r[-2:]==[False,8],r)
  for i in [0,1,2,3,4,5]:
   chosen(i)
   f=[at(x) for x in (9,20,28,32,35,42.66,47.8,59.6,61,65)]
   check('预设 %d 先消散，落点回灰再成环'%i,all(not r['visible'] for r in f[:5]) and f[0]['left']>0 and not f[2]['left'] and f[2]['last']>0 and not f[3]['ash'] and f[5]['visible'],[[x['left'],x['ash'],x['last'],x['visible']] for x in f[:6]])
   check('预设 %d 内圈、织纹、外沿、上升依次发生'%i,f[5]['glow']<.24 and f[6]['threads']==16 and f[7]['glow']==1 and f[9]['lift']>0 and all(v['lift']==0 and abs(v['hub'][1]-.065)<1e-9 for v in f[:9]),[round(x['glow'],3) for x in f[5:9]]+[round(f[-1]['lift'],5)])
   check('预设 %d 环心未追随出手者、灰片或机位'%i,len({(r['hub'][0],r['hub'][2]) for r in f})==1,f[0]['floor'])
   check('预设 %d 俯视逆时针'%i,abs((f[8]['turn']-f[7]['turn'])/(f[8]['t']-f[7]['t'])+3.141592653589793/180)<1e-10,f[8]['turn'])
  chosen(0)
  t=at(47.8,8);old=pix();at(4,9);at(92,7);at(47.8,8);check('跨阶段切机位、倒带同帧像素复现',old==pix(),[old,pix()])
  x=at(68.3);p.locator('#grade').select_option('3');y=at(68.3)
  check('只换材质，不改变升起时长、角速度或位置',x['tone']==5 and y['tone']==3 and x['hub']==y['hub'] and x['travel']==y['travel'] and x['turn']==y['turn'],[x['tone'],y['tone'],x['travel']])
  p.locator('#grade').select_option('auto');p.locator('#age').select_option('10000');a=at(68.3);p.locator('#age').select_option('90000');b1=at(68.3)
  check('同为黑环，年份大升得慢',a['tone']==b1['tone']==4 and a['hub'][1]>b1['hub'][1] and a['travel']<b1['travel'],[a['travel'],b1['travel']])
  chosen(0);p.locator('#blood').uncheck();p.locator('#strength').select_option('off')
  y=at(47.8,8)
  check('关闭碎裂和血迹不改变进度',y['glow']==t['glow'] and y['visible'] and y['floor']==t['floor'],[y['glow'],y['threads']])
  p.locator('#dropRing').uncheck();y=at(29)
  check('无掉环开关',not y['valid'] and not y['visible'] and not y['last'],[y['visible'],y['last']])
  for i in (6,7):
   chosen(i);y=at(28);check('无掉落或挥空 %d'%i,not y['valid'] and y['glow']==0 and not y['visible'] and y['last']==0,y['action'])
  chosen(0);p.locator('#blood').check();p.locator('#strength').select_option('full')
  vals=p.evaluate("""ys=>ys.map(y=>{const q=scene({field:'solo',result:'break',finish:'cut',age:String(y)}),z=ringTimes(q);return [y,z.travel,ringAt(z.joined+z.travel*.5,q).lift,ringAt(z.full,q).lift]})""",list(map(int,ages)))
  check('逐年样点与项目 RingTiming.loose 的 Java 实算比对',all(isclose(tr,ages[str(y)],abs_tol=1e-8) and abs(mid-.5)<1e-9 and end>.999999 for y,tr,mid,end in vals),vals)
  for wd in (1380,390,320):
   p.set_viewport_size({'width':wd,'height':840})
   dims=p.evaluate('()=>[document.documentElement.scrollWidth,innerWidth]')
   check('布局 '+str(wd),dims[0]<=dims[1],dims)
  check('无脚本或加载错误',not errors,errors)
 finally:b.close()
(e/'verified.json').write_text(json.dumps({'checks':tests,'html':hashlib.sha256((e/'index.html').read_bytes()).hexdigest(),'source':'RingTiming.loose years + WebGL 2 offline'},indent=2,ensure_ascii=False),'utf8')
print('Ring tests',len(tests),'passed')
