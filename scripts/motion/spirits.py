"""Bake the sixteen spirit outfits. Sockets use PlayerBones metres, +Y up,
+Z forward. Animation on named child joints is supplied by MartialRig.equip.
"""
from math import cos, pi, sin, tau
from sculpt import (GOLD, INK, PALE, WHITE, Rig, add, blend, mul, offset,
                    tint)
from spirit_ornaments import (SIDES, anklet, badge, cuirass, cut_stone, fillet, fold,
                              gauntlet, plate, plume, shoulder, spindle,
                              streamer, swatches, vambrace)


def weapon_axis(b):
    # Preserve the authored edge roll about the solver's local +Z axis.
    b.faces = [(c, *((x, z, y) for x, y, z in tri)) for c, *tri in b.faces]


def handle(b, w):
    base, face, edge, brass, gem = swatches[w-1]
    maul = w == 1
    r = .048 if maul else .035
    y = -.33 if maul else -.245
    top = .63 if maul else .19
    b.layers([brass, base, INK, face, brass, base],
             [(y-.054, .011, .011), (y+.008, r*1.48, r*1.48), (y+.029, r*1.29, r*1.29),
              (y+.038, r, r), (.103, r, r), (.129, r*1.17, r*1.17), (top, r, r)], 8, off=0)
    # Woven grip. A single helix avoids stacked cylinders with buried end caps.
    for strand in SIDES:
        pts = []
        for j in range(33):
            a = j*tau/8
            t = y+.038+(.103-y-.038)*(j/32)
            u = strand*(r+.002)
            pts.append(((u*cos(a), t, u*sin(a)), (u*cos(a), t-.019, u*sin(a))))
        for a, c in zip(pts, pts[1:]):
            b.quad(face if strand == -1 else brass, a[0], a[1], c[1], c[0])
    for k in SIDES:
        cut_stone(b, (0, y-.003, k*(r*1.28)), r*.58, .036, .017, brass, gem, k)
    if maul:
        b.layers([brass, face, base, brass, face],
                 [(.36, .048, .048), (.39, .065, .065), (.423, .059, .059),
                  (.569, .081, .081), (.628, .101, .101), (.738, .122, .111)], 8, off=0)
        for k in SIDES:
            fold(b, (brass, edge), [(0, .143, k*.05), (0, .249, k*.054), (0, .36, k*.048)],
                 [0, .012, 0], .008, (0, 0, k))


def sky_hammer(b):
    """Octagonal forged head, stepped dies, copper hoops and sunken furnace."""
    base, face, edge, brass, gem = swatches[0]
    center = .88
    # The flat front takes the emblem. Leave bevels around the two striking
    # faces and keep the crest below GripSolver's 1.14 m head limit.
    for s in SIDES:
        rows = []
        for x, h, d in [(0, .21, .184), (.218, .186, .171), (.235, .209, .191),
                        (.272, .209, .191), (.3, .178, .156), (.373, .17, .146),
                        (.395, .197, .165), (.448, .197, .165), (.482, .17, .136)]:
            rows.append([(s*x, center+h*y, d*z) for y, z in
                         ((.66, 1), (1, .65), (1, -.65), (.66, -1),
                          (-.66, -1), (-1, -.65), (-1, .65), (-.66, 1))])
        metals = [base, face, brass, edge, base, brass, face, 0x9F8791]
        for j, (a, c) in enumerate(zip(rows, rows[1:])):
            for i in range(8):
                k = (i+1) % 8
                b.quad(tint(metals[j], 1.28 if i % 2 == 0 else .94), a[i], a[k], c[k], c[i])
        b.fan(0x52485A, rows[-1], (s*.492, center, 0))
        # Cold-steel striking face with a four-point forged star.
        for j in range(4):
            a = j*pi/2
            def spoke(h, t):
                return (s*(.499-.006*h), center+h*.131*cos(a)-t*sin(a), h*.119*sin(a)+t*cos(a))
            b.tri(face, spoke(0, 0), spoke(.35, .045), spoke(1, 0))
            b.tri(brass, spoke(0, 0), spoke(1, 0), spoke(.35, -.045))
        for k in SIDES:
            # Hot channels continue into the rim. The central stone is visible
            # from either side during the hammer's return swing.
            fold(b, (edge, brass), [(s*.103, center+.051, k*.188),
                                    (s*.182, center+.114, k*.184),
                                    (s*.22, center+.096, k*.174)], [0, .025, .014], .01, (0, 0, k))
            fold(b, (gem, brass), [(s*.297, center+.12, k*.167), (s*.338, center, k*.163),
                                    (s*.376, center-.108, k*.155)],
                 [.009, .016, .008], .009, (0, 0, k))
            for v in SIDES:
                b.jewel(edge, (s*.252, center+v*.078, k*.197), .016, .024, k*.011)
        # Annular casting, sloping facets and a recessed pin.
        b.layers([face, brass, base, gem], [(s*z, r, r, 0, center) for z, r in
                  ((.163, .161), (.189, .179), (.204, .166), (.219, .148), (.22, .125))],
                 8, 'z')
        badge(b, 1, 0, center, s*.223, .144, s)
        fold(b, (brass, edge), [(0, 1.109, 0), (s*.114, 1.103, 0), (s*.219, 1.068, 0)],
             [.055, .081, .035], .014, (0, 1, 0))
    b.layers([base, brass, gem], [(1.08, .118, .105), (1.113, .11, .09),
                                 (1.13, .066, .047), (1.14, .025, .023)], 8)
    # Weighted die on the outer side. The short poll leaves room to look
    # past the hammer during a two-handed guard; the haft stays on axis.
    b.faces = [(c, *((x*.95-.044, y, z*.95) for x, y, z in tri)) for c, *tri in b.faces]
    handle(b, 1)
    for k in SIDES:
        # Splayed braces carry the offset striking die back into the ferrule.
        spindle(b, (brass, face, brass), [(-.039, .526, k*.034), (-.114, .608, k*.053),
                (-.243, .646, k*.061), (-.306, .721, k*.069)], [.031, .028, .043, .063], 5)
    weapon_axis(b)


