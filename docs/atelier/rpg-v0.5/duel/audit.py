"""R277-279. Read the supplied archive as data only, without extracting executable content."""
from pathlib import Path
import sys,hashlib,json,base64,zipfile,tempfile
home=Path(__file__).resolve().parent
def read(p):return p.read_text('utf-8-sig')
def write(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(s,'utf-8',newline='\n')
def sha(p):
 digest=hashlib.sha256()
 with p.open('rb')as f:
  for block in iter(lambda:f.read(1024*1024),b''):digest.update(block)
 return digest.hexdigest()
if not __debug__:raise SystemExit('Run without -O so all checks are enabled.')
if len(sys.argv)!=3:raise SystemExit('usage: python '+Path(__file__).name+' "打斗素材交接包(1).zip" "new_output_dir"')
parts=Path(sys.argv[1]).resolve()
if sha(parts)!='339fb18771337cf0d5bf40174c1d6c5f74051199a8ee01f9b0fda4adfacd9599':
 raise SystemExit('Expected the supplied second archive with 08. Verify checksum and version first.')
output=Path(sys.argv[2]).resolve()
if output.exists()and any(output.iterdir()):raise SystemExit('Choose an empty output directory.')
output.mkdir(parents=True,exist_ok=True)
import io,csv,collections
pack=zipfile.ZipFile(parts)
archRoot='打斗素材交接包/'
indexMembers=[v[len(archRoot):]for v in pack.namelist() if v.startswith(archRoot)]
def arcBytes(k):
 if k in indexMembers:return pack.read(archRoot+k)
 matches=[p for p in indexMembers if p.endswith('/'+k)]
 if len(matches)!=1:raise ValueError((k,matches[:5]))
 return pack.read(archRoot+matches[0])
def arcText(k):return arcBytes(k).decode('utf-8-sig')
def table(k):return list(csv.DictReader(io.StringIO(arcText(k))))

b08='08_弹刀振刀机制与判定/'
def rows8(starts):return table(next(p for p in indexMembers if p.startswith(b08+starts)and p.endswith('.csv')))
import xml.etree.ElementTree as ET
xfiles=[v for v in indexMembers if v.startswith(b08+'原版TAE_XML/') and v.endswith('.xml')]
def events(v):
 tree=ET.fromstring(arcBytes(v))
 return [dict(ev=e.findtext('type'),lo=float(e.findtext('startTime')),hi=float(e.findtext('endTime')),**{p.get('name'):p.get('value') for p in e.findall('params/param')}) for e in tree.findall('events/event')]
B={Path(v).stem.split('-')[-1]:events(v)for v in xfiles}
derived=rows8('弹刀派生攻击_B')

def vfy_archive():
 sums={}
 for l in arcText('SHA256SUMS.txt').splitlines():
  if l.strip():
   a,b=l.split('  ',1)
   if b in sums:raise ValueError('duplicate hash entry')
   sums[b]=a
 assert len(indexMembers)==len(set(indexMembers))==3445
 assert set(sums)==set(indexMembers)-{'SHA256SUMS.txt'}
 for k,h in sums.items():
  if hashlib.sha256(arcBytes(k)).hexdigest()!=h:raise ValueError('Source integrity failure: '+k)
 print('pack hashes',len(sums),'OK')
def export_csv(n,header,lines):
 p=output/n;p.parent.mkdir(exist_ok=True,parents=True)
 with p.open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f);w.writerow(header);w.writerows(lines)
vfy_archive()
duration=rows8('弹刀判定动画')
sl={r['动画编号']:r for r in duration}
info=[];total=0
for name in xfiles:
 k=Path(name).stem[5:]
 x=B[k]
 if any(e.get('SpEffectID')=='105010'for e in x):
  total+=1
  row=next(e for e in x if e.get('SpEffectID')=='105010')
  assert k in sl and abs(float(sl[k]['判定窗起_s'])-row['lo'])<.00011 and abs(float(sl[k]['判定窗止_s'])-row['hi'])<.00011
 def fmt(key):return ','.join(f"{e['lo']*1000:.2f}–{e['hi']*1000:.2f}" for e in x if e.get('SpEffectID')==key)
 info.append([k,fmt('105010')or'—',','.join(e['SpEffectID']for e in x if e.get('SpEffectID')in('105020','105021','105022','105023'))or'—',fmt('100320')or'—',fmt('400214')or'—',Path(name).parent.name])
assert total==len(duration)==27
assert not any(e.get('SpEffectID')=='105023'for e in B['203007'])
export_csv('guard-windows.csv',['动画槽','105010 振刀候选区间 ms','控制项','100320 防御中可攻击 ms','400214 事件范围 ms','TAE 库'],info)
print('anim',len(xfiles),'timings',total,'OK')
P={r['id']:r for r in table('05_受击参数/CSV/AtkParam_Pc.csv')}
F={r['id']:r for r in table('05_受击参数/CSV/BehaviorParam_PC.csv')}
for k,r in enumerate(derived):
 u=F[r['行为ID(BehaviorParam_PC)']]
 assert u['refId']==r['refId(AtkParam行)'] and u['refType']==r['refType'] and u['variationId']==r['variationId'] and u['behaviorJudgeId']==r['behaviorJudgeId']
 for field in ('hitStopTime','hitStopTime_Defencer','knockbackDist_DirectHit','knockbackDist_Guard','knockbackDist_JustGuard'):
  assert abs(float(P[u['refId']][field]or 0)-float(r[field]or 0))<.0001
print('derived',len(derived),'OK')
names={'304111':'小振后快速攻击·左','304112':'小振后快速攻击·右','304121':'中振或垫步后快速攻击·左','304122':'中振或垫步后快速攻击·右','304011':'蓄力刺参考 A','304012':'蓄力刺参考 B','304021':'垫步蓄力刺参考 A','304022':'垫步蓄力刺参考 B','305000':'被架开后蓄力刺·右','305001':'被架开后蓄力刺·左','305100':'被架开后斩击·右','305101':'被架开后斩击·左'}
found=[]
for k,v in names.items():
 s=events('04_动作与事件/反编译XML/a50-tae/anim-'+k+'.xml')
 for e in s:
  if e['ev']!='1' or int(e.get('BehaviorJudgeID','999'))>100:continue
  r,=[r for r in F.values() if r['variationId']=='5000'and r['behaviorJudgeId']==e['BehaviorJudgeID']and r['refType']=='0']
  w=P[r['refId']];found.append([k,v,e['BehaviorJudgeID'],r['id'],r['refId'],round(e['lo']*1000,3),round(e['hi']*1000,3),w['knockbackDist_Guard'],w['knockbackDist_JustGuard'],w['hitStopTime'],w['hitStopTime_Defencer']])
assert len(found)==12 and all(abs(x[5]-133.33)<.1 and abs(x[6]-266.667)<.1 for x in found[:4])
export_csv('riposte.csv',['动作槽','用途参考','判定编号','行为编号','攻击编号','起点 ms','终点 ms','普通格挡击退参数','振刀击退参数','攻击方停顿 s','受击方停顿 s'],found)
print('follow',len(found),'OK')

for name in ('guard-windows.csv','riposte.csv'):
 assert (home/'data'/name).read_bytes()==(output/name).read_bytes(),name
pack.close()
print('Both reports reproduce byte for byte.')
