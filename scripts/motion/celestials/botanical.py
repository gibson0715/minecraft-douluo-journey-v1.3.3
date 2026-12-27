"""Three animated botanical spirits. +Y is up and +Z is the launch axis.

The seam, folded blades and inlaid nerves use one moving coordinate frame.
Part 0 is the silhouette, 1 the companion veil, 2 the long weapon, 3 its
individual leaf or petal and 4 a larger skill-specific construction.
"""
from functools import wraps
from struct import iter_unpack

from forge import (BRASS, EDGE, EYE, JADE, PETAL, WATER, SIDES, X, Y, Z,
                   add, sub, mul, dot, unit, cross, mix, radial, rotate,
                   spline, clamp, blend, hue, pi, tau, cos, sin)

LACE, VEIL = 31, 30
FIBRE, TRACE, PEACH, ENAMEL = 22, 23, 26, 27
GOLD, IVORY, LEMON = 0xF6A932, 0xFFF4C4, 0xFFDA57
INDIGO, COBALT, AZURE, CYAN = 0x030521, 0x05268F, 0x0A64FF, 0x22AEFA
HEART, BLUSH, PEARL = 0xAA1649, 0xFF7795, 0xFFEDE9
FOREST, JADETTE, LIME = 0x03192B, 0x006552, 0x2DC289


def ramp(t, *colors):
    v = clamp(t) * (len(colors) - 1)
    i = min(int(v), len(colors) - 2)
    return blend(colors[i], colors[i + 1], v - i)


def arc(r, y, a):
    return radial(a, y, r)


def folded(points, width, axis, twist, curl):
    """A blade with independent sweep, taper, axial twist and camber."""
    def direction(t):
        return unit(sub(spline(points, clamp(t+.001)), spline(points, clamp(t-.001))))
    # A fixed cross product flips near the return of an inrolled petal.
    # Transport the short axis over the bend before adding deliberate twist.
    frame = []
    for j in range(49):
        tangent = direction(j/48)
        if abs(dot(tangent, unit(axis)))>.998:
            axis = Y if abs(tangent[1]) < .87 else X
        axis = unit(cross(cross(tangent, axis), tangent))
        frame.append(axis)
    def surface(t, s):
        p = spline(points, t)
        tangent = direction(t)
        a = rotate(unit(spline(frame, t)), tangent, spline(twist, t))
        b = cross(tangent, a)
        w = spline(width, t)
        return add(p, mul(add(mul(a, s), mul(b, curl(t, s))), w))
    return surface


def inlay(f, surface, s, width, color, *, begin=0., end=1., steps=16, mat=EDGE):
    # The local weight must be cropped as well or a capillary will slide off
    # its moving leaf during deployment.
    bind = f.rig, f.weight
    at = lambda t: begin + t * (end - begin)
    f.bind(bind[0], lambda t: spline(bind[1], at(t)))
    curve = lambda t: surface(at(t), spline(s, t))
    f.stroke(curve, width, color, mat, steps)
    f.bind(*bind)


def silk(f, path, width, tint, n, twist, material=VEIL):
    def shape(t):
        return width * (.02 + sin(pi * t)**.73) * (1. - .34*t)
    f.tube(path, shape, tint, material, lambda t: .17*shape(t),
           axis=Y, n=6, m=n, twist=twist)


# Blue Silver Emperor. Chapter 134 of Douluo Dalu describes a tuft of clear
# sapphire grass with a single unbroken gold line from the root to each tip.
# Each of these long blades bends under its own weight, with no central flower.
def sapphire(f, guide, width, axis, twist, *, rows=18, cols=8, detail=1, gleam=1.):
    def fold(t, s):
        # A keel in the centre, fluted shoulders and a thin, rolled glass edge.
        return (.388*s*s - .362*abs(s) + .079*sin(12.*s+.7*t)*s*s
                + .072*s*sin(12.*t) + .06*abs(s)**8)
    spin = [0., twist*.38, twist] if isinstance(twist, (int, float)) else twist
    blade = folded(guide, width, axis, spin, fold)
    def dye(t, s):
        r = abs(2*s - 1)
        light = .124 + .381*t + .094*sin(3.7*t) + .236*r + .114*cos(15*r-2.817*t)
        stain = ramp(light*gleam, INDIGO, 0x031064, 0x043ABF, 0x068BF3, 0x73EAFF)
        return blend(stain, 0xBAFCFF, .47*r**9)
    f.grid(rows, cols, dye, ENAMEL, lambda t, s: blade(t, 2*s-1), wrap=False)
    # The gilded rib is the only warm marking on the blade. The paired
    # longitudinal veins are cold, like light caught inside polished sapphire.
    inlay(f, blade, 0., [.011, .019, .017, .009, .001],
          hue(0xD47412, 0xF9CB44), steps=rows)
    if detail:
        for d in SIDES:
            inlay(f, blade, [.13*d, .706*d, .779*d, .711*d, .12*d],
                  [.003, .006, .004, .001], hue(0x0C48A6, 0x89D8F5),
                  begin=.078, end=.969, steps=rows)
            if detail > 1:
                inlay(f, blade, d*.982, [.002, .007, .004, .001],
                      hue(0x0945C7, 0x65D7FF), steps=rows)
    if detail > 1:
        # A narrow bevel can be seen along the main rib from the reverse side.
        inlay(f, blade, .023, [.004, .01, .007, .001],
              hue(0xF88D16, 0xFFF0A1), begin=.041, end=.96, steps=rows)
    return blade


# The first six blades reach for the sky. The outer leaves turn over or
# trail off sideways. Longitudinal twist and spacing are chosen individually
# so a side view does not collapse the entire tuft into one silhouette.
_GRASS = (
    (.181, .284, 1.811, [
        (-.12,-1.11,.03), (-.211,-.56,.087), (-.314,.073,.129),
        (-.175,.64,.17), (.181,1.041,.115), (.478,1.306,-.017),
        (.668,1.518,-.133), (.669,1.63,-.234), (.566,1.807,-.384)]),
    (.163, 1.608, -1.211, [
        (.111,-1.046,-.092), (.016,-.49,-.31), (-.159,.168,-.336),
        (-.357,.681,-.187), (-.62,1.159,.312), (-.954,1.39,.546),
        (-1.021,1.531,.49), (-.987,1.621,.095)]),
    (.158, -.76, -1.693, [
        (.181,-1.096,.032), (.279,-.677,.072), (.341,.015,.077),
        (.581,.718,-.147), (.933,1.046,-.462), (1.34,1.154,-.83),
        (1.597,1.003,-.959), (1.612,.697,-.817), (1.491,.416,-.69)]),
    (.156, 1.143, 1.047, [
        (-.189,-1.025,-.118), (-.079,-.564,-.17), (.036,.138,-.366),
        (.194,.741,-.743), (.198,1.204,-1.011), (-.006,1.346,-1.281),
        (-.143,1.339,-1.464), (-.358,1.469,-1.66)]),
    (.175, .024, -1.743, [
        (.1,-1.017,.151), (.069,-.565,.374), (-.129,.01,.464),
        (-.61,.579,.381), (-1.072,.828,.278), (-1.569,.754,.236),
        (-1.78,.382,.131), (-1.645,.012,-.098), (-1.427,-.25,-.411)]),
    (.14, 1.671, 1.991, [
        (-.061,-1.079,.167), (-.166,-.418,.26), (.079,.132,.526),
        (.214,.489,.91), (.382,.814,1.168), (.434,1.219,1.345),
        (.368,1.391,1.45), (.187,1.468,1.576), (-.09,1.479,1.625)]),
    (.147, 2.29, 1.612, [
        (.052,-1.067,-.164), (.289,-.478,-.304), (.491,.029,-.247),
        (1.073,.472,-.002), (1.512,.477,.319), (1.831,.173,.56),
        (1.804,-.247,.668), (1.558,-.673,.651), (1.39,-.793,.721)]),
    (.133, -.48, -.77, [
        (-.144,-1.05,-.094), (-.245,-.516,-.068), (-.492,-.117,-.391),
        (-.873,.208,-.878), (-1.188,.37,-1.043), (-1.505,.124,-1.002),
        (-1.684,-.339,-.861), (-1.801,-.489,-.681)]),
    (.152, .718, 1.959, [
        (-.083,-1.072,.055), (-.266,-.706,.282), (-.661,-.293,.69),
        (-1.086,-.118,.911), (-1.377,-.259,1.046),
        (-1.487,-.667,1.167), (-1.412,-.848,1.226)]),
    (.127, 1.63, -2.025, [
        (.054,-1.074,-.14), (.09,-.553,-.311), (.483,-.19,-.722),
        (.878,.053,-.926), (1.084,.068,-1.186), (1.363,-.113,-1.483),
        (1.347,-.424,-1.658), (1.229,-.761,-1.69)]),
    (.129, .528, -2.418, [
        (-.083,-1.069,-.118), (-.312,-.617,-.068), (-.402,-.313,-.34),
        (-.533,-.141,-.813), (-.416,-.2,-1.321), (-.109,-.516,-1.513),
        (.288,-.769,-1.511), (.447,-.672,-1.422)]),
    (.127, 1.766, .731, [
        (.105,-1.124,.12), (.072,-.611,.241), (.297,-.317,.74),
        (.621,-.122,1.075), (.889,-.191,1.268), (1.005,-.495,1.288),
        (.948,-.964,1.204), (.98,-1.178,1.07)]),
)


