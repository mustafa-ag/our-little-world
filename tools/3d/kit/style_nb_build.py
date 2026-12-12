# Building kit for the neighbourhood places (style B / Cartoon). exec()'d after style_nb_lib.py.
# Every generator works on a game footprint (the city json's building ring, the same ring the game uses for collision),
# so the cartoon buildings stand exactly where Juju already bumps into them.
#   villa(r, ...)  : two-storey family villa (hip roof in terracotta or a flat Arabic roof with parapet), framed windows
#                    with sills (and shutters on some), a proper front door with surround, steps and canopy, a balcony,
#                    AC unit, potted plants by the door.
#   block(r, h, ...): apartment block / tower: rounded corners, slab bands per floor, framed windows (near) or window
#                    strips between pilasters (far), stacked balconies, shopfronts with striped awnings at street level,
#                    a parapet and rooftop kit (AC, tanks, bulkhead), a crown on tall towers.
#   palm(), lamp(), bush(), tree(), car-free street props.
import random, math
from math import sin, cos, pi, atan2, hypot, floor, sqrt

# ---------------- palette ----------------
GLASS = mat('glass', (70, 150, 225), .06, coat=.9, spec=.8)
GLASSW = mat('glassW', (90, 165, 230), .06, coat=.9, spec=.8)  # these light up warm at night (the game swaps emissive)
TRIM = mat('trim', (255, 251, 244), .45, coat=.25)
FRAME = mat('frame', (255, 255, 255), .35, coat=.4)
SILL = mat('sill', (236, 226, 208), .6)
STONE = mat('stone', (214, 196, 168), .75)
DARK = mat('dark', (52, 58, 72), .45, coat=.2)
STEEL = mat('steel', (190, 200, 212), .3, metal=.6, spec=.7)
ROOFG = mat('roofg', (206, 204, 198), .85)  # flat roof membrane
WOOD = mat('wood', (170, 110, 64), .5, coat=.3)
WOODD = mat('woodD', (122, 78, 46), .5, coat=.3)
SOIL = mat('soil', (110, 76, 50), .95)
LEAF = mat('leaf', (70, 178, 74), .45, coat=.15)
LEAFD = mat('leafD', (40, 136, 62), .45, coat=.15)
LEAFY = mat('leafY', (150, 208, 70), .45, coat=.15)
PALM = mat('palm', (60, 170, 60), .45, coat=.15, sheen=.2)
PALMD = mat('palmD', (34, 128, 56), .45, coat=.15, sheen=.2)
TRUNK = mat('trunk', (176, 128, 84), .75)
TRUNKD = mat('trunkD', (140, 98, 64), .75)
COCO = mat('coco', (120, 86, 50), .5)
LAMP = mat('lamp', (255, 238, 190), .3, emit=4.0)  # lamp glass glows (more at night, set in the game)
POLE = mat('pole', (60, 76, 96), .35, coat=.4, metal=.2)
FLOWR = mat('flowR', (250, 70, 110), .5, sheen=.3)
FLOWY = mat('flowY', (255, 206, 60), .5, sheen=.3)
FLOWP = mat('flowP', (240, 120, 200), .5, sheen=.3)
FLOWW = mat('flowW', (255, 250, 244), .5, sheen=.3)
FLOWO = mat('flowO', (255, 140, 60), .5, sheen=.3)
POT = mat('pot', (226, 112, 70), .5, coat=.25)
POTW = mat('potW', (246, 240, 230), .4, coat=.3)
AC = mat('ac', (236, 238, 240), .4, coat=.2)
WATER = mat('water', (70, 190, 235), .03, coat=1.0, spec=.9)
RAIL = mat('rail', (150, 214, 240), .05, coat=.8, alpha=.45)
SIGN = mat('sign', (255, 255, 255), .3, emit=3.0)

WALLS = [mat('wall%d' % i, c, .8, coat=.05) for i, c in enumerate(
    [(255, 226, 180), (246, 204, 150), (255, 186, 150), (255, 222, 140), (250, 246, 236), (186, 228, 200), (255, 198, 190), (214, 200, 245)])]
ACCENTS = [mat('acc%d' % i, c, .45, coat=.35) for i, c in enumerate(
    [(232, 116, 74), (34, 178, 170), (250, 104, 104), (60, 140, 230), (255, 186, 40), (110, 190, 90), (150, 110, 220), (30, 90, 160)])]
ROOFS = [mat('roof%d' % i, c, .5, coat=.3) for i, c in enumerate([(226, 100, 62), (196, 78, 52), (238, 130, 76), (160, 84, 62)])]
SHUT = [mat('shut%d' % i, c, .5, coat=.3) for i, c in enumerate([(40, 160, 170), (60, 120, 210), (90, 170, 90), (230, 110, 80)])]
AWN = [(mat('awnA%d' % i, a, .7, sheen=.4), mat('awnB%d' % i, (255, 250, 240), .7, sheen=.4)) for i, a in enumerate(
    [(230, 70, 80), (30, 160, 170), (255, 170, 40), (60, 130, 220)])]


