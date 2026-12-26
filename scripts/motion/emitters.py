"""Photon project catalogue. A score is the ordered accent, envelope, afterimage and residue for one move.
The trail geometry and collision remain independent files so an author cannot accidentally move a hit box.
"""
import json,math,re,sys
if __package__:
    from . import silhouettes as art
else:
    import silhouettes as art
from pathlib import Path
root=Path(__file__).resolve().parents[2]
src=root/'mod/src/main'
book=json.loads((src/'resources/assets/douluo/data/moves.json').read_text(encoding='utf8'))
combat=json.loads((src/'resources/data/douluoui/combat.json').read_text(encoding='utf8'))
scores=[
"LWES HWQF FFFL WLEL EWSF ALLW LHWE PLSE WLAF WEPH",
"AFSL WAAA WSAH HLAS PALW APAA WAHE AAWL FAPL APWS",
"LEES EHWQ QHEP FQEF QEEL LESW QEHW FLEL WQWE PHEQ",
"PLWS FHAW WHLA AEQL FFLS LLWA WPEL SWLE WASS FLWH",
"FFLS LSLF LFWQ WHFL FHAQ LLLF HPFS LWFL FFSH WLFH",
"FSLH QFWL LSHQ HHQW LHLS WQSL QHSL HFWS LLLH SHFP",
"QFLW QWHQ LQSA QFQH LAQS PQWF QHPS FFQF LWQA WQLH",
"LQQE QPEQ HQQW FFLQ QWHF EPSQ QPAW SSQH LSPQ PWEH",
"LFQA FFLA AFQF FSQA QFAS WFAL FLHA AFSF LFFA LFWA",
"LSQQ HQQP QQES FQSF QPWL QQFL QHQH SWQQ HQSF PHQW",
"AQFA ALLA WQQA HAQQ PQEE FFQA AWAL QHQL PAPQ FALW",
"QAPS QFSW LAFA FWAE EPWA QWAA PHQA SPAQ PWAS WAPL",
"LSQH FHSW HQWS PWLS LSHF FQHW HLSS PHWS SHQL WSHQ",
"QSQH HQQL WQSQ AQPH QPHS FSQW QQHP PHQS QWSH SHWQ",
"QSLP LPQS EWHQ FQSE QLQW WPQE HQES LSQP SSQW HPQW",
"WLQS HSQS FWLA FLWF SFQL HSWF PQHF LFLF FSWQ AWQF"
]
basic=[
"LWES LWFW FLEA EWWH","AALS FAAL WALS PWAA","QEFS ELQS FFQE EPQS","LWAS AWLS FLWS LWEH",
"LLSF LFFS FSFL WLFQ","HLQF FQHS WSHL QHLL","LFQQ FWQH LAQL WQQS","LSQE PEQE QLSQ QWSA",
"FLQF QFLS ALFS FSFL","QSFL FQQL QSQL HSQF","AQQL LSQA FAQQ AFWQ","LSAE FWQS AAQF WEQA",
"LHQS QSHW QHSS HQLW","SQHL FQSQ QQHS PHWQ","QLQS ELPS FQQW WHQP","LFQS QSFL FLLW WFLS"]
boss={
 "hu_lie_na":"HSQP EPQS FQEF QHSP","xie_yue":"FQFL FFSL SWFA WHFE","yan":"PEWS EWQL EFWE WPHE",
 "tang_san":"QWQA LALQ FFWL LSAP","gu_rong":"LLWE FFLQ WQAS QLAH","tang_hao":"FFFQ LWEH HPWH WLAW",
 "bo_sai_xi":"LPSF WPWQ LHWS PHWS","bi_dong":"HAQQ FQEA AFAL HAWQ LHSQ","tang_chen":"FLSE WHEA LFFE HLSW",
 "ice_scorpion":"LIQL IWIH IQSI IHPS","titan_ape":"WLQE EWLS WWLA PLWE","azure_bull_python":"WALS FAQF LAPA EPQQ",
 "deep_sea_whale":"PWHQ FPLW WQPP PHAP LFQP AIWH HWAP LPWW","tangmen_trial":"LLAS WEAL","garden_guardian":"PEQQ IAWE"}