def sword(b, w):
    """Fullered double bevels. Seven inlaid points on the jian, a solar
    flame with an ivory, winged guard on the shorter angel blade.
    """
    base, face, edge, brass, gem = swatches[w-1]
    handle(b, w)
    jian = w == 5
    tip = 1.57 if jian else 1.23
    stations = ([(.17, .061, .04), (.294, .087, .039), (1.236, .061, .029),
                 (1.35, .052, .021), (tip, 0, 0)] if jian else
                [(.18, .059, .04), (.342, .093, .037), (.66, .062, .029),
                 (.856, .074, .023), (tip, 0, 0)])
    for k in SIDES:
        for s in SIDES:
            rows = [[(s*x*u, y, k*d*v) for u, v in
                     ((0, .91), (.257, 1), (.36, 1.017), (.811, .32), (1, 0))]
                    for y, x, d in stations]
            metal = (0x659CD7 if jian else 0xFFCD69) if s*k > 0 else (0x3973A9 if jian else 0xDE8F32)
            tones = (base, gem if jian else edge, metal, edge)
            for j, (a, c) in enumerate(zip(rows, rows[1:])):
                for i, color in enumerate(tones):
                    if j == len(rows)-2 and i == 2:
                        color = blend(color, WHITE, .38)
                    b.quad(color, a[i], a[i+1], c[i+1], c[i])
            # Swept quillons, open at the ends. A front lip and its reverse
            # are connected at the outer edge, so the guard reads in profile.
            outline = [(0, .181, .036), (.093, .165, .041), (.166, .228, .023),
                       (.229, .335, .004), (.127, .248, .024), (.051, .238, .034)]
            if not jian:
                outline = [(0, .159, .039), (.109, .142, .033), (.202, .185, .022),
                           (.268, .317, .004), (.144, .262, .025), (.056, .247, .034)]
            rim = [(s*x, y, k*z) for x, y, z in outline]
            # Split the bent outline at the elbow rather than fanning over
            # the open space between the turned-up tips and the blade.
            plate(b, [rim[i] for i in (0, 1, 4, 5)], (brass, base), .028, .72, k)
            plate(b, [rim[i] for i in (1, 2, 3, 4)], (edge, face), .018, .73, k)
            if k == 1:
                for i in range(len(outline)):
                    a, c = rim[i-1], rim[i]
                    b.quad(brass, a, c, (c[0], c[1], -c[2]), (a[0], a[1], -a[2]))
            if jian:
                fold(b, (edge, brass), [(s*.013, .141, k*.069), (s*.119, .258, k*.049),
                                        (s*.16, .351, k*.014)], [.013, .013, 0], .008, (0, 0, k))
                b.jewel(edge, (s*.115, .212, k*.058), .014, .023, .009*k)
                fold(b, (brass, edge), [(s*.062, .298, k*.019), (s*.038, .388, k*.034),
                                        (s*.043, .471, k*.029), (s*.029, .643, k*.034)],
                     [0, .005, .004, 0], .004, (0, 0, k))
            else:
                for j in range(3):
                    plume(b, (s*.06, .19, k*.041), (s*(.156+.062*j), .498-.081*j, k*.018),
                          .041, edge, brass, k*.026, s*.014)
        if jian:
            for j in range(7):
                y = .338+j*.121
                depth = .041-.0012*j
                b.jewel(brass if j % 2 else edge, (0, y, k*depth), .016, .043, k*.007)
                if j in (0, 3, 6):
                    b.jewel(gem, (0, y, k*(depth+.007)), .035, .008, k*.004)
            b.tri(edge, (-.013, 1.295, .028*k), (.013, 1.295, .028*k), (0, 1.495, k*.009))
        else:
            b.ring(brass, (0, .227, k*.064), .098, .015, 12)
            for s in SIDES:
                for j in range(3):
                    y = .379+.146*j
                    z = k*(.039-.004*j)
                    fold(b, (edge, brass), [(0, y, z), (s*.023, y+.048, z),
                                            (s*.028, y+.124, z-k*.006)],
                         [.004, .008, 0], .005, (0, 0, k))
        cut_stone(b, (0, .191, k*.071), .064, .112, .034, brass, gem, k)
    b.layers([brass, base, brass], [(.125, .056, .054), (.16, .078, .072),
                                    (.201, .073, .074), (.248, .051, .051)], 8, off=0)
    weapon_axis(b)


def diadem(b, w):
    base, face, edge, brass, gem = swatches[w-1]
    for s in SIDES:
        fold(b, (face, brass), [(0, .43, .296), (s*.168, .481, .29), (s*.269, .457, .287),
                                (s*.292, .439, .205)], [.027, .037, .024, .019], .012)
        fold(b, (base, brass), [(s*.288, .429, .259), (s*.296, .469, .039),
                                (s*.293, .439, -.192)], [.023, .033, .027], .012, (s, 0, 0))
        b.jewel(edge, (s*.153, .467, .312), .017, .029, .008)
    cut_stone(b, (0, .444, .311), .047, .073, .018, brass, gem)