def _runner(f, guide, width, phase, rows=30):
    """A fleshy vine. Its gold seam and two translucent flanks share a frame."""
    radius = [width*k for k in (.46,.99,1.,.782,.614,.493,.302,.114,.009)]
    twist = [phase, phase+.686, phase+1.831, phase+4.277]
    sheet = folded(guide, radius, radial(phase), twist, lambda t,s: 0.)
    def surface(t,s):
        p = spline(guide, t)
        tangent = unit(sub(spline(guide, clamp(t+.001)), spline(guide, clamp(t-.001))))
        u = sub(sheet(t, 1.), p)
        v = cross(tangent, u)
        a = tau*s
        return add(p, add(mul(u, cos(a)), mul(v, .784*sin(a))))
    def color(t,s):
        return ramp(.21+.53*t+.212*cos(3*tau*s), INDIGO, COBALT, AZURE, 0x70F4FF)
    f.grid(rows, 9, color, JADE, surface)
    for s in (0., .5):
        inlay(f, surface, s, [.006,.016,.014,.007,.001],
              hue(0xCC570A, LEMON), steps=rows)


def crown(f):
    for i,(w,angle,twist,points) in enumerate(_GRASS):
        h = sin(2.317*i)
        f.bind(9, [0., .114, .301+.037*h, .577+.074*h, .919+.079*h])
        widths = [w*k for k in (.286,.684,.931,1.,.912+.031*h,.751+.161*h,.465+.149*h,.221+.076*h,.009)]
        sapphire(f, points, widths, radial(angle), [0., .324*h, twist*.353, twist*.907, twist],
                 rows=26, cols=10, detail=2, gleam=.987+.128*cos(i*2.13))
    # Frayed roots reach down from the pale blue basal sheaths, with no
    # rosette or raised cup. Every runner starts inside one of these sheaths.
    for i in range(5):
        a = tau*i/5
        p = [arc(.105,-.858,a), arc(.131,-.61,a+.09), arc(.228,-.415,a+.48),
             arc(.321,-.263,a+.67), arc(.417,-.036,a+.58)]
        f.bind(9,[0.,.062,.18])
        f.tube(p,[.104,.126,.114,.061,.001],hue(0x0D47A3,0x45DFFF),JADE,
               [.088,.117,.091,.031,.001],radial(a+pi*.5),8,13,twist=.941,lobes=3)
        f.bind(11,[0.,.025,.107,.229])
        root=[arc(.205,-.693,a),arc(.214,-.931,a+.374),
              arc(.144,-1.09,a+.811),arc(.208,-1.185,a+1.622),
              arc(.427+.139*sin(i),-1.231+.103*sin(i),a+2.457)]
        f.tube(root,[.093,.083,.046,.026,.001],hue(COBALT,0x38BAFC),JADE,
               n=7,m=12,lobes=3)
        f.stroke(root,[.038,.036,.018,.002],hue(AZURE,IVORY),LACE,13)
        f.bind(9,[0., .046, .081, .177])
        sheath=[arc(.067,-1.119,a),arc(.171,-.946,a+.286),
                arc(.294,-.818,a+.839),arc(.429,-.683,a+1.423),
                arc(.661,-.584+.13*sin(i),a+1.807)]
        sapphire(f,sheath,[.032,.104,.148,.093,.002],radial(a+1.59),.804,
                 rows=12,cols=6,detail=0,gleam=1.154)
    f.bind(9,[.003,.063,.327,.524,.72,.907])
    _runner(f,[(-.077,-.901,.012),(-.24,-.524,.136),(-.497,-.3,.237),
               (-.979,-.146,.117),(-1.491,.027,.17),(-1.817,.489,.229),
               (-1.787,.979,.403),(-1.561,1.284,.624),(-1.219,1.171,.762),
               (-1.239,.983,.72),(-1.378,.978,.697)],.079,.7,43)
    f.bind(9,[.002,.161,.386,.601,.938])
    _runner(f,[(.053,-.882,-.098),(.263,-.499,-.163),(.54,-.221,.141),
               (.916,-.044,.345),(1.334,.172,.645),(1.532,.491,.705),
               (1.396,.749,.846),(1.085,.883,1.059),(.873,1.173,1.268),
               (.884,1.462,1.367),(1.12,1.625,1.269)],.085,1.914,40)
    f.bind(9,[.006,.127,.286,.67,.892])
    _runner(f,[(.081,-.842,.101),(.168,-.541,.231),(.114,-.373,.54),
               (-.179,-.269,.941),(-.522,-.378,1.234),(-.486,-.551,1.423),
               (-.32,-.578,1.477),(-.238,-.381,1.386)],.068,2.11)
    f.bind(9,[.013,.114,.407,.712,.85])
    _runner(f,[(-.042,-.834,-.071),(-.113,-.473,-.293),(-.51,-.063,-.477),
               (-.761,.45,-.606),(-.794,.658,-.866),(-.646,.759,-1.174),
               (-.612,1.159,-1.549),(-.954,1.417,-1.659),
               (-1.157,1.347,-1.433),(-1.181,1.276,-1.368)],.07,-.524,37)
    f.bind()


def current(f):
    # The fine secondary runners climb in the gaps between the larger leaves,
    # following different paths and at different speeds from the main tuft.
    for i,guide in enumerate((
        [(.041,-.986,.063),(-.023,-.488,.371),(-.241,-.165,.778),
         (-.484,.261,.986),(-.417,.661,1.122),(-.293,1.043,1.117),
         (-.481,1.196,.937),(-.678,1.082,.876),(-.567,.982,.967)],
        [(-.077,-.963,.056),(-.239,-.676,.168),(-.723,-.568,.105),
         (-1.226,-.431,-.188),(-1.721,-.361,-.486),(-1.947,.057,-.599),
         (-1.868,.576,-.49),(-1.616,.85,-.381),(-1.317,.891,-.376)],
        [(.068,-.979,-.069),(.327,-.766,-.144),(.667,-.656,-.248),
         (1.194,-.583,-.487),(1.451,-.181,-.583),(1.323,.124,-.7),
         (1.308,.276,-1.092),(1.48,.268,-1.409),(1.745,.493,-1.51)],
        [(-.041,-.973,-.101),(-.321,-.69,-.318),(-.598,-.548,-.751),
         (-.681,-.207,-1.194),(-.357,.066,-1.461),
         (.05,.202,-1.577),(.411,.662,-1.612),(.663,.802,-1.578)]
    )):
        f.bind(9, [0., .086, .44+.1*cos(i), .687, .923])
        _runner(f,guide,.056+.009*sin(i),.7+1.38*i,28)
        silk(f,guide,.091,hue(COBALT,CYAN),26,2.312+i*.34)
    f.bind()


def lance(f):
    # The fully condensed Overlord Spear is gold, with the blue plant
    # remaining visible inside the socket and around the butt.
    f.tube([(0, 0, -1.29), (0, 0, -.889), (0, 0, .33), (0, 0, .608)],
           [.006, .048, .046, .012], hue(0x7D390E, GOLD), BRASS,
           axis=X, n=14, m=26, lobes=6)
    for i in range(3):
        a = tau*i/3
        def whorl(t):
            d = a + tau*1.9*t
            r = .063*sin(pi*t)**.36
            return r*cos(d), r*sin(d), -1.187 + 1.754*t
        f.tube(whorl, [.002, .017, .015, .002], hue(AZURE, IVORY), EDGE, n=5, m=37)
        f.transform(axis=Z, angle=a)
        f.bind(6, [0., .04, .13, .39])
        sapphire(f, [(0, .043, .334), (.061, .175, .162), (.18, .21, -.15),
                     (.18, .33, -.37), (.164, .313, -.706)], [.02, .082, .102, .05, .002],
                 X, .73, detail=1, rows=16, cols=7)
        f.bind()
        f.tube([(0, .05, .384), (0, .228, .491), (0, .21, .657), (0, .132, .784)],
               [.054, .047, .021, .001], hue(GOLD, IVORY), BRASS, n=6, m=13)
        f.pop()
    for z, r in ((-1.127, .064), (-.85, .077), (.228, .095), (.317, .119)):
        f.band((0, 0, z), Z, r, .018, GOLD, BRASS, 16, 5)
    f.gem((0, 0, .387), (.132, .132, .199), CYAN, JADE, 12, 6, 1.4, True)
    for j in range(4):
        f.transform(axis=Z, angle=j*pi*.5)
        f.tube([(0, .044, .335), (0, .108, .48), (0, .093, .66),
                (0, .027, 1.19), (0, .001, 1.302)],
               [.047, .088, .061, .026, .001], hue(0xB7530D, LEMON), BRASS,
               [.04, .104, .084, .03, .001], axis=X, n=4, m=12, flat=True)
        for side in SIDES:
            f.stroke([(.038*side, .071, .375), (.075*side, .136, .49),
                      (.051*side, .115, .61), (.023*side, .093, .836), (0, .041, 1.19)],
                     [.001, .013, .009, .002], hue(0xEA6A1F, 0xFFCB57), EDGE, 14)
        f.stroke([(0, .09, .34), (0, .219, .474), (0, .181, .66), (0, .097, .936), (0, 0, 1.302)],
                 [.004, .019, .013, .009, .001], hue(0xFF9625, IVORY), EDGE, 15)
        f.pop()


