from pathlib import Path
import json,hashlib
e=Path(__file__).resolve().parent
def r(f):return (e/f).read_text('utf8')
d=json.loads(r("source.json"))["skill"]
assert d['slot']==8 and d['id']=='w5_s8'
out=r("sheet.html").replace("/*SKILL*/",json.dumps(d,ensure_ascii=False)).replace("/*JS*/",r("guard.js"))
(e/'index.html').write_text(out,'utf8',newline='\n')
print('guard257',hashlib.sha256(out.encode('utf8')).hexdigest())