def flight(r, chest, head, w):
    angel = w == 6
    base, face, edge, brass, gem = swatches[w-1]
    diadem(head, w)
    if angel:
        halo = r.bone('orbitSun', head, (0, .678, 0))
        halo.ring(brass, (0, 0, 0), .392, .026, 24, False)
        halo.ring(edge, (0, .012, 0), .338, .008, 24, False)
        for i in range(24):
            a, c = tau*i/24, tau*(i+1)/24
            halo.quad(brass if i % 2 else edge,
                      (.392*cos(a), 0, .392*sin(a)), (.392*cos(c), 0, .392*sin(c)),
                      (.392*cos(c), -.014, .392*sin(c)), (.392*cos(a), -.014, .392*sin(a)))
        for i in range(12):
            a = tau*i/12
            def point(rad, y):
                return (rad*cos(a), y, rad*sin(a))
            halo.quad(edge, point(.392, 0), point(.366, 0), point(.366, -.021), point(.392, -.021))
            halo.jewel(gem if i % 2 else edge, point(.387, 0), .021, .038 if i % 2 else .071, .024)
            if i % 2 == 0:
                fold(halo, (brass, edge), [point(.32, .012), point(.38, .018), point(.473, .066)],
                     [0, .027, 0], .017, (0, 1, 0))
    for s in SIDES:
        if angel:
            for i in range(3):
                plume(head, (s*.254, .404, .255), (s*(.33+i*.028), .638-i*.073, .038-i*.106),
                      .052, edge, brass, .02)
        else:
            for i in range(3):
                plume(head, (s*(.084+.069*i), .48, .139),
                      (s*(.147+.104*i), .857-.109*i, -.189-i*.093),
                      .073, (face, brass, base)[i], edge, .051, s*.042)
            tail = r.bone('ribbonFire'+str(s), chest, (s*.092, .123, -.178))
            for i in range(4):
                start = (s*.018*i, 0, 0)
                end = (s*(.162+i*.171), -.711+i*.124, -.523-i*.107)
                plume(tail, start, end, .104, (base, brass, face, base)[i], edge, -.052, s*.087)
                plume(tail, start, mul(end, .79), .058, face, brass, -.064, s*.073)
        for layer in range(3 if angel else 1):
            wing = r.bone('wing%d_%d' % (s, layer), chest,
                          (s*.141, .618-layer*.176, -.231-layer*.058))
            length = (1.14, 1.016, .869)[layer] if angel else 1.3
            # Each layer has independent primaries, a scalloped row of coverts
            # and a spar. Cut air gaps between the three pairs of angel wings.
            count = 8 if angel else 13
            def end(t):
                if angel:
                    y = (.993, .262, -.251)[layer]-(.612, .352, .466)[layer]*t
                    x = length*(1-(.284, .41, .478)[layer]*t**1.4)
                else:
                    y = .974-1.267*t-.051*sin(3*pi*t)
                    x = length*(.91+.145*sin(pi*t)-.376*t)
                return (x, y, -.279-.187*t)
            def root(t):
                return (length*(.356-.317*t), (.274-.192*layer)*(1-t)-.084*t, -.083+.037*t)
            # Joining the roots closes the negative space left by the moving
            # shoulders. The two outer edges still taper into separate tips.
            a = root(.04)
            elbow = (length*.537, end(0)[1]*.633, -.144)
            spindle(wing, (base, face, brass), [(0, 0, 0), a, elbow, end(0)],
                    [.063, .048, .029, 0], 4 if angel else 5)
            for i in range(count):
                t = i/(count-1)
                start, tip = root(t), end(t)
                if angel:
                    color = (0xFFFCEB, 0xFFDE9D, 0xF4F5FF)[(i+layer) % 3]
                    width = .081
                else:
                    color = (0xFA4221, 0xFF8A2B, 0xB81A30, 0xEB4D1A)[i % 4]
                    width = .132
                plume(wing, start, tip, width, color, brass if angel else edge,
                      .057, .036 if angel else .069, not angel or i % 2 == 0)
                if not angel or i % 3 == 0:
                    # Recessed rear rib, visible from the following camera.
                    fold(wing, (brass, edge), [offset(start, z=-.034), add(mul(start, .57), mul(tip, .43)),
                                               offset(tip, z=-.002)],
                         [.026, .011, 0], .009, (0, 0, -1))
            for i in range(5 if angel else 8):
                t = i/(4 if angel else 7)
                target = add(mul(root(t), .54), mul(end(t), .46))
                plume(wing, (0, -.023*t, .021), offset(target, z=.07),
                      .081 if angel else .107, brass if i % 2 == 0 else face,
                      edge, .051, .014, not angel)
                if i % (3 if angel else 2) == 0:
                    plume(wing, (0, 0, -.027), offset(target, z=-.058),
                          .083 if angel else .119, edge if angel else face, brass,
                          -.041, .012, False)
            cut_stone(wing, (.191, .071-.056*layer, .115), .046, .076, .024, brass, gem)
            # Mirror the whole feather, not just its endpoints: the leading
            # edge and vane ordering must agree through a full wing stroke.
            if s < 0:
                wing.faces = [(c, *((-x, y, z) for x, y, z in reversed(tri))) for c, *tri in wing.faces]


def tail_chain(r, belly, w):
    base, face, edge, brass, gem = swatches[w-1]
    p = (0, .096, -.16)
    parent = belly
    for i in range(7):
        b = r.bone('tail%d' % i, parent, p)
        p = (.047*sin(i*.81), -.149+.042*i, -.159+.008*i)
        radius = {4: .071, 8: .108, 9: .059}[w]*(1.08-i*.113)
        color = edge if w == 4 else base
        band = base if w == 4 else face
        spindle(b, (color, band, color), [(0, 0, .021), mul(p, .64), mul(p, .91), p],
                [radius, radius*.957, radius*.88, radius*.85], 6)
        if w == 8:
            for s in SIDES:
                start = (s*radius*.55, radius*.75, 0)
                end = offset(p, x=s*radius*.35, y=radius*.82)
                fold(b, (brass, face), [start, offset(mul(p, .55), s*radius*.74, radius), end],
                     [radius*.22, radius*.37, 0], .015, (0, 1, 0))
        if i == 6:
            if w == 4:
                b.bulb(base, p, (.04, .057, .052), 5)
            elif w == 9:
                for s in SIDES:
                    plume(b, p, offset(p, .06*s, .141, -.102), .056, face, edge, .017)
            else:
                spindle(b, (brass, gem), [p, offset(p, y=.083, z=-.059), offset(p, y=.233, z=-.144)],
                        [.04, .063, 0], 6, (0, 0, 1))
        parent = b