def lash(f):
    f.bind(6, [.08, .60, .28, .016])
    path = [(-.235, -.09, -.825), (-.131, .144, -.54), (.134, .162, -.01),
            (.146, -.111, .55), (-.012, -.12, .825)]
    sapphire(f, path, [.024, .146, .187, .125, .003], X, 1.746, rows=27, cols=12, detail=2)
    for d in SIDES:
        line = [path[0], (-.14+.106*d,.109+.083*d,-.574), (-.153*d,.213-.074*d,-.2),
                (.201+.114*d,.104-.104*d,.127), (.199+.063*d,-.151+.061*d,.51), path[-1]]
        f.tube(line, [.004,.035,.04,.026,.001], hue(COBALT,CYAN), JADE, n=6, m=24)
        f.stroke(line, [.002,.019,.011,.002], hue(GOLD,LEMON), EDGE,23)
    f.bind()


def prison(f):
    # Eight living ribs per half. Their shoulders interlace above the victim.
    for j in range(8):
        a = (.5+j)*pi/8
        f.bind(9, [.02, .43, .88, 1., .89])
        path = [arc(.23, -1.17, a-.74), arc(.84, -.88, a-.25),
                arc(1.15, -.26, a+.045), arc(1.08, .58, a+.29),
                arc(.72, 1.02, a+.38), arc(.06, 1.21, a+.63)]
        d = SIDES[j%2]
        sapphire(f, path, [.039, .111, .115, .122, .083, .002],
                 radial(a+pi*.5), .58*d, rows=18, cols=6)
        vine = [path[0], arc(.86,-.87,a-.25+d*.19), arc(1.17,-.26,a+.045+d*.037),
                arc(1.096,.58,a+.29-d*.162), path[-1]]
        f.tube(vine, [.008, .043, .038, .019, .002],
               hue(COBALT, 0x48D7FF), JADE, n=6, m=15)
    f.bind(9, [.18, .55, .95, .63, .24])
    for i in range(4):
        rib = []
        for j in range(11):
            a = (.1+j*.08)*pi
            h = -.17*.75 + (.32 if i%2 == 0 else -.34)*cos(a*4.+i*1.85)
            b = .75 if i<2 else -.071
            rib.append(arc(1.085-.22*(b+h)**2, h+b, a+.15+.33*(h+b)))
        f.stroke(rib, [.002, .027, .021, .013, .002], hue(0x116EDC, 0x80F6FF), LACE, 21)
    f.bind()


def thorn(f):
    # Chapter 135. A thick grass shoot transitions directly into a single
    # hardened cone. No metal socket or spearhead belongs on a field of thorns.
    spine=[(0.,0.,-1.292),(-.031,.028,-.743),(.018,-.014,-.171),
           (.026,.026,.483),(-.013,.004,.929),(0.,0.,1.297)]
    f.bind(6,[0.,.036,.051,.019,.0])
    def stain(t,s):
        return ramp(.047+.71*t+.185*cos(6*tau*s), INDIGO,COBALT,AZURE,0x71E5FF)
    f.tube(spine,[.043,.145,.157,.137,.074,.001],stain,ENAMEL,
           axis=X,n=12,m=27,power=1.464,twist=1.346,lobes=3)
    for i in range(4):
        f.transform(axis=Z,angle=i*pi*.5)
        line=[(.063,-.014,-1.241),(.091,-.133,-.781),(.151,.081,-.366),
              (.071,.132,.037),(-.08,.136,.463),(-.077,.064,.786),(.0,.0,1.297)]
        f.tube(line,[.016,.064,.034,.027,.022,.011,.001],
               hue(COBALT,0x5CD7FF),JADE,m=24,n=7)
        f.stroke(line,[.013,.036,.017,.014,.001],hue(GOLD,0xFFDC67),EDGE,24)
        path=[(.021,.047,-1.237),(.031,.155,-.914),(-.029,.259,-.63),
              (-.102,.298,-.297),(-.123,.239,.083),(-.084,.223,.329+.159*sin(2.17*i))]
        sapphire(f,path,[.021,.102,.084,.069,.036,.001],X,.738+.39*i,rows=15,cols=6)
        f.pop()
    f.bind()


def mirror(f):
    # Rose-coloured mirror of annihilation. Designed in XZ before the
    # stage turns both panels upright. Broad facets and raised fracture faces
    # catch the same light, and thin blue shoots grow along the split rim.
    wine, pink, pearl = 0x5C0F38,0xEF3053,0xFFB3BB
    contour=((.0,-1.19),(.48,-.82),(.762,-.28),(.887,.291),(.512,.809),
             (.097,1.146),(-.469,.761),(-.765,.312),(-.708,-.514),(.0,-1.19))
    for i in range(9):
        f.bind(4,.059+.1*(.5+.5*cos(i*2.713)))
        def panel(t,s):
            x0,z0=contour[i]
            x1,z1=contour[i+1]
            m=.018+.964*s+.085*cos(i*1.671+4*s)*(1.-t)
            r=.1+.901*t
            x=(x0+(x1-x0)*m)*r
            z=(z0+(z1-z0)*m)*r
            y=.038*cos(z*4.)-.103*r*r+.067*sin(3*x)+.096*t*cos(i*2.1)
            return x,y,z
        f.grid(6,5,lambda t,s:ramp(.178+.45*t+.243*cos(4*s+i),wine,pink,pearl),
               WATER,panel,False,True)
        rim=lambda t:panel(t,0.)
        f.stroke(rim,[.003,.012,.009,.003,.014],hue(0xE01D32,pearl),EDGE,10)
        f.stroke(lambda t:panel(1.,t),[.004,.028,.022,.004],hue(0xC91723,pearl),EDGE,10)
        seam=[panel(.274,.0),panel(.392,.23),panel(.581,.13),panel(.735,.52),
              panel(.829,.623),panel(.899,.919)]
        f.stroke(seam,[.002,.011,.007,.006,.001],hue(pink,pearl),EDGE,10)
        if i%2==0:
            edge=panel(.76,.261)
            splinter=[edge,add(edge,(.041,.02,.136)),add(edge,(-.06,.31,.117)),
                      add(edge,(.006,.506,.142))]
            f.tube(splinter,[.012,.061,.034,.001],hue(pink,pearl),WATER,
                   [.021,.019,.041,.001],axis=X,n=6,m=10,flat=True)
            f.stroke(splinter,[.003,.014,.006,.001],hue(0xF55C74,pearl),LACE,9)
    f.bind()
    f.gem((0.,0.,0.),(.129,.174,.121),hue(wine,pearl),JADE,13,7,1.434,True)
    for i in range(3):
        a=tau*i/3
        path=[]
        for j in range(4):
            x,z=contour[i*3+j]
            path.append((x,-.057+.051*sin(i+j),z))
        sapphire(f,path,[.013,.086,.119,.067,.037,.001],Y,1.394,rows=19,cols=6)
        f.tube(path,[.009,.041,.036,.024,.013,.001],hue(COBALT,CYAN),JADE,n=6,m=22)


