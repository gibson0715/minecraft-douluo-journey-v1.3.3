"""Open bronze gates, from the south side of the published hall.

Run python scripts/motion/atelier/regalia.py to update only regalia.dlb.
Anchor (3584.5,101,891.5), +Z towards the stair. The six token subjects
and domed colonnade follow chapters 80 and 121–124. Door angle, vignettes,
gem colours and ornament are original interpretations for this map.
https://www.kunnu8.com/douluo/41042.htm
https://www.kunnu8.com/douluo/41051.htm
https://www.hetushu.com/book/27/17836.html
"""
from carving import *

COPPER=swatch("a4623c",181)
SHADOW=swatch("352321",131)
CAST=swatch("51352a",169)
AGED=swatch("37504a",125)
CHAMPAGNE=swatch("fff1c0",202)
STEEL=swatch("99bbcf",202)
SILVER=swatch("dde9fa",190)
RUBY=swatch("c02746",139)
AMBER=swatch("ef8728",174)
LILAC=swatch("8c78b1",152)
VIOLET=swatch("59497b",139)
INDIGO=swatch("202635",117)
PAIR=(-1,1)


class Leaf(Mesh):
    """Shear the bronze skin along the stepped masonry, ±12..22, z=3..7.

    Max south corner offset relative to the centreline is 1.10 blocks.
    A return flange wraps each edge into the solid door behind it.
    """
    def __init__(self,mesh,side):
        self.mesh=mesh
        self.side=side

    def project(self,p):
        x,y,d=p
        return self.side*(17+x),y,6.16+.4*x+d

    def tri(self,a,b,c,color):
        self.mesh.tri(self.project(a),self.project(b),self.project(c),color)


def plate(p,w,h,c,col,d,depth):
    """Chamfered metal plate with a dark sunk edge and warm shoulder."""
    edges=[(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),
           (w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)]
    for i,(x,y) in enumerate(edges):
        u,v=edges[i-1]
        a,b=p.xyz(x,y,d),p.xyz(u,v,d)
        t=min(.15,.13/min(w,h))
        e,f=p.xyz((1-t)*x,(1-t)*y,d+depth),p.xyz((1-t)*u,(1-t)*v,d+depth)
        p.mesh.quad(b,a,e,f,GILT if i in (4,5,6) else BRONZE)
        p.mesh.tri(f,e,p.xyz(0,0,d+depth),col)


def facet(p,pts,col,d,h,centre=None):
    x,y=centre or tuple(sum(v[i] for v in pts)/len(pts) for i in (0,1))
    for i,b in enumerate(pts):
        tint=col if type(col)==int else col[i%len(col)]
        p.mesh.tri(p.xyz(*pts[i-1],d),p.xyz(*b,d),p.xyz(x,y,d+h),tint)


def cabochon(p,x,y,r,colour,d,k=1):
    p.jewel(x,y,r*1.27,r*k*1.27,GILT,d,.12,8,pi/8)
    p.jewel(x,y,r,r*k,colour,d+.086,.18,8,pi/8)
    p.jewel(x-.22*r,y+.38*r*k,.21*r,.18*r,GLOW,d+.205,.045,6)