def hsh(*a):
    h = 2166136261
    for v in a:
        h = ((h ^ (int(v * 1000) & 0xffffffff)) * 16777619) & 0xffffffff
    return h / 4294967296.0


# ---------------- local frame on a wall ----------------
class Wall:
    """a wall line: point a, along u, outward n; w(s, y, c) -> game point at distance s along, height y, c out"""

    def __init__(self, a, u, n):
        self.a, self.u, self.n = a, u, n
        self.yaw = atan2(n[0], n[1])  # local +z of a box -> n

    def p(self, s, y, c=0.0):
        return (self.a[0] + self.u[0] * s + self.n[0] * c, y, self.a[1] + self.u[1] * s + self.n[1] * c)

    def box(self, m, s, y, c, sx, sy, sz, bev=.03, seg=1):
        x, yy, z = self.p(s, y, c)
        rbox(m, x, yy, z, sx, sy, sz, self.yaw, bev, seg)

    def quad(self, m, s0, s1, y0, y1, c):
        P = [self.p(s0, y0, c), self.p(s1, y0, c), self.p(s1, y1, c), self.p(s0, y1, c)]
        face(m, P, (self.n[0], 0, self.n[1]))


def frame_flat(W, m, s, y0, w, h, t=.13, d=.05):
    n3 = (W.n[0], 0, W.n[1])
    o = [(s - w / 2 - t, y0 - t * .3), (s + w / 2 + t, y0 - t * .3), (s + w / 2 + t, y0 + h + t), (s - w / 2 - t, y0 + h + t)]
    i = [(s - w / 2, y0), (s + w / 2, y0), (s + w / 2, y0 + h), (s - w / 2, y0 + h)]
    for k in range(4):
        j = (k + 1) % 4
        face(m, [W.p(o[k][0], o[k][1], d), W.p(o[j][0], o[j][1], d), W.p(i[j][0], i[j][1], d), W.p(i[k][0], i[k][1], d)], n3)


def frame_ring(W, m, s, y0, w, h, t=.13, d=.1, gd=.03, reveal=False):
    """a picture-frame window surround around the opening (s centre, y0 bottom, w x h), sticking out d"""
    n3 = (W.n[0], 0, W.n[1])
    o = [(s - w / 2 - t, y0 - t), (s + w / 2 + t, y0 - t), (s + w / 2 + t, y0 + h + t), (s - w / 2 - t, y0 + h + t)]
    i = [(s - w / 2, y0), (s + w / 2, y0), (s + w / 2, y0 + h), (s - w / 2, y0 + h)]
    for k in range(4):
        j = (k + 1) % 4
        face(m, [W.p(o[k][0], o[k][1], d), W.p(o[j][0], o[j][1], d), W.p(i[j][0], i[j][1], d), W.p(i[k][0], i[k][1], d)], n3)
        # outer side
        mo = ((o[k][0] + o[j][0]) / 2 - s, (o[k][1] + o[j][1]) / 2 - (y0 + h / 2))
        wo = (W.u[0] * mo[0] + 0, mo[1], W.u[1] * mo[0])
        face(m, [W.p(o[k][0], o[k][1], 0), W.p(o[j][0], o[j][1], 0), W.p(o[j][0], o[j][1], d), W.p(o[k][0], o[k][1], d)], wo)
        # inner reveal (faces the opening's centre)
        if reveal:
            face(m, [W.p(i[k][0], i[k][1], gd), W.p(i[j][0], i[j][1], gd), W.p(i[j][0], i[j][1], d), W.p(i[k][0], i[k][1], d)], (-wo[0], -wo[1], -wo[2]))


def sill_wedge(W, m, s, y0, w, d=.26, t=.12):
    """a window sill: top, front, underside and end faces (no back face, it sits on the wall)"""
    a, b = s - w / 2, s + w / 2
    n3 = (W.n[0], 0, W.n[1])
    face(m, [W.p(a, y0, 0), W.p(b, y0, 0), W.p(b, y0, d), W.p(a, y0, d)], (n3[0], 1, n3[2]))
    face(m, [W.p(a, y0, d), W.p(b, y0, d), W.p(b, y0 - t, d), W.p(a, y0 - t, d)], n3)
    for q, sg in ((a, -1), (b, 1)):
        face(m, [W.p(q, y0, 0), W.p(q, y0, d), W.p(q, y0 - t, d), W.p(q, y0 - t, 0)], (W.u[0] * sg, 0, W.u[1] * sg))