def pulse(f):
    # Curves of pressure cut through the surface, a scarlet echo of the
    # orca ring. The gap inside the horizon preserves the character silhouette.
    for j in range(3):
        def wave(t,s):
            a=tau*s
            h=.08*sin(a*3+j)+.034*sin(a*7-.47*j)
            r=.512+.241*j+.091*t+.093*cos(2*a-j)
            return radial(a,-.259+.267*j+h+.127*t,r)
        f.bind(9,.138+.203*j)
        f.grid(6,56,lambda t,s:ramp(.18+.73*t+.083*sin(tau*s*3),0x9A0127,0xF31643,0xFF97A7),
               VEIL,wave)
        f.tube(lambda t:wave(.331,t),.027,hue(0x730126,0xD31438),
               ENAMEL,.038,axis=Y,n=6,m=48,lobes=3)
        f.stroke(lambda t:wave(.969,t),.0075,hue(0xF82252,0xFFBCD0),LACE,56)
        f.tube(lambda t:wave(.746,t),.023 if j==1 else .016,hue(0xF51549,0xFF6476),EDGE,
               [.015,.031,.018,.015],axis=Y,n=6,m=48)
    f.bind()
    for d in SIDES:
        f.transform(axis=Y,angle=pi if d<0 else 0.)
        # A bifurcated, fin-shaped pressure front concentrates into a folded tip.
        for j in range(2):
            path=[arc(.636,-.164,-.617),arc(.838,-.132,-.278),
                  arc(.934,.017,.063),arc(1.072,.208,.336),
                  arc(1.139-.227*j,.379+.208*j,.339+.388*j),
                  arc(.937-.133*j,.498+.211*j,.241+.531*j)]
            f.leaf(path,radial(.29),[.016,.103,.147,.153,.101,.002],
                   hue(0x8C0021,0xFF395A),ENAMEL,0xFF6F69,1.33,16,6)
        f.pop()
    # A ghostly dorsal fin breaks the red shockwave. The white eye patches,
    # short rounded rostrum and flukes distinguish the orca from a shark.
    blood, velvet = 0xBF112F,0x0C0E28
    def skin(t,s):
        belly = clamp(-3.106*sin(tau*s)-1.297)
        return blend(ramp(.824-.649*t,velvet,0x450E35,blood),0xFFDCDD,belly)
    path=[(.471,-.122,-.94),(.073,.057,-.714),(-.218,.344,-.351),
          (-.278,.586,.017),(-.22,.761,.38),(-.117,.826,.651),(-.084,.774,.743)]
    f.bind(6,.126)
    def orca(t,s,thick=1.):
        c=spline(path,t)
        w=spline([.083,.129,.201,.238,.227,.153,.009],t)
        h=spline([.033,.094,.174,.207,.194,.116,.009],t)
        return add(c,(w*cos(tau*s)*thick,h*sin(tau*s)*thick,0.))
    f.grid(30,20,skin,ENAMEL,orca)
    for side in (0.,.5):
        d=1. if side==0 else -1.
        f.grid(11,6,hue(0xFFBFAA,0xFFDCE3),EDGE,
               lambda t,s:orca(.591+.183*t,side+d*(.044+.033*(2*s-1)*(.112+.888*sin(pi*t)**.74)),1.062),
               wrap=False)
        f.gem(orca(.783,side+.007*d,1.015),(.017,.016,.022),0xFF201F,EYE,8,5)
        f.stroke([orca(t,side-.074*d,1.043) for t in (.302,.426,.55,.683,.814,.852)],
                 [.003,.012,.014,.006,.001],hue(0xB31E38,0xFF8C85),EDGE,13)
    f.tube([(-.241,.643,-.247),(-.238,.802,-.223),(-.194,1.001,-.251),
            (-.121,1.128,-.468)],[.054,.047,.028,.001],hue(velvet,blood),ENAMEL,
           [.189,.128,.085,.001],axis=X,n=9,m=12)
    for d in SIDES:
        flipper=[(-.226+.136*d,.521,.204),(-.212+.289*d,.439,.128),
                 (-.23+.451*d,.343,-.026),(-.247+.54*d,.262,-.167)]
        f.tube(flipper,[.068,.051,.036,.001],hue(velvet,blood),ENAMEL,
               [.106,.134,.088,.001],axis=Y,n=8,m=11)
        fluke=[(.408,-.097,-.887),(.489+.127*d,-.118,-.936),
               (.591+.264*d,-.026,-.952),(.66+.373*d,.096,-1.034)]
        f.tube(fluke,[.032,.043,.026,.001],hue(velvet,blood),ENAMEL,
               [.086,.124,.067,.001],axis=Y,n=8,m=11)
    f.stroke([(-.257,.796,.628),(-.173,.763,.706),(-.096,.755,.731),
              (.004,.752,.671),(.035,.791,.602)],[.004,.009,.008,.003],
             hue(0xAA021B,0xF74E58),EDGE,11)
    f.bind()


def net(f):
    # Over-and-under interlacing differentiates flat restraints from the
    # vertical bars of a prison. Tension pulls the weave into the centre.
    for i in range(9):
        a=tau*i/9
        guide=[arc(.033,.039,a),arc(.361,.0,a+.071),arc(.784,-.058,a+.144),
               arc(1.102,-.151,a+.197),arc(1.361,.175*sin(i*3.352),a+.204)]
        f.bind(9,[.006,.131,.607,.82])
        f.tube(guide,[.046,.053,.026,.041,.001],hue(COBALT,CYAN),JADE,n=7,m=12)
        f.stroke(guide,[.019,.024,.016,.009,.001],hue(GOLD,LEMON),EDGE,11)
    f.bind(9,.461)
    for i in range(6):
        a=tau*i/6+.137
        guide=[arc(.913,-.068,a),arc(1.187,-.011,a+.207),
               arc(1.137,.074,a+.478),arc(1.054,.1,a+.682)]
        sapphire(f,guide,[.014,.122,.086,.001],Y,.934,rows=13,cols=6)
    for j in range(4):
        def thread(t):
            a=tau*t+.045*j
            r=(.319+.247*j)*(1.-.057*cos(9*a))
            return arc(r,-.159*r*r+.061*sin(a*9+j*pi),a)
        f.tube(thread,.027,hue(COBALT,CYAN),ENAMEL,n=6,m=54)
        if j%2==1:
            f.stroke(thread,.011,0x50CAFF,EDGE,54)
    f.bind()


# The dragon attacks come from the same green spirit. Horns remain paired
# while the sapphire cheek leaves keep its connection to the grass visible.
_LAKE, _SCALE, _MINT = 0x031D39, 0x008467, 0x45ECB1


def _crest(f):
    jade = hue(_LAKE, _SCALE)
    f.gem((0.,.029,.0),(.199,.21,.208),jade,2,12,7,.823)
    f.tube([(0.,.049,.039),(0.,.092,.129),(0.,.064,.243),(0.,.036,.347)],
           [.142,.171,.094,.113],jade,ENAMEL,
           [.129,.118,.071,.061],axis=X,n=10,m=10,power=.733)
    f.gem((0.,.036,.325),(.131,.082,.093),hue(_LAKE,_MINT),2,10,6,.714)
    f.tube([(0.,-.09,.026),(0.,-.156,.129),(0.,-.193,.249),(0.,-.209,.342)],
           [.129,.106,.088,.021],hue(_LAKE,_SCALE),2,
           [.069,.049,.033,.017],axis=X,n=8,m=10)
    f.gem((0.,-.088,.138),(.077,.079,.069),hue(AZURE,_MINT),EYE,10,6)
    for d in SIDES:
        f.transform(scale=(d,1.,1.))
        horn=[(.086,.123,-.013),(.149,.237,-.127),(.166,.309,-.283),
              (.263,.387,-.476),(.331,.519,-.564)]
        f.tube(horn,[.067,.06,.042,.03,.001],hue(_SCALE,LEMON),BRASS,n=7,m=12,lobes=3)
        f.tube([horn[2],(.296,.37,-.307),(.391,.434,-.391)],
               [.041,.027,.001],hue(_SCALE,GOLD),BRASS,n=6,m=7)
        brow=[(.039,.077,.22),(.146,.137,.157),(.178,.171,.047),(.264,.235,-.036)]
        f.tube(brow,[.014,.05,.037,.001],hue(_LAKE,_MINT),ENAMEL,
               [.009,.028,.021,.001],axis=Y,n=7,m=9)
        f.stroke(brow,[.004,.014,.011,.001],hue(GOLD,LEMON),EDGE,10)
        f.gem((.133,.081,.174),(.041,.021,.079),hue(GOLD,IVORY),EYE,8,5,1.38)
        f.gem((.156,.077,.202),(.012,.023,.011),0x160B26,FIBRE,6,4)
        f.gem((.059,.076,.411),(.028,.021,.009),INDIGO,FIBRE,7,4)
        f.tube([(.086,-.014,.296),(.089,-.061,.311),(.072,-.142,.274)],
               [.023,.016,.001],hue(_MINT,IVORY),EDGE,n=6,m=6)
        whisker=[(.104,.04,.336),(.244,.028,.401),(.369,.115,.324),(.393,.127,.182),
                 (.374,-.046,.021),(.461,-.148,-.177),(.608,-.076,-.362)]
        f.tube(whisker,[.021,.019,.014,.009,.001],hue(_MINT,GOLD),EDGE,n=5,m=16)
        for j in range(3):
            p=[(.146,.039-.041*j,.111),(.221,.061-.066*j,.038),
               (.269+.041*j,.171-.122*j,-.132),(.369-.037*j,.188-.187*j,-.304-.09*j)]
            sapphire(f,p,[.037,.112,.085,.001],Y,.667+.25*j,rows=10,cols=6,
                     detail=0,gleam=.981+.042*j)
        f.pop()