def hardware(m,side):
    leaf=Leaf(m,side)
    p=Panel(leaf,0,0,0)
    p.tile(-5.48,.025,5.48,29.975,SHADOW,0)
    for q in PAIR:
        x=q*5.48
        leaf.quad((x,.025,0),(x,29.975,0),(x,29.975,-1.18),(x,.025,-1.18),CAST)
        y=15+q*14.975
        leaf.quad((-5.48,y,0),(5.48,y,0),(5.48,y,-1.18),(-5.48,y,-1.18),CAST)
        plate(p.transform(q*5.01,15),.46,14.94,.16,CAST,.01,.12)
        p.bar(q*5.3,.26,q*5.3,29.74,.055,GILT,.13,.04)
        p.bar(q*4.76,.2,q*4.76,29.8,.07,COPPER,.13,.08)
        for i in range(24):
            h=1.2*i+1.2
            p.jewel(q*5.01,h,.135,.135,OCHRE,.135,.11,6)
        for y in (1.43,10.5,19.5,28.57):
            p.jewel(q*5.01,y,.31,.37,GILT,.16,.16,4)
            p.jewel(q*5.01,y,.14,.19,GLOW,.29,.09,4)
    for y in (1.45,10.5,19.5,28.55):
        plate(p.transform(0,y),4.84,.4,.32,AGED,.05,.13)
        for x in range(-4,5):
            p.jewel(x,y,.2,.18,GILT,.19,.13,4)
            if x<4:
                p.bar(x+.18,y,x+.82,y,.04,BRONZE,.19,.08)
    for y in (4.5,15.5,25.5):
        m.lathe([(-1.6,.15),(-1.39,.5),(-1.24,.65),(-1.03,.48),
                 (-.88,.59),(.88,.59),(1.03,.48),(1.24,.65),(1.39,.5),(1.6,.15)],
                (BRONZE,GILT,OCHRE,BRONZE,COPPER,BRONZE,GILT,OCHRE,BRONZE),
                12,(11.72*side,y,3.94))
    # Swinging handles next to the free edges of the doors.
    for y in (4.1,7.9):
        cabochon(p,5,y,.27,PATINA,.18)
        leaf.lathe([(y-.19,0),(y-.15,.13),(y+.15,.13),(y+.19,0)],
                   GILT,8,(5,0,.43))
    leaf.lathe([(4.06,0),(4.14,.2),(4.35,.24),(4.56,.12),
                (7.44,.12),(7.65,.24),(7.86,.2),(7.94,0)],
               (OCHRE,GILT,BRONZE,GILT,BRONZE,GILT,OCHRE),10,(5,0,.5))
    return p


def frame(p):
    plate(p,4.50,4.04,.92,CAST,.01,.085)
    plate(p,4.28,3.83,.85,INDIGO,.1,.075)
    # Gilt double leaves at each mitre with a small air gap over the enamel.
    for a in PAIR:
        for b in PAIR:
            u=p.transform(sx=a,sy=b)
            u.stroke(OCHRE,[(2.21,3.31,.01),(3.06,3.46,.09),(3.68,3.11,.105),
                              (3.89,2.53,.084),(3.72,1.76,.01)],d=.185,h=.08)
            u.ray(3.66,3.07,-2.74,.82,.13,GILT,.199,.091,.3)
            u.ray(3.68,2.99,-1.8,.87,.115,GILT,.199,.094,-.31)
            u.jewel(3.71,3.11,.13,.13,GLOW,.24,.12,6)
            u.ray(.18,3.5,-.09,1.72,.055,BRONZE,.187,.04,.09)
    for b in PAIR:
        p.jewel(0,b*3.49,.25,.16,GILT,.195,.12,4)
    return p.transform(z=.203)


