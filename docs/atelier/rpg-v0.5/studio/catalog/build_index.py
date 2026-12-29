"""Build a static, local handoff. Python 3.10+, standard library only.
--project points to an already present checkout. This script never writes to it.
No argument rebuilds from the supplied projection instead of accessing a network.
"""
from pathlib import Path
import argparse, hashlib, json, csv, re, subprocess, io
HERE=Path(__file__).resolve().parent
def read(f):return f.read_text('utf-8-sig')
def write(f,s):f.write_text(s,encoding='utf8',newline='\n')
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def project(root):
    root=Path(root)
    src=root/'mod/src/main'
    main=src/'resources/data/douluoui/combat.json'
    j=src/'java/com/douluo/ui'
    files=[main]+[j/(n+'.java') for n in ['SpiritStyle','SoulBoneData','BasicAttacks','SkillCastController','BoneActions','CombatEvents','ElementSystem','BossBattle','ImpactEvents']]
    rev=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
    db=json.loads(read(main))
    sty=re.findall(r'new SpiritStyle\("([^"]+)",(\d+),"([^"]+)","([^"]+)","([^"]+)","([^"]+)".*?(0x[0-9A-F]+)\)',read(files[1]))
    assert len(sty)==len(db['weapons'])==16,'SpiritStyle order or declaration changed'
    bone=re.search(r'SKILL_NAMES\s*=\s*\{(.*?)\}',read(files[2]),re.S)
    bones=re.findall(r'"([^"]+)"',bone[1])
    assert len(bones)==6
    def pick(o,fields):return {n:o[n] for n in fields.split()}
    acts=[]
    for x in db['weapons']:
        i=x['wid'];s=sty[i-1]
        item=pick(x,'wid name role basic colors')
        item.update(meter=s[0],max=int(s[1]),basicNames=[*s[2:5],'普通重击',s[5]],accent=s[6])
        item['skills']=[pick(y,'id slot name damage echo geometry targetCap startupTicks secondaryPct effects')for y in x['skills']]
        acts.append(item)
    bosses=[]
    for x in db['bosses']:
        res=pick(x,'id name basicPct domainName domainPct')
        res['moves']=[pick(y,'key name pct hits geom effects')for y in x['moves']]
        bosses.append(res)
    trials=[{**pick(x,'id name basicPct bigPct geometry'),'scene':pick(x['scene'],'key title action tint color')}for x in db['additional']]
    return dict(revision=rev,sha256={f.name:digest(f)for f in files if f.is_file()},weapons=acts,bosses=bosses,trials=trials,bones=bones)
def readGroups(fn):
    out={}
    for l in read(HERE/fn).splitlines():
        if not l:continue
        if l.startswith('# '):
            k=l[2:];assert k not in out,k;out[k]=[]
        else:out[k].append(l.split(' ',1))
    return out
def nameMap(snapshot):
    return {**{v['id']:v['name'] for w in snapshot['weapons'] for v in w['skills']},
      **{str(w['wid'])+':'+str(i):nm for w in snapshot['weapons'] for i,nm in enumerate(w['basicNames'])},
      **{v['key']:v['name'] for b in snapshot['bosses'] for v in b['moves']},
      **{b['id']:b['domainName'] for b in snapshot['bosses']},
      **{v['scene']['key']:v['scene']['action'] for v in snapshot['trials']}}
def checksig(snapshot):
    return [list(nameMap(snapshot).items()),snapshot['bones'],[w['name'] for w in snapshot['bosses']],[x['name'] for x in snapshot['trials']]]
def loadData(projectRoot,compareRoot):
    fn=HERE/'facts.json'
    if not projectRoot:return json.loads(read(fn))
    a=project(projectRoot);b=project(compareRoot) if compareRoot else None
    if fn.exists():
        old=json.loads(read(fn))['base']
        assert checksig(a)==checksig(old),'Names, IDs or order changed. Re-align authored directions before building.'
    diff={}
    if b:
        assert checksig(a)==checksig(b),'Different rosters between checked snapshots'
        for w,v in zip(a['weapons'],b['weapons']):
            for x,y in zip(w['skills'],v['skills']):
                delta={k:y[k] for k in y if y[k]!=x[k]}
                if delta:diff[x['id']]=delta
        assert a['bosses']==b['bosses'] and a['trials']==b['trials'],'Re-check the boss table'
    res={'base':a,'comparison':None if b is None else {'revision':b['revision'],'sha256':b['sha256'],'skillsChanged':diff}}
    return res