def _serpent(f, path, joints, steps):
    def ink(t,s):
        return ramp(.321+.277*sin(3.*tau*s+3.07*t)+.187*t,_LAKE,0x034042,_SCALE,_MINT)
    radius = [.004,.083,.159,.186,.151,.174]
    f.tube(path,radius,ink,2,axis=Y,n=12,m=steps)
    for d in SIDES:
        line=[add(spline(path,t/steps),(.0,.961*d*spline(radius,t/steps),.0))
              for t in range(steps+1)]
        f.stroke(line,[.001,.021,.012,.008],hue(0x0B837A,_MINT),EDGE,steps)
    for j in range(joints):
        t=.133+.778*j/joints
        p=spline(path,t)
        r=spline(radius,t)
        back=unit(sub(spline(path,t-.067),p))
        fin=[p,add(p,(0.,r,.0)),add(add(p,(0.,r*1.667,.0)),mul(back,.107)),
             add(add(p,(0.,r*1.841,.0)),mul(back,.194))]
        f.tube(fin,[.049,.076,.047,.001],hue(_SCALE,_MINT),JADE,
               [.017,.024,.013,.001],axis=X,n=6,m=7,power=1.421)


def _claws(f,p):
    for d in SIDES:
        elbow=add(p,(.212*d,-.151,-.043))
        paw=add(p,(.306*d,-.221,.16))
        f.tube([p,elbow,paw],[.083,.068,.054],hue(_LAKE,_SCALE),2,
               axis=Y,n=7,m=10)
        for j in (-1,0,1):
            nail=[paw,add(paw,(j*.041,-.017,.052)),add(paw,(j*.083,-.046,.112)),
                  add(paw,(j*.097,-.128,.118))]
            f.tube(nail,[.023,.028,.019,.001],hue(_SCALE,LEMON),BRASS,
                   axis=Y,n=6,m=7)


def dragon(f):
    # +Z is the strike direction. The neck bends into the green dragon's head.
    path=[(-.174,-.184,-1.3),(.151,-.177,-1.014),(.363,.079,-.646),
          (.174,.124,-.304),(-.153,-.121,-.015),(-.341,-.192,.326),
          (-.208,-.073,.664),(.041,.085,.887)]
    f.bind(20,[.402,.478,.657,.814,1.])
    _serpent(f,path,10,30)
    f.bind(20,1.)
    _claws(f,path[4])
    f.transform(path[-1],Y,.119,1.197)
    _crest(f)
    f.pop()
    f.bind()


def entrap(f):
    # A single fully coiled dragon, open at the centre around the enemy.
    def loop(t):
        a=.492+tau*1.606*t
        r=1.003+.08*sin(13*t)
        h=-.781+1.578*t+.127*cos(a*2.41)
        return arc(r,h,a)
    f.bind(9,[.073,.303,.577,.768,.839])
    _serpent(f,loop,19,58)
    f.bind(9,.817)
    _claws(f,loop(.904))
    for i in range(14):
        t=.217+i*.043
        f.bind(9,spline([.073,.303,.577,.768,.839],t))
        f.transform(loop(t),Y,-.492-tau*1.606*t)
        for d in SIDES:
            fin=[(.104*d,.079,.052),(.149*d,.115,.0),(.224*d,.131,-.079),(.269*d,.14,-.192)]
            f.tube(fin,[.027,.038,.024,.001],hue(_LAKE,_MINT),JADE,
                   [.036,.044,.024,.001],axis=Y,n=6,m=7,power=1.4)
        f.pop()
    f.bind(9,.839)
    f.transform(loop(1.),Y,-.492-tau*1.606,1.239)
    _crest(f)
    f.pop()
    f.bind()


def winding(f):
    # A close helix that touches the target. The open cage uses sixteen
    # upright bars instead. Both growths keep the head and feet readable.
    for j in (0,1):
        def stalk(t):
            a=-1.147+pi*j+8.193*t+.067*sin(11*t)
            h=-.831+1.548*t+.056*sin(12*t+2*j)
            return arc(.503+.106*cos(t*7+.61*j),h,a)
        f.bind(9,[0.,.217,.35,.546,.688])
        _runner(f,stalk,.079 if j else .092,j*2.13,43)
        for i in range(5):
            t=.082+i*.189
            p=stalk(t)
            a=-1.147+pi*j+8.193*t
            layer=[p,add(p,arc(.147,.131,a+.463)),
                   add(p,arc(.284,.244,a+1.211)),
                   add(p,arc(.339,.162+.112*sin(i*3.14+.67*j),a+1.961))]
            wt=spline([0.,.217,.35,.546,.688],t)
            f.bind(9,[wt,wt+.053,wt+.162])
            sapphire(f,layer,[.012,.081,.071,.001],Y,.87+.439*cos(i),rows=13,cols=6)
    f.bind()


# Chrysanthemum. The first revelation is violet with high gold pistils.
# In the charged true form the same involute florets turn into golden blades.
VIOLET, AMBER = 0x400D6A, 0xF28210


def ray_floret(f, guide, axis, radius, twist, seed, violet=False, low=False):
    # Individual tubular ray florets have a rolled base, an open trough
    # and a soft, uneven double lip bent back towards the stem.
    def folds(t, s):
        return ((.95 - .54*t)*s*s + .036*cos(7.2*s)*t
                + .048*t*t*sin(13.6*s+seed) + .026*s*cos(14*t+seed))
    profile = [.11, .59, .89, .97, 1.05, .84, .12]
    tongue = folded(guide, [radius*v for v in profile], axis, [0., .09, twist], folds)
    def surface(t, s):
        a = abs(2*s-1.)
        u = t*(1.-t**5*(.042*sin(pi*.5*a)**3+.024*cos(a*3.6*pi+seed)))
        return tongue(clamp(u), 2*s-1.)
    def pigment(t, s):
        a = abs(2*s-1.)
        n = .05*sin(t*7.7+seed) + .097*a**2 + .056*cos(9.42*a)
        k = .112+t*.776+n
        if violet:
            return ramp(k, 0x200738, VIOLET, 0x771BB2, 0xAA4AE5, 0xEAC4F6)
        return ramp(k, 0x290A41, 0x4A0958, 0x84143B, 0xD54408, 0xFF9C0E, 0xFFDC65)
    f.grid(14 if low else 20, 6, pigment, PETAL if violet or sin(seed*.813) > .12 else FIBRE, surface, wrap=False)


def filament(f, path, r, color, bulb, *, dark=False):
    f.tube(path, [r*.38, r*.27, r*.135, r*.234], color, BRASS if dark else EDGE,
           n=6, m=9)
    f.gem(path[-1], (r, r*1.66, .79*r), bulb, EYE, 9, 5, 1.27)


def sun(f):
    # Disk, followed by overlapping radial rays. Every whorl has its own
    # bend and precession. Inner rows curl inward, outer rows droop and turn.
    f.gem((0, -.24, 0), (.526, .519, .526), hue(VIOLET, AMBER), TRACE, 22, 12)
    # The seed receptacle is visible when the player's camera drops beneath it.
    f.gem((0, -.864, 0), (.259, .21, .259), hue(LEMON, AMBER), JADE, 19, 10)
    for j in range(9):
        a = j*tau/9
        path = [arc(.023, -1.113, a), arc(.24, -.984, a+.339),
                arc(.419, -.827, a+.347), arc(.676, -.755, a+.09)]
        f.stroke(path, [.008, .023, .011, .003], hue(IVORY, GOLD), EDGE, 12)
    for tier, (count, reach, h, wide) in enumerate(
            ((17, 1.31, -1.04, .164), (20, 1.634, -.70, .15),
             (21, 1.781, -.19, .158), (19, 1.619, .13, .175),
             (18, 1.348, .467, .154), (15, .978, .691, .135),
             (12, .686, .87, .114), (9, .457, .918, .087))):
        for j in range(count):
            seed = 1.013*tier+4.715*j+.66*cos(j*4.02+tier)
            a = tau*(j+.567*tier)/count+.067*sin(seed)
            t = tier/7
            r = reach*(1+.067*sin(seed+.71))
            y = h+.172*sin(seed*.854)
            root = -.519+.33*t
            p = .25+.17*sin(seed*1.148)
            depth = .237+.067*sin(seed+.391)-.089*t
            # A concave climb becomes a single, smooth return at the rim.
            if tier < 3:
                g = [arc(.141, root, a-.238), arc(r*.32, root-.009, a-.175),
                     arc(r*.61, root+.048+(y-root)*.37, a-.093),
                     arc(r*.842, root+.093+(y-root)*.793, a),
                     arc(r-.12, y+.018, a+.054),
                     arc(r, y-.053, a+.101), arc(r+.108, y+.073, a+.119),
                     arc(r+.053, y+p, a+.136)]
            else:
                g = [arc(.141, root, a-.276), arc(r*.358, root+.157, a-.24),
                     arc(r*.693, root+(y-root)*.479, a-.164),
                     arc(r*.912, root+(y-root)*.743, a-.079),
                     arc(r, y-.052, a),
                     arc(r-depth*.197, y+.112, a+.104),
                     arc(r-depth*.916, y+.183, a+.167),
                     arc(r-depth*1.604, y+.106, a+.201)]
            f.bind(9, [.02, .17, .38, .85, .987])
            ray_floret(f, g, radial(a+pi*.5), wide, -.343+.55*cos(seed), seed)
            if tier==2 and not j%2:
                blade = [arc(.446, -.389, a-.413), arc(1.173, -.173, a-.168),
                         arc(1.689, -.007, a+.068), arc(1.987, .123+.29*sin(seed), a+.186),
                         arc(1.89, .471+.303*sin(seed), a+.244),
                         arc(1.738, .439+.322*sin(seed), a+.31)]
                ray_floret(f, blade, radial(a+pi*.5), .088, .74, j*.473, low=True)
    f.bind()
    for j in range(13):
        a = tau*(j+.52)/13
        front = [arc(.244, -.326, a-.148), arc(.823, -.173, a-.101),
                arc(1.216, -.083, a), arc(1.51, -.021+.07*sin(j*2), a+.085),
                arc(1.684, -.122, a+.17), arc(1.585, -.264, a+.194)]
        f.bind(9, [.018, .263, .669, .93])
        ray_floret(f, front, radial(a+pi*.5), .178, -.452, a, low=True)
    for j in range(17):
        a = j*tau/17
        end = .19+.109*sin(j*4.513)
        g = [arc(.078, -.143, a-.08), arc(.176, .439, a),
             arc(.16, .918, a+.21), arc(end, 1.266+.113*cos(j*2.44), a+.32)]
        f.bind(9, [0., .034, .21])
        filament(f, g, .036, hue(AMBER, LEMON), hue(GOLD, IVORY), dark=bool(j%3))
    f.bind()
    f.gem((0, 1.051, 0), (.093, .34, .093), hue(AMBER, LEMON), EYE, 14, 8)
    # Violet calyx, only visible in low-angle views.
    for j in range(12):
        a = j*tau/12
        g = [arc(.033, -.892, a), arc(.398, -.763, a-.14), arc(.801, -.738, a+.11),
             arc(.936, -.823+.11*sin(j*3.1), a+.35)]
        f.bind(9, [0., .2, .58])
        f.leaf(g, radial(a+pi*.5), .187, hue(VIOLET, AMBER), PETAL,
               0xF38137, twist=.38, m=12, n=8)
    f.bind()