def sword(p):
    # Double-edged, with a tapering fuller, twin feather quillons and a
    # jewelled guard. Seven studs are punched into the blade's ridge.
    tip=p.xyz(0,3.35,.06)
    p.bar(0,-2.85,0,-1.21,.26,BRONZE,.03,.17)
    for i in range(5):
        y=-2.65+i*.25
        p.bar(-.21,y-.08,.21,y+.08,.06,GILT,.16,.07)
    for q in PAIR:
        u=p.transform(sx=q)
        edge=u.xyz(.435,2.26,.06)
        ridge=u.xyz(0,2.26,.275)
        u.mesh.tri(tip,edge,ridge,CHAMPAGNE if q<0 else SILVER)
        u.mesh.quad(ridge,edge,u.xyz(.55,-1.28,.05),u.xyz(0,-1.28,.32),
                    SILVER if q<0 else STEEL)
        u.bar(.55,-1.28,.435,2.26,.05,GILT,.064,.052)
        u.stroke(GILT,[(0,-1.12,.31),(.86,-1.32,.26),(1.72,-1.07,.21),
                       (2.42,-.52,.15),(2.81,.05,.01)],d=.125,h=.23)
        for i in range(3):
            x=.51+.44*i
            u.ray(x,-1.23+i*.1,1.06-.14*i,1.59+.21*i,.18,CHAMPAGNE,.03,.17,-.28)
            u.ray(x,-1.28+i*.072,5.39+.055*i,1.47-i*.07,.12,OCHRE,.07,.13,.33)
        u.spiral(.98,-.99,.41,-1.6,LIME,.092,.225,.13)
        u.jewel(2.41,-.53,.105,.105,GLOW,.302,.088,6)
    p.stroke(INDIGO,[(0,2.56,.005),(0,1.63,.125),(0,-.72,.17),(0,-1.1,.015)],d=.294,h=.065)
    for i in range(7):
        p.jewel(0,1.76-.365*i,.072,.122,GLOW,.351,.053,4)
    cabochon(p,0,-1.25,.42,AZURE,.322,1.19)
    cabochon(p,0,-2.89,.247,JADE,.172,1.1)


def hammer(p):
    # Barrel-shaped hammer. Knurled grip, iron binding, blue thunder inlay.
    p.bar(0,-2.89,0,.54,.31,COPPER,.03,.24)
    for i in range(7):
        y=-2.7+.28*i
        p.bar(-.24,y+.083,.24,y-.083,.071,CHAMPAGNE,.22,.08)
    for h in (-2.86,-.69,-.43):
        p.bar(-.44,h,.44,h,.135,GILT,.265,.11)
    p.jewel(0,-2.93,.31,.35,STEEL,.186,.16,8)
    plate(p.transform(0,1.12),2.9,1.19,.42,STEEL,.05,.11)
    for q in PAIR:
        u=p.transform(sx=q)
        plate(u.transform(2.74,1.12),.48,1.32,.33,GILT,.17,.16)
        plate(u.transform(1.98,1.12),.19,1.15,.14,BRONZE,.17,.14)
        plate(u.transform(1.32,1.12),.48,.99,.21,INDIGO,.17,.085)
        u.bar(2.82,.32,2.82,1.91,.054,CHAMPAGNE,.315,.08)
        for j in range(3):
            y=.55+.57*j
            u.jewel(1.97,y,.119,.119,SILVER,.3,.08,6)
            u.stroke(GILT,[(1.07,y+.22),(1.51,y),(1.07,y-.22)],.072,.27,.081,n=1)
        u.stroke(AZURE,[(2.82,-.24,.016),(2.42,-.92,.113),(2.05,-.76,.078),
                        (1.71,-1.77,.139),(1.43,-1.63,.09),(.76,-2.76,.01)],d=.038,h=.12,n=1)
    plate(p.transform(0,1.12),.86,1.59,.32,GILT,.17,.18)
    plate(p.transform(0,1.12),.64,1.4,.39,LAPIS,.35,.08)
    p.stroke(WHITE,[(.31,2.29,.02),(-.27,1.12,.156),(.29,1.22,.137),(-.31,-.03,.008)],
             d=.45,h=.138,n=1)