def generate(meta):
    root=meta['base'];other=meta['comparison'];changes=(other or {}).get('skillsChanged',{})
    palette={k:dict(label=n,form=v,sound=s) for k,n,v,s in (l.split(' ') for l in read(HERE/'materials.txt').splitlines() if l)}
    records=[]
    def add(key,kind,owner,title,instruction,source,rule,ref,accent='',status='确认敌对有效接触',count=None):
        code,cue=instruction
        route=palette[code]
        records.append(dict(id=key,group=kind,owner=owner,name=title,kind=code,material=route['label'],cue=cue,finish=route['form'],sound=route['sound'],status=status,segments=count,accent=accent,main=source,diff=changes.get(key,{}),decision=rule,refs=ref))
    basicNames=['light1','light2','light3','heavy','finisher']
    refs='R209–213、R226、R229–238、R242–243'
    wg=readGroups('spirits.txt')
    for x in root['weapons']:
        wid=x['wid'];owner=x['name'];color='#'+x['accent'][2:];lines=wg[str(wid)+' '+owner]
        assert len(lines)==15 and len(x['skills'])==10
        for i,n in enumerate(x['basicNames']):
            key='w'+str(wid)+'.'+basicNames[i]
            rule=['命中后按实际接触侧起势','从前一段受力顺接，出刃后不再追修','依据目标姿势与实际受力收势','长按蓄力，松手固定方向，武魂资源未满','资源满时重击升级，凭确认结果结算资源'][i]
            link='R02–12、R226、R229、R232–243'
            if wid==5:
                rule=['肩侧扭、腹部弓、胸口退半步','仅暴击或本次破韧且可挑空的轻敌升约半格','预按或命中后约 5 刻内，挑空成功才加速。破韧优先翻身劈，暴击跳劈。着地撞伤只取最先一对，各扣自身最大生命 5%','未满剑意只出普通重击，长按松手定向','只撞极硬甲可侧闪争取一次补剑，0.6 秒侧闪，2 秒内起蓄，蓄满最多再留 0.5 秒'][i]
                link='R02–12、R163–178、R214–238、R242–243'
            elif wid==1:link='R02–12、R31、R54、R179–183、R229、R242–243'
            add(key,['普攻','普攻','普攻','普通重击','专属重击'][i],owner,n,lines[i],
                dict(wid=wid,step=min(4,i+1),charged=i==4,meter=x['meter'],limit=x['max'],basic=x['basic'],colors=x['colors']),rule,link,color)
        for i,y in enumerate(x['skills'],1):
            assert y['id']==f'w{wid}_s{i}' and y['slot']==i
            inst=lines[i+4];data=y['damage'];n=data['hits'];key=y['id']
            assert (n==0)==(inst[0]=='U'),(key,n,inst)
            rule='以逐目标实中为准，光轨、武魂虚像、余波不能补段。'
            if n==0:rule='本体无直伤。只有独立敌方事件允许产生击杀反馈。'
            if n>1:rule='只认各目标实际接受的段，终结后不追加。'
            if y['echo']>0:rule+=' 回响同目标并入时只录一次，另弹另录。'
            if data['dotPerSecond']>0:rule+=' 持续伤害另记来源与致命段。'
            link=refs
            if i==7:rule='仅第七环解锁真身。'+rule;link='R37–42、'+link
            if key=='w5_s2':
                rule='按 R199–205 覆盖旧表。第 8 刻起，20 格、全宽 3.6 格，扫到时按位置判定。五个有效目标依次 64、48、32、24、16。闪避不占名额，锁定不改序，极硬甲挡脊才碎剑。'
                link='R169–173、R198–213、R236–237、R242–243'
            if key=='w2_s5':
                rule='按目标逐次接触，穿透时各自收紧再放开，撞墙铺散。水里间接伤害不得重复计入直击者。甲缝引爆与漏电另记。'
                link='R43–45、R49、R184–197、R229、R238、R243'
            if key in ['w14_s8','w11_s9']:
                rule+=' 先确认保命是否生效，触发后不可按死亡退场。'
            if key=='w15_s5':rule+=' 仅实际获得飞行时舒翼，禁飞时不绘制飞行姿态。'
            if key=='w5_s6':rule+=' 同一目标同一次出招的实际刃面去重，不能用六段上限替代。'
            add(key,'魂技',owner,y['name'],inst,y,rule,link,color,'无直接伤害，看回响' if not n else '直接命中按实段',n)
            if y['echo']>0:
                add(key+'.echo','回响',owner,y['name']+' · 回响',('O','独立回响到敌方接点后短亮，取'+owner+'的辅色。'+('同目标并入时不另播。' if n else '本体不产生命中。')),
                    dict(source=key,echo=y['echo']),'初段核实真实目标。若有合并标记，即使日志有两个数字也不拆两击。','R229、R232–234、R242–243',color,'只接受未并入的敌方回响',1)
            if data['dotPerSecond']>0:
                elem='F' if wid==3 else 'V'
                add(key+'.tick','持续伤害',owner,y['name']+(' · 灼烧' if wid==3 else ' · 中毒'),(elem,'由实际跳伤处'+('炭化卷边，火星随热浪离开。' if wid==3 else '出现低伏毒色，边缘向下渗退。')),
                    dict(source=key,dotPerSecond=data['dotPerSecond'],dotSeconds=data['dotSeconds']),'只用本跳致命信息，原刀、爪、附魔暴击和破韧不得沿用。','R229、R238、R242–243',color,'只取独立有效跳伤')
    bg=readGroups('bosses.txt')
    for b in root['bosses']:
        k=b['id'];owner=b['name'];items=bg[k]
        assert len(items)==2+len(b['moves'])
        guard='玩家被击只走实际格挡、受击、击飞或倒地。禁止套普通敌人碎身。'
        link='R25–36、R229、R239–241'
        add('boss.'+k+'.basic','首领普攻',owner,'普攻',items[0],dict(bossId=k,basicPct=b['basicPct']),guard,link,status='首领攻击接触')
        add('boss.'+k+'.domain','首领领域',owner,b['domainName'],items[1],dict(bossId=k,domainPct=b['domainPct']),guard+' 领域伤害按实际脉冲。',link,status='领域实际生效')
        for i,y in enumerate(b['moves'],2):
            extra='';ref=link;count=y['hits']
            assert (not count)==(items[i][0]=='U'),y['name']
            if y['name']=='震地践踏':
                extra=' 需求改为内外两圈，每圈独立一次，间隔约 1.2 秒。连吃第二下为 75%，18+13.5=31.5。'
                ref='R54–72'
            elif y['name']=='冰皇震爆':
                extra=' 重冻最长约 4 秒。按 5 次，或队友轻击 3 次或重击 1 次解冻，后续减伤 65%。'
                ref='R46–48、R51–52'
            elif y['name']=='双锤坠海':
                extra=' 第一锤任一玩家完美格挡使第二锤锁在原目标原处。最终轮裂痕按单人和多人分流。'
                ref='R97–115、R126–131'
            elif k=='deep_sea_whale':ref='R73–138、R165、R173–197'
            elif k=='tang_hao':ref='R54–58'
            elif k=='hu_lie_na':ref='R17–24、R239–241'
            add('boss.'+y['key'],'首领招式',owner,y['name'],items[i],y,
                (guard if count else '只激活自身防护，破的是护层。')+extra,ref,status='按首领段判定' if count else '零伤害防护',count=count)
    tr=[x.split(' ') for x in read(HERE/'trials.txt').splitlines() if x]
    assert len(tr)==len(root['trials'])
    for data,(k,typ,cue,typ2,cue2) in zip(root['trials'],tr):
        scene=data['scene'];assert k==scene['key']
        tint='#'+format(scene['tint'],'06X')
        for pat,group,title,mv in [('basic','试炼普攻','普攻',(typ,cue)),('move','试炼招式',scene['action'],(typ2,cue2))]:
            add(k+'.'+pat,group,data['name'],title,mv,data,'按场景真实命中采样，玩家与剧情目标使用各自受击分支，不照搬普通敌人终结。','R25–36、R229、R239–241',tint,'场景实际事件')
    al=[x.split(' ')for x in read(HERE/'bones.txt').splitlines() if x]
    assert len(al)==len(root['bones'])
    for i,(typ,nm,cue) in enumerate(al):
        assert nm==root['bones'][i]
        add('bone.'+str(i),'魂骨','魂骨',nm,(typ,cue),dict(part=i),
            '保留魂骨部位和品质。'+('没有伤害事件。' if i in [1,4] else '有效接触后再触发，不借用武魂普攻槽。'),
            'R209–213、R229、R232–243','#FFDE9B','无直接伤害' if typ=='U' else '单独魂骨来源')
    assert len(records)==len({r['id'] for r in records})
    assert len({r['cue']for r in records[:298] if r['group'] not in ['回响','持续伤害']})==240
    from collections import Counter
    counts=dict(Counter(r['group'] for r in records))
    return {'schema':'contact-cues/0.5','main':root['revision'],'compare':(other or {}).get('revision'),'counts':counts,'rows':records}
