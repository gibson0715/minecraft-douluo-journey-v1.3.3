"""Plate, garment, face, hair and signature props in a common articulated frame."""
from sculpt import *
# Tunic, shadow, trim, gem, hair, complexion, height multiplier, cut.
PALETTE={
'deep_sea_whale_2':(0x4B3290,0x231840,0x9683FC,0x56F4FE,0x153675,0xB68B85,1.53,'king'),
'hu_lie_na':(0x972841,0x341C2B,0xE2AF66,0xFFA2BD,0xBB6438,0xEEBE9C,1.03,'mantle'),
'xie_yue':(0x30314A,0x181A2C,0xB1A7B1,0xFF5350,0x67283B,0xDCA882,1.08,'duel'),
'yan':(0x702637,0x32202A,0xD4552A,0xFFBE40,0xCD4424,0xAE7159,1.23,'king'),
'gu_rong':(0x292D46,0x15162C,0xCCCBBA,0x92D6EB,0xAFBAC6,0xB18F78,1.21,'king'),
'bo_sai_xi':(0x347BA2,0x222F5D,0xF4D78B,0x87FFFF,0xC8DCE9,0xE2B59E,1.14,'gown'),
'tang_chen':(0x6C2435,0x271D2E,0xCE8A61,0xFF4945,0xD1B6A4,0xB6886D,1.19,'king'),
'tang_chen_2':(0x963038,0x2D1822,0xFFD895,0xFF9D62,0xD8D3C2,0xCA9171,1.25,'king'),
'tang_san':(0x234884,0x112345,0xDCB86B,0x62EAF1,0x194386,0xE1B395,1.10,'duel'),
'tang_san_2':(0x21386B,0x11182C,0xF3CD80,0x9882FF,0x164886,0xE1B395,1.14,'duel'),
'bi_dong':(0x652E76,0x301C49,0xCEA35D,0xD78BFF,0xB483A9,0xEBC0AA,1.10,'gown'),
'bi_dong_2':(0x402857,0x1D1328,0x9765AD,0x8FF6BB,0xAC6D98,0xD7A391,1.16,'gown'),
'tang_hao':(0x684032,0x2D2329,0xA88151,0xFF8835,0x372529,0xB37D5C,1.22,'king'),
'tangmen_trial':(0x806146,0x323036,0xCFAB54,0x52ECFF,0x60432F,0x957044,1.08,'duel')
}
def head(r,chest,key):
    coat,shadow,gold,gem,hair,skin,_,cut=PALETTE[key]
    p=r.bone('head',chest,(0,.805,.018))
    female=cut in ('mantle','gown')
    robot=key=='tangmen_trial'
    w=.22 if female else .247
    p.layers(skin,[(-.189,w*.48,.105,0,.07),(-.127,w*.76,.172,0,.045),(.021,w,.215,0,.036),
                   (.208,w,.213,0,.013),(.295,w*.78,.174),(.347,w*.37,.088)],10)
    p.bulb(hair,(0,.156,-.067),(w*1.18,.231,.215))
    if robot:
        p.box(shadow,(0,.056,.182),(.44,.286,.17))
        p.ring(gold,(0,.078,.273),.128,.04,9)
        p.jewel(gem,(0,.082,.296),.06,.092,.033)
        p.rod(gold,(0,.32,0),(0,.43,0),.16,.053,8)
        return
    brow=tint(hair,.45)
    for s in (-1,1):
        # Layered eye and brow planes, with a subtle cheek shadow.
        eye=[(.035,.052,.251),(.139,.076,.227),(.165,.056,.213),(.103,.022,.242),(.05,.023,.247)]
        p.fan(0xFFEDDE,[mirror(q,s)for q in eye],(.098*s,.046,.253))
        p.box(tint(gem,.61),(.094*s,.043,.253),(.051,.061,.008))
        p.box(0x211933,(.09*s,.047,.259),(.023,.043,.006))
        p.box(0xFFF3E8,(.095*s,.062,.263),(.014,.014,.005))
        p.ribbon(brow,[mirror(q,s) for q in [(.031,.059,.256),(.106,.078,.251),(.151,.078,.231),(.193,.109,.195)]],[.006,.013,.012,.001])
        p.ribbon(brow,[mirror(q,s)for q in [(.026,.102,.253),(.108,.139,.247),(.18,.147,.186)]],[.011,.02 if not female else .013,.001])
        p.tri(tint(skin,.83),(.168*s,.006,.197),(.132*s,-.019,.231),(.185*s,-.062,.179))
        p.bulb(tint(skin,.91),(w*.94*s,.034,.039),(.051,.091,.062),6)
        if female:p.jewel(gold,(s*.228,-.059,.077),.031,.079,.031)
        # Individual side locks and asymmetric fringe.
        for i in range(3):
            x=(w*.83+i*.022)*s
            p.curve([hair,tint(hair,.84)],[(s*.12,.317,0),(x,.17,.09-i*.044),(x+s*.024,-.021,.081-i*.066),
                    (x+s*.009,-.225-.095*i,.135-i*.084)],[.092,.077,.049,.001],5)
        for i in range(3):
            x=(.068+i*.064)*s
            p.rod(tint(hair,1.03+i*.056),(.04*s,.302,.123),(x,.15+i*.006,.213-i*.032),.093,.049,6)
            p.rod(hair,(x,.176,.212-i*.036),(x+.052*s,.058+.031*i+(.048 if s==1 else 0),.243-i*.028),.052,0,5)
    p.tri(tint(skin,.8),(-.024,-.04,.234),(.028,-.04,.234),(0,-.03,.275))
    p.tri(tint(skin,1.06),(-.02,-.034,.236),(0,.08,.25),(0,-.03,.275))
    p.ribbon(0x9F4850 if female else tint(skin,.58),[(-.061,-.085,.214),(0,-.092,.226),(.059,-.084,.215)],[.001,.011,.001])
    if key.startswith('tang_chen') or key in ('tang_hao','gu_rong','deep_sea_whale_2'):
        for s in (-1,1):
            p.curve(hair,[(s*.038,-.059,.231),(s*.103,-.093,.212),(s*.142,-.153,.181)],[.016,.024,.004],4)
            p.rod(tint(hair,.74),(s*.08,-.154,.147),(s*.019,-(.24 if key=='tang_hao' else .29),.127),.08,.009,6)
    # Multilayered hair follows independent joints, allowing a sweeping follow-through.
    q=r.bone('hair',p,(0,.124,-.134))
    if key not in ('xie_yue','yan','tang_hao'):
        for i in range(-4,5):
            x=i*.05
            h=.65+.4*cos(i*.91)**2 if (female or key=='deep_sea_whale_2' or 'tang_san' in key)else .46
            q.curve([tint(hair,1.09+.114*cos(i)),hair,tint(hair,.89)],[(x,.11,.004),(x*1.31,-.22,-.131),(x*1.48,-h*.72,-.22),
                    (x*1.68+.05*sin(i),-h,-.37-.11*cos(i))],[.083,.094,.065,.002])
    else:
        for i in range(11):
            a=i*2.39996
            p.rod(tint(hair,1.12+.19*cos(i)),(.159*cos(a),.24,.15*sin(a)),(.33*cos(a),.365+.12*(i%3)/2,.34*sin(a)-.11),.14,0,5)
    if key=='hu_lie_na':
        for s in (-1,1):
            v=[(s*.07,.28,-.018),(s*.335,.596,-.098),(s*.297,.16,.036)]
            p.fan(hair,v,(s*.22,.34,.1));p.fan(tint(hair,.58),v[::-1],(s*.22,.34,-.157))
            p.tri(0xFFB991,(s*.14,.29,.054),(s*.321,.523,-.03),(s*.27,.237,.094))
        p.jewel(gold,(0,.169,.255),.038,.061,.021)
    elif key in ('bo_sai_xi','bi_dong','bi_dong_2','deep_sea_whale_2','tang_chen_2'):
        p.layers([shadow,gold],[(.205,w*1.26,.25),(.289,w*1.24,.24),(.319,w*1.29,.248)],10)
        for i in range(-3,4):
            a=i*.43
            x=.289*sin(a);z=.233*cos(a)
            h=.565+.16*cos(i*pi*.63) if female else .443+.105*abs(i)/3
            p.rod(gold,(x,.259,z),(x*1.5,h,z-.108),.059,.003,5)
        p.jewel(gold,(0,.29,.242),.089,.13,.043)
        p.jewel(gem,(0,.27,.283),.046,.075,.035)
        if key=='deep_sea_whale_2':
            for s in (-1,1):
                p.box(coat,(s*.228,.078,.102),(.081,.27,.214))
                for i in range(3):
                    p.rod(gem,(s*.233,.155-i*.058,.204),(s*.33,.223-i*.059,-.007),.019,.003,4)
                horn(p,[(.194*s,.243,-.11),(.316*s,.371,-.237),(.414*s,.513,-.465),(.389*s,.577,-.687)],coat,gold,.105)
            p.tri(shadow,(-.016,.104,.275),(-.207,.163,.236),(-.125,-.032,.279))
            p.rod(gold,(-.22,.127,.23),(.047,.21,.236),.012,.016,4)
    elif key=='gu_rong':
        for s in (-1,1):horn(p,[(.182*s,.17,.07),(.34*s,.32,.08),(.46*s,.42,-.099),(.556*s,.53,-.277)],gold,WHITE,.084)