mat={'P':'pearl','W':'wave','F':'foil','L':'lance','I':'flake','E':'ember','H':'halo','Q':'petal','A':'arc','S':'star'}
labels=dict(P='琉璃涡面',W='浪锋',F='弧刃',L='破空',I='六出晶花',E='火舌',H='刻印',Q='羽瓣',A='分叉电光',S='星芒')
all_recipes={}
def add(key,title,score,main,edge,power=1,spin=1,angle=0,signature=0,mode='area',life=13):
    items=[]
    def emit(label,ch,col,delay,duration,n,d,stretch=1,shape='point',view='face',dist=0,speed=0,turn=0,roll=0,lift=0,env='pulse',x=0,y=0,z=0,alpha=195,rot=0):
        argb=(col&0xffffff)+((alpha-256 if alpha>=128 else alpha)<<24)
        items.append(dict(label=('%02d '%(len(items)+1))+label+' · '+labels[ch],material=mat[ch],shape=shape,facing=view,
             delay=int(delay),life=max(2,int(duration)),count=n,spread=dist,speed=speed,size=round(d*power,4),stretch=stretch,
             spin=rot,turn=turn,lift=lift,roll=roll,color=argb,x=x,y=y,z=z,envelope=env))
    a,b,c,d=score
    sweeping=mode in ('扇','线','突','slash')
    sacred=mode in ('自','友','群','aura')
    charge=mode=='intro'
    t=3 if charge else 1
    n=min(4,max(1,1+int(power*1.5)))
    size=.79 if sweeping else 1.24
    arc=angle or ((signature*47)%151-75)
    if a=='P' or mode=='water':
        emit('凝核','P',main,0,life,1,1.52,rot=2*spin,env='swell',alpha=150)
        emit('内旋','Q',edge,1,life-2,6,.121,2.4,'sphere',dist=.24*power,turn=19*spin,env='swell',rot=6)
        emit('水镜','W',edge,life*.65,life*.6,1,2.48,.96,'point','wall',roll=-23,env='ring',alpha=124)
        emit('镜裂','F',main,life*.71,life*.53,4,.54,1.4,'circle',dist=.33*power,speed=.104,lift=.024,roll=33,rot=-6,alpha=179)
    elif a in 'LF':
        tilt=90 if mode in ('线','突') else arc
        emit('压锋',a,main,0,life*.58,1,.99 if a=='F' else .41,1.8 if a=='F' else 4.1,roll=tilt,env='crack')
        emit('留刃',a,edge,1,life*.51,1,.63 if a=='F' else .28,2.3 if a=='F' else 4.7,roll=tilt+6*spin,alpha=178,rot=-1.3*spin)
        if signature%3==1:emit('穿心',a,edge,2,5,1,.68,1.61,roll=tilt-41*spin,x=.071,alpha=149)
    elif a=='A':
        for j in (-1,1):emit('接引','A',main,t+j,5,1,.52,3.1,roll=arc+j*16,env='crack',alpha=220,x=.08*j)
        emit('回击','A',edge,t+4,4,1,.71,3.4,roll=arc+20,env='crack',alpha=231)
    elif a in 'EQI':
        emit('外卷',a,main,0,life,n+2,.36,1.17,'circle',dist=.18*power,turn=spin*16,speed=.043,roll=arc,lift=.037,env='pulse',rot=spin*6)
        emit('反旋',a,edge,t,life*.67,n,.23,.77,'sphere',dist=.19*power,turn=-spin*10,speed=.091,roll=-arc,lift=.026,rot=-7)
    else:
        emit('定调',a,edge,0,life*.82,1,1.43,view='face',env='pulse',rot=spin*3)
        emit('反撩',a,main,t,life,1,1.79,view='ground',env='ring',alpha=111,rot=spin*-4)
    if b in 'HW':
        emit('荡开',b,main,t,life,1,1.94,1,'point','ground',env='ring',alpha=161,y=-.39,rot=spin*1.2)
        emit('脉冲',b,edge,t+2,life*.77,1,1.35,1,'point','face',env='ring',alpha=80,rot=spin*-1.6)
    elif b in 'EIQP':
        emit('覆色',b,mid(main,edge),t,life*.87,n+1,.226,1.23,'sphere',dist=.36*power,speed=.062,turn=-12*spin,lift=.018,rot=6.4,alpha=179)
    else:
        emit('主击',b,edge,t,life*.52,1,1.18 if b=='S'else .41,1 if b=='S'else 3.1,roll=arc+37*spin,env='pulse',alpha=223)
    emit('回响',c,main,t+2,life*.82,n,.251,1.72 if c in 'FLA' else .94,'circle' if sacred or sweeping else 'sphere',
         dist=.28*power,turn=17*spin,lift=.049 if sacred else -.019,speed=.13 if sweeping else .076,roll=arc,rot=-2.6,alpha=175)
    emit('余烬' if d=='E' else '残光',d,edge,t+3,life,2+n,.114,1.35,'sphere',dist=.31*power,speed=.063,
         turn=spin*7,lift=.052 if charge else .021,env='tail',alpha=172,rot=4)
    if charge or power>=1.35:
        emit('低位拖尾','F',edge,3,life*.75,2,.39,2.99,'circle',dist=.48*power,speed=.017,turn=spin*11,alpha=129,rot=-2.3)
        emit('深色逆光','S',main,1,life*.87,3,.18,1,'circle',dist=.46*power,speed=.026,turn=-spin*8,alpha=136,lift=.066,rot=7)
    if mode=='water':
        for j in range(3):
            emit('剖层水盘','H',edge if j==1 else main,2+j*2,life-4,1,1.54+j*.32,.79,roll=33+j*61,rot=(4-3*j)*spin,alpha=78,env='swell')
        emit('排浪','W',edge,life*.78,13,1,3.8,view='ground',env='ring',alpha=133,y=-.723)
        emit('折射碎珠','P',edge,life*.69,11,8,.166,1.28,'sphere',dist=.72,speed=.167,lift=.054,alpha=147,rot=9)
    word=art.signs[key]
    figure,edgeStyle,plane,drift=word
    solid,sliceName,tiltName,tailName=art.explain(word)
    if mode!='water':
        # Two independent trajectories, one screen-space edge, two intersecting sheets
        # and a wake whose velocity follows the material. No persistent/simulated entities.
        glass={'V':'Q','T':'A','R':'H','N':'P','W':'L','M':'I','G':'F','U':'I','Y':'S','P':'Q','B':'L',
               'Z':'S','H':'L','F':'Q','C':'H','D':'Q','K':'F','I':'S','O':'H','Q':'F','E':'P','L':'A','A':'L','S':'E'}[figure]
        cut={'N':'Q','K':'F','V':'L','T':'W'}.get(edgeStyle,edgeStyle)
        chips=dict(D='I',P='P',F='Q',L='L',R='S',C='I',A='A',T='S',W='F',U='E',B='Q',S='F')[drift]
        n1=min(8,int(life*.42))
        dim=mode in ('slash','aura') or key.startswith('status/')
        nx=1 if power<.9 else 2
        emit(solid+'·前脊',glass,mid(main,edge),0,life*.69,2+nx,.172,1.57,'circle',dist=.24*power,turn=17*spin,lift=.016,roll=arc,rot=3.1,env='swell',alpha=124)
        emit(solid+'·背弧',a,edge,1,life*.81,2,.097,1.91,'sphere',dist=.35*power,turn=-13*spin,lift=-.013,roll=arc+79,rot=-4.8,env='pulse',alpha=139)
        width=1.47 if cut in 'WHIQS' else .48
        emit(sliceName+'·破面',cut,edge,1,life*.61,1,width,1.18 if width>1 else 3.35,roll=arc+14*spin,alpha=124 if dim else 161,env='crack',rot=-2.1*spin)
        emit(tiltName+'·近面',b,main,2,life*.72,1,1.23,1.29,'point','wall',roll=arc+55*spin,y=.083,z=.14,env='pulse',rot=4.5*spin,alpha=90)
        emit(tiltName+'·背面',cut if cut in 'WHF' else 'W',edge,3,life*.8,1,1.64,.86,'point','ground' if plane in 'XGHWR' else 'wall',
             roll=arc-48*spin,env='ring',y=-.26 if plane in 'XGW' else .16,z=-.14,rot=-3*spin,alpha=82)
        lift={'D':-.048,'B':.081,'T':-.066,'S':.019,'P':.032,'U':.076,'F':-.013}.get(drift,.009)
        emit(tailName+'·离心',chips,edge,n1,life*.84,3+nx,.105,1.8,'sphere' if drift not in 'WRB' else 'circle',
             dist=(.63 if drift=='R' else .31)*power,turn=spin*(18 if drift in 'BR' else 5),speed=-.065 if drift=='R' else .105,
             lift=lift,roll=arc,rot=-5,alpha=154,env='tail')
        emit(tailName+'·消散',d,main,n1+1,life*.68,2,.092,.87,'circle',dist=.47*power,turn=-spin*13,speed=.043,lift=.028,roll=-arc,rot=3,alpha=125,env='tail')
    assert key not in all_recipes
    assert max(a['delay']+a['life'] for a in items)<=64
    all_recipes[key]=dict(key=key,label=title,profile=word,stages=art.explain(word),layers=items)