def flare(f):
    # Separate tangential sweeps leave gaps between the overlapping outer rays.
    for j in range(8):
        a = j*tau/8
        h = .33*sin(j*2.37)+.01
        d = .43*sin(j*1.14)
        g = [arc(.75, -.55, a-.62), arc(1.28, -.48+.367*d, a-.51),
             arc(1.92, h*.81, a-.25), arc(1.824, .64+h, a+.19),
             arc(1.46, .64+h+d, a+.41), arc(1.39, .56+h+d, a+.63)]
        f.bind(9, [.083, .53, .87, 1.])
        silk(f, g, .036+.024*sin(a), hue(0xAA2020, LEMON), 27, 1.96+d)
        f.stroke(g, [.002, .007, .008, .009, .001], hue(0x901D05, 0xFFA513), LACE, 29)
    f.bind()


def needle(f):
    f.tube([(0, 0, -1.306), (0, 0, -.73), (0, 0, -.28), (0, 0, .691), (0, 0, 1.3)],
           [.006, .05, .082, .04, .001], hue(0x97220D, LEMON), BRASS,
           n=18, m=27, lobes=6, twist=1.81)
    f.gem((0, 0, -.456), (.095, .095, .229), hue(0xF4601C, LEMON), JADE, 16, 9, 1.36)
    for k in range(6):
        a = k*tau/6
        f.transform(axis=Z, angle=a)
        f.bind(6, [0., .12, .29])
        g = [(0, .028, -.279), (.067, .133, -.52),
             (.139, .24, -.87), (.051, .265, -1.116), (-.034, .172, -1.228)]
        ray_floret(f, g, X, .113, .761, a)
        f.stroke(g, [.004, .014, .009, .002], hue(0xAE401B, LEMON), EDGE, 16)
        f.bind()
        f.tube([(0, .021, -.63), (0, .117, -.38), (0, .089, -.12),
                (0, .061, .58), (0, .001, 1.305)],
               [.008, .048, .043, .019, .001], hue(AMBER, IVORY), BRASS,
               [.001, .048, .028, .018, .001], axis=X, n=4, m=15, flat=True)
        f.stroke([(0, .149, -.421), (0, .122, -.11), (0, .074, .601), (0, .001, 1.305)],
                 [.003, .012, .008, .001], hue(GOLD, IVORY), EDGE, 16)
        f.pop()
    for z, r in ((-.753, .061), (-.646, .072), (-.21, .126), (-.147, .118)):
        f.band((0, 0, z), Z, r, .013, GOLD, BRASS, 13, 5)


def crescent(f):
    # The petal's gilded edge curls inward to make a double-ended moon blade.
    def shape(t, s):
        lobe = sin(pi*t)
        r = .002+.208*lobe**1.33
        edge = .125*s*s-.147*abs(s)+.211*(1.-abs(s))**2+.033*cos(13*s+.541*t)
        return (-.371+.58*lobe+s*r, .158*sin(t*5.89-.529)*lobe+edge*r, 1.65*t-.825)
    def enamel(t, v):
        k = .11+abs(v-.5)*1.27+.201*cos(12*t)+.17*abs(2*t-1.)
        return ramp(k, 0x7B2121, 0xC14304, AMBER, 0xFFEA63)
    f.grid(32, 16, enamel, FIBRE, lambda t, s: shape(t, 2*s-1), wrap=False)
    for d in SIDES:
        inlay(f, shape, d*.994, [.002, .012, .017, .013, .001],
              hue(LEMON, IVORY), steps=32)
        inlay(f, shape, [.01, d*.59, d*.04, d*.65, .01],
              [.001, .013, .009, .014, .002], hue(GOLD, LEMON), steps=24)
    inlay(f, shape, 0., [.002, .021, .018, .001], GOLD, steps=25)
    for d in SIDES:
        for j in range(3):
            begin = .102+.129*j
            inlay(f, shape, [.0, d*.212, d*.791, d*.96],
                  [.002, .008, .003, .002], hue(0xFF6723, 0xFFF3A3),
                  begin=begin, end=begin+.281, steps=10)
    for i in range(3):
        path = [shape(.09, -1.), shape(.29, -.96),
                add(shape(.51, -.83), (-.15-.05*i, i*.086, -.22)),
                add(shape(.68, -.53), (-.21-.098*i, i*.07, -.17)), shape(.917, -.82)]
        silk(f, path, .065, hue(0xE86710, 0xFFFFA1), 24, 2.73)


def pollen(f):
    # A closer view of the initial, purple awakening with high golden pollen.
    f.gem((0, -.21, 0), (.285, .323, .285), hue(VIOLET, 0x842D8B), JADE, 14, 8)
    for i in range(22):
        a = tau*i/22
        r = (.832 if i%2 else .53)+.075*cos(4.789*i)
        h = (.14 if i%2 else .51)+.09*sin(6.104*i)
        guide = [arc(.084, -.398, a-.18), arc(.345, -.261, a),
                 arc(.81*r, h*.5-.048, a+.159), arc(r, h, a+.274),
                 arc(r-.103, h+.112, a+.398)]
        f.bind(9, [0., .183, .73, 1.])
        ray_floret(f, guide, radial(a+pi*.5), .211, .333, i*.491, True)
    for i in range(10):
        a = i*2.399
        r = .09+.39*(i/10)**.87
        path = [arc(.027, -.21, a), arc(.094, .31, a+.24),
                arc(r*.91, .677, a+.36), arc(r, 1.165-.55*r+.14*sin(i*4.), a+.32)]
        f.bind(9, [0., .295, .83])
        filament(f, path, .064, hue(0xF97716, 0xFFBA23), hue(0xFF8E26, LEMON))
    f.bind()

# Nine-heart crabapple. A single, broad, pink-white double flower carries nine
# separate anthers. Tufts of new buds hang from the two supple side branches.
def petal(t, s, phase, whorl):
    """One doubly-curved petal in the x/z plane. The edge rolls and bifurcates."""
    t += (1.-t)*t**3
    k = abs(s)
    wave = .067*cos(phase+4.4*t) + .023*cos(8.7*s+phase)
    long = .025+t*(1.-t*t*(.15*k**2+.106*(1.-k)**5))+.022*sin(8*s+phase)*t**3
    width = .036+.61*sin(pi*(t**1.456))**.58
    x = width*s*(1.+.034*sin(t*16+phase+4*s))
    y = (.404*t + .223*t**2 - .054*t**4 - .078*sin(pi*t)**2
         - .043*whorl*t*t + .196*k*k*width - .03*k + (wave+.099*s)*t)
    return x, y, long


def rose(t, s, n):
    k = abs(2*s-1.)
    u = .05*n+.037*sin(22*t-5*k)+.17*k**3+.024*cos(25*k+.37*t)
    pink = ramp(.043+.92*t+u, 0x650339, 0x990438, 0xFD4E78, 0xFBD5D9, 0xFE498D)
    return blend(pink, 0xBA1646, .651*clamp(1.-12*(1.-t)))


