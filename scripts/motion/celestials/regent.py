"""Faceted soul implements for the tower and provisions disciplines.
+Y up, +Z forward. All floating objects are individual three-dimensional casts.
Part 4 of kit 13 is the whole nine-storey tower. Part 1 fits either tower.
Part 2/3/4 of kit 15 are the first three recipes. Parts 5..10 follow the
game's recipe numbers. The paired mirror and bronze tripod are original.
"""
from forge import *

GOLD=0xEDAF41
HONEY=0xF58632
LIGHT=0xFFDA79
IVORY=0xFFF1BF
BRONZE=0x9D531D
RUBY=0xCA1126
JET=0x132139
INDIGO=0x2B3459
PETROL=0x075357
AZURE=0x2CBCEA
MINT=0x63FFCC
PEACOCK=0x12B395
PORCELAIN=0xC3EFFF
GRADES=(0xED244E,0xFF7934,0xF2B52A,0x37DA72,0x1FE1CC,0x4375FF,0xB250FF,0xF698E9,0x8BE5FF)
TRAIL,LACE=30,31
A=math.tan(pi/8)


def turned(f,profile,col,style=METAL,n=24,angle=0,flat=False,scallop=0):
    def point(t,s):
        r,y=profile[round(t*(len(profile)-1))]
        return radial(tau*s+angle,y,r*(1+scallop*cos(8*tau*s)))
    f.grid(len(profile)-1,n,col,style,point,flat=flat)


def bevel(f,x,y,z,w,h,d,c,style=METAL):
    # 45-degree chamfers on each corner, real return and face.
    def at(t,u):
        a=tau*u+pi/8
        k=(.008 if t in (0,1) else 1)
        return (x+sq(cos(a),.51)*w*k,y+sq(sin(a),.51)*h*k,z+d*(min(1,max(0,t*3-1))-.5))
    f.grid(3,8,c,style,at)


def pavilion(f,r,h,color,top):
    # Local side of an octagon. The cornice edge is raised at both hip rafters.
    e=r*1.482
    shade=blend(color,JET,.82)
    pale=blend(color,IVORY,.34)
    def roof(t,v):
        x=v*2-1
        reach=e-(e-r*.69)*t
        y=h*(.615+(.382 if not top else .73)*t*t+.317*x**4*(1-t)**2)
        return (x*A*reach,y-.009*sin(8*pi*v)*(1-t),reach)
    f.grid(5,8,lambda t,v:blend(color,shade,.23*t+.34*sin(v*4*pi)**2),JADE,roof,False)
    def eave(t,v):
        x,y,z=roof(0,v)
        return x,y-.037+t*.042,z+.003*sin(t*pi)
    f.grid(2,8,hue(BRONZE,LIGHT),BRASS,eave,False)
    f.grid(1,8,shade,METAL,lambda t,v:mix(eave(0,v),roof(1,v),t),False)
    # Inlaid glass courses, gilded hip rolls and projecting swallowtails.
    f.tube([roof(1,0),roof(.36,0),roof(.11,0),roof(0,0),
            (-A*(e+.048),h*1.098,e+.048)], [.017,.021,.024,.019,.001],
           hue(GOLD,IVORY),BRASS,m=5,n=5)
    for j in (2,4,6):
        f.stroke([roof(0,j/8),roof(.44,j/8),roof(1,j/8)],
                 [.008,.006,.002],pale,GLASS,3)
    # Diamond lattice, gold lintel and a coloured central lantern on every face.
    def window(t,v):
        return (r*A*(2*v-1),h*(.063+.659*t),r)
    f.grid(3,6,lambda t,v:blend(shade,pale,(.26+.37*sin(v*6*pi)**2)*sin(t*pi)),GLASS,window,False)
    f.tube([window(0,0),window(.83,0)],[.022,.017,.025],GOLD,BRASS,n=5,m=2)
    for side in SIDES:
        x=r*A*.69*side
        f.stroke([(x,h*.04,r+.003),(x*.58,h*.335,r+.006),(x,h*.603,r+.003)],.008,LIGHT,BRASS,2)
        f.stroke([(x,h*.327,r+.009),(x*.34,h*.327,r+.009)],.006,GOLD,BRASS,1)
    f.gem((0,h*.302,r+.011),(.091*r,.179*h,.018),pale,EDGE,n=6,m=3)
    f.stroke([(-r*A,h*.062,r),(r*A,h*.062,r)],.014,LIGHT,BRASS,1)
    f.stroke([(-r*A,h*.548,r),(r*A,h*.548,r)],.012,GOLD,BRASS,1)
    # Air-suspended bronze bell, clapper and short cut crystal strand.
    x,top_y,z=eave(0,.02)
    f.transform((x,top_y,z))
    f.bind(15,[0,.36])
    f.stroke([(0,0,0),(0,-.074,0)],.006,BRONZE,BRASS,1)
    f.bind(15,.36)
    turned(f,[(.035,-.12),(.038,-.111),(.025,-.103),(.021,-.068),(.005,-.056)],LIGHT,BRASS,6)
    f.gem((0,-.139,0),(.018,.034,.018),color,EDGE,n=5,m=2)
    f.bind()
    f.pop()


