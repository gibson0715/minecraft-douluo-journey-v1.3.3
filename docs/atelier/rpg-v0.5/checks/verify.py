"""Offline documentation, asset and navigational checks. Python 3.10+ stdlib."""
import csv, hashlib, json, re, sys, urllib.parse, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def need(ok, reason):
    if not ok:
        raise ValueError(str(reason))
def text(p):
    return p.read_text('utf-8-sig')
def data(p):
    return json.loads(text(p))
def sha(path):
    dig = hashlib.sha256()
    with path.open('rb') as f:
        for buf in iter(lambda: f.read(524288), b''):
            dig.update(buf)
    return dig.hexdigest()
def manifest(root):
    entries = set()
    for line in text(root/'SHA256SUMS.txt').splitlines():
        expected, key = line.split('  ', 1)
        path = (root/key).resolve()
        need(path.is_relative_to(root) and path.is_file() and key not in entries, key)
        need(sha(path) == expected, 'SHA-256 mismatch: '+key)
        entries.add(key)
    return len(entries)
def link(folder, ref):
    parts = urllib.parse.urlsplit(ref)
    if parts.scheme:
        need(parts.scheme in ('http','https'), ref)
        if 'D05-' in parts.path:
            need(ref in urls, ref)
        return
    if not parts.path:
        return
    path = (folder/urllib.parse.unquote(parts.path)).resolve()
    need(path.is_relative_to(ROOT.parent) and path.exists(), (folder,ref))
    if re.fullmatch(r'r\d+', parts.fragment):
        need('id="'+parts.fragment+'"' in text(path), 'broken anchor: '+ref)
def json_after(s, marker):
    return json.JSONDecoder().raw_decode(s.split(marker, 1)[1].lstrip())[0]

movies = data(ROOT/'clips/manifest.json')
urls = {r['url'] for r in movies}
need(len(movies)==len(urls)==32 and sum(r['hasAudio'] for r in movies)==11, 'video count')
need(sum(r['bundled'] for r in movies)==1, 'local movie')
audio = {r['scene']:r for r in data(ROOT/'checks/audio.json')}
need(len(audio)==10, 'audio count')
clipdoc = text(ROOT/'clips/README.md')
for m in movies:
    need(m['url'].endswith('/'+m['file']) and m['url'] in clipdoc, m['file'])
    need(abs(m['frames']/m['fps'] - m['seconds']) < .12, m['id'])
    if m['scene']:
        a = audio[m['scene']]
        need(a['original_aac_sha256']==a['public_aac_sha256'] and m['sha256']==a['sha256'], m['scene'])
    if m['bundled']:
        need(sha(ROOT/'clips'/m['file'])==m['sha256'], 'local video hash')
    if len(sys.argv)>1:
        need(sha(Path(sys.argv[1])/m['file'])==m['sha256'], m['file'])
print('PASS 32 video records, 11 soundtracks, 10 review matches'+(' and 32 downloaded files' if len(sys.argv)>1 else ''))
rows = data(ROOT/'requirements.json')
html = text(ROOT/'index.html')
need(rows == json_after(html, 'const rows='), 'portal entries')
films = json_after(html, ',movies=')
need(len(films)==32, 'portal movies')
for m,f in zip(movies, films):
    need(f['tag']==m['id'] and bool(f['local'])==m['bundled'], f['tag'])
    if not m['bundled']:
        need(f['url']==m['url'], f['tag'])
with (ROOT/'acceptance.tsv').open(encoding='utf-8-sig',newline='') as f:
    sheet = list(csv.reader(f,delimiter='\t'))
need(len(rows)==290 and len(sheet)==291, 'requirements')
need([r['id'] for r in rows] == ['R%02d'%i for i in range(1,291)],'order of requirements')
need(sum(r['chapter']=='v0.5' for r in rows)==85, 'new chapter')
for i,r in enumerate(rows,1):
    need(r['title'] and r['confirmed'] and r['check'], r['id'])
    need(sheet[i][0]==r['id'] and sheet[i][2]==r['title'] and len(sheet[i])==len(sheet[0]), 'TSV '+r['id'])
    need(sheet[i][-2]=='未执行', 'No in-game pass claim: '+r['id'])
    for k in ['doc','guide','play','also']:
        if r.get(k):link(ROOT,r[k])
    if r['tag']:
        need(r['tag'] in {m['id'] for m in movies}, r['tag'])
for md in ROOT.rglob('*.md'):
    for ref in re.findall(r'\]\(([^)\n]+)\)',text(md)):
        link(md.parent, ref)
for ref in re.findall(r'(?:href|src)="([^"\r\n]+)"', html.split('<script>')[0]):
    link(ROOT,ref)
print('PASS R01..R290, 85 new, acceptance table, embedded data, local links')
action = data(ROOT/'studio/catalog/actions.json')
need(len(action['rows'])==sum(action['counts'].values())==435, 'catalog count')
need(len({r['id'] for r in action['rows']})==435, 'duplicate action ID')
pages=data(ROOT/'duel/data/public-pages.json')
need(set(pages)==set(audio), 'scene names')
for key,record in pages.items():
    htmlfile=ROOT/'practice'/key/'index.html'
    need(sha(htmlfile)==record['sha256'] and htmlfile.stat().st_size==record['bytes'],key)
bank = list((ROOT/'duel/timbre/sounds').glob('*.wav'))
need(len(bank)==21, 'number of cues')
for cue in bank:
    with wave.open(str(cue)) as f:
        need(f.getframerate()==48000 and f.getnchannels()==1 and f.getnframes()>0,cue)
print('PASS 435 sources, 10 public pages, 21 mono cues at 48 kHz')
print('PASS SHA-256:',manifest(ROOT),'files including',manifest(ROOT/'duel'),'duel files')
print('Offline reference only. No Minecraft, server or gameplay data validated.')
