"""Equipment and spell sculptures for the boss encounters. Built from geometry only.

All grips, edges, brow plates and guards are drawn on both sides or closed.
Attacks follow +Z. Upright implements are stored point-up. The local origin
of a fan tail is its midpoint, with its root on the negative Z end.
"""
from forge import *

GOLD=0xF1A128
GILT=0xFFD175
SUN=0xFFF4C9
BRONZE=0x965020
BONE=0xD9BF99
PEARL=0xFFE6C9
RUST=0x724036
VERMILION=0xD31E13
RED=0xEA1422
RUBY=0xAE0A30
WINE=0x4A091F
INK=0x120E1C
DUSK=0x23223B
BASALT=0x393848
SHALE=0x62544D
IRON=0x68768C
COPPER=0xBE6635
VIOLET=0x602B85
AMETHYST=0xAC6EE6
VIDA=0x5BD83E
JADEITE=0x00A885
MINT=0x77FFBF
SEA=0x14586E
DEEP=0x111C52
LAPIS=0x1155BD
SKY=0x42B6F6
AQUA=0x32EBDD
FROST=0xC4F7FF
SILVER=0xC9CEE8
SPLIT,FIRE,TRAIL,LACE=28,29,30,31


def jewel(f,p,r,col,frame=GOLD,style=GLASS,n=8):
    x,y,z=p
    a,b,c=r
    f.gem(p,(a*1.22,b*1.21,c),frame,BRASS,n=n,m=5,power=.713)
    f.gem((x,y,z+c*.69),r,col,style,n=n,m=4,flat=True)
    f.gem((x-a*.31,y+b*.28,z+c*1.43),(a*.163,b*.143,c*.136),SUN,EDGE,n=5,m=3)


def ridge(f,g,w,c,style=METAL,n=12,depth=.48,axis=X):
    f.tube(g,w,c,style,lambda t:spline(w,t)*depth,axis=axis,n=6,m=n,power=.731)


def grip(f,base,top,r,leather,trim,twist=2,staff=False):
    """An upright fluted grip with raised collars and a counterweight."""
    h=top-base
    f.tube([(0,base,0),(0,top,0)],r,leather,SILK,n=14,m=13,lobes=6)
    for j in range(4):
        a=j*pi/2
        f.stroke(lambda t:radial(a+twist*pi*t,base+t*h,r),
                 [.006,.009,.006],trim,METAL,22)
    for j in (0,.046,.207,.811,.943,1.):
        y=base+h*j
        f.band((0,y,0),Y,r*1.124,.017 if staff else .011,trim,BRASS,n=12,k=5)
    f.gem((0,base,0),(r*1.51,r*1.77,r*1.51),trim,METAL,n=10,m=6,flat=True)


def blade(f,y0,y1,w,c,edge,core,rows=18):
    """Split fuller, hard shoulders and tapered central cutting point."""
    def point(t,v):
        r=spline(w,t)
        b=round(v*8)
        x=(-1,-.74,-.41,-.272,0,.272,.41,.74,1)[b]
        z=(.008,.272,.308,.257,.406,.257,.308,.272,.008)[b]
        return x*r,y0+(y1-y0)*t,z*r
    def tint(t,v):
        return blend(c,edge,clamp(2.4*abs(v-.5)-.43))
    for d in SIDES:
        f.transform(axis=Y,angle=pi if d<0 else 0)
        f.grid(rows,8,tint,METAL,point,False,True)
        for side in SIDES:
            f.stroke(lambda t:add(point(t,.5+side*.375),(0,0,.005)),
                     [.015,.019,.009,.002],edge,BRASS,rows)
        f.stroke(lambda t:add(point(t,.5),(0,0,.006)),[.018,.015,.009,.001],core,EDGE,rows)
        f.pop()


def barb(f,path,w,base,tip,n=9,m=12,style=METAL):
    f.tube(path,w,hue(base,tip),style,n=n,m=m,lobes=5)


def fox(f):
    # A hollow lacquer festival mask. The cheek curls rise past the outer
    # corners of the cut-through eye sockets. No head sits behind the shell.
    for d in SIDES:
        f.transform(scale=(d,1,1))
        def socket(t,v):
            a=tau*v
            k=cos(a);h=sin(a)
            x=.421+k*(.317+.112*t)
            y=.062+.169*k+sq(h,.77)*(.107+t*(.252+.117*k))
            z=.219+.073*sin(t*pi)-.391*x*x
            return x,y,z
        f.grid(9,30,lambda t,v:blend(PEARL,0xDF9369,.626*t*t+.183*cos(v*tau)),
               JADE,socket)
        for t in (0,1):
            f.grid(1,30,BRONZE,METAL,
                   lambda u,v:add(socket(t,v),(0,0,-.068*u)),False)
            f.stroke(lambda v:socket(t,v),.021,GOLD if t else WINE,METAL,30)
        f.grid(3,30,RUST,BRASS,lambda t,v:add(socket(t,v),(0,0,-.068)))
        ridge(f,[(.031,.067,.289),(.218,.28,.27),(.524,.378,.209),
                 (.836,.597,.05),(1.047,.944,-.15)],[.03,.092,.076,.051,.001],
              hue(RUBY,VERMILION),HIDE,18,.52,Y)
        f.stroke([(.012,.037,.338),(.218,.301,.316),(.527,.421,.229),
                  (.839,.639,.076),(1.047,.944,-.15)],
                 [.011,.039,.026,.019,.002],GILT,BRASS,16)
        for i in range(2):
            z=.16-.13*i
            x=.509+.194*i
            g=[(x-.1,.283+.076*i,z+.106),(x+.079,.334+.15*i,z+.073),
               (x+.162,.43+.133*i,z+.04),(x+.194,.579+.111*i,z-.016),
               (x+.11,.594+.111*i,z-.029),(x+.093,.538+.124*i,z+.007)]
            f.tube(g,[.014,.022,.017,.013,.006,.001],hue(GOLD,SUN),BRASS,n=6,m=14)
        for i in range(3):
            f.stroke([(.196,-.194-.056*i,.253),(.463,-.152-.091*i,.195),
                      (.733,-.039-.073*i,.09),(.871+.13*i,.216-.187*i,-.053)],
                     [.036,.042,.029,.002],VERMILION if i!=1 else GOLD,METAL,11)
        f.bind(6,[.0,.127,.225,.399])
        for j in range(3):
            g=[(.504,.271,.105),(.638+.083*j,.543-.145*j,.064),
               (.87+.171*j,.691-.182*j,-.108),
               (.977+.142*j,.943-.212*j,-.151),(.964+.123*j,1.19-.208*j,-.29)]
            f.tube(g,[.012,.111,.087,.062,.001],hue(VERMILION,GILT),FIRE,n=9,m=16,twist=1.4)
        f.bind()
        jewel(f,(.824,.117,-.018),(.091,.114,.057),RUBY)
        f.bind(15,[0,.29,.74])
        f.stroke([(.845,.127,-.037),(.976,-.217,-.063),(.914,-.512,-.101)],
                 .012,GOLD,BRASS,8)
        f.bind(15,.74)
        f.gem((.914,-.572,-.101),(.061,.114,.061),RUBY,JADE,n=7,m=5,flat=True)
        for i in range(4):
            f.stroke([(.914,-.65,-.101),(.881+.03*i,-.876+.027*i,-.074)],
                     [.013,.004],VERMILION,SILK,4)
        f.bind()
        f.pop()
    f.tube([(0,-.43,.526),(0,-.258,.383),(0,.111,.227),(0,.383,.186)],
           [.043,.209,.182,.017],PEARL,JADE,[.043,.102,.112,.018],
           n=12,m=13,power=.61)
    for d in SIDES:
        for j in range(2):
            f.stroke([(.017*d,.086,.331),((.093+.037*j)*d,.017,.372-.027*j),
                     ((.134+.016*j)*d,-.154-.063*j,.427),
                     ((.049+.04*j)*d,-.26-.04*j,.49)],
                     [.008,.017,.019,.002],GOLD if j==0 else VERMILION,BRASS,11)
    f.gem((0,-.437,.535),(.104,.068,.077),WINE,METAL,n=12,m=6,power=.651)
    jewel(f,(0,.123,.352),(.097,.207,.063),VERMILION,GOLD,EYE)


