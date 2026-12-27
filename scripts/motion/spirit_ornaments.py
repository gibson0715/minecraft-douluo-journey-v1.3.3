"""Shared metalwork for the sixteen DLR2 costumes. Distances are in metres.

A folded strip is a continuous ridge with two differently coloured faces. The
same strokes can be read as woven piping, a leaf rib or the bevel of a blade.
Panels use a dark rim and raised inlay so the silhouette survives at distance.
"""
from math import cos, sin, tau
from sculpt import (GOLD, INK, WHITE, add, blend, cross, mul, offset,
                    sub, tint, unit)

SIDES = (-1, 1)

# Lacquer, enamel, polished edge, second metal, stone. The secondary metal also
# carries the style across the back of the hand when the weapon is edge-on.
swatches = [
    (0x282337, 0x704A47, 0xFFCC77, 0xD78945, 0xFF653A),  # hammered bronze
    (0x112953, 0x215CCA, 0xBAFFFF, 0x638CF6, 0x1AEBFF),  # storm scales
    (0x661531, 0xDF3425, 0xFFF384, 0xFF9821, 0xFF6050),  # fire opal
    (0x202138, 0xA89F9D, 0xFFF6DE, 0xD29947, 0xFFBF37),  # striped ivory
    (0x102547, 0x2968A6, 0xC8F9FF, 0xEAB962, 0x3CDBFF),  # blued steel
    (0x935025, 0xE6A638, 0xFFFCEA, 0xFFDA76, 0x63E6FF),  # solar gold
    (0x113B62, 0x188A9C, 0xB3FFF6, 0x5BCCBC, 0x69EDFF),  # silver leaf
    (0x113B38, 0x43964C, 0xE3FF8E, 0xA9C04D, 0xBDFF38),  # malachite
    (0x1B163A, 0x653AA5, 0xEEC6FF, 0x9E74F0, 0xFF6BE7),  # amethyst
    (0x723412, 0xCC7119, 0xFFF7AA, 0xFEB93D, 0xFF843C),  # amber
    (0x30102F, 0x870D40, 0xFF9DA7, 0xC92C64, 0xFF2C54),  # carmine shell
    (0x17142C, 0x483565, 0xC5C6FF, 0x8573B4, 0x7CEFFF),  # smoky quartz
    (0x24365F, 0x2888AA, 0xBBFFFF, 0xFFD382, 0x5CECEE),  # cloisonne
    (0x75234D, 0xD6497F, 0xFFF1EC, 0xFFAAAD, 0xFF80C6),  # nacre
    (0x683229, 0xBB4723, 0xFFF0C8, 0xEBA944, 0x75D38F),  # copper and jade
    (0x6C3359, 0xC05C8E, 0xFFF1EC, 0xEFADBA, 0xFFD565),  # rose silk
]


def fold(b, colors, pts, widths, height=.009, normal=(0, 0, 1)):
    """Creased, tapered band. Leave the underside open (client is two-sided)."""
    rows = []
    for i, (p, w) in enumerate(zip(pts, widths, strict=True)):
        axis = sub(pts[min(len(pts)-1, i+1)], pts[max(0, i-1)])
        side = mul(unit(cross(axis, normal)), w)
        rows.append((add(p, side), add(p, mul(normal, min(height, w))), sub(p, side)))
    for a, c in zip(rows, rows[1:]):
        b.quad(colors[0], a[0], a[1], c[1], c[0])
        b.quad(colors[1], a[1], a[2], c[2], c[1])


def plate(b, points, colors, rise=.024, inset=.79, normal=1):
    """Bevel a convex polygon along its local Z. No coincident decal polygons."""
    frame, face = colors
    centre = tuple(sum(q)/len(q) for q in zip(*points))
    peak = offset(centre, z=normal*rise)
    band = [add(mul(q, inset), mul(peak, 1-inset)) for q in points]
    for i, p in enumerate(points):
        j = (i+1) % len(points)
        b.quad(tint(frame, .78 if p[1] < centre[1] else 1.07), p, points[j], band[j], band[i])
        b.tri(tint(face, (1.16, .89, 1, .78)[i % 4]), band[i], band[j], peak)


