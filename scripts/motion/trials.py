"""Quest encounters. Shared topology, original silhouettes, different lead arms and contact poses."""
from sculpt import *
from champions import PALETTE, humanoid
from leviathans import whale
from poses import POSES, bake

# Tunic / deep shadow / trim / hair / skin / relative height / costume.
COSTUME=[
 (0x833637,0x261722,0xB09483,0x302226,0xB67455,.91,"scout"),
 (0x8B3333,0x311823,0xE49065,0x7E3F2A,0xB98160,1.01,"guard"),
 (0x8D151B,0x25121F,0xDF9F61,0x482124,0xC59078,1.12,"king"),
 (0x6D273A,0x211324,0xDD7456,0x451A21,0xB48369,1.03,"mantle"),
 (0x5C244F,0x1B1125,0xCB6A82,0x291A41,0xD49A8C,1.00,"gown"),
 (0x62202C,0x200F21,0xE6B988,0xA0A1B7,0xA57769,1.16,"king"),
 (0x553032,0x21151C,0xCF8E68,0x2F2C30,0x905847,1.05,"guard"),
 (0x491D52,0x140D24,0xCE93B0,0x2B1735,0x966179,.99,"mantle"),
 (0x753522,0x2D1723,0xEAAA6A,0x2B1A1C,0xAC7664,1.19,"king"),
 (0x731C3D,0x220C20,0xD59D85,0x201222,0xDEC7B3,1.13,"guard"),
 None,
 (0x237CA1,0x0A2740,0xD2DACC,0x216C94,0xBE8668,1.01,"guard"),
 (0xA84C3F,0x402141,0xFCC687,0x763039,0xDB987C,1.03,"guard"),
 (0x446697,0x092448,0xECCDBE,0xC25D85,0xF0C2AA,.95,"gown"),
 (0x4F5590,0x10132C,0xA1AEDD,0x14172D,0x8FA2C8,1.05,"scout"),
 (0x1D5578,0x081F36,0xD2BE80,0x91AAB6,0xBC8365,1.11,"guard"),
 (0x4B386F,0x191833,0xEBB7FF,0x422C68,0xD2B2A7,1.02,"gown"),
 (0x13635F,0x062539,0xE3B97A,0x07424D,0xD3946F,1.14,"king"),
 (0x264E9C,0x172851,0xCCDFFE,0xAACFF9,0xE0C5C0,1.1,"gown"),
 None]
ACCENTS=[
 ("wrist_cut",54,-63,68,119,45,24,.10,.04),
 ("recoil_thrust",-58,35,130,86,17,-21,.25,.11),
 ("bifurcate",92,-119,178,63,54,34,.18,.23),
 ("shear",37,-57,128,62,103,25,.13,.22),
 ("blood_pool",-22,45,61,166,63,15,0,.26),
 ("execution_spear",-64,81,79,93,30,-25,.29,.04),
 ("blood_return",27,-136,93,105,119,-26,.08,.06),
 ("brand_gaze",-17,15,137,78,41,12,0,.28),
 ("gate_break",-68,94,162,48,105,32,.18,.32),
 ("rift_leap",71,-48,156,93,38,22,.31,.42),
 ("predation",-36,28,80,124,59,-5,.41,.40),
 ("spring",38,-43,22,147,33,16,.16,.39),
 ("falling_star",49,-126,163,54,121,-31,.03,.32),
 ("siren",-32,44,74,89,64,26,0,.17),
 ("ghost_walk",-88,140,52,98,114,37,.30,.19),
 ("javelin",63,-41,147,92,5,16,.29,.10),
 ("mirage",-96,86,172,114,96,-29,0,.61),
 ("dragon_roar",-16,42,153,76,62,21,.12,.24),
 ("tide_clock",24,-15,33,149,25,8,0,.37),
 ("phantom_wake",16,-43,114,75,52,31,.08,.72)]
def crest(p,n,dark,edge,gem):
    if n<=10:
        # A lower face guard leaves the eyes readable even in a backlit entrance.
        for s in (-1,1):
            p.fan(dark,[(0,.01,.279),(.16*s,.024,.251),(.197*s,-.057,.184),
                  (.148*s,-.156,.17),(0,-.213,.20)],(.073*s,-.087,.291))
            p.rod(edge,(.17*s,.024,.248),(.04*s,-.041,.299),.019,.011,4)
            if n>1:
                horn(p,[(.16*s,.103,.148),(.283*s,.249,.079),((.22+.102*(n%3))*s,.32+.105*(n%2),-.08),
                        ((.36+.11*(n%3))*s,.45+.058*(n%4),-.21)],dark,gem,.086)
            if n in (3,6,9,10):
                p.rod(edge,(.09*s,.148,.245),(0,.26,.279),.044,.008)
        p.jewel(gem,(0,.184,.254),.039,.084,.031)
    else:
        for s in (-1,1):
            for j in range(2+(n%3)):
                q=[(.185*s,.016+.064*j,.12),(.224*s,.064+.086*j,.086),
                    ((.342+.031*j)*s,.149+.107*j,-.164),((.304+.06*j)*s,.11+.07*j,-.24)]
                p.fan(gem,q,(.254*s,.108+.059*j,.053))
                p.rod(edge,q[0],q[2],.03,.003)
            p.curve([edge,gem],[(0,.146,.248),(.132*s,.216,.218),(.211*s,.217,.147)],[.03,.021,.014])
        if n in (18,19):
            for k in range(-2,3):
                p.rod(edge,(.083*k,.168,.242),(.148*k,.579-.028*k*k,.063),.076,.002,7)
        p.jewel(gem,(0,.184,.265),.046,.092,.034)
