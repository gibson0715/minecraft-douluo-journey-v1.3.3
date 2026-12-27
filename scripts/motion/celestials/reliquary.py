"""Secondary signatures from attack names and receivers' talismans.
Whale: a short deep-purple eight-rib plum mace, not a recolour of the long-handled drum.
The projectile and the point of impact remain completely server-side.
"""
from armory import wheel,cord,OBSIDIAN,STEEL,GOLD,HONEY,IVORY,FROZEN,NIGHT,HEART
from forge import *

VIOLET=0x6934BA
DUSK=0x21103C
AMETHYST=0xB876FF
LILAC=0xDFBAFF
LOTUS=0xF57FD3

def octagon(f):
    # The eight ribs fork before they meet the central orthogonal pearl.
    cord(f,0,-1.037,0,1.41,.068,9,0x1B0E2F,0x944FBB,True)
    wheel(f,(0,0,0),Y,[(-1.152,.001),(-1.079,.122),(-.997,.088),(-.965,.097),(-.905,.064)],
          [DUSK,AMETHYST,STEEL,VIOLET],n=12)
    wheel(f,(0,0,0),Y,[(-.17,.079),(-.09,.173),(.05,.155),(.13,.265),(.192,.261)],
          [0x554482,VIOLET,LILAC,0x8141B8],n=16)
    f.gem((0,.64,0),(.514,.558,.514),hue(DUSK,VIOLET),SCALE,16,13,.72,True)
    for i in range(8):
        f.transform(axis=Y,angle=tau*i/8)
        path=[(0,.055,.119),(0,.217,.408),(0,.499,.526),(0,.801,.55),(0,1.045,.39),(0,1.204,.096)]
        f.tube(path,lambda t:.03+.143*sin(pi*t)**.63,hue(0x3B167B,0x8E42E0),JADE,
               axis=X,n=7,m=13,flat=True,power=.685)
        for s in SIDES:
            f.tube([(s*.014,.085,.182),(s*.122,.248,.442),(s*.096,.52,.61),
                    (s*.14,.696,.608),(s*.127,.915,.548),(s*.034,1.137,.335)],
                   [.015,.026,.034,.014,.022,.009],hue(0x483E72,LILAC),METAL,axis=X,n=5,m=12)
            f.stroke([(s*.024,.235,.536),(s*.045,.49,.663),(s*.071,.77,.671),(s*.032,1.07,.474)],
                     [.006,.011,.021,.003],hue(AMETHYST,0xFA95F7),EDGE,10)
        f.gem((0,.646,.689),(.074,.202,.087),hue(0x5F42F2,0xDFBFFF),GLASS,8,6,.681,True)
        f.gem((0,.648,.739),(.027,.077,.032),0xE595FF,EYE,6,4)
        f.pop()
    wheel(f,(0,1.145,0),Y,[(-.083,.255),(.015,.238),(.054,.186),(.063,.09)],
          [VIOLET,0xB6AAEA,DUSK],n=16)
    f.gem((0,1.149,0),(.148,.142,.149),AMETHYST,EYE,12,7,.68,True)

def purple_eye(f):
    # Folded rays form a slit; the violet pupil projects the line rather than an
    # unrelated blue thunderbolt. Two arcs split into five radiating lids.
    f.gem((0,0,0),(.705,.319,.176),hue(DUSK,0x6D39CC),GLASS,26,15,.837)
    for s in SIDES:
        f.leaf([(-.988,.13*s,-.15),(-.668,.19*s,.03),(-.18,.381*s,.061),
                (.223,.338*s,.092),(.637,.142*s,0),(.902,.211*s,-.143)],
               Y,.064,hue(0xA78DFD,LILAC),METAL,0xFFE79F,.475*s,27,7)
        for i in range(5):
            u=-.53+.27*i
            f.leaf([(u,.076*s,.092),(u*.92,.273*s,.149),(u*1.416,.31*s,.116),
                    (u*1.53,(.646-.041*abs(i-2))*s,-.077)],X,
                    .077,hue(VIOLET,0xD98BFA),GHOST,LILAC,s*.76,9,6)
    for i in range(24):
        f.transform(axis=Z,angle=i*tau/24)
        f.leaf([(0,.088,.205),(0,.172,.243),(0,.277,.146)],X,.018,
               hue(0xA461FB,LILAC),EDGE,None,0.,7,5)
        f.pop()
    f.gem((0,0,.158),(.138,.153,.168),0x431559,JADE,16,9)
    f.band((0,0,.223),Z,.143,.016,0xC1A3FF,EDGE,27,6)
    f.gem((0,.01,.309),(.034,.118,.037),0xF8F3FF,EYE,12,6)
    f.gem((.073,.065,.286),(.038,.033,.047),FROZEN,EYE,8,5)
    for i in range(3):
        f.transform(axis=Z,angle=i*tau/3.)
        f.tube([(.021,0,.295),(.079,.013,.69),(.135,-.053,1.14),(-.012,0.,2.07)],
               [.02,.046,.034,.001],hue(0xFFDAFF,0x9336E9),GHOST,n=8,m=13)
        f.pop()