def cut_stone(b, at, w, h, d, mount, gem, normal=1):
    """Kite cut, dark girdle, four prismatic faces and a white table reflection."""
    x, y, z = at
    def loop(k, level):
        return [(x+u*w*k, y+v*h*k, z+d*level*normal)
                for u, v in ((0, 1), (1, .05), (0, -1), (-1, .05))]
    outside, edge, crown = loop(1, 0), loop(.76, .31), loop(.33, .89)
    for i, f in enumerate((1.1, .62, .81, 1.23)):
        j = (i+1) % 4
        b.quad(tint(mount, f), outside[i], outside[j], edge[j], edge[i])
        b.quad(tint(gem, f), edge[i], edge[j], crown[j], crown[i])
    b.tri(blend(gem, WHITE, .31), *crown[:3])
    b.tri(WHITE, crown[0], crown[2], crown[3])


def spindle(b, colors, pts, radii, sides=6, up=(0, 1, 0)):
    """Swept hollow polygon. Carry a frame between rings to avoid twisting.
    Roots enter another surface. Ends either converge to a tip or receive a cap.
    """
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii, strict=True)):
        axis = unit(sub(pts[min(len(pts)-1, i+1)], pts[max(0, i-1)]))
        side = cross(up, axis)
        if sum(v*v for v in side) < .0001:
            side = cross((0, 0, 1), axis)
        side = unit(side)
        up = cross(axis, side)
        rings.append([add(p, add(mul(side, r*cos(tau*k/sides)), mul(up, r*sin(tau*k/sides))))
                      for k in range(sides)])
    for j, (row, nxt) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            k = (i+1) % sides
            b.quad(tint(colors[j % len(colors)], (1.12, .84, .94)[i % 3]),
                   row[i], row[k], nxt[k], nxt[i])
    if radii[-1]:
        b.fan(colors[-1], rings[-1], pts[-1])


def fillet(b, levels, colors, s=1):
    """Eight-sided applique fitted to a 4 px sleeve, including skin overlay.
    The broad front and back faces give the small stones a flat seat.
    """
    rows = []
    for y, x, z in levels:
        rows.append([(s*x*u, y, z*v) for u, v in
                     ((-.76, 1), (.76, 1), (1, .76), (1, -.76),
                      (.76, -1), (-.76, -1), (-1, -.76), (-1, .76))])
    for j, (a, c) in enumerate(zip(rows, rows[1:])):
        for i in range(8):
            k = (i+1) % 8
            b.quad(tint(colors[j], 1.19 if i % 2 else 1), a[i], a[k], c[k], c[i])


def plume(b, start, end, width, face, glint, lift=.041, curve=0, quill=True):
    """Bent, asymmetric feather with a midrib and a swept, clipped vane."""
    axis = sub(end, start)
    side = unit(cross(axis, (0, 0, 1)))
    def at(t, x, z):
        return offset(add(add(start, mul(axis, t)), mul(side, x+sin(tau*.5*t)*curve)), z=z)
    p = at(.35, width, lift)
    q = at(.74, width*.55, lift*.65)
    r = at(.63, -width*.49, lift*.7)
    t = at(.31, -width*.69, lift)
    a = at(.36, 0, lift*1.55)
    c = at(.72, 0, lift*1.18)
    b.tri(tint(face, .69), start, p, a)
    b.quad(face, p, q, c, a)
    b.tri(blend(face, glint, .37), q, end, c)
    b.tri(glint, end, r, c)
    b.quad(tint(face, 1.18), c, r, t, a)
    b.tri(tint(face, .91), t, start, a)
    if quill:
        v = at(.36, width*.17, lift*1.52)
        b.tri(glint, start, a, v)
        b.tri(glint, c, v, a)
        b.tri(glint, p, q, at(.67, width*.38, lift*.91))


