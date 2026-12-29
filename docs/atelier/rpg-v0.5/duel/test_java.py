from pathlib import Path
from tempfile import TemporaryDirectory
import sys,subprocess,hashlib
root=Path(__file__).resolve().parent
if len(sys.argv)!=2: raise SystemExit('python test_java.py path/to/GuardRules.java')
rules=Path(sys.argv[1]).resolve()
print('GuardRules.java sha256',hashlib.sha256(rules.read_bytes()).hexdigest(),flush=True)
with TemporaryDirectory()as folder:
 subprocess.run(['javac','-J-Xmx96m','--release','17','-encoding','UTF-8','-d',folder,str(rules)]+[str(i)for i in (root/'java').glob('*.java')],check=True)
 for name,cnt in [('TestContact',31),('TestBeat',33),('TestLink',30),('TestDeflect',39),('TestPivot',28),('TestRetry',28),('TestReserve',23)]:
  stats=subprocess.check_output(['java','-Xmx64m','-cp',folder,'study.'+name],encoding='utf-8')
  print(stats,flush=True)
  if not stats.strip().endswith('TOTAL '+str(cnt)):raise ValueError('unexpected checks')