def mechanical(f):
    # Twenty-seven separate channels in a cylindrical crossbow. Three triangular
    # retainers split away from a radial honeycomb barrel.
    bronze=0x834B2E;onyx=0x142741
    wheel(f,(0,0,0),Z,[(-.942,.001),(-.85,.235),(-.66,.32),(.14,.32),(.21,.361),(.42,.351),(.449,.011)],
          [STEEL,bronze,onyx,GOLD,OBSIDIAN,STEEL],n=24)
    for z,r,metal in ((-.743,.294,GOLD),(-.686,.317,STEEL),(-.411,.325,0x98754D),(.115,.322,HONEY),(.374,.349,bronze),(.436,.366,GOLD)):
        f.band((0,0,z),Z,r,.026,metal,METAL,26,5)
    for i in range(9):
        f.transform(axis=Z,angle=tau*i/9)
        f.leaf([(0,.22,-.89),(-.106,.338,-.58),(-.065,.347,-.423),
                (.006,.344,-.148),(.017,.369,.375)],X,.043,
                hue(bronze,HONEY),METAL,None,.12,10,5)
        f.gem((0,.351,-.203),(.036,.039,.063),0x0DAAE0,JADE,7,4,.74,True)
        if i%3==0:
            f.leaf([(0,.293,-.548),(0,.442,-.402),(0,.552,-.172),
                    (0,.625,.199),(0,.754,.438)],X,.099,hue(OBSIDIAN,0x1DB5B6),METAL,IVORY,.08,12,5)
        f.pop()
    for count,radius in ((3,.061),(9,.165),(15,.283)):
        for i in range(count):
            a=tau*(i+.25)/count
            p=(cos(a)*radius,sin(a)*radius,.47)
            wheel(f,p,Z,[(-.056,.048),(.051,.05),(.077,.034),(.033,.032),(.027,.001)],
                  [GOLD,0xF8C689,onyx,NIGHT],n=7)
            f.gem(add(p,(0,0,.076)),(.021,.021,.101),hue(STEEL,0xCDFAFF),METAL,6,3,flat=True)

def rain(f):
    for i in range(27):
        a=tau*.61803*i
        r=.18+.49*sqrt((i+.5)/27)
        z=.126+.717*cos(i*1.738)
        f.transform((cos(a)*r,sin(a)*r,z),axis=Z,angle=a)
        wheel(f,(0,0,0),Z,[(-.594,.002),(-.557,.043),(-.472,.033),(-.336,.017),
            (.263,.017),(.285,.043),(.593,.001)],[OBSIDIAN,STEEL,GOLD,0x9EC4DB,OBSIDIAN,FROZEN],METAL,n=6)
        for side in SIDES:
            f.stroke([(side*.006,0,-.424),(side*.037,0,-.642),(side*.016,.073,-.925),
                      (0,.018,-1.24)], [.017,.029,.017,.002],hue(HEART,0x1C747B),GHOST,6)
        f.pop()

def sealgem(f):
    # A sealed purple sea sphere; low-cost instance under a submerged crown.
    f.gem((0,0,0),(.765,.717,.765),hue(DUSK,VIOLET),GLASS,32,15)
    f.gem((0,0,0),(.417,.414,.417),hue(0x6743E3,0xDB99FA),JADE,24,13,.68,True)
    for i in range(8):
        f.transform(axis=Y,angle=i*pi/4)
        f.leaf([(-.151,-.658,.289),(.071,-.423,.653),(.148,-.016,.772),(.057,.374,.711),(-.141,.604,.369)],
               X,.152,hue(0x42247F,AMETHYST),GLASS,LILAC,.11,14,8)
        f.stroke([(-.066,-.739,.261),(.083,-.532,.611),(.152,0,.798),(.084,.36,.721),(-.093,.713,.243)],
                 [.001,.027,.036,.018,.001],hue(0xEDC3FF,0xA18CFA),EDGE,16)
        f.pop()
    for k in (-1,1):
        f.band((0,k*.654,0),Y,.414,.037,LILAC,METAL,24,6)
        f.gem((0,k*.697,0),(.351,.143,.351),VIOLET,SCALE,12,7,.817,True)