def crown(p):
    # Five points and a raked gem-set lower circlet with hanging tear pearls.
    for q in PAIR:
        u=p.transform(sx=q)
        facet(u,[(0,-1.27),(2.52,-1.09),(3.18,1.9),(2.17,.59),
                 (1.47,2.22),(.79,.63),(0,2.53)],(GILT,COPPER,OCHRE),.064,.24,(1.21,-.4))
        for x,y in ((1.51,2.26),(3.18,1.92)):
            u.stroke(CHAMPAGNE,[(x-.57,-.96,.156),(x-.44,.71,.102),(x,y,.18)],d=.21,h=.169)
            cabochon(u,x,y,.217,JADE,.321,1.35)
        u.stroke(GILT,[(0,-1.71),(1.15,-1.58),(2.4,-1.35)],.385,.205,.21)
        u.stroke(CHAMPAGNE,[(0,-1.98),(1.15,-1.85),(2.37,-1.62)],.083,.32,.11)
        for i in range(3):
            x=.82+.694*i
            cabochon(u,x,-1.674+i*.142,.147,PEARL,.416)
            u.jewel(x,-2.44+.21*i,.129,.331,GILT,.285,.13,6)
            u.bar(x,-1.7+i*.14,x,-2.43+.21*i,.038,GILT,.267,.1)
        u.spiral(1.53,-.24,.535,-2.84,CHAMPAGNE,.118,.314,.109)
    p.stroke(GILT,[(0,2.95,.035),(0,1.78,.394),(0,.557,.543),(0,-1.46,.313)],d=.22,h=.253)
    cabochon(p,0,2.69,.204,GLOW,.421,1.24)
    cabochon(p,0,.48,.417,RUBY,.456,1.54)
    cabochon(p,0,-1.66,.378,RUBY,.408,1.1)
    p.jewel(0,-2.7,.231,.415,CHAMPAGNE,.256,.26,8)


def spectre(p):
    # A broken cameo. The left cheek is in profile, and the missing side
    # of the mask and shoulders dissipates into three independent streams.
    p.stroke(VIOLET,[(2.68,2.39,.015),(1.03,2.23,.449),(.49,1.41,1.005),
                     (.26,.63,.91),(1.16,-.19,.573),(2.78,.08,.012)],d=.031,h=.184)
    p.stroke(OCHRE,[(-2.93,-2.04,.02),(-1.96,-1.35,.43),(-.65,-.95,.705),
                    (-.49,.13,.396)],d=.061,h=.171)
    facet(p,[(-.51,.67),(-.43,-.73),(.58,-1.54),(1.26,-1.09),(.75,.87)],
          (LIME,OCHRE,GILT),.199,.21)
    face=[(-1.54,1.81),(-1.43,1.39),(-1.77,.93),(-1.48,.83),(-1.55,.659),
          (-1.4,.575),(-1.476,.47),(-1.337,.376),(-1.27,.111),(-.821,.096),
          (-.127,.56),(.292,1.42),(.151,2.03),(-.74,2.35)]
    facet(p,face,(LIME,CHAMPAGNE,GILT),.253,.247,(-.74,1.14))
    p.stroke(INDIGO,[(-1.44,1.524,.036),(-1.113,1.413,.146),(-.54,1.625,.006)],d=.435,h=.119)
    p.jewel(-1.16,1.412,.09,.057,WHITE,.542,.033,8)
    p.stroke(INDIGO,[(-1.52,.648,.034),(-1.39,.621,.053),(-1.02,.658,.001)],d=.38,h=.055)
    p.stroke(SILVER,[(-1.93,1.61,.013),(-1.31,2.586,.25),(-.24,2.899,.4),
                     (.986,2.32,.283),(1.573,1.741,.169),(2.747,1.69,.006)],d=.225,h=.16)
    p.stroke(LILAC,[(-1.63,1.843,.049),(-.794,2.237,.234),(-.101,1.977,.383),
                    (.17,1.058,.286),(.968,.396,.227),(2.76,.713,.004)],d=.277,h=.225)
    for j in range(3):
        y=.263*j
        p.stroke((GILT,SILVER,LILAC)[j],[(-.63,2.22+y,.018),(.29,1.786+y,.104),(.962,.98+y,.091),
                 (1.912,.819+y,.048),(2.863,1.237+y,.002)],d=.404,h=.137)
    p.jewel(-.077,1.131,.173,.264,LIME,.416,.128,10)
    p.jewel(-.122,.603,.112,.297,JADE,.422,.113,6)
    p.stroke(STEEL,[(-2.95,-2.42,.007),(-2.32,-1.741,.34),(-1.68,-1.536,.35),
                     (-.66,-1.79,.459),(.87,-2.611,.336),(2.49,-3.021,.005)],d=.237,h=.226)
    for i in range(3):
        p.stroke((SILVER,LILAC,GILT)[i],[(-2.65,-2.74+.26*i,.034),(-1.17,-2.59+.41*i,.113),
                 (.28,-1.81+.47*i,.22),(1.42,-1.08+.341*i,.135),(3.053,-.654+.322*i,.015)],
                 d=.374+i*.036,h=.154)
        x,y=2.167+i*.328,-1.836+.31*i
        p.jewel(x,y,.098,.253,CHAMPAGNE,.143,.113,4,-.477)
    cabochon(p,-.47,-1.72,.236,JADE,.565,1.22)


def dragon(p):
    # Coiled dragon with a forked antler, trailing whiskers and a scalloped
    # spine. The silhouette is kept open between the jaw and the tail.
    p.stroke(GILT,[(-2.15,-1.39,.01),(-2.45,-2.131,.148),(-1.31,-2.84,.401),
                   (.83,-2.744,.523),(2.124,-1.582,.651),(1.936,.08,.78),(.774,1.02,.714),
                   (-.51,1.238,.486)],d=.032,h=.283)
    p.stroke(JADE,[(-2.28,-2.142,.049),(-1.17,-2.856,.152),(.9,-2.707,.274),
                   (2.207,-1.507,.35),(1.89,.044,.428),(.462,1.211,.271)],d=.222,h=.151)
    for i in range(11):
        a=-1.964+.301*i
        x,y=-.13+2.42*cos(a),-1.035+1.901*sin(a)
        p.stroke(LIME,[(x-.35*cos(a),y-.35*sin(a),.024),
                        (x-.112*sin(a),y+.112*cos(a),.096),(x+.36*cos(a),y+.36*sin(a),.012)],
                 d=.329,h=.093,n=2)
        if i>3:
            p.ray(x+.377*cos(a),y+.377*sin(a),a+.35,.917,.204,GILT,.039,.184,-.64)
    for i in range(3):
        p.ray(-.54,1.33,.38+i*.376,3-i*.12,.283,GILT,.112,.191,-.23)
    p.stroke(CHAMPAGNE,[(-.89,1.636,.21),(-.59,2.445,.173),(.063,2.49,.16),(.83,3.17,.009)],d=.289,h=.138)
    p.stroke(CHAMPAGNE,[(-.62,2.389,.144),(-1.188,2.815,.086),(-1.24,3.17,.018)],d=.28,h=.102)
    p.stroke(OCHRE,[(-2.728,-.411,.015),(-2.384,-.714,.171),(-1.161,-.366,.214),
                     (-.36,.367,.43),(.016,1.481,.491)],d=.209,h=.131)
    facet(p,[(-2.916,.15),(-3.17,.616),(-2.856,.901),(-2.143,.814),(-1.585,1.743),
             (-.324,2.016),(.496,1.166),(.072,.24),(-.79,.511),(-1.685,.256)],
          (GILT,LIME,CHAMPAGNE),.252,.244,(-1.36,.965))
    p.stroke(LAPIS,[(-1.892,1.227,.063),(-1.327,1.12,.215),(-.463,1.483,.018)],d=.467,h=.132)
    p.jewel(-1.391,1.15,.201,.092,WHITE,.602,.069,8,.229)
    p.jewel(-2.741,.612,.138,.086,INDIGO,.398,.055,8)
    for i in range(4):
        p.jewel(-2.63+.46*i,.163+.074*i,.108,.31 if i==0 else .203,SILVER,.264,.094,4,-.203)
    p.stroke(GILT,[(-2.641,.818,.072),(-3.127,1.221,.059),(-2.632,2.084,.047),
                   (-2.705,2.473,.006)],d=.417,h=.108)
    p.stroke(CHAMPAGNE,[(-2.12,.512,.106),(-3.285,.049,.074),(-3.079,-1.34,.058),
                        (-3.409,-1.917,.014)],d=.399,h=.091)
    p.stroke(GILT,[(-1.72,-.665,.185),(-1.173,-1.218,.143),(-1.32,-1.954,.013)],d=.201,h=.146)
    cabochon(p,-.02,-1.187,.297,AZURE,.183)


