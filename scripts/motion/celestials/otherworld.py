"""The six-wing harness, sacred arms, shroud, talons and underworld portal.

Every function registered in KITS fills a fresh forge.Form. The apparitions
face +Z. The heart of the wing harness and the bronze mask are armour alone.
"""
from forge import *

AUREATE=0xE59118
GOLD=0xF8C354
LIGHT=0xFFDA79
SUN=0xFFE8A2
SILVER=0xCCE5FF
IVORY=0xFFEFD4
PEACH=0xF8BE8F
BRONZE=0x873805
RUBY=0xD3162D
LAPIS=0x0D2779
SKY=0x65D5FF
WINE=0x400B32
IRON=0x332642
DUSK=0x19213B
INK=0x100C1D
ASH=0x685873
BONE=0xC7B7AC
PLUM=0x631E92
AMETHYST=0x965CE3
VEIL=0x563C9A
SOUL=0x5DECDC
BLOOD=0xDD1448
MOURN=0x39234F
TRAIL,LACE=30,31


def bezel(f,p,r,color,body=GOLD,style=GLASS,n=8):
    x,y,z=p
    a,b,c=r
    f.gem(p,(a*1.21,b*1.18,c),body,METAL,n=n,m=4,power=.77)
    f.gem((x,y,z+c*.52),(a,b,c),color,style,n=n,m=4,flat=True)


def flare(f,p,size,col=SUN,points=4):
    x,y,z=p
    for j in range(points):
        a=tau*j/points
        f.transform(p,Z,a)
        f.leaf([(0,0,0),(0,.38*size,.012),(0,size,-.007)],X,size*.069,col,
               ARC,None,0.,5,4)
        f.pop()


def vaned(f,guide,width,root,tip,gilt,seed,full=False):
    # Cambered barbs on both sides of a raised shaft. Alternating cuts,
    # longitudinal twist and the offset shaft break up the feather edges.
    def point(t,v):
        p=spline(guide,t)
        d=unit(sub(spline(guide,clamp(t+.003)),spline(guide,clamp(t-.003))))
        across=rotate(unit(cross(d,Z)),d,(.23+.28*sin(seed))*t-.16)
        r=2*v-1
        notch=1
        if abs(r)>.8 and int(t*17+seed*9)%7==2:
            notch=.743
        w=width*(.007+max(0,sin(t*pi))**.899)*notch
        offset=r*w*(1-.119*r)
        return add(add(p,mul(across,offset)),mul(d,.271*abs(offset)) if t<.92 else (0,0,0))
    def barb(t,v):
        p=point(t,v)
        y=width*(.194-.41*abs(v-.5))*sin(pi*t)
        return add(p,(0,0,y))
    def pigment(t,v):
        edge=abs(2*v-1)
        tint=blend(root,tip,clamp(t*1.214))
        if full and .43<t<.64:
            tint=blend(tint,gilt,.376*edge)
        return blend(tint,0xFFFFE8,.069+.14*edge)
    f.grid(14 if full else 8,6 if full else 4,pigment,SILK if full else HIDE,barb,False)
    p=lambda t:add(barb(t,.5),(0,0,.006))
    f.stroke(p,[.005,.011 if full else .008,.006,.001],gilt,BRASS,10 if full else 5)
    if full:
        # The metal sleeve sits over the basal third and divides into two forks.
        for side in SIDES:
            f.stroke(lambda t,d=side:add(barb(.212+.343*t,.5+d*.477*t),(0,0,.012)),
                     [.017,.01,.001],gilt,BRASS,4)


ANATOMY=(
    # Root through shoulder and wrist, then the spread tips of the primaries.
    (((.112,.216,-.244),(.406,.364,-.222),(.589,.783,-.157),(.636,1.126,-.126)),
     ((.942,2.061,-.183),(1.43,1.784,-.408),(1.701,1.434,-.528),(1.91,1.09,-.397),
      (1.493,.669,-.426)),5,.498,0xA6857B,IVORY),
    (((.106,.163,-.191),(.732,.342,.008),(1.108,.527,.145),(1.582,.537,.062)),
     ((2.693,.85,-.031),(2.513,.352,-.166),(2.416,-.113,-.404),(1.94,-.451,-.422),
      (1.153,-.419,-.403)),21,.426,0x627FAD,0xF1F7FF),
    (((.14,.002,-.147),(.548,-.118,.061),(.717,-.403,.195),(.82,-.669,.262)),
     ((1.841,-.81,.218),(1.522,-1.116,.118),(1.221,-1.59,-.016),(.822,-1.77,-.083),
      (.384,-1.246,.018)),22,.914,0x997080,0xFFDFAA),
)


def plumage(f,row):
    arm,tips,bone,influence,base,tip=ANATOMY[row]
    def flex(p):
        return influence*clamp(.63*(abs(p[0])-.142)+.47*abs(p[1]-.22))
    def bind(path):
        f.bind(bone,lambda t:flex(spline(path,t)))
    def path(r,depth,offset):
        start=spline(arm,.935-.542*r)
        end=spline(tips,r)
        sweep=(.157*r,.109*(1-r),.14+.082*row)
        if row==0:sweep=(-.122,.018-.277*r,.127)
        if row==2:sweep=(.053+.178*r,-.016,.164)
        end=add(mix(start,end,depth),offset)
        root=add(start,offset)
        return [root,add(mix(root,end,.369),mul(sweep,.63)),add(mix(root,end,.73),sweep),end]
    count=(10,12,9)[row]
    for i in range(count):
        r=i/(count-1)
        g=path(r,1.-.098*(i%2)+.042*cos(i*1.63),(0,0,.013*i))
        bind(g)
        vaned(f,g,.121 if row==1 else .119,base,tip,AUREATE,i+row*5,True)
    for tier in (0,1):
        n=count-1-tier
        for i in range(n):
            r=(i+.53)/n
            g=path(r,.675-.237*tier,(0,0,.165+tier*.087))
            bind(g)
            vaned(f,g,.146-.013*tier,blend(base,BRONZE,.323),blend(tip,base,.221+.28*tier),
                  AUREATE if tier==0 else SUN,41-i)
    for j in range(5):
        g=path(.156+.151*j,.31+.093*(j%2),(0,0,.339))
        bind(g)
        f.leaf(g,unit(cross(sub(g[-1],g[0]),Z)),.066,
               hue(BRONZE,PEACH),BRASS,LIGHT,twist=.166,m=7,n=4)
    # Shoulder and wrist are articulated separately from the longest feathers.
    armature=[add(p,(0,0,.227)) for p in arm]
    bind(armature)
    f.tube(armature,[.121,.145,.124,.082],hue(BRONZE,GOLD),BRASS,n=8,m=13,lobes=5)
    vein=[add(p,(0,0,.129))for p in armature]
    bind(vein)
    f.stroke(vein,[.014,.039,.021,.006],SUN,BRASS,14)
    for i in range(5):
        p=spline(vein,.091+.176*i)
        f.bind(bone,flex(p))
        bezel(f,p,(.043,.062,.033),RUBY if i==2 else IVORY,AUREATE,n=6)
    # One lamellar cap follows each shoulder.
    root=armature[1]
    f.bind(bone,flex(root))
    f.gem(root,(.217,.133,.184),AUREATE,METAL,n=10,m=6)
    f.bind()