def badge(b, w, x, y, z, scale, normal=1):
    """The same house device on the sternum, back or guard. Raised features are
    dimensioned for the small palm as well as the full-size breastplate.
    """
    base, face, edge, brass, gem = swatches[w-1]
    def p(u, v, d=0):
        return (x+scale*u, y+scale*v, z+normal*scale*d)
    def stroke(pts, widths, colors=(brass, edge)):
        fold(b, colors, [p(*q) for q in pts], [k*scale for k in widths],
             .095*scale, (0, 0, normal))
    def stone(u, v, d, a, c, g=gem):
        cut_stone(b, p(u, v, d), a*scale, c*scale, .195*scale, brass, g, normal)
    def shield(pts, colors=(brass, base)):
        plate(b, [p(*q) for q in pts], colors, .17*scale, .79, normal)

    if w == 1:
        shield([(-.52, .77), (.52, .77), (.84, .4), (.84, -.34), (0, -.99), (-.84, -.34), (-.84, .4)])
        for s in SIDES:
            stroke([(s*.62, .35, .12), (s*.45, -.16, .15), (0, -.64, .15)], [.11, .094, 0])
        stone(0, .11, .2, .42, .51)
    elif w in (2, 8):
        for s in SIDES:
            shield([(s*.9, .67), (s*.14, .41), (0, -.94), (s*.69, -.25)], (brass, face))
            if w == 2:
                stroke([(s*.91, .78), (s*.45, .1, .19), (s*.65, .09, .2), (s*.13, -.67, .16)],
                       [0, .1, .08, 0], (edge, gem))
        if w == 2:
            stone(0, .03, .17, .34, .77)
        else:
            shield([(-.88, .07, .11), (0, .48, .13), (.88, .07, .11), (0, -.41, .11)], (base, gem))
            stone(0, .05, .32, .17, .44, INK)
    elif w in (3, 6):
        for s in SIDES:
            for j in range(3):
                stroke([(s*.04, -.39-j*.23, .09), (s*(.53-.09*j), .03-j*.21, .17),
                        (s*(1.04-.18*j), .84-.45*j, 0)], [.05, .147, 0],
                       (face if w == 3 else edge, brass))
        stone(0, .13, .19, .34, .82, edge if w == 3 else gem)
    elif w == 4:
        for s in SIDES:
            shield([(0, .5), (s, .47), (s*.34, -.69), (0, -.47)], (brass, edge))
            stroke([(s*.83, .35, .08), (s*.54, .19, .2), (s*.19, -.03, .2)],
                   [0, .119, 0], (base, base))
            stroke([(s*.58, -.03, .19), (s*.5, -.39, .21), (s*.3, -.99, .23)],
                   [.129, .117, 0], (edge, brass))
        stone(0, .18, .12, .24, .55)
    elif w == 5:
        # A seven-point compass, cut like the central groove of the jian.
        shield([(0, 1), (.43, .18), (0, -1.24), (-.43, .18)], (edge, base))
        for s in SIDES:
            stroke([(s*.1, -.23, .18), (s*.54, .15, .17), (s*.95, .31, .09)], [.018, .116, 0])
            for i in range(3):
                b.jewel(edge if i == 1 else brass, p(s*(.34+.19*i), .22+.107*i, .12), .069*scale,
                        .124*scale, .06*scale*normal)
        stone(0, .086, .19, .243, .68)
    elif w == 7:
        for s in SIDES:
            stroke([(0, -.96), (-s*.47, -.28, .13), (s*.17, .42, .06), (s*.7, .92, 0)],
                   [0, .107, .063, 0])
            stroke([(s*.33, -.55, .1), (s*.72, -.11, .12), (s*.97, .52, .08)],
                   [.03, .18, 0], (face, gem))
        stone(0, .1, .19, .31, .59)
    elif w in (9, 16):
        # Offset crescents with different termini (pointed ears / folded bow).
        stroke([(-.43, .81), (-.66, .2), (-.48, -.45), (.06, -.73), (.64, -.52), (.85, .07)],
               [0, .105, .18, .176, .11, 0], (edge, brass))
        if w == 9:
            for s in SIDES:
                stroke([(s*.12, .03), (s*.34, .21), (s*.5, .83)], [.11, .13, 0], (face, brass))
        else:
            for s in SIDES:
                shield([(0, .09, .08), (s*.76, .61, 0), (s*.87, -.12, .05), (0, -.17, .1)], (edge, face))
        stone(0, .08, .17, .29, .42)
    elif w in (10, 14):
        for i in range(9):
            a = tau*i/9
            r = 1 if w == 14 else 1.12-.26*(i % 2)
            stroke([(0, 0, .072), (sin(a)*.59, cos(a)*.59, .16), (sin(a)*r, cos(a)*r, .024)],
                   [.048, .241 if w == 14 else .133, 0], (face if i % 2 else brass, edge))
        stone(0, 0, .19, .38, .43, GOLD if w == 14 else gem)
    elif w == 11:
        for s in SIDES:
            for i in range(4):
                stroke([(0, .23-i*.18, .12), (s*(.6+.06*i), .5-i*.33, .11),
                        (s*(.86-.08*i), .93-i*.63)], [.047, .082, 0],
                       (brass, edge if i % 2 else face))
        stone(0, .37, .18, .27, .36)
        stone(0, -.34, .16, .41, .52)
    elif w == 12:
        shield([(0, .9), (.89, .48), (.6, -.19), (0, -.99), (-.6, -.19), (-.89, .48)], (brass, base))
        for s in SIDES:
            stroke([(s*.82, .42, .12), (s*.44, .14, .16), (s*.08, -.09, .23)],
                   [0, .113, .049], (edge, gem))
            stroke([(s*.39, -.12, .14), (s*.28, -.5, .17), (s*.18, -.89, .12)], [.07, .11, 0])
        stone(0, .51, .2, .139, .26)
    elif w == 13:
        for j in range(3):
            v = .54-.44*j
            for s in SIDES:
                stroke([(0, v, .19), (s*(.45+.12*j), v-.19, .1), (s*(.64+.16*j), v-.087, .04)],
                       [.088, .1, 0], (brass, edge))
        stone(0, -.05, .25, .203, .89)
    elif w == 15:
        # Copper serving bell and a jade button.
        for s in SIDES:
            shield([(0, .53), (s*.52, .36), (s*.77, -.29), (0, -.29)], (brass, face))
        stroke([(-1, -.33), (0, -.44, .18), (1, -.33)], [0, .107, 0])
        stone(0, .47, .2, .23, .34)


