"""Run from a local copy of this source kit. No downloads, no game, no mutation of originals."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,shutil,argparse,subprocess,sys,os,json
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--ui',action='store_true',help='run offline Playwright checks, one browser at a time')
args=parser.parse_args()
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(524288),b''):h.update(b)
 return h.hexdigest()
def same(a,b):
 if not b.is_file() or not a.is_file() or digest(a)!=digest(b):raise RuntimeError('rebuild mismatch: '+b.name)
def run(cmd,at,tail=False):
 r=subprocess.run(cmd,cwd=at,env={**os.environ,'PYTHONUTF8':'1'},capture_output=True,encoding='utf-8',errors='replace')
 if r.returncode:
  print(r.stdout[-900:]);print(r.stderr[-2200:]);raise RuntimeError('failed: '+str(cmd[-1]))
 if tail:print(r.stdout.strip().splitlines()[-1],flush=True)
 return r.stdout
def py(f):return run([sys.executable,'-X','utf8','-B',f.name],f.parent)
def audit():
 for tool in ['java','javac','node']:
  if not shutil.which(tool):raise RuntimeError('missing local tool: '+tool)
 with TemporaryDirectory(prefix='dl-study-') as work:
  temp=Path(work)
  for folder in ['src','catalog','java']:shutil.copytree(root/folder,temp/folder)
  cat=temp/'catalog'
  for title in ['actions.json','actions.tsv','index.html']:(cat/title).unlink()
  py(cat/'build_index.py')
  for title in ['actions.json','actions.tsv','index.html']:same(cat/title,root/'catalog'/title)
  obj=json.loads((cat/'actions.json').read_text('utf-8'))
  if len(obj['rows'])!=435 or len({r['id'] for r in obj['rows']})!=435:raise RuntimeError('source keys')
  print('PASS catalog (435 distinct keys and files reproduced)',flush=True)
  j=temp/'java';classes=temp/'classes';classes.mkdir()
  run(['javac','-J-Xmx96m','--release','17','-encoding','UTF-8','-d',str(classes)]+[f.name for f in sorted(j.glob('*.java'))],j)
  for name in ['CheckFinish','CheckRing','CheckCombatRing','CheckWear']:
   observed=run(['java','-Xmx64m','-cp',str(classes),'study.'+name],j)
   if observed.splitlines()!=(root/'tests'/(name+'.txt')).read_text('utf8').splitlines():
    raise RuntimeError(name+' mismatched result')
   print('PASS '+name+' '+observed.strip().splitlines()[-1],flush=True)
  demos=['r226','r236','r236/cinema','r242','r244','r246','r251']
  if not (temp/'src/r251').is_dir():demos.remove('r251')
  if (temp/'src/wrist').is_dir():demos.append('wrist')
  if (temp/'src/wrist254').is_dir():demos.append('wrist254')
  for item in ('guard257','flow273','absorb275','seal276'):
   if (temp/'src'/item).is_dir():demos.append(item)
  for tag in demos:
   part=temp/'src'/tag
   (part/'index.html').unlink()
   extra=['back.html','top.html','review.html'] if tag=='wrist254' else []
   for leaf in extra:(part/leaf).unlink()
   py(part/'build.py')
   for leaf in extra:same(part/leaf,root/'src'/tag/leaf)
   same(part/'index.html',root/'src'/tag/'index.html')
   print('PASS rebuild '+tag+' '+digest(part/'index.html')[:16],flush=True)
   if tag=='r226':
    run(['node','headtest.cjs'],part)
    if json.loads((part/'checked.json').read_text())!=json.loads((root/'src'/tag/'checked.json').read_text()):
     raise RuntimeError('r226 reference')
    print('PASS r226 motion samples',flush=True)
   if tag in ('r246','r251'):
    record=json.loads(run(['node','path_test.cjs'],part))
    expected=json.loads((part/'verified.json').read_text('utf8'))['route']
    if record['samples']!=expected['samples'] or record['margin']<=0:raise RuntimeError(tag+' route')
    print('PASS '+tag+' '+str(record['samples'])+' deterministic samples',flush=True)
  if args.ui:
   for tag in ['catalog']+demos:
    part=cat if tag=='catalog' else temp/'src'/tag
    test={'catalog':'check.py','r226':'check-full.py','r236/cinema':'check.py'}.get(tag,'verify.py')
    py(part/test)
    print('PASS offline UI '+tag,flush=True)
  print('DONE offline study only. Minecraft and networking were not tested.',flush=True)
if __name__=='__main__':audit()
