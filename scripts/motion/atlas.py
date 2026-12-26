"""Build the offline combat reference and CSV tables from the mod. No network or pip packages needed."""
from pathlib import Path
import json, csv, re, argparse, ast, shutil
if __package__:
    from . import silhouettes as projections
else:
    import silhouettes as projections
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ASSETS=ROOT/'mod/src/main/resources'
JAVA=ROOT/'mod/src/main/java/com/douluo/ui'
def load(p):return json.loads(p.read_text(encoding='utf8'))
def clean(d,keys):return {k:d[k] for k in keys.split() if k in d}
def code(name):return (JAVA/(name+'.java')).read_text('utf8')
def whole(s):
    d=s['damage']
    return d['perHit']*d['hits']+d['dotPerSecond']*d['dotSeconds']+s['echo']
def packed():
    book=load(ASSETS/'data/douluoui/combat.json')
    art=load(ASSETS/'assets/douluo/data/moves.json')
    book['chapters']=art['chapters']
    styles=re.findall(r'new SpiritStyle\("(.+?)",(\d+),"(.+?)","(.+?)","(.+?)","(.+?)","([^"]+)",(\d+),(\d+),0x([a-fA-F0-9]{6})\)',code('SpiritStyle'))
    assert len(styles)==16
    for w,ac,st in zip(book['weapons'],art['weapons'],styles,strict=True):
        assert w['wid']==ac['wid'] and w['name']==ac['name']
        w.update(clean(ac,'idlePose idle form rig adaptation prop chapters manifest'))
        w['meter'],w['limit'],*_=st
        w['chain']=st[2:6]; w['lesson']=st[6]; w['wind']=int(st[7]); w['arc']=int(st[8])
        for s,a in zip(w['skills'],ac['skills'],strict=True):
            assert a['id']==s['id'] and a['name']==s['name']
            s.update(clean(a,'poses body fx feedback prop audio ticks lore animKey'))
            s['emitter']=clean(a['emitter'],'origin trajectory')
            s['base']=whole(s)
            s['composition']=projections.explain(projections.signs[f"skill/{w['wid']:02d}_{s['slot']:02d}"])
            assert len(s['body'])==3 and len(s["poses"])==3
    ids=dict()
    for parts in re.findall(r'Map.entry\("([^"]+)",new Identity\((\d+),"([^"]+)","([^"]+)","(\w+)",0x(\w+),(\d+),"([^"]+)"\)',code('BossPattern')):
        k,num,title,motif,color,tint,intro,counters=parts
        ids[k]=dict(number=int(num),title=title,motif=motif,color=color,tint=int(tint,16),intro=int(intro),counters=counters)
    assert len(ids)==15
    rites={}
    for row in re.findall(r'"(\w+)",new EncounterPhase\(Rite\.\w+,"(.+?)","(.+?)","(.+?)",\s*"(.+?)",(\d+),0x\w+,(\d+)\)',code('EncounterPhase')):
        k,first,second,prompt,task,pct,ticks=row
        rites[k]=dict(first=first,second=second,prompt=prompt,task=task,pct=int(pct),ticks=int(ticks))
    assert len(rites)==4
    medals=[]
    parsed=ast.parse((HERE/'honors.py').read_text('utf8'))
    for node in parsed.body:
        if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name):
            if node.targets[0].id=='pieces':medals.extend(p[1] for p in ast.literal_eval(node.value))
            if node.targets[0].id=='trial_pieces':medals.extend(p[0] for p in ast.literal_eval(node.value))
    assert len(medals)==35
    for enemy in book['bosses']:
        k=enemy['id']
        enemy.update(scene=ids[k],rite=rites.get(k))
    for q in book.pop('additional'):
        sc=q['scene'];key=sc['key'];orca=key=='trial_11'
        g=q['geometry']
        attack=dict(name=sc['action'],key=key+'_1',pct=q['bigPct'],geom=g,lockTicks=q['lockTicks'],endLagTicks=sc['endLag'],
                    hits=1,intervalTicks=0,cdTicks=q['cdTicks'],effects=q['notes'],startRange=g.get("reach",g.get("radius",g.get("length"))),
                    totalTicks=q['lockTicks']+sc['endLag'])
        q.update(path=q['id'],id=key,speed=sc['speed'],moves=[attack],domainName='狂暴水龙卷' if orca else '',
                 domainRadius=8 if orca else 0,domainEffect='内圈 2.5 格安全' if orca else '',domainPct=5.5 if orca else 0)
        book['bosses'].append(q)
    for b in book['bosses']:
        assert len(b['moves'])==len(b['scene']['color'])
        b['medal']=medals[b['scene']['number']-1]
        for i,m in enumerate(b['moves']):
            m['kind']=b['scene']['color'][i]
            m['composition']=projections.explain(projections.signs[f"boss/{b['id']}_{i+1:02d}"])
    assert len(book['bosses'])==35 and sum(len(b['moves'])for b in book['bosses'])==81
    return book

