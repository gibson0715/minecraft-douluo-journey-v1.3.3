from playwright.sync_api import sync_playwright
from pathlib import Path
import os,json,csv,hashlib,sys,re
root=Path(__file__).resolve().parent
evidence=[];errors=[]
def ok(topic,cond,fact):
 if not cond:raise AssertionError((topic,fact))
 evidence.append([topic,fact])
m=json.loads((root/'actions.json').read_text('utf8'))
raw=list(csv.reader((root/'actions.tsv').open(encoding='utf-8-sig',newline=''),delimiter='\t'))
keys={r[0]for r in raw[1:]}
ok('JSON、TSV 对齐，动作键不冲突',len(keys)==len(raw)-1==len(m['rows'])==435 and all(len(t)==15 for t in raw) and keys=={r['id']for r in m['rows']},len(keys))
ok('16×10 魂技和各 5 种基础输入全覆盖',all({f'w{w}_s{i}'for i in range(1,11)}|{f'w{w}.'+k for k in ['light1','light2','light3','heavy','finisher']}<=keys for w in range(1,17)),240)
ok('试炼、魂骨、首领、回响和持续伤害覆盖',sum(x['group'].startswith('试炼')for x in m['rows'])==40 and all(f'bone.{i}'in keys for i in range(6)) and sum(x['group'].startswith('首领')for x in m['rows'])==91 and len([k for k in keys if k.endswith(('.echo','.tick'))])==58,m['counts'])
with sync_playwright() as d:
 exe=os.environ.get('BROWSER_PATH') or next((Path(os.environ.get('LOCALAPPDATA',''))/'ms-playwright').glob('chromium_headless_shell-*/**/chrome-headless-shell.exe'),None)
 b=d.chromium.launch(executable_path=str(exe) if exe else None,headless=True,args=['--disable-background-networking','--disable-gpu','--disable-extensions'])
 p=b.new_page(viewport={'width':1392,'height':869},locale='zh-CN',offline=True)
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:errors.append(r.url) if r.url.startswith('http') else None)
 def txt(el):return p.locator('#'+el).inner_text()
 def q(search):
  p.locator('#q').fill(search)
 def go(el,val):
  p.locator('#'+el).select_option(val)
 def capture(name):
  if '--shots' in sys.argv:p.screenshot(path=root/(name+'.jpg'),quality=92)
 def size(w):
  p.set_viewport_size({'width':w,'height':817})
  z=p.evaluate("()=>[innerWidth,document.documentElement.scrollWidth,$('reading').clientWidth,$('reading').scrollWidth,$('hits').clientWidth,$('hits').scrollWidth]")
  ok('布局 '+str(w),z[0]>=z[1] and z[2]>=z[3] and z[4]>=z[5],z)
 try:
  p.goto((root/'index.html').as_uri());p.wait_for_selector('#hits button',timeout=6000)
  ok('首屏对照旧五刻与新八刻','第 8 刻' in txt('rule') and '起手 5 刻'in txt('snap') and '目标上限 3'in txt('snap'),[txt('title'),txt('rule'),txt('snap')])
  capture('desk')
  q('万剑归宗');go('outcome','both')
  ok('万剑实中一刃','两大轮廓'in txt('result')and '合成一次'in txt('result'),txt('result'))
  go('passes','6');ok('实中六刃','6 道刃路'in txt('result'),txt('result'))
  go('target','armor');ok('甲面不入肉','未触到血肉'in txt('result')and '两大轮廓'not in txt('result'),txt('result'))
  go('target','story');ok('剧情转场','本体完整'in txt('result')and 'CG'in txt('result'),txt('result'))
  go('target','stone');ok('石材无血雾','无血雾'in txt('result'),txt('result'))
  go('target','enemy');p.locator('#blood').uncheck()
  ok('关血迹仍有切面','血迹关闭'in txt('result')and '6 道'in txt('result'),txt('result'))
  p.locator('#split').uncheck()
  ok('双关','单一轮廓'in txt('result')and '血迹关闭'in txt('result'),txt('result'))
  p.locator('#clear').click();q('雷霆龙首')
  ok('雷击按点导入','焦黑'in txt('result')and '甲缝'in txt('rule'),[txt('title'),txt('result')])
  go('outcome','miss');ok('闪避不出灰','没有目标接触'in txt('result'),txt('result'))
  p.locator('#clear').click();q('蘑菇肠');ok('真身与副弹隔离',p.locator('#buttons').is_hidden()and '缓降'in txt('snap') and '60秒'in txt('compare'),[txt('title'),txt('snap'),txt('compare')])
  p.locator('#related button').first.click()
  ok('独立回响跳转',txt('id')=='w15_s5.echo' and p.locator('#buttons').is_visible(),txt('id'))
  p.locator('#different').check()
  ok('两棵树只有六条配置差异',p.locator('#hits .hit').count()==6,txt('count'))
  q('不可能匹配zz');ok('无结果不留上条数据',p.locator('#entry').is_hidden() and p.locator('#empty').is_visible(),txt('empty'))
  p.locator('#clear').click();go('by','深海魔鲸王');go('group','首领招式')
  ok('魔鲸八招，默认受击者为玩家',p.locator('#hits .hit').count()==8 and '复活逻辑'in txt('result'),[txt('count'),txt('result')])
  p.locator('#hits .hit').last.click();ok('队友完美格挡','原处'in txt('rule'),txt('rule'))
  p.locator('#clear').click();q('神技·食神盛宴');p.locator('#more summary').click()
  for w in (1440,880,768,390,320):size(w)
  p.locator('#clear').click();q('万剑归宗');go('passes','6');go('outcome','break');size(390);p.evaluate('()=>scrollTo(0,0)');capture('mobile')
  p.goto((root/'index.html').as_uri()+'#w15_s5');p.reload()
  ok('动作键直达',txt('id')=='w15_s5',txt('id'))
  ok('无网络访问与脚本错误',not errors,errors)
 finally:b.close()
data={'scope':'File URL offline Chromium, no game runtime','html':hashlib.sha256((root/'index.html').read_bytes()).hexdigest(),'checks':evidence}
(root/'tested.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
print('passed',len(evidence),data['html'])