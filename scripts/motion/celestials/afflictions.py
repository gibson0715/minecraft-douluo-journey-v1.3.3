"""Short combat states sculpted in local metres for the client renderer.

No camera-facing quads, entities or world writes. Every silhouette is built
around its contact point. The chain is periodic over exactly two metres.
"""
from forge import (BRASS, EDGE, EYE, FLAME, GLASS, ICE, JADE, METAL,
                   SCALE, WATER, X, Y, Z, SIDES, add, sub, mul,
                   unit, cross, mix, radial, rotate, spline, clamp,
                   hue, pi, tau, cos, sin)
from botanical import _indexed, folded, inlay, ramp

ORIGIN = (0., 0., 0.)
SOFT, TRACE, FLARE, VEIL, LACE = 22, 23, 29, 30, 31
SEA, RIME, FROST = 0x1250AC, 0x46B5EF, 0xBDFBFF
INDIGO, LAPIS, BLUE = 0x0B1534, 0x054592, 0x42D8FF
COPPER, GOLD, LEMON, CREAM = 0x954514, 0xED9719, 0xFFD156, 0xFFF0C3
ONYX, SLATE = 0x060510, 0x242035
MOSS, JADEITE, LIME = 0x02382E, 0x009D80, 0xABEF66


def prism(f, start, end, width, seed, *, depth=1., accent=0, n=6,
          tones=(SEA, RIME, FROST), mat=ICE):
    """A real cut stone with a lopsided bevel, a broad face and a split cap."""
    spine = sub(end, start)
    axis = unit(spine)
    right = unit(cross(axis, X if abs(axis[0])<.814 else Z))
    face = cross(axis, right)
    q = seed*2.17
    def ring(t, u):
        a = tau*u + q
        r = spline([.015, .76, 1., .862, .579, .008], t)*width*(1.+.093*sin(3*a+.23))
        z = t+.136*sin(pi*t)*cos(a+seed)
        r1 = r*cos(a)+width*.119*sin(t*pi)
        r2 = r*depth*sin(a)
        return add(add(start, mul(spine, z)), add(mul(right,r1),mul(face,r2)))
    def pigment(t,u):
        return ramp(.14+t*.77+.203*cos(tau*u+q),*tones)
    f.grid(5,n,pigment,mat,ring,flat=True)
    for k in range(accent):
        angle = (1+2*k)/n
        edge = [ring(t,angle) for t in (0.,.2,.4,.6,.8,1.)]
        f.stroke(edge, [.004*width,.054*width,.036*width,.003*width],
                 hue(tones[1],tones[2]),EDGE,6)
    if accent>1:
        # Irregular microfracture crossing one facet, completely attached.
        path = [mix(ring(t,1/n), ring(t,2/n), s) for t,s in
                ((.2,.36),(.27,.91),(.307,.33),(.38,.65),(.414,.496),(.5,.85))]
        f.stroke(path, [.002, .035*width, .001], hue(tones[1],tones[2]),EDGE,7)


def frozen(f):
    f.transform(origin=(0.,.009,0.))
    # The chest and central face are visible from either side. The taller
    # fractures grow along the shoulders, with one crown offset towards the back.
    for d in SIDES:
        f.transform(scale=(d,1.,1.))
        for i,(x,z,h) in enumerate(((.31,.402,.436),(.466,.186,.807),
                                     (.536,-.078,1.151),(.461,-.279,.714),
                                     (.243,-.458,.404))):
            a = i+.57*d
            root = (.81*x, -.982, .843*z)
            peak = (x+.022*sin(a), h-.146*(1.-d)*.5+.041*sin(3.4*a), z)
            prism(f, root, peak, .167+.021*cos(a), a, depth=.746, accent=3, n=7)
            for j in range(3):
                p = mix(root,peak,.161+.086*j)
                v = (.072+.034*j,.562+.244*j+.093*cos(a),(.11-.11*j)*d)
                prism(f, p, add(p,v), .068+.027*cos(1.36*i+j), j*2.8+a,
                      depth=.66, accent=1)
            if 0<i<4:
                for j in range(3):
                    p=mix(root,peak,.437+.061*j)
                    end=add(p,(.096-.047*j,.416+.081*j,.126*sin(j*2.09)-.042))
                    prism(f,p,end,.064+.013*cos(a),j+a,depth=.72,accent=2,
                          tones=(SEA,0x5497D6,FROST),mat=GLASS)
        f.pop()
    for i in range(13):
        a = i*tau/13+.194
        p = radial(a,-.941,.322)
        h = -.063+.212*sin(i*4.145)
        prism(f,p,radial(a+.111,h,.526+.073*cos(i)),.126,i,accent=2)
        for j in range(3):
            r = .611+.051*cos(i*3.14+j)
            ang = a-.139+.15*j
            prism(f, radial(ang-.15,-.937,.338),radial(ang, -.853+.223*(j%2),r),
                  .082, i*2.01-j, depth=.539, accent=1)
    # A patterned ice shelf at the feet connects the tall planes.
    for j in range(10):
        a = j*tau/10
        g = [radial(a,-.919,.082),radial(a+.11,-.9,.311),
             radial(a+.117,-.925,.516),radial(a-.03,-.885,.717)]
        f.tube(g,[.042,.145,.109,.001],hue(SEA,FROST),ICE,
               [.033,.057,.037,.002],axis=radial(a+pi*.5),m=8,n=6,flat=True)
        for d in SIDES:
            b=[g[0],g[1],radial(a+.113+d*.177,-.904,.517),g[-1]]
            f.stroke(b,[.004,.013,.008,.001],hue(RIME,FROST),EDGE,9)
    def skirt(t,s):
        u=s*tau
        h=-.913+t*(.318+.129*sin(7*u)+.069*cos(11*u))
        r=.518+.044*t+.027*sin(3*u)+.031*cos(13*u)
        return radial(u,h,r)
    f.grid(5,64,hue(SEA,RIME),GLASS,skirt,flat=True)
    f.pop()


def rime(f):
    f.transform(origin=(0.,.025,0.))
    # Six complete dendrites with offset secondary forks. The low crystalline
    # film remains readable under a moving character, without a floating decal.
    for i in range(6):
        a=i*tau/6+.153
        f.bind(9,[0.,.032,.043])
        core=[radial(a,.013,.026),radial(a,.019,.229),
              radial(a,.032,.618),radial(a,.06,.982)]
        f.tube(core,[.047,.056,.029,.001],hue(SEA,FROST),ICE,
               [.014,.021,.018,.001],axis=radial(a+pi*.5),m=12,n=6,flat=True)
        f.stroke(core,[.004,.009,.008,.001],hue(RIME,FROST),EDGE,14)
        for d in SIDES:
            for j in range(3):
                r=.241+.189*j
                p=radial(a,.023,r)
                q=radial(a+d*(.436-.092*j),.054+.043*(j%2),r+.219)
                prism(f,p,q,.039-.004*j,a+j,accent=1)
                if j<2:
                    k=mix(p,q,.51)
                    f.stroke([k,radial(a+d*.292,.044,r+.144),
                              radial(a+d*.391,.076,r+.14)],
                             [.009,.012,.001],FROST,EDGE,6)
            p=radial(a+d*.22,.020,.42)
            prism(f,p,radial(a+d*.312,.227+.124*cos(i*2.37),.622),
                  .068,a+d,depth=.647,accent=1)
        f.bind(9,.035)
        prism(f,core[1],radial(a+.128,.204+.16*cos(i),.495),.081,i,accent=2)
    f.bind()
    f.pop()
    def film(t,s):
        a=s*tau+.153
        r=.017+t*(.62+.171*cos(a*6-.918)+.067*cos(a*18-2.754))
        return radial(a,.009+.0033*sin(11*a)+.006*t,r)
    f.grid(6,84,hue(0x116FA8,0x9DE6F8),VEIL,film)
    for i in range(6):
        a=(i+.5)*tau/6
        g=[radial(a,.018,.068),radial(a-.11,.024,.197),
           radial(a+.11,.038,.322),radial(a,.086,.504)]
        f.leaf(g,radial(a+pi*.5),.084,hue(SEA,FROST),ICE,
               0x96DFFF,.01,10,6)
    f.bind()


def toxin(f):
    # Green vitriol rolls around the violet nidus. Each hanging bead pulls
    # down a different length of the membrane, keeping the silhouette liquid.
    venom, plum, sap, acid = 0x1B042F, 0x9826CE, 0x147210, 0x9FFA34
    def spill(t,u):
        a=tau*u
        h=spline([.496,.381,.354,.296,.186,.093,-.041,-.104,-.193,-.236,-.302,-.315,-.318],t)
        r=spline([.003,.042,.108,.149,.195,.217,.173,.142,.107,.084,.059,.031,.001],t)
        r*=1.+.145*cos(3*a+4*t)+.056*sin(7*a-t)+.046*cos(4*a)
        h-=.118*max(0.,sin(5*a)+.28*cos(2*a))**3*sin(t*pi)**2*t
        return add(radial(a,h,r),(.047*sin(8*t),0.,.058*sin(t*5)))
    f.bind(6,.152)
    p=(.006,.093,.024)
    f.gem(p,(.152,.205,.167),hue(0x43036D,0xBE1DEA),SOFT,20,14)
    f.gem(p,(.161,.219,.187),lambda t,u:ramp(.17+t*.51+.19*sin(3.*t+tau*2*u),
          venom,0x830EBB,0xF390FF),GLASS,20,12)
    for d in SIDES:
        f.transform(axis=Y,angle=pi if d<0 else 0.)
        wound=[(-.033,.205,.119),(-.089,.134,.153),(-.033,.102,.192),
               (.039,.099,.182),(.074,.023,.153),(.011,-.034,.145)]
        f.tube(wound,[.003,.021,.009,.019,.013,.001],hue(0x6110AA,plum),TRACE,
               axis=X,m=17,n=7,lobes=3)
        f.stroke(wound,[.001,.007,.003,.008,.001],hue(plum,0xE0ABFF),EDGE,15)
        for x,y,z,r in ((.049,.174,.162,.018),(-.093,.061,.145,.024),
                        (.112,.11,.105,.031),(.091,.145,.13,.015)):
            f.gem((x,y,z),r,hue(plum,0xFFA7EB),GLASS,9,6)
        f.pop()
    f.bind(6,[.08,.18,.195,.26])
    for i in range(5):
        def coat(t,s):
            extent=1.-.773*sin(pi*t)**1.56
            u=.022+.2*i+.1*extent*(2*s-1)+.037*sin(8*t)
            return spill(t,u)
        f.grid(24,6,lambda t,u:ramp(.1+.72*t+.27*sin(tau*3*u+9*t),
                                    0x0F4205,0x38940C,acid),VEIL,coat,wrap=False)
    for i in range(5):
        a=i*1.2566+.115
        guide=[spill(t,(.021+.2*i+.037*sin(8*t))%1) for t in (.141,.221,.286,.493)]
        x,z=guide[-1][0],guide[-1][2]
        low=-.397+.129*cos(a*3.01)
        guide.extend([(x*1.051,-.137,z*1.024),(x*1.009,low+.095,z*1.036),
                      (x*1.055,low+.042,z*1.096),(x*1.064,low,z*1.103)])
        f.bind(6,[.129,.154,.199,.284])
        f.tube(guide,[.013,.052,.051,.042,.024,.019,.046,.002],
               lambda t,u:ramp(.87*t+.095*sin(tau*u),MOSS,sap,acid,0x8BCC29),
               WATER,n=12,m=28,lobes=3)
        f.stroke(guide,[.007,.022,.012,.013,.004,.005,.018,.001],hue(sap,acid),EDGE,23)
        if i%2==0:
            pt=spill(.361,(.2*i+.054)%1)
            f.gem(pt,(.044,.063,.044),hue(sap,acid),WATER,9,6)
    for i in range(2):
        def stream(t):
            a=-.916+pi*i+5.326*t+.219*sin(7*t)
            h=.401-.567*t-.051*cos(t*9.)
            return radial(a,h,.233+.075*sin(8*t+2*i))
        f.bind(6,[.38,.186,.217,.27,.11])
        f.tube(stream,[.002,.026,.043,.021,.054,.026,.002],hue(acid,sap),VEIL,
               [.004,.033,.071,.033,.027,.024,.001],Y,8,28,twist=2.18)
        f.tube(stream,[.001,.012,.017,.007,.026,.014,.001],hue(sap,acid),JADE,n=8,m=26)
    f.bind()


def fire(f):
    # A folded hot core and wind-drawn plumes. The veils carry shader flow
    # along their length, so turbulence still reads in a paused flame.
    ruby, amber, solar = 0x9F100B, 0xFF5803, 0xFFE066
    red = 21
    core=[(-.026,.018,.001),(.052,.178,.037),(-.078,.357,.004),
          (-.066,.551,-.032),(.107,.739,.053),(.151,.923,.08),
          (.052,1.148,.047),(.086,1.34,-.018),(.274,1.604,-.014)]
    f.bind(6,[0.,.058,.21,.447,.95])
    f.tube(core,[.003,.211,.242,.148,.143,.081,.053,.029,.001],
           lambda t,u:ramp(t+.16*sin(3*t+4*tau*u),solar,amber,ruby),
           red,[.003,.139,.176,.127,.13,.084,.041,.029,.001],X,16,36,
           twist=3.542,lobes=5)
    for i in range(7):
        a=tau*i/7
        height=1.124+.294*sin(i*2.35)+.143*cos(i*3.41)
        def gale(t):
            head=height*t
            root=spline(core,.011+.603*head)
            h=.029+head
            angle=a+2.71*t+.358*sin(t*10+i*2.11)
            r=(.209+.096*sin(t*6+.59*i)+.063*sin(t*13+i))*(.145+1.101*sin(pi*t**1.43)**.93)
            return add(radial(angle,h,r),(root[0]+.123*t*t,0.,.7*root[2]))
        f.bind(6,[.01,.065,.151,.3,.733+.23*cos(i)])
        path=[gale(t/14) for t in range(15)]
        f.tube(path,[.003,.096,.101,.082,.093,.021,.034,.001],
               lambda t,u:ramp(t+.18*sin(7*t+2*tau*u),solar,amber,ruby),
               FLARE if i in (2,4,6) else FLAME if i%2==0 else red,
               [.003,.089,.061,.068,.046,.012,.027,.001],radial(a),10,24,
               twist=1.66+.74*sin(a),lobes=3)
        hot=lambda t,u:ramp(.9*t+.18*cos(tau*u),0xFFFFCA,solar,amber)
        f.tube(path,[.008,.137,.201,.179,.206,.071,.116,.001],
               hot,FLARE,[.002,.091,.133,.126,.078,.05,.028,.001],radial(a),
               12,27,twist=1.57+.76*sin(a),lobes=6)
        if i%2==0:
            wick=[mix(p,gale(clamp(t/14+.031)),.55) for t,p in enumerate(path)]
            f.stroke(wick,[.006,.081,.077,.037,.062,.042,.008,.001],
                     hue(solar,amber),EYE,21)
    for d in SIDES:
        fireline=[(-.03,.028,.014*d),(.081,.134,.122*d),(-.134,.385,.248*d),
                  (-.019,.616,.191*d),(.077,.794,.137*d),(.058,.872,.134*d)]
        f.bind(6,[.02,.108,.241,.371,.518])
        f.tube(fireline,[.002,.095,.109,.056,.038,.003],hue(CREAM,amber),EYE,
               [.001,.074,.068,.038,.017,.001],X,12,23,lobes=3)
        f.tube(fireline,[.002,.103,.145,.094,.063,.003],hue(solar,ruby),FLARE,
               [.001,.091,.079,.053,.036,.003],X,12,21,lobes=6)
    f.bind()

# Angular contour, clockwise from the upper point. A torn edge may flex, but
# every adjoining sector must use the exact same displaced material boundary.
_BROW = [(0.,.602),(.097,.519),(.197,.482),(.318,.472),(.442,.484),
         (.433,.381),(.467,.257),(.461,.144),(.441,.047),(.429,-.058),
         (.407,-.171),(.367,-.262),(.306,-.337),(.239,-.419),
         (.165,-.477),(.069,-.541),(0.,-.62)]
_TEAR = (.012,-.106,.04,-.034,.079,-.054,.017,-.078,.027,-.044,.018)


def buckler(f, broken):
    # Eight forged leaves around a crystal. The entire embossing, including
    # the glass, shares the displacement of its own piece on a guard break.
    brass=(0x581D0C,0xA04B1A,0xD99543,0xFFE391)
    teal=(0x020923,0x0A1D38,0x15516E,0x4DE4FF)
    def sector(i,r,s,z=0.):
        drift=spline(_TEAR,r)
        a=(i+s+drift*((1.-s)*sin(i*2.35619)+s*sin((i+1)*2.35619)))%8
        d=1. if a<=4 else -1.
        x,y=spline(_BROW,.25*min(a,8.-a))
        return (x*d*r,y*r+.013*(1.-r),z+.073-.166*r*r)
    for i in range(8):
        if broken:
            mid=sector(i,.52,.5)
            offset=mul(unit((mid[0],mid[1],0.)),.094+.033*sin(i*2.96))
            axis=unit((sin(3.17*i+.42),cos(2.61*i),.46))
            angle=.161+.413*sin(i*1.77)
            f.transform(add(offset,(0.,0.,.164*cos(i*2.28))),axis,angle)
            f.bind(13,.123+.18*(.5+.5*sin(i*2.188)))
        pt=lambda r,s,z=0.:sector(i,r,s,z)
        # Concave back, convex front, perimeter thickness and the raw tear.
        front=lambda r,s:pt(.072+.928*r,s,.007*sin(pi*s))
        f.grid(10,8,lambda r,s:ramp(.76-.44*r+.083*cos(4*pi*s+1.),*teal),
               METAL,front,False)
        f.grid(7,8,lambda r,s:ramp(.24+.43*r+.14*cos(4*pi*s),*brass),
               BRASS,lambda r,s:pt(.06+.94*r,s,-.059),False)
        f.grid(3,8,hue(COPPER,GOLD),BRASS,lambda t,s:pt(1.,s,-.059+.059*t),False)
        if broken:
            for bound in (0.,1.):
                f.grid(10,2,hue(GOLD,LEMON),BRASS,
                       lambda r,s:pt(.061+.939*r,bound,-.057+.061*s),False)
                f.stroke([pt(.073+.927*r/10,bound,.006) for r in range(11)],
                         [.003,.011,.005,.008,.002],hue(CREAM,GOLD),EYE,10)
        def emboss(r,s):
            z=spline((.004,.039,.048,.023,.03,.011),r)
            return pt(.755+.246*r,s,z)
        f.grid(5,8,lambda t,s:ramp(.45+.39*sin(6.51*t)+.166*cos(tau*s),*brass),
               BRASS,emboss,False)
        for r,z,w,col,style in ((.806,.039,.009,LEMON,EDGE),(.948,.031,.008,CREAM,BRASS),
                                (.766,-.061,.013,GOLD,BRASS)):
            f.stroke(lambda t:pt(r,t,z),w,col,style,10)
        # Stamped chevrons travel from the boss through the raised frame.
        cusp=[pt(.218,.027,.018),pt(.448,.063,.026),pt(.668,.246,.047),
              pt(.739,.438,.021),pt(.636,.733,.025),pt(.47,.939,.044),
              pt(.353,.816,.053),pt(.425,.539,.023),pt(.483,.613,.019)]
        f.tube(cusp,[.003,.028,.033,.015,.021,.03,.019,.011,.001],
               hue(COPPER,LEMON),BRASS,n=6,m=15,power=1.47)
        f.stroke([add(p,(0.,0.,.013)) for p in cusp],
                 [.003,.008,.011,.002,.007,.005,.001],hue(GOLD,CREAM),EDGE,12)
        f.gem(pt(.876,.52,.047),(.021,.023,.021),hue(COPPER,CREAM),BRASS,8,5,1.26,True)
        f.stroke([pt(.132,.15,-.06),pt(.388,.497,-.07),pt(.621,.53,-.09),
                  pt(.78,.042,-.052)], [.009,.026,.015,.003],hue(SLATE,GOLD),BRASS,10)
        # Faceted, double-ended central jewel. Its real fan cuts share the
        # fracture, avoiding the common intact gem floating over a broken guard.
        def jewel(r,s,side):
            a=(i+s)*pi*.25
            h=.207 if side>0 else -.1
            h+=spline([.0,-.008,-.015,-.044,-.083,-.163],r)*side
            return (.119*r*sin(a),.188*r*cos(a)+.014,h)
        for side in SIDES:
            f.grid(5,3,hue(FROST,LAPIS),GLASS,lambda r,s:jewel(r,s,side),False,True)
        for ratio,z,w,style in ((1.,.091,.026,BRASS),(.832,.145,.007,EDGE)):
            def bezel(t):
                p=jewel(ratio,t,1.)
                return (p[0],p[1],z)
            f.tube(bezel,w,hue(COPPER,LEMON),style,n=6,m=5,power=1.18)
        if broken:
            f.pop()
    f.bind()
    if not broken:
        # A vertical blue core and the two clamps on the reverse.
        f.gem((0.,.014,.205),(.045,.113,.038),hue(LAPIS,BLUE),TRACE,10,6,1.54,True)
        for d in SIDES:
            f.transform(scale=(d,1.,1.))
            f.tube([(.113,-.181,-.012),(.143,-.126,-.134),(.149,.106,-.143),
                    (.137,.185,.001)], [.014,.029,.027,.019],hue(COPPER,GOLD),
                   BRASS,axis=X,m=13,n=8,power=.77)
            f.pop()


def guard(f):
    buckler(f,False)


def parry(f):
    # Tangential, curved interference lens around two crossing cutting planes.
    for d in SIDES:
        f.transform(axis=X,angle=.183*d,scale=(d,d,1.))
        for i in range(3):
            def lens(t,s):
                a=-.103+.291*i+(2.562-.417*i)*s+.081*t
                radius=(.11+.179*i+(.028+.129*sin(pi*s)**.68)*t)*(1.+.074*sin(4*a))
                p=(radius*1.355*cos(a),radius*.57*sin(a),.075-.28*radius*radius)
                return rotate(p,Z,-.38)
            f.grid(5,24,hue(LAPIS if i!=1 else 0x92620B,BLUE if i!=1 else LEMON),
                   GLASS if i==1 else VEIL,lens,wrap=False)
            f.tube(lambda t:lens(1.,t),[.001,.016,.008,.001],hue(BLUE,FROST),
                   EDGE,axis=Z,m=24,n=4)
        f.pop()
    for j,(a,r,w,z) in enumerate(((.22,.969,.052,.163),(.518,.459,.07,.27),
                                    (1.33,.639,.047,-.041),(2.018,.526,.058,-.171),
                                    (2.67,.784,.031,.104),(3.338,.959,.048,-.217),
                                    (3.899,.563,.083,.147),(4.544,.378,.053,.214),
                                    (4.92,.627,.057,-.131),(5.831,.811,.06,.201))):
        f.transform(axis=Z,angle=a)
        path=[(.004,.012,.021),(.162,.018,.038),(.57*r,-.006,z*.44+.082),(r,.003,z+.041)]
        tone=(LAPIS,BLUE,FROST) if j%2 else (COPPER,GOLD,CREAM)
        f.bind(4,[0.,.083,.2])
        f.tube(path,[.004,w*.6,w,w*.36,.001],
               lambda t,s:ramp(.88-.72*t+.28*cos(2*tau*s),*tone),
               TRACE if j%2 else BRASS,[.007,w*.57,w*.36,.001],axis=Y,m=13,n=6,
               power=1.73,flat=True)
        for d in SIDES:
            f.stroke([(p[0],p[1]+d*k*w,p[2]+.011) for k,p in
                      zip((0.,.49,.91,.011),path)],
                     [.009,.014,.006,.001],hue(CREAM,tone[1]),EDGE,10)
        if j%3!=1:
            for d in SIDES:
                trace=[(.036,.013,.01),(.16,.037*d,.132),
                       (r*.49,.073*d,.151+z*.531),(r*.83,.091*d,.083+z)]
                f.tube(trace,[.003,.016,.021,.001],hue(tone[1],tone[2]),
                       EYE,[.002,.011,.007,.001],axis=Z,m=10,n=5,power=1.46)
        f.pop()
    f.bind()
    for d in SIDES:
        f.transform(axis=Z,angle=.221,scale=(d,d,1.))
        path=[(-.01,.0,.072),(.171,.008,.116),(.619,.013,.056),(.96,.008,.021)]
        f.tube(path,[.023,.081,.017,.003],hue(CREAM,BLUE),LACE,
               [.012,.044,.013,.002],axis=Y,n=8,m=14)
        f.stroke(path,[.016,.012,.007,.001],CREAM,EYE,11)
        f.pop()
    f.gem((0.,0.,.117),(.153,.132,.148),hue(BLUE,CREAM),GLASS,12,9,1.21,True)
    f.gem((0.,0.,.193),(.093,.088,.088),hue(LEMON,CREAM),EYE,14,10)


def rupture(f):
    buckler(f,True)

def tether(f):
    # Eight closed interlocking shackles on a 0.25 m pitch. Opposite end links
    # interlock again at +2 m. No loose end cap or half-link at the tile edge.
    ash, iron, glint, amethyst = 0x0D0419,0x373652,0xAABCCF,0xBB42F4
    for i in range(8):
        f.transform((0.,0.,.25*(i-3.5)),Z,.318+(i%2)*.5*pi)
        def contour(t,s):
            a=t*tau
            x=.081*cos(a)
            z=.157*sin(a)
            center=(x,0.,z)
            principal=unit((.157*cos(a),0.,.081*sin(a)))
            w=.028+.003*cos(4*a)+.004*cos(8*a)
            b=tau*s+.416
            return add(center,add(mul(principal,w*cos(b)),(0.,w*sin(b),0.)))
        f.grid(24,10,lambda t,s:ramp(.351+.161*sin(7*tau*t)+.272*cos(3*tau*s),
                                    ash,iron,glint),METAL,contour)
        for d in SIDES:
            f.stroke(lambda t:contour(t,.25*d-.065),.0045,
                     0x8931D9 if i%2 else GOLD,EDGE,24)
            f.gem((.081*d,0.,.004),(.043,.043,.047),
                  hue(ash,GOLD if i%2 else glint),BRASS,8,5,.72,True)
            if i%2==0:
                barb=[(.079*d,0.,-.024),(.127*d,.014*d,-.086),
                      (.184*d,.029*d,-.091),(.217*d,.027*d,-.028),
                      (.168*d,.041*d,.053),(.159*d,.057*d,.106)]
                f.tube(barb,[.012,.034,.043,.03,.021,.001],
                       hue(iron,glint),METAL,[.023,.037,.027,.018,.012,.001],
                       Y,8,15,power=1.51)
                f.stroke([(x,y+.022*d,z) for x,y,z in barb],
                         [.002,.009,.006,.001],hue(amethyst,0xF8A4FF),EDGE,13)
                f.gem(barb[2],(.029,.043,.03),hue(0x40045F,amethyst),TRACE,7,5,1.39)
        f.pop()


def cure(f):
    # The whorls orbit an empty torso. Every leaflet, midrib and tiny lenticel
    # grows from the stem in one coordinate frame for a gapless unfurl.
    milk,bluegreen,pearl = 0xDDEFA4,0x27E6AF,0x92F9DA
    for i in (0,1):
        phase=pi*i+1.134
        def stem(t):
            a=phase+5.317*t+.327*sin(8*t)
            radius=.388+.067*sin(4*t+1.77*i)+.041*cos(t*10)
            return radial(a,.012+1.494*t,radius)
        f.bind(9, [0.,.114,.256,.32,.377])
        f.tube(stem,[.007,.027,.019,.025,.016,.005],hue(MOSS,bluegreen),
               JADE,n=9,m=35,lobes=3)
        f.stroke(stem,[.002,.013,.009,.007,.001],hue(LIME,pearl),EDGE,35)
        f.tube(stem,[.002,.079,.058,.063,.047,.001],hue(JADEITE,bluegreen),
               VEIL,[.003,.047,.039,.051,.036,.001],Y,8,32,lobes=4)
        for j in range(11):
            s=.07+j*.092
            p=stem(s)
            d=1. if (j+i)%2 else -1.
            a=phase+5.317*s+.327*sin(8*s)
            h=.231+.077*cos(j*2.32+i)
            r=.263+.046*sin(3.764*j)
            axis=radial(a+.429*d)
            g=[p,add(p,radial(a+d*.837,.113,r*.36)),
               add(p,radial(a+d*.946,h*.956,r*.702)),
               add(p,radial(a+d*1.267,h,r))]
            weight=spline([0.,.114,.256,.32,.377],s)
            f.bind(9,[weight,weight+.043,weight+.147])
            w=.098+.022*cos(3.54*j)
            blade=folded(g,[.004,.52*w,w,.665*w,.001],axis,[.0,d*.71,d*.96],
                         lambda t,u:-.26*u*u+.079*sin(17*t)*u)
            def pigment(t,u):
                return ramp(.736*t+.211*abs(u*2-1.),MOSS,JADEITE,bluegreen,milk)
            f.grid(12,6,pigment,JADE,lambda t,u:blade(t,2*u-1),False)
            inlay(f,blade,0.,[.002,.009,.006,.001],hue(milk,pearl),steps=10)
            for side in SIDES:
                inlay(f,blade,[0.,.47*side,.911*side],[.003,.005,.001],bluegreen,
                      begin=.307,end=.755,steps=5)
            if j%3==1:
                f.bind(9,weight+.086)
                f.gem(blade(.521,-.41),(.023,.029,.022),hue(JADEITE,milk),WATER,8,5)
        f.bind(9,.38)
        f.gem(stem(1.),(.049,.084,.049),hue(LIME,pearl),JADE,10,7)
    f.bind()


def stun(f):
    # A small closed eye between two descending tails, surrounded by gold
    # swifts chasing one another on a tilted orbit above the victim.
    plum,iris,rose = 0x36105E,0xBE41F1,0xF7B7FF
    f.gem(ORIGIN,(.111,.172,.087),hue(plum,iris),TRACE,12,8,1.61,True)
    f.gem(ORIGIN,(.128,.19,.096),hue(iris,rose),GLASS,12,7,1.62,True)
    for d in SIDES:
        f.transform(axis=Y,angle=pi if d<0 else 0.)
        for side in SIDES:
            f.transform(scale=(side,1.,1.))
            crown=[(.001,.226,.008),(.045,.138,.049),(.157,.053,.023),
                   (.188,-.021,.023),(.122,-.081,.041),(.11,-.03,.05),
                   (.217,.012,.004),(.272,.109,-.015),(.228,.178,-.016)]
            f.tube(crown,[.002,.019,.031,.021,.014,.01,.022,.014,.001],
                   hue(GOLD,LEMON),BRASS,[.001,.016,.024,.01,.018,.011,.001],
                   Z,7,18,power=1.2)
            f.stroke(crown,[.003,.011,.007,.004,.001],LEMON,EDGE,16)
            shut=[(0.,-.012,.1),(.057,-.003,.084),(.112,.021,.066),(.153,.069,.041)]
            f.tube(shut,[.024,.022,.013,.001],hue(CREAM,GOLD),EYE,
                   [.012,.01,.005,.001],Y,6,10)
            f.pop()
        f.pop()
    f.bind(10,.729)
    for i in range(3):
        a=i*tau/3
        def tail(t):
            b=a+1.903*t
            return radial(b,-.118+.115*sin(b+.76)+.06*sin(b*2),.406+.042*cos(4*b+.597))
        f.tube(tail,[.002,.009,.016,.028,.019],hue(GOLD,CREAM),
               EDGE,[.001,.012,.008,.011,.017],Y,7,19)
        f.tube(tail,[.002,.023,.047,.031,.002],hue(iris,GOLD),VEIL,
               [.001,.025,.032,.017,.002],Y,7,17)
        f.transform(tail(1.),Y,-a-1.903)
        for j in range(4):
            f.transform(axis=Z,angle=j*pi*.5+.313)
            f.tube([ORIGIN,(.024,.012,0.),(.074+.025*(j%2),.003,0.)],
                   [.033,.023,.001],hue(CREAM,GOLD),BRASS,[.022,.015,.001],
                   Y,6,7,power=1.57)
            f.pop()
        f.gem(ORIGIN,.037,hue(CREAM,GOLD),EYE,9,5)
        f.pop()
    f.bind()

def execution(f):
    # Obsidian cut. Twin ridges are keyed into the black centre. The scaled
    # dragon climbs from the tail of the cut around the back to the +Z crest.
    soot, smoke, rust = 0x030206,0x211428,0x813309
    path=[(.083,-1.247,.026),(.008,-.883,-.012),(-.114,-.264,.033),
          (-.097,.227,-.029),(.009,.761,.003),(.023,1.243,-.001)]
    def width(t):
        return spline([.004,.081,.163,.106,.047,.001],t)
    def edge(t,s):
        p=spline(path,t)
        w=width(t)
        a=tau*s
        return add(p,(w*cos(a),0.,.53*w*sin(a)))
    def black(t,s):
        return ramp(.112+.135*sin(24*t+2*tau*s)+.667*abs(cos(tau*s))**9,
                    soot,smoke,rust,GOLD)
    f.grid(31,16,black,SOFT,edge)
    for d in SIDES:
        side=.0 if d>0 else .5
        f.tube(lambda t:edge(t,side),[.001,.012,.024,.006,.002],
               hue(LEMON,CREAM),EDGE,n=6,m=26)
        f.stroke(lambda t:edge(t,side+.237),[.001,.01,.023,.009,.001],GOLD,EYE,26)
        f.tube([(.046*d,-1.154,.029*d),(.107*d,-.753,.111*d),(.186*d,-.089,.099*d),
                (.113*d,.491,.083*d),(.042*d,1.177,.033*d)],
               [.001,.022,.043,.007,.001],hue(GOLD,CREAM),LACE,
               [.001,.014,.035,.012,.001],axis=X,n=6,m=20)
    # Needle-like spines follow the helix. The viewer can see through the
    # spaces between the dragon and the black cut instead of through a decal.
    def back(t):
        a=-.879+8.81*t
        r=(.24+.127*sin(8.719*t))*(.138+.808*sin(t*pi)**.68)
        return add(radial(a,-1.041+1.613*t,r),(-.064+.104*t,0.,.052*t))
    radius=[.002,.036,.066,.103,.071,.11,.098]
    f.tube(back,radius,lambda t,s:ramp(.32+.36*sin(3*tau*s+6*t)+.191*t,
                                      soot,0x3E1C0D,rust,GOLD),
           SCALE,axis=Y,n=14,m=45,lobes=3)
    for i in range(15):
        t=.149+i*.054
        a=-.879+8.81*t
        w=spline(radius,t)
        p=back(t)
        fin=[p,add(p,radial(a,.016,w*1.21)),add(p,radial(a+.206,.086,w*1.72)),
             add(p,radial(a+.417,.126,w*1.825))]
        f.tube(fin,[.019,.044,.025,.001],hue(COPPER,LEMON),BRASS,
               [.012,.022,.014,.001],axis=Y,n=6,m=8,power=1.4)
    def filigree(t):
        a=-.879+8.81*t
        return add(back(t),radial(a,.013,.961*spline(radius,t)))
    f.stroke(filigree,[.001,.007,.011,.009,.001],LEMON,EDGE,44)
    # Two forelimbs close over the spine, gripping gold into obsidian.
    for d in SIDES:
        t=.46+.115*d
        p=back(t)
        wrist=(d*.263,p[1]-.084,.153)
        paw=(d*.156-.079,p[1]-.183,.112)
        f.tube([p,add(p,(d*.174,-.047,.076)),wrist,paw],
               [.024,.062,.042,.058],hue(rust,COPPER),SCALE,axis=Y,n=9,m=15)
        f.gem(paw,(.051,.073,.043),hue(smoke,rust),SCALE,10,7)
        f.band(wrist,sub(paw,wrist),.041,.009,hue(GOLD,LEMON),BRASS,n=12,k=5)
        for j in range(3):
            root=add(paw,(0.,(j-1)*.052,.018))
            nail=[root,add(root,(-d*.047,-.017,.046)),add(root,(-d*.098,-.032,.049)),
                  add(root,(-d*(.169-.027*abs(j-1)),-.075,-.031))]
            f.tube(nail,[.021,.022,.013,.001],hue(GOLD,CREAM),BRASS,
                   n=7,m=9,axis=Y,power=1.26)
    f.transform(back(1.),Y,.482)
    # Heavy muzzle, hooked lower jaw, bifurcated antlers, whiskers and fangs.
    f.gem((0.,.022,.026),(.148,.143,.176),hue(soot,rust),SCALE,15,9,.86)
    f.tube([(0.,.017,.036),(0.,.046,.139),(0.,.031,.211),(0.,.044,.326)],
           [.134,.113,.068,.105],hue(soot,COPPER),SOFT,
           [.104,.091,.047,.061],axis=X,n=12,m=11,power=.73)
    f.gem((0.,.045,.314),(.103,.064,.061),hue(soot,GOLD),BRASS,12,7,.83)
    f.tube([(0.,-.038,.013),(0.,-.103,.111),(0.,-.139,.231),(0.,-.134,.339)],
           [.093,.081,.063,.004],hue(soot,rust),BRASS,
           [.053,.034,.029,.001],axis=X,n=10,m=10)
    f.gem((0.,-.063,.134),(.066,.052,.039),hue(GOLD,LEMON),EYE,10,6,1.35)
    for d in SIDES:
        f.transform(scale=(d,1.,1.))
        horn=[(.063,.091,-.035),(.106,.138,-.139),(.166,.259,-.191),
              (.197,.36,-.151),(.26,.459,-.25)]
        f.tube(horn,[.044,.061,.041,.023,.001],hue(COPPER,LEMON),BRASS,
               axis=X,n=9,m=12,lobes=3)
        f.tube([horn[2],(.266,.296,-.202),(.321,.426,-.246)],
               [.026,.024,.001],hue(COPPER,LEMON),BRASS,n=7,m=8)
        f.tube([(.043,.063,.184),(.107,.088,.136),(.175,.132,.012),
                (.213,.212,.013)], [.007,.043,.026,.001],hue(GOLD,LEMON),BRASS,
               [.004,.026,.024,.001],axis=Y,n=8,m=10)
        f.gem((.113,.049,.141),(.027,.025,.054),hue(GOLD,CREAM),EYE,9,6,1.28)
        f.gem((.055,.061,.36),(.022,.016,.012),soot,SOFT,8,5)
        f.tube([(.069,.01,.298),(.076,-.037,.288),(.061,-.079,.253)],
               [.02,.013,.001],hue(GOLD,CREAM),EDGE,n=7,m=7)
        whisker=[(.083,.024,.312),(.184,.018,.329),(.296,.036,.292),
                 (.354,.132,.159),(.341,.139,.046),(.259,.041,.052),
                 (.314,.006,.113),(.346,.076,.061)]
        f.tube(whisker,[.021,.018,.013,.008,.001],hue(COPPER,GOLD),BRASS,n=7,m=19)
        f.stroke(whisker,[.011,.006,.005,.003,.001],LEMON,EDGE,21)
        for j in range(3):
            f.tube([(.104,-.012-.02*j,.097),(.159,-.031*j,.063-.018*j),
                    (.229+.027*j,.054-.044*j,-.049-.04*j),
                    (.344-.013*j,.117-.071*j,-.171-.047*j)],
                   [.029,.052,.037,.001],hue(COPPER,GOLD),BRASS,
                   [.028,.021,.016,.001],axis=Y,n=7,m=9,power=1.43)
        f.pop()
    f.pop()


def strike(f):
    # A small set of substantial, asymmetrically chipped steel shards. Their
    # flight vector is biased toward +Z, away from the point of contact.
    chips=((.352,.031,.267,.043),(.263,.164,.301,.027),
           (-.08,.409,.211,.046),(-.173,.163,.146,.028),
           (-.382,-.143,.248,.038),(.093,-.249,.277,.028),
           (.218,-.114,.127,.017))
    for i,(x,y,z,w) in enumerate(chips):
        f.bind(4,[0.,.022,.046,.081])
        tangent=unit((-y,x,0.))
        axis=(x,y,z)
        side=unit(cross(axis,tangent))
        def chip(t,s):
            start=.124+.241*(i%3)/2.
            p=mul(axis,start+(1.-start)*t)
            a=s*tau+.44*sin(i)
            taper=spline([.083,.536,1.374-.21*(i%3),.601,.547,.146,.069],t)
            u=(taper*cos(a)+.237*sin(8*t+i))*w
            v=(.487*taper*sin(a)+.093*cos(13*t-i))*w
            p=add(p,mul(axis,(.173*sin(3*a+.555*i)+.063*cos(8*t))*sin(pi*t)))
            return add(p,add(mul(tangent,u),mul(side,v)))
        def bronze(t,s):
            return ramp(.678-.471*t+.294*cos(tau*2*s+.811*i),COPPER,GOLD,LEMON,CREAM)
        f.grid(12,9,bronze,BRASS,chip,flat=True)
        for s in (.0,4./9.,7./9.):
            f.stroke(lambda t:chip(t,s),[.002,.006,.007,.003,.001],
                     hue(CREAM,LEMON if i%2 else GOLD),EDGE,12)
        spark=[ORIGIN,mul(axis,.147),add(mul(axis,.326),mul(tangent,-w*.27)),
               add(mul(axis,.651),mul(tangent,w*.326))]
        f.tube(spark,[.002,.414*w,.19*w,.001],hue(CREAM,GOLD),EYE,
               [.001,.227*w,.179*w,.001],axis=tangent,m=11,n=7)
        f.tube(spark,[.003,w*1.261,w*.701,.001],hue(LEMON,GOLD),VEIL,
               [.002,w*.921,w*.761,.001],axis=tangent,m=12,n=7)
    f.bind()
    f.gem((0.,0.,.021),(.057,.046,.05),hue(LEMON,CREAM),EYE,12,8,1.45,True)

def mantle_fire(f):
    """A broken bed of embers at the ankles, overlaid by rolling tongues.
    The front opens at eye level. Heights are fractions of the current host.
    """
    amber, honey, core = 0xDB2904, 0xFF930A, 0xFFF4A2
    for i in range(20):
        # Lower fires rise in sequence along different paths. The second row
        # starts on the ribs and coils over the two shoulders.
        high = i >= 12
        angle = i * 2.3999632 + .16
        side = 1 if i%2 else -1
        if high:
            angle = pi*.5 + side*(.94 + ((i-12)//2)*.47)
        y = .31+.063*sin(i*3.68) if high else .014+.013*cos(i*2.4)
        height = (.46+.14*sin(14.72*i)+.19*(i%3==0) if high
                  else .274+.26*(.5+.5*cos(3.71*i))+.077*(i%5==0))
        width = (.091 if high else .139)*(.91+.28*cos(2.05*i))
        radius = .341+.047*cos(i*2.41) if high else .307+.054*sin(5.4*i)
        def plait(t,u):
            q = u*tau-.48
            twist = angle+side*(t*.39+.166*sin(t*7.64+i*.43))+.109*sin(t*13+1.13*i)*t
            ridge = width*(.045+max(.0,sin(pi*t**.78))**.74)*(1.+.139*cos(3*q+5*t))
            r = radius+.067*t+.053*sin(t*9.46+angle)+ridge*.78*sin(q)
            h = y+height*(t+.044*sin(t*pi)*sin(q+t))
            return radial(twist+ridge*cos(q)*2.77,h,r)
        f.bind(31,[.0,.13,.38,.61,.98])
        def color(t,u):
            g = t+.093*sin(5*t+3*tau*u)+.091*sin(i+t*2)
            return ramp(g,core,honey,amber,0xAA0613)
        f.grid(21,11,color,FLARE,plait)
        if i%3!=1:
            def flame(t,u):
                t*=.81
                return mix(plait(t,u),plait(t,u+.5),.215)
            f.grid(14,8,color,21,flame)
    f.bind()


def vapor(f):
    """Interleaved, perforated films bound to the sides of a poisoned body."""
    for i in range(5):
        q = i*2.3999632
        def fold(t,u):
            a=tau*u
            turn=q+3.67*t+.21*sin(12*t+q)+.12*cos(a)
            r=.362+.097*sin(t*4.51+q)+.106*t+.046*sin(a+t*3.2)
            h=.049+t*(.81+.095*cos(2.4*i))+.046*sin(pi*t)*cos(a+2.3*t)
            return radial(turn,h,r)
        f.bind(31,[.08,.28,.8,.54,.69])
        f.grid(26,10,lambda t,u:ramp(t+.13*sin(6*u+2*t),0x151832,0x318E2C,0xACFF39,0x7B36BA),VEIL,fold)
    f.bind()


KITS = {19: {j: _indexed(fn) for j, fn in enumerate((
    frozen, rime, toxin, fire, guard, parry,
    rupture, tether, cure, stun, execution, strike, mantle_fire, vapor,
))}}