def star(b,o,r,edge,gem,n=5):
    x,y,z=o
    def a(i):
        ang=2*pi*i/(2*n);k=r*(1 if i%2==0 else .41)
        return x+k*sin(ang),y+k*cos(ang),z
    b.fan(edge,[a(i) for i in range(2*n)],(x,y,z+.05))
    b.jewel(gem,(x,y,z+.051),r*.39,r*.425,.042)
def spear(b,n,dark,edge,gem):
    b.rod(dark,(0,-1.03,0),(0,1.21,0),.037,.051,7)
    for y in (-.99,-.37,.25,.97,1.06):b.rod(edge,(0,y,0),(0,y+.045,0),.064,.061,7)
    blade(b,0,0,1.13,.714 if n==16 else .486,.113,WHITE,gem,edge)
    for side in (-1,1):
        if n==19:horn(b,[(0,.91,0),(.33*side,1.153,0),(.29*side,1.36,0),(.4*side,1.659,0)],edge,WHITE,.057)
        if n==6:b.rod(edge,(0,.837,0),(.186*side,1.376,0),.068,.009)
    if n==16:
        for i in range(2):b.ribbon(gem,[(0,1,.01),(.116,.71,.094),(.244,.48,.045),(.2+i*.13,-.04,-.09)],[.048,.065,.043,0])
def equipment(r,n,coat,dark,edge,gem):
    body={x.name:x for x in r.parts}
    crest(body['head'],n,dark,edge,gem)
    p=body['spine']
    for s in (-1,1):
        b=body['weapon'+str(s)]
        if n==1:
            b.ring(edge,(0,.025,.08),.132,.021,10)
            for i in range(3):
                b.rod(dark,(0,-.037-i*.09,.12),(.021,-.138-i*.09,.17),.032,.024)
            if s==1:blade(b,0,.19,-.02,.46,.093,edge,0xB74536,dark)
        elif n in (2,6,16,19) and s==1:spear(b,n,dark,edge,gem)
        elif n in (3,4,7,10,15):
            if n in (3,7) and s==-1:continue
            blade(b,.02*s,.04,.096,{3:1.39,4:.82,7:1.15,10:.78,15:.68}[n],.144 if n in (3,7) else .075,gem,edge,dark)
            if n==7:
                for i in range(6):
                    b.ring(gem,(.06*i,-.226-.038*i,.06*sin(i*2.1)),.047,.015,7)
            if n==10:
                t=r.bone('ribbon'+str(s),p,(.25*s,.36,-.251))
                t.curve([dark,coat,gem],[(0,0,0),(.61*s,-.27,-.21),(1.03*s,.09,-.43),(.98*s,.91,-.31),(.63*s,1.34,.051)],
                        [.149,.134,.116,.065,0],8)
                for i in range(4):
                    t.bulb(gem,(.994*s,.21+i*.159,-.297),(.048,.059,.062),5)
            if n==15:
                for i in range(3):
                    p.ribbon(gem,[(.26*s,.54,-.166),(.59*s,.78+i*.083,-.218),
                                 (.68*s,.474-i*.09,-.531),((.883+i*.113)*s,.588-i*.14,-.827)],
                                [.055,.079,.041,0])
        elif n in (5,8,12,17):
            if n!=8 and s<0:continue
            b.rod(dark,(0,-.752,0),(0,.76,0),.038,.026)
            b.ring(edge,(0,1.038,0),.336,.049,12)
            b.ring(gem,(0,1.038,0),.256,.012,12)
            if n==12:
                b.curve([edge,gem],[(0,.731,0),(-.171,1,0),(-.072,1.207,0),(.168,1.191,0),(.094,1.074,0)],
                        [.054,.083,.044,.066,.027],8)
            elif n==17:star(b,(0,1.038,0),.218,edge,gem,7)
            else:
                b.bulb(gem,(0,1.038,0),(.23,.129,.18))
                b.jewel(dark,(0,1.036,.206),.047,.126,.031)
                for x in (-1,1):
                    for j in range(n-3):
                        b.rod(edge,(x*.31,1.056,0),(x*(.513+.072*j),.828+.154*j,0),.039,.005,5)
        elif n==9 and s==1:
            b.rod(dark,(0,-.78,0),(0,1.239,0),.057,.05)
            for k in (-1,1):
                b.fan(edge,[(0,1.14,0),(.53*k,1.364,0),(.579*k,.753,0),(.36*k,.574,0),(.306*k,.856,0),(0,.801,0)],
                          (.34*k,1.032,.081))
                b.rod(gem,(.519*k,1.305,0),(.36*k,.61,0),.034,.018)
            b.jewel(gem,(0,.918,.015),.122,.145,.091)
        elif n==13:
            star(b,(0,.26,.183),.425,dark,gem)
            for j in range(3):
                star(p,((.425+j*.146)*s,.718-j*.273,-.371),.146,edge,gem)
        elif n==14:
            b.rod(dark,(0,0,0),(0,.31,0),.036,.039,6)
            for k in range(6):
                a=(k-2.5)*.36
                b.rod(gem if k%2 else edge,(0,.281,0),(.46*sin(a),.292+.494*cos(a),.038),.064,.022,6)
            p.ribbon(coat,[(.164*s,.32,-.168),(.439*s,-.166,-.298),(.542*s,-.517,-.461),(.408*s,-.782,-.674)],
                             [.138,.175,.146,.072])
        elif n==18:
            for i in range(3):
                b.rod(edge,((i-1)*.061,.086,.087),((i-1)*.114,-.183,.463),.061,0,6)
                horn(p,[(.23*s,.58,-.027),(.47*s,.703,-.183),
                    ((.754-i*.062)*s,.98-i*.176,-.313),((.79+i*.064)*s,1.09-i*.199,-.571)],coat,gem,.132)
            p.rod(edge,(.143*s,.652,.139),(.286*s,.833,.213),.071,.001,7)
        if n in (2,6,9,16,19) and s==1:
            def angle(q):
                x,y,z=q
                a=-.35 if n!=9 else -.623
                return (cos(a)*x-sin(a)*y,sin(a)*x+cos(a)*y,z)
            b.faces=[(rgb,*map(angle,pts))for rgb,*pts in b.faces]
    if n in (13,17,19):
        ring=r.bone("seal",p,(0,.416,-.531))
        radius=.79 if n!=19 else .969
        ring.ring(edge,(0,0,0),radius,.02,32)
        for i in range(7):
            a=i*2*pi/7
            ring.jewel(gem,(radius*sin(a),radius*cos(a),.012),.057,.079,.043)