def window(W, s, y0, w, h, glass=GLASS, fr=FRAME, sill=SILL, cross=True, shutters=None, lintel=None, detail=2):
    """detail 2: frame with sides + sill + cross bars (+ shutters); 1: glass, flat frame and sill; 0: glass and sill"""
    W.quad(glass, s - w / 2, s + w / 2, y0, y0 + h, .03 if detail else .05)
    sill_wedge(W, sill, s, y0 - .02, w + .4)
    if detail >= 1:
        frame_flat(W, fr, s, y0, w, h)
    if detail >= 2 and cross:
        W.box(fr, s, y0 + h * .5, .06, .07, h, .05, 0, 0)
        W.box(fr, s, y0 + h * .62, .06, w, .07, .05, 0, 0)
    if detail >= 2 and shutters:
        for sd in (-1, 1):
            W.box(shutters, s + sd * (w / 2 + .13 + w * .27), y0 + h / 2, .09, w * .5, h + .1, .07, 0, 0)
            W.box(shutters, s + sd * (w / 2 + .13 + w * .27), y0 + h * .5, .14, w * .46, .06, .04, 0, 0)
    if lintel:
        W.box(lintel, s, y0 + h + .22, .1, w + .55, .26, .22, 0, 0)


def door(W, s, w=1.3, h=2.45, y0=.45, col=None, surround=STONE, canopy=TRIM, lamp_=True, steps=True):
    W.quad(col or WOODD, s - w / 2, s + w / 2, y0, y0 + h, .04)
    # two panels and a handle
    for k in (-1, 1):
        W.box(col or WOODD, s + k * w / 4, y0 + h * .3, .08, w / 2 - .18, h * .38, .06, 0, 0)
        W.box(col or WOODD, s + k * w / 4, y0 + h * .74, .08, w / 2 - .18, h * .36, .06, 0, 0)
    x, y, z = W.p(s + w * .32, y0 + h * .48, .14)
    box(STEEL, x, y, z, .08, .08, .08)
    # stone surround with a keystone head
    W.box(surround, s - w / 2 - .17, y0 + h / 2 + .05, .1, .34, h + .1, .2, 0, 0)
    W.box(surround, s + w / 2 + .17, y0 + h / 2 + .05, .1, .34, h + .1, .2, 0, 0)
    W.box(surround, s, y0 + h + .22, .12, w + .9, .34, .24, .05, 1)
    if steps:
        W.box(STONE, s, .15, .55, w + 1.0, .3, .5, 0, 0)
        W.box(STONE, s, .36, .25, w + .8, .18, .5, 0, 0)
    if canopy:
        W.box(canopy, s, y0 + h + .62, .55, w + 1.6, .18, 1.2, .06, 1)
        for k in (-1, 1):  # brackets
            x, y, z = W.p(s + k * (w / 2 + .5), y0 + h + .3, .3)
            rbox(canopy, x, y, z, .12, .5, .5, W.yaw, 0, 0, pitch=.6)
    if lamp_:
        x, y, z = W.p(s + w / 2 + .55, y0 + h * .78, .16)
        lathe(DARK, [(0, -.12), (.06, -.12), (.09, .0), (.06, .14), (0, .16)], (x, y - .02, z), 6)
        box(LAMP, x, y + .02, z, .1, .14, .1)


def flower(m, x, y, z, r=.1, yaw=0.0, nrm=None):
    """a little five-petal flower (a star of petals with a raised centre), facing up or along nrm"""
    V = [(0, .03, 0)]
    n = 10
    for k in range(n):
        a = k / n * 2 * pi + yaw
        rr_ = r if k % 2 == 0 else r * .5
        V.append((cos(a) * rr_, -.01 if k % 2 == 0 else .015, sin(a) * rr_))
    F = [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)]
    c = [(0, .045, 0), (r * .22, .03, 0), (0, .03, r * .22), (-r * .22, .03, 0), (0, .03, -r * .22)]
    if nrm is not None:
        nx, ny, nz = nrm
        L = sqrt(nx * nx + ny * ny + nz * nz) or 1
        nx, ny, nz = nx / L, ny / L, nz / L
        pitch = math.acos(max(-1, min(1, ny)))
        yw = atan2(nx, nz)
        V = xf(V, (0, 0, 0), yw, pitch)
        c = xf(c, (0, 0, 0), yw, pitch)
    add(m, [(x + a, y + b_, z + d) for a, b_, d in V], F)
    add(FLOWY if m != FLOWY else FLOWO, [(x + a, y + b_, z + d) for a, b_, d in c], [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4)])


def planter_pot(x, z, s=1.0, seed=0, pot=POT):
    lathe(pot, [(0, 0), (.22 * s, 0), (.33 * s, .5 * s), (.37 * s, .55 * s), (0, .58 * s)], (x, 0, z), 8)
    rr = random.Random(seed)
    if rr.random() < .5:
        blob(LEAF if rr.random() < .6 else LEAFD, x, .85 * s, z, .42 * s, (1, .9, 1), 1, seed)
        for k in range(4):
            a = rr.random() * 6.28
            flower([FLOWR, FLOWY, FLOWP, FLOWW][(seed + k) % 4], x + cos(a) * .3 * s, .95 * s + rr.random() * .2 * s, z + sin(a) * .3 * s, .1 * s)
    else:  # spiky plant: real leaves fanning out
        for k in range(7):
            a = k / 7 * 6.28 + rr.random() * .4
            leafm(LEAFD if k % 2 else LEAF, (x, .55 * s, z), a, 1.05 + rr.random() * .3, .75 * s, .16 * s, curl=.12, fold=.3, n=5, mw=1)