def brush(f):
    # A groomed winter brush with a tapering white flag, wind following
    # the root-to-tip axis. Offset guard hairs overlap in shingled rows.
    spine=[(0,-.146,-1.216),(.021,.055,-.923),(.014,.181,-.538),
           (-.052,.073,-.023),(-.13,-.083,.449),(-.082,-.012,.894),(.128,.267,1.211)]
    radius=[.074,.178,.287,.321,.313,.164,.003]
    def tint(t,s):
        root=blend(RUST,0xF45817,clamp(t*2.5))
        return blend(root,PEARL,clamp(9*(t-.671)+.248*sin(6*tau*s)))
    f.bind(1,[.0,.078,.172,.367,.53])
    f.tube(spine,radius,tint,FUR,n=20,m=32,twist=.431,lobes=9)
    for j in range(7):
        n=(9,11,13,14,14,11,7)[j]
        for i in range(n):
            a=tau*(i+.391*j)/n
            t0=.047+.106*j+.026*sin(1.41*i+j)
            length=.244+.042*cos(i*2.44)
            def strand(t):
                u=min(1,t0+t*length)
                r=spline(radius,u)*(.867+.23*t)+.068*t+.036*sin(i*3.562+j)*t
                return add(spline(spine,u),(r*cos(a+t*.16),r*sin(a+t*.16),0))
            f.bind(1,lambda t:spline([0,.078,.172,.367,.53],min(1,t0+t*length)))
            f.leaf(strand,(-sin(a),cos(a),0),.099 if j in (2,3,4) else .078,
                   lambda t,s:tint(t0+t*length,a/tau),FUR,None,.341,m=9,n=5,wave=.056)
            if i%2==0:
                f.stroke(strand,[.016,.024,.011,.001],hue(0xF17418 if j<5 else BONE,
                         0xFF9C46 if j<4 else SUN),FUR,9)
    f.bind()


def crescent(f):
    # Horizontal chord, paired inward hooks, and a double bevel along the
    # broad outer curve. The matching opposite blade is instanced at runtime.
    def moon(t,v):
        a=(t-.5)*3.722
        k=.056+.944*sin(pi*t)**.71
        u=.393*k*(v-.32)
        return (1.197+u)*sin(a),(1.11+u)*cos(a)-.629,.078*k*sin(v*pi)
    def pigment(t,v):
        if v>.68:
            return blend(WINE,RED,(v-.68)*3.1)
        return blend(INK,VIOLET,v)
    for d in SIDES:
        f.transform(scale=(1,1,d))
        f.grid(43,12,pigment,METAL,moon,False)
        for j,tint in ((1,GOLD),(.71,VERMILION),(.18,AMETHYST)):
            f.stroke(lambda t:moon(t,j),[.003,.016,.021,.019,.002],tint,
                     EDGE if j==.71 else METAL,41)
        for side in SIDES:
            for i in range(5):
                start=.5+side*(.049+.056*i)
                g=[add(moon(start+.023*side,.202),(0,0,.011)),add(moon(start,.437),(0,0,.011)),
                   add(moon(start+.026*side,.629),(0,0,.011))]
                f.stroke(g,[.002,.016,.006],GOLD,BRASS,5)
            x=side*.434
            f.stroke([(x,.302,.067),(.131*side,.278,.079),(.219*side,.551,.07),
                      (side*.434,.507,.081),(.308*side,.386,.092)],
                     [.011,.037,.027,.021,.003],GILT,BRASS,17)
        jewel(f,(0,.484,.081),(.118,.164,.067),RED)
        f.pop()
    f.transform((0,.022,0),Z,pi/2)
    grip(f,-.461,.456,.059,INK,BRONZE)
    f.pop()
    for d in SIDES:
        f.transform(scale=(d,1,1))
        ridge(f,[(.392,.016,0),(.612,.051,0),(.859,.133,0),(1.066,-.201,0)],
              [.046,.103,.071,.008],hue(WINE,VIOLET),METAL,14,.53,Y)
        f.stroke([(.412,.055,.041),(.601,.137,.058),(.869,.151,.052),
                  (1.097,-.266,.019)],[.006,.022,.015,.004],GOLD,BRASS,12)
        for j in range(3):
            g=[(.918+.073*j,.06-.112*j,0),(.973+.043*j,-.142-.116*j,0),
               (.724+.083*j,-.314-.172*j,0)]
            barb(f,g,[.082,.067,.002],INK,VERMILION)
            f.stroke(g,[.083,.063,.002],RUBY,EDGE,8)
        jewel(f,(.559,.026,.04),(.076,.082,.033),RED,n=6)
        f.pop()


def furnace(f):
    # Black fired plates with glowing expansion joints. A molten jet
    # escapes behind each of the four knuckles, away from the striking face.
    f.gem((0,-.099,.304),(.626,.463,.431),0xDF3C0D,MAGMA,n=18,m=11,power=.519)
    f.tube([(0,0,-1.144),(0,0,-.629),(0,0,.174)],[.398,.469,.448],
           WINE,MAGMA,n=18,m=12,lobes=7)
    for i in range(4):
        x=(i-1.5)*.347
        z=.692-.096*abs(x)
        f.gem((x,.139,z),(.191,.289,.361),0xFF7410,MAGMA,n=10,m=6,power=.544)
        f.gem((x,.217,z+.054),(.17,.222,.349),INK,METAL,n=10,m=6,power=.347)
        f.gem((x,-.214,z),(.173,.179,.274),DUSK,BRASS,n=10,m=6,power=.412)
        f.gem((x,.21,z+.389),(.083,.111,.043),0xFD4610,EDGE,n=6,m=4,flat=True)
        g=[(x,.402,.824),(x*.996,.501,.446),(x*.916,.614,.224),
           (x*1.24,.938,-.229)]
        f.tube(g,[.081,.158,.118,.002],hue(INK,RUBY),METAL,n=8,m=10,power=.627,lobes=5)
        f.stroke([(a,b,c+.077)for a,b,c in g],[.051,.039,.021,.001],VERMILION,EDGE,10)
        f.bind(6,[.0,.051,.371,.759])
        f.tube([(x,.477,.514),(x*.921,.57,.134),(x,.765,-.433),
                (x+.127,.682,-.832),(x,.994,-1.128)],[.033,.127,.156,.074,.003],
               hue(RED,SUN),FIRE,n=8,m=16,twist=2.11)
        f.bind()
    f.tube([(-.403,-.142,.071),(-.674,-.213,.342),(-.58,-.344,.581),
            (-.189,-.444,.693)], [.161,.232,.199,.096],BASALT,METAL,n=10,m=12,power=.6)
    for i in range(10):
        f.transform(axis=Z,angle=i*tau/10)
        f.tube([(0,.339,-1.072),(0,.538,-.841),(0,.537,-.307),(0,.442,.242)],
               [.041,.181,.157,.051],hue(INK,BASALT),METAL,[.014,.109,.134,.051],
               n=7,m=9,power=.41)
        f.stroke([(0,.434,-1.021),(-.016,.631,-.851),(.029,.662,-.447),
                  (0,.483,.064)],[.006,.038,.018,.004],0xFC5E12,EDGE,11)
        f.pop()
    f.gem((0,0,-1.122),(.411,.41,.094),VERMILION,MAGMA,n=10,m=6,flat=True)
    for z in (-1.013,-.179):
        f.band((0,0,z),Z,.502,.063,BRONZE,BRASS,n=20,k=6)
    for i in range(4):
        x=(i-1.5)*.347
        z=1.042-.096*abs(x)
        for d in SIDES:
            f.stroke([(x,.373,z),(x+.108*d,.251,z+.007),(x+.102*d,.155,z+.011),
                      (x,.079,z)],[.011,.017,.012,.003],COPPER,BRASS,7)
            f.tube([(x+.073*d,-.376,z-.181),(x+.081*d,-.313,z-.096),
                    (x+.042*d,-.147,z-.066)], [.015,.021,.001],COPPER,METAL,n=6,m=6)
        f.gem((x,-.214,z-.064),(.071,.048,.033),VERMILION,EDGE,n=7,m=3)


