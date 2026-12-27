"""Secondary joints and silhouette details for the existing DLR2 boss rigs."""
from sculpt import *
from sovereign import loft

# Shape at the shoulder, mantle sweep, fabric length, trailing streamers.
# Distinct mantles for the prison champions, sea pillar guardians and phase changes.
LINES = {
    'hu_lie_na':('fur',.29,.54,3), 'xie_yue':('moon',.32,.38,2),
    'yan':('fire',.42,.40,3), 'gu_rong':('bone',.39,.48,2),
    'tang_san':('vine',.30,.58,3), 'tang_san_2':('plate',.39,.32,2),
    'tang_chen':('thorn',.36,.52,3),'tang_chen_2':('blade',.46,.63,3),
    'tang_hao':('plate',.48,.44,2), 'tangmen_trial':('bolt',.31,.33,2),
    'bo_sai_xi':('wave',.32,.77,3),'bi_dong':('lace',.34,.71,3),
    'bi_dong_2':('venom',.43,.43,2),'deep_sea_whale_2':('tide',.48,.67,3),
}
TRIAL_LINES = [
    ('thorn',.20,.25,1),('plate',.29,.34,2),('blade',.42,.61,3),
    ('moon',.34,.41,2),('lace',.32,.61,2),('thorn',.46,.58,3),
    ('blade',.33,.29,2),('venom',.29,.71,3),('plate',.46,.33,2),
    ('fire',.42,.50,3),None,('wave',.31,.44,2),('star',.36,.46,3),
    ('wave',.26,.73,3),('veil',.39,.61,2),('bolt',.35,.39,2),
    ('veil',.31,.77,3),('tide',.46,.53,3),('star',.37,.88,3),None]


def scale_plate(b,points,normal,body,trim,light):
    a,c,d,e=points
    mid=add(mul(add(a,d),.5),normal)
    for x,y,col in [(a,c,body),(c,d,tint(body,1.28)),(d,e,tint(body,.74)),(e,a,body)]:
        b.tri(col,x,y,mid)
    b.tri(trim,c,d,add(mul(c,.73),mul(mid,.27)))
    b.tri(light,a,mid,add(mul(a,.73),mul(c,.27)))
    b.tri(tint(body,.61),a,d,c)
    b.tri(tint(body,.58),a,e,d)