def spear(f):
    # Deep rime carried along an octahedral spur. Azimuthal channels
    # divide an otherwise white mass, purple at the foot and cyan at the tip.
    for i in range(7):
        u=tau*i/7
        f.transform(origin=(cos(u)*.19,0,sin(u)*.19),axis=Y,angle=-u)
        height=1.063+(.34 if i%2 else -.16)+.069*sin(4*i)
        f.tube([(0,-.031,0),(.067,.21,0),(.221,height*.6,0),(.337,height,.016)],
               [.111,.183,.127,.002],hue(0x19457B,0xC7F9FF),ICE,
               depth=[.092,.118,.147,.001],axis=Z,n=6,m=7,power=.769,flat=True)
        f.stroke([(.122,.12,0),(.23,.37,0),(.331,height*.59,0),(.321,height,.019)],
                 [.007,.018,.016,.002],hue(0x1284B8,FROZEN),EDGE,8)
        f.pop()
    f.tube([(0,.023,0),(0,.546,0),(.073,1.13,0),(.017,1.881,0)],
           [.23,.312,.194,.001],hue(0x413487,0xC1F2FF),ICE,n=8,m=7,power=.631,flat=True)

def tide_leaf(f):
    # Broken wave at the water line with a low, transparent outer face and
    # a serrated curl of foam. Tile around the actual perimeter, not the caster.
    def curl(u,v):
        d=sin(pi*u)
        a=(1.13+v*2.8)+.17*sin(12*u)
        x=1.78*u-.89
        h=(.94+.093*sin(47*u)+.17*cos(16*u))*d
        return x,h*v*(1.11-.17*v),.24*cos(a)-.27*h*cos(5.03*v)+.065*sin(21*u)*v
    f.grid(33,9,lambda t,s:blend(0x07558E,0x66EFFF,s),WATER,curl,False)
    for i in range(3):
        pts=[curl(j/34,1-i*.059) for j in range(35)]
        f.tube(pts,lambda t:(.028-.006*i)*(.07+.94*sin(pi*t)),0xC0F6FF if i!=1 else 0x70E8FF,
               EDGE if i==0 else WATER,n=5,m=35)
    for i in range(12):
        u=(i+.5)/12
        p=curl(u,.856)
        f.leaf([p,add(p,(-.051,.122,.03)),add(p,(-.158,.195+.076*sin(i*17),.091)),
                add(p,(-.252,.209+.051*sin(i*17),.19))],Z,.053,hue(0x179CED,0x9CF6FF),WATER,None,.479,8,6)
def river_tail(f):
    # Curving armoured whip. The pivot is at the root and all scales overlap
    # towards the tip. A paired row of ridges silhouettes the dorsal line.
    def center(t):
        u=-1.18+1.85*t
        return (1.52*(cos(u)-cos(1.18)),.197*sin(6.1*t)+.22*t,1.52*(sin(u)+sin(1.18)))
    def shell(t,a,r=1.):
        u=-1.18+1.85*t
        k=(.031+.42*(1.-t)**.75)*r
        return add(center(t),(cos(u)*k*sin(a),k*.87*cos(a),sin(u)*k*sin(a)))
    def pat(t,v):
        return blend(0x102A3B,0x7AD6BC,.13+.79*(sin(pi*v)**3))
    f.grid(36,18,pat,SCALE,lambda t,v:shell(t,tau*v))
    for j in range(14):
        t=.011+j*.064
        for i in range(8):
            a=(i+(j%2)*.5)*tau/8
            def plate(u,v):
                d=v*2-1
                return shell(t+.093*u-.023*u*d*d,a+.441*d*(1-u**3*.88),1+.156*sin(pi*u)*(1.-d*d)+.046*u)
            f.grid(5,7,lambda u,v:blend(0x113142,0x76D7D4,u*.52+.14*sin(pi*v)),
                   SCALE,plate,False)
            if i in (0,1,7,2,6):
                f.stroke([plate(.83,v/5)for v in range(6)],[.001,.006,.008,.002],
                         0x58D2FB if i!=0 else 0xFFC578,EDGE,m=5)
        for sign in SIDES:
            q=shell(t,sign*.35)
            end=add(shell(t+.072,sign*.44),(sign*.051,.228*(1-t)+.041,.118))
            f.tube([q,add(mix(q,end,.49),(0,.049,-.018)),end],
                   [.052*(1-t)+.01,.046*(1-t)+.008,.001],hue(0x15709B,0xACF4FD),ICE,n=6,m=6,flat=True)
    for sign in SIDES:
        vein=[shell(j/32,.95*sign,1.149) for j in range(32)]
        f.stroke(vein,[.017,.024,.018,.002],0x54D8F4,ARC,m=37)
    f.leaf([center(.88),center(.97),add(center(1.),(-.09,.045,.09)),add(center(1.),(-.41,.14,.36))],
           X,.146,hue(0x14498A,0x53F6E1),JADE,0xE3BC6A,.285,14,8)

KITS={23:{0:octagon,1:purple_eye,2:mechanical,3:rain,4:sealgem,5:spear,6:tide_leaf,7:river_tail}}