def rosette(f, large=True, only_dew=False):
    for layer in range(2):
        whorl = 1 if layer else -1
        for i in range(5):
            seed = i*3.762+layer*2.31
            scale = (1.406 if not layer else 1.02) + .08*cos(seed)
            a = tau*(i+.44*layer+.03)/5
            f.transform((0, -.106+layer*.089, 0), Y, a, (scale, 1., scale))
            f.transform(axis=X, angle=.087*cos(seed) + (-.048 if not layer else -.193))
            f.bind(9, [.0, .14, .41, .76, .98] if large else [.0, .06, .32])
            point = lambda t, s: petal(t, s, seed, whorl)
            if only_dew:
                if not (i == 3 or i+layer == 4):
                    for t, s, r in ((.638,.524,.049), (.70,.342,.026), (.42,-.39,.033)):
                        t += .062*cos(seed+t*7)
                        f.bind(9, spline([.0, .14, .41, .76, .98], t))
                        drop(f, add(point(t, s), (0, r*.52, 0)), r)
            else:
                f.grid(18 if large else 10, 20 if large else 10,
                       lambda t, s: rose(t, s, sin(seed)),
                       PEACH if layer else FIBRE, lambda t, s: point(t, 2*s-1), wrap=False)
                if large:
                    for d in SIDES:
                        inlay(f, point, [.013*d, .162*d, .45*d, .794*d],
                              [.001, .006, .004, .001], hue(0xDF2757, PEARL),
                              begin=.11, end=.846, steps=13)
                    inlay(f, point, .0, [.002, .011, .005, .001],
                          hue(0xFF5F59, 0xFFCEAE), end=.89, steps=14)
            f.pop()
            f.pop()
    f.bind()
    if only_dew:
        return
    f.gem((0, .129, 0), (.167, .121, .167), hue(HEART, 0xE56527), PEACH, 17, 8)
    if large:
        # A third, low scalloped tier closes the throat between both whorls.
        for i in range(5):
            a = tau*(i+.793)/5
            f.transform((0., -.073, 0.), Y, a, (1.223, .887, 1.21))
            f.transform(axis=X, angle=-.128)
            f.bind(9, [0., .141, .414, .673, .923])
            f.grid(16, 14, lambda t,s: rose(t, s, cos(a)),
                   PEACH, lambda t,s: petal(t, 2*s-1, a, 0), wrap=False)
            f.pop()
            f.pop()
    for j in range(9):
        # One central heart, eight surrounding. Each anther is a single solid.
        a = .32+j*tau/8
        r = 0. if j == 8 else .259+.053*sin(j*3.149+.734)
        h = 1.136 if j == 8 else .894+.072*cos(j*1.73)
        path = [arc(.32*r, .15, a-.47), arc(.5*r, .472, a-.1),
                arc(.81*r, .589+.056*sin(a), a+.09), arc(r, h, a)]
        f.bind(9, [0., .21, .62])
        filament(f, path, .066 if j==8 else .048, hue(0xF17222, 0xFFCA43),
                 hue(0xB4450B, 0xFFC349), dark=bool(j%2))
    f.bind()


def twig(f, path, widths, steps=18):
    f.tube(path, widths, hue(0x210B13, 0x853B45), FIBRE,
           n=10, m=steps, twist=1.36, lobes=5)
    for d in SIDES:
        edge = [add(point, (.72*d*w, .64*w*cos(k), w*sin(k*.68)))
                for k, (point, w) in enumerate(zip(path, widths))]
        f.stroke(edge, [.004, .015, .007, .003], hue(0x472D37, 0x97531D), BRASS, steps)


def emerald(f, p, q, width, angle=.54, fine=True):
    middle = add(mix(p, q, .53), (.22*width, .50*width, -.42*width))
    blade = folded([p, middle, q], [.01, .874*width, width, .642*width, .001],
                   (.35, .58, .93), [.08, angle*.69, angle],
                   lambda t, s: .21*abs(s) - .061*cos(t*11+s))
    def tooth(t, s):
        a = s*(1.+.043*abs(s)**3*sin(44.*t))
        return blade(t, a)
    f.grid(17 if fine else 11, 8, lambda t, s: ramp(.64*t+.71*abs(s-.5), FOREST, JADETTE, LIME),
           FIBRE, lambda t, s: tooth(t, 2*s-1), wrap=False)
    inlay(f, blade, 0., [.007, .012, .002], hue(0x695729, 0xB9CF8E), steps=10)
    if fine:
        for d in SIDES:
            for j in range(3):
                at = .14+.164*j
                inlay(f, blade, [.02, d*.39, d*.9], [.002, .006, .001],
                      hue(0x2D9774, LIME), begin=at, end=at+.274, steps=5)


def drop(f, p, size):
    f.gem(p, (size, size*.86, size), hue(0x6689D7, PEARL), WATER, 12, 7)
    f.gem(add(p, (-.43*size, .591*size, .46*size)),
          size*.186, PEARL, EDGE, 6, 4)


def bud(f, place, scale, angle):
    f.transform(place, X, angle, scale)
    f.gem((0,.078,0), (.144, .203, .144), hue(HEART, BLUSH), JADE, 11, 6)
    for i in range(5):
        a = i*tau/5
        path = [arc(.08, .0, a), arc(.153, .107, a+.27),
                arc(.13, .229, a+.419), arc(.024, .326+.038*i, a+.71)]
        f.leaf(path, radial(a+pi*.5), .094, hue(HEART, 0xFF9FAD),
               PETAL, None, .67, m=8, n=6, wave=.098)
    f.pop()


def side_bloom(f, place, d):
    # The open ends present different sides of the branch to front and back.
    f.transform(place, X, -1.823*d, .346 if d==1 else .384)
    f.gem((0, 0, 0), (.16, .156, .16), hue(FOREST, HEART), JADE, 8, 6)
    for j in range(5):
        a = tau*(j+.5)/5
        g = [arc(.02, -.093, a), arc(.351, .022, a+.13),
             arc(.622, .161, a+.21), arc(.688, .313, a+.38)]
        f.leaf(g, radial(a+pi*.5), .184, hue(FOREST, JADETTE), FIBRE, m=9, n=6)
    for i in range(5):
        f.transform(axis=Y, angle=i*tau/5)
        f.grid(12, 11, lambda t,s: rose(t, s, .64*sin(i)), PETAL,
               lambda t,s: petal(t, s*2-1., i, 1), wrap=False)
        f.tube([(0, .121, 0), (.067, .46, .12), (.061, .666, .232)],
               [.021, .043, .02], hue(AMBER, LEMON), EDGE, n=5, m=6)
        f.gem((.061, .666, .232), (.089, .11, .089), LEMON, EDGE, 7, 4)
        f.pop()
    f.pop()


def boughs(d):
    return [(0, .048, 0), (d*.366, -.117, d*.119), (d*.784, -.224, d*.202),
            (d*1.152, -.433+.03*d, d*.136), (d*(1.225+.141*d), -.857+.182*d, -.032*d),
            (d*(.966+.253*d), -1.106+.244*d, -.22*d)]


def crabapple(f):
    f.transform((0, .211, 0), X, .186, (1.104, 1., 1.123))
    rosette(f)
    f.pop()
    f.gem((0,.013,0), (.257, .166, .257), hue(FOREST, HEART), FIBRE, 17, 7)
    f.transform((0., -.042, 0.), X, .186)
    for i in range(9):
        a = tau*i/9
        g = [arc(.033, -.139, a), arc(.397, -.087, a+.232),
             arc(.694, -.054, a+.338), arc(.961, .012+.053*sin(i*2.452), a+.431)]
        f.leaf(g, radial(a+pi*.5), .212, hue(FOREST, JADETTE),
               TRACE, 0x559448, twist=.19, m=14, n=9)
    f.pop()
    for d in SIDES:
        path = boughs(d)
        f.bind(11, [0., .02, .16, .529, .68, .99])
        twig(f, path, [.103, .078, .059, .056, .032, .006], 29)
        for i in (1, 2, 3, 4):
            root = path[i]
            z = d*(-1)**i
            f.bind(11, [(.01,.16,.53,.68)[i-1], .82])
            tip = add(root, (.053*d, -.359+.186*sin(i), z*(.741-.073*i)))
            emerald(f, root, tip, .298-.033*i, -.91*d+.46*i)
        f.bind(11, .68)
        bud(f, path[4], .59, 2.79*d)
        f.bind(11, .98)
        bud(f, path[5], .826, 2.651*d)
        start = path[1]
        mid = (.931*d, -.193-.105*d, -.392*d)
        end = (d*(1.326+.134*d), -.375+.251*d, -d*(.529+.074*d))
        f.bind(11, [.02, .07, .29, .53, .61])
        twig(f, [start, (.582*d, -.193, -.139*d), mid,
                 (1.21*d, -.226+.113*d, -.453*d), end],
             [.06, .054, .039, .027, .012], 19)
        f.bind(11, [.291, .687])
        emerald(f, mid, add(mid, (.416*d, -.241-.115*d, d*.294)), .189, -1.06*d)
        f.bind(11, [.61, .784])
        emerald(f, end, add(end, (.526*d, -.193, .21*d)), .152, .38*d, False)
        f.bind(11, .61)
        side_bloom(f, end, d)
        f.bind(11, [0., .136, .67, .923])
        curl = [path[0], path[2], (1.296*d, -.409, .516*d), (1.479*d, -.729, .624*d),
                (1.263*d, -1.082, .526*d), (1.123*d, -.839, .489*d)]
        twig(f, curl, [.035, .032, .024, .018, .012, .002], 29)
    f.bind()
    f.transform((0., -.093, 0.), X, .186)
    for i in range(7):
        a = tau*i/7
        f.bind(9, [.0, .24, .78])
        emerald(f, arc(.147, -.096, a), arc(1.334, -.247+.121*cos(i*3.371), a+.661), .288, 1.11)
    f.pop()
    f.bind()


