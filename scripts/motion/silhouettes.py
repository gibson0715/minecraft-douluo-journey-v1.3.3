"""Ordered art direction used by the Photon projects AND by the in-game particle renderer.

A word is four independent channels. The first animates a three-dimensional figure,
the second cuts it with a screen-facing edge, the third lays a second plane in the world,
and the last governs the velocity field after the cut. The water reference is special.
"""
from pathlib import Path
import json,re

#    hammer, crown, helix, dragon, bolt, feather, sun, claw, blade, fans, prism, halo,
#    vine, blossom, snake, silk, ghost, tide, frost, moth, mirror, comet, orbit, moon.
figures='HCDTLFSKBA IRVPEWGNUYMZOQ'.replace(' ','')
names='锤砧 脊冠 扭索 龙脊 雷树 羽翼 日轮 爪骨 剑脊 展扇 棱塔 天仪 藤心 重瓣 蛇环 织网 幽手 潮眼 冰簇 流萤 镜面 彗尾 星轨 缺月'.split()
assert len(set(figures))==len(figures)==len(names)
tips='FSLIEAHPQWNKVT'
caption='弦刃 星芒 刺线 冰晶 流火 裂电 天印 琉璃 落花 浪面 幽雾 爪痕 经纬 锤裂'.split()
# Downstroke and floor, several kinds of tilted scissoring, helix, vertical and inward folds.
planes='GXHVRSBCTWU'
sections='贴地 横裁 斜托 纵切 对旋 逆剪 双翼 天穹 贯穿 倒浪 内收'.split()
drifts='DPFLRCATWUBS'
tails='坠石 泡沫 飘羽 飞针 内卷 碎晶 跳弧 星雨 风切 上升 枝芽 消影'.split()
for a,b in ((tips,caption),(planes,sections),(drifts,tails)):
    assert len(set(a))==len(a)==len(b)
# One row per weapon. Do not derive these from slot rarity or ring years.
skills=['HTGD CIUC HFXW OTRC STXD TLCW HSCU ZTTD BTVL HTWC',
 'KAXA LASA TSRA CAUA TATW DLTA FARU ZAVT TLBC OACC',
 'ZETU FEWF FQUR SERP ZEWT BLTF FEBU CHBF SECU FEWT',
 'SLTW CHUC KHRU ZSWT KPCB KFSW KSCU RHRD CWWC KTVT',
 'BFXL BLTW BHRU AFGT SFHC ALTL BSCW HTVC QFSL BLVC',
 'BFVF FQBF SSHU CHBC BLSL AWWU FSCF RHGC FSVT IHTL',
 'VVRB YPSR PVSB DVGB YQCF VWTC VHUB VHRL AVGF PQCB',
 'ELTL ENBU CLGS EVRP EHUC WNHL EPRU MICC SLSL ENWT',
 'KLTL KFSL BFVW MNSF YFSS KVVW KFCU YNTS KLBW QFVW',
 'PLTL PHUF PHRF PQBF UIUC YQXT PSCF PLSL MIUC ASVT',
 'WVSB KLTU WNGU CHRC ENRU KLTS WVCB MPBS RHUR BFVT',
 'GNXW YNSF ZNTU MNBW GKVW CHVS GNGU YSRS GHGW GNVC',
 'ISTU ILTF IHBC RHGR AFVL YPRC ISCB IPRC SHUR IHSB',
 'PQTF PQUR YSBR FQXC CHUR MWUP PQCU OQRB PHGF PPWR',
 'YPUU EPRR TSTU PQRB FQBW SHRC IPCU ZSBL MICR OSGF',
 'QFGW YPUF KTSW QFXF MFTS SHBC WVUC ZFBT QWRP WVGB']
basics=['HFXD HTHD HWSW HTVD',
 'KFXA DLHA KASW TAVC',
 'ZLTU FEXF FQBU SEWF',
 'KFXW KFSL KLSW CHTC',
 'BFXW BLTL BFSW BFSF',
 'BFXF FQBF BLVL FSWF',
 'VVXB VQHL WVSL PVUB',
 'ELTL EFSW ENRP EPRL',
 'KLTL KFSL KFXF KLSC',
 'PLTL PQSL YLTW PQHF',
 'WVTL KLXL WVSW KWBC',
 'GFXS YNHS GNBL GNVC',
 'IPTL IHRC ISVU IHTC',
 'YQTF PQSF YPBW PHUR',
 'YSHU YPRC ILTL OHRB',
 'QFXF KTXW QFSW QFTF']