def stupa(f,y,tint):
    f.transform((0,y,0))
    turned(f,[(.152,0),(.158,.026),(.121,.038),(.068,.066),(.092,.086),(.091,.116),
              (.06,.135),(.043,.183),(.002,.367)],hue(BRONZE,LIGHT),BRASS,16)
    for j in range(5):
        y=.168+.033*j
        f.band((0,y,0),Y,.073-.012*j,.008,LIGHT,BRASS,n=12,k=4)
    f.gem((0,.363,0),(.083,.119,.083),tint,GLASS,n=8,m=4,flat=True)
    for i in range(6):
        f.transform(angle=i*pi/3)
        f.stroke([(0,.28,0),(0,.347,.087),(0,.453,.061),(0,.534,0)],
                 [.009,.012,.009,.001],GOLD,BRASS,6)
        f.pop()
    f.pop()


def lotus_plinth(f,y):
    f.transform((0,y+.032,0),scale=(1,1.41,1))
    turned(f,[(.003,-.205),(.123,-.197),(.434,-.138),(.542,-.05),(.523,.015),
              (.634,.052),(.608,.084),(.003,.084)],hue(PETROL,PEACOCK),JADE,32,scallop=.04)
    turned(f,[(.461,-.112),(.54,-.093),(.568,-.073),(.531,-.055)],
           GOLD,BRASS,32)
    for i in range(16):
        f.transform(angle=i*pi/8)
        f.leaf([(0,-.196,.097),(0,-.155,.402),(0,-.077,.577),(0,.039,.764)],
               X,.113,hue(INDIGO,0x00CFA6 if i%2 else AZURE),JADE,LIGHT,.076,6,4)
        f.pop()
    f.gem((0,-.216,0),(.125,.091,.125),0x42EBD8,GLASS,n=8,m=4,flat=True)
    f.pop()


def tower(f,levels=7):
    floor=-1.095
    h=2.066/levels
    lotus_plinth(f,floor-.083)
    for i in range(levels):
        y=floor+i*h
        r=.587-.291*i/(levels-1)
        color=GRADES[i]
        f.transform((0,y,0))
        for j in range(8):
            f.transform(angle=j*pi/4)
            pavilion(f,r,h,color,i==levels-1)
            if j%2==0 and i<2:
                bevel(f,0,.48*h,r+.021,.105,.046,.025,GOLD)
                bevel(f,0,.48*h,r+.036,.088,.035,.009,INDIGO)
                for glyph in (-.051,0,.051):
                    f.stroke([(glyph-.019,.46*h,r+.044),(glyph,.53*h,r+.044),
                              (glyph+.017,.445*h,r+.044)],.006,LIGHT,EDGE,2)
            f.pop()
        f.pop()
    crest=floor+h*(levels+.31)
    turned(f,[(.233,crest-.072),(.241,crest+.004),(.129,crest+.047),(.008,crest+.049)],
           GOLD,METAL,8,pi/8)
    stupa(f,crest+.026,GRADES[levels-1])


def ascended(f):
    tower(f,9)


def flowing_silk(f):
    # Beneath the lotus, four streamers catch the rising wind at the outer folds.
    for side in SIDES:
        for i,color in enumerate((0x0087BB,0xCC38A2)):
            path=[(.25*side,-1.407,.034),(.89*side,-1.335,-.184-.134*i),
                  ((1.125+.12*i)*side,-.709,-.344+.355*i),
                  ((1.28-.141*i)*side,-.157+.311*i,-.116+.43*i),
                  ((1.026-.22*i)*side,.295+.12*i,.28+.27*i),
                  ((.69+.271*i)*side,.781+.11*i,-.026),((.88+.31*i)*side,1.312-.24*i,-.528)]
            f.bind(6,[0,.17,.29,.45,.77,.93])
            f.tube(path,[.021,.117,.094,.076,.051,.031,.001],hue(color,blend(color,IVORY,.41)),TRAIL,
                   [.006,.021,.012,.019,.011,.005,.001],axis=Z,n=7,m=29,twist=side*(2.9+i))
            f.stroke(path,[.009,.013,.006,.002],color,ARC,31)
    f.bind()


def prismatic_bolt(f):
    f.tube([(0,0,-.677),(0,0,-.24),(0,0,.432),(0,0,.836)],
           [.002,.082,.111,.001],hue(AZURE,IVORY),ICE,n=7,m=6,flat=True)
    f.gem((0,0,.308),(.099,.099,.213),MINT,EDGE,n=7,m=4)
    f.band((0,0,.16),Z,.142,.021,LIGHT,BRASS,n=14,k=5)
    for i,col in enumerate(GRADES[:7]):
        f.transform(axis=Z,angle=i*tau/7)
        f.bind(15,[.66,.46,.09,0])
        path=[(.087,.03,-.737),(.109,.333,-.376),(0,.22,-.072),(0,.142,.147),
              (0,.144,.403),(0,.05,.569)]
        f.tube(path,[.002,.086,.071,.049,.046,.001],hue(col,blend(col,IVORY,.64)),
               JADE,[.001,.026,.061,.033,.025,.001],n=5,m=11,twist=.39,flat=True)
        f.stroke([(x,y+.024,z) for x,y,z in path],[.001,.012,.009,.013,.002],col,EDGE,11)
        f.bind()
        f.pop()