def crown(f):
    # A tiara, open at the rear, with a clasp and seven rising prongs.
    f.transform((0,.698,.182))
    f.band((0,.026,0),Y,.362,.029,GOLD,BRASS,n=28,k=5,span=4.721,start=.786)
    for j in range(-3,4):
        a=j*.58
        h=.547-.082*abs(j)
        f.transform(angle=a)
        f.tube([(0,.01,.353),(0,.108,.337),(0,h*.53,.365),(0,h,.451)],
               [.097,.072,.043,.001],hue(AUREATE,SUN),BRASS,
               [.028,.041,.026,.001],n=7,m=8,power=.66)
        for side in SIDES:
            f.stroke([(side*.116,.063,.349),(side*.068,h*.271,.348),
                      (side*.012,h*.7,.412)], [.016,.021,.001],GOLD,BRASS,m=5)
        bezel(f,(0,.12,.381),(.042,.069,.028),SKY if j else RUBY,n=6)
        f.pop()
    f.pop()


def heart(f):
    # Double-faced enameled sun clasp. The open space between it and the
    # tiara is left free for the bearer's head.
    f.gem((0,.028,.196),(.327,.368,.213),LAPIS,METAL,n=14,m=7)
    for side in SIDES:
        f.transform(axis=Y,angle=0 if side>0 else pi)
        z=.372 if side>0 else .226
        bezel(f,(0,.036,z),(.166,.282,.089),0x2ABEED,LIGHT,EYE,n=8)
        for d in SIDES:
            f.stroke([(0,-.712,z),(.136*d,-.28,z),(.302*d,-.009,z),(.241*d,.181,z),
                      (.117*d,.198,z),(.112*d,.123,z)], [.003,.047,.041,.026,.022,.003],
                     GOLD,BRASS,14)
            for j in range(3):
                x=.111*d*j
                f.leaf([(.071*d,-.184,z-.078),(.261*d,-.244+j*.128,z),
                        (.511*d+x,-.134+j*.161,z-.183)],Y,.087,
                       hue(BRONZE,SUN),BRASS,LIGHT,.34*d,m=8,n=5)
        f.pop()
    flare(f,(0,.036,.509),.153)


def seraph(f):
    for d in SIDES:
        f.transform(scale=(d,1,1))
        for row in range(3):
            plumage(f,row)
        f.pop()
    heart(f)
    crown(f)


def grace(f):
    # Three long silken flights, one wake per pair of wings.
    for d in SIDES:
        for i in range(3):
            tint=(GOLD,SKY,PEACH)[i]
            f.bind(6,[.0,.098,.182,.435,.676])
            g=[(.09*d,.108,.155),(.42*d,-.211,.433),
               ((.612+i*.178)*d,-.649,.536),
               ((.517+i*.209)*d,-1.116,.363-i*.134),
               ((.253+.212*i)*d,-1.617,.157-.163*i),
               ((.376+.327*i)*d,-2.024+.136*i,-.378-.224*i)]
            f.tube(g,[.023,.061,.102,.049,.069,.004],hue(tint,IVORY),TRAIL,
                   [.011,.014,.013,.021,.005,.001],n=7,m=21,twist=d*2.61)
            f.stroke(g,[.007,.018,.009,.002],tint,LACE,19)
        f.bind()
        for i in range(5):
            f.leaf([(.113*d,.718,.081),(.292*d,.913,.037),
                    ((.079+.117*i)*d,1.486-.166*i,-.081)],X,.028,
                   hue(AUREATE,SUN),LACE,None,d*.11,9,4)