# Order is entrance, normal, domain, kill, optional second life and move list in combat.json.
cast={'hu_lie_na': 'YQBR KFSF YNGF QPBF YHUC ZERU KLBW MQSS',
 'xie_yue': 'QFBL QFXL QFSC BSVL QFTL AFSL QFBW QFRT',
 'yan': 'SEGU HETD HERC CTGD HETU HEWD SEGU HTVC',
 'tang_san': 'VVRB BLTL VHRB PHUL HTGC WVGC BLTA HTVD MSTR',
 'gu_rong': 'CHXC KFXC CIGD KICD CLTW KFSW ITRD OHVC',
 'tang_hao': 'HTGD HFXD OTGC HTVC HFTW ZTTD CHUC HWRD',
 'bo_sai_xi': 'NWRP NLTP NHTP MIWC NLTL NWSF IWHT NWCC',
 'bi_dong': 'WVSB KFSW WNGS WSTC EVSB WVGW EPRC KFXL WVCU WVXT',
 'tang_chen': 'BFVU BFSL OHGC BTVS HHUC BFSL HFTD QFXW HTGD',
 'ice_scorpion': 'UICU KIXC UIGC MIVC KITS UIWC SICC CPUR',
 'titan_ape': 'HTGD KTXD HTGD HWWD HTRD HFXD STWD HTVC',
 'azure_bull_python': 'TARC TLTS DAGU TAWC LATC KFXW TAVC ENBU',
 'deep_sea_whale': 'NWRC NFXP NWGP NWVC NWRP NWTC NWVL NWWP OHRC BFSC '
                   'UIXC HTRD TASL',
 'tangmen_trial': 'CHVL BLTL IHRL MTRC ALTL HETD',
 'garden_guardian': 'DPRU KFXC EVGB FEWC EPGU UISF'}
rituals={'deep_sea_whale','tang_chen','tang_san','bi_dong'}
# Spawn, normal, special and dispersal. Trial entrances are available to editors but
# are deliberately suppressed during quests that have their own timer/dialogue.
trial=['QFGW BFTW BFXL QFSL',
 'ZHTC BLTL BLVT BSHC',
 'CETU BFXW HTVD HSGD',
 'MFSC QFXL QFSL QSVF',
 'ENBU KFSW ENGP ZTGD',
 'CHRU BLTL BHTL GSVS',
 'BFUC QFSL BFHW BFTL',
 'MESU KLTU MVRC MPVC',
 'HHWD HFXW HTXC HSGD',
 'GNSU KFSL GNTL GNVS',
 'NWGP KFXP NWGD NWWP',
 'NHRP BLTP NWVP NPBW',
 'OSCT SSTW ZSWP NWCP',
 'RWBF NFSP DWRP QWUP',
 'GNWP KFSL ELTP GNVS',
 'BLTP KFXP BLTC ZLTW',
 'MPRP NFHS MWSR MIVC',
 'TAHR KLTA TATC TAWS',
 'NHCP NFXP NWUP NSCP',
 'NWCP HFXP HTWP NWRP']
status={'water': 'NWRP',
 'burn': 'SEBU',
 'ice': 'UIVC',
 'slow': 'UIGC',
 'toxin': 'ENRU',
 'deflect': 'BFTL',
 'guard': 'CHUC',
 'parry': 'BSSC',
 'shatter': 'ITVC',
 'form': 'OHCU',
 'evade': 'MFSS',
 'heal': 'PQUR',
 'hit': 'ZSTL',
 'ward': 'IHUC',
 'stun': 'OSRC',
 'thunder': 'LAVA',
 'mark': 'MHVC',
 'tether': 'WVRB',
 'execute': 'BLVC',
 'mist': 'YNUS'}
signs={}
def check(key,code):
    assert len(code)==4 and all(v in x for v,x in zip(code,(figures,tips,planes,drifts))), (key,code)
    assert key not in signs
    signs[key]=code
for w,(s,b) in enumerate(zip(skills,basics,strict=True),1):
    for prefix,seq,n in [('skill',s,10),('basic',b,4)]:
        words=seq.split()
        assert len(words)==n and len(set(words))==n, (w,seq)
        for i,word in enumerate(words,1):check(f'{prefix}/{w:02d}_{i:02d}',word)
for key,seq in cast.items():
    words=seq.split()
    tags=['intro','basic','domain','final']+(['shift']if key in rituals else [])
    tags+=[f'{m+1:02d}'for m in range(len(words)-len(tags))]
    for t,w in zip(tags,words,strict=True):check(f'boss/{key}_{t}',w)
for i,seq in enumerate(trial,1):
    for t,w in zip(('intro','basic','01','final'),seq.split(),strict=True):check(f'boss/trial_{i:02d}_{t}',w)
check('boss/trial_11_domain','NWGC')
for k,s in status.items():check('status/'+k,s)
for index,profile in enumerate(('MSCR','CHRC','KFSL','HTGD','MFWS','FWWF')):
    check('bone/'+str(index),profile)
def explain(code):
    return [arr[ref.index(c)] for arr,ref,c in zip((names,caption,sections,tails),(figures,tips,planes,drifts),code)]
def write():
    dest=Path(__file__).resolve().parents[2]/'mod/src/client/java/com/douluo/ui/client/EffectScore.java'
    rows=['package com.douluo.ui.client;', '', '// Generated from scripts/motion/silhouettes.py. No resource IO during combat.',
          'final class EffectScore {','    private EffectScore(){}',
          '    static String find(String name){','        return switch(name){']
    rows+=['            case "' + k + '" -> "' + v + '";' for k,v in sorted(signs.items())]
    rows+=['            default -> "OSXC";','        };','    }','}']
    dest.write_text(chr(10).join(rows)+chr(10),encoding='utf8')
if __name__=='__main__':
    write()
    print(len(signs),len(set(signs.values())))