def dew(f):
    f.transform((0, .211, 0), X, .186, (1.104, 1., 1.123))
    rosette(f, only_dew=True)
    f.pop()
    for d in SIDES:
        path = boughs(d)
        for j in range(3):
            start = path[2+j%2]
            f.bind(11, [.146+.38*(j%2), .51, .85, .98])
            g = [start, (1.216*d, -.197+.084*j, .27*d),
                 (d*(1.405+.17*j), -.544+.149*d, d*.616),
                 (d*(1.408+.023*j), -.958-.161*j+.11*d, d*.226),
                 (.99*d+.071, -1.293+.035*j+.133*d, -.139*d),
                 (.69*d-.161, -1.087+.189*j, -.376*d)]
            silk(f, g, .018+.018*j, hue(0xAA0743, 0xF2659C), 37, -.67+d*1.03)
            if j==1:
                f.stroke(g, [.004, .009, .007, .001], hue(0xDA3A5D, 0xFFB8A4), LACE, 31)
    f.bind()


def scepter(f):
    # The complete branch points to the recipient. It curls around a
    # pearl, with two jade leaves folded back along the shaft.
    stem = [(0, 0, -1.233), (.028, .025, -.955), (-.012, -.048, -.37),
            (.054, -.012, .267), (0, 0, .884)]
    twig(f, stem, [.03, .039, .044, .053, .092], 27)
    for j in range(3):
        a = j*tau/3
        def gold(t):
            r = .053+.03*t+.021*sin(8.94*t)
            p = spline(stem, t)
            return add(p, (r*cos(a+12.44*t), r*sin(a+12.44*t), 0.))
        f.tube(gold, [.003, .012, .016, .021], hue(HEART, 0xEDAB55), BRASS, n=5, m=32)
    for d in SIDES:
        p = (.023*d, 0, .758)
        end = (.238*d, -.206*d, -.23)
        f.bind(6,[0.,.09,.37])
        emerald(f, p, end, .126, 1.167*d, False)
        g = [p, (.207*d, .16*d, .532), (.33*d, .114*d, .086),
             (.166*d, -.163*d, -.48), (.28*d, -.042*d, -.914)]
        silk(f, g, .037, hue(0xFD5B97, PEARL), 21, 2.19*d, LACE)
    f.bind()
    f.gem((0, 0, -1.163), (.098, .098, .132), hue(HEART, BLUSH), JADE, 12, 8, 1.16)
    f.band((0, 0, -1.12), Z, .095, .017, GOLD, BRASS, 16, 5)
    f.band((0, 0, .74), Z, .101, .022, GOLD, BRASS, 16, 5)
    for i in range(5):
        f.transform(axis=Z, angle=tau*i/5)
        f.tube([(0, .051, .393), (.061, .152, .631),
                (.064, .23, .771), (0, .328, .909)],
               [.015, .028, .021, .002], hue(0xBB4A16, LEMON), BRASS,
               n=5, m=12)
        f.stroke([(0, .061, .427), (.018, .14, .632),
                  (.019, .19, .743), (0, .301, .89)],
                 [.001, .013, .004, .001], hue(GOLD, IVORY), EDGE, 12)
        f.pop()
    f.transform((0, 0, .84), X, pi*.5, (.331, .369, .331))
    rosette(f, large=False)
    f.pop()


def gift(f):
    # Detached healing petals are predominantly white, with a rose blush.
    def p(t,s):
        x, y, z = petal(t, s, 2.56, -1.)
        return .736*x, y-.302+.15*(.035+sin(pi*t)**.5)*sin(4.*t+s*1.56), (z-.512)*1.68
    def ivory(t,s):
        rim = clamp((abs(s-.5)-.257)*3.)
        return blend(ramp(t, HEART, BLUSH, 0xFFD5CE, 0xFFFEED, PEARL), 0xFE8C9F, rim)
    f.bind(11, [.12, .21, .37, .49])
    f.grid(31, 26, ivory, PEACH, lambda t, s:p(t, 2*s-1.), wrap=False)
    for d in SIDES:
        inlay(f, p, .972*d, [.001, .011, .006, .002], hue(0xFF436D, PEARL), steps=24)
        for j in range(4):
            start = .092+.123*j
            inlay(f, p, [.034*d, .24*d, .79*d, .956*d],
                  [.003, .009, .004, .001], hue(0xFE506B, 0xFFE3C6),
                  begin=start, end=start+.35, steps=12)
    inlay(f, p, .0, [.014, .011, .005, .001], hue(0xF77969, 0xFFE8BD), steps=24)
    for t, s, r in ((.446,.536,.056),(.483,.397,.028),(.711,-.643,.037)):
        f.bind(11, spline([.12, .21, .37, .49], t))
        drop(f, add(p(t,s), (0,r*.541,0)), r)
    f.bind()


def goblet(f):
    # A clear pool nestles in the corolla. The stalk underneath is drawn
    # out into five fluted sepals that hold the flower above the splash.
    f.transform((0, -.063, 0), X, -.061, (.846, .891, .846))
    rosette(f, large=False)
    for i in range(5):
        seed = i*3.762
        scale = 1.406+.08*cos(seed)
        a = tau*(i+.03)/5
        f.transform((0, -.106, 0), Y, a, (scale, 1., scale))
        f.transform(axis=X, angle=.087*cos(seed)-.048)
        t, s = .746+.054*sin(i*2.334), .427*cos(i*3.4)
        f.bind(9, spline([.0, .06, .32], t))
        drop(f, add(petal(t, s, seed, -1), (0, .022, 0)), .059)
        f.pop()
        f.pop()
    f.pop()
    for i in range(5):
        a = tau*i/5
        f.bind(9, [.014, .121, .56, .87])
        path = [arc(.014, -.97, a-.78), arc(.14, -.51, a-.21),
                arc(.34, -.243, a), arc(.667, -.133, a+.183), arc(.857, .01, a+.238)]
        f.leaf(path, radial(a+pi*.5), [.002,.094,.219,.157,.002],
               hue(FOREST, 0x6CDEC1), FIBRE, 0xDCA355, .42, m=15, n=8)
    f.bind()
    f.gem((0, -.526, 0), (.104, .433, .104), hue(0x8C225B, 0xFF7594), JADE, 12, 9, 1.43, True)
    f.gem((0, .212, 0), (.265, .123, .265), hue(0x5556AB, 0xC3E3FF), WATER, 24, 9)


def _indexed(sculpt):
    """Drop triangles that collapse at the archive's 1/2048-metre resolution.

    Only indices are filtered. Distinct colors, normals, edge UVs and bone weights
    on adjacent surfaces, including co-located endpoints, stay independent.
    """
    @wraps(sculpt)
    def build(f):
        first, offset = f.count, len(f.faces)
        sculpt(f)
        # XYZ as integers, so a thin, non-zero filament cannot be mistaken for a pole.
        points = list(iter_unpack('>hhh14x', f.data))
        kept = []
        for i in range(offset, len(f.faces), 3):
            a, b, c = f.faces[i:i+3]
            normal = cross(sub(points[b], points[a]), sub(points[c], points[a]))
            if normal != (0, 0, 0):
                kept.extend((a, b, c))
        vertices = sorted(set(kept))
        ids = {old: new for new, old in enumerate(vertices, first)}
        f.data[first*20:] = b''.join(f.data[j*20:j*20+20] for j in vertices)
        f.count = first+len(vertices)
        f.faces[offset:] = [ids[j] for j in kept]
    return build


KITS = {
    weapon: {i: _indexed(draw) for i, draw in enumerate(parts)}
    for weapon, parts in {
        7: (crown, current, lance, lash, prison, thorn,
            mirror, pulse, dragon, entrap, net, winding),
        10: (sun, flare, needle, crescent, pollen),
        14: (crabapple, dew, scepter, gift, goblet),
    }.items()
}