def sword(f):
    # Double-edged fuller, thickened ricasso and a sharply tapered point.
    f.tube([(0,0,-1.435),(0,0,-1.318),(0,0,-.942),(0,0,-.731)],
           [.035,.081,.062,.099],hue(LAPIS,BRONZE),SILK,n=12,m=13,lobes=6)
    for j in range(8):
        z=-1.28+j*.069
        f.band((0,0,z),Z,.076-.011*sin(j*pi/7),.011,LIGHT,BRASS,n=11,k=4)
    f.gem((0,0,-1.362),(.113,.113,.143),GOLD,METAL,n=8,m=5,flat=True)
    f.gem((0,0,-1.427),(.094,.094,.108),RUBY,JADE,n=8,m=5)
    f.band((0,0,-.773),Z,.103,.024,GOLD,BRASS,n=15,k=5)
    def blade(t,s):
        extent=spline([.104,.174,.129,.116,.106,.095,.09,.084,.002],t)
        thick=spline([.054,.061,.051,.044,.039,.033,.031,.023,.002],t)
        w=round(s*8)
        u=(-1,-.71,-.39,-.25,0,.25,.39,.71,1)[w]
        h=(.01,.71,.8,.63,1,.63,.8,.71,.01)[w]
        return extent*u,thick*h,-.677+2.211*t
    for d in SIDES:
        f.transform(axis=Z,angle=0 if d>0 else pi)
        f.grid(16,8,lambda t,v:blend(SILVER,IVORY,abs(v-.5)*2),METAL,blade,False,True)
        f.stroke(lambda t:add(blade(t,.5),(0,.008,0)),
                 [.034,.02,.009,.001],SKY,ARC,22)
        for side in SIDES:
            f.stroke(lambda t:add(blade(t,.5+.351*side),(0,.006,0)),
                     [.021,.013,.011,.009,.001],GOLD,BRASS,22)
            f.stroke([(.057*side,.081,-.73),(.188*side,.081,-.519),
                      (.124*side,.068,-.317),(.042*side,.061,-.048)],
                     [.026,.035,.021,.002],GOLD,BRASS,13)
            for j in range(3):
                z=-.197+j*.244
                f.stroke([(.114*side,.017,z),(.068*side,.051,z+.109),(.012*side,.067,z+.139)],
                         [.017,.011,.001],GOLD,BRASS,5)
        f.transform((0,.081,-.682),X,-pi/2)
        bezel(f,(0,0,0),(.116,.158,.061),RUBY,n=9)
        f.pop()
        f.pop()
    for d in SIDES:
        f.tube([(0,0,-.741),(.264*d,0,-.727),(.462*d,0,-.602),(.596*d,0,-.381)],
               [.097,.064,.049,.001],hue(BRONZE,SUN),BRASS,axis=Z,n=9,m=14)
        for j in range(5):
            x=.149+.067*j
            g=[(x*d,.001,-.688),((x+.039)*d,.024,-.589+.028*j),
               ((x+.116)*d,.001,-.218-.067*j)]
            f.leaf(g,X,.069,hue(PEACH,IVORY),PLUME,LIGHT,.087*d,m=9,n=6)
        f.stroke([(.237*d,0,-.731),(.289*d,0,-.829),(.184*d,0,-.893),
                  (.137*d,0,-.814),(.202*d,0,-.763)], [.027,.041,.029,.02,.003],
                 GOLD,BRASS,14)


def quill(f):
    f.tube([(0,0,-.978),(0,0,-.424),(0,0,.491),(0,0,.941)],
           [.004,.049,.041,.003],hue(BRONZE,LIGHT),BRASS,n=10,m=16)
    f.tube([(0,0,.393),(0,0,.641),(0,0,1.062)],
           [.033,.128,.001],hue(0xEDBB29,IVORY),BRASS,n=6,m=8,flat=True)
    for j in range(4):
        f.transform(axis=Z,angle=pi*.5*j)
        f.stroke([(0,.049,.531),(0,.122,.654),(0,.012,1.036)],
                 [.017,.026,.001],SKY,EDGE,10)
        for i in range(7):
            x=.041+.031*i
            z=.51-.143*i
            f.leaf([(0,0,z),(x,.016,z-.16),(x+.073,.021,z-.21),
                    (.318+.043*cos(i*.79),-.021,z-.425)],
                   Z,.116,hue(PEACH,IVORY),PLUME,LIGHT,.461,m=10,n=6)
        f.stroke([(0,.001,.484),(.198,0,.298),(.318,-.017,.019)],
                 [.033,.029,.002],GOLD,BRASS,8)
        f.pop()
    f.gem((0,0,.453),(.089,.089,.139),SKY,GLASS,n=10,m=5,flat=True)


def aegis(f):
    # Freestanding front and back of a ridged breastplate, slotted waist
    # lames and flared guards. No character is embedded in the piece.
    profile=[(.254,.193,-.883),(.344,.238,-.726),(.379,.292,-.292),
             (.518,.343,.171),(.581,.284,.472),(.384,.221,.677),(.24,.193,.704)]
    def suit(t,v):
        w,d,y=spline(profile,t)
        a=v*tau
        return w*sq(cos(a),.813),y+.048*cos(a*4),d*sq(sin(a),.752)
    f.grid(19,24,lambda t,v:blend(LAPIS,SILVER,.69*t),METAL,suit)
    for j in range(4):
        f.stroke(lambda t:suit(.067+.091*j,t),.026,GOLD if j!=1 else LAPIS,BRASS,24)
    f.stroke(lambda t:suit(1,t),.036,LIGHT,BRASS,24)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        for i in range(3):
            a=i*.12
            f.stroke([(.059,.289+a*.64,.336),(.166,.457+a*.444,.273),
                      (.346,.569+a*.127,.193),(.401,.671,.112)],
                     [.016,.029,.023,.003],AUREATE,BRASS,8)
            f.stroke([(.133,.358+a*.713,.318),(.293,.51+a*.174,.291),
                      (.389,.584,.166)], [.003,.014,.005],LIGHT,BRASS,7)
        f.gem((.532,.431,0),(.303,.227,.367),AUREATE,BRASS,n=14,m=7)
        for j in range(3):
            f.tube([(.431,.372,.291),(.573,.403+.061*j,.332),
                    (.669+.046*j,.516+.071*j,.31),(.847+.076*j,.577+.102*j,.223)],
                   [.013,.043,.033,.002],hue(BRONZE,LIGHT),BRASS,n=6,m=6)
        bezel(f,(.579,.436,.329),(.053,.081,.03),LAPIS,LIGHT,JADE,n=6)
        for j in range(5):
            g=[(.424,.46,.13),(.628,.563,.367-j*.181),
               (1.07-.041*j,.812-.053*j,.35-j*.19)]
            f.leaf(g,Y,.147,hue(BRONZE,SUN),BRASS,LIGHT,.213,m=12,n=7)
        for i in range(3):
            f.stroke([(.541,.521,.053),(.476,.472,.242),(.151,.171,.357),
                      (.034,-.183-.139*i,.344)],
                     [.017,.044,.031,.002],GOLD,BRASS,14)
            g=[(.111,.081,.301),(.336,.112-i*.143,.332),(.531,.226-i*.196,.25),
               (.721,.432-i*.211,.118)]
            f.leaf(g,Y,.112,hue(PEACH,IVORY),PLUME,GOLD,.251,m=9,n=6)
            f.leaf([(.087,.013,-.343),(.316,.079-.147*i,-.297),(.622,.414-.213*i,-.129)],
                   Y,.081,hue(BRONZE,LIGHT),METAL,GOLD,-.029,m=8,n=5)
        f.stroke([(.309,-.752,.174),(.247,-.478,.26),(.211,-.279,.302)],
                 [.014,.036,.008],LIGHT,BRASS,8)
        f.pop()
    f.gem((0,.068,.331),(.199,.387,.109),GOLD,BRASS,n=8,m=5,flat=True)
    bezel(f,(0,.116,.401),(.136,.232,.073),RUBY,n=8)
    flare(f,(0,.13,.501),.122)
    for d in SIDES:
        f.stroke([(.012*d,-.798,.204),(.084*d,-.52,.313),
                  (.036*d,-.258,.389)], [.007,.028,.016],GOLD,BRASS,9)
    bezel(f,(0,-.541,.291),(.054,.121,.026),SKY,GOLD,JADE,n=6)