def export(meta,res):
    write(HERE/'facts.json',compact(meta)+'\n')
    write(HERE/'actions.json',json.dumps(res,ensure_ascii=False,indent=1)+'\n')
    out=io.StringIO();tsv=csv.writer(out,delimiter='\t',lineterminator='\n')
    tsv.writerow(['唯一动作键','动作分类','武魂或施放者','名称','接触类型','主表段数','触发前提','单招演出建议','通用收尾建议','声音建议','规则与反例','需求号','色彩参考','主表来源字段','试验树差异'])
    for r in res['rows']:
        tsv.writerow([r[k] for k in ['id','group','owner','name','material','segments','status','cue','finish','sound','decision','refs','accent']]+[compact(r['main']),compact(r['diff']) if r['diff'] else ''])
    write(HERE/'actions.tsv','\ufeff'+out.getvalue())
    template=HERE/'index.src.html'
    if template.exists():
        write(HERE/'index.html',read(template).replace('/*CATALOG*/',compact(res).replace('<','\\u003c')))
    print(len(res['rows']),res['counts'],flush=True)
if __name__=='__main__':
    par=argparse.ArgumentParser()
    par.add_argument('--project',type=Path);par.add_argument('--comparison',type=Path)
    args=par.parse_args()
    meta=loadData(args.project,args.comparison)
    export(meta,generate(meta))