def crystal_fan(f):
    # A parrying lotus, each petal built as a pair of folded crystal vanes.
    f.gem((0,0,.054),(.242,.242,.351),AZURE,GLASS,n=14,m=6,flat=True)
    f.gem((0,0,.14),(.124,.124,.271),MINT,ARC,n=7,m=4)
    for i,col in enumerate(GRADES[:7]):
        f.transform(axis=Z,angle=i*tau/7)
        f.bind(15,[0,.23,.67])
        path=[(0,.106,.15),(-.036,.341,.296),(.036,.587,.14),(.062,.795,-.216)]
        f.leaf(path,X,.191,hue(col,blend(col,IVORY,.5)),JADE,LIGHT,.161,12,6)
        for side in SIDES:
            f.stroke([(0,.112,.161),(.124*side,.362,.274),(.162*side,.551,.167),
                      (.062,.795,-.216)],[.013,.016,.008,.001],GOLD,BRASS,8)
        f.bind()
        f.gem((0,.304,.318),(.05,.076,.034),col,EDGE,n=6,m=3)
        f.pop()
    f.gem((0,0,.386),(.079,.079,.085),IVORY,EDGE,n=7,m=3,flat=True)
    for j in range(7):
        f.transform(axis=Z,angle=j*tau/7)
        f.leaf([(0,.031,.442),(0,.105,.414),(0,.213,.253)],X,.036,
               hue(GOLD,LIGHT),BRASS,None,.18,5,4)
        f.pop()
    f.band((0,0,.24),Z,.213,.016,LIGHT,BRASS,n=28,k=5)


# Sausage casing is swept round a curved spine. Knot tails turn with the end
# tangents, while all the scoring and garnish follow the local surface.
ROAST=0xC8320A
CRUST=0x631608
PINK=0xFF6193
GRASS=0x4DAB35
CREAM=0xFFE4A2
SAFFRON=0xF78212


def link(f,skin=ROAST,toast=CRUST,style=HIDE,*,bow=.137,recipe=0,cut=True,
         scale=.191,knots=2,segments=26,sides=18):
    def axis(t):
        return unit((0,-8*bow*(2*t-1)/1.24,1))
    def centre(t):
        return (0,bow*(.982-2*(2*t-1)**2),1.24*(t-.5))
    def skin_at(t,a,extra=0):
        end=min(t,1-t)
        k=max(.172,sqrt(max(0,1-(1-min(1,end/.155))**2)))
        thick=scale*(k+.007*sin(23*t+3*a))*(.99+.013*cos(19*a+3*t))
        if recipe==10:
            thick*=.899-.104*cos(7*tau*t)
        if recipe==9:
            thick*=1-.086*cos(t*tau*5)
        return add(centre(t),mul(add(mul(X,cos(a)),mul(cross(axis(t),X),sin(a))),thick+extra))
    def shade(t,v):
        x=sin(v*tau)
        k=.124*abs(sin(tau*(t+.3*v)))+.49*(1-x)*.5
        base=blend(skin,toast,k)
        if recipe in (9,10):
            return blend(base,PORCELAIN,.27*(1+sin(6*pi*v+9*t)))
        return blend(base,CREAM,.109*clamp(x))
    f.grid(segments,sides,shade,style,lambda t,v:skin_at(t,v*tau),flat=recipe==9)
    for end in range(knots):
        d=mul(axis(end),2*end-1)
        p=centre(end)
        f.transform(p,axis=X,angle=atan2(d[2],d[1]))
        turned(f,[(.032,-.018),(.025,.032),(.067,.079),(.074,.101),(.023,.094),(.003,.071)],
               hue(toast,skin),style,8,scallop=.167)
        f.band((0,.006,0),Y,.04,.009,CREAM,BRASS,n=10,k=4)
        f.band((0,.029,0),Y,.034,.007,LIGHT,BRASS,n=10,k=4)
        f.stroke([(.029,.024,0),(.067,.052,-.021),(.096,.034,-.042)],
                 [.008,.006,.002],LIGHT,BRASS,4)
        f.pop()
    if cut:
        for i in range(3):
            t0=.286+.204*i
            def score(t,v):
                k=sin(pi*t)
                return skin_at(t0+.135*(t-.5)+(.031*v-.015)*k,pi*(-.166+1.332*t),.004+.006*k)
            f.grid(11,3,lambda t,v:blend(toast,blend(skin,CREAM,.79),.5+.5*cos(5.5*v)),
                   HIDE,score,False)
            f.stroke([skin_at(t0+.135*(t-.5)+.003,pi*(-.166+1.332*t),.011)
                      for t in (0,.17,.37,.64,.83,1)],
                     [.001,.012,.014,.011,.001],toast,HIDE,11)
    if style==HIDE:
        # Tiny, uneven toasted freckles in the skin.
        for j in range(13):
            t=.163+.67*((.618*j)%1)
            f.gem(skin_at(t,j*2.79,.002),.008+.004*(j%3),
                  CREAM if j%3==2 else toast,HIDE,n=4,m=2)
    return skin_at