def arachnid(f):
    # Spider over the ferrule. The legs clamp the haft, and the upper pair
    # continue over the crown of the sickle towards its acute point.
    f.transform((-.415,0,0))
    grip(f,-1.471,.961,.067,INK,VIOLET,4,True)
    for i in range(3):
        f.tube([radial(i*tau/3,-1.234,.073),radial(i*tau/3,-1.398,.134),
                (0,-1.651,0)], [.014,.052,.001],VIDA,JADE,n=8,m=8)
    for d in SIDES:
        f.transform(scale=(1,1,d))
        f.gem((0,.722,.056),(.156,.227,.122),VIOLET,METAL,n=11,m=7)
        jewel(f,(0,.841,.154),(.091,.129,.076),VIDA,AMETHYST,EYE)
        f.gem((0,.564,.126),(.121,.088,.097),INK,HIDE,n=9,m=6)
        for side in SIDES:
            for j in range(4):
                t=j/3
                path=[(.081*side,.623+.112*t,.137),
                      ((.199+.104*t)*side,.512+.267*t,.213),
                      ((.287+.176*t)*side,.423+.623*t,.162),
                      ((.158+.343*t)*side,.136+1.061*t,.029)]
                ridge(f,path,[.031,.047,.026,.002],hue(INK,VIOLET),METAL,13,.77,Z)
                f.stroke([(x,y,z+.031)for x,y,z in path],
                         [.011,.009,.006,.001],AMETHYST,EDGE,8)
            f.gem((.047*side,.586,.223),(.021,.031,.023),VIDA,EYE,n=6,m=3)
            f.tube([(.051*side,.54,.207),(.072*side,.486,.233),(.029*side,.409,.256)],
                   [.023,.016,.001],VIDA,JADE,n=6,m=5)
        f.pop()
    f.pop()
    g=[(-1.031,1.384),(-.629,1.041),(-.24,1.149),(.263,1.196),(.824,.871),
       (1.204,.381),(1.401,-.376)]
    def scythe(t,v):
        x,y=spline(g,t)
        dx,dy=sub2(spline(g,t+.001),spline(g,t-.001))
        a=atan2(-dx,dy)
        w=spline([.003,.19,.181,.172,.136,.109,.002],t)
        return x+w*(2*v-1)*cos(a),y+w*(2*v-1)*sin(a),w*.419*sin(v*pi)
    def sub2(a,b):
        return a[0]-b[0],a[1]-b[1]
    for d in SIDES:
        f.transform(scale=(1,1,d))
        f.grid(36,8,lambda t,v:blend(INK,AMETHYST,v**1.5),METAL,scythe,False,True)
        for v,c in ((1,VIDA),(.787,MINT),(.162,AMETHYST)):
            f.stroke(lambda t:scythe(t,v),[.002,.028,.014,.011,.002],
                     c,EDGE if v==1 else JADE,36)
        for j in range(6):
            t=.29+j*.081
            f.stroke([scythe(t,.15),scythe(t+.037,.426),scythe(t-.007,.797)],
                     [.009,.017,.002],VIDA,JADE,5)
        f.pop()
    for i in range(5):
        x,y,z=scythe(.231+i*.097,0)
        barb(f,[(x,y-.041,0),(x+.061,y+.119,0),(x+.161,y+.249-.041*i,0)],
             [.067,.033,.001],INK,VIOLET,n=7,m=6)


def skull(f):
    # Paired ridges and a bridge of worn bone over deep eye sockets.
    f.gem((0,.142,-.133),(.501,.472,.557),BONE,STONE,n=18,m=11,power=.767)
    f.tube([(0,.161,.084),(0,.074,.541),(0,-.041,1.021),(0,-.128,1.153)],
           [.342,.236,.311,.164],hue(BONE,PEARL),HIDE,[.287,.221,.177,.072],n=16,m=13,power=.549)
    f.gem((0,-.103,.026),(.452,.292,.427),INK,STONE,n=12,m=7)
    f.tube([(0,-.17,.031),(0,-.393,.317),(0,-.499,.683),(0,-.539,1.014)],
           [.297,.291,.201,.242],hue(0x83513D,BONE),HIDE,[.174,.141,.083,.102],
           n=12,m=14,power=.653)
    f.gem((0,-.327,.361),(.224,.126,.439),INK,STONE,n=12,m=6)
    f.gem((0,-.535,1.003),(.223,.089,.089),SHALE,HIDE,n=14,m=7,power=.695)
    f.gem((0,-.118,1.141),(.176,.067,.079),RUST,HIDE,n=12,m=7)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        f.gem((.341,.199,.249),(.204,.194,.211),INK,STONE,n=11,m=7)
        f.tube([(.187,.137,.453),(.359,.179,.486),(.518,.241,.377)],
               [.004,.064,.007],AMETHYST,EYE,n=9,m=7)
        f.gem((.352,.177,.52),(.016,.058,.018),INK,GLASS,n=6,m=4)
        barb(f,[(.129,.173,.541),(.318,.378,.349),(.461,.519,.054),
                (.711,.573,-.415),(.887,.974,-.991)],
             [.063,.141,.183,.097,.002],BONE,SHALE,12,17,HIDE)
        for j in range(3):
            a=.318+.164*j
            barb(f,[(a,.393,-.043-.192*j),(a+.259,.574,-.339-.212*j),
                    (a+.167,.719,-.528-.239*j)],
                 [.127,.07,.002],BONE,PEARL,7,7,STONE)
        f.tube([(.137,.097,.576),(.373,.001,.421),(.556,.032,.127),
                (.683,.183,-.319),(.949,.307,-.661)],
               [.062,.114,.092,.076,.002],BONE,HIDE,n=9,m=11)
        for i in range(7):
            z=.29+.126*i
            x=.191+.044*cos(i)
            y=-.036-.026*i
            barb(f,[(x,y,z),(x+.028,y-.083,z+.03),
                    (x+.034,y-.241-.094*(i in (1,5)),z-.012)],
                 [.062,.044,.001],BONE,PEARL,6,5,HIDE)
            if i<6:
                y=-.341-.027*i
                barb(f,[(x,y-.101,z+.039),(x+.011,y,z+.047),
                        (x-.029,y+.096,z+.011)],
                     [.051,.031,.001],BONE,SUN,6,4,HIDE)
        f.gem((.096,.004,1.117),(.043,.093,.041),INK,STONE,n=8,m=5)
        f.stroke([(.167,.014,1.123),(.141,.136,1.017),(.109,.179,.796)],
                 [.024,.046,.002],PEARL,HIDE,m=9)
        # Raking grooves round the orbital ridge, and visible jaw hinges.
        for j in range(4):
            f.band((.312+.083*j,.378+.056*j,.349-.166*j),
                   (.616,.41,-1),.129-.005*j,.014,SHALE,STONE,n=11,k=4)
        for j in range(3):
            p=(.121+.034*j,.017,1.156-.047*j)
            f.tube([(.039,.169,.789),(.137,.194,.947),p,
                    (.109,-.109,1.162)], [.012,.047,.026,.005],
                   BONE,STONE,n=8,m=8)
            g=[(.427,.049,.153),(.667,.103+j*.087,.074),
               (.831+j*.161,.151+j*.114,-.196),(.88+j*.136,.073+j*.24,-.418)]
            barb(f,g,[.041,.062,.053,.001],SHALE,PEARL,8,8,HIDE)
        for j in range(4):
            x=.034+.045*j
            f.tube([(x,-.49,1.027),(x,-.409,1.062),(x,-.349+.023*j,1.021)],
                   [.045,.031,.001],PEARL,HIDE,n=6,m=5)
        f.gem((.334,-.191,.129),(.13,.156,.142),BONE,HIDE,n=10,m=6)
        f.stroke([(.381,-.176,.144),(.312,-.339,.337),(.21,-.437,.83)],
                 [.044,.058,.029],BONE,HIDE,9)
        for j in range(3):
            f.stroke([(.296,.08,.895-.117*j),(.207,.156,.889-.106*j),(.104,.156,.741-.117*j)],
                     [.009,.023,.003],RUST,STONE,6)
        for j in range(2):
            f.stroke([(.243,.36,.258),(.19,.49,.051),(.274-.094*j,.572,-.146)],
                     [.009,.022,.004],SHALE,STONE,8)
        f.pop()
    for i in range(5):
        z=.520-i*.208
        y=.261+.165*sin(i*.652)+.046*i
        barb(f,[(0,y,z),(0,y+.164,z-.086),(0,y+.224,z-.242)],
             [.061,.071,.001],BONE,PEARL,8,7,HIDE)


