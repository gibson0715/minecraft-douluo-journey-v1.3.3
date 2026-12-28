"""Offline acceptance-document checks. Python 3.10+, standard library only."""
from pathlib import Path
import sys
import re
import json
import csv
import hashlib
import subprocess
import zipfile
import urllib.parse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def text(p):
    return p.read_text(encoding="utf-8-sig")


def load_rows(p):
    with p.open(encoding="utf-8-sig", newline="") as fp:
        return list(csv.reader(fp, delimiter="\t"))


def digest(b):
    return hashlib.sha256(b).hexdigest()


def documentation():
    expected = ['R%02d' % i for i in range(1, 206)]
    titles = {}
    for path, block in zip(('rules-001-060.md','rules-061-205.md'),(expected[:60],expected[60:])):
        page = text(ROOT/path)
        headings = re.findall(r'^### (R\d+)[ \t　]+([^\n]+)$', page, re.M)
        need(sorted(a for a,b in headings)==sorted(block),path+' missing/duplicate headings')
        need(sorted(re.findall(r'<a id="(r\d+)"></a>',page))==sorted(x.lower() for x in block),path+' anchors')
        titles.update(headings)
    idx = text(ROOT/'index.md')
    ids = re.findall(r'^\| \[(R\d+)\]\(',idx,re.M)
    need(ids==expected,'index order/IDs')
    rows = load_rows(HERE/'acceptance.tsv')
    need(len(rows[0])==14 and all(len(r)==14 for r in rows),'checklist columns')
    need([r[0] for r in rows[1:]]==expected,'checklist order or duplicate')
    raw = text(ROOT/'search.html')
    data = json.loads(raw.split('<script id="records" type="application/json">')[1].split('</script>')[0])
    need(len(data)==len(expected),'search record count')
    for row, info in zip(rows[1:],data):
        rid, title, batch, group, entry, guide, decision, check = row[:8]
        need(titles[rid].strip()==title and all(row[:8]) and row[11]=='未执行',rid+' fields')
        file = 'rules-001-060.md' if int(rid[1:]) <= 60 else 'rules-061-205.md'
        link = file+'#'+rid.lower()
        need(info==row[:8]+[link],rid+' search/checklist mismatch')
        need(('['+rid+']('+link+')') in idx, rid+' wrong rule anchor')
        part = text(ROOT/file).split('<a id="'+rid.lower()+'"></a>',1)[1].split('<a id=',1)[0]
        plain = re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',part).replace('**','')
        norm = lambda s: ' '.join(s.split())
        need(norm(decision) in norm(plain) and norm(check) in norm(plain),rid+' stale decision or acceptance')
        check_link(ROOT/'index.md',guide)
    links = 0
    for f in ROOT.rglob('*.md'):
        if '.git' in f.parts:
            continue
        s = text(f)
        need(s.count(chr(96)*3)%2==0, str(f)+' unclosed code block')
        for loc in re.findall(r'\]\(([^ )\n]+)\)', s):
            if loc.startswith('https://'):
                continue
            check_link(f,loc)
            links += 1
    cases = json.loads(text(HERE/'cases-01-60.json'))
    need(cases['用例数']==len(cases['用例'])==35,'legacy case count')
    memos = load_rows(HERE/'mementos.tsv')[1:]
    need(len(memos)==len(set(i[0] for i in memos))==35,'memento keys')
    need(len(set(i[2] for i in memos))==35,'memento ids')
    need(digest((ROOT/'screens/edge-study.mp4').read_bytes()) ==
         '9b4ad566bfca3937773540ce5d41db76082d59be5cbac9322053d363ffb7d0a1','selected movie differs')
    print('PASS 205 rules, 205 traceable acceptance rows, 205 searchable entries,',
          links,'relative links, 35 legacy examples, 35 memento keys, selected movie',flush=True)


def check_link(doc, link):
    link = urllib.parse.unquote(link)
    name, sep, anchor = link.partition('#')
    p = (doc.parent/name).resolve() if name else doc
    need(p.is_relative_to(ROOT) and p.is_file(),doc.name+' missing '+link)
    if sep:
        need('id="'+anchor+'"' in text(p),doc.name+' missing anchor '+link)


def package():
    manifest=ROOT/'SHA256SUMS.txt'
    if not manifest.exists():
        print('SKIP no manifest in this checkout')
        return
    rows=[l.split('  ',1) for l in text(manifest).splitlines() if l]
    names=[name for val,name in rows]
    need(len(names)==len(set(names)) and len(names)>35,'invalid manifest')
    for val,name in rows:
        path=(ROOT/name).resolve()
        need(path.is_relative_to(ROOT) and path.is_file(),name+' missing')
        need(digest(path.read_bytes())==val,'hash mismatch '+name)
    archive=ROOT/'DeepSeek-R001-205.zip'
    if archive.is_file():
        with zipfile.ZipFile(archive) as z:
            need(z.testzip() is None,'CRC error')
            need(sorted(z.namelist())==sorted(names+['SHA256SUMS.txt']),'archive contents')
            for name in z.namelist():
                need(z.read(name)==(ROOT/name).read_bytes(),name+' archive mismatch')
        print('PASS archive verified against checkout')
    print('PASS SHA-256',len(names),'files',flush=True)


if __name__ == '__main__':
    if sys.version_info < (3,10) or not __debug__ or sys.flags.optimize:
        raise SystemExit('Use standard Python 3.10+ without -O')
    documentation()
    package()
    for name in ['combat_contract.py','warehouse_contract.py','escrow_contract.py']:
        print('RUN',name,flush=True)
        subprocess.run([sys.executable,'-I','-B','-X','utf8',str(HERE/name)],check=True,timeout=120)
    print('PASS offline documentation and reference models only. No Minecraft session or game data tested.')