def bush(x, z, r=.7, seed=0, flowers=None, m=None, y0=0.0):
    rr = random.Random(seed)
    m = m or (LEAF if rr.random() < .5 else LEAFD)
    blob(m, x, y0 + r * .7, z, r, (1, .8, 1), 1, seed)
    if flowers:
        for k in range(5):
            a = rr.random() * 6.28
            e = rr.random() * .9
            flower(flowers, x + cos(a) * r * .9 * cos(e), y0 + r * .7 + r * .75 * sin(e), z + sin(a) * r * .9 * cos(e), .13, nrm=(cos(a) * cos(e), sin(e) + .3, sin(a) * cos(e)))


def tree(x, z, s=1.0, seed=0):
    """a round shade tree: trunk with two branches and a canopy of lumps"""
    rr = random.Random(seed)
    tube(TRUNK, [(x, 0, z), (x + .1 * s, 1.4 * s, z), (x, 2.4 * s, z + .1 * s)], [.2 * s, .15 * s, .11 * s], 7)
    for k in range(4):
        a = k / 4 * 6.28 + rr.random()
        blob(LEAF if k % 2 else LEAFD, x + cos(a) * .8 * s, 2.9 * s + rr.random() * .5 * s, z + sin(a) * .8 * s, 1.0 * s, (1, .85, 1), 1, seed + k)
    blob(LEAFY, x, 3.7 * s, z, .95 * s, (1, .8, 1), 1, seed + 9)


def palm(x, z, s=1.0, seed=0, h=6.8, y0=0.0):
    rr = random.Random(seed)
    la = rr.random() * 6.28
    lean = (.25 + rr.random() * .5) * s
    H = h * s * (.9 + rr.random() * .2)
    path, rad = [], []
    N = 9
    for i in range(N + 1):
        t = i / N
        path.append((x + cos(la) * lean * t * t, y0 + H * t, z + sin(la) * lean * t * t))
        rad.append((.27 - .1 * t) * s * (1.06 if i % 2 else .97))
    tube(TRUNK if seed % 2 else TRUNKD, path, rad, 7)
    top = path[-1]
    blob(TRUNKD, top[0], top[1] + .05 * s, top[2], .3 * s, (1, .8, 1), 1, seed)
    for k in range(3):
        a = k * 2.1 + rr.random()
        ball(COCO, top[0] + cos(a) * .25 * s, top[1] - .18 * s, top[2] + sin(a) * .25 * s, .14 * s, seg=6)
    nf = 10
    for k in range(nf):
        a = k / nf * 6.28 + rr.random() * .3
        up = k % 3 == 0
        lift = (.75 + rr.random() * .3) if up else (.2 + rr.random() * .35)
        L = (2.7 + rr.random() * .8) * s * (.85 if up else 1)
        frond(PALM if k % 2 else PALMD, (top[0], top[1] + .1 * s, top[2]), a, lift, L, s, droop=.55 if not up else .35, seed=seed * 31 + k)


def frond(m, base, yaw, lift, L, s=1.0, droop=.5, n=12, seed=0):
    """a pinnate palm frond: an arching rib with pairs of narrow leaflets hanging off it in a V"""
    hx, hz = sin(yaw), cos(yaw)
    cl, sl = cos(lift), sin(lift)
    P = []
    for i in range(n + 1):
        t = i / n
        P.append((base[0] + hx * L * t * cl, base[1] + L * t * sl - droop * L * t * t, base[2] + hz * L * t * cl))
    RP = P[::2]
    tube(m, RP, [.045 * s * (1 - .7 * i / (len(RP) - 1)) for i in range(len(RP))], 4, False)
    V, F = [], []
    rr = random.Random(seed)
    sx, sz = hz, -hx  # sideways
    for i in range(1, n + 1):
        t = i / n
        p = P[i]
        q = P[i - 1]
        tx, ty, tz = p[0] - q[0], p[1] - q[1], p[2] - q[2]
        tl = sqrt(tx * tx + ty * ty + tz * tz) or 1
        tx, ty, tz = tx / tl, ty / tl, tz / tl
        ll = (.25 + .75 * sin(pi * min(1, t * 1.05)) ** .6) * .78 * s
        w = .085 * s
        for side in (-1, 1):
            dx = sx * side * .82 + tx * .45
            dy = -.45 + ty * .45 - rr.random() * .15
            dz = sz * side * .82 + tz * .45
            dl = sqrt(dx * dx + dy * dy + dz * dz)
            dx, dy, dz = dx / dl, dy / dl, dz / dl
            tip = (p[0] + dx * ll, p[1] + dy * ll, p[2] + dz * ll)
            mid = (p[0] + dx * ll * .45, p[1] + dy * ll * .45 + .03 * s, p[2] + dz * ll * .45)
            ml = (mid[0] + tx * w, mid[1] + ty * w, mid[2] + tz * w)
            mr = (mid[0] - tx * w, mid[1] - ty * w, mid[2] - tz * w)
            b0 = len(V)
            V.extend([p, ml, tip, mr])
            F.append((b0, b0 + 1, b0 + 2, b0 + 3))
    add(m, V, F)