def prison(f):
    # A single giant hooked tooth with interlocked root cages and
    # marrow visible through the long fluted gaps.
    g=[(-.124,-1.25,0),(.106,-.957,-.061),(.151,-.314,-.216),
       (.021,.292,-.265),(-.074,.881,.061),(-.116,1.348,.435)]
    f.gem((-.124,-1.233,0),(.231,.098,.237),SHALE,STONE,n=14,m=7)
    widths=[.204,.332,.279,.206,.124,.002]
    f.tube(g,widths,hue(WINE,BONE),STONE,n=18,m=26,lobes=6,twist=1.1)
    for i in range(8):
        a=tau*i/8
        def vein(t):
            r=spline(widths,t)
            return add(spline(g,t),radial(a-1.945*t,0,r*.914))
        f.tube(vein,lambda t:.283*spline(widths,t),hue(SHALE,PEARL),HIDE,n=7,m=18,power=.643)
        f.stroke(lambda t:add(vein(t),radial(a-1.945*t,0,.239*spline(widths,t))),
                 [.014,.018,.006,.001],PEARL if i%2 else VIOLET,JADE,18)
        root=add(g[1],radial(a,0,.143))
        barb(f,[root,add(root,radial(a,.129,.215)),
                add(root,radial(a,.513,.337)),add(root,radial(a-.27,.726+.114*cos(a*3),.389))],
             [.112,.137,.081,.003],BONE,PEARL,8,9,HIDE)
        f.stroke([add(root,radial(a,.024,.112)),add(root,radial(a,.127,.362)),
                  add(root,radial(a,.427,.397))], [.019,.029,.002],VIOLET,JADE,8)
        p=add(root,radial(a,.089,.334))
        f.gem(p,(.061,.087,.061),AMETHYST,JADE,n=7,m=5,flat=True)
    for i in range(3):
        f.band((.102,-.908+.159*i,-.087),Y,.395-.012*i,.042,SHALE,STONE,n=20,k=6)
        for j in range(8):
            f.gem(add((.102,-.908+.159*i,-.087),radial(j*pi/4,0,.416-.012*i)),
                  (.048,.054,.048),AMETHYST if i==1 else BONE,JADE,n=6,m=3)


def bloodblade(f):
    f.transform(axis=X,angle=pi/2)
    grip(f,-1.214,-.569,.059,INK,WINE,5)
    blade(f,-.524,1.383,[.161,.218,.154,.118,.127,.093,.071,.001],
          0x3F0512,RED,VERMILION,23)
    for d in SIDES:
        f.transform(scale=(1,1,d))
        jewel(f,(0,-.522,.128),(.113,.183,.071),RUBY,BRONZE,EYE,n=6)
        for side in SIDES:
            for j in range(5):
                y=-.104+.194*j
                x=side*(.142-.009*j)
                f.stroke([(x,y,.016),(x*.27,y+.081,.061),(x*.48,y+.132,.043)],
                         [.019,.009,.002],RED,EDGE,5)
        f.pop()
    for d in SIDES:
        f.transform(scale=(d,1,1))
        ridge(f,[(0,-.604,0),(.307,-.443,0),(.471,-.297,0),(.494,-.072,0)],
              [.105,.118,.072,.001],hue(INK,RED),METAL,15,.71,Z)
        for j in range(4):
            x=.117+j*.067
            barb(f,[(x,-.532+.027*j,0),(x+.108,-.438+.123*j,0),
                    (x+.09,-.177+.126*j,0)],
                 [.041,.078,.002],WINE,RED,8,9)
            f.tube([(x,-.512,-.013),(x+.013,-.641,.01),
                    (x-.041,-.856+.043*j,.026)],[.041,.043,.002],WINE,BRASS,n=6,m=7)
        for side in SIDES:
            f.stroke([(0,-.532,.135*side),(.221,-.526,.127*side),(.394,-.386,.111*side),
                      (.462,-.264,.074*side),(.494,-.081,0)],
                     [.006,.023,.017,.012,.001],RUBY,EDGE,13)
        f.pop()
    for j in range(4):
        f.transform(angle=j*pi/2)
        barb(f,[(0,-1.019,.054),(0,-1.161,.11),(0,-1.318,.086)],
             [.029,.051,.003],WINE,BRONZE,8,8)
        f.stroke([(0,-1.021,.089),(0,-1.164,.161),(0,-1.318,.087)],
                 [.004,.013,.002],RED,EDGE,m=9)
        f.pop()
    f.gem((0,-1.274,0),(.079,.12,.079),RED,JADE,n=8,m=6,flat=True)
    f.pop()


def granite(f,p,s,seed):
    f.transform(p,Y,.119*sin(seed),s)
    def rough(t,v):
        a=tau*v
        b=(t-.5)*3.103
        r=1+.093*sin(13*t+3*a+seed)+.081*cos(4*a-15*t-.43*seed)
        return r*sq(cos(a)*cos(b),.56),r*sq(sin(b),.54),r*sq(sin(a)*cos(b),.53)
    f.grid(6,9,hue(0x392F2A,0x917461),STONE,rough,flat=True)
    f.pop()


def titan(f):
    # Clenched basalt knuckles over a living core of intertwined roots.
    f.transform(axis=Z,angle=-.732)
    f.tube([(0,0,-1.189),(.041,-.061,-.662),(0,-.104,.077),(0,-.121,.721)],
           [.368,.451,.529,.489],hue(0x281904,0x433130),HIDE,n=14,m=15,power=.772)
    for j in range(3):
        for i in range(8):
            a=i*pi/4+j*.254
            p=radial(a,-.057,.372+.033*j)
            granite(f,(p[0],p[2],-1.025+j*.391+.056*sin(i)),
                    (.203,.236,.236),i*7+j)
    for d in SIDES:
        for j in range(3):
            x=d*(.057+.219*j)
            f.tube([(x*.571,.264,-.741),(x*.641,.399,-.171),
                    (x,.549,.087),(x,.562,.642)],
                   [.022,.071,.116,.129],hue(0x4D3619,BRONZE),HIDE,n=7,m=8,lobes=5)
    for i in range(4):
        x=(i-1.5)*.387
        z=.769-.142*abs(x)
        granite(f,(x,.279,z),(.217,.276,.338),i*51)
        granite(f,(x,-.069,z+.112),(.198,.23,.224),i*19)
        granite(f,(x,-.344,z),(.167,.17,.171),i*15)
        granite(f,(x,.384,.218),(.251,.213,.261),i*13)
        f.stroke([(x-.051,.464,.898),(x+.067,.254,z+.331),
                  (x-.071,.148,z+.338),(x,.05,z+.302)],.021,0x65432C,STONE,4)
    granite(f,(-.602,-.151,.274),(.286,.262,.341),88)
    granite(f,(-.381,-.393,.484),(.332,.213,.231),72)
    granite(f,(-.103,-.448,.742),(.232,.17,.202),33)
    for j in range(4):
        def root(t):
            a=tau*t+j*pi/2
            return (.571*cos(a),.566*sin(a)-.046,-1.091+.784*t)
        f.tube(root,[.029,.062,.061,.012],hue(0x35280B,0x779331),HIDE,n=7,m=21,lobes=4)
        for i in range(3):
            a=.149+.368*i
            p=root(a)
            f.leaf([p,mul(p,1.195),add(mul(p,1.262),(.061,-.017,-.158))],
                   X,.061,hue(0x33411A,0x84A241),PETAL,None,.153,6,4)
    for i in range(4):
        x=(i-1.5)*.387
        z=.769-.142*abs(x)
        f.gem((x,.393,z+.248),(.062,.064,.091),BRONZE,STONE,n=7,m=4)
        for d in SIDES:
            f.stroke([(x,.493,z+.208),(x+.117*d,.382,z+.307),
                      (x+.108*d,.254,z+.329),(x,.175,z+.342)],
                     [.002,.015,.011,.003],GOLD,BRASS,7)
    f.gem((0,-.036,-1.172),(.411,.422,.13),SHALE,STONE,n=10,m=6)
    f.pop()