def ocean(n,key,gem):
    r=whale();r.key=key;r.scale=.73 if n==11 else .841
    p=next(x for x in r.parts if x.name=='spine')
    for b in r.parts:
        for i,(rgb,a,c,d)in enumerate(b.faces):
            if n==11:
                v=(rgb&255)+(rgb>>8&255)
                color=blend(0x0D192F,0x1C4561,min(1,v/217)) if v<234 else blend(0xD7E8E6,0x74C0DC,(v-234)/287)
                if b.name=='jaw' and (a[1]+c[1]+d[1])<.35:color=0xE7ECD9
            else:
                color=blend(rgb,0x542783,.2)
                if (rgb&255)>213:color=0x9AC3FF
            b.faces[i]=(color,a,c,d)
    if n==11:
        p.fan(0x142342,[(0,.83,1.367),(0,1.73,.291),(0,2.55,-1.16),(0,2.7,-1.53),
                        (0,1.76,-1.024),(0,1,-1.58)],(-.24,1.43,-.588))
        for s in (-1,1):
            p.bulb(0xF4F6EE,(1.513*s,.187,2.01),(.211,.244,.543),10)
            p.bulb(0xEE5752,(1.544*s,.041,2.751),(.095,.107,.188))
            p.rod(0xF7E8DA,(1.593*s,-.397,2.05),(1.646*s,-1.074,2.264),.176,.003)
    else:
        p.ring(gem,(0,.14,2.581),1.862,.026,24)
        for i in range(3):
            ang=(i-1)*.512
            pos=(1.863*sin(ang),.14+1.863*cos(ang),2.581)
            p.jewel(0xE2E4FF,pos,.163,.235,.168)
            p.jewel(0x883AFF,add(pos,(0,0,.12)),.111,.163,.12)
    return r

def models():
    for n,(cfg,a,suit) in enumerate(zip(BOOK['additional'],ACCENTS,COSTUME,strict=True),1):
        scene=cfg['scene'];key=scene['key'];gem=scene['tint']
        BOSS[key]={'moves':[{'lockTicks':cfg['lockTicks'],'hits':1,'intervalTicks':0,
                              'totalTicks':cfg['lockTicks']+scene['endLag']}]}
        POSES[key]=[a]
        if suit:
            coat,dark,edge,hair,skin,scale,cut=suit
            PALETTE[key]=(coat,dark,edge,gem,hair,skin,scale,cut)
            try:r=humanoid(key)
            finally:PALETTE.pop(key)
            equipment(r,n,coat,dark,edge,gem)
        else:r=ocean(n,key,gem)
        yield r

def build():
    total=0
    for r in models():
        total+=r.encode()+bake(r)
    print(len(COSTUME),'trial rigs',total,'bytes')
if __name__=='__main__':build()