def garnish(f,p,angle=0,scale=1,leaf=GRASS):
    f.transform(p,angle=angle,scale=scale)
    for i in (-1,0,1):
        f.leaf([(0,0,0),(.105*i,.091,-.111),(.229*i,.176,-.245+.066*abs(i))],
               X,.081,hue(PETROL,leaf),PETAL,0xBCE66E,i*.19,6,4,wave=.029)
    f.pop()


def recovery(f):
    link(f)
    for i in (-1,0,1):
        f.leaf([(0,.056,.512),(.139*i,.172,.434),(.221*i,.301,.417),
                (.216*i,.432-.083*abs(i),.369-.087*i)],
               (.726,0,.598),.069,hue(PETROL,GRASS),PETAL,0xBCE66E,.34*i,8,5,wave=.055)


def antidote(f):
    f.transform(scale=(.86,.87,.91))
    link(f,0xF19F35,0xA64A0D)
    f.pop()
    # Three leaves of the medicinal sprig curl back along the short link.
    for d in SIDES:
        f.leaf([(0,.013,.461),(.19*d,.022,.348),(.259*d,.104,.091),
                (.287*d,.176,-.18),(.162*d,.334,-.412)],
               (.36,.82,.15),.104,hue(0x25862D,MINT),PETAL,IVORY,.61*d,13,7,wave=.061)
    f.band((0,-.066,.507),Z,.085,.016,PEACOCK,JADE,n=14,k=4)
    f.gem((0,.026,.529),(.034,.046,.023),GRASS,GLASS,n=6,m=3)


def fervour(f):
    link(f,PINK,0xA40746,cut=False)
    for j in range(7):
        f.transform((0,.135,.041),Z,j*tau/7)
        f.leaf([(0,.085,.21),(-.057,.208,.119),(.076,.251,-.068),
                (.048,.169,-.31)],X,.089,hue(RUBY,0xFF96EF),PETAL,GOLD,.571)
        f.gem((0,.237,.128),(.032,.029,.089),IVORY,JADE,n=6,m=3)
        f.pop()
    f.gem((0,.38,.052),(.092,.048,.086),RUBY,GLASS,n=8,m=4,flat=True)


def parasol(f):
    # The umbrella crown grows directly out of the recovery link.
    turned(f,[(.328,.016),(.355,.05),(.347,.113),(.286,.201),(.184,.264),
              (.092,.291),(.003,.305)],hue(0x991632,0xFF743A),HIDE,24)
    turned(f,[(.01,-.038),(.212,-.044),(.301,-.016),(.349,.01),(.355,.055)],
           hue(0xCA7442,CREAM),HIDE,24)
    for i in range(12):
        f.transform(angle=i*tau/12)
        f.stroke([(0,-.051,.122),(0,-.048,.221),(0,.002,.341)],
                 [.004,.014,.005],IVORY,HIDE,4)
        if i%2==0:
            f.gem((0,.199,.282),(.041,.021,.019),CREAM,HIDE,n=6,m=3)
        f.pop()
    for j in range(4):
        f.gem(radial(j*pi/2,.279,.121),(.042,.015,.044),IVORY,HIDE,n=6,m=3)


def mushroom(f):
    f.transform((0,0,-.091),scale=(.89,.93,.876))
    link(f,knots=1,bow=.074,segments=22,sides=14)
    f.pop()
    f.transform((0,-.066,.354),X,1.236)
    parasol(f)
    f.pop()
    for d in SIDES:
        for j in range(3):
            f.bind(5,[0,.24,.51])
            f.leaf([(.1*d,.066,.197),(.31*d,.145,.018),((.47-.08*j)*d,.187,-.233-.113*j),
                    ((.62-.164*j)*d,.381,-.342-.169*j)],
                   (.72,.23,.35),.068,hue(0xEB7837,CREAM),PLUME,GOLD,.33*d,7,5)
    f.bind()


def viridian(f):
    surface=link(f,0x03673E,0x022019,JADE,bow=.083,cut=False)
    for j in range(3):
        a=j*tau/3
        path=[]
        for n in range(13):
            t=n/12
            path.append(surface(.117+.766*t,a+t*5.036,.006))
        f.stroke(path,[.005,.024,.019,.008],GOLD,BRASS,18)
        f.gem(path[7],(.062,.055,.086),MINT,GLASS,n=8,m=4,flat=True)
    garnish(f,(0,.145,.538),-.13,1.63,0x7FE98F)