def talon(f,detail=True):
    """Right hand reaching to +Z. Mirror across YZ for its opposite."""
    n=10 if detail else 6
    f.tube([(0,.041,-1.026),(0,.019,-.755),(.013,.014,-.41),(.019,-.044,-.083)],
           [.164,.196,.225,.321],hue(INK,IRON),HIDE,[.118,.171,.139,.143],
           n=n+2,m=9,power=.69)
    f.gem((.014,-.022,-.094),(.365,.184,.37),MOURN,HIDE,n=n+2,m=7,power=.767)
    for i in range(5):
        if i==4:
            path=[(-.182,-.063,-.226),(-.389,-.179,-.167),(-.541,-.31,.043),
                  (-.516,-.412,.222),(-.351,-.453,.413)]
            w=.101
        else:
            s=i-1.5
            z=.87+.115*(1-abs(s))-.044*(i==3)
            y=.158-.084*abs(s)
            x=.16*s
            path=[(x,-.051,.073),(x*1.21,.011,.24),
                  (x*1.478,y+.091,.51-.041*abs(s)),(x*1.71,y+.041,z-.161),
                  (x*1.63,y-.117,z)]
            w=.083-.006*(i==3)
        f.tube(path,[w,w*.941,w*.821,w*.746,w*.43],hue(MOURN,ASH),HIDE,
               n=n,m=12 if detail else 7,lobes=4)
        # Rigid overlapping knuckles, fine sockets and etched bone ridges.
        for j in (1,2,3):
            p=path[j]
            r=w*(1.21-j*.085)
            f.gem(p,(r,r,r*1.113),ASH if j!=2 else IRON,METAL,n=n,m=4)
            if detail:
                f.band(p,sub(path[j+1],path[j-1]),r*.983,.012,AMETHYST,BRASS,n=9,k=4)
        p=path[-1]
        if i==4:
            nail=[path[-2],p,add(p,(.186,-.031,.073)),add(p,(.339,.05,.149))]
        else:
            nail=[path[-2],p,add(p,(0,-.174,.058)),add(p,(-x*.153,-.361,-.047))]
        f.tube(nail,[.031,w*.869,w*.481,.001],hue(IRON,BONE),METAL,
               n=7,m=8,flat=detail,power=.72)
        if detail:
            for side in SIDES:
                strip=[add(a,(side*r,0,.014)) for a,r in zip(nail,(.012,.061,.032,0))]
                f.stroke(strip,[.008,.012,.009,.001],AMETHYST,EDGE,8)
            # A ridge of cast bronze reinforces the back of each hooked claw.
            a=path[2]
            f.tube([add(a,(0,.044,-.103)),add(a,(0,.081,.004)),
                    add(a,(0,.139,-.053)),add(a,(0,.203,-.146))],
                   [.027,.063,.038,.001],hue(DUSK,AMETHYST),BRASS,n=7,m=7)
            f.gem(add(path[3],(0,.068,.011)),(.028,.031,.047),BLOOD,JADE,n=6,m=4)
            for j in range(2):
                br=add(path[1+j],(0,w,0))
                en=add(path[2+j],(0,w*.827,0))
                f.tube([br,add(mix(br,en,.31),(0,.015,0)),en],[.018,.049,.003],
                       hue(IRON,ASH),BRASS,n=6,m=4,power=.663)
        f.stroke([add(a,(w*.411,0,0)) for a in nail[:-1]]+[nail[-1]],
                 [.007,.011,.006,.001],SOUL,EDGE,7)
        if i!=4:
            f.stroke([(.087*(i-1.5),.169,-.411),(x,.168,-.054),
                      (x*1.221,.109,.236),add(path[2],(0,w,0))],
                     [.017,.031,.011,.008],AMETHYST,METAL,9)
            f.gem((x,.181,-.071),(.026,.019,.054),SOUL,EYE,n=5,m=3)
    for j in range(3):
        z=-.926+.163*j
        f.band((0,.026,z),Z,.214+.016*j,.043,ASH if j!=1 else PLUM,METAL,n=14,k=5)
    for i in range(7):
        f.transform(axis=Z,angle=i*tau/7)
        f.tube([(0,.192,-.357),(0,.261,-.582),(0,.337,-.777),(0,.336,-1.124)],
               [.071,.143,.124,.003],hue(IRON,VEIL),METAL,
               [.046,.058,.037,.001],n=6,m=7,power=.62)
        f.stroke([(0,.224,-.357),(0,.321,-.582),(0,.383,-.777),(0,.336,-1.124)],
                 [.007,.023,.012,.002],AMETHYST,BRASS,7)
        f.pop()
    if detail:
        for d in SIDES:
            f.stroke([(.31*d,-.028,-.219),(.336*d,.041,-.103),(.269*d,.139,.028),
                      (.144*d,.214,.111),(.044*d,.202,.091)],
                     [.012,.042,.031,.024,.003],ASH,METAL,13)
            for j in range(3):
                a=.102+j*.081
                f.gem((a*d,.139-j*.019,-.306),(.05,.047,.087),AMETHYST if j else SOUL,
                      JADE,n=6,m=4,flat=True)
    f.transform((0,.176,-.201),X,-pi/2)
    bezel(f,(0,0,0),(.083,.139,.039),SOUL,ASH,EYE)
    if detail:
        for d in SIDES:
            f.stroke([(.047*d,.185,.041),(.168*d,.113,.012),
                      (.181*d,-.096,.012),(.094*d,-.217,.021),
                      (.149*d,-.273,.023)], [.003,.026,.021,.014,.003],
                     BONE,METAL,13)
    f.pop()