def humanoid(key):
    if key=="deep_sea_whale_2":
        from sovereign import king
        return king()
    coat,dark,edge,gem,hair,skin,scale,cut=PALETTE[key]
    r=Rig(key,scale); heavy=cut=='king'; gown=cut=='gown';female=cut in ('gown','mantle')
    width=.40 if heavy else .278 if female else .323
    hip=r.bone('hip',r.root,(0,.983,0))
    chest=r.bone('spine',hip,(0,.022,0))
    chest.layers([dark,coat,tint(coat,1.05),tint(coat,.87)],[
       (-.09,.245,.155),(.19,.205,.157),(.476,width,.201),(.62,width*.92,.187),(.713,.161,.121)],10)
    chest.rod(skin,(0,.59,0),(0,.814,0),.102,.109)
    for i in range(3):
        y=.077+i*.087
        chest.layers([coat,edge],[(y,.236+i*.015,.169+i*.012),(y+.069,.228+i*.021,.179+i*.011),(y+.08,.224+i*.021,.182+i*.011)],10)
    hip.layers([edge,dark,edge],[(0,.26,.18),(.022,.26,.182),(.092,.258,.188),(.107,.25,.182)],10)
    hip.jewel(edge,(0,.052,.18),.074,.095,.036)
    hip.jewel(gem,(0,.045,.207),.036,.049,.021)
    if gown:
        hip.layers([edge,tint(coat,.78),coat,dark], [(-.956,.516,.435,0,-.08),(-.898,.502,.428,0,-.075),(-.567,.417,.351,0,-.063),(-.173,.303,.246),(.018,.243,.179)],14)
    cloak=r.bone('cloak',chest,(0,.586,-.114))
    if key not in ('hu_lie_na','yan','tangmen_trial','deep_sea_whale_2'):
        for i in range(-4,5):
            x=i*.077
            d=1.37-i*i*.013+.12*sin(i*3)
            v=[(x-.046,.04,-.025),(x+.049,.04,-.025),(x*1.91+.082,-d,-.352),(x*1.92-.085,-d-.056,-.355)]
            cloak.fan(coat if i%2==0 else dark,v,(x*1.66,-.71,-.39))
            cloak.rod(edge,v[2],v[3],.011,.018,4)
    for s in (-1,1):
        x=s*width
        chest.fan(tint(coat,1.22),[(0,.548,.219),(x*.84,.68,.107),(x,.432,.13),(x*.61,.308,.177),(0,.354,.239)],(x*.48,.495,.261))
        chest.curve([edge,tint(edge,1.2)],[(x,.57,.178),(x*.63,.53,.254),(0,.383,.282)],[.031,.021,.032],5)
        if heavy:
            for i in range(3):chest.rod(edge,(s*.134,.467-i*.074,.227),(s*.32,.54-i*.074,.177),.023,.007,5)
        for i in range(2 if not heavy else 4):
            a=(.33+i*.49)*s;xx=sin(a);zz=cos(a)
            size=(.353+.108*i if not gown else .893-.068*i)
            dx=.127*cos(a);dz=-.127*sin(a)
            start=(xx*.26,-.026,zz*.182); end=(xx*.44,-size,zz*(.44 if gown else .28))
            v=[offset(start,-dx,0,-dz),offset(start,dx,0,dz),offset(end,dx*.95,.07,dz*.95),end,offset(end,-dx*.95,.07,-dz*.95)]
            hip.fan(tint(coat,.94+i*.091),v,(xx*.383,-size*.56,zz*.294))
            hip.curve(edge,v[2:],[.011,.015,.011],4)
        leg=r.bone('leg'+str(s),hip,(s*.154,-.033,-.021))
        leg.rod(dark,(0,0,0),(s*.043,-.457,.028),.133,.095)
        knee=r.bone('knee'+str(s),leg,(s*.043,-.447,.028))
        knee.rod(coat,(0,0,0),(.022*s,-.392,-.031),.106,.084)
        knee.rod(edge,(0,-.067,0),(0,-.1,0),.127,.13)
        knee.jewel(edge,(0,0,.111),.081,.131,.036)
        knee.box(dark,(.017*s,-.421,.045),(.204,.139,.33))
        knee.box(tint(edge,.75),(.017*s,-.422,.204),(.195,.087,.048))
        arm=r.bone('arm'+str(s),chest,(x,.585,0))
        arm.rod(dark,(0,0,0),(s*.093,-.354,.021),.126 if heavy else .097,.084)
        hand=r.bone('hand'+str(s),arm,(s*.093,-.351,.021))
        hand.rod(tint(coat,1.05),(0,.028,0),(s*.026,-.312,.12),.123 if heavy else .099,.066,8)
        hand.rod(edge,(s*.023,-.248,.092),(s*.026,-.293,.113),.09,.086,8)
        hand.bulb(dark if heavy else skin,(s*.023,-.340,.123),(.083,.108,.081),7)
        hand.jewel(gem,(s*.035,-.127,.143),.043,.088,.032)
        for i in range(3 if heavy else 2):
            u=.16+(.054 if heavy else 0)-i*.021
            v=.043-i*.079
            arm.layers([edge,coat],[(v-.09,u,.94*u,s*.063),(v-.063,u,.96*u,s*.063),(v+.064,u*.71,u*.77,s*.065)],8)
        if heavy or key.startswith('bi_dong'):
            for i in range(3):
                arm.rod(coat if i!=1 else edge,(s*.074,.079-i*.082,0),((.346-i*.037)*s,.232-i*.115,-.14),.085,.002,6)
        if key=='deep_sea_whale_2':
            # High gorget and gill-like plates wrap the sides without covering the face.
            chest.fan(coat,[(x*.89,.49,-.01),(x*.7,.85,-.17),(x*.55,.86,.01),(x*.41,.6,.19)],(x*.76,.678,.034))
            for i in range(3):
                arm.rod(gem,(.078*s,.01-i*.055,.157),(.235*s,.089-i*.071,.04),.016,.005,4)
        weapon=r.bone('weapon'+str(s),hand,(s*.025,-.338,.12))
        weaponry(weapon,key,s)
        if key in ('tang_hao','tang_san_2','xie_yue','bo_sai_xi','bi_dong','bi_dong_2'):
            ang=-.73 if key in ('tang_hao','tang_san_2')else -.151 if key!='xie_yue' else 0
            yaw=.98*s if key=='xie_yue' else 0
            def rotate(pt):
                x,y,z=pt;u=x*cos(ang)-y*sin(ang);v=x*sin(ang)+y*cos(ang)
                return u*cos(yaw)+z*sin(yaw),v,z*cos(yaw)-u*sin(yaw)
            weapon.faces=[(rgb,*[rotate(pt)for pt in ps])for rgb,*ps in weapon.faces]
    chest.jewel(edge,(0,.467,.248),.127,.177,.043)
    chest.jewel(gem,(0,.472,.28),.077,.119,.062)
    if key=='deep_sea_whale_2':
        for i in range(3):chest.ring([0x0E163B,gem,0xAD72FF][i],(0,.459,.312+i*.009),.161-i*.039,.026,12)
    head(r,chest,key)
    extras(r,chest,hip,key)
    return r