def mirror_link(f):
    # Blood ruby in the clasp marks the source of the copy.
    for d in SIDES:
        f.transform((.152*d,0,0),Y,d*.154,scale=(.708,.708,.827))
        link(f,0xBBCDE6 if d<0 else 0x7082F1,0x323157,ICE,
             segments=21,sides=12,cut=False)
        f.pop()
    for z in (-.129,.129):
        f.transform((0,.065,z),scale=(1.21,.64,1))
        f.band((0,0,0),Z,.238,.016,GOLD,BRASS,n=16,k=5)
        f.pop()
    f.gem((0,.235,.026),(.132,.068,.153),GOLD,BRASS,n=8,m=4)
    f.gem((0,.282,.026),(.099,.057,.121),RUBY,GLASS,n=8,m=4,flat=True)
    for d in SIDES:
        f.leaf([(.216*d,.031,.411),(.412*d,.123,.174),(.492*d,.183,-.124),
                (.363*d,.122,-.393)],Y,.154,hue(PORCELAIN,AZURE),ICE,IVORY,d*.843,11,6)


def fly(f):
    f.gem((0,-.045,-.332),(.236,.209,.359),hue(BRONZE,LIGHT),BRASS,n=20,m=12)
    f.gem((0,.073,.081),(.237,.228,.236),GOLD,METAL,n=18,m=10)
    f.gem((0,.056,.36),(.207,.203,.192),LIGHT,BRASS,n=16,m=9)
    f.tube([(0,.007,.437),(0,-.068,.557),(0,-.097,.616)],
           [.044,.023,.04],BRONZE,BRASS,m=5,n=7)
    for j in range(4):
        z=-.538+.121*j
        r=.214*sqrt(1-((z+.332)/.359)**2)
        f.band((0,-.045,z),Z,r,.017,BRONZE,BRASS,n=14,k=4)
    for d in SIDES:
        f.gem((.147*d,.108,.434),(.111,.147,.112),0xC44A13,GLASS,n=10,m=6,flat=True)
        f.gem((.122*d,.173,.521),.029,IVORY,EDGE,n=6,m=3)
        f.stroke([(.051*d,.187,.464),(.076*d,.263,.506),(.137*d,.304,.515)],
                 [.018,.012,.004],BRONZE,BRASS,4)
        for j in range(3):
            z=.264-.177*j
            leg=[(.106*d,-.044,z),((.212+j*.045)*d,-.113,z),
                 ((.271+j*.066)*d,-.048,z+.124-.124*j),
                 ((.311+j*.066)*d,-.241,z+.247-.225*j),
                 ((.349+j*.074)*d,-.272,z+.292-.263*j)]
            f.tube(leg,[.024,.023,.032,.011,.004],GOLD,BRASS,n=5,m=8)
        f.bind(5,[.0,.34,.72,.97])
        wing=[(.114*d,.159,.119),(.343*d,.417,.103),(.638*d,.594,-.127),
              (.818*d,.478,-.487),(.697*d,.287,-.591),(.466*d,.158,-.43),(.114*d,.159,.119)]
        f.grid(9,6,hue(CREAM,PORCELAIN),GLASS,
               lambda t,s:mix(spline(wing[:4],t),spline(wing[3:][::-1],t),s),False)
        for edge in (wing[:4],wing[3:][::-1]):
            f.stroke(edge,[.013,.021,.011],LIGHT,BRASS,9)
        for k in (.32,.607):
            f.stroke([mix(a,b,k) for a,b in zip(wing[:4],wing[3:][::-1])],
                     [.004,.009,.003],IVORY,BRASS,9)
        f.bind()


def diamond(f):
    link(f,0x7AEFFF,0x5758C8,ICE,recipe=9,cut=False,segments=25,sides=9)
    for side in SIDES:
        f.band((0,.049,side*.341),unit((0,-side*.37,1)),.177,.012,LIGHT,BRASS,n=10,k=4)
    for j in range(5):
        f.transform((0,.116,0),Z,j*tau/5+.264)
        f.gem((0,.162,0),(.132,.099,.195),AZURE,GLASS,n=6,m=3,flat=True)
        f.gem((0,.224,0),(.031,.049,.124),0x1984DD,ARC,n=4,m=2)
        f.pop()
    for i in range(5):
        f.transform((0,.116,0),Z,i*tau/5+.264)
        f.stroke([(0,.196,-.187),(-.091,.205,0),(0,.196,.187)],
                 [.008,.017,.008],IVORY,BRASS,m=3)
        f.stroke([(0,.196,-.187),(.091,.205,0),(0,.196,.187)],
                 [.008,.017,.008],GOLD,BRASS,m=3)
        f.pop()
    f.tube([(0,.039,-.473),(0,.153,0),(0,.039,.473)],
           [.061,.097,.061],PORCELAIN,EDGE,n=8,m=9)


def caterpillar(f):
    link(f,0xAAEFD3,0x0E8FD3,GLASS,scale=.201,bow=.162,recipe=10,
         cut=False,knots=1,segments=49,sides=16)
    f.gem((0,-.057,.517),(.213,.21,.22),0x4DCEB0,JADE,n=16,m=8)
    for d in SIDES:
        f.gem((.115*d,.012,.673),(.049,.061,.044),INDIGO,GLASS,n=8,m=4)
        f.gem((.121*d,.033,.702),.018,IVORY,EDGE,n=6,m=3)
        f.stroke([(.091*d,.109,.537),(.17*d,.224,.542),(.22*d,.257,.571)],
                 [.024,.012,.008],MINT,JADE,6)
        f.gem((.22*d,.257,.571),.04,IVORY,EYE,n=7,m=4)
        for i in range(5):
            z=-.379+.172*i
            f.gem((.138*d,-.237*z*z-.021-.45*z*z,z),(.062,.068,.089),MINT,ICE,n=6,m=4)
            f.gem((.146*d,.255-.843*z*z,z),.04,PORCELAIN,GLASS,n=6,m=3,flat=True)