def bull(f):
    # A broad bovid muzzle and swept crescent horns emerging from blue scales.
    f.gem((0,.041,-.01),(.569,.671,.487),hue(DEEP,SEA),SCALE,n=22,m=14)
    f.gem((0,-.321,.366),(.361,.39,.331),SEA,HIDE,n=14,m=10)
    f.gem((0,-.574,.624),(.473,.289,.278),hue(INK,SEA),HIDE,n=16,m=9,power=.768)
    f.gem((0,-.801,.521),(.324,.112,.233),DEEP,HIDE,n=14,m=7)
    f.band((0,-.788,.903),Z,.166,.026,GOLD,BRASS,n=22,k=6)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        f.gem((.234,-.547,.855),(.139,.092,.057),INK,STONE,n=10,m=6)
        f.stroke([(.142,-.565,.892),(.194,-.467,.893),(.321,-.463,.854),
                  (.374,-.556,.773)], [.013,.033,.019,.004],JADEITE,JADE,10)
        f.gem((.357,.091,.343),(.167,.172,.113),INK,HIDE,n=10,m=5)
        f.tube([(.206,.091,.436),(.364,.099,.466),(.479,.179,.363)],
               [.003,.059,.002],FROST,EYE,n=7,m=7)
        ridge(f,[(.104,.139,.477),(.313,.242,.463),(.564,.337,.234)],
              [.046,.131,.013],hue(INK,JADEITE),METAL,12,.76,Y)
        horn=[(.324,.341,.001),(.617,.466,-.097),(.98,.604,-.206),
              (1.178,.812,-.109),(1.17,1.067,.143),(1.046,1.196,.361)]
        f.tube(horn,[.204,.216,.164,.109,.069,.002],hue(DEEP,SKY),JADE,n=12,m=24,lobes=6)
        for j in range(4):
            t=.147+.112*j
            f.band(spline(horn,t),sub(spline(horn,t+.02),spline(horn,t-.02)),
                   .228-.019*j,.016,GOLD,BRASS,n=14,k=4)
        for i in range(3):
            f.bind(15,.711)
            g=[(.451,.464,.109),(.687,.809,.017),(.788,.701,.139),
               (1.071,.866,.149),(1.012,1.078,.271),(1.071,1.19,.372)]
            f.stroke([(x,y+.033*sin(i+j),z+.044*i)for j,(x,y,z)in enumerate(g)],
                     [.002,.024,.015,.019,.011,.002],AQUA,SPLIT,7)
            f.bind()
        for j in range(3):
            g=[(.126,.282,.462),(.221,.397,.372),
               (.315,.56,.189-.116*j),(.36,.627,-.221-.103*j)]
            f.stroke([(x+.051*j,y,z)for x,y,z in g],
                     [.018,.037,.042,.004],GOLD if j==1 else AQUA,JADE,10)
        f.gem((.489,-.019,.232),(.152,.254,.153),SEA,SCALE,n=9,m=6)
        for j in range(4):
            f.leaf([(.189,-.652,.372),(.356,-.734,.304),(.417,-.887,.231-.177*j)],
                   X,.096,hue(DEEP,JADEITE),FUR,SKY,j*.12,m=8,n=5)
        f.leaf([(.426,.177,0),(.712,.217,-.091),(.931,.142,-.129),
                (1.01,.136,-.267)],Y,.153,hue(SKY,SEA),HIDE,GOLD,.732,12,7)
        for i in range(4):
            g=[(.298,.199-.137*i,.289),(.536,.087-.145*i,.177),
               (.61,.121-.172*i,-.129),(.723,.183-.193*i,-.407)]
            f.leaf(g,Y,.121,hue(DEEP,AQUA),SCALE,SKY,.137,10,6)
        f.pop()
    for j in range(5):
        f.tube([(0,.377,.251),(.196-.098*j,.58,.289),
                (.314-.157*j,.849,.17),(.31-.155*j,.984-.081*abs(j-2),-.178)],
               [.041,.081,.061,.001],hue(GOLD,LAPIS),BRASS,n=7,m=9)
    jewel(f,(0,.269,.472),(.101,.203,.057),AQUA,BRONZE,EYE)


def trident(f):
    # The middle blade grows out of a sapphire lozenge. The two rising
    # wave crests and turned collars echo the pedestal in the sea temple.
    grip(f,-1.682,.514,.054,SEA,GOLD,2,True)
    for j in range(4):
        f.transform(angle=j*pi/2)
        for y in (-1.541,-.216,.094):
            f.leaf([(0,y,.049),(0,y+.106,.072),(0,y+.196,.046)],X,.027,
                   hue(BRONZE,GILT),BRASS,AQUA,.174,m=8,n=4)
        f.pop()
    blade(f,.55,1.831,[.052,.127,.102,.153,.128,.071,.001],BRONZE,GILT,SKY,19)
    for side in SIDES:
        f.transform(scale=(side,1,1))
        g=[(.023,.414,0),(.229,.521,0),(.463,.697,0),
           (.479,1.069,0),(.338,1.562,0)]
        f.tube(g,[.046,.097,.073,.064,.001],hue(BRONZE,GILT),METAL,
               [.041,.067,.037,.054,.002],n=10,m=18,power=.52)
        f.tube([(.419,.726,0),(.306,.966,0),(.397,1.12,0)],
               [.036,.033,.002],GOLD,BRASS,n=8,m=8)
        for d in SIDES:
            f.transform(scale=(1,1,d))
            f.stroke([(.046,.421,.059),(.231,.535,.076),(.467,.706,.069),
                      (.488,1.071,.052),(.338,1.562,0)],[.011,.014,.026,.017,.001],SUN,BRASS,21)
            f.stroke([(.026,.449,.084),(.127,.348,.068),(.268,.389,.056),
                      (.231,.487,.077),(.168,.443,.082)],
                     [.021,.038,.023,.017,.004],GILT,BRASS,15)
            f.leaf([(.038,.329,.061),(.187,.251,.054),(.398,.319,.026)],
                   Y,.053,hue(BRONZE,GILT),BRASS,SUN,.24,9,4)
            f.pop()
        for i in range(3):
            f.gem((.271+.062*i,.571+.072*i,.081),.021,AQUA,EDGE,n=6,m=3)
        f.pop()
    for d in SIDES:
        f.transform(scale=(1,1,d))
        jewel(f,(0,.543,.037),(.131,.209,.068),SKY,GOLD,GLASS,n=4)
        f.gem((0,.557,.159),(.061,.111,.018),AQUA,ARC,n=4,m=2)
        for side in SIDES:
            f.stroke([(.007,.799,.049),(.177,.551,.086),(.014,.283,.058)],
                     [.012,.025,.003],GILT,BRASS,7)
        f.pop()
    for j in range(6):
        f.transform(angle=tau*j/6)
        f.stroke([(0,-1.826,0),(0,-1.681,.092),(0,-1.617,.055)],
                 [.003,.028,.013],GILT,BRASS,7)
        f.pop()