def palm_far(s=1.0, seed=0, h=6.8):
    rr = random.Random(seed)
    H = h * s
    tube(TRUNK, [(0, 0, 0), (.15 * s, H * .5, 0), (.4 * s, H, 0)], [.26 * s, .21 * s, .17 * s], 5)
    for k in range(7):
        a = k / 7 * 6.28
        leafm(PALM if k % 2 else PALMD, (.4 * s, H, 0), a, .25, 2.9 * s, .9 * s, curl=.5, fold=.4, n=4, mw=1)


def lamp_far(s=1.0):
    tube(POLE, [(0, 0, 0), (0, 4.4 * s, 0), (.5, 4.85 * s, 0), (.85, 4.85 * s, 0)], [.09, .07, .06, .06], 4, False)
    box(LAMP, .85, 4.7 * s, 0, .5, .2, .5)


def shape_nodes(node):
    """palm and street-lamp shapes (near and far) for the game hook to instance at the game's own palms and lamps"""
    palm(0, 0, 1.0, seed=7)
    node('nbpalm', 'palm')
    palm_far(1.0, 7)
    node('nbpalm_far', 'palmf')
    street_lamp(0, 0, 1.0, 0)
    node('nblamp', 'lamp')
    lamp_far()
    node('nblamp_far', 'lampf')


def street_lamp(x, z, s=1.0, yaw=0.0):
    lathe(POLE, [(0, 0), (.2, 0), (.22, .12), (.14, .3), (.11, .5), (0, .5)], (x, 0, z), 10)
    tube(POLE, [(x, .45, z), (x, 2.6 * s, z), (x, 4.4 * s, z)], [.085, .07, .06], 8, False)
    ux, uz = sin(yaw), cos(yaw)
    tube(POLE, [(x, 4.3 * s, z), (x + ux * .3, 4.75 * s, z + uz * .3), (x + ux * .8, 4.85 * s, z + uz * .8)], .05, 6, False)
    hx, hz = x + ux * .85, z + uz * .85
    lathe(POLE, [(0, .1), (.32, -.02), (.3, -.08), (0, -.06)], (hx, 4.85 * s, hz), 12)
    lathe(LAMP, [(0, -.06), (.24, -.06), (.2, -.26), (0, -.3)], (hx, 4.85 * s, hz), 12)