def dragon(chest, head):
    base, face, edge, brass, gem = swatches[1]
    diadem(head, 2)
    for s in SIDES:
        root = (s*.222, .444, -.122)
        fork = (s*.346, .628, -.193)
        # Forked horns with dark ferrules and charged edges.
        spindle(head, (base, brass, face, gem, edge),
                [root, (s*.298, .524, -.143), (s*.309, .561, -.152), fork,
                 (s*.318, .811, -.343), (s*.408, .935, -.522)],
                [.09, .083, .084, .067, .038, 0], 7, (0, 0, 1))
        spindle(head, (face, gem, edge), [fork, (s*.422, .643, -.221), (s*.487, .708, -.283),
                                         (s*.498, .801, -.31)], [.044, .041, .026, 0], 5)
        for i in range(3):
            plume(head, (s*.283, .438-i*.077, .121), (s*(.414-.053*i), .544-i*.112, -.421),
                  .081, face if i % 2 else base, gem, .054, s*.031)
        for i in range(5):
            root = (s*(.093+i*.014), .61-i*.082, -.182)
            tip = offset(root, s*(.426-i*.063), .35-i*.081, -.356)
            plume(chest, root, tip, .091, base if i % 2 else face, edge, -.073, s*.044)
            cut_stone(chest, offset(root, z=-.082), .032, .047, .02, brass, gem, -1)


def cobra(chest, head):
    base, face, edge, brass, gem = swatches[7]
    diadem(head, 8)
    for s in SIDES:
        # Ribbed cobra hood standing behind the neck. The spectacle marks
        # are present on both sides and never touch the face.
        rim = [(s*x, y, z) for x, y, z in
               ((.062, .303, -.186), (.29, .454, -.242), (.479, .777, -.298),
                (.45, 1.047, -.32), (.281, 1.193, -.32), (.041, 1.148, -.313))]
        root = (s*.067, .486, -.22)
        inner = (s*.212, .79, -.431)
        for i, (a, c) in enumerate(zip(rim, rim[1:])):
            chest.tri(face if i % 2 else base, root, a, c)
            chest.tri(tint(face, 1.18) if i % 2 else base, inner, c, a)
            fold(chest, (brass, gem), [root, add(mul(root, .37), mul(c, .63)), c],
                 [.013, .021, .011], .012)
            fold(chest, (face, brass), [offset(inner, z=-.007),
                                        offset(add(mul(inner, .43), mul(c, .57)), z=-.009), c],
                 [.009, .019, .004], .011, (0, 0, -1))
        chest.tri(base, inner, rim[-1], rim[0])
        fold(chest, (brass, face), rim, [.016, .032, .039, .041, .033, .013])
        cut_stone(chest, (s*.323, .891, -.413), .086, .148, .029, brass, edge, -1)
        cut_stone(chest, (s*.323, .891, -.446), .038, .103, .023, base, gem, -1)
        cut_stone(chest, (s*.348, .887, -.266), .061, .126, .037, brass, gem)
        # Angular rear eyelid and sweeping lower stripe around each spectacle.
        fold(chest, (gem, brass), [(s*.177, .945, -.408), (s*.314, 1.091, -.392),
                                  (s*.46, 1.064, -.321)],
             [0, .032, .014], .012, (0, 0, -1))
        fold(chest, (base, brass), [(s*.244, .637, -.393), (s*.339, .72, -.395),
                                   (s*.455, .946, -.344)],
             [0, .044, .009], .019, (0, 0, -1))
        spindle(head, (base, face, PALE, WHITE),
                [(s*.257, .355, .128), (s*.303, .272, .212), (s*.31, .207, .275),
                 (s*.305, .093, .329), (s*.269, -.015, .353)], [.043, .057, .049, .029, 0], 6)
    for i in range(6):
        y = 1.147-i*.112
        z = -.359-.044*sin(i*pi/5)
        plate(chest, [(0, y+.043, z), (.126, y, z+.021), (0, y-.136, z-.002),
                      (-.126, y, z+.021)], (brass, base if i % 2 else face), .026, .83, -1)