def prism(f,start,end,r,col,tip,style=ICE,n=6):
    d=sub(end,start)
    f.tube([start,add(start,mul(d,.152)),add(start,mul(d,.72)),end],
           [.081*r,r,.83*r,.006*r],hue(col,tip),style,n=n,m=5,flat=True)


def abyss(f):
    f.gem((0,0,-.123),(.992,.633,.462),DEEP,SCALE,n=22,m=12,power=.824)
    f.gem((0,0,.128),(.756,.418,.391),0x281053,JADE,n=22,m=11)
    for j in range(11):
        a=tau*j/11
        p=(.613*cos(a),.361*sin(a),-.122)
        tip=(1.108*cos(a)+.143*sin(a),(.94+.172*cos(j*4))*sin(a),-.046+.197*sin(j*3.11))
        prism(f,p,tip,.189,DEEP,AMETHYST)
        p=add(p,(.0,.0,.139))
        f.tube([p,mix(p,tip,.884),tip],[.024,.011,.001],hue(VIOLET,SKY),JADE,n=6,m=7)
        b=add(tip,(0,-.096,.166))
        prism(f,add(p,(0,0,.163)),b,.087,SEA,VIOLET)
    # Iris has individual ciliary blades in relief and a vertically parted pupil.
    f.gem((0,0,.439),(.381,.377,.16),VIOLET,JADE,n=24,m=10)
    f.band((0,0,.486),Z,.367,.036,DUSK,METAL,n=27,k=5)
    for i in range(21):
        a=i*tau/21
        f.transform(axis=Z,angle=a)
        f.stroke([(0,.093,.606),(.014,.213,.582),(-.014,.359,.513)],
                 [.011,.024,.006],AMETHYST if i%3 else SKY,EDGE,6)
        f.pop()
    f.gem((0,0,.571),(.159,.338,.083),INK,METAL,n=14,m=8)
    f.gem((0,0,.643),(.051,.268,.039),AQUA,EYE,n=8,m=6)
    f.gem((-.109,.121,.658),(.052,.079,.031),FROST,EDGE,n=7,m=4)
    for side in SIDES:
        f.transform(scale=(side,1,1))
        for d in SIDES:
            f.transform(scale=(1,d,1))
            ridge(f,[(0,.394,.417),(.341,.313,.41),(.651,.17,.372),(.912,.189,.254),
                     (1.243,.546,.059)],[.056,.084,.156,.064,.002],
                  hue(DEEP,VIOLET),METAL,16,.751,Y)
            f.stroke([(.097,.407,.467),(.456,.271,.492),(.726,.109,.413),
                      (1.038,.302,.239),(1.243,.546,.077)],
                     [.004,.027,.03,.017,.001],SKY,EDGE,14)
            for j in range(3):
                g=[(.623+.051*j,.093,.307),(.739+.096*j,.142+.103*j,.239),
                   (1.181+.059*j,.19+.113*j,.036)]
                f.leaf(g,Y,.083,hue(LAPIS,AMETHYST),SCALE,SKY,.123*j,9,5)
            f.pop()
        f.pop()


def flukes(f):
    # Paired flukes are thick at the leading edges, hollowed towards the
    # trailing margin. Their tips curl forwards as vertical lift begins.
    f.tube([(0,-1.112,0),(0,-.593,.076),(0,-.16,-.041),(0,-.062,-.093)],
           [.321,.247,.29,.116],hue(INK,DEEP),HIDE,
           [.227,.229,.147,.087],n=18,m=16)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        for j in range(3):
            a=.033+j*.074
            f.stroke([(a,-1.063,.218),(.061+j*.046,-.613,.292),
                      (.091+j*.067,-.243,.137),(.109+j*.041,-.083,.031)],
                     [.002,.013,.011,.001],SEA,JADE,12)
        f.pop()
    f.gem((0,-1.101,0),(.316,.067,.227),VIOLET,WATER,n=12,m=6)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        lead=[(.0,-.723,.031),(.293,-.384,.078),(.741,-.081,-.134),
              (1.326,.199,-.106),(1.506,.901,.136)]
        trailing=[(.0,-.018,.036),(.337,.29,-.096),(.821,.443,-.091),
                  (1.31,.67,-.031),(1.506,.901,.136)]
        def wing(t,v):
            p=mix(spline(lead,t),spline(trailing,t),v)
            return add(p,(0,.024*sin(28*t)*v**4,.183*sin(v*pi)*(1-.93*t)))
        for side in SIDES:
            def surface(t,v):
                p=wing(t,v)
                return add(p,(0,0,-.294*sin(v*pi)*(1-.93*t) if side<0 else 0))
            f.bind(5,[0,.056,.139,.271])
            f.grid(24,10,lambda t,v:blend(DEEP,0x482490,.912*v*v),
                   HIDE if side==1 else SCALE,surface,False)
            for j in range(5):
                k=j/5
                f.stroke(lambda t:surface(t,.183+k*.781),
                         [.002,.011,.013,.005,.002],LAPIS if j%2 else SKY,JADE,23)
            for j in range(9):
                t=.116+j*.081
                f.bind(5,spline([0,.056,.139,.271],t))
                f.gem(surface(t,.71+.09*sin(j*1.81)),.019+.013*sin(j*2.716),AQUA,EDGE,n=6,m=3)
        f.bind(5,[0,.056,.139,.271])
        f.stroke(lambda t:wing(t,1),[.028,.026,.019,.002],SKY,WATER,22)
        f.stroke(lead,[.051,.041,.018,.002],SEA,METAL,19)
        for j in range(3):
            path=[(.146,-.831,.089),(.339+.106*j,-.43,.127),(.917,-.21-.146*j,.063),
                  (1.162+.079*j,.132-.131*j,.127),(1.392,.433-.112*j,.085)]
            f.tube(path,[.004,.052,.097,.033,.002],hue(LAPIS,FROST),TRAIL,
                   [.002,.024,.063,.012,.001],axis=Y,n=8,m=14)
        f.bind()
        f.pop()


def leviathan(f):
    # Harpoon with an inverted hook and a cut-through socket. Unlike the
    # sea god's trident, the barbs face backwards.
    f.transform(axis=X,angle=pi/2)
    grip(f,-1.18,.216,.063,DEEP,AMETHYST)
    blade(f,.138,1.429,[.034,.17,.13,.181,.099,.064,.001],INK,VIOLET,AQUA,22)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        g=[(.038,.731,0),(.224,.421,.011),(.416,.229,-.037),
           (.547,-.179,-.066),(.387,-.507,.049)]
        ridge(f,g,[.032,.116,.081,.069,.002],hue(INK,VIOLET),METAL,21,.713,Z)
        for side in SIDES:
            f.transform(scale=(1,1,side))
            f.stroke([(.068,.731,.054),(.227,.412,.131),(.414,.229,.061),
                      (.562,-.168,.009),(.387,-.507,.049)],
                     [.011,.029,.03,.013,.002],AMETHYST,EDGE,16)
            for j in range(3):
                x=j*.054
                f.leaf([(.124,.39+x,.041),(.248+x,.434+x,.044),
                        (.379+x,.361-x,.038)],Y,.046,hue(DEEP,VIOLET),METAL,SKY,.239,7,4)
            f.pop()
        for j in range(3):
            x=.167+.071*j
            g=[(x,.436-.063*j,0),(x+.027,.109-.119*j,.017),
               (x-.081,.002-.15*j,-.013)]
            prism(f,g[0],g[-1],.071,DEEP,AMETHYST,JADE)
        f.pop()
    for d in SIDES:
        f.transform(scale=(1,1,d))
        jewel(f,(0,.233,.081),(.117,.164,.083),SKY,VIOLET,EYE,n=6)
        f.stroke([(0,-1.222,.073),(0,-.472,.069),(0,.049,.066)],
                 [.001,.012,.008],AMETHYST,EDGE,23)
        f.pop()
    for i in range(6):
        f.transform(angle=i*tau/6)
        ridge(f,[(0,-1.161,.062),(0,-1.017,.116),(0,-.816,.069)],
              [.012,.057,.002],hue(DEEP,VIOLET),METAL,n=10)
        f.stroke([(0,-1.161,.082),(0,-1.017,.151),(0,-.806,.081)],
                 [.009,.017,.002],AMETHYST,EDGE,8)
        f.pop()
    f.pop()


