# Silicon Oasis (dubai_oasis), style B ("Cartoon"): where the game starts.
# Builds its own scene "style_dubai_oasis". Reads the place's layout dump (kit/nb_dump/dubai_oasis.json: the city's
# footprints after prepareSO2, the SO2 tower frame CR, the café and bus shelter, palms and lamps as the game placed them).
# Run as is -> preview renders in kit/preview/ (SHOTS picks them). EXPORT=<path.glb> -> exports the place (no ground).
# Everything is in GAME coordinates (see style_nb_lib.py), so the GLB goes in at the origin, unrotated.
import os, json, math, random
from math import sin, cos, pi, atan2, hypot
KITD = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
exec(compile(open(os.path.join(KITD, 'style_nb_lib.py')).read(), 'style_nb_lib.py', 'exec'), globals())
sc = nb_scene('style_dubai_oasis')
exec(compile(open(os.path.join(KITD, 'style_nb_build.py')).read(), 'style_nb_build.py', 'exec'), globals())
D = json.load(open(os.path.join(KITD, 'nb_dump', 'dubai_oasis.json')))
C = D['city']
CR = D['crafted']['CR']
CAFE = D['crafted']['cafe']
SP = C['spawn']
SO2W, SO2D = 34.0, 26.0
random.seed(5)


def seg_dist(px, pz, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dz * dz or 1
    t = max(0, min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / L2))
    return hypot(px - a[0] - dx * t, pz - a[1] - dz * t)


def road_dist(x, z):
    d = 1e9
    for rl in C['roadLines']:
        P = rl['p']
        for i in range(len(P) - 1):
            d = min(d, seg_dist(x, z, P[i], P[i + 1]) - rl['w'] / 2)
    return d


def front_edge(r):
    E = edges(ccw(r))
    best, bi = 1e9, 0
    for i, (a, b, L, u, n) in enumerate(E):
        if L < 3:
            continue
        mx, mz = (a[0] + b[0]) / 2 + n[0] * 2, (a[1] + b[1]) / 2 + n[1] * 2
        d = road_dist(mx, mz)
        if d < best:
            best, bi = d, i
    return bi