def vessel(f):
    # A stepped lip, inset enamel frieze and hammered bronze over the fire.
    body=[(.003,-.941),(.284,-.923),(.499,-.857),(.692,-.778),(.837,-.641),
          (.944,-.432),(.989,-.238),(.936,-.061),(.903,.037),(.939,.115),
          (.973,.164),(.961,.223),(.898,.241),(.868,.195),(.814,.075),(.761,-.24),(.004,-.47)]
    turned(f,body,lambda t,v:blend(PETROL,JET,.21+.6*sin(3*tau*t)**2),METAL,n=48)
    turned(f,[(.916,.078),(.948,.097),(.984,.111),(.987,.146),(.971,.164),(.989,.183),
              (.982,.229),(.939,.249),(.884,.248),(.849,.201),(.868,.155)],
           lambda t,v:blend(BRONZE,GOLD,.27+.71*sin(t*2.23*pi)**2),BRASS,n=48)
    turned(f,[(.991,-.268),(1.003,-.251),(.997,-.225),(.971,-.127),(.96,-.116),(.934,-.075)],
           hue(0x033138,PEACOCK),JADE,n=48)
    for y,r,k,c in ((-.885,.481,.038,BRONZE),(-.809,.664,.027,GOLD),
                    (-.24,.991,.027,LIGHT),(-.096,.959,.019,GOLD),(.205,.979,.018,IVORY)):
        f.band((0,y,0),Y,r,k,c,BRASS,n=40,k=5)
    for i in range(24):
        f.transform(angle=i*tau/24)
        f.stroke([(-.13,-.205,.997),(0,-.122,.976),(.13,-.205,.997)],
                 [.006,.014,.006],GOLD,BRASS,m=2)
        f.gem((0,-.18,.997),(.032,.029,.024),MINT if i%3==0 else GOLD,
              EDGE if i%3==0 else BRASS,n=5,m=2)
        f.pop()
    for i in range(12):
        f.transform(angle=(i+.5)*tau/12)
        f.stroke([(-.241,.047,.872),(-.133,.026,.892),(0,-.033,.942),
                  (.133,.026,.892),(.241,.047,.872)],.012,GOLD,BRASS,6)
        f.gem((0,.029,.91),(.064,.05,.022),GOLD,BRASS,n=6,m=3)
        f.gem((0,.038,.926),(.041,.036,.02),RUBY if i%2 else MINT,JADE,n=6,m=3)
        f.pop()
    for i in range(3):
        f.transform(angle=(i+.5)*tau/3)
        f.gem((0,-.517,.883),(.145,.173,.056),BRONZE,BRASS,n=7,m=4)
        f.gem((0,-.486,.922),(.108,.154,.042),PEACOCK,JADE,n=7,m=4,flat=True)
        for d in SIDES:
            f.stroke([(0,-.693,.784),(.188*d,-.593,.837),(.282*d,-.43,.923),
                      (.175*d,-.349,.96),(.079*d,-.397,.955),(.158*d,-.492,.932)],
                     [.012,.031,.028,.022,.018,.002],LIGHT,BRASS,12)
        f.pop()
    # Opaque saffron stock with an inset refractive surface.
    turned(f,[(.001,.151),(.794,.147),(.862,.15)],SAFFRON,HIDE,n=32)
    turned(f,[(.002,.167),(.365,.177),(.599,.163),(.837,.178),(.872,.19)],
           hue(HONEY,0xF3A440),WATER,n=36)


