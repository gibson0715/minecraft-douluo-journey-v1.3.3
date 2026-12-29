from lab import *
# Replays in an offline browser. Tests visible controls as well as draw data.
checks=[];errors=[]
def check(name,ok,fact):
 if not ok:raise AssertionError((name,fact))
 checks.append({'check':name,'observed':fact})
with sync_playwright() as driver:
 b,p=launch(driver);p.on('pageerror',lambda err:errors.append(str(err)))
 try:
  def sample(delta,cam=6):
   s=p.evaluate("""([delta,cam])=>{camera=cam;seek((Number.isFinite(S.v.burst)?S.v.burst:20)+delta);return {ok:$('arena').getContext('webgl2').getError(),a:ashResult,d:diag236,strong:S.v.strong,fatal:S.v.fatal,hit:S.hit3,mark:$('action').textContent}}""",[delta,cam])
   assert not s['ok'],s
   return s
  def preset(n):
   p.evaluate('n=>selectPreset(n,false)',n)
  def shot():
   return hashlib.sha256(base64.b64decode(p.evaluate("()=>($('arena').toDataURL().split(',')[1])"))).hexdigest()
  p.locator('[data-order="13"]').click()
  p.locator('#marks').get_by_text('消融',exact=True).click()
  p.locator('#cams').get_by_text('迎击近景',exact=True).click()
  v=p.evaluate("()=>[T,S.v.burst,camera,playing,ashResult.flecks,$('action').textContent]")
  check('点击单刀、消融节点和迎击近景',abs(v[0]-v[1]-9.722)<.0001 and v[2]==6 and not v[3] and v[4]>0,v)
  pre=shot();sample(19,1);sample(1,4);sample(9.722);post=shot()
  check('机位切换、倒带后同一帧像素一致',pre==post,[pre,post])
  p.locator('#strength').select_option('off')
  a=sample(8.5)['a']
  check('关闭血迹仍出飞灰和分离轮廓',a['mist']==0 and a['flecks']>0 and a['main']==2,[a[x] for x in ('mist','flecks','main')])
  p.locator('#blood').uncheck()
  s=sample(11);a=s['a']
  check('两个开关都关仍有非血色消融',a['mist']==0 and a['flecks']>0 and s['d']['pieces']==0 and a['shape']=='body',[a['mist'],a['flecks'],s['d']['pieces'],a['shape']])
  p.locator('#strength').select_option('full')
  s=sample(6)
  check('关闭碎裂仍能显示雾',s['a']['mist']>0 and s['d']['pieces']==0 and s['a']['shape']=='body',[s['d']['pieces'],s['a']['mist']])
  p.locator('#blood').check()
  early={}
  for i in (3,4,7,8,10,11,12,13,14):
   preset(i);early[i]=sample(5.77)['a']
   mid=sample(10.2);late=sample(25.9)
   check('预设 %d 消融中有灰，余灰最终退去'%i,mid['a']['flecks']>0 and not late['a']['remains'] and not late['a']['mist'] and not late['a']['flecks'],[mid['a']['flecks'],late['a']['remains'],late['a']['flecks']])
  wt=[[early[i]['mist'],round(early[i]['mistPeak'],5),early[i]['main'],early[i]['lip']] for i in (3,4,7,8)]
  check('普通、暴击、破韧、双触发，强击只出一股',wt[0][0]<wt[1][0] and wt[0][1]<wt[1][1] and wt[1]==wt[2]==wt[3] and wt[0][2:]==[2,0] and wt[1][2]==2 and wt[1][3]>0,wt)
  check('一道实中和六道实中分离方式不同',early[10]['main']==2 and early[11]['main']==0 and early[11]['remains']>early[10]['remains'],[early[i]['remains'] for i in (10,11)])
  preset(14);s=sample(2.3);late=sample(12.2)
  check('独立雷爆，地面残弧转焦灰',s['d']['branches']>0 and s['d']['soot']>0 and late['a']['mode']==2 and late['a']['flecks']>0 and early[14]['mistPeak']<early[3]['mistPeak'],[s['d']['branches'],s['d']['soot'],late['a']['flecks'],early[14]['mistPeak']])
  preset(12);s=sample(.001)
  a=s['a'];touch=min(l['at'] for l in a['landings']);mid=sample(touch+1.3)['a']
  check('重锤，在首片触地前没有二次着地尘，有回弹且有接触尘',a['impactDust']==0 and mid['impactDust']>0 and max(l['lift'] for l in mid['landings'])>.20,[touch,a['impactDust'],mid['impactDust'],max(l['lift'] for l in mid['landings'])])
  p.locator('#avoid').select_option('three')
  s=sample(12)
  check('第三招被闪开，不凭空出现一团飞灰',not s['fatal'] and not s['hit'] and s['a']['remains']==s['a']['flecks']==s['a']['mist']==0,[s['hit'],s['fatal'],s['a']['flecks']])
  preset(0);s=sample(10)
  check('非致命返撩不走死亡分支',s['hit'] and not s['fatal'] and not s['a']['flecks'],[s['hit'],s['fatal']])
  counts=[]
  for _ in range(3):
   for i in (12,11,3,14,8):
    preset(i);sample(7)
   preset(0);counts.append(sample(5)['d']['meshes'])
  check('多次切回，不累积上轮碎片网格',len(set(counts))==1,counts)
  for vw in (1380,390):
   p.set_viewport_size({'width':vw,'height':884})
   widths=p.evaluate("()=>[document.documentElement.scrollWidth,window.innerWidth]")
   check('控件不横向溢出 %d'%vw,widths[0]<=widths[1],widths)
  check('无脚本错误和 WebGL 错误',not errors,errors)
 finally:b.close()
out={'html':hashlib.sha256((e/'index.html').read_bytes()).hexdigest(),'scope':'WebGL2 offline prototype only','checks':checks}
(e/'verified.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf-8')
print(len(checks),'passed',out['html'])