def mask(f,detail=True):
    # Inset eyes, a split brow, hard-edged cheeks and a second, free lower jaw.
    n=12 if detail else 8
    f.gem((0,.049,-.041),(.333,.361,.306),INK,HIDE,n=n+2,m=9)
    f.gem((0,-.22,.071),(.249,.258,.201),IRON,METAL,n=n,m=5,power=.67)
    f.gem((0,-.227,.236),(.207,.147,.092),INK,STONE,n=n,m=6,power=.664)
    f.gem((0,.167,.201),(.201,.216,.082),MOURN,METAL,n=n,m=5,power=.64)
    bezel(f,(0,.231,.277),(.061,.118,.052),BLOOD,ASH,EYE,n=6)
    f.tube([(0,.177,.23),(0,.047,.297),(0,-.134,.391)],
           [.068,.042,.007],hue(ASH,BONE),METAL,n=6,m=5,power=.591)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        f.tube([(.016,.035,.264),(.192,.121,.273),(.321,.221,.175),
                (.421,.278,.095)], [.036,.069,.038,.003],
               hue(BONE,VEIL),METAL,n=n,m=8,power=.671)
        f.tube([(.049,-.071,.264),(.19,-.108,.271),(.294,-.067,.191),
                (.387,.044,.043)], [.018,.061,.041,.004],hue(BONE,IRON),METAL,n=n,m=7)
        f.tube([(.061,-.003,.276),(.137,.011,.289),(.264,.079,.248)],
               [.006,.045,.002],SOUL,EYE,n=7,m=7)
        f.gem((.136,.012,.293),(.011,.041,.034),INK,GLASS,n=6,m=4)
        f.stroke([(.298,-.061,.197),(.243,-.223,.226),(.169,-.374,.173),
                  (0,-.501,.161)], [.016,.045,.041,.006],ASH,METAL,11)
        for i in range(3):
            x=.044+i*.056
            f.tube([(x,-.143+.027*i,.268),(x,-.168,.331),
                    (x-.011,-.236-.038*(i==2),.332)], [.04,.024,.002],
                   BONE,JADE,n=6,m=5)
        f.tube([(.169,-.325,.161),(.22,-.291,.303),(.236,-.183,.368),
                (.217,-.108,.378)],[.049,.046,.022,.002],hue(ASH,BONE),METAL,n=7,m=8)
        if detail:
            for j in range(2):
                f.tube([(.226,.147,.021),(.412,.289-.121*j,-.06),
                        (.434+.198*j,.518-.184*j,-.142),(.304+.263*j,.719-.19*j,-.086)],
                       [.102,.087,.039,.001],hue(IRON,AMETHYST),METAL,n=9,m=10,lobes=5)
                f.stroke([(.236,.181,.093),(.421,.31-.121*j,.028),
                          (.427+.204*j,.512-.184*j,-.098),(.304+.263*j,.719-.19*j,-.086)],
                         [.014,.018,.009,.001],SOUL,EDGE,11)
            f.band((.312,-.139,.009),Z,.109,.013,ASH,BRASS,n=12,k=4)
            f.gem((.312,-.312,.009),(.032,.098,.032),SOUL,JADE,n=6,m=4,flat=True)
        f.pop()


def mantle(f):
    # A floor-length, pleated cape in twelve gores. Neighbouring panels
    # share their shoulders and diverge into torn ribbons below the knees.
    widths=(1,.713,.981,.82,.921,.71,.956,.782,.868,.772,.851,.924)
    for i,hem in enumerate(widths):
        def cloth(t,v):
            u=(i+v)/12
            a=2.283*(u*2-1)
            fray=max(0,t-.364)**1.68
            h=t+fray*(2.5*(hem-1)+.164*sin(7*v+1.337*i)+.053*sin(17*v+i))
            r=spline([.292,.745,.624,.652,.921,1.207],t)
            pleat=.073*cos(u*tau*17+t*4.61)+.026*sin(7.72*t+32*u*tau)
            a=a+fray*.164*(v-.5)+.318*t*t+.116*t*sin(6*u+3*t)
            return ((r+pleat)*sin(a),.817-2.242*h,
                    -(r*.64+pleat)*cos(a)-.154-.411*t*t)
        def shade(t,v):
            return blend(INK,VEIL,.067+.144*sin(v*pi)+.47*t**5)
        f.bind(1,[0,.084,.272,.546,.889])
        f.grid(16,6,shade,SILK,cloth,False)
        for v in ((0,1) if i in (0,11) else (.14,)):
            f.stroke(lambda t:cloth(t,v),[.005,.012,.016,.004,.001],
                     AMETHYST if i in (0,11) else MOURN,METAL,18)
        # A ragged inner lining in cold blue and violet.
        def lining(t,v):
            x,y,z=cloth(t,v)
            return x*.921,y-.18*t*(.6+.4*sin(i*3)),z*.97
        f.grid(10,4,hue(INK,0x24355E),GHOST,lining,False)
    f.bind()