def ears(head, w):
    base, face, edge, brass, gem = swatches[w-1]
    for s in SIDES:
        if w == 4:
            # Round, fur-lined ear, bracketed stripes and cheek tufts.
            head.layers([base, edge, base], [(-.122, .081, .086, s*.227, .512),
                        (-.051, .112, .127, s*.231, .518), (.034, .102, .113, s*.231, .516),
                        (.056, .077, .085, s*.231, .518)], 9, 'z')
            head.jewel(0xD99979, (s*.237, .54, .065), .048, .057, .014)
            for i in range(3):
                y = .439-i*.071
                fold(head, (base, INK), [(s*.279, y, -.254), (s*.291, y-.026, -.092),
                                        (s*.284, y-.038, .187-.026*i)],
                     [.019, .028, 0], .008, (s, 0, 0))
                plume(head, (s*.284, .297-.045*i, -.086), (s*.348, .261-.123*i, -.302),
                      .054, edge, face, .017)
        else:
            # Two faceted shells share their outer contour, avoiding doubled
            # flat ears. Rabbit tips curl backward, cat tips break into tufts.
            if w == 9:
                shape = [(.063, .485, .084), (.208, .683, .072), (.327, .83, -.047),
                         (.319, .569, .032), (.274, .46, .065)]
                center = (.227, .573, .149)
                fur = base
                plume(head, (s*.297, .614, .027), (s*.412, .726, -.156), .047, face, edge, .02)
            else:
                shape = [(.103, .477, .063), (.073, .786, .109), (.143, 1.048, .048),
                         (.24, 1.13, -.071), (.296, 1.04, -.097), (.27, .789, .04), (.20, .469, .035)]
                center = (.169, .797, .142)
                fur = edge
            loop = [(s*x, y, z) for x, y, z in shape]
            c = (s*center[0], center[1], center[2])
            front = [add(mul(p, .659), mul(c, .341)) for p in loop]
            for i, p in enumerate(loop):
                j = (i+1) % len(loop)
                head.quad(fur if i % 2 else tint(fur, .89), p, loop[j], front[j], front[i])
                head.tri(face if i % 2 else brass, front[i], front[j], c)
            head.fan(fur, loop[::-1], offset(c, z=-.241))
            if w == 16:
                for j in SIDES:
                    plume(head, (s*.184, .545, .124), (s*.184+j*.144, .619, .041),
                          .049, face, brass, .042)
            cut_stone(head, (s*.202, .53, .123), .038, .052, .018, brass, gem)
        if w != 16:
            fold(head, (base, brass), [(0, .47, .288), (s*.162, .446, .291), (s*.282, .489, .278)],
                 [.018, .013, .009])
    if w == 4:
        for i in range(3):
            head.jewel(base, (0, .486-i*.032, .294), .108-.021*i, .015, .013)
        head.jewel(brass, (0, .451, .31), .017, .066, .012)
    if w == 9:
        cut_stone(head, (0, .462, .304), .042, .07, .018, brass, gem)


def bunny_legs(shin, foot, s):
    base, face, edge, brass, gem = swatches[15]
    fillet(shin, [(-.242, .155, .154), (-.207, .165, .168), (-.078, .166, .164),
                  (-.036, .174, .175), (-.014, .155, .159)], [brass, base, face, edge], s)
    plate(shin, [(0, .049, .16), (s*.127, -.031, .176), (s*.098, -.137, .179),
                 (0, -.219, .178), (-s*.102, -.137, .179), (-s*.123, -.031, .176)],
          (brass, face), .023)
    badge(shin, 16, 0, -.078, .208, .088)
    for i in range(3):
        plume(shin, (s*.123, -.119, -.082), (s*(.226+i*.043), .135-i*.047, -.324-.031*i),
              .052, (face, edge, brass)[i], edge, .027, s*.044)
    # Leave the vanilla foot sole at -2/16. The contact solver grounds that plane.
    fillet(foot, [(-.12, .157, .172), (-.101, .167, .19), (-.03, .157, .17),
                  (-.005, .141, .154)], [base, face, brass], s)
    for k in SIDES:
        fold(foot, (edge, brass), [(k*.126, -.103, .192), (k*.069, -.05, .18), (0, -.028, .179)],
             [.013, .029, .019])
    cut_stone(foot, (0, -.064, .192), .044, .047, .02, brass, gem)


def spider(r, chest, head):
    base, face, edge, brass, gem = swatches[10]
    diadem(head, 11)
    for s in SIDES:
        for i in range(3):
            p = (s*(.073+.077*i), .476, .296)
            cut_stone(head, p, .027, .027+.007*i, .017, base, gem)
            plume(head, (s*(.087+.069*i), .49, .264), (s*(.131+.108*i), .591+i*.041, -.042),
                  .041, base, brass, .019)
        for j in range(4):
            leg = r.bone('wingSpider%d_%d' % (s, j), chest, (s*.136, .579-j*.125, -.18))
            hip = (s*(.403+j*.035), .457-j*.182, -.286)
            knee = (s*(.913-j*.017), .709-j*.386, -.34)
            claw = offset(knee, s*.082, -.529, .655)
            heel = offset(knee, s*.172, -.341, .318)
            # Flattened knees and hook tips keep all eight legs distinct in profile.
            spindle(leg, (base, face, base, brass, base, face, gem),
                    [(0, 0, 0), mul(hip, .7), hip, add(mul(hip, .148), mul(knee, .852)),
                     knee, add(mul(knee, .79), mul(heel, .21)), heel, claw],
                    [.072, .056, .063, .036, .057, .047, .029, 0], 5)
            cut_stone(leg, offset(hip, z=.054), .043, .078, .023, brass, gem)
            cut_stone(leg, offset(knee, z=-.046), .042, .069, .023, brass, gem, -1)
            fold(leg, (edge, brass), [offset(knee, z=.043), offset(heel, z=.042), claw],
                 [.014, .018, 0], .009)
            plume(leg, knee, offset(knee, s*.118, .138, -.021), .034, face, edge, .025, s*.019, False)