def cuirass(b, w):
    base, face, edge, brass, gem = swatches[w-1]
    heavy = w in (1, 2, 4, 5, 6, 8, 11)
    for s in SIDES:
        # Stand collar: cut away below the chin, return around the sleeve and
        # terminate against the spine clasp. Leave the player's waist uncovered.
        fold(b, (base, face), [(0, .525, .158), (s*.152, .67, .165), (s*.199, .738, .128),
                               (s*.214, .742, -.129), (s*.15, .663, -.16), (0, .53, -.166)],
             [.035, .063, .043, .045, .052, .025], .017, (0, 1, 0))
        fold(b, (brass, edge), [(0, .554, .186), (s*.137, .692, .183), (s*.219, .745, .147)],
             [.012, .014, .01])
        fold(b, (face, brass), [(0, .518, -.17), (s*.156, .632, -.185), (s*.219, .743, -.163)],
             [.011, .043, .018], .014, (0, 0, -1))
        plate(b, [(s*.023, .538, .16), (s*.18, .73, .157), (s*.248, .699, .147),
                  (s*.22, .558, .151), (s*.071, .459, .161)],
              (brass, base if w != 4 else edge), .038)
        if heavy:
            for j in range(2):
                y = .436-.089*j
                x = s*(.229-.042*j)
                plate(b, [(s*.026, y, .168), (x, y+.103, .15), (x*.91, y+.025, .15),
                          (s*.043, y-.083, .157)], (face, base), .027)
                fold(b, (brass if j == 0 else face, edge),
                     [(s*.037, y-.059, .174), (x*.65, y-.005, .179), (x*.94, y+.027, .155)],
                     [0, .01, .004])
        # A repeated device at half scale reads on distant allies from behind.
        fold(b, (base, face), [(0, .521, -.164), (s*.168, .301, -.154), (s*.237, .11, -.149)],
             [.042, .028, .022], .012, (0, 0, -1))
        fold(b, (brass, face), [(s*.029, .51, -.21), (s*.089, .384, -.181), (s*.028, .155, -.162)],
             [.023, .017, 0], .013, (0, 0, -1))
        # Fitted two-tone sash and tapered tab on the hip.
        for depth in SIDES:
            fold(b, (face, base), [(0, .104, .165*depth), (s*.153, .128, .155*depth),
                                   (s*.253, .144, .148*depth)], [.037, .041, .04],
                 .013, (0, 0, depth))
            b.quad(base, (s*.253, .184, depth*.148), (s*.27, .17, 0),
                   (s*.27, .093, 0), (s*.253, .104, depth*.148))
        fold(b, (brass, edge), [(0, .078, .166), (s*.162, .099, .167), (s*.248, .114, .154)],
             [.012, .01, .007])
        b.jewel(brass, (s*.161, .128, .172), .022, .028, .012)
    badge(b, w, 0, .532, .185, .165 if heavy else .151)
    badge(b, w, 0, .545, -.189, .152, -1)
    cut_stone(b, (0, .102, .184), .068, .073, .023, brass, gem)
    cut_stone(b, (0, .11, -.168), .052, .067, .024, brass, face)


