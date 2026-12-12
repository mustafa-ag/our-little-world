# Amman · the Citadel (amman, crafted 'amman') in the Cartoon look ("style B"): the Temple of Hercules (podium, three
# tall Corinthian columns with acanthus capitals, architrave, fallen drums and the giant stone hand), the Umayyad Palace
# (cross-shaped hall with arched portals under a big dome), the Byzantine church ruins, the Roman Theatre and the Odeon
# (stepped stone cavea matching the game's walkable tiers exactly, columned stage front), the great flagpole with
# a waving Jordanian flag, and every OSM building as a chunky white-limestone Amman house (flat roof with parapet, water
# tanks, satellite dishes and solar heaters, arched windows with coloured shutters and iron grilles) on its exact
# footprint and slope (y0 and h from prepareAmman). The hill, terraces and far jabals stay the game's own.
# Data: kit/europe_amman.json (tools/3d/kit/europe_data.py; landmark spots read from the running game).
import os, math, json, random, re
SCN = 'style_amman'
_kit = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
exec(compile(open(os.path.join(_kit, 'style_europe_lib.py')).read(), 'style_europe_lib.py', 'exec'))
D = json.load(open(os.path.join(KIT, 'europe_amman.json')))
random.seed(3)

M = dict(
    limeA=mat('limeA', (238, 226, 200), .8), limeB=mat('limeB', (246, 240, 226), .8), limeC=mat('limeC', (230, 210, 172), .8),
    limeD=mat('limeD', (240, 220, 204), .8), limeK=mat('limeK', (206, 188, 156), .85),
    stone=mat('stone', (222, 200, 158), .8), stoneD=mat('stoneD', (190, 166, 124), .85), stoneL=mat('stoneL', (240, 226, 196), .7),
    trim=mat('trim', (248, 244, 234), .5, coat=.15), glass=mat('glass', (38, 70, 104), .2, coat=.5, spec=.6),
    glassLit=mat('glassLit', (48, 78, 110), .2, coat=.5, spec=.6),
    shutG=mat('shutG', (40, 140, 110), .4, coat=.4), shutB=mat('shutB', (44, 110, 180), .4, coat=.4), shutT=mat('shutT', (190, 100, 60), .4, coat=.4),
    iron=mat('iron', (44, 44, 52), .4, coat=.3), tankW=mat('tankW', (240, 240, 236), .35, coat=.4), tankK=mat('tankK', (40, 42, 48), .35, coat=.4),
    dish=mat('dish', (236, 236, 240), .3, coat=.4), solar=mat('solar', (30, 60, 110), .1, coat=.8, spec=.8),
    dome=mat('dome', (150, 128, 100), .6, coat=.2), gold=mat('gold', (246, 196, 72), .25, spec=.9, metal=.35, coat=.4),
    pole=mat('pole', (236, 238, 242), .3, coat=.5, metal=.2),
    fBlack=mat('fBlack', (24, 24, 28), .6, sheen=.3), fWhite=mat('fWhite', (250, 250, 250), .6, sheen=.3),
    fGreen=mat('fGreen', (0, 140, 70), .6, sheen=.3), fRed=mat('fRed', (214, 20, 40), .6, sheen=.3),
    pave=mat('pave', (220, 206, 176), .9), asph=mat('asph', (70, 74, 84), .9),
)
LIMES = ['limeA', 'limeB', 'limeB', 'limeC', 'limeA', 'limeD']
SHUT = ['shutG', 'shutB', 'shutT', 'shutG']


# ---------------- instanced parts ----------------
def arch_pts(w, h, n=5):
    """a round-headed opening, bottom at y 0: straight sides up to h - w/2, then a half circle"""
    r = w / 2
    pts = [(-r, 0), (r, 0)]
    for i in range(n + 1):
        a = i / n * pi
        pts.append((r * cos(a), h - r + r * sin(a)))
    return pts