def veil(r, chest, head):
    base, face, edge, brass, gem = swatches[11]
    for s in SIDES:
        # Curved temple half-masks. Leave the skin's eyes and mouth exposed.
        plate(head, [(s*.214, .124, .287), (s*.184, .282, .286), (s*.224, .422, .287),
                     (s*.311, .498, .25), (s*.327, .292, .217)], (brass, base), .048)
        fold(head, (gem, edge), [(s*.189, .253, .306), (s*.244, .307, .322),
                                (s*.314, .388, .275)], [0, .016, 0])
        for j in range(2):
            plume(head, (s*.221, .383, .252), (s*(.299+.109*j), .694-j*.124, .129-j*.234),
                  .071, face, edge, .03, s*.058)
    # Stagger pivots on a shallow arc so adjacent strips do not lie on the
    # same plane even when neighbouring sways pass each other.
    for i in range(-5, 6):
        strip = r.bone('ribbonVeil'+str(i+5), chest, (i*.047, .681, -.231+.011*abs(i)))
        x = i*.052
        length = 1.205-.033*abs(i)-.072*(i % 2)
        pts = [(0, 0, 0), (x*.48, -.281, -.132), (x*.82, -.698, -.246),
               (x*1.29+.052*sin(i), -length, -.36-.055*(i % 2))]
        fold(strip, (base, face) if i % 2 else (face, base), pts, [.041, .061, .077, 0],
             .04, (0, 0, -1))
        fold(strip, (brass, face), [offset(p, z=-d) for p, d in zip(pts, (.044, .044, .044, .001))],
             [.009, .014, .009, 0], .006, (0, 0, -1))
        if i % 2 == 0:
            cut_stone(strip, offset(pts[1], z=-.056), .028, .071, .013, brass, gem, -1)
        if abs(i) == 5:
            plume(strip, pts[1], offset(pts[2], .055*i, .034, -.087), .047, face, gem, -.017)


def grass(r, chest, right, left):
    base, face, edge, brass, gem = swatches[6]
    for s in SIDES:
        spray = r.bone('leafMantle'+str(s), chest, (s*.137, .49, -.184))
        for i in range(4):
            plume(spray, (0, 0, 0), (s*(.117+i*.099), .521-.164*i, -.277-.051*i),
                  .096, face if i % 2 else base, edge, -.041, s*.096)
        plume(spray, (0, 0, 0), (s*.279, -.24, -.211), .081, brass, edge, -.032, s*.124)
    # Let the three tendrils spring from the same ferrule. The original primary
    # motion follows the elbow. Sweep outward instead of across the sight line.
    for j in range(3):
        vine = r.bone('leafTwist%d' % j, right, (0, -.195, .134))
        phase = j*tau/3
        pts = []
        for i in range(9):
            t = i/8
            a = 4.85*t+phase
            pts.append((.164*t+.135*sin(a)*t, -(.537+.036*j)*t,
                        .031+.15*sin(pi*t)+(.045+.088*cos(a))*t))
        spindle(vine, (base, brass, face), pts, [.037, .035, .031, .029, .027, .023, .019, .012, 0], 5)
        for i in (2, 4, 6):
            end = offset(pts[i], .134*sin(j+i)+.038, -.121, .074+.062*cos(i+j))
            plume(vine, pts[i], end, .046, face, edge, .021, .025)
        plume(vine, pts[6], offset(pts[-1], .067, -.138, .091), .057, brass, edge, .025, -.064)
    for j in range(5):
        p = ((j-2)*.031+.044, -.078, .154)
        plume(left, p, ((j-2)*.073+.048, -.216+.034*abs(j-2), .207), .03,
              face if j % 2 else brass, edge, .019, .021*sin(j))


def chrysanthemum(b):
    base, face, edge, brass, gem = swatches[9]
    b.layers([base, brass, face], [(-.056, .043, .043), (-.019, .093, .093),
                                   (.03, .146, .146), (.11, .054, .054)], 9)
    # Needle-like recurved petals and a dense core. A crease rises through
    # each petal. Progressively turn the outer ring farther down.
    for row, count in enumerate((17, 14, 11, 8)):
        for i in range(count):
            a = tau*(i+.37*row)/count
            r = .348-.062*row+.016*sin(tau*i/5)
            start = .02+row*.035
            h = .189+.03*row
            def p(d, y, bend=0):
                return (cos(a)*r*d-sin(a)*bend, y, sin(a)*r*d+cos(a)*bend)
            fold(b, ((face, brass, brass, edge)[row], edge),
                 [p(.14, start), p(.53, start+.019, .021), p(.92, h, .013),
                  p(1, h-.069+.03*row, -.014)],
                 [.013, .04-.003*row, .026-.002*row, 0], .018, (0, 1, 0))
            if row == 0 and i % 2 == 0:
                fold(b, (base, face), [p(.03, -.013), p(.52, -.017), p(.94, .057)],
                     [.016, .068, 0], .024, (0, -1, 0))
    for i in range(9):
        a = tau*i/9
        b.jewel(edge, (.062*cos(a), .224+.027*sin(a*3), .062*sin(a)), .018, .081, .017)
    b.bulb(gem, (0, .199, 0), (.064, .072, .064), 6)


def begonia(b):
    base, face, edge, brass, gem = swatches[13]
    b.layers([0x246D63, 0x72BE86, brass], [(-.049, .047, .047), (.001, .09, .09),
                                            (.024, .127, .127), (.072, .069, .069)], 9)
    # Each outer petal ends in a heart cleft. Nine raised gold stamens echo
    # that outline without repeating the chrysanthemum's radial needles.
    for layer, count in enumerate((9, 6, 4)):
        for i in range(count):
            a = tau*(i+.5*layer)/count
            r = .338-.071*layer
            w = .099-.018*layer
            h = .123+.055*layer
            def p(d, x, y):
                return (cos(a)*r*d-sin(a)*x*w, y, sin(a)*r*d+cos(a)*x*w)
            center = p(.62, 0, h*.51)
            for s in SIDES:
                rim = [p(.07, 0, .022*layer), p(.48, s*.73, h*.17), p(.808, s, h*.69),
                       p(1, s*.56, h), p(.894, 0, h*.79)]
                inner = [add(mul(q, .84), mul(center, .16)) for q in rim]
                for j in range(4):
                    b.quad(brass if j < 2 else edge, rim[j], rim[j+1], inner[j+1], inner[j])
                    b.tri((base, face, gem, brass)[j], inner[j], inner[j+1], center)
            if layer == 0 and i % 3 == 0:
                fold(b, (0x21846A, 0x71CEA8), [p(0, 0, -.012), p(.86, .83, -.018), p(1.15, 1.37, .038)],
                     [.013, .084, 0], .019, (0, -1, 0))
    for i in range(9):
        a = tau*i/9
        p = (.073*cos(a), .261+.019*sin(a*3), .073*sin(a))
        spindle(b, (GOLD,), [(0, .026, 0), p], [.006, .004], 4, (0, 0, 1))
        b.jewel(PALE, p, .02, .036, .019)
    b.jewel(edge, (0, .197, 0), .051, .106, .052)