def human(r,j):
    from champions import PALETTE
    key=r.key
    if key.startswith('trial_'):
        from trials import COSTUME
        n=int(key[-2:])-1
        coat,dark,edge,hair,*_=COSTUME[n]
        light=BOOK['additional'][n]['scene']['tint']
        form,width,length,layers=TRIAL_LINES[n]
    else:
        coat,dark,edge,light,hair,*_=PALETTE[key]
        form,width,length,layers=LINES[key]
    if key not in ('tangmen_trial','deep_sea_whale_2'):
        # Close the exposed crown between swept bangs and long rear locks.
        j['head'].layers([tint(hair,.88),hair,tint(hair,1.13)],
            [(.217,.211,.182,0,-.019),(.303,.193,.16,0,.017),
             (.351,.129,.13,0,.024),(.377,.044,.061,0,.008)],10)
    # Shoulder guards are children of the upper arms; the hanging trains are on
    # the pelvis instead so a high overhead cut cannot pull cloth through the chest.
    for s in (-1,1):
        arm=j['arm'+str(s)]
        for k in range(layers):
            a=.08-.065*k
            x=width*(1-.11*k)
            height={'thorn':.36,'fire':.43,'blade':.32,'bolt':.21,'plate':.11,'fur':.16,
                    'wave':.065,'bone':.26,'tide':.22,'lace':.28,'star':.24}.get(form,.18)
            tip=(s*x,a+height-.039*k,-.129-.056*k)
            if form in ('moon','fur','wave','veil','vine','fire'):
                loft(arm,[(0,a,.11),(.12*s,a+.065,.101),(x*.79*s,a+height*.48,-.018),tip],
                    [.039,.073,.053,0],[dark,coat,edge if k==0 else light],.53,5,flare=True)
            else:
                scale_plate(arm,[(0,a+.035,.127),(.13*s,a+.07,.089),tip,
                        (.07*s,a-.108,-.104)],(.029*s,.047,.014),coat,edge,light)
                arm.rod(edge,(0,a+.035,.132),(.127*s,a+.067,.099),.012,.009,4)
            if k==0: arm.jewel(light,(.066*s,a+.048,.138),.027,.045,.019)
        belt=r.bone('train'+str(s),j['hip'],(.20*s,.014,-.096))
        for i in range(layers):
            reach=length*(1-.127*i)
            x=width*(.46+i*.33)
            d=.37+i*.052
            points=[(0,0,0),(.055*s,-.214*reach,-.077),(.68*x*s,-.59*reach,-d*.68),
                    (x*s,-reach,-d)]
            loft(belt,points,[.039,.068,.061,.002],[dark,coat,edge if i==0 else tint(coat,1.37)],.24,4,flare=True)
            belt.ribbon(light,[offset(p,z=.014) for p in points],[0,.009,.012,.001])
        # Bone ridges, fire spurs and small star clasps read distinctly at side view.
        cuff=j['hand'+str(s)]
        if form in ('bone','blade','venom','thorn','fire','bolt','plate','tide'):
            for k in range(2 if form=='bolt' else 3):
                y=-.24+.074*k
                scale_plate(cuff,[(0,y,.179),(.113*s,y+.06,.119),
                    ((.16+.028*k)*s,y+(.12 if form=='plate' else .208),-.018),
                    (.114*s,y-.015,-.015)],(.048*s,.026,.045),coat,edge,light)
        else:
            cuff.curve([edge,light],[(.071*s,-.08,.133),(.12*s,-.149,.124),(.02*s,-.26,.182)],
                       [.017,.011,.004],4)
            cuff.jewel(light,(.084*s,-.182,.158),.031,.068,.023)
        if form in ('wave','lace','star','fur','vine','veil','moon'):
            strand=r.bone('lock'+str(s),j['head'],(.187*s,.178,-.011))
            loft(strand,[(0,0,0),(.062*s,-.16,.063),(.081*s,-.37,.023),
                 (.123*s,-.39-length*.42,-.21)], [.04,.051,.034,0],
                 [tint(hair,1.22),hair,tint(hair,.74)],.53,5,flare=True)
            strand.jewel(edge,(.072*s,-.18,.098),.019,.034,.018)
    if key=='hu_lie_na': fox(r,j)
    if key=='deep_sea_whale_2': sovereign(r,j)
    if form=='bolt' and key=='tangmen_trial':
        for s in (-1,1):
            bow=r.bone('latch'+str(s),j['weapon'+str(s)],(0,.04,.31))
            for side in (-1,1):
                bow.curve([edge,dark],[(0,0,0),(.184*side,.03,.043),(.321*side,0,-.111)],[.041,.034,.008],5)
                bow.rod(light,(.321*side,0,-.11),(0,.008,-.19),.004,.004,3)