def lion(f):
    # Brow, moustache, nose guard and drooping jaw ornament face outwards
    # directly above each leg. The feet are part of the cast silhouette.
    f.gem((0,-.487,.908),(.303,.247,.147),BRONZE,BRASS,n=12,m=7,power=.77)
    f.gem((0,-.587,1.031),(.13,.064,.091),PETROL,JADE,n=9,m=4)
    f.gem((0,-.329,1.028),(.082,.17,.091),LIGHT,BRASS,n=8,m=4,flat=True)
    f.gem((0,-.311,1.091),(.047,.085,.062),RUBY,GLASS,n=6,m=4,flat=True)
    f.band((0,-.708,1.048),Z,.151,.026,GOLD,BRASS,n=18,k=6)
    for d in SIDES:
        f.gem((.172*d,-.454,1.011),(.102,.062,.057),JET,METAL,n=7,m=4)
        f.gem((.152*d,-.452,1.058),(.061,.032,.037),HONEY,EYE,n=7,m=4)
        f.stroke([(.046*d,-.48,1.073),(.194*d,-.359,1.046),(.391*d,-.299,.969),
                  (.526*d,-.409,.86),(.452*d,-.513,.863),(.389*d,-.46,.898)],
                 [.017,.053,.042,.036,.026,.004],GOLD,BRASS,14)
        f.stroke([(.018*d,-.571,1.087),(.144*d,-.542,1.082),(.31*d,-.622,.972),
                  (.424*d,-.57,.875)], [.023,.038,.023,.002],LIGHT,BRASS,9)
        f.tube([(.083*d,-.583,1.022),(.107*d,-.671,1.046),(.104*d,-.741,1.061)],
               [.04,.026,.003],IVORY,JADE,n=5,m=4)
        f.stroke([(.281*d,-.441,.971),(.526*d,-.537,.735),(.658*d,-.472,.64),
                  (.701*d,-.332,.731)], [.019,.037,.025,.003],GOLD,BRASS,9)
        f.leaf([(.187*d,-.7,.748),(.418*d,-.641,.713),(.667*d,-.463,.615),
                (.811*d,-.344,.508)],Y,.061,hue(BRONZE,GOLD),METAL,GOLD,d*.37,8,5)
    f.tube([(0,-.651,.631),(0,-.858,.726),(0,-1.036,.695),
            (0,-1.251,.711),(0,-1.399,.849)],
           [.131,.162,.103,.076,.113],hue(BRONZE,GOLD),BRASS,n=12,m=12,power=.82,lobes=6)
    f.gem((0,-.924,.795),(.107,.153,.09),PETROL,JADE,n=9,m=5)
    f.gem((0,-.927,.862),(.052,.094,.054),MINT,GLASS,n=6,m=3,flat=True)
    f.gem((0,-1.4,.844),(.152,.082,.144),GOLD,BRASS,n=10,m=5)
    for i in (-1,0,1):
        x=.083*i
        f.gem((x,-1.433,.917-.039*abs(i)),(.062,.069,.104),HONEY,BRASS,n=7,m=4)
        f.tube([(x,-1.406,.959),(x,-1.455,.999),(x,-1.506,1.032)],
               [.039,.029,.003],IVORY,JADE,n=6,m=4)


def handles(f):
    for d in SIDES:
        path=[(.866*d,-.352,0),(1.239*d,-.114,0),(1.337*d,.298,0),
              (1.258*d,.529,0),(1.043*d,.492,0),(.944*d,.21,0)]
        f.tube(path,[.144,.094,.094,.107,.079,.068],hue(BRONZE,LIGHT),
               BRASS,axis=Z,n=10,m=18,power=.56)
        f.tube([(1.062*d,-.159,0),(1.339*d,.061,0),(1.486*d,.351,0),
                (1.454*d,.572,0),(1.241*d,.711,0)],
               [.067,.09,.069,.037,.004],hue(PETROL,MINT),JADE,n=8,m=14,lobes=4)
        for side in SIDES:
            f.stroke([(x,y,.086*side)for x,y,z in path],
                     [.018,.027,.016,.019,.012,.01],PEACOCK,JADE,17)
            f.gem((1.291*d,.242,.096*side),(.062,.098,.046),RUBY,GLASS,n=8,m=4)
            f.leaf([(1.337*d,.077,.034*side),(1.478*d,.205,.024*side),
                    (1.565*d,.344,.103*side)],Y,.072,hue(GOLD,IVORY),BRASS,LIGHT,.315,8,5)
        for x,y in ((1.208,.521),(1.336,.273)):
            f.gem((x*d,y,0),(.128,.102,.123),LIGHT,BRASS,n=8,m=4,power=.71)