def chrysanthemum(p):
    # Overlapping rows of rolled florets grow from copper outer petals to
    # polished champagne gold at the centre. Each petal has a folded lip.
    for row,(count,r,col,w) in enumerate(((22,3.34,COPPER,.295),(17,2.883,GILT,.312),
                                          (13,2.244,LIME,.291),(11,1.59,GILT,.239))):
        for i in range(count):
            a=i*tau/count+.154*row
            b=1 if i%2 else -.78
            size=r*(1-.062*(i%2)+.019*sin(4*i))
            def point(x,y,h):
                return (size*x*cos(a)-y*sin(a),size*x*sin(a)+y*cos(a),h*w)
            d=.027+.106*row
            p.stroke(col,[point(.19,.035,.09),point(.526,.173*b,.681),
                          point(.823,.097*b,1),point(1,-.075*b,.372),point(.96,-.165*b,.037)],
                     d=d,h=.143,n=2,ridge=False)
            p.stroke(CHAMPAGNE,[point(.542,.142*b,.074),point(.851,.06*b,.167),
                                 point(1,-.079*b,.012)],d=d+.101,h=.056,n=2,ridge=False)
    for i in range(27):
        a=i*2.399963
        r=.161*sqrt(i)
        p.jewel(r*cos(a),r*sin(a),.156,.157,AMBER if i%4 else GLOW,.463,.135,6)


def chased(p):
    # Small chased details on the fixed frame of the doors. Keeping the
    # stile decoration narrow preserves the silhouette of each subject.
    for side in PAIR:
        u=p.transform(sx=side)
        for y in (0.74,29.26):
            u.stroke(COPPER,[(.27,y,.019),(1.98,y-.15,.091),(3.42,y+.08,.107),
                             (4.47,y-.1,.006)],d=.06,h=.121)
            u.jewel(0.34,y,.31,.112,LIME,.135,.13,4)
            for j in range(4):
                u.ray(.72+.811*j,y-.03,j*.066+.31,.585,.092,GILT,.078,.105)
        for y in (1.45,10.5,19.5,28.55):
            u.spiral(4.361,y,.344,.73*pi,COPPER,.096,.28,.119,count=13)
            for j in range(4):
                x=.47+j
                u.jewel(x,y,.125,.176,GLOW if j%2==0 else JADE,.278,.061,6)
        for y in (6,15,24):
            u.stroke(AGED,[(4.51,y-2.37,.014),(4.425,y-1.66,.144),(4.474,y,.19),
                           (4.441,y+1.616,.134),(4.51,y+2.36,.012)],d=.12,h=.154)
            u.jewel(4.473,y,.146,.69,GILT,.22,.101,4)
            u.jewel(4.473,y,.068,.393,GLOW,.303,.087,4)


def fanlight(m):
    # The fluted arch over the 21-block opening contains a gold, glazed
    # half sun. Set the tracery against the panes, beneath the outer arch.
    p=Panel(m,0,30.5,.542)
    p.ellipse(0,0,9.62,9.6,OCHRE,.133,.017,.12,40,.067,pi-.067)
    at=lambda a,r:(r*cos(a),r*sin(a))
    for i in range(5):
        a=(i+.5)*pi/5
        p.ray(0,0,a,9.25,.17,GILT,.05,.187)
        for side in PAIR:
            coords=[at(a+k*side,r) for r,k in ((1.7,0),(3.15,.195),(6.141,.214),
                    (7.27,.139),(8.03,0),(8.65,-.075),(9.56,-.123))]
            p.stroke(BRONZE,coords,.148,.034,.2)
            p.stroke(LIME,coords,.045,.216,.076)
            p.stroke(GILT,[at(a+k*side,r)for r,k in ((3.65,0),(4.861,.088),
                            (6.23,.119),(6.861,.067),(7.328,0))],.078,.061,.13)
        p.jewel(*at(a,5.7),.72,.283,CHAMPAGNE,.174,.18,4,a)
        p.jewel(*at(a,5.7),.54,.157,GLOW,.28,.161,4,a)
    # The lower transom links the two pivots.
    lintel=Panel(m,0,30.5,2.545)
    for x in range(-10,11):
        lintel.jewel(x,0,.354,.271,BRONZE,.04,.13,4)
        lintel.jewel(x,0,.217,.157,GLOW if x%5==0 else LIME,.145,.08,4)
        if x<10:
            lintel.bar(x+.29,0,x+.71,0,.092,OCHRE,.04,.118)
    for side in PAIR:
        lintel.bar(0,.383*side,10.74,.383*side,.075,CHAMPAGNE,.03,.114)
        lintel.bar(0,.383*side,-10.74,.383*side,.075,CHAMPAGNE,.03,.114)