def fox(r,j):
    # The nine existing tail fans each get a separate loose, lagging tip and
    # three rose-gold brush strokes. Roots remain on the original hip sockets.
    for i in range(9):
        tail=j['tail'+str(i)]
        a=(i-4)*.373
        x,y=1.52*sin(a),1.46*cos(a)
        tip=r.bone('brush'+str(i),tail,(x*1.047,.972*y+.238,-.608))
        for k in (-1,0,1):
            shift=.071*k
            loft(tip,[(shift,.022,.071),(shift*1.48,.143,.159),
                  (shift*1.67-.094*x,.281,.214),(.109*k-.143*x,.438-.093*abs(k),.272-.045*k)],
                  [.041,.062,.036,.001],[0xBF5039,0xFFB565,0xFFE4BD],.52,5,flare=True)
        tail.ribbon(0xFFDFA7,[(.58*x,.29*y,-.56),(.82*x,.476*y+.05,-.613),
                 (.968*x,.848*y+.14,-.495),(1.047*x,.972*y+.242,-.426)],[0,.018,.031,0])
    for s in (-1,1):
        p=j['head']
        p.ribbon(0xAB3541,[(s*.108,.005,.25),(s*.154,-.014,.223),(s*.194,.008,.172)],[.003,.008,.001])
        p.curve(0xFFDA87,[(s*.117,.232,.208),(s*.204,.288,.121),(s*.305,.536,-.064)],[.014,.021,0],5)
        for k in range(3):
            p.jewel(0xFFCA87,(s*(.218+.022*k),.255+.051*k,.109-.021*k),.021,.043,.017)
        ring=j['weapon'+str(s)]
        for i in range(5):
            a=i*pi*.4
            ring.jewel(0xFFF5C5,(.15*cos(a),.15*sin(a),.052),.018,.023,.014)
        knot=r.bone('bell'+str(s),j['hand'+str(s)],(.067*s,-.22,.101))
        knot.rod(0xFFCC76,(0,0,0),(.082*s,-.17,.017),.012,.008,4)
        knot.bulb(0xE2AF66,(.082*s,-.17,.017),(.038,.039,.038),5)
        knot.jewel(0xFF8B91,(.082*s,-.236,.021),.017,.061,.019)

def sovereign(r,j):
    for s in (-1,1):
        # Paired dorsal sails recall the crowned whale, pinned behind the shoulders.
        p=r.bone('mantle'+str(s),j['spine'],(.25*s,.502,-.134))
        for k in range(4):
            h=.846-.216*k
            q=[(0,0,0),(.284*s,h*.56,-.179),((.424+.131*k)*s,h,-.47),
               ((.293+.069*k)*s,h*.36-.177,-.305)]
            scale_plate(p,q,(.093*s,.033,.121),0x413386,0xF1BD6F,0x37CEFA)
            p.curve([0x9D78F4,0x90E6FF],q[:3],[.051,.029,.002],5)
            p.jewel(0x37CEFA,(.289*s,h*.56,-.144),.022,.039,.021)
        # Thin revolving tide marks sit in front of each existing hammer socket.
        wheel=r.bone('tide'+str(s),j['socket'+str(s)],(0,0,.058))
        for i in range(8):
            a=i*pi/4
            q=[(r0*cos(a+f),r0*sin(a+f),z) for r0,f,z in
               ((.141,0,0),(.19,.21,.005),(.237,.36,0),(.196,.295,0))]
            wheel.quad(0x8EEFFF if i%2 else 0xF4CC82,*q)
            wheel.jewel(0xEAFCFF,q[1],.009,.016,.011)