def mid(c,d):
    return sum(((((c>>i)&255)+((d>>i)&255))//2)<<i for i in (0,8,16))
def build():
    for w in book['weapons']:
        wid=w['wid'];base,edge=[int(x[1:],16)for x in w['colors']]
        for s in w['skills']:
            i=s['slot'];angle=s['motion']['points'][-1]
            add('skill/%02d_%02d'%(wid,i),w['name']+' · '+s['name'],scores[wid-1].split()[i-1],int(s['emitter']['tint'][1:],16),edge,
                 (1.36 if i in (7,9,10) else .81+.053*i),1 if (wid+i)%2 else -1,max(-83,min(83,angle)),wid*10+i,s['geometry']['shape'],
                 max(9,min(21,s['emitter']['lifeTicks']+6)))
        for ix,style in enumerate(basic[wid-1].split()):
            add('basic/%02d_%02d'%(wid,ix+1),w['name']+' · 普攻 '+str(ix+1),style,base,edge,.64 if ix<3 else 1.03,1 if ix%2==0 else -1,(-21,38,-51,67)[ix],wid*4+ix,'slash',8 if ix<3 else 12)
    enemies=(src/'java/com/douluo/ui/BossPattern.java').read_text(encoding='utf8')
    for j,e in enumerate(combat['bosses']):
        k=e['id']
        color=int(re.search('Map.entry\\("'+k+'",new Identity\\(.*?0x([0-9a-fA-F]+)',enemies)[1],16)
        styles=boss[k].split()
        for i,s in enumerate(e['moves']):
            add('boss/%s_%02d'%(k,i+1),e['name']+' · '+s['name'],styles[i],color,mid(color,0xffffff),
                1.08+(.12*i if i<4 else .31),1 if i%2 else -1,(j*11+i*81)%160-80,i,s['geom']['shape'],12+2*(i%4))
        for part,style in [('intro',styles[-1]),('final',styles[0][::-1])]:
            add('boss/'+k+'_'+part,e['name']+(' · 亮相'if part=='intro'else' · 谢幕'),style,color,0xFFFBEE,1.4,
                 1 if part=='intro'else -1,26+j*19,j,'intro' if part=='intro'else 'aura',21)
        add('boss/'+k+'_basic',e['name']+' · 平击',styles[0][1:]+styles[0][:1],color,mid(color,0xFFFFFF),.73,-1,24,j,'slash',9)
        add('boss/'+k+'_domain',e['name']+' · '+e['domainName'],styles[1][::-1],color,0xffeddc,1.38,1,8,j,'area',16)
        if k in art.rituals:
            music={'deep_sea_whale':'PWHF','tang_san':'HWLF','tang_chen':'FFLW','bi_dong':'AQFL'}[k]
            add('boss/'+k+'_shift',e['name']+' · 二阶段',music,color,0xF5FAFF,1.45,-1,17,j,'intro',19)
    extra='FLQE LFSL WLFE FFSW PEEQ HLSA FLHW HPAQ WLLS AFQL PWWF WLLP SWPQ WWQS PQFL LAFS PWQS APWL HWWP PWHW'.split()
    for j,(e,score) in enumerate(zip(combat['additional'],extra,strict=True)):
        k=e['scene']['key'];color=e['scene']['tint'];edge=mid(color,0xFFF7F7)
        for part,label,word,strength,mode,length in [
            ('01',e['scene']['action'],score,1.1,e['geometry']['shape'],13),
            ('basic','平击',score[2:]+score[:2],.74,'slash',8),
            ('intro','亮相备选',score[1:]+score[0],1.24,'intro',14),
            ('final','退场',score[::-1],1.18,'aura',14)]:
            add('boss/'+k+'_'+part,e['name']+' · '+label,word,color,edge,strength,(1 if j%2==0 else -1),j*29,j,mode,length)
        if k=='trial_11':
            add('boss/'+k+'_domain',e['name']+' · 狂暴水龙卷','PWWA',color,edge,1.27,1,48,30,'area',16)
    for index,(code,title,score,color) in enumerate([
        ('water','渊心 · 潮汐裂镜','PWHF',0x339CF7),('burn','炽焰 · 热浪','EPEQ',0xFF5522),
        ('ice','霜缚 · 冰棱','IIWL',0x70C8FF),('slow','寒霜 · 凝滞','IWQS',0x98E7DE),
        ('toxin','蚀骨 · 蛇毒','QEHP',0x7CDE31),('deflect','弹刀 · 回响','LFSA',0x8EECFF),
        ('guard','招架 · 盾火','HFFS',0xFFE393),('parry','化劲 · 回锋','AFSL',0x5BB9FF),
        ('shatter','崩裂 · 破势','WWLF',0xFFD46A),('form','真身 · 七环','HHWS',0xFFDA74),
        ('evade','闪身 · 退影','FFQQ',0x96DEFF),('heal','愈合 · 续脉','QQWS',0x73F2AB),
        ('hit','刺中 · 点光','SLFS',0xFFB768),('ward','护身 · 余量','HPQS',0x4DEBD4),
        ('stun','眩晕 · 碎星','ASAA',0xEDCB71),('thunder','雷暴 · 飞电','AAWS',0x239BFF),
        ('mark','凝视 · 锁定','HHSL',0xD7BBFF),('tether','缠绕 · 牵引','QAQL',0x3ED4C6),
        ('execute','绝式 · 截锋','LSFH',0xFFF6B4),('mist','雾隐 · 消影','PEQS',0x957CC8)]):
        add('status/'+code,title,score,color,mid(0xffffff,color),1.65 if index==0 else 1.24 if index==18 else .92,
              1 if index%2 else -1,26+index*16,index,'water' if index==0 else 'aura',24 if not index else 11)
    for j,(name,score,tint,view) in enumerate([
        ('头骨 · 精神冲击','HSPI',0xAC98FF,'aura'), ('躯干骨 · 骨甲护盾','HIWS',0x58E1F0,'aura'),
        ('左臂骨 · 裂空爪','FLAF',0xF3C4F7,'slash'),('右臂骨 · 崩山拳','WELI',0xFFA152,'area'),
        ('左腿骨 · 疾影步','FSQF',0x9B9CFF,'slash'),('右腿骨 · 踏空','WQIP',0x78F4CC,'area')]):
        add('bone/'+str(j),name,score,tint,mid(tint,0xFFFFFF),.92+.08*(j%2),1 if j%2 else -1,
            (14,59,-48,-4,25,71)[j],41+j,view,(15,17,11,16,10,13)[j])
    assert set(all_recipes)==set(art.signs),set(art.signs)^set(all_recipes)
    assert len(set(r['profile'] for k,r in all_recipes.items() if k.startswith('skill/')))==160
    assert min(len(r['layers'])for r in all_recipes.values())>=11
    return list(all_recipes.values())
if __name__=='__main__':
    dst=Path(sys.argv[1]);dst.mkdir(parents=True,exist_ok=True)
    rows=build()
    (dst/'layers.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
    print('Projects',len(rows),'layers',sum(len(r['layers'])for r in rows),'peak particles',max(sum(p['count']for p in e['layers'])for e in rows))