def seraph(m):
    # Arch keystone. Six chased, stepped wings and no second set of seals.
    for side in PAIR:
        p=Panel(m,0,0,3.545,side)
        for row,(start,end,top) in enumerate(((45,17,46),(46,12,50),(47,7,54))):
            def rib(t,w):
                return t*end,start+(top-start)*t-2*sin(t*pi)+2,w
            d=.026+row*.135
            p.stroke(GILT,[rib(.13,.8),rib(.37,.561),rib(.672,.41),rib(.825,.367),rib(1,.076)],
                     d=d,h=.35)
            p.stroke(CHAMPAGNE,[rib(.13,.19),rib(.47,.146),rib(.874,.107),rib(1,.005)],
                     d=d+.264,h=.152)
            for i in range(3,end):
                t=i/end
                x,y,_=rib(t,.001)
                v=p.transform(x,y,d)
                # Return each shaft to its stepped stone rib, including the
                # gaps between the half-block lower feathers.
                a,b=v.xyz(-.095,-1.19,-1.22),v.xyz(.095,-1.19,-1.22)
                c,e=v.xyz(.095,-1.19,.186),v.xyz(-.095,-1.19,.186)
                m.quad(a,b,c,e,BRONZE)
                m.quad(v.xyz(0,-.32,-1.22),v.xyz(0,-1.44,-1.22),
                       v.xyz(0,-1.44,.124),v.xyz(0,-.32,.124),OCHRE)
                v.stroke(CHAMPAGNE if i%3 else LIME,[(0,0,.147),(.071,-.76,.471),(.66,-1.886,.342),
                         (1.591,-2.286,.015)],d=.03,h=.312)
                v.stroke(OCHRE,[(-.083,0,.014),(.024,-.831,.078),(.618,-1.883,.063),
                         (1.465,-2.259,.013)],d=.249,h=.144)
    p=Panel(m,0,47.5,4.555)
    for side in PAIR:
        u=p.transform(sx=side)
        u.stroke(BRONZE,[(0,7.18,.018),(1.25,2.94,.334),(2.59,.38,.417),
                         (1.65,-1.97,.335),(.744,-3.637,.22),(0,-6.12,.026)],d=.026,h=.344)
        u.stroke(LIME,[(0,7.18,.018),(1.25,2.94,.15),(2.59,.38,.114),
                       (1.65,-1.97,.152),(.744,-3.637,.091),(0,-6.12,.012)],d=.341,h=.153)
    cabochon(p,0,0,1.533,AMBER,.124,2.205)


def regalia():
    m=Mesh()
    for side,subjects in ((-1,(sword,hammer,crown)),(1,(spectre,dragon,chrysanthemum))):
        panel=hardware(m,side)
        chased(panel)
        for y,subject in zip((6,15,24),subjects):
            mount=frame(panel.transform(y=y))
            subject(mount)
    fanlight(m)
    seraph(m)
    return m


if __name__=="__main__":
    dest=Path(__file__).resolve().parents[3]/"mod/src/main/resources/assets/douluoui/architecture"
    regalia().export(dest/"regalia.dlb")