def shoulder(b, w, s):
    base, face, edge, brass, gem = swatches[w-1]
    heavy = w in (1, 2, 4, 5, 6, 8, 11)
    hem = -.157 if heavy else -.081
    bottom = .186 if heavy else .165
    steel = (face, brass, base, edge, face, edge, face, face,
             brass, brass, base, face, face, brass, face, brass)[w-1]
    # Bias the cap outward: a 3 px arm starts closer to the chest, and some
    # poses raise the elbow level with the face.
    rows = []
    for y, x, z, u in [(hem+.014, .147, .146, .006), (hem, bottom, .177, .014),
                        (hem+.027, bottom+.002, .18, .017), (.081, .171, .17, .019),
                        (.108 if heavy else .097, .118, .124, .018)]:
        rows.append([(s*(x*a+u), y, z*c) for a, c in
                     ((-.84, 1), (.59, 1), (1, .67), (1, -.67), (.59, -1),
                      (-.84, -1), (-1, -.83), (-1, .83))])
    for i, (a, c) in enumerate(zip(rows, rows[1:])):
        for j in range(8):
            k = (j+1) % 8
            color = (base, brass, base if w != 4 else edge, steel)[i]
            b.quad(tint(color, 1.24 if j % 2 else 1), a[j], a[k], c[k], c[j])
    # The shoulder's inner slope fills the lower corners of the first-person
    # view. Chamfer it toward the skin and engrave the top as well as the sides.
    top = rows[-1]
    cap = .113 if heavy else .102
    b.fan(steel, top, (s*.035, cap, 0))
    for k in SIDES:
        fold(b, (brass, edge), [(-s*.148, .086, k*.092), (-s*.058, cap+.001, k*.098),
                                (s*.041, cap+.009, k*.075), (s*.119, cap+.003, k*.094)],
             [.007, .012, .01, .005], .007, (0, 1, 0))
        fold(b, (base, brass), [(-s*.117, cap-.009, 0), (s*.031, cap+.01, k*.047),
                                (s*.158, cap-.011, 0)],
             [.009, .019, .005], .009, (0, 1, 0))
    b.fan(gem, [(s*.018, cap+.014, -.033), (s*.086, cap+.014, 0),
                (s*.018, cap+.014, .033), (-s*.047, cap+.014, 0)], (s*.021, cap+.032, 0))
    fold(b, (brass, steel), [(-s*.083, .058, -.175), (s*.058, .012, -.186),
                            (s*.133, hem+.026, -.159)], [.014, .026, 0], .01, (0, 0, -1))
    # Strong silhouette at the outer edge, no projections into the armpit.
    if w in (1, 5, 13):
        count = 2 if w == 1 else 3
        for i in range(count):
            u = s*(.175-.022*i)
            y = .048-.058*i
            plate(b, [(s*.036, y, .177), (u, y+.083, .126), (u+s*.056, y+.042, .073),
                      (u+s*.046, y-.022, .082), (s*.091, y-.045, .185)],
                  (brass if i == 0 else steel, face if i == 0 else base), .027)
            fold(b, (edge, steel), [(u, y+.057, .131), (u+s*.046, y+.044, .06),
                                   (u+s*.044, y+.045, -.12)], [.006, .016, .009], .009, (0, 1, 0))
        if w == 1:
            for k in SIDES:
                b.jewel(edge, (s*.081, -.028, k*.182), .021, .029, .018*k)
    elif w in (2, 8, 11):
        for i in range(3):
            direction = (s*(.27-.032*i), .21-.019*i, -.22+.115*i)
            root = (s*.116, -.014, -.088+.084*i)
            if w == 8:
                direction = (s*(.221-.017*i), .136-.021*i, -.24+.14*i)
            if w == 11:
                direction = (s*(.251-.033*i), .253-.03*i, -.337+.121*i)
            plume(b, root, direction, .073, face if i != 1 else brass, edge, .027)
        plate(b, [(-s*.086, .009, .18), (s*.114, .072, .165), (s*.171, -.048, .136),
                  (s*.043, -.165, .189)], (brass, face), .022)
    elif w in (4, 9, 12):
        for i in range(3):
            x = s*(i-1)*.081
            y = .062-.031*abs(i-1)
            fold(b, (base if w == 4 else steel, brass if w != 4 else INK),
                 [(x, y, .171), (x+s*.036, y-.063, .186), (x-s*.026, hem-.004, .185)],
                 [.01, .029, 0])
        for i in range(2):
            plume(b, (s*.148, .029, .061), (s*(.222+.032*i), .137-.083*i, -.257),
                  .052, steel, brass, .017)
    else:
        for i in range(3):
            p = (s*(.01+i*.034), -.055, .155-i*.027)
            q = (s*(.157+i*.045), .138-i*.052, -.211-i*.033)
            plume(b, p, q, .064, edge if w in (6, 16) else steel, brass if w == 6 else edge,
                  .035, .042)
    cut_stone(b, (-s*.042, (hem+.066)/2, .184), .044, .065, .016, brass, gem)