# ---------------- villa ----------------
def obb(r):
    """oriented box of a ring along its longest edge: (cx, cz, ux, uz, half_u, half_v)"""
    best = max(edges(r), key=lambda e: e[2])
    ux, uz = best[3]
    vx, vz = -uz, ux
    us = [p[0] * ux + p[1] * uz for p in r]
    vs = [p[0] * vx + p[1] * vz for p in r]
    cu, cv = (min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2
    return (cu * ux + cv * vx, cu * uz + cv * vz, ux, uz, (max(us) - min(us)) / 2, (max(vs) - min(vs)) / 2)


def hip_roof(m, edge_m, r, y, over=.5, pitch=.55, thick=.18, seed=0, detail=2):
    cx, cz, ux, uz, hu, hv = obb(r)
    vx, vz = -uz, ux
    hu += over
    hv += over
    if hv > hu:
        ux, uz, vx, vz, hu, hv = vx, vz, -ux, -uz, hv, hu
    rise = hv * pitch
    P = lambda a, b, yy: (cx + ux * a + vx * b, yy, cz + uz * a + vz * b)
    e = [P(-hu, -hv, y), P(hu, -hv, y), P(hu, hv, y), P(-hu, hv, y)]
    rl, rr_ = P(-hu + hv, 0, y + rise), P(hu - hv, 0, y + rise)
    up = (0, 1, 0)
    face(m, [e[0], e[1], rr_, rl], (vx * -1, 1, vz * -1))
    face(m, [e[2], e[3], rl, rr_], (vx, 1, vz))
    face(m, [e[1], e[2], rr_], (ux, 1, uz))
    face(m, [e[3], e[0], rl], (-ux, 1, -uz))
    # chunky eave edge and soffit
    eb = [(p[0], p[1] - thick, p[2]) for p in e]
    for k in range(4):
        j = (k + 1) % 4
        mx, mz = (e[k][0] + e[j][0]) / 2 - cx, (e[k][2] + e[j][2]) / 2 - cz
        face(edge_m, [eb[k], eb[j], e[j], e[k]], (mx, 0, mz))
    face(TRIM, eb, (0, -1, 0))
    # ridge and hip caps
    tube(edge_m, [rl, rr_], .1, 5)
    if detail < 1:
        return
    for a, b in ((e[0], rl), (e[3], rl), (e[1], rr_), (e[2], rr_)):
        tube(edge_m, [(a[0], a[1] + .04, a[2]), (b[0], b[1] + .04, b[2])], .08, 4, False)
    if detail < 2:
        return
    # tile courses: thin ridges across the two long slopes
    for k in range(1, 4):
        t = k / 4
        for sgn in (-1, 1):
            b = sgn * hv * (1 - t)
            a0 = -hu + hv * t
            yy = y + rise * t + .03
            tube(edge_m, [P(a0, b, yy), P(-a0, b, yy)], .045, 3, False)


def villa(r, scheme=0, front=0, detail=2, seed=0, roof='hip', storeys=2, plinth=.45, fh=3.0):
    rr = random.Random(seed)
    r = ccw(r)
    E = edges(r)
    wall = WALLS[scheme % len(WALLS)]
    acc = ACCENTS[(scheme * 3 + seed) % len(ACCENTS)]
    H = plinth + storeys * fh
    rf = fillet(r, .3, 1)
    prism(STONE, offset(rf, .06), 0, plinth, top=False)
    cap(STONE, offset(rf, .06), plinth, True)
    walls(wall, rf, plinth, H)
    for k in range(1, storeys):
        ro = offset(rf, .1)
        walls(TRIM, ro, plinth + k * fh - .1, plinth + k * fh + .1)
        bridge(TRIM, ro, plinth + k * fh + .1, rf, plinth + k * fh + .16)
    shut = SHUT[(seed // 3) % len(SHUT)] if rr.random() < .6 else None
    for ei, (a, b, L, u, n) in enumerate(E):
        Wl = Wall(a, u, n)
        isfront = ei == front
        opp = (front + len(E) // 2) % len(E)
        if isfront or ei == opp:
            nwin = max(1, min(3 if detail >= 1 else 2, int((L - 1.5) / 3.8)))
        else:
            nwin = 1 if (L < 10 or detail < 2) else 2
        if L < 3.2:
            continue
        slots = [L / 2] if nwin == 1 else [1.3 + (L - 2.6) * k / (nwin - 1) for k in range(nwin)]
        for fl in range(storeys):
            y0 = plinth + fl * fh + .85
            for si, s in enumerate(slots):
                if isfront and fl == 0 and abs(s - L / 2) < 1.6:
                    continue
                w = 1.25 if (isfront or L > 9) else 1.0
                window(Wl, s, y0, w, 1.45, GLASSW if (si + fl + seed) % 3 == 0 else GLASS, cross=True,
                       shutters=shut if (fl == storeys - 1 and detail >= 2) else None, lintel=None, detail=detail)
        if isfront:
            door(Wl, L / 2, col=acc, canopy=None if (storeys > 1 and detail >= 1) else TRIM, lamp_=detail >= 1, steps=detail >= 1)
            if storeys > 1 and detail >= 1:
                # balcony over the door, on chunky brackets, white balustrade with posts
                bw = min(4.2, L - 2)
                yb = plinth + fh
                Wl.box(TRIM, L / 2, yb - .02, .6, bw, .24, 1.2, .06, 1)
                for k in (-1, 1):
                    x, y, z = Wl.p(L / 2 + k * (bw / 2 - .3), yb - .45, .35)
                    rbox(TRIM, x, y, z, .18, .6, .6, Wl.yaw, 0, 0)
                Wl.box(TRIM, L / 2, yb + 1.0, 1.15, bw, .14, .18, .06, 1)
                for side in (-1, 1):
                    Wl.box(TRIM, L / 2 + side * (bw / 2 - .07), yb + .5, .63, .14, 1.0, 1.1, 0, 0)
                Wl.quad(acc, L / 2 - bw / 2 + .14, L / 2 + bw / 2 - .14, yb + .1, yb + .95, 1.12)
                npost = int(bw / .8) if detail >= 1 else 0
                for k in range(npost + 1 if npost else 0):
                    s = L / 2 - bw / 2 + .2 + (bw - .4) * k / npost
                    Wl.box(TRIM, s, yb + .55, 1.16, .1, .9, .1, 0, 0)
                # door under the balcony: french window on the first floor behind it
                window(Wl, L / 2, plinth + fh + .1, 1.4, 2.2, GLASSW, cross=True, detail=detail)
            # plants either side of the door
            if detail >= 2:
                for k in (-1, 1):
                    x, _, z = Wl.p(L / 2 + k * 1.55, 0, .45)
                    planter_pot(x, z, .9, seed + k, POT if seed % 2 else POTW)
        # an AC unit on a side wall
        if ei == (front + 1) % len(E) and L > 4 and detail >= 2:
            Wl.box(AC, L * .7, plinth + fh + 1.6, .3, 1.0, .7, .45, .05, 1)
            x, y, z = Wl.p(L * .7 - .15, plinth + fh + 1.6, .54)
            lathe(DARK, [(0, 0), (.24, 0), (.24, .02), (0, .02)], (x, y, z), 8, pitch=pi / 2, yaw=Wl.yaw)
    # roof
    if roof == 'hip':
        cap(ROOFG, rf, H, True)
        walls(TRIM, offset(rf, .28), H - .05, H + .18)
        hip_roof(ROOFS[(seed + scheme) % len(ROOFS)], ROOFS[(seed + scheme + 1) % len(ROOFS)], r, H + .18, .55, .5 + rr.random() * .15, detail=detail)
    else:
        cap(ROOFG, offset(rf, -.25), H + .05, True)
        po, pi_ = offset(rf, .12), offset(rf, -.25)
        walls(wall, po, H - .3, H + .9)
        walls(wall, pi_, H, H + .9, outward=False)
        cap(TRIM, offset(rf, .2), H + .9, True, holes=[pi_[::-1]])
        if detail >= 1:
            walls(TRIM, offset(rf, .2), H + .78, H + .9)
        if detail >= 1:
            slab(acc, offset(rf, .14), H - .55, H - .3, .04)  # coloured frieze
        else:
            walls(acc, offset(rf, .14), H - .55, H - .3)
        # rooftop: stair bulkhead with a little dome, water tank
        cx, cz, ux, uz, hu, hv = obb(r)
        rbox(wall, cx + ux * hu * .45, H + 1.3, cz + uz * hu * .45, 2.4, 2.6, 2.4, atan2(ux, uz), .2, 1 if detail >= 1 else 0)
        if detail < 1:
            return
        lathe(TRIM, [(0, 0), (1.0, 0), (.95, .35), (.6, .75), (0, .85)], (cx + ux * hu * .45, H + 2.6, cz + uz * hu * .45), 10)
        lathe(POTW, [(0, 0), (.5, 0), (.55, .9), (.45, 1.1), (0, 1.15)], (cx - ux * hu * .4, H + .05, cz - uz * hu * .4), 8)


# ---------------- apartment blocks / towers ----------------
def block(r, h, scheme=0, front=None, detail=2, seed=0, shops=True, crown=False, fh=3.3, podium=4.6, balconies=True):
    rr = random.Random(seed)
    r = ccw(r)
    E = edges(r)
    wall = WALLS[scheme % len(WALLS)]
    acc = ACCENTS[(scheme * 2 + seed) % len(ACCENTS)]
    acc2 = ACCENTS[(scheme * 2 + seed + 3) % len(ACCENTS)]
    rf = fillet(r, min(1.2, .08 * min(e[2] for e in E) + .3), 1 if len(r) <= 6 else 0)
    nfl = max(1, int((h - podium) / fh))
    top = podium + nfl * fh
    prism(STONE, offset(rf, .05), 0, .35, top=False)
    walls(wall, rf, .35, top)
    # podium band and floor slabs
    slab(TRIM, offset(rf, .35), podium - .15, podium + .3, .08)
    step = 1 if detail >= 1 else 2
    ro = offset(rf, .22)
    for k in range(1, nfl, step):
        y = podium + k * fh
        walls(TRIM, ro, y - .1, y + .14)
        bridge(TRIM, ro, y + .14, rf, y + .22)
    # parapet + roof
    po = offset(rf, .18)
    walls(TRIM, po, top, top + 1.1)
    pin = offset(rf, -.25)
    walls(TRIM, pin, top + .2, top + 1.1, outward=False)
    cap(TRIM, po, top + 1.1, True, holes=[pin[::-1]])
    cap(ROOFG, pin, top + .2, True)
    bridge(TRIM, rf, top - .25, po, top)
    perim = sum(e[2] for e in E)
    longest = sorted(range(len(E)), key=lambda i: -E[i][2])[:1 if detail < 2 else 2]
    indiv = detail >= 2 and nfl * perim / 3.6 < 90
    for ei, (a, b, L, u, n) in enumerate(E):
        if L < 2.6:
            continue
        Wl = Wall(a, u, n)
        nb = max(1, int(L / (3.6 if detail >= 2 else 4.4)))
        bay = L / nb
        street = front is not None and ei == front
        # street level: shopfronts with striped awnings on the street side, lobby elsewhere
        for k in range(nb):
            s = bay * (k + .5)
            if shops and street and bay > 2.2:
                Wl.quad(GLASSW, s - bay / 2 + .3, s + bay / 2 - .3, .35, podium - .5, .04)
                Wl.box(DARK, s, podium - .4, .08, bay - .5, .18, .12, 0, 0)
                if detail >= 2:
                    for q in (-1, 1):
                        Wl.box(DARK, s + q * (bay / 2 - .3), (podium - .1) / 2 + .2, .08, .14, podium - .6, .12, 0, 0)
                if detail >= 1:
                    aw = AWN[(seed + ei) % len(AWN)]
                    ns = 5
                    for j in range(ns):
                        s0 = s - (bay - .4) / 2 + (bay - .4) * j / ns
                        s1 = s - (bay - .4) / 2 + (bay - .4) * (j + 1) / ns
                        P = [Wl.p(s0, podium - .35, .05), Wl.p(s1, podium - .35, .05), Wl.p(s1, podium - 1.05, 1.3), Wl.p(s0, podium - 1.05, 1.3)]
                        face(aw[j % 2], P, (n[0], 1, n[1]))
                        # scalloped valance
                        sm = (s0 + s1) / 2
                        V = [Wl.p(s0, podium - 1.05, 1.3), Wl.p(s1, podium - 1.05, 1.3)]
                        for q in range(5):
                            t = q / 4
                            V.append(Wl.p(s1 - (s1 - s0) * t, podium - 1.05 - .28 * sin(pi * t), 1.3))
                        face(aw[j % 2], [V[0], V[1]] + V[2:], (n[0], 0, n[1]))
            else:
                if (k % 2 == 0 and detail >= 1) or detail >= 2:
                    window(Wl, s, 1.1, min(1.6, bay - 1.0), 2.0, GLASS, detail=0, cross=False)
                elif detail < 1 and k % 2 == 0:
                    Wl.quad(GLASS, s - .7, s + .7, 1.1, 3.0, .04)
        # upper floors
        if indiv:
            for fl in range(nfl):
                y0 = podium + fl * fh + .75
                for k in range(nb):
                    s = bay * (k + .5)
                    window(Wl, s, y0, min(1.7, bay - 1.1), 1.75, GLASSW if hsh(seed, ei, fl, k) < .35 else GLASS, cross=False, detail=1)
        else:
            # window strips between pilasters (the slab bands cross them, so each floor still reads as its own window)
            for k in range(nb):
                s = bay * (k + .5)
                for fl in range(nfl):
                    y0 = podium + fl * fh + .35
                    Wl.quad(GLASSW if hsh(seed, ei, fl, k) < .3 else GLASS, s - bay / 2 + .35, s + bay / 2 - .35, y0, y0 + fh - .55, .03)
            for k in range(nb + 1):
                s = bay * k
                if k in (0, nb) and len(E) <= 4:
                    continue
                Wl.box(wall, s, podium + (top - podium) / 2, .12, .5, top - podium, .26, 0, 0)
        # stacked balconies on the long faces
        if balconies and L > 14 and detail >= 1 and ei in longest:
            for k in range(nb):
                if k % 3 != 1:
                    continue
                s = bay * (k + .5)
                for fl in range(nfl):
                    yb = podium + fl * fh + .05
                    Wl.box(TRIM, s, yb, .75, bay - .5, .22, 1.5, 0, 0)
                    Wl.box(acc if fl % 2 == 0 else acc2, s, yb + .58, 1.45, bay - .55, .95, .12, 0, 0)
    # rooftop kit
    cx, cz = centroid(r)
    ob = obb(r)
    yaw = atan2(ob[2], ob[3])
    rbox(wall, cx, top + 1.6, cz, min(5, ob[4]), 3.2, min(4, ob[5]), yaw, .25, 1)
    for k in range(min(6 if detail >= 1 else 2, int(perim / 18))):
        a = rr.random() * 2 - 1
        b = rr.random() * 2 - 1
        x = cx + ob[2] * a * ob[4] * .6 - ob[3] * b * ob[5] * .5
        z = cz + ob[3] * a * ob[4] * .6 + ob[2] * b * ob[5] * .5
        if k % 2:
            rbox(AC, x, top + .65, z, 1.2, .9, .8, yaw, .06, 1)
        else:
            lathe(POTW, [(0, 0), (.6, 0), (.65, 1.1), (.5, 1.35), (0, 1.4)], (x, top + .2, z), 8)
    if crown:
        cr = offset(rf, -1.5)
        for k in range(3):
            slab(TRIM if k % 2 == 0 else acc, offset(cr, -k * 1.2), top + 1.1 + k * 1.6, top + 1.1 + (k + 1) * 1.6, .1)
        x, y, z = cx, top + 1.1 + 4.8, cz
        lathe(acc, [(0, 0), (1.2, 0), (.8, 2.0), (.25, 4.5), (.1, 7.0), (0, 7.2)], (x, y, z), 12)
        ball(LAMP, x, y + 7.3, z, .3, seg=8)
    return top


# ---------------- ground (preview, and optionally exported) ----------------
def ground(city, pv=True, with_land=True):
    PAVE = mat('pave', (248, 226, 190), .85)
    ASPH = mat('asph', (120, 124, 136), .8)
    GRASS = mat('grass', (120, 200, 80), .85)
    POOL = mat('pool', (60, 200, 235), .05, coat=1)
    if with_land:
        for p in city['land']:
            r = ccw(p[0])
            cap(PAVE, r, -.01, True)
    for key, m, y in (('grass', GRASS, .03), ('roads', ASPH, .02), ('pools', POOL, .05), ('water', WATER, .04)):
        for p in city.get(key, []):
            try:
                outer = ccw(p[0])
                holes = [ccw(h)[::-1] for h in p[1:]]
                cap(m, outer, y, True, holes)
            except Exception:
                pass