A_IN = arch_pts(1.0, 1.9, 4)
A_OUT = [(x * 1.28, y * 1.07 - .06) for x, y in A_IN]
fv, ff = frame2d(A_OUT, A_IN, .12)
ff = [f for k, f in enumerate(ff) if k % 3 != 1]          # no outer sides (against the wall)
V, F = rbox(1.5, .12, .3, 0, 1)
make_proto('awin', M['trim'], [(fv, ff), (xf(V, (0, -.18, .15)), F)])
make_proto('aglass', M['glass'], [([(x, y, .02) for x, y in A_IN], [tuple(range(len(A_IN)))])])
make_proto('aglassL', M['glassLit'], [([(x, y, .02) for x, y in A_IN], [tuple(range(len(A_IN)))])])
for c in SHUT:  # a pair of open louvred shutters beside the window
    P = []
    for sx in (-1, 1):
        V, F = rbox(.5, 1.5, .05, 0, 1)
        P.append((xf(V, (sx * .95, .15, .06)), F))
    make_proto('shut_' + c, M[c], P)
P = []                                   # a small iron balcony grille under some windows
V, F = rbox(1.6, .06, .5, 0, 1)
P.append((xf(V, (0, -.1, .25)), F))
for k in range(6):
    V, F = rbox(.04, .9, .04, 0, 1)
    P.append((xf(V, (-.7 + k * .28, -.1, .48)), F))
V, F = rbox(1.6, .05, .05, 0, 1)
P.append((xf(V, (0, .78, .48)), F))
make_proto('grille', M['iron'], P)
D_IN = arch_pts(1.3, 2.5)
for c in SHUT:
    make_proto('adoor_' + c, M[c], [([(x, y, .04) for x, y in D_IN], [tuple(range(len(D_IN)))])])
fv, ff = frame2d([(x * 1.25, y * 1.06) for x, y in D_IN], D_IN, .15)
make_proto('adoor_fr', M['trim'], [(fv, ff)])
# roof things: water tanks (white or black), satellite dishes, solar heaters
make_proto('tankW', M['tankW'], [lathe([(0, 0), (.62, 0), (.66, .08), (.66, 1.3), (.6, 1.4), (.3, 1.48), (.32, 1.6), (0, 1.6)], 10)])
make_proto('tankK', M['tankK'], [lathe([(0, 0), (.55, 0), (.58, .08), (.58, 1.1), (.5, 1.2), (.26, 1.26), (.28, 1.38), (0, 1.38)], 10)])
P = [lathe([(0, 0), (.06, 0), (.05, .9), (0, .9)], 5)]
V, F = lathe([(0, 0), (.22, .02), (.45, .1), (.55, .18), (.52, .2), (.2, .08), (0, .06)], 10)
P.append((xf(V, (0, 1.0, 0), pitch=-1.0), F))
make_proto('dishp', M['dish'], P)
P = []
V, F = rbox(1.2, .05, 1.8, 0, 1)
P.append((xf(V, (0, .3, 0), pitch=-.6), F))
make_proto('solar', M['solar'], P)
make_proto('solart', M['tankW'], [(xf(tube([(-.7, 0, 0), (.7, 0, 0)], .25, 8, True)[0], (0, 1.1, .7)), tube([(-.7, 0, 0), (.7, 0, 0)], .25, 8, True)[1])])