def vambrace(b, w, s):
    base, face, edge, brass, gem = swatches[w-1]
    # A narrow cuff is visible on slim arms as well. Recess the inner edge so
    # it cannot catch the chest. No geometry crosses the elbow or wrist pivot.
    deep = w in (1, 2, 4, 5, 6, 8, 9, 11, 12)
    y = -.045 if deep else -.083
    fillet(b, [(-.239, .14, .14), (-.226, .165, .164), (-.204, .166, .167),
               (y, .168, .169), (y+.016, .163, .16), (y+.023, .14, .14)],
           [base, brass, base if w != 4 else edge, face, base], s)
    for k in SIDES:
        # Tapered chevrons continue over the edges of the forearm, facing
        # both the player camera and spectators behind the actor.
        fold(b, (brass, edge), [(k*.125, y-.013, -.168), (k*.059, -.138, -.181),
                               (0, -.198, -.172)], [.014, .023, .002], .012, (0, 0, -1))
        fold(b, (face, brass), [(k*.168, y+.007, -.112), (k*.179, -.129, -.034),
                                (k*.17, -.195, .103)], [.025, .032, .013], .012, (k, 0, 0))
        if w in (1, 5, 13):
            fold(b, (face, brass), [(k*.126, y, .171), (k*.085, -.126, .187),
                                    (k*.025, -.225, .172)], [.018, .028, 0])
            fold(b, (edge, face), [(k*.123, y+.014, .173), (k*.073, y-.016, .18),
                                   (0, y-.027, .184)], [.004, .01, .006])
        elif w in (2, 4, 8, 9, 11, 12):
            for i in range(2):
                v = y-.071*i
                plate(b, [(k*.013, v-.033, .173), (k*.123, v+.016, .17),
                          (k*.115, v-.044, .171), (k*.047, v-.109, .181)],
                      (brass, face if w != 4 else base), .016)
        else:
            plume(b, (k*.037, -.217, .173), (k*.104, -.037, .172), .039,
                  face if w != 6 else edge, brass if w == 6 else edge, .013, -k*.034)
    badge(b, w, 0, -.134, .188, .083)
    if w in (2, 9, 11, 12):
        for j in range(2):
            plume(b, (s*.149, -.206, .073), (s*(.209+.032*j), -.008-.022*j, -.137+.088*j),
                  .041, face, edge, .02, s*.016)