GLASS = (0xEC4651, 0xFF8340, 0xFFCC45, 0x62E97D, 0x33E5DA, 0x6098FF, 0xB772FF)


def pagoda(b):
    base, face, edge, brass, gem = swatches[12]
    b.layers([base, brass, face, edge], [(-.06, .092, .092), (-.033, .151, .151),
             (-.021, .182, .182), (-.013, .169, .169), (0, .157, .157)], 8, off=0)
    for j, hue in enumerate(GLASS):
        y = j*.087
        r = .22-j*.017
        # Alternating mid-span and corner heights give the roof its upturned
        # profile; do not use flat, closed discs between neighbouring floors.
        def p(i, d, h):
            a = tau*i/8
            return (cos(a)*r*d, y+h, sin(a)*r*d)
        for i in range(8):
            k = (i+1) % 8
            h = .068 if i % 2 else .054
            n = .068 if k % 2 else .054
            b.quad(tint(hue, 1 if i % 2 else .8), p(i, .587, 0), p(k, .587, 0),
                   p(k, .587, .047), p(i, .587, .047))
            b.quad(base, p(i, .587, .047), p(k, .587, .047), p(k, 1, n-.009), p(i, 1, h-.009))
            b.quad(brass, p(i, 1, h-.009), p(k, 1, n-.009), p(k, 1, n), p(i, 1, h))
            b.quad(face if i % 2 else 0x326983, p(i, 1, h), p(k, 1, n),
                   p(k, .54, .087), p(i, .54, .087))
            b.quad(brass, p(i-.118, .601, .001), p(i+.118, .601, .001),
                   p(i+.099, .601, .049), p(i-.099, .601, .049))
            if i % 2:
                fold(b, (brass, edge), [p(i, .49, .087), p(i, .82, .081), p(i, 1.073, .087)],
                     [.007, .008, 0], .005, (0, 1, 0))
                b.jewel(edge if j % 2 else brass, p(i, 1, .043), .01, .021, .009)
    b.layers([brass, gem, brass, edge], [(.606, .063, .063), (.638, .047, .047),
             (.697, .024, .024), (.723, .035, .035), (.792, .006, .006)], 7)


def feast(b):
    base, face, edge, brass, gem = swatches[14]
    # Shallow foot, reflective basin and two pierced handles.
    b.layers([base, brass, 0x25575C, brass, edge], [(-.049, .119, .119), (-.029, .142, .142),
              (-.012, .207, .207), (.047, .257, .257), (.063, .253, .253), (.029, .222, .222)], 12)
    for s in SIDES:
        spindle(b, (brass, edge, brass), [(s*.229, .042, -.083), (s*.297, .074, -.06),
                (s*.297, .074, .06), (s*.229, .042, .083)], [.019, .013, .013, .019], 5)
        cut_stone(b, (0, .027, s*.244), .028, .033, .012, brass, gem, s)
    for i, casing in enumerate((0xA62A1D, 0xE06D34, 0xBB3E21)):
        x = (i-1)*.116
        def p(t):
            return (x-.024*t+.024*sin(t*pi), .095+.034*(i == 1)+.015*cos(t*pi), .194*t)
        spindle(b, (base, face, tint(casing, .83), casing, tint(casing, 1.12), face, base),
                [p(t) for t in (-1, -.88, -.68, -.29, .29, .68, .88, 1)],
                [.009, .044, .052, .055, .055, .052, .044, .009], 7)
        for k in SIDES:
            end = p(k)
            b.jewel(brass, end, .019, .019, .015)
            fold(b, (face, brass), [end, offset(end, z=k*.019), offset(end, z=k*.033)],
                 [.007, .02, .023], .019, (0, 1, 0))
        for j in (-1, 0, 1):
            o = p(j*.31)
            fold(b, (base, 0xFFAD5C), [offset(o, -.036, .039, -.018), offset(o, y=.056),
                                       offset(o, .033, .042, .019)], [.003, .011, .004], .004, (0, 1, 0))
    for i in range(7):
        a = tau*i/7
        def leaf(r, y):
            return (cos(a)*r, y, sin(a)*r)
        fold(b, (0x348354, gem), [leaf(.116, .04), leaf(.188, .067), leaf(.234, .127)],
             [.019, .044, 0], .019, (0, 1, 0))