def ocean(r,j):
    shade,edge,gem={
        'deep_sea_whale':(0x433384,0xB79CFF,0x6DEFFF),
        'trial_11':(0x0D283C,0xD5F3F4,0xEE5752),
        'trial_20':(0x45328A,0x9BB3FE,0xE6EAFF)
    }[r.key]
    body=j['spine']
    for s in (-1,1):
        vent=r.bone('gill'+str(s),body,(s*1.457,.165,1.984))
        for k in range(4):
            z=-k*.259
            scale_plate(vent,[(0,.25,z),(.173*s,.119,z-.062),(.242*s,-.09,z-.52),
                          (.046*s,-.541,z-.26)],(.11*s,.047,.003),shade,edge,gem)
            vent.curve([edge,gem],[(.032*s,.246,z),(.198*s,.051,z-.106),
                    (.245*s,-.089,z-.51)],[.025,.036,.004],5)
        # Tapered secondary fin rays follow the original flipper hinge.
        ray=r.bone('ray'+str(s),j['fin'+str(s)],(1.51*s,-.237,-.478))
        for k in range(3):
            tip=((2.42-k*.55)*s,-.184-.116*k,-1.36-.09*k)
            loft(ray,[(0,0,0),(.63*s,-.04,-.37-.124*k),tip],
                 [.105,.184,.001],[shade,edge if k==0 else gem],.32,5,vec=(0,1,0),flare=True)
        if r.key=='trial_11':
            for i in range(4):
                j['jaw'].rod(0xE3EEEE,(s*(1.29-.174*i),.22,1.18+.267*i),
                         (s*(1.32-.178*i),.67-.065*i,1.24+.26*i),.083,0,5)
        else:
            # Crown tips point aft, clear of the jaw and the scarred eye.
            for k in range(3):
                horn(body,[(s*(.31+.2*k),.72,2.79-.134*k),
                     (s*(.414+.216*k),1.076,2.537-.235*k),
                     (s*(.48+.246*k),1.457-.144*k,2.21-.246*k),
                     (s*(.51+.27*k),1.66-.16*k,1.45-.231*k)],shade,edge,.153)
                body.jewel(gem,(s*(.377+.223*k),1.04,2.634-.23*k),.066,.104,.044)
        fluke=j['fluke']
        for i in range(4):
            d=.29*i
            fluke.ribbon(gem,[(.16*s,.091,.083),((.63+d)*s,.341+.23*d,-.143-.199*i),
                           ((2.66-d)*s,.71-.19*d,-.81-.121*i)],[0,.031,.003])
        j['jaw'].ribbon(edge,[(0,-.148,2.29),(.79*s,-.236,2.128),(1.26*s,-.199,1.45)],
                     [.023,.062,.008])


def beast(r,j):
    if 'jaw' in j:
        ocean(r,j)
        return
    for s in (-1,1):
        if r.key=='titan_ape':
            p=r.bone('ridge'+str(s),j['spine'],(1.013*s,1.32,-.061))
            for k in range(4):
                scale_plate(p,[(0,.14,.51-.2*k),(.512*s,.18,.44-.23*k),
                        ((.57+.13*k)*s,.91-.11*k,-.113-.23*k),(.06*s,.071,-.174-.24*k)],
                        (.077*s,.23,.143),0x51424A,0x82665C,0xFFAA42)
                j['hand'+str(s)].jewel(0xFFAE4B,(-.53+.26*k,-1.23,1.386),.072,.121,.045)
        elif r.key=='ice_scorpion':
            p=r.bone('frost'+str(s),j['hand'+str(s)],(.21*s,.298,.36))
            for k in range(4):
                z=.235*k
                scale_plate(p,[(0,0,z),(.14*s,.14,z-.064),((.56-.085*k)*s,.57-.067*k,z+.11),
                         (-.11*s,.08,z+.22)],(.024*s,.091,.083),0x279BA3,0x8FFFE0,0xE6FFFF)
                p.rod(0xCFFFFA,(0,.18,z),((.56-.085*k)*s,.57-.067*k,z+.11),.027,.001,4)
            for i in range(6):
                j['tail'+str(i)].jewel(0x9EFFF4,(s*.192,.241,.153),.077,.155,.085)
        else:
            petals=r.key=='garden_guardian'
            tone=0xB5EA6A if petals else 0x66F8F7
            p=r.bone('mane'+str(s),j['head'],(.674*s,.343,.135))
            for k in range(5):
                loft(p,[(0,-.12*k,0),(.532*s,.087-.16*k,-.464),
                    ((1.036-.103*k)*s,.46-.298*k,-.826),((.98-.08*k)*s,.87-.39*k,-1.46)],
                    [.133,.168,.117,0],[0x4C8542 if petals else 0x234D81,
                    tone,0xF69041 if petals else 0xE8F9FF],.38,5,flare=True)
            if petals:
                for k in range(4):
                    j['head'].jewel(0xFFD367,(s*(.42+.211*k),.66+.097*k,.912-.212*k),.117,.21,.121)


def enrich(r):
    if getattr(r,'regalia',False):
        return
    j={p.name:p for p in r.parts}
    (human if 'hip' in j else beast)(r,j)
    r.regalia=True
    assert len(r.parts)<=160 and sum(len(p.faces) for p in r.parts)<=52000, r.key