def gauntlet(b, w, s):
    base, face, edge, brass, gem = swatches[w-1]
    # Fit to the outer skin layer. Leave the heel of the hand and fingertips
    # visible, and keep the entire front clear of the grip axis.
    front = edge if w in (4, 6, 16) else face
    deep = w in (1, 2, 4, 5, 6, 9, 11, 12)
    y = -.125 if deep else -.102
    plate(b, [(-.143, -.025, .145), (0, -.007, .15), (.143, -.025, .145),
              (.107, y+.021, .153), (0, y, .16), (-.107, y+.021, .153)],
          (brass, base), .022)
    for k in SIDES:
        if w in (1, 4, 5, 9, 13, 15):
            fold(b, (front, brass), [(k*.141, -.025, .154), (k*.086, -.062, .174),
                                     (0, y+.012, .166)], [.014, .022, .004], .009)
        elif w in (3, 6, 7, 10, 14, 16):
            plume(b, (0, y+.021, .172), (k*.138, -.019, .157), .031,
                  front, edge if w != 6 else brass, .012, k*.014, False)
        else:
            fold(b, (face, brass), [(k*.026, -.01, .161), (k*.114, -.039, .168),
                                    (k*.092, y+.019, .171)], [.004, .019, .006])
        fold(b, (base, front), [(k*.129, -.052, .154), (k*.159, -.059, .111),
                                (k*.156, -.058, -.109), (k*.118, -.069, -.148)],
             [.027, .039, .028, .018], .01, (k, 0, 0))
        # The fingers rotate into profile in a thrust. Follow the outside of
        # the thumb with a folded seam and a four-face enamel clasp.
        fold(b, (brass, edge), [(k*.16, -.041, -.114), (k*.166, -.081, -.002),
                               (k*.167, -.047, .114)], [.006, .011, .005], .005, (k, 0, 0))
        b.fan(gem, [(k*.171, -.058, -.059), (k*.171, -.027, 0),
                    (k*.171, -.058, .059), (k*.171, -.089, 0)], (k*.184, -.057, 0))
        if w == 5:
            fold(b, (edge, brass), [(k*.053, -.022, .17), (k*.082, -.046, .182),
                                    (k*.109, -.093, .171)], [0, .007, 0])
    # The underside turns towards the third-person camera on a straight
    # punch. Four small articulated-looking caps leave the palm uncovered.
    for j in range(4):
        x = s*(j-1.5)*.057
        length = (.049, .023, .036, .058)[j]
        fold(b, (front, base), [(x, -.101, .152), (x, -.151, .149), (x, -.152, .092),
                                (x, -.147, length)], [.021, .026, .026, .014],
             .008, (0, -.707, .707))
        b.tri(brass, (x-.021, -.154, .079), (x+.021, -.154, .079), (x, -.161, .135))
    if w in (2, 4, 9):
        # A knuckle yoke bridges the forearm and the three claw saddles. In
        # first person the camera sees its top edge when the fist turns over.
        for k in SIDES:
            fold(b, (brass, front), [(k*.131, -.043, .166), (k*.12, .021, .116),
                                    (k*.097, .022, -.079)],
                 [.019, .021, .009], .009, (0, .89, .456))
            fold(b, (base, edge), [(k*.137, .018, .111), (k*.068, .026, .041),
                                   (0, .023, -.064)],
                 [.018, .032, .011], .011, (0, 1, 0))
        b.fan(gem, [(-.053, .027, .079), (0, .026, .138), (.053, .027, .079),
                    (0, .028, -.033)], (0, .052, .06))
        for j in (-1, 0, 1):
            x = .092*j
            reach = {2: .41, 4: .299, 9: .48}[w]-.042*abs(j)
            radius = {2: .041, 4: .046, 9: .03}[w]
            steel = {2: gem, 4: 0xFBFDFF, 9: 0xC492FF}[w]
            arch = {2: .239, 4: .216, 9: .253}[w]
            point = {2: .154, 4: .094, 9: .237}[w]
            spindle(b, (brass, base, steel, edge),
                    [(x, -.058, .16), (x, -.106, .175), (x*1.09, -.15, .19),
                     (x*1.27, -reach*.74, arch), (x*1.41, -reach, point)],
                    [radius*.61, radius, radius*.78, radius*.51, 0], 5, (0, 0, 1))
            b.jewel(edge, (x, -.093, .172+radius), .019, .037, .009)
    elif w in (3, 7, 16):
        for j in (-1, 0, 1):
            plume(b, (0, -.082, .183), (j*.082, -.016-.013*abs(j), .166),
                  .024, front, edge if w != 16 else brass, .009)
        cut_stone(b, (0, -.074, .184), .029, .033, .012, brass, gem)
    elif w in (6, 8, 10, 11, 12, 13, 14):
        # Wide miniature of the spirit's own emblem; the downward cant of
        # these hands hides most of the forearm at a 70 degree camera FOV.
        badge(b, w, 0, -.06, .183, .056)
    else:
        cut_stone(b, (0, -.059, .18), .037, .048, .015, brass, gem)
        for j in (-1, 0, 1):
            x = j*.071
            b.jewel(front, (x, y+.018+.017*abs(j), .172), .019, .023, .007)
        if w == 1:
            for k in SIDES:
                plate(b, [(k*.034, -.016, .174), (k*.081, -.02, .175),
                          (k*.058, -.073, .183), (k*.037, -.084, .18)], (brass, face), .012)