# ---------------- 1. every generic building ----------------
nb = {'villa': 0, 'block': 0}
for bi, b in enumerate(C['buildings']):
    r = b['p'][0]
    if len(r) < 3:
        continue
    A = abs(area2(r)) / 2
    c = centroid(r)
    dist = hypot(c[0] - SP[0], c[1] - SP[1])
    det = 2 if dist < 90 else 1 if dist < 170 else 0
    seed = bi * 7 + 3
    ONLY = globals().get('ONLY')
    isv = b['h'] <= 11 and A < 400
    if ONLY and ONLY != ('villa' if isv else 'block'):
        continue
    if isv:
        villa(r, scheme=[0, 1, 3, 2, 4, 6][bi % 6], front=front_edge(r), detail=det, seed=seed,
              roof='hip' if (bi // 2) % 3 != 2 else 'flat')
        nb['villa'] += 1
    else:
        h = b['h']
        block(r, h, scheme=[1, 0, 2, 4, 5, 3, 6][bi % 7], front=front_edge(r), detail=det if h < 60 else 1, seed=seed,
              crown=h > 50, podium=4.6 if h > 12 else 4.0, balconies=h > 12)
        nb['block'] += 1

STATS = {}
_last = [0]


def stat(name):
    t = sum(len(f) - 2 for v in ACC.values() for f in v['F'])
    STATS[name] = t - _last[0]
    _last[0] = t


stat('buildings')
# ---------------- 2. the SO2 tower (Moomoo's building) ----------------
set_frame(CR['x'], CR['z'], CR['rot'])
W2, D2 = SO2W / 2, SO2D / 2
SO2S = mat('so2stone', (246, 222, 186), .7, coat=.1)
SO2F = mat('so2fin', (34, 156, 168), .4, coat=.5)
LOBBY = mat('lobby', (255, 214, 150), .2, emit=1.6)
podH, fl, fh = 7.0, 10, 3.3
H = podH + fl * fh
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
pr = fillet(ccw(rect(-W2, -D2, W2, D2)), 1.4, 3)
prism(STONE, offset(pr, .08), 0, .5, top=False)
walls(SO2S, pr, .5, podH)
for y in (2.4, 4.7):  # rusticated podium
    slab(SO2S, offset(pr, .07), y - .08, y + .08, .04)
slab(TRIM, offset(pr, .3), podH - .2, podH + .35, .1)
# lobby: glowing glass front with mullions, revolving-door drum
Wf = Wall((W2, D2), (-1, 0), (0, 1))  # the front face, s runs from x=+17 to -17
Wf.quad(LOBBY, W2 - 10.5, W2 + 10.5, .45, 6.1, .05)
for k in range(9):
    s = W2 - 10.5 + 21 * k / 8
    Wf.box(DARK, s, 3.3, .12, .18, 5.7, .22, .04, 1)
Wf.box(DARK, W2, 2.9, .12, 21.2, .16, .2, 0, 0)
lathe(GLASS, [(0, 0), (1.3, 0), (1.3, 2.6), (1.35, 2.7), (0, 2.75)], (0, .45, D2 + .2), 16)
lathe(SO2F, [(0, 2.7), (1.45, 2.7), (1.45, 2.95), (0, 3.0)], (0, .45, D2 + .2), 16)
# raised forecourt (groundAt: .45 for lz D2..D2+7, ramping down to 0 by D2+8.65) and the steps-look ramp
PAV2 = mat('so2pave', (250, 238, 220), .6, coat=.2)
PAV3 = mat('so2pave2', (232, 214, 190), .6, coat=.2)
XW = SO2W * .31
face(PAV2, [(-XW, .45, D2), (XW, .45, D2), (XW, .45, D2 + 7), (-XW, .45, D2 + 7)], (0, 1, 0))
for k in range(1, 7):  # paving joints
    box(PAV3, 0, .455, D2 + k, 2 * XW, .01, .06)
for k in range(-5, 6):
    box(PAV3, k * 1.9, .455, D2 + 3.5, .06, .01, 7)
face(PAV3, [(-XW, .45, D2 + 7), (XW, .45, D2 + 7), (XW, 0.01, D2 + 8.65), (-XW, 0.01, D2 + 8.65)], (0, 1, .3))
for k in range(1, 4):  # step nosings painted on the ramp
    z = D2 + 7 + 1.65 * k / 4
    y = .45 * (1 - k / 4)
    box(TRIM, 0, y + .01, z, 2 * XW, .02, .12)
for sx in (-1, 1):  # front edge of the platform and its sides
    face(STONE, [(sx * XW, 0, D2), (sx * XW, 0, D2 + 8.65), (sx * XW, .45, D2 + 7), (sx * XW, .45, D2)], (sx, 0, 0))
# planters (game solid: x = +-12.24 +-1.5, z = D2+.25 .. D2+8.75, h .8) with palms and flowers
for sx in (-1, 1):
    px = sx * 12.24
    pr2 = fillet(ccw(rect(px - 1.5, D2 + .25, px + 1.5, D2 + 8.75)), .35, 2)
    prism(TRIM, pr2, 0, .8, top=False, chamfer=.08)
    cap(SOIL, offset(pr2, -.2), .72, True)
    walls(TRIM, offset(pr2, -.2), .55, .8, outward=False)
    palm(px, D2 + 2.2, .8, seed=11 + sx, y0=.7)
    palm(px + sx * .2, D2 + 6.8, .7, seed=21 + sx, y0=.7)
    for k in range(10):
        bush(px + (k % 2 - .5) * 1.4, D2 + .9 + k * .75, .5, seed=40 + k + sx * 10, flowers=[FLOWR, FLOWY, FLOWP, FLOWW][k % 4], y0=.6)
# entrance canopy on two columns (game solids at x = +-10.2, z = D2+6.35..6.85, h 5)
CAN = TRIM
slab(CAN, fillet(ccw(rect(-11.9, D2, 11.9, D2 + 7.6)), .9, 3), 5.3, 5.75, .12)
Wf2 = Wall((11.9, D2 + 7.6), (-1, 0), (0, 1))
Wf2.box(SO2F, 11.9, 5.95, -.15, 23.4, .9, .35, .12, 2)
Wf2.box(LAMP, 11.9, 5.25, -.2, 22.6, .06, .1, 0, 0)
text_mesh(SIGN, 'SO2', 1.0, (0, 5.62, D2 + 7.62), 0, .08)
for sx in (-1, 1):
    lathe(TRIM, [(0, 0), (.5, 0), (.5, .2), (.32, .35), (.27, .5), (.25, 4.3), (.36, 4.6), (.45, 4.8), (0, 4.8)], (sx * 10.2, .45, D2 + 6.6), 16)
# the tower: warm sand walls with framed windows (curtains in some), white rounded floor slabs, a balcony along every
# floor at the front with coral / sunny rails and flower boxes, white pilasters between the bays
CURT = [mat('curtP', (255, 150, 170), .8, sheen=.5), mat('curtY', (255, 214, 120), .8, sheen=.5), mat('curtB', (130, 190, 255), .8, sheen=.5)]
tr = fillet(ccw(rect(-W2 + .8, -D2 + .8, W2 - .8, D2 - .8)), 1.6, 3)
walls(SO2S, tr, podH, H)
TE = edges(ccw(rect(-W2 + .8, -D2 + .8, W2 - .8, D2 - .8)))
for f in range(fl + 1):
    y = podH + f * fh
    slab(TRIM, fillet(ccw(rect(-W2 - .3, -D2 - .3, W2 + .3, D2 + .3)), 1.8, 3), y - .02, y + .32, .1)
    if f == fl:
        break
    for ei, (a, b, L, u, n) in enumerate(TE):
        Wl = Wall(a, u, n)
        nb_ = int(L / 3.6)
        for k in range(nb_):
            sc_ = 1.8 + (L - 3.6) * k / max(1, nb_ - 1)
            front = n[1] > .9
            ww = 2.4 if front else 1.5
            g = GLASSW if hsh(f, k, ei) < .4 else GLASS
            window(Wl, sc_, y + .75, ww, 2.0 if front else 1.6, g, fr=FRAME, sill=TRIM, cross=front, detail=2)
            if hsh(f, k, ei, 3) < .35:  # curtains drawn to the sides
                cm = CURT[int(hsh(f, k, 9) * 3)]
                Wl.quad(cm, sc_ - ww / 2, sc_ - ww / 2 + ww * .22, y + .78, y + .75 + (2.0 if front else 1.6) - .05, .055)
                Wl.quad(cm, sc_ + ww / 2 - ww * .22, sc_ + ww / 2, y + .78, y + .75 + (2.0 if front else 1.6) - .05, .055)
    # front balcony with coloured rail, glass panels and flower boxes
    rbox(TRIM, 0, y + .45, D2 + .35, SO2W * .9, .22, 1.7, 0, .08, 1)
    rbox(RAIL, 0, y + 1.0, D2 + 1.12, SO2W * .9 - .2, .9, .06, 0, .02, 1)
    rbox(ACCENTS[0] if f % 2 == 0 else ACCENTS[4], 0, y + 1.47, D2 + 1.12, SO2W * .9, .12, .16, 0, .05, 1)
    for k in range(4):
        x = -12 + k * 8 + (f % 2) * 2
        rbox(POT, x, y + .66, D2 + .9, 1.4, .3, .35, 0, .04, 1)
        for q in range(3):
            blob(LEAF, x - .45 + q * .45, y + .9, D2 + .9, .22, (1, .8, 1), 0, f * 10 + k * 3 + q)
            flower([FLOWR, FLOWY, FLOWP, FLOWW][(f + k + q) % 4], x - .45 + q * .45, y + 1.08, D2 + .98, .1)
nbF = 9
for k in range(1, nbF):
    x = -W2 + 1.2 + k * (SO2W - 2.4) / nbF
    rbox(TRIM, x, podH + (H - podH) / 2, D2 - .7, .3, H - podH, .35, 0, .08, 1)
for sx in (-1, 1):  # teal corner fins: the building's signature
    rbox(SO2F, sx * (W2 - .5), podH + (H - podH) / 2, D2 - .5, 1.0, H - podH + .6, 1.0, 0, .3, 2)
    rbox(SO2F, sx * (W2 - .5), podH + (H - podH) / 2, -D2 + .5, 1.0, H - podH + .6, 1.0, 0, .3, 2)
# crown: a rooftop pavilion with the big lit SO2 letters, a garden and three palms
slab(TRIM, fillet(ccw(rect(-W2 - .3, -D2 - .3, W2 + .3, D2 + .3)), 1.8, 3), H, H + 1.0, .15)
cr = fillet(ccw(rect(-W2 * .62, -D2 * .25, W2 * .62, D2 * .5)), 1.4, 3)
walls(SO2S, cr, H + 1, H + 4.4)
slab(TRIM, offset(cr, .5), H + 4.4, H + 5.0, .15)
rbox(LAMP, 0, H + 4.3, D2 * .5 + .55, W2 * 1.2, .1, .1, 0, 0, 0)
text_mesh(SIGN, 'SO2', 2.6, (0, H + 2.7, D2 * .5 + .2), 0, .2)
for k, x in enumerate((-12, 12)):
    palm(x, D2 - 5, .65, seed=70 + k, y0=H + 1.0)
for k in range(8):
    bush(-14 + k * 4, D2 - 2.4, .6, seed=80 + k, flowers=FLOWR if k % 2 else FLOWY, y0=H + 1.0)
set_frame()
stat('so2')

# ---------------- 3. Saddle café (game solid: +-6.2 x +-4.2, h 4.4; tables at z 6.4/9.6, x +-2.6) ----------------
set_frame(CAFE['x'], CAFE['z'], CAFE['rot'])
CRM = mat('cafeCream', (252, 240, 220), .6)
CGR = mat('cafeGreen', (40, 150, 110), .5, coat=.3)
WARM = mat('cafeWarm', (255, 210, 150), .2, emit=1.4)
cw, cd, ch = 12.0, 8.0, 4.2
base = fillet(ccw(rect(-cw / 2, -cd / 2, cw / 2, cd / 2)), .4, 2)
prism(STONE, offset(base, .05), 0, .3, top=False)
walls(WOOD, base, .3, ch)
for k in range(24):  # board-and-batten on the sides and back
    x = -cw / 2 + .25 + k * (cw - .5) / 23
    rbox(WOODD, x, ch / 2, -cd / 2 - .04, .1, ch - .5, .08, 0, .02, 1)
for k in range(16):
    z = -cd / 2 + .25 + k * (cd - .5) / 15
    for sx in (-1, 1):
        rbox(WOODD, sx * (cw / 2 + .04), ch / 2, z, .08, ch - .5, .1, 0, .02, 1)
Wc = Wall((cw / 2, cd / 2), (-1, 0), (0, 1))
Wc.quad(WARM, .6, cw - .6, .35, ch - .5, .04)
for k in range(7):
    Wc.box(DARK, .6 + (cw - 1.2) * k / 6, (ch - .2) / 2 + .2, .1, .14, ch - .5, .16, .03, 1)
Wc.box(DARK, cw / 2, 1.1, .1, cw - 1.1, .12, .16, 0, 0)
slab(CRM, offset(base, .5), ch, ch + .45, .12)
# striped awning with a scalloped edge
for j in range(12):
    x0 = -cw / 2 - .2 + (cw + .4) * j / 12
    x1 = -cw / 2 - .2 + (cw + .4) * (j + 1) / 12
    m = CGR if j % 2 == 0 else CRM
    face(m, [(x0, ch - .1, cd / 2 + .3), (x1, ch - .1, cd / 2 + .3), (x1, ch - .8, cd / 2 + 2.6), (x0, ch - .8, cd / 2 + 2.6)], (0, 1, 1))
    V = [(x0, ch - .8, cd / 2 + 2.6), (x1, ch - .8, cd / 2 + 2.6)]
    for q in range(5):
        t = q / 4
        V.append((x1 - (x1 - x0) * t, ch - .8 - .3 * sin(pi * t), cd / 2 + 2.6))
    face(m, V, (0, 0, 1))
rbox(DARK, 0, ch + .9, cd / 2 + .1, 4.6, .9, .14, 0, .08, 2)
text_mesh(SIGN, 'Saddle', .62, (0, ch + .9, cd / 2 + .2), 0, .05)
# deck (thin: the game keeps her feet at y 0 here)
for k in range(14):
    z = cd / 2 + .3 + k * .5
    rbox(WOOD if k % 2 else WOODD, 0, .03, z + .24, 10.6, .06, .46, 0, .015, 1)
# tables with striped parasols and chairs
UMA = mat('umbA', (250, 90, 90), .6, sheen=.3)
UMB = mat('umbB', (255, 248, 236), .6, sheen=.3)


def parasol(x, z, h=2.5, R=1.5):
    tube(TRUNKD, [(x, 0, z), (x, h + .2, z)], .04, 6, True)
    n = 10
    for k in range(n):
        a0, a1 = k / n * 2 * pi, (k + 1) / n * 2 * pi
        P = [(x, h + .45, z)]
        for q in range(4):
            a = a0 + (a1 - a0) * q / 3
            P.append((x + cos(a) * R, h - .05, z + sin(a) * R))
        face(UMA if k % 2 else UMB, P, (0, 1, 0))
        # scallop flap
        am = (a0 + a1) / 2
        face(UMA if k % 2 else UMB, [(x + cos(a0) * R, h - .05, z + sin(a0) * R), (x + cos(am) * R * 1.01, h - .28, z + sin(am) * R * 1.01),
                                      (x + cos(a1) * R, h - .05, z + sin(a1) * R)], (cos(am), 0, sin(am)))
    ball(UMB, x, h + .48, z, .08, seg=6)


def chair(x, z, yaw):
    c, s = cos(yaw), sin(yaw)
    P = lambda a, y, b: (x + a * c + b * s, y, z - a * s + b * c)
    rbox(WOODD, *P(0, .46, 0), .46, .06, .44, yaw, .03, 1)
    for a in (-.19, .19):
        for b in (-.18, .18):
            tube(POLE, [P(a, 0, b), P(a, .44, b)], .025, 5, False)
    for k in range(3):
        rbox(WOODD, *P(0, .62 + k * .14, -.2), .44, .08, .04, yaw, .02, 1)
    for a in (-.19, .19):
        tube(POLE, [P(a, .46, -.19), P(a, .98, -.22)], .022, 5, False)


for lx, lz in ((-2.6, 6.4), (2.6, 6.4), (-2.6, 9.6), (2.6, 9.6)):
    lathe(POLE, [(0, 0), (.3, 0), (.32, .04), (.06, .1), (.05, .7), (0, .7)], (lx, 0, lz), 10)
    lathe(UMB, [(0, .7), (.55, .7), (.58, .74), (.55, .78), (0, .78)], (lx, 0, lz), 16)
    parasol(lx, lz)
    for k in range(3):
        a = k / 3 * 2 * pi + .4
        chair(lx + cos(a) * .85, lz + sin(a) * .85, atan2(-cos(a), -sin(a)) + pi)
    lathe(POTW, [(0, 0), (.04, 0), (.05, .1), (0, .1)], (lx + .15, .78, lz), 8)
for lx, lz in ((-5.4, 11), (5.4, 11), (-5.4, 4.8), (5.4, 4.8)):
    planter_pot(lx, lz, 1.25, int(lx * 3 + lz), POT)
# string lights
for sx in (-1, 1):
    tube(POLE, [(sx * 5.2, 0, 11.6), (sx * 5.2, 3.4, 11.6)], .06, 6)
for k in range(15):
    t = k / 14
    ball(LAMP, -5.2 + 10.4 * t, 3.3 - .6 * sin(pi * t), 11.6, .08, seg=6)
    ball(LAMP, -5.2 + 10.4 * t, 3.6 - .5 * sin(pi * t), cd / 2 + .4, .07, seg=6)
tube(DARK, [(-5.2 + 10.4 * k / 14, 3.3 - .6 * sin(pi * k / 14) + .08, 11.6) for k in range(15)], .012, 3, False)
set_frame()
stat('cafe')

# ---------------- 4. palms, lamps, bus shelter as the game placed them ----------------
for k in D['kids']:
    g = k.get('g') or ''
    if g == 'palmT':
        for i, L in enumerate(k.get('L', [])):
            palm(L[0], L[2], L[4], seed=i * 13 + 5)
    if g == 'ASSET.lamp' and k['m'] and k['m'][0] == 'KitMat' and k.get('c'):
        seen = set()
        for L in k.get('L', []):
            key = (round(L[0], 1), round(L[2], 1))
            if key in seen:
                continue
            seen.add(key)
            street_lamp(L[0], L[2], 1.0, L[3])
    if k['n'] == 'shelter':
        x, y, z, ry = k['p']
        set_frame(x, z, ry)
        SHB = mat('shelterBlue', (40, 120, 220), .4, coat=.4)
        for sx in (-1, 1):
            rbox(SHB, sx * 1.95, 1.3, 0, .14, 2.6, 1.5, 0, .05, 2)
        V = []
        slab(SHB, fillet(ccw(rect(-2.2, -.95, 2.2, .95)), .3, 2), 2.55, 2.75, .06)
        rbox(RAIL, 0, 1.35, .72, 3.8, 2.1, .06, 0, .02, 1)
        rbox(WOOD, 0, .5, .4, 3.2, .1, .45, 0, .04, 2)
        for sx in (-1.3, 1.3):
            rbox(DARK, sx, .25, .4, .08, .5, .3, 0, .02, 1)
        rbox(SIGN, 1.3, 1.4, .68, 1.1, 1.6, .08, 0, .03, 1)
        tube(POLE, [(-2.6, 0, -.2), (-2.6, 3.1, -.2)], .05, 6)
        lathe(SHB, [(0, -.02), (.38, -.02), (.38, .02), (0, .02)], (-2.6, 3.3, -.2), 16, pitch=pi / 2)
        set_frame()

stat('props')
# ---------------- 5. finish: preview ground (not exported), meshes, renders / export ----------------
place = finish(sc.collection, 'so2fn')
if not globals().get('EXPORT'):
    ground(C)
    for o in finish(sc.collection, 'pv'):
        o['preview'] = 1
tris = tris_of(place)
if globals().get('EXPORT'):
    size = nb_export(sc, EXPORT, place)
    result = {'export': EXPORT, 'bytes': size, 'tris': tris, 'objects': len(place), 'n': nb}
else:
    nb_light(sc, (50, 0, 140), night=bool(globals().get('NIGHT')))
    shots = globals().get('SHOTS', 'ab')
    out = []
    lx0, lz0 = tw(CR, -6, SO2D / 2 + 48)
    V = {
        'a': ((lx0, 22, lz0), (CR['x'], 18, CR['z']), 26),  # the start cinematic's first frame
        'b': (tuple([SP[0] + (SP[0] - CR['x']) * .25, 3.0, SP[1] + (SP[1] - CR['z']) * .25]), (CR['x'], 9, CR['z']), 24),
        'c': ((SP[0] - 160, 120, SP[1] - 40), (SP[0] - 60, 0, SP[1] - 120), 30),
        'd': ((tw(CAFE, -9, 19)[0], 3.2, tw(CAFE, -9, 19)[1]), (CAFE['x'], 1.8, CAFE['z']), 26),
        'e': ((SP[0] + 120, 90, SP[1] + 160), (SP[0], 10, SP[1]), 30),
        'f': ((-205, 4, -150), (-160, 5, -205), 26),
    }
    for k in shots:
        if k in V:
            loc, tgt, lens = V[k]
            out.append(nb_shot(sc, 'so2_fn_%s%s.png' % (k, '_n' if globals().get('NIGHT') else ''), loc, tgt, lens))
    result = {'tris': tris, 'objects': len(place), 'n': nb, 'shots': out, 'stats': STATS}