def ranges(g):
    k=g['shape']
    if k in ('线','突'):return ('直线' if k=='线'else'突进')+f" {g['length']:g} 格 / 半宽 {g['halfWidth']:g}"
    if k in ('点','友'):return ('定点'if k=='点'else'友方')+f" {g['reach']:g} 格 / 半径 {g.get('radius',0):g}"
    if k=='扇':return f"扇形 {g['radius']:g} 格 / {g['angleDeg']:g}°"
    if k=='锁':return f"锁定 {g['reach']:g} 格"
    if k=='链':return f"首跳 {g['reach']:g} 格 / 跳半径 {g['jumpRadius']:g}"
    if k in ('身','群'):return ('自身' if k=='身'else'群体')+f" 半径 {g['radius']:g} 格"
    return '自身'

def export(p,book):
    def save(name,rows):
        with (p/name).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(rows)
    skills=[['武魂','编号','魂技','每段基础','直接段数','段间隔_刻','持续每秒','持续秒','回响','主目标全中基础','范围','最多目标','次目标百分比','魂力消耗','冷却_秒','前摇_刻','附加效果','标识']]
    motion=[['武魂','编号','魂技','起手','发力','收势','发射点','走向','粒子设计','命中反馈设计','声音方向','原著与改编','动作名','立体主体','破面','倾转','余波']]
    basic=[['武魂','定位','普攻基础','攻击间隔_刻','普攻距离','普攻一','普攻二','普攻三','重击','资源','上限','机制','真身显化方向']]
    for w in book['weapons']:
        b=w['basic']
        basic.append([w['name'],w['role'],b['base'],b['ticks'],b['reach'],*w['chain'],w['meter'],w['limit'],w['lesson'],w['form']])
        for s in w['skills']:
            d=s['damage'];title=[w['name'],s['slot'],s['name']]
            skills.append(title+[d['perHit'],d['hits'],d['intervalTicks'],d['dotPerSecond'],d['dotSeconds'],s['echo'],s['base'],ranges(s['geometry']),s['targetCap'],s['secondaryPct'],s['mp'],s['cdTicks']/20,s['startupTicks'],s['effects'],s['id']])
            motion.append(title+[' · '.join(t) for t in zip(s['poses'],s['body'])]+[s['emitter']['origin'],s['emitter']['trajectory'],s['fx'],s['feedback'],s['audio'],s['lore'],s['animKey'],*s['composition']])
    bosses=[['战斗','入口等级','进场条件','参考级','参考总生命','目标秒_设计值','普攻百分比','普攻距离','领域','领域半径','每次领域百分比','阶段分配','互动','应对','首胜纪念','场次标识']]
    attacks=[['首领','招式','颜色','基础生命百分比_总','段数','间隔_刻','发动距离','判定','锁向前摇_刻','后摇_刻','冷却_秒','附加效果','限定','招式标识','立体主体','破面','倾转','余波']]
    for b in book['bosses']:
        ph=b.get("rite"); survival=b.get("survival")
        bosses.append([b['name'],b.get('gate')or'进度门槛',b['requires'],b['refLevel'],'生存制' if survival else b['hp'],b['targetSeconds'],b['basicPct'],b['reach'],b['domainName'],b['domainRadius'],b['domainPct'],
                       f"{ph['pct']}% / {100-ph['pct']}%" if ph else '—',ph['task']if ph else b['notes'],b['scene']['counters'],b['medal'],b['id']])
        for m in b['moves']:
            attacks.append([b['name'],m['name'],dict(B='蓝',R='红',Y='黄',N='护体')[m['kind']],m['pct'],m['hits'],m['intervalTicks'],m['startRange'],ranges(m['geom']),m['lockTicks'],m['endLagTicks'],m['cdTicks']/20,m['effects'],'狂暴' if m.get('rageOnly')else '',m['key'],*m['composition']])
    for n,tab in [('01_魂技与判定_160.csv',skills),('02_动作与演出_160.csv',motion),('03_普攻与资源_16.csv',basic),('04_首领与试炼_35.csv',bosses),('05_首领招式_81.csv',attacks),('06_分级基准_99.csv',[['等级','每秒基准输出']]+[[i+1,x] for i,x in enumerate(book['referenceDps'])])]:
        assert len(set(map(len,tab)))==1,n
        save(n,tab)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('folder',type=Path)
    args=ap.parse_args()
    folder=args.folder;folder.mkdir(exist_ok=True,parents=True)
    art=packed()
    export(folder,art)
    art['csv']={f.name:f.read_bytes().decode('utf-8-sig')for f in sorted(folder.glob('0[1-6]_*.csv'))}
    page=HERE/'atlas'
    for note in page.glob('*.md'):shutil.copyfile(note,folder/note.name)
    html=(page/'index.html').read_text(encoding='utf8')
    html=html.replace('/*INLINE_CSS*/',(page/'reader.css').read_text(encoding='utf8')).replace('/*INLINE_JS*/',(page/'reader.js').read_text(encoding='utf8'))
    html=html.replace('__INLINE_DATA__',json.dumps(art,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    (folder/'魂师战录.html').write_text(html,encoding='utf8')
    print('Offline atlas',len(html),'characters')
if __name__=='__main__':main()
