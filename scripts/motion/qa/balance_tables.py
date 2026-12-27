"""Generate the shareable reference rows. All damage columns describe one unguarded target."""
from pathlib import Path
from math import floor,log10
import json,csv
ROOT=Path(__file__).resolve().parents[3]
TABLE=json.loads((ROOT/'mod/src/main/resources/data/douluoui/combat.json').read_text('utf8'))
OUT=ROOT/'preview/作者资料'
DPS=TABLE['referenceDps']
RINGS=(9769,8769,9569,56791,98651,67531,98531)
def strength(y):
    if y<=0:return 0
    if y<100:return .02+.02*y/100
    if y<1000:return .04+.04*(y-100)/900
    if y<10000:return .08+.08*(y-1000)/9000
    if y<100000:return .16+.14*(y-10000)/90000
    return .30+.05*min(1,log10(y/100000))
def health(lv,rings=None):
    return 20+.30*lv+2.5*(min(9,(lv-1)//10) if rings is None else rings)
def armor(v):
    return min(.30,v/(80+v))
def incoming(lv,reference,pct,phase,rating=0,potion=0,skill=0,prot=0):
    scale=health(reference)*(1+.08*(phase-1))
    gear=(1-armor(.14*lv+rating))/(1-armor(.14*reference))
    return scale*pct*.01*gear*max(.60,(1-skill)*(1-potion))*max(.8,1-.0125*prot)
def geometry(g):
    return ' '.join([g['shape']]+[label+str(g[key]) for key,label in [
        ('length','长'),('reach','距离'),('radius','半径'),('halfWidth','半宽'),('angleDeg','全角°'),('jumpRadius','跳转')]
        if g.get(key,0)>0])
def save(name,head,rows):
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/name).open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f);w.writerow(head.split('|'))
        for row in rows:
            assert len(row)==len(head.split('|'))
            w.writerow([round(x,4) if isinstance(x,float)else x for x in row])
    print(name,len(rows))
def boss_rows():
    rows=[]
    for i,b in enumerate(TABLE['bosses']+TABLE['additional']):
        gate=b['gate'];level=gate or b['refLevel'];ref=b['refLevel']
        power=ref if i<13 else min(level,ref)
        num=b.get('minRings',min(9,(level-1)//10))
        hp=health(level,num)
        skills=b.get('moves')
        if skills is None:
            skills=[dict(key=b['scene']['key']+'_1',name=b['scene']['action'],pct=b['bigPct'],
                hits=1,intervalTicks=0,geom=b['geometry'],lockTicks=b['lockTicks'],cdTicks=b['cdTicks'])]
        entries=[dict(name='普通攻击',pct=b['basicPct'],hits=1,geom={'shape':'近','reach':b['reach']})]+skills
        for m in entries:
            hits=m['hits']
            pct=m['pct']
            phase=1 if b.get('scene',{}).get('key')=='trial_03'else 3
            args=level,power,pct,phase
            peak=incoming(*args)
            rows.append([b['name'],gate or '剧情开放',b['requires'],level,num,hp,b['hp'],m['name'],
                geometry(m['geom']),hits,m.get('intervalTicks',''),m.get('lockTicks',''),m.get('cdTicks',''),
                pct,incoming(level,power,pct,1),peak,peak/max(1,hits),100*peak/hp,
                incoming(*args,prot=16),incoming(*args,potion=.20,skill=.12),hp*.45])
            assert 0<=peak<=hp*.45
    return rows
def compare():
    rows=[]
    for e in TABLE['bosses'][:13]:
        if e['gate']>80 or e['minRings']>7:continue
        hp=health(80,7)
        for name,level in [('普通',e['refLevel']),('共鸣',80)]:
            bh=10*floor(e['hp']*DPS[level-1]/DPS[e['refLevel']-1]/10+.5)
            for action,pct in [('普通攻击',e['basicPct'])]+[(s['name'],s['pct'])for s in e['moves']]:
                x=incoming(80,level,pct,3)
                rows.append([e['name'],name,level,bh,hp,action,incoming(80,level,pct,1),x,100*x/hp,
                             incoming(80,level,pct,3,potion=.2),incoming(80,level,pct,3,prot=16),.45*hp])
    return rows
def main():
    save('战场伤害_35名对手.csv','对手|等级门槛|其他条件|测算等级|测算环数|裸生命|配置每条血量|动作|判定（格）|段数|段间隔刻|锁定刻|冷却刻|整招基准%|一阶段整招|高压整招|高压单段|占裸生命%|仅保护16级|仅抗性I及技能12%|滚动40刻直接伤害上限',boss_rows())
    comparison=compare()
    save('七杀剑80级_无魂骨.csv','对手|模式|参照等级|单人每条血量|玩家基础生命|动作|一阶段全中|高压全中|高压占比%|仅抗性I|仅保护16级|滚动40刻直接伤害上限',comparison)
    for row in comparison[:5]:print(row[0],row[5],round(row[6],3),round(row[7],3),round(row[8],2))
    print('7 rings multiplier excluding buffs',(1+sum(strength(y) for y in RINGS))*3)
if __name__=='__main__':main()