def pincer(f):
    # One jointed chela with opposing denticles and chitin plates.
    f.tube([(0,-.017,-1.24),(.071,.016,-.933),(0,.067,-.493),(0,.021,-.17)],
           [.126,.223,.307,.449],hue(SEA,MINT),SCALE,n=16,m=15,lobes=6)
    f.gem((0,.014,-.216),(.491,.337,.483),0x028B85,JADE,n=14,m=8)
    for j in range(4):
        f.band((0,.017,-1.08+.164*j),Z,.204+.033*j,.031,PEARL,BRASS,n=16,k=5)
    for side in SIDES:
        f.transform(scale=(side,1,1))
        tip=1.21 if side<0 else 1.066
        g=[(.206,.043,-.341),(.375,.01,.017),(.446,.061,.417),
           (.357,.096,.792),(.096,.021,tip)]
        w=[.197,.209,.166,.111,.004]
        f.tube(g,w,hue(JADEITE,FROST),ICE,n=10,m=15,power=.791)
        for d in SIDES:
            f.stroke([add(p,(0,d*r,0)) for p,r in zip(g,w)],
                     [.011,.031,.029,.012,.003],MINT,EDGE,13)
        # Double dorsal rail and joint ornament on each movable jaw.
        for d in SIDES:
            path=[add(p,(0,d*r*.957,0))for p,r in zip(g,w)]
            f.tube(path,[.064,.089,.057,.033,.002],hue(SEA,JADEITE),METAL,n=8,m=14)
            f.stroke([(x,y+d*.046,z)for x,y,z in path[:-1]]+[path[-1]],
                     [.009,.017,.011,.002],SILVER,BRASS,11)
            for j in range(4):
                t=.211+.117*j
                p=add(spline(path,t),(0,d*.044,0))
                f.gem(p,(.042,.048,.068),DEEP if j%2 else SKY,JADE,n=7,m=4)
        f.gem((.389,.006,.013),(.137,.233,.148),DEEP,METAL,n=10,m=7)
        for j in range(6):
            t=.319+.091*j
            p=spline(g,t)
            prism(f,p,add(p,(-spline(w,t)-.104,-.048,.117)),.072,MINT,FROST)
        for j in range(4):
            p=spline(g,.161+.115*j)
            prism(f,p,add(p,(.356,.163,-.259)),.093,SEA,MINT)
        f.pop()
    for i in range(3):
        f.gem((0,.333-.048*i,-.127-.17*i),(.221-.033*i,.081,.187),
              MINT,GLASS,n=8,m=4,flat=True)
    for j in range(9):
        f.transform(axis=Z,angle=tau*j/9)
        f.leaf([(0,.201,-.997),(0,.289,-.81),(0,.353,-.511),(0,.431,-.261)],
               X,.076,hue(SEA,MINT),SCALE,FROST,.092,m=9,n=6)
        f.pop()
    for d in SIDES:
        f.transform(axis=X,angle=d*pi/2)
        jewel(f,(0,-.212*d,.324),(.097,.134,.071),SKY,SILVER,EYE)
        for j in SIDES:
            f.stroke([(0,.059*d,.305),(.195*j,-.091*d,.319),
                      (.214*j,-.329*d,.28),(.061*j,-.537*d,.32)],
                     [.002,.032,.019,.002],SEA,BRASS,11)
        f.pop()
    f.gem((0,.017,-1.238),(.139,.139,.071),SEA,ICE,n=9,m=5)


def stinger(f):
    # Overlapping carapace scales sweep over a long ventral sting.
    g=[(0,-.321,-1.149),(0,.038,-.889),(.043,.318,-.511),
       (.07,.392,-.087),(0,.346,.371),(0,.163,.756),(0,-.311,1.172)]
    widths=[.13,.248,.271,.329,.171,.087,.001]
    f.tube(g,widths,hue(SEA,FROST),JADE,n=12,m=20,lobes=6)
    for j in range(6):
        t=.079+.109*j
        r=spline(widths,t)
        p=spline(g,t)
        d=unit(sub(spline(g,t+.02),spline(g,t-.02)))
        f.transform(p,X,-atan2(d[1],d[2]))
        f.gem((0,0,0),(1.171*r,1.09*r,.18),JADEITE,JADE,n=12,m=7)
        f.band((0,0,-.036),Z,r*1.096,.027,PEARL,BRASS,n=16,k=5)
        for side in SIDES:
            prism(f,(side*r*.773,.051,.066),(side*r*1.61,.329,-.213),.109,SEA,MINT)
        for side in SIDES:
            for k in range(3):
                f.transform(axis=Z,angle=side*(.57+k*.877))
                f.leaf([(0,r*.88,-.099),(0,r*1.27,-.076),(0,r*1.08,.159)],
                       X,.069,hue(SEA,JADEITE),SCALE,SILVER,.07,7,5)
                f.pop()
        f.gem((0,r*1.09,0),(.069,.041,.106),MINT,EYE,n=6,m=4,flat=True)
        f.pop()
    f.gem(g[0],.142,DEEP,JADE,n=10,m=6)
    for side in SIDES:
        f.stroke([(.161*side,.489,.171),(.142*side,.293,.701),
                  (.073*side,-.021,1.05),(0,-.312,1.17)],
                 [.033,.021,.017,.001],SILVER,METAL,18)
    barb(f,[(0,.343,.222),(0,.253,.751),(0,.063,.99),(0,-.311,1.172)],
         [.25,.144,.078,.002],MINT,FROST,10,15,ICE)
    for i in range(5):
        f.stroke(lambda t:add(spline(g,t),radial(i*tau/5,0,.174*(1-t))),
                 [.006,.026,.017,.001],MINT,EDGE,17)


def rime(f):
    # A polished ogive, blunt ice cap and a long, multi-fluted core.
    f.tube([(0,0,-1.26),(0,0,-.96),(0,0,-.471),(0,0,.171),
            (0,0,.751),(0,0,1.144),(0,0,1.246)],
           [.017,.147,.186,.169,.154,.104,.057],hue(DEEP,FROST),ICE,n=16,m=24,lobes=8)
    f.gem((0,0,1.164),(.112,.112,.168),FROST,ICE,n=16,m=8)
    f.tube([(0,0,-1.206),(0,0,-.615),(0,0,.576),(0,0,1.199)],
           [.001,.047,.026,.009],SKY,EDGE,n=10,m=16)
    for j in range(6):
        f.transform(axis=Z,angle=j*tau/6)
        for k in range(3):
            z=-.062+.261*k
            f.leaf([(0,.131,z+.271),(.053,.177,z+.123),(.084,.199,z),
                    (.099,.201,z-.276)],X,.053,hue(DEEP,AQUA),JADE,SILVER,.23,m=11,n=6)
        prism(f,(0,.089,-.238),(0,.354,-1.092),.108,SEA,SKY)
        f.stroke([(0,.126,-1.081),(0,.191,-.446),(0,.176,.318),
                  (0,.141,.866),(0,.107,1.173)],
                 [.006,.019,.017,.009,.002],SILVER,BRASS,17)
        f.leaf([(0,.131,.201),(.063,.189,-.112),(.137,.191,-.629),
                (.304,.287,-1.173)],X,.106,hue(AQUA,DEEP),WATER,FROST,1.27,m=14,n=7)
        f.pop()
    f.band((0,0,-.191),Z,.201,.023,SILVER,BRASS,n=18,k=5)