# ---------------- Amman houses on their footprints ----------------
WALL = Acc('am_wall')
ROOF = Acc('am_roof')
RINGS = []
GRID = {}
for _b in D['buildings']:
    _r = ccw([list(p) for p in _b['r']])
    _bb = (min(p[0] for p in _r), min(p[1] for p in _r), max(p[0] for p in _r), max(p[1] for p in _r))
    RINGS.append((_r, _bb))
    for gx in range(int(_bb[0] // 40), int(_bb[2] // 40) + 1):
        for gz in range(int(_bb[1] // 40), int(_bb[3] // 40) + 1):
            GRID.setdefault((gx, gz), []).append(len(RINGS) - 1)


def hidden_side(x, z):
    for k in GRID.get((int(x // 40), int(z // 40)), ()):
        r, bb = RINGS[k]
        if bb[0] <= x <= bb[2] and bb[1] <= z <= bb[3] and in_ring(x, z, r):
            return True
    return False


def amman_house(b, bi):
    r = clean_ring(b['r'])
    if len(r) < 3:
        return
    r = ccw(r)
    h, y0 = b['h'], b.get('y0', 0) or 0
    lm = M[LIMES[bi % len(LIMES)]]
    eds = list(edges_out(r))
    vis = [not (in_ring((e[0][0] + e[1][0]) / 2 + e[5] * 1.5, (e[0][1] + e[1][1]) / 2 + e[6] * 1.5, r) or
                hidden_side((e[0][0] + e[1][0]) / 2 + e[5] * 1.5, (e[0][1] + e[1][1]) / 2 + e[6] * 1.5)) for e in eds]
    mask = vis if len(vis) == len(r) else None
    base = y0 - (1.5 if y0 > .3 else .3)
    prism('w', r, base, y0 + h, lm, acc=WALL)
    band(r, base, y0 + .7, .12, M['limeK'], WALL, mask=mask)
    band(r, y0 + h - .25, y0 + h + .75, .12, M['stoneL'], WALL, mask=mask)          # parapet
    q = inset_ok(r, .3)
    if q is not None:
        ROOF.add(M['limeK'], [(x, y0 + h + .05, z) for x, z in q], [tuple(range(len(q)))])
    else:
        ROOF.add(M['limeK'], [(x, y0 + h + .05, z) for x, z in r], [tuple(range(len(r)))])
    # windows: arched, every 3.6 m, a floor every 3.3 m; shutters on some, a little balcony grille on others
    sc_ = SHUT[bi % len(SHUT)]
    floors = []
    y = y0 + 1.1
    while y + 2.2 < y0 + h - .4:
        floors.append(y)
        y += 3.3
    best, de = 0, None
    for ei, e in enumerate(eds):
        if vis[ei] and e[2] > best:
            best, de = e[2], ei
    for ei, (a, bb, L, ux, uz, nx, nz, yaw) in enumerate(eds):
        if L < 2.4 or not vis[ei]:
            continue
        n = max(1, int((L - 1.2) / 3.6))
        for i in range(n):
            t = (i + .5) * L / n
            x, z = a[0] + ux * t + nx * .01, a[1] + uz * t + nz * .01
            for fi, fy in enumerate(floors):
                if fi == 0 and ei == de and i == n // 2:
                    inst('adoor_fr', (x, y0, z), yaw)
                    inst('adoor_' + sc_, (x, y0, z), yaw)
                    continue
                inst('awin', (x, fy, z), yaw)
                inst('aglassL' if random.random() < .3 else 'aglass', (x, fy, z), yaw)
                k = (bi * 3 + i * 5 + fi * 7) % 6
                if k < 2:
                    inst('shut_' + sc_, (x, fy, z), yaw)
                elif k == 2 and fi > 0:
                    inst('grille', (x, fy, z), yaw)
    # roof clutter
    o = obb(r)
    A_ = abs(area2(r))
    nt = min(5, max(1, int(A_ / 70)))
    c, s = cos(o['ang']), sin(o['ang'])
    for k in range(nt):
        u = ((k + .5) / nt - .5) * o['W'] * .6
        v = (-.25 if k % 2 else .2) * o['D']
        px, pz = o['cx'] + u * c - v * s, o['cz'] + u * s + v * c
        if not in_ring(px, pz, r):
            continue
        kind = (bi + k) % 5
        if kind < 3:
            inst('tankW' if (bi + k) % 2 else 'tankK', (px, y0 + h + .05, pz), k)
        elif kind == 3:
            inst('dishp', (px, y0 + h + .05, pz), bi * .7 + k)
        else:
            inst('solar', (px, y0 + h + .05, pz), -o['ang'])
            inst('solart', (px, y0 + h + .05, pz), -o['ang'])


# ---------------- the Temple of Hercules ----------------
def acanthus_capital(A, x, y, z, r, m_leaf, m_top):
    """a Corinthian capital: two rings of curling leaves round a bell, volutes, a square abacus"""
    V, F = lathe([(r * .82, 0), (r * .86, r * .6), (r * 1.05, r * 1.25), (r * 1.15, r * 1.4), (0, r * 1.4)], 12)
    A.add(m_top, xf(V, (x, y, z)), F)
    for ring, (yy, L, lift) in enumerate(((.05, r * 1.0, .45), (.45, r * 1.05, .6))):
        for k in range(8):
            a = k / 8 * 2 * pi + ring * pi / 8
            V, F = leaf(L, r * .7, curl=.55, fold=.35, n=5, mw=2)
            # leaves stand up round the bell and curl outwards at the tips
            A.add(m_leaf, xf(V, (x + cos(a) * r * .82, y + yy * r * 1.4, z + sin(a) * r * .82), yaw=pi / 2 - a, pitch=-(pi / 2 - lift)), F)
    for k in range(4):
        a = k / 4 * 2 * pi + pi / 4
        pts = [(cos(t) * r * .25 * (1 - t / 9), sin(t) * r * .25 * (1 - t / 9)) for t in [i / 10 * 2 * pi for i in range(18)]]
        V, F = tube([(x + cos(a) * r * 1.05 + 0 * p[0], y + r * 1.15 + p[1], z + sin(a) * r * 1.05 + p[0]) for p in pts], r * .07, 5, True)
        A.add(m_top, V, F)
    V, F = rbox(r * 2.6, r * .3, r * 2.6, r * .06, 1)
    A.add(m_top, xf(V, (x, y + r * 1.4, z)), F)


def temple(c, ang, y0):
    rot = -ang + pi / 2
    A = Acc('temple')
    W = lambda V: xf(V, (c[0], y0, c[1]), rot)
    # podium 30 x 44 (the game's 3.2 m high platform), with steps at the front
    for k, (w, d, y) in enumerate(((31, 45, -.6), (30, 44, .9), (29.2, 43.2, 2.4))):
        V, F = rbox(w, 1.5 if k < 2 else .9, d, .2, 2)
        A.add(M['stoneD'] if k == 0 else M['stone'], W(xf(V, (0, y, 0))), F)
    V, F = rbox(29.6, .3, 43.6, .1, 1)
    A.add(M['stoneL'], W(xf(V, (0, 3.2, 0))), F)
    for k in range(5):
        V, F = rbox(14, .64, 1.0, .08, 1)
        A.add(M['stoneL'], W(xf(V, (0, -.6 + k * .64, -22.5 - (5 - k) * .9))), F)
    # three tall columns along the back (x -9, -3, 3 at z 19), fluted with entasis, on Attic bases
    for x in (-9, -3, 3):
        V, F = lathe([(1.5, 0), (1.5, .3), (1.3, .45), (1.38, .6), (1.18, .75)], 16)
        A.add(M['stoneL'], W(xf(V, (x, 3.2, 19))), F)
        prof = []
        for i in range(13):
            t = i / 12
            prof.append((1.15 * (1 - .14 * t * t), .75 + t * 11.5))
        V, F = lathe(prof, 20)
        # flutes: pull every other vertex column inwards
        V = [(vx * (.93 if (k % 20) % 2 else 1.0), vy, vz * (.93 if (k % 20) % 2 else 1.0)) for k, (vx, vy, vz) in enumerate(V)]
        A.add(M['stone'], W(xf(V, (x, 3.2, 19))), F)
        AA = Acc('_cap')
        acanthus_capital(AA, 0, 0, 0, 1.0, M['stoneL'], M['stoneL'])
        for m, (VV, FF) in [(p[0], (p[1], p[2])) for p in AA.parts.values()]:
            A.add(m, W(xf(VV, (x, 3.2 + 12.25, 19))), FF)
        AA.parts = {}
    # architrave and frieze on the two right-hand columns, broken off past the third
    V, F = rbox(9.6, 1.4, 3.2, .15, 2)
    A.add(M['stoneL'], W(xf(V, (-3.0, 17.15, 19))), F)
    V, F = rbox(9.0, .9, 3.0, .12, 2)
    A.add(M['stone'], W(xf(V, (-3.3, 18.55, 19))), F)
    V, F = rbox(9.8, .5, 3.6, .12, 2)
    A.add(M['stoneL'], W(xf(V, (-3.0, 19.45, 19))), F)
    # fallen drums and capitals on the platform
    for k, (x, z, yy) in enumerate(((7, 4, 0), (9.5, 7, 1), (-6, -6, 2), (-10, 6, 0), (5, -12, 1), (-2, 9, 2))):
        V, F = lathe([(1.12, 0), (1.15, .8), (1.12, 1.6)], 16)
        A.add(M['stone'] if k % 2 else M['stoneL'], W(xf(V, (x, 4.3, z), pitch=pi / 2, yaw=yy * 1.3)), F)
    # the giant stone hand (local 7, -2) and an elbow: chunky fingers with knuckles
    hx, hz = 7, -9
    V, F = rbox(3.0, 1.2, 2.6, .5, 3)
    A.add(M['stoneL'], W(xf(V, (hx, 3.2, hz), yaw=.3)), F)
    for k, (dx, L) in enumerate(((-1.05, 2.4), (-.35, 2.8), (.35, 2.7), (1.05, 2.2))):
        p0 = xf([(dx, 3.8, -1.2)], (hx, 0, hz), .3)[0]
        p1 = xf([(dx * 1.05, 4.1, -1.2 - L * .55)], (hx, 0, hz), .3)[0]
        p2 = xf([(dx * 1.1, 3.7, -1.2 - L)], (hx, 0, hz), .3)[0]
        V, F = tube([p0, p1, p2], [.38, .34, .3], 8, True)
        A.add(M['stoneL'], W(V), F)
    V, F = tube([xf([(1.6, 3.7, .2)], (hx, 0, hz), .3)[0], xf([(2.6, 4.0, -.8)], (hx, 0, hz), .3)[0]], [.45, .4], 8, True)
    A.add(M['stoneL'], W(V), F)
    V, F = rbox(2.2, 1.6, 4.2, .6, 3)
    A.add(M['stone'], W(xf(V, (hx + 4, 3.2, hz + 4), yaw=-.4)), F)
    A.done()


# ---------------- the Umayyad Palace: a cross-shaped hall under a dome ----------------
def umayyad(c, ang, y0):
    rot = -ang
    A = Acc('umay')
    W = lambda V: xf(V, (c[0], y0, c[1]), rot)
    for (sx, sz) in ((8.4, 25.4), (25.4, 8.4)):
        V, F = rbox(sx, 12, sz, .3, 2)
        A.add(M['stone'], W(xf(V, (0, -.5, 0))), F)
        V, F = rbox(sx + .5, .6, sz + .5, .15, 1)
        A.add(M['stoneL'], W(xf(V, (0, 11.4, 0))), F)
        V, F = rbox(sx + .6, 1.2, sz + .6, .2, 2)
        A.add(M['stoneD'], W(xf(V, (0, -.6, 0))), F)
    V, F = rbox(12.4, 15, 12.4, .3, 2)
    A.add(M['stoneL'], W(xf(V, (0, -.5, 0))), F)
    # the dome on a drum
    V, F = lathe([(5.4, 0), (5.4, 1.2), (5.8, 1.4), (5.8, 1.7)], 24)
    A.add(M['stoneL'], W(xf(V, (0, 14.5, 0))), F)
    prof = [(5.5 * cos(t), 5.2 * sin(t)) for t in [i / 10 * pi / 2 for i in range(11)]]
    V, F = lathe(prof, 28)
    A.add(M['dome'], W(xf(V, (0, 16.2, 0))), F)
    V, F = lathe([(0, 0), (.3, 0), (.2, .8), (0, 1.3)], 8)
    A.add(M['gold'], W(xf(V, (0, 21.3, 0))), F)
    # the four arched portals, blind niches along the arms
    for k in range(4):
        a = k * pi / 2
        R = lambda V: xf(V, (0, 0, 0), a)
        L_ = arch_pts(4.2, 7.5, 8)
        V, F = extrude2d(L_, .3)
        A.add(M['iron'], W(R(xf(V, (0, -.5, 12.75)))), F)
        V, F = frame2d([(x * 1.25, y * 1.08) for x, y in L_], L_, .5)
        A.add(M['stoneL'], W(R(xf(V, (0, -.5, 12.7)))), F)
        for sx in (-1, 1):
            for zz in (4.6, 8.4):
                L2 = arch_pts(1.3, 3.4, 5)
                V, F = extrude2d(L2, .2)
                A.add(M['stoneD'], W(R(xf(V, (sx * 4.2, 3.0, zz), yaw=sx * pi / 2))), F)
    A.done()


# ---------------- the Byzantine church: low walls, an apse and a few columns ----------------
def church(c, ang, y0):
    rot = ang
    A = Acc('church')
    W = lambda V: xf(V, (c[0], y0, c[1]), rot)
    for x, z, sx, sz, hh in ((0, -9, 14, .9, 1.6), (-6.6, 0, .9, 18, 2.2), (6.6, 0, .9, 18, 1.2), (0, 9, 6, .9, 2.6)):
        V, F = rbox(sx, hh, sz, .2, 2)
        A.add(M['stone'], W(xf(V, (x, -.3, z))), F)
    prof = [(7.0 * cos(t), 7.0 * sin(t)) for t in [i / 12 * pi for i in range(13)]]
    V = [(x, -.3, 9 + y * .7) for x, y in prof] + [(x, 2.0, 9 + y * .7) for x, y in prof]
    n = len(prof)
    F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    A.add(M['stoneD'], W(V), F)
    V, F = rbox(12.4, .15, 17.4, 0, 1)
    A.add(M['stoneL'], W(xf(V, (0, -.05, 0))), F)
    for k, z in enumerate((-6, -2, 2, 6)):
        for sx in (-1, 1):
            hh = (3.6, 2.2, 4.2, 1.4)[k] if sx > 0 else (2.0, 4.0, 1.8, 3.2)[k]
            V, F = lathe([(.55, 0), (.55, .3), (.42, .45), (.38, hh), (.5, hh + .15), (.5, hh + .4), (0, hh + .4)], 12)
            A.add(M['stoneL'], W(xf(V, (sx * 3.2, 0, z))), F)
    A.done()


# ---------------- the flag above the citadel ----------------
def jordan_flag(fx, fz, y0):
    A = Acc('flag')
    V, F = lathe([(1.2, 0), (1.2, .6), (.6, .8), (.5, 2.0), (.42, 2.2), (.3, 30), (.22, 52), (0, 52.2)], 10)
    A.add(M['pole'], xf(V, (fx, y0, fz)), F)
    V, F = rbox(3.6, 1.2, 3.6, .3, 2)
    A.add(M['stone'], xf(V, (fx, y0 - .3, fz)), F)
    V, F = lathe([(0, 0), (.5, .2), (.55, .6), (0, 1.2)], 12)
    A.add(M['gold'], xf(V, (fx, y0 + 52, fz)), F)
    Wf, Hf = 18.0, 9.0
    nu, nv = 24, 9
    wave = lambda u, v: (sin(u * .45 - 1.0) * 1.1 + sin(u * .9) * .3) * (u / Wf)
    droop = lambda u: -.6 * (u / Wf) ** 2

    def surf(pts, m, dz):
        """a flat shape in flag space (u along the flag, v up) laid on the waving surface"""
        Vv = [(u, y0 + 45 + v - Hf / 2 + droop(u), wave(u, v) + dz) for u, v in pts]
        return Vv

    def grid(u0, u1, v0, v1, m, dz):
        Vv, Ff = [], []
        cu = max(2, int((u1 - u0) / Wf * nu))
        for i in range(cu + 1):
            for j in range(2):
                u = u0 + (u1 - u0) * i / cu
                v = v0 if j == 0 else v1
                Vv.append((u, v))
        for i in range(cu):
            Ff.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        A.add(m, xf(surf(Vv, m, dz), (fx + .3, 0, fz), -.6, 0, 0) if False else [(fx + .3 + p[0] * cos(-.6) + p[2] * sin(-.6), p[1], fz - p[0] * sin(-.6) + p[2] * cos(-.6)) for p in surf(Vv, m, dz)], Ff)
    grid(0, Wf, Hf * 2 / 3, Hf, M['fBlack'], 0)
    grid(0, Wf, Hf / 3, Hf * 2 / 3, M['fWhite'], 0)
    grid(0, Wf, 0, Hf / 3, M['fGreen'], 0)
    # the red chevron at the hoist, a few strips so it follows the wave
    tri = []
    for i in range(8):
        u0, u1 = Wf / 2 * i / 8, Wf / 2 * (i + 1) / 8
        h0, h1 = Hf / 2 * (1 - i / 8), Hf / 2 * (1 - (i + 1) / 8)
        tri.append([(u0, Hf / 2 - h0), (u1, Hf / 2 - h1), (u1, Hf / 2 + h1), (u0, Hf / 2 + h0)])
    for q in tri:
        Vv = surf(q, M['fRed'], .04)
        A.add(M['fRed'], [(fx + .3 + p[0] * cos(-.6) + p[2] * sin(-.6), p[1], fz - p[0] * sin(-.6) + p[2] * cos(-.6)) for p in Vv], [(0, 1, 2, 3)])
    star = []
    for k in range(14):
        a = -pi / 2 + k * pi / 7
        rr = .55 if k % 2 else 1.25
        star.append((2.9 + cos(a) * rr, Hf / 2 + sin(a) * rr))
    Vv = surf([(2.9, Hf / 2)] + star, M['fWhite'], .08)
    Ff = [(0, 1 + k, 1 + (k + 1) % 14) for k in range(14)]
    A.add(M['fWhite'], [(fx + .3 + p[0] * cos(-.6) + p[2] * sin(-.6), p[1], fz - p[0] * sin(-.6) + p[2] * cos(-.6)) for p in Vv], Ff)
    for o in A.done(sharp=0):
        o['apart'] = 'am_flag_' + o.data.materials[0].name


# ---------------- the Roman Theatre and the Odeon ----------------
def theatre(c, rot, R, tiers, hh, cols=11):
    """the same stepped cavea as the game's walkable tiers (ammanTh), in local z < 0, and the stage at z > 0"""
    A = Acc('theatre')
    W = lambda V: xf(V, (c[0], 0, c[1]), rot)
    r0 = R * .22
    prof = [(r0, 0)]
    for k in range(tiers):
        r = r0 + (R - r0) * k / tiers
        y = hh * (k + 1) / tiers
        prof += [(r, y), (r + (R - r0) / tiers, y)]
    prof.append((R, 0))
    seg = 32
    V, F = [], []
    for i, (r, y) in enumerate(prof):
        for k in range(seg + 1):
            a = pi / 2 + pi * k / seg
            V.append((r * sin(a), y, r * cos(a)))
    for i in range(len(prof) - 1):
        for k in range(seg):
            a_, b_ = i * (seg + 1) + k, i * (seg + 1) + k + 1
            F.append((a_, b_, b_ + seg + 1, a_ + seg + 1))
    # treads light, risers darker: split faces by the profile step direction
    Ft = [f for j, f in enumerate(F) if (j // seg) % 2 == 1]
    Fr = [f for j, f in enumerate(F) if (j // seg) % 2 == 0]
    A.add(M['stoneL'], W(V), Ft)
    A.add(M['stone'], W(V), Fr)
    for k in range(6):                                            # stair aisles
        a = pi / 2 + pi * (k + .5) / 6
        for t in range(tiers):
            r = r0 + (R - r0) * (t + .5) / tiers
            y = hh * (t + .5) / tiers
            V, F = rbox(1.4, hh / tiers * .5, (R - r0) / tiers, 0, 1)
            A.add(M['stoneD'], W(xf(V, (r * sin(a), y + hh / tiers * .5 - .01, r * cos(a)), yaw=a)), F)
    for band_ in (.35, .7):                                       # the two walkways' parapets
        r = r0 + (R - r0) * band_
        V = []
        n = 32
        for k in range(n + 1):
            a = pi / 2 + pi * k / n
            V += [((r + .3) * sin(a), hh * band_ + .02, (r + .3) * cos(a)), ((r + .3) * sin(a), hh * band_ + 1.1, (r + .3) * cos(a))]
        F = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n)]
        A.add(M['stoneD'], W(V), F)
    V = [(0, .06, 0)] + [(r0 * sin(pi / 2 + pi * k / 24), .06, r0 * cos(pi / 2 + pi * k / 24)) for k in range(25)]
    A.add(M['pave'], W(V), [(0, k + 1, k + 2) for k in range(24)])
    V, F = rbox(R * 1.25, 1.2, 6, .2, 2)                         # stage
    A.add(M['stone'], W(xf(V, (0, 0, 3.5))), F)
    for k in range(cols):
        x = -R * .55 + k * R * 1.1 / (cols - 1)
        V, F = lathe([(.65, 0), (.65, .25), (.5, .4), (.46, 5.4), (.62, 5.7), (.62, 6.0), (0, 6.0)], 12)
        A.add(M['stoneL'], W(xf(V, (x, 1.2, 5.6))), F)
    V, F = rbox(R * 1.15, .9, 1.6, .15, 2)
    A.add(M['stoneL'], W(xf(V, (0, 7.2, 5.6))), F)
    A.done()


# ---------------- build ----------------
nb = 0
for bi, b in enumerate(D['buildings']):
    amman_house(b, bi)
    nb += 1
WALL.done(soft=('limeK', 'stoneL'))
ROOF.done()
if D.get('temple'):
    temple(D['temple']['c'], D['temple']['ang'], D['temple']['y'])
if D.get('umayyad'):
    umayyad(D['umayyad']['c'], D['umayyad']['ang'], D['umayyad']['y'])
if D.get('church'):
    church(D['church']['c'], D['church']['ang'], D['church']['y'])
if D.get('flag'):
    jordan_flag(D['flag'][0], D['flag'][1], D['flagY'])
if D.get('th'):
    T = D['th']
    theatre(T['c'], T['rot'], T['R'], T['tiers'], T['hh'])
if D.get('odeon'):
    theatre(D['odeon']['c'], D['odeon']['rot'], 22, 16, 10, 7)
ninst = flush_instances()

sun = setup_world(sun_rot=(40, 0, -150), sun_e=5.0, sky=(80, 160, 255), sky_s=.7, exposure=.3)
if globals().get('EXPORT'):
    result = export_glb(EXPORT)
    result.update({'buildings': nb})
else:
    from mathutils import Vector
    PG = Acc('pv')
    PG.add(M['pave'], [(-400, -.05, -400), (400, -.05, -400), (400, -.05, 400), (-400, -.05, 400)], [(0, 1, 2, 3)][::-1])
    PG.add(M['stoneD'], [(-260, 35.9, -150), (-60, 35.9, -150), (-60, 35.9, 140), (-260, 35.9, 140)], [(0, 1, 2, 3)])
    for o in PG.done():
        o['preview'] = 1
    sun.rotation_euler = G(-1, -1.3, -.6).to_track_quat('-Z', 'Y').to_euler()
    t = D['temple']['c']
    _rot = -D['temple']['ang'] + pi / 2
    _cam = xf([(-24, 8, 48), (-3, 10, 15)], (t[0], 36, t[1]), _rot)
    V_ = {'a': (_cam[0], _cam[1], 26),
          'b': ((D['th']['c'][0] - 60, 30, D['th']['c'][1] - 60), D['th']['c'][:1] + [5] + D['th']['c'][1:], 24),
          'c': ((-150, 70, 60), (-230, 36, -100), 26),
          'd': ((-120, 40, 60), (-103, 70, 88), 24)}
    done = []
    for k in globals().get('SHOTS', 'a'):
        loc, tgt, lens = V_[k]
        done.append(shoot('amman_fn_%s.png' % k, loc, tgt, lens))
    result = {'renders': done, 'buildings': nb, 'instances': ninst}