def cincture(f):
    # Chitin belt suspending nine torn panels. Each has a different tear
    # line and its inside shows when the wearer turns.
    f.transform((0,-.274,-.097),scale=(1,.97,.661))
    f.band((0,0,0),Y,.34,.075,IRON,METAL,n=24,k=6)
    for y in (-.071,.071):
        f.band((0,y,0),Y,.342,.016,ASH,BRASS,n=24,k=4)
    f.pop()
    for i in range(9):
        a=(i-4)*.399
        u=.312*sin(a)
        v=.231*cos(a)-.085
        reach=.91+.337*sin(i*2.216)+.097*sin(i*4.92)
        g=[(u,-.247,v),(u*1.218,-.496,v+.057),
           (u*1.47+.126,-.808,v+.014),(u*2.016+.181,-.966,v-.063),
           (u*2.204+.064,-.928-.416*reach,v-.324)]
        f.bind(1,[0,.088,.325,.564])
        f.leaf(g,(cos(a),0,-sin(a)),[.089,.151,.128,.079,.002],
               hue(MOURN,INK),SILK,VEIL,.547*sin(i*2.64),m=13,n=5,wave=.061)
        f.bind()
        f.gem((u*1.167,-.273,v+.048),(.062,.081,.054),ASH,METAL,n=6,m=4)
    bezel(f,(0,-.274,.207),(.069,.128,.057),AMETHYST,ASH,JADE,n=6)
    for d in SIDES:
        for j in range(5):
            t=j/4
            p=((.083+.282*t)*d,-.297-.137*sin(t*pi),.183-.117*t)
            f.band(p,Z if j%2 else Y,.056,.011,ASH,BRASS,n=8,k=4)


def cuirass(f):
    f.tube([(0,-.87,-.237),(0,-.463,-.179),(0,.143,-.089),(0,.507,-.102),
            (0,.737,-.013)], [.037,.291,.382,.551,.194],hue(INK,MOURN),METAL,
           [.026,.151,.224,.217,.176],n=18,m=15,power=.787)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        for i in range(5):
            y=.416-.149*i
            w=.466-.043*i
            z=.228-i*.026
            f.tube([(.006,y-.162,z),(.174,y-.067,z+.028),(w,y,.066),
                    (w+.091,y+.137,-.156)],
                   [.038,.084,.071,.002],hue(ASH,IRON),METAL,
                   [.033,.075,.067,.002],axis=Y,n=7,m=9,power=.574)
            f.stroke([(.012,y-.182,z+.013),(.173,y-.099,z+.103),
                      (w,y-.039,.104),(w+.091,y+.137,-.156)],
                     [.003,.012,.017,.002],PLUM,EDGE,8)
        # Hinged shoulder cups and hooked projections sweep behind the hood.
        f.gem((.561,.531,-.02),(.332,.238,.264),IRON,METAL,n=10,m=6)
        for j in range(3):
            x=.437+j*.112
            f.tube([(x,.442,.094),(x+.137,.673,.063),
                    (x+.289,.902-j*.165,-.057),(x+.379,.999-j*.157,-.293)],
                   [.041,.124,.067,.002],hue(PLUM,ASH),METAL,
                   [.031,.084,.051,.002],n=8,m=8,power=.628)
            f.stroke([(x,.44,.153),(x+.103,.676,.187),
                      (x+.282,.902-j*.165,.02),(x+.379,.999-j*.157,-.293)],
                     [.003,.014,.008,.002],AMETHYST,EDGE,m=8)
        bezel(f,(.547,.536,.238),(.068,.101,.044),SOUL,ASH,EYE,n=6)
        f.pop()
    bezel(f,(0,.268,.266),(.115,.179,.076),BLOOD,ASH,EYE)


def cowl(f):
    def fold(t,v):
        a=(2*v-1)*2.427
        r=spline([.567,.398,.442,.379,.147,.004],t)
        r*=1+.047*sin(12*a+t*4)
        return (sin(a)*r,.435+t*.998+.091*sin(t*pi)*cos(a)-.29*(1-t)**4*cos(2*a),
                -cos(a)*r-.146+.172*sin(t*pi)-.279*t**3)
    f.grid(22,32,hue(MOURN,INK),SILK,fold,False)
    for d in (0,1):
        f.stroke(lambda t:fold(t,d),[.011,.031,.037,.015,.002],ASH,METAL,22)
        f.stroke(lambda t:fold(t,.953 if d else .047),[.006,.017,.008,.002],PLUM,EDGE,22)
    for d in SIDES:
        f.stroke(lambda t:fold(t,.5+d*(.01+.147*sin(pi*t)**1.346)),
                 [.002,.017,.021,.011,.001],ASH,BRASS,19)
        for k in range(3):
            f.stroke(lambda t:fold(t*.493+.057*k,.5+d*(.151*t+.013*k)),
                     [.002,.017,.012,.003],VEIL,EDGE,13)
    # The rear clasp follows the base of the cowl.
    f.transform((0,.618,-.667),Y,pi)
    bezel(f,(0,0,0),(.092,.123,.047),SOUL,IRON,JADE,n=6)
    for d in SIDES:
        for j in range(3):
            f.leaf([(0,-.047,0),(.136*d,.031-.068*j,.023),
                    ((.274+.042*j)*d,.177-.169*j,-.087)],
                   Y,.041,hue(VEIL,BONE),METAL,ASH,.31*d,m=9,n=5)
    f.pop()
    f.transform((0,.937,.156),X,.101,scale=.824)
    mask(f)
    f.pop()