def streamer(b, w, s):
    base, face, edge, brass, gem = swatches[w-1]
    reach = {1: .39, 5: .61, 7: .52, 10: .46, 12: .63, 13: .51, 14: .43,
             15: .34, 16: .32}[w]
    end = (s*.159, -reach, -.273)
    curve = [(0, 0, 0), (s*.073, -reach*.33, -.083), (s*.037, -reach*.72, -.19), end]
    fold(b, (face, base), curve, [.048, .069, .053, 0], .018, (0, 0, -1))
    fold(b, (brass, edge), [(s*.024, -.01, -.008), (s*.111, -reach*.33, -.099),
                            (s*.071, -reach*.72, -.204), end], [.006, .009, .008, 0],
         .006, (0, 0, -1))
    cut_stone(b, (s*.059, -reach*.341, -.114), .021, .047, .011, brass, gem, -1)
    if w in (5, 7, 13, 14):
        plume(b, (s*.051, -.131, -.107), (s*.264, -.354, -.248), .052, face, edge, -.028, .062)


def anklet(b, w, s):
    """Open inner ankle. At rest adjacent 4 px legs already meet on the
    player centreline, so there is no continuous ring around the shin.
    """
    base, face, edge, brass, gem = swatches[w-1]
    heavy = w in (1, 2, 4, 5, 6, 8, 11)
    for k in SIDES:
        fold(b, (base, brass), [(-s*.091, -.215, k*.149), (s*.036, -.186, k*.157),
                                (s*.134, -.153, k*.148)], [.013, .031, .043], .011, (0, 0, k))
        fold(b, (face, brass), [(s*.124, -.149, k*.15), (s*.157, -.162, k*.118),
                                (s*.154, -.186, 0)], [.041, .041, .021], .01, (s, 0, 0))
    if heavy:
        plate(b, [(-s*.081, -.033, .149), (s*.041, .001, .156), (s*.138, -.038, .15),
                  (s*.116, -.144, .163), (0, -.214, .177)], (brass, edge if w == 4 else base), .021)
        fold(b, (face, edge), [(s*.139, -.048, .154), (s*.064, -.115, .192),
                                (s*.003, -.197, .184)], [.016, .022, 0])
        b.jewel(gem, (s*.027, -.051, .179), .023, .039, .013)
    elif w in (3, 7, 9, 10, 14):
        plume(b, (s*.144, -.195, -.033), (s*.215, -.032, -.241), .054, face, edge, .018, s*.041)
    else:
        b.jewel(gem, (s*.047, -.181, .175), .028, .044, .017)