def heirloom(chest, head, w):
    """Off-centre pins, garment fastenings and silhouette breaks for the
    unwinged costumes, visible while the left-hand relic is behind the body.
    """
    base, face, edge, brass, gem = swatches[w-1]
    if w == 1:
        for s in SIDES:
            fold(chest, (face, base), [(s*.222, .649, -.151), (s*.139, .407, -.19),
                                       (s*.164, .132, -.173)], [.022, .047, .032], .016, (0, 0, -1))
            for j in range(3):
                chest.jewel(brass, (s*(.148+.013*j), .381-j*.095, -.212+j*.006), .019, .018, -.012)
    elif w == 5:
        # Paired short mantle flaps below the collar, echoing the two quillons.
        for s in SIDES:
            plate(chest, [(s*.053, .662, -.182), (s*.223, .716, -.171), (s*.281, .608, -.212),
                          (s*.194, .285, -.291), (s*.121, .468, -.24)],
                  (brass, base), .026, .88, -1)
            fold(chest, (edge, face), [(s*.113, .58, -.23), (s*.188, .497, -.272),
                                       (s*.194, .289, -.301)], [.009, .031, 0], .016, (0, 0, -1))
            for i in range(3):
                chest.jewel(edge, (s*(.137+.043*i), .556+i*.038, -.265), .012, .032, -.009)
    elif w == 10:
        for s in SIDES:
            for i in range(6):
                plume(chest, (s*.071, .497, -.174),
                      (s*(.283+i*.046), .996-i*.092, -.308-i*.021),
                      .081, (face, brass, base)[i % 3], edge, -.045, s*.041)
            for i in range(3):
                plume(head, (s*.249, .421, .114), (s*(.297+i*.041), .653-i*.048, -.041-i*.079),
                      .046, brass, edge, .027, s*.023)
    elif w == 13:
        diadem(head, w)
        for i, color in enumerate(GLASS):
            x = (i-3)*.061
            y = .711-.024*abs(i-3)
            cut_stone(chest, (x, y, -.211), .029, .062, .019, brass, color, -1)
            cut_stone(chest, (x, .128+.008*abs(i-3), .184), .022, .034, .013, brass, color)
        for s in SIDES:
            fold(chest, (face, base), [(s*.245, .684, -.182), (s*.296, .489, -.229),
                                       (s*.167, .344, -.212)], [.017, .044, .012], .014, (0, 0, -1))
    elif w == 14:
        for j in range(2):
            x, y = (.273, .473) if j == 0 else (.33, .346)
            for i in range(5):
                a = tau*i/5
                plume(head, (x, y, .176), (x+.102*cos(a), y+.102*sin(a), .211),
                      .054, brass if i % 2 else face, edge, .036, .016, False)
            cut_stone(head, (x, y, .249), .037, .041, .021, GOLD, edge)
        for i in range(4):
            plume(chest, (0, .571, -.22), (.342-.216*i, .748-.069*i, -.319),
                  .093, brass if i % 2 else face, edge, -.039, .016)
    elif w == 15:
        # Cream apron, tied sash and a pair of crossed serving tools.
        plate(chest, [(-.139, .592, .151), (.139, .592, .151), (.192, .171, .149),
                      (-.192, .171, .149)], (brass, edge), .017)
        for s in SIDES:
            fold(chest, (face, base), [(0, .669, .158), (s*.158, .602, .184), (s*.207, .351, .183)],
                 [.019, .032, 0])
            spindle(chest, (base, brass), [(-s*.209, .173, -.192), (s*.135, .621, -.241),
                                           (s*.174, .673, -.25)], [.022, .013, .027], 5)
            if s == -1:
                chest.bulb(brass, (s*.192, .705, -.261), (.057, .081, .033), 6)
            else:
                for i in (-1, 0, 1):
                    spindle(chest, (edge,), [(.156+i*.023, .646, -.25), (.251+i*.031, .762, -.263)],
                            [.012, .006], 4)


def make(w):
    r = Rig('spirit_%02d' % w)
    joints = {}
    def pin(name):
        if name not in joints:
            joints[name] = r.bone(name, r.root, (0, 0, 0))
        return joints[name]

    chest = pin('chest')
    cuirass(chest, w)
    for s in SIDES:
        hand = 'R' if s < 0 else 'L'
        shoulder(pin('arm'+hand), w, s)
        vambrace(pin('wrist'+hand), w, s)
        gauntlet(pin('palm'+hand), w, s)
        if w in (1, 5, 7, 10, 12, 13, 14, 15, 16):
            streamer(r.bone('ribbon'+str(s), chest, (.159*s, .147, -.154)), w, s)
        if w == 16:
            bunny_legs(pin('shin'+hand), pin('shoe'+hand), s)
        else:
            anklet(pin('shin'+hand), w, s)

    if w == 1:
        sky_hammer(pin('weapon'))
    if w in (5, 6):
        sword(pin('weapon'), w)
    if w in (3, 6):
        flight(r, chest, pin('crest'), w)
    if w in (4, 8, 9):
        tail_chain(r, pin('belly'), w)
    if w in (4, 9, 16):
        ears(pin('crest'), w)
    if w == 16:
        pin('belly').bulb(swatches[15][2], (0, .076, -.202), (.116, .114, .119), 8)
    if w == 2:
        dragon(chest, pin('crest'))
    if w == 7:
        grass(r, chest, pin('wristR'), pin('palmL'))
    if w == 8:
        cobra(chest, pin('crest'))
    if w == 11:
        spider(r, chest, pin('crest'))
    if w == 12:
        veil(r, chest, pin('crest'))
    if w in (1, 5, 10, 13, 14, 15):
        heirloom(chest, pin('crest') if w in (10, 13, 14) else None, w)
    # Float nodes use a world-upright palm anchor and first-person scale from
    # MartialRig. Orbit only the central relic. The tray should remain level.
    if w in (10, 14):
        bloom = r.bone('floatbloom', pin('palmL'), (0, -.09, .28))
        (chrysanthemum if w == 10 else begonia)(r.bone('orbitCore', bloom, (.048, .166, .031)))
    if w == 13:
        altar = r.bone('floatAltar', pin('palmL'), (0, -.11, .37))
        pagoda(r.bone('orbitChime', altar, (.051, .143, .031)))
    if w == 15:
        tray = r.bone('floatplate', pin('palmL'), (0, -.09, .31))
        feast(r.bone('banquet', tray, (.073, .163, .017)))
    return r


if __name__ == '__main__':
    size = 0
    for i in range(1, 17):
        model = make(i)
        size += model.encode()
        print(model.key, len(model.parts), 'bones', sum(len(p.faces) for p in model.parts), 'triangles')
    print('Equipment bytes', size)