def apparition(f):
    mantle(f)
    cuirass(f)
    cincture(f)
    cowl(f)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        f.tube([(.477,.561,-.034),(.703,.281,-.114),(.842,-.041,.032),(.899,-.092,.382)],
               [.181,.164,.137,.102],hue(MOURN,INK),HIDE,n=12,m=12,lobes=5)
        # Riveted elbow couter with three interlocking plates and a torn cuff.
        for j in range(3):
            p=(.662+.063*j,.348-.129*j,-.108)
            f.transform(p,Z,.386)
            f.gem((0,0,0),(.187,.093,.182),IRON,METAL,n=10,m=5,power=.642)
            f.band((0,.011,0),Y,.183,.021,ASH,BRASS,n=12,k=4)
            f.gem((.146,.061,.017),(.068,.058,.031),BLOOD if j==1 else PLUM,JADE,n=6,m=3)
            f.pop()
        f.tube([(.833,.047,-.028),(.893,-.047,-.17),(.905,-.073,-.327),
                (1.032,.045,-.569)], [.083,.139,.075,.004],
               hue(MOURN,ASH),METAL,n=8,m=10,power=.664)
        # Detached strips of the vambrace flutter from the elbow.
        f.bind(1,[0,.026,.234,.481])
        for j in range(4):
            x=.725+.036*j
            f.leaf([(x,.17,.016),(x+.115,-.068,.113),(x+.151+.061*j,-.282,-.126),
                    (x+.097*j,-.591-.119*j,-.409)],
                   X,.111,hue(INK,VEIL),SILK,ASH,.312*j,m=11,n=5)
        f.bind()
        f.transform((.907,.016,.641),X,-.163,scale=.572)
        f.transform(axis=Y,angle=.157)
        talon(f,False)
        f.pop()
        f.pop()
        f.pop()


def miasma(f):
    for d in SIDES:
        f.transform(scale=(d,1,1))
        for j in range(4):
            x=.492+.091*j
            path=[(x,.583,-.014),(.994,.63,.041),(1.236,.636+.063*j,-.141),
                  (1.14,.966+.044*j,-.381),(1+.132*j,1.351,-.269),
                  (1.211+.141*j,1.728-.142*j,-.673)]
            f.bind(6,[0,.062,.366,.873])
            f.tube(path,[.023,.072,.109,.046,.078,.002],hue(PLUM,SOUL),TRAIL,
                   [.012,.087,.044,.072,.002],n=7,m=21,twist=2.2)
            f.stroke(path,[.001,.017,.007,.009,.001],VEIL,MIST,17)
        for j in range(4):
            path=[(.153*j,-.243,-.227),(.439+.126*j,-.722,.01),(.517+.227*j,-1.047,.036),
                  (.277+.251*j,-1.24-.131*j,-.084),(.49+.271*j,-1.427-.128*j,-.318)]
            f.bind(1,[0,.126,.324,.753])
            f.tube(path,[.008,.093,.044,.071,.003],hue(MOURN,PLUM),TRAIL,
                   [.017,.053,.074,.006],n=6,m=18,twist=2.726)
        f.bind()
        f.pop()


def wraith(f):
    f.transform((0,0,.526),X,-.136,scale=.861)
    mask(f)
    f.pop()
    f.tube([(0,-.06,-1.13),(.137,-.139,-.742),(.049,.066,-.29),
            (0,0,.092),(0,0,.431)],
           [.006,.126,.237,.331,.273],hue(PLUM,INK),GHOST,n=12,m=21,lobes=5)
    for j in range(9):
        f.transform(axis=Z,angle=j*tau/9)
        g=[(0,.191,.611),(.062,.331,.372),(.121,.453,.062),
           (.219,.394,-.29),(.043,.227,-.621),(.151,.198,-.763-.263*sin(3.147*j+.1*j))]
        f.bind(1,[0,.037,.139,.389,.634])
        f.tube(g,[.011,.071,.116,.093,.036,.001],
               hue(INK,VEIL),SILK,[.017,.073,.039,.001],n=7,m=15,twist=1.346)
        f.leaf(g,Y,.108,hue(0x53CBE9,PLUM),TRAIL,None,.461,13,5)
        f.stroke(g,[.012,.021,.013,.001],SOUL,MIST,13)
        f.bind()
        f.pop()


def block(f,p,r,col,style=STONE):
    # Dressed stone, cut corners and a narrow bevel on both caps.
    x,y,z=p
    a,b,c=r
    def stone(t,s):
        u=round(5*t)
        k=(.007,.836,1.,1.,.836,.007)[u]
        h=(-1,-1,-.776,.776,1,1)[u]
        theta=tau*s+pi/8
        return (x+a*k*sq(cos(theta),.316),y+b*h,z+c*k*sq(sin(theta),.316))
    f.grid(5,8,col,style,stone,flat=True)


def gate_post(f):
    block(f,(0,-.386,0),(.167,1.023,.174),IRON)
    for y,w,h in ((-1.426,.306,.083),(-1.288,.261,.069),(-1.132,.212,.103),
                  (.516,.212,.056),(.612,.251,.051)):
        block(f,(0,y,0),(w,h,w),ASH if y in (-1.426,-1.132,.612) else DUSK)
    for d in SIDES:
        f.transform(axis=Y,angle=pi if d<0 else 0)
        for x in SIDES:
            f.stroke([(.124*x,-1.106,.153),(.124*x,.522,.153)],.024,ASH,METAL,1)
        for j in range(5):
            # Carved spirit-script. Each ideogram has its own return stroke.
            y=.374-j*.292
            f.stroke([(-.069,y,.185),(.062,y-.066,.185),(.017,y-.082,.185),
                      ((.071 if j%2 else -.066),y-.169,.185)],.011,SOUL,EDGE,3)
            f.stroke([(.012,y+.023,.185),(-.021,y-.131,.185)],.009,AMETHYST,EDGE,1)
        for i in range(3):
            y=-.913+i*.618
            f.gem((0,y,.175),(.057,.093,.041),VEIL,JADE,n=5,m=2)
        f.pop()