def twin_mirror(f):
    # Tilted bronze mirror on the rear rim. A second muted blue link is
    # sculpted inside the glass, on the opposite diagonal to the live dish.
    f.transform((0,.814,-.689),X,-.134)
    f.gem((0,0,-.032),(.642,.642,.101),INDIGO,METAL,n=32,m=8)
    f.gem((0,0,.047),(.593,.593,.057),0x318DA4,GLASS,n=32,m=10)
    f.band((0,0,0),Z,.654,.064,GOLD,BRASS,n=36,k=8)
    f.band((0,0,.06),Z,.568,.023,LIGHT,BRASS,n=36,k=5)
    for i in range(12):
        f.transform(axis=Z,angle=i*pi/6)
        f.gem((0,.663,.066),(.039,.046,.023),MINT if i%3 else RUBY,GLASS,n=7,m=3)
        f.leaf([(-.126,.566,.039),(-.08,.707,.023),(.002,.796,.004)],
               X,.041,hue(BRONZE,LIGHT),METAL,LIGHT,-.141,6,4)
        f.pop()
    for d in SIDES:
        f.stroke([(.121*d,-.443,.096),(.357*d,-.357,.115),(.462*d,.05,.107),
                  (.348*d,.341,.098),(.166*d,.494,.091)], [.004,.022,.016,.003],
                 PORCELAIN,ICE,11)
        f.stroke([(.143*d,-.431,-.097),(.457*d,-.231,-.108),(.442*d,.185,-.101),
                  (.127*d,.252,-.137),(.13*d,.033,-.147)], [.003,.034,.028,.017,.001],
                 LIGHT,BRASS,12)
    # Chased reverse with a ruby clasp, chased cloud and kingfisher feathers.
    f.gem((0,.022,-.128),(.139,.18,.068),BRONZE,BRASS,n=10,m=5)
    f.gem((0,.022,-.165),(.092,.156,.059),RUBY,JADE,n=8,m=4,flat=True)
    for d in SIDES:
        f.stroke([(.031*d,.126,-.122),(.144*d,.254,-.12),(.169*d,.367,-.119),
                  (.063*d,.47,-.1),(0,.533,-.091)], [.006,.027,.02,.016,.002],
                 LIGHT,BRASS,9)
        for j in range(3):
            t=j*.123
            f.leaf([(.064*d,-.014,-.141),((.234+t*.78)*d,.02+t,-.131),
                    ((.303+t*.62)*d,.266-.13*j,-.121),((.206+.151*j)*d,.483-.213*j,-.103)],
                   Y,.054,hue(PETROL,0x39ECBA),JADE,GOLD,.23*d,9,5)
            f.stroke([(.052*d,-.163,-.148),((.142+t*.46)*d,-.212,-.14),
                      ((.12+t)*d,-.321,-.115),((.055+t)*d,-.51+t*.412,-.092)],
                     [.007,.023,.018,.003],GOLD,BRASS,9)
        f.gem((.251*d,-.083,-.132),(.036,.059,.028),MINT,JADE,n=8,m=4)
    f.stroke([(0,.503,-.092),(0,.395,-.124),(0,.186,-.129)],
             [.005,.045,.003],MINT,JADE,6)
    f.transform((0,.216,.093),Z,-.411)
    f.transform(axis=Y,angle=pi/2,scale=(.239,.631,.687))
    link(f,0x7883CB,0x282059,ICE,cut=False,segments=16,sides=10)
    f.pop()
    f.pop()
    f.pop()


def dumpling(f,x,y,z,scale):
    f.transform((x,y,z),scale=scale)
    turned(f,[(.011,-.141),(.19,-.127),(.243,-.032),(.221,.066),(.159,.123),
              (.084,.161),(.066,.196),(.011,.167)],hue(0xCA7421,CREAM),HIDE,24,scallop=.081)
    for j in range(8):
        f.transform(angle=j*pi/4)
        f.stroke([(0,.021,.23),(.034,.132,.149),(.042,.189,.059)],
                 [.004,.014,.008],IVORY,HIDE,5)
        f.pop()
    f.pop()


def banquet(f):
    vessel(f)
    for i in range(3):
        f.transform(angle=tau*i/3)
        lion(f)
        f.pop()
    handles(f)
    twin_mirror(f)
    for x,y,z,s in ((-.49,.239,.198,.879),(.522,.27,.254,.912),(.16,.254,.551,.76)):
        dumpling(f,x,y,z,s)
    f.transform((-.346,.197,.581),X,.332,scale=.624)
    parasol(f)
    f.pop()
    for i in range(8):
        a=tau*i/8
        garnish(f,radial(a,.181,.549),-a-pi/2,.729 if i%2==0 else .932)
    f.transform((-.08,.569,.243),Z,.209)
    f.transform(axis=Y,angle=1.328,scale=1.074)
    link(f,segments=21,sides=14)
    f.pop()
    f.pop()
    # Paired lacquer chopsticks balance the main course above the broth.
    for d in SIDES:
        a=(-.134,.562,.263+.15*d)
        b=(1.171,1.121+.173*d,-.313+.126*d)
        f.tube([a,b],[.014,.027,.041],hue(BRONZE,RUBY),BRASS,n=8,m=4,power=.53)
        for k in (.771,.819,.958,1):
            f.band(mix(a,b,k),sub(b,a),.04,.009,GOLD,BRASS,n=8,k=4)


def steam(f):
    for d in SIDES:
        for i in range(3):
            a=.191+.169*i
            guide=[(d*a,.217,.353-.259*i),(d*(a+.062),.547,.327-.21*i),
                   (d*(a+.311),.826,.113-.226*i),(d*(.773+.098*i),1.056,-.181-.181*i),
                   (d*(.81+.106*i),1.359-.117*i,-.33+.131*i),
                   (d*(.59+.072*i),1.657-.134*i,-.011+.071*i)]
            f.bind(6,[0,.218,.416,.772])
            f.tube(guide,[.016,.041,.072,.089,.033,.002],hue(0xCF7F3C,PORCELAIN),
                   TRAIL,[.003,.016,.026,.01,.002],axis=X,n=8,m=23,twist=2.98*d+.219*i)
            f.stroke(guide,[.011,.017,.009,.004,.001],LIGHT,MIST,18)
    f.bind()


KITS={13:{0:tower,1:flowing_silk,2:prismatic_bolt,3:crystal_fan,4:ascended},
      15:{0:banquet,1:steam,2:recovery,3:antidote,4:fervour,5:mushroom,6:viridian,
          7:mirror_link,8:fly,9:diamond,10:caterpillar}}