def weaponry(b,key,s):
    coat,dark,edge,gem,hair,skin,_,_=PALETTE[key]
    if key=='deep_sea_whale_2':
        hammer(b,(s*.312,.648,.18),.633,0x392568,edge,gem,True)
        b.rod(0xA6C8FF,(0,.005,.013),(s*.31,.614,.175),.038,.052)
    elif key=='xie_yue':
        # Split, crescent profiled paired blades.
        b.rod(dark,(0,-.146,.017),(0,.23,.017),.034,.041)
        for i in range(13):
            a=-2.03+i*.31
            def v(t,z):return (s*.042,.034+.568*sin(t),.083+.52*cos(t)-z)
            b.quad(edge,v(a,0),v(a+.33,0),v(a+.33,.045),v(a,.045))
            w=.16-.117*abs(i-6)/6
            b.quad(coat,v(a,.045),v(a+.33,.045),v(a+.33,w),v(a,w))
            b.rod(gem,v(a,.05),v(a+.31,.05),.014,.01,4)
        b.rod(edge,(0,0,0),(s*.044,.028,.57),.053,.025)
    elif key=='hu_lie_na':
        b.ring(edge,(0,0,.04),.151,.021)
        for i in range(3):
            b.rod(gem,(0,-.016+i*.046,.108),(.036*s,-.106+i*.08,.352-i*.041),.024,.001,4)
    elif key=='yan':
        b.bulb(dark,(s*.06,.025,.038),(.208,.21,.23))
        for i in range(3):
            b.rod(gem,(s*(i*.069-.075),0,.231),(s*(i*.092-.082),.193,.333),.042,.005,4)
    elif key=='bo_sai_xi' and s==1:
        b.rod(edge,(0,-.76,0),(0,1.5,0),.031,.026,9)
        b.ring(gem,(0,1.20,0),.186,.023,14)
        for i in range(-1,2):
            b.curve(edge,[(0,1.15,0),(i*.182,1.346,0),(i*.196,1.68-.18*abs(i),0),(i*.179,1.831-.13*abs(i),0)],
                    [.043,.031,.061,0],6)
        b.jewel(gem,(0,1.351,.036),.069,.156,.032)
    elif key.startswith('bi_dong') and s==1:
        b.rod(edge,(0,-.806,0),(0,1.36,0),.033,.029,7)
        b.bulb(gem,(0,1.296,0),(.134,.21,.164))
        for j in (-1,1):
            b.curve([edge,coat],[(0,1,0),(j*.279,1.321,0),(j*.19,1.491,0),(j*.42,1.699,0)],[.066,.038,.063,0])
        b.jewel(WHITE,(0,1.52,.072),.056,.132,.024)
    elif key.startswith('tang_chen') and s==1:
        blade(b,0,.016,.13,1.56,.127,gem,0x802432,edge)
        for t in (-1,1):
            b.rod(gem,(.065*t,.245,.038),(.191*t,.572,.04),.056,.002,5)
    elif key in ('tang_hao','tang_san_2') and s==1:
        hammer(b,(0,.974,0),.897 if key=='tang_hao' else .714,0x222234,edge,gem)
    elif key=='tang_san':
        for i in range(3):
            v=i*2*pi/3
            b.curve([0x146F91,gem],[(0,0,0),(.27*cos(v),.23,.212*sin(v)),(.33*cos(v+1.3),.531,.33*sin(v+1.3)),(.061,.82,0)],[.04,.035,.026,.001])
    elif key=='gu_rong':
        for i in range(4):
            b.rod(edge,(-.058+i*.04,-.031,0),(-.095+i*.072,-.196,.362),.039,.001)
    elif key=='tangmen_trial':
        b.box(coat,(0,0,.11),(.228,.212,.467))
        b.rod(edge,(0,.03,.18),(0,.03,.49),.071,.064)
        b.rod(gem,(0,.03,.48),(0,.03,.57),.036,.013)