def guardian(f):
    # Low relief of a sealed mouth over each face of the entry.
    f.gem((0,.891,.274),(.284,.231,.164),IRON,METAL,n=12,m=6,power=.797)
    bezel(f,(0,1.018,.419),(.058,.081,.034),BLOOD,ASH,EYE,6)
    f.band((0,.658,.429),Z,.094,.016,BONE,BRASS,n=12,k=4)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        f.stroke([(.012,.869,.434),(.182,.94,.379),(.238,.976,.318),
                  (.46,1.034,.307)], [.031,.063,.038,.001],ASH,METAL,8)
        f.tube([(.046,.844,.414),(.127,.854,.421),(.206,.898,.384)],
               [.004,.033,.002],SOUL,EYE,n=6,m=4)
        f.tube([(.154,.817,.343),(.173,.742,.416),(.123,.651,.466)],
               [.053,.025,.001],BONE,METAL,n=6,m=5)
        for j in range(2):
            f.stroke([(.147,.772,.337),(.353,.719+.104*j,.312),
                      (.56,.858-.063*j,.303),(.842,.831+.077*j,.29)],
                     [.031,.037,.021,.002],AMETHYST,METAL,6)
        f.stroke([(.761,.31,.147),(.587,.529,.214),(.339,.598,.223),
                  (.272,.679,.207)], [.027,.062,.041,.009],ASH,STONE,6)
        f.gem((.838,.861,.257),(.071,.068,.028),SOUL,GLASS,n=6,m=3)
        f.pop()


def threshold(f):
    # Both sides are finished. The opening has real depth and stays clear.
    for d in SIDES:
        f.transform((.924*d,0,0))
        gate_post(f)
        f.pop()
    for y,h,w,c in ((.713,.094,1.183,ASH),(.864,.116,1.214,INK),(1.023,.067,1.283,IRON)):
        block(f,(0,y,0),(w,h,.276),c)
    for d in SIDES:
        f.transform(axis=Y,angle=0 if d>0 else pi)
        guardian(f)
        def eave(t,v):
            x=v*2-1
            return (x*(1.454-.293*t),1.089+.341*t**1.38+.311*x**6*(1-.47*t),
                    .464*(1-t))
        f.grid(6,24,hue(IRON,MOURN),STONE,eave,False)
        f.grid(1,24,hue(DUSK,ASH),METAL,
               lambda t,v:add(eave(0,v),(0,-.081*t,0)),False)
        for i in range(13):
            f.stroke(lambda t:eave(t,i/12),.023,ASH if i%3==0 else VEIL,METAL,4)
        f.stroke(lambda t:eave(0,t),.019,AMETHYST,EDGE,17)
        f.pop()
    # Soffit and end gables give the roof a solid underside in low views.
    f.grid(2,24,DUSK,STONE,lambda t,v:((2*v-1)*1.454,
           1.008+.311*(2*v-1)**6,.464*(2*t-1)),False)
    for side in SIDES:
        f.transform(scale=(side,1,1))
        for face in SIDES:
            f.grid(1,7,ASH,STONE,lambda t,v:mix((1.454,1.319,.464*(1-v)*face),
                   (1.454-.293*v,1.4+.341*v**1.38-.146*v,.464*(1-v)*face),t),False)
            f.stroke([(.824,-1.201,.207*face),(.671,-1.119,.227*face),
                      (.703,-.971,.184*face),(.821,-.787,.184*face)],
                     [.039,.048,.033,.002],ASH,METAL,10)
            f.stroke([(1.009,-1.201,.207*face),(1.144,-1.119,.227*face),
                      (1.129,-.971,.184*face),(1.02,-.787,.184*face)],
                     [.039,.048,.033,.002],ASH,METAL,10)
            f.gem((.924,-1.176,.221*face),(.071,.084,.047),AMETHYST,JADE,n=6,m=4)
            # Arched collar carved into each return.
            f.stroke([(.76,.036,.134*face),(.684,.296,.14*face),
                      (.442,.511,.141*face),(.018,.652,.142*face)],
                     [.028,.048,.041,.024],VEIL,STONE,12)
            f.stroke([(.731,.152,.169*face),(.531,.456,.19*face),
                      (.292,.554,.199*face)],
                     [.004,.012,.001],SOUL,EDGE,11)
            for i in range(3):
                x=.529+.118*i
                f.gem((x,.523,.225*face),(.051,.057,.036),AMETHYST,GLASS,n=5,m=2)
        for i in range(6):
            a=i*tau/6
            p=radial(a,.261,.098)
            f.stroke([(1.291,.444,0),add(p,(1.291,.118,0)),add(p,(1.291,-.088,0)),
                      (1.291,.123,0)], [.007,.013,.012,.005],IRON,BRASS,m=6)
        f.band((1.291,.285,0),Y,.103,.011,VEIL,BRASS,n=12,k=4)
        f.gem((1.291,.011,0),.044,AMETHYST,GLASS,n=6,m=3)
        for j in range(4):
            a=j*pi/2
            f.stroke([(1.291,.005,0),add((1.291,-.151,0),radial(a,0,.032))],
                     [.014,.001],PLUM,SILK,m=2)
        f.pop()
    # Gabled ridge and swept gargoyles, with two hanging lamps.
    f.stroke([(-1.21,1.609,0),(-.874,1.474,0),(0,1.437,0),(.874,1.474,0),
              (1.21,1.609,0)], .061,ASH,STONE,19)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        for v in SIDES:
            f.tube([(.803,1.126,.434*v),(1.128,1.205,.443*v),
                    (1.344,1.382,.447*v),(1.432,1.566,.477*v)],
                   [.021,.058,.031,.001],hue(IRON,BONE),METAL,n=6,m=7)
        f.tube([(1.041,.756,0),(1.327,.911,0),(1.394,1.359,0)],
               [.061,.042,.051],IRON,STONE,n=6,m=6)
        f.stroke([(1.291,.856,0),(1.291,.393,0)],.017,ASH,BRASS,4)
        for i in range(4):
            axis=Z if i%2 else X
            f.band((1.291,.758-.088*i,0),axis,.057,.012,ASH,METAL,n=8,k=4)
        f.gem((1.291,.278,0),(.092,.176,.092),SOUL,JADE,n=7,m=6,power=.646)
        for y in (.106,.45):
            block(f,(1.291,y,0),(.105,.04,.105),ASH,METAL)
        f.stroke([(1.291,.115,0),(1.291,-.108,0)],[.032,.008],VEIL,SILK,3)
        f.pop()


KITS={6:{0:seraph,1:grace,2:sword,3:quill,4:aegis},12:{0:apparition,1:miasma,2:talon,3:wraith,4:threshold}}