def pillar(f):
    # White octagonal sea shrine, doors of blue nephrite, carved pearl
    # mouldings and a spear-shaped sapphire rising above three wave tines.
    profile=[(-1.319,.412),(-1.268,.508),(-1.151,.504),(-1.068,.424),
             (-.999,.406),(-.923,.303),(-.796,.267),(.48,.267),(.578,.369),
             (.665,.344),(.714,.282),(.789,.207),(.84,.018)]
    def point(t,v):
        y,r=profile[round(t*(len(profile)-1))]
        return radial(v*tau+pi/8,y,r)
    f.grid(len(profile)-1,8,hue(SILVER,PEARL),METAL,point,True,True)
    f.gem((0,-1.316,0),(.436,.069,.436),SEA,METAL,n=8,m=4)
    for y,r in ((-1.186,.49),(-1.037,.395),(-.864,.316),(.499,.308),(.61,.373),(.719,.311)):
        f.band((0,y,0),Y,r,.027,GOLD,BRASS,n=16,k=5)
    for j in range(8):
        f.transform(angle=j*pi/4)
        f.tube([(0,-.932,.247),(0,-.49,.259),(0,.183,.259),(0,.51,.247)],
               [.039,.091,.092,.021],hue(DEEP,LAPIS),JADE,[.029,.033,.033,.026],
               n=7,m=8,power=.532)
        for d in SIDES:
            f.stroke([(.078*d,-.884,.262),(.098*d,-.412,.253),(.093*d,.371,.271),
                      (.138*d,.514,.313)],[.011,.016,.019,.004],GOLD,BRASS,9)
        f.stroke([(0,-.771,.283),(0,-.376,.297),(0,.298,.297)],
                 [.011,.026,.003],FROST,EDGE,9)
        jewel(f,(0,-.124,.296),(.051,.136,.03),AQUA,GOLD,GLASS,n=4)
        f.stroke([(-.164,-1.079,.401),(0,-1.151,.473),(.164,-1.079,.401)],
                 [.013,.027,.013],GOLD,BRASS,6)
        f.gem((0,-1.159,.479),(.052,.054,.033),LAPIS,JADE,n=6,m=4)
        f.leaf([(0,.366,.264),(0,.57,.392),(0,.776,.464),(0,.963,.32)],
               X,.084,hue(SKY,PEARL),ICE,GILT,.327,11,6)
        f.gem((0,.646,.348),(.074,.069,.081),DEEP,JADE,n=8,m=5,flat=True)
        f.pop()
    prism(f,(0,.659,0),(0,1.399,0),.229,LAPIS,FROST,JADE)
    for j in range(3):
        f.transform(angle=j*tau/3)
        barb(f,[(0,.581,.131),(0,.827,.254),(0,1.032,.299),(0,1.259,.186)],
             [.017,.061,.037,.002],BRONZE,GILT,n=8,m=9)
        f.pop()


def winter(f):
    # Water-ice boughs and a six-axis ice star. The shafts form a rising
    # fan, with the branches growing successively from each rib.
    for i in range(9):
        a=i*tau/9
        p=radial(a,-1.152,.192)
        v=radial(a,-.364+.621*(i%3)/2,.974+.178*sin(7*i))
        prism(f,p,v,.174,SEA,FROST)
        f.stroke([p,mix(p,v,.671),v],[.051,.027,.001],AQUA,EDGE,10)
    prism(f,(0,-1.241,-.159),(0,1.329,-.188),.224,DEEP,AQUA)
    for d in SIDES:
        for j in range(2):
            p=(.092*d,-1.134,-.197-.145*j)
            v=((.56+.43*j)*d,.973-.181*j,-.264+.183*j)
            prism(f,p,v,.123,SEA,SKY)
            f.tube([p,mix(p,v,.641),v],[.041,.059,.001],AQUA,EDGE,n=6,m=6)
    f.transform((0,.254,.249))
    for i in range(6):
        f.transform(axis=Z,angle=i*tau/6+pi/6)
        prism(f,(0,0,0),(0,1.073,0),.09,SKY,FROST)
        for d in SIDES:
            for j in range(3):
                p=(0,.297+.191*j,.024)
                x=.29-.067*j
                h=.278-.034*j
                v=add(p,(x*d,h,0))
                prism(f,p,v,.054-.006*j,SKY,FROST)
                f.stroke([p,add(p,(.138*d,h*.407,.029)),v],
                         [.018,.014,.005],FROST,EDGE,5)
                if j<2:
                    b=mix(p,v,.573)
                    prism(f,b,add(b,(0,.121,.016)),.037,AQUA,FROST)
        f.gem((0,.261,.018),(.084,.09,.057),MINT,EYE,n=6,m=3)
        f.stroke([(0,.08,0),(.073,.233,.074),(0,.593,.067),(0,1.037,0)],
                 [.008,.023,.017,.001],FROST,JADE,9)
        f.pop()
    jewel(f,(0,0,.06),(.143,.143,.071),SKY,SILVER,EYE,n=6)
    f.pop()


def diadem(f):
    # A pierced twelve-point coronet. The raised front comb frames a sun
    # stone, two smaller combs fold back towards the ears.
    f.transform((0,-.327,0))
    for y,r,c in ((-.267,.751,GOLD),(-.214,.773,GILT),(-.073,.809,BRONZE),
                  (.053,.823,SUN),(.096,.844,GOLD)):
        f.band((0,y,0),Y,r,.039,c,BRASS,n=36,k=5)
    f.tube([(0,-.264,0),(0,.084,0)],[.751,.835],hue(BRONZE,GOLD),METAL,
           n=48,m=4,lobes=0)
    for i in range(12):
        f.transform(angle=i*tau/12)
        h=.696+.298*(i%3==0)+.268*(i==0)
        g=[(0,.036,.804),(0,.241,.831),(0,h*.692,.89),(0,h,1.02)]
        ridge(f,g,[.157,.106,.065,.002],hue(BRONZE,GILT),BRASS,12,.524)
        f.stroke([(0,y,z+.033) for x,y,z in g],[.013,.039,.021,.001],GOLD,EDGE,9)
        for d in SIDES:
            f.stroke([(.216*d,-.024,.819),(.167*d,.288,.791),(.041*d,h*.62,.873),
                      (.019*d,h*.791,.951)], [.026,.042,.017,.011],GOLD,BRASS,10)
            f.leaf([(.038*d,.063,.833),(.169*d,.259,.851),
                    (.243*d,.436,.886)],X,.061,hue(GOLD,SUN),BRASS,GILT,.143,7,5)
        jewel(f,(0,-.067,.836),(.092,.117,.039),LAPIS if i%3 else RUBY,GOLD,JADE,n=7)
        f.gem((0,h*.776,.954),(.071,.092,.066),SUN,GLASS,n=6,m=3,flat=True)
        f.pop()
    jewel(f,(0,.31,.927),(.169,.26,.067),0xEF6822,GILT,EYE,n=10)
    for i in range(8):
        f.transform((0,.31,.997),Z,i*pi/4)
        f.leaf([(0,.087,.031),(0,.219,.039),(0,.419 if i%2==0 else .293,.021)],
               X,.026,hue(GOLD,SUN),EDGE,None,.219,6,4)
        f.pop()
    f.pop()


KITS={20:{0:fox,1:brush,2:crescent,3:furnace,4:arachnid,5:skull,6:prison,
          7:bloodblade,8:titan,9:bull},
      21:{0:trident,1:abyss,2:flukes,3:leviathan,4:pincer,5:stinger,6:rime,
          7:pillar,8:winter,9:diadem}}