def extras(r,b,hip,key):
    coat,dark,edge,gem,hair,skin,_,_=PALETTE[key]
    if key=='hu_lie_na':
        for i in range(9):
            a=(-1.492+i*.373)
            p=r.bone('tail'+str(i),hip,(0,.016,-.087-.033*(i%2)))
            x=1.52*sin(a);y=1.46*cos(a)
            ps=[(0,0,0),(.42*x,.19*y,-.508),(.821*x,.476*y+.05,-.826),(.968*x,.848*y+.14,-.754),
                (x*1.047,.972*y+.238,-.608),(.95*x,1.014*y+.344,-.473),(.94*x+.06*sin(i),1.045*y+.498,-.422)]
            p.curve([0x6F272C,0xA0393D,0xBD5039,0xEA8749,0xFFE2BE,0xFFCE94],ps,[.067,.141,.206,.245,.169,.082,0],9)
            p.rod(0xFFBE6B,offset(ps[2],z=.19),offset(ps[3],z=.24),.019,.009)
            for k in (-1,1):
                p.rod(0xFFD19E,offset(ps[4],x=k*.06,z=.11),offset(ps[5],x=k*.086,y=.057,z=.117),.07,.003,5)
    if key=='bi_dong_2':
        cocoon=r.bone('abdomen',hip,(0,.126,-.323))
        cocoon.bulb(0x231735,(0,-.14,-.639),(.616,.582,.843),10)
        for i in range(5):
            y=.28+.072*sin(i*.975);z=-.25-i*.258
            cocoon.rod([0x8250A0,gem][i%2],(0,y,z),(0,y+.23,z-.26),.096,0,5)
        for s in (-1,1):
            for i in range(3):
                x=s*(.38+i*.091)
                cocoon.rod(0x703E96,(0,.086-i*.14,-.098),(x,.297-i*.16,-.659),.213,.117,6)
                cocoon.rod(gem,(x,.297-i*.16,-.659),(x*.77,.012-i*.175,-1.273),.049,.008)
                b.jewel(gem,(s*(.136+i*.044),.48-i*.058,.254),.028,.039,.017)
    if key=='gu_rong':
        for s in (-1,1):
            for i in range(4):
                b.rod(0xBBB6AC,(s*.237,.54-i*.09,.154),(s*.091,.426-i*.099,.275),.031,.021,6)
                b.rod(WHITE,(s*.255,.567-i*.092,.137),(s*.449,.721-i*.135,.157),.067,.004,6)
            p=r.bone('fin'+str(s),b,(s*.26,.551,-.134))
            a=(s*.952,1.076,-.316)
            p.curve([dark,edge],[(0,0,0),(.55*s,.634,-.26),a,(1.59*s,.813,-.464)],[.091,.079,.131,.016])
            for i in range(5):
                x=.49+i*.361;u=(s*x,1.018-.221*i,-.373)
                q=(s*(x+.06+i*.099),.28-i*.26,-.69)
                p.curve(edge,[a,u,q],[.044,.063,.006])
                p.tri(dark,a,q,(q[0]+s*.243,q[1]+.246,q[2]))
            for i in range(4):b.rod(edge,(s*.25,.54-i*.065,.12),(s*.035,.39-i*.068,.237),.032,.019)
    if key.startswith('bi_dong') or key=='tang_san':
        thick=.078 if 'bi' in key else .055
        for s in (-1,1):
            for i in range(4):
                leg=r.bone('leg'+str(s)+'_'+str(i),b,(s*.159,.56-i*.122,-.092))
                x=1.06+.317*sin(i)
                if key=='tang_san':x*=.73
                y=.93-i*.473
                ps=[(0,0,0),(s*x*.593,y*.52,-.374),(s*x,y,-.495),(s*(x+.217),y-.426,-.142),(s*(x+.21),y-.71,.202)]
                leg.curve([dark,tint(coat,1.32),edge,gem],ps,[thick,thick*.97,thick*1.23,thick*.78,.001])
                leg.bulb(gem,ps[2],(thick,thick,thick),6)
    if key=='yan' or key.startswith('tang_chen'):
        for s in (-1,1):
            p=r.bone('fin'+str(s),b,(s*.26,.496,-.092))
            for i in range(6):
                a=i*.33-.34
                h=.83-.11*abs(i-3)
                v=[(0,0,-.167),(.43*s,.359-i*.045,-.31),((.64+.19*i)*s,h+.178*cos(a*3),-.54),((.579+i*.24)*s,h+.393-.16*sin(i),-.472)]
                p.curve([dark,coat,gem],v,[.088,.156,.076,0],5)
    if key=='bo_sai_xi' or key=='deep_sea_whale_2':
        n=1.06 if key=='deep_sea_whale_2' else .871
        p=r.bone("crest",b,(0,.402,-.357))
        p.ring(edge,(0,0,0),n,.036,40)
        if key=='bo_sai_xi':p.ring(gem,(0,0,.009),n-.053,.012,40)
        for i in range(12):
            a=i*pi/6
            x,y=cos(a),sin(a)
            p.jewel(gem,(x*n,y*n,0),.046,.066,.028)
            if key=='deep_sea_whale_2':
                p.ribbon([0x6840B2,edge],[(x*n,y*n,0),(.771*cos(a+.26),.771*sin(a+.26),0),
                                (.543*cos(a+.478),.543*sin(a+.478),.006)],[.06,.04,.003])
