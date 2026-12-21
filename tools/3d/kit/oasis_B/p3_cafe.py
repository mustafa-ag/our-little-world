# Oasis B, part 3: Saddle café on its 12.4 x 8.4 solid: oak pavilion under a saddle-shaped roof, open counter, awning, sign,
# deck, string lights, bus shelter. Local frame (front = +z), placed at CAFE. Tables, chairs and pots are props (p6_place.py).
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/oasis_B/lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('osB_cafe'); clear(c)
CRM, TE, BRS, OAK, OKD, ST, FG, NV, RED, LED, PAS, COF, STL, MA = 'osB_cream', 'osB_teal', 'osB_brass', 'dtB_wood', 'osB_oakdark', 'dtB_quay', 'osB_forest', 'osB_dark', 'osB_blush', 'dtB_led', 'dtB_pastry', 'dtB_coffee', 'dtB_steel', 'dtB_marble'
b = B5(); out = []
def add(o): out.append(o); return o
def bx(x0, y0, z0, x1, y1, z1, m, bev=.02): return add(box('k', c, x0, y0, z0, x1, y1, z1, m, bev=bev, seg=1))
def q(P, m, want, uv=None): return b.face(LOC, [(p[0], p[2], p[1]) for p in P], m, (want[0], want[2], want[1]), uv=uv)
def cb(x0, x1, z0, z1, y0, y1, m, skip='b'): b.box(LOC, x0, x1, z0, z1, y0, y1, m, skip=skip)
W, D_, HW = 6.0, 4.0, 3.95; OX, OY0, OY1 = 4.6, 1.12, 3.35              # body half sizes, wall height, counter opening
# ---- plinth and walls
bx(-W - .12, 0, -D_ - .12, W + .12, .30, D_ + .12, ST, .04); bx(-W - .16, .28, -D_ - .16, W + .16, .36, D_ + .16, CRM, .02)
q([(-W, .3, -D_), (W, .3, -D_), (W, HW, -D_), (-W, HW, -D_)], OAK, (0, 0, -1))
for s in (-1, 1): q([(s * W, .3, -D_), (s * W, .3, D_), (s * W, HW, D_), (s * W, HW, -D_)], OAK, (s, 0, 0))
for P in ((-W, -OX, .3, HW), (OX, W, .3, HW), (-OX, OX, .3, OY0), (-OX, OX, OY1, HW)): q([(P[0], P[2], D_), (P[1], P[2], D_), (P[1], P[3], D_), (P[0], P[3], D_)], OAK, (0, 0, 1))
for k in range(21): x = -W + .3 + k * (2 * W - .6) / 20; cb(x - .05, x + .05, -D_ - .06, -D_, .36, HW, OKD, 'ktb')
for s in (-1, 1):
    x0, x1 = sorted((s * W, s * (W + .06)))
    for k in range(14):
        z = -D_ + .3 + k * (2 * D_ - .6) / 13
        if abs(z - .3) > 1.35: cb(x0, x1, z - .05, z + .05, .36, HW, OKD, 'tb' + ('l' if s > 0 else 'r'))
    x0, x1 = sorted((s * W, s * (W + .10)))                          # round-cornered side window with a flower sill
    xg = s * (W + .02); q([(xg, 1.2, -.9), (xg, 1.2, 1.5), (xg, 3.1, 1.5), (xg, 3.1, -.9)], 'osB_window', (s, 0, 0))
    for z0, z1, y0, y1 in ((-1.0, -.88, 1.1, 3.2), (1.48, 1.6, 1.1, 3.2), (.24, .34, 1.2, 3.1), (-1.0, 1.6, 3.1, 3.22), (-1.0, 1.6, 2.35, 2.43)): cb(x0, x1, z0, z1, y0, y1, FG, 'l' if s > 0 else 'r')
    x0, x1 = sorted((s * W, s * (W + .34))); bx(x0, .92, -.95, x1, 1.2, 1.55, CRM, .03)
for sx in (-1, 1):
    for sz in (-1, 1): x0, x1 = sorted((sx * (W - .16), sx * (W + .10))); z0, z1 = sorted((sz * (D_ - .16), sz * (D_ + .10))); bx(x0, .34, z0, x1, HW + .1, z1, CRM, .04)
for k in range(13):                                                   # panelled counter front
    x = -OX + .35 + k * (2 * OX - .7) / 12; bx(x - .30, .46, D_, x + .30, 1.0, D_ + .05, FG, .015); bx(x - .21, .55, D_ + .04, x + .21, .91, D_ + .075, CRM, .012)
bx(-OX - .15, 1.02, D_ - .55, OX + .15, 1.12, D_ + .28, MA, .025)
for x0, x1, y0, y1 in ((-OX - .14, -OX, OY0, OY1), (OX, OX + .14, OY0, OY1), (-OX - .14, OX + .14, OY1, OY1 + .14)): bx(x0, y0, D_ - .1, x1, y1, D_ + .12, FG, .02)
# ---- inside: warm back wall, shelves, menu boards, machine, pastry case, pendants
ZB = .9
q([(-OX, .3, ZB), (OX, .3, ZB), (OX, HW, ZB), (-OX, HW, ZB)], 'dtB_lobby', (0, 0, 1)); q([(-OX, 3.7, ZB), (OX, 3.7, ZB), (OX, 3.7, D_), (-OX, 3.7, D_)], CRM, (0, -1, 0)); q([(-OX, .35, ZB), (OX, .35, ZB), (OX, .35, D_), (-OX, .35, D_)], OKD, (0, 1, 0))
for s in (-1, 1): q([(s * OX, .3, ZB), (s * OX, .3, D_), (s * OX, HW, D_), (s * OX, HW, ZB)], 'dtB_lobby', (-s, 0, 0))
bx(-OX + .1, .35, ZB, OX - .1, 1.05, ZB + .6, FG, .02); bx(-OX + .05, 1.05, ZB, OX - .05, 1.13, ZB + .66, OAK, .02)
CUP = [(0, 0), (.045, 0), (.06, .11), (.065, .115), (.05, .09), (0, .09)]
for x0, x1 in ((-4.4, -2.5), (2.5, 4.4)):
    for y in (1.45, 1.92, 2.39):
        bx(x0, y, ZB, x1, y + .05, ZB + .32, OAK, .01)
        for k in range(6):
            x = x0 + .2 + k * .3
            if (k + int(y * 4)) % 3: b.lathe(LOC, x, ZB + .17, [(r * 1.25, y + .05 + h * 1.25) for r, h in CUP], (CRM, RED, TE)[k % 3], seg=7)
            else: b.lathe(LOC, x, ZB + .17, [(.09, y + .05), (.10, y + .1), (.10, y + .27), (.07, y + .31), (.08, y + .33), (.08, y + .37), (0, y + .38)], COF if k % 2 else PAS, seg=7)
bx(-2.35, 1.30, ZB, 2.35, 2.72, ZB + .07, OAK, .02); bx(-2.27, 1.38, ZB + .06, 2.27, 2.64, ZB + .085, NV, 0)   # one wide menu board, letters 19-26 cm
add(text('k', c, 'COFFEE & KARAK', .22, (0, 2.42, ZB + .087), 'osB_sign', depth=.012, bold=.012, res=3)); cb(-2.1, 2.1, ZB + .085, ZB + .095, 2.235, 2.26, BRS, '')
for k, (n_, p_) in enumerate((('LATTE', '18'), ('KARAK', '6'), ('FLAT WHITE', '19'))):
    for x, t_, w_ in ((-1.35, n_, 1.5), (-.22, p_, .3)): add(text('k', c, t_, .175, (x, 2.08 - .25 * k, ZB + .087), CRM, depth=.01, bold=.012, res=2, width=w_))
for t0 in range(14):                                                  # a horseshoe beside the list (our own mark for the cafe)
    a0, a1 = math.radians(-50 + 280 * t0 / 14), math.radians(-50 + 280 * (t0 + 1) / 14); P = lambda a, r: (1.25 + r * math.cos(a), 1.85 + r * 1.1 * math.sin(a), ZB + .10); q([P(a0, .21), P(a0, .33), P(a1, .33), P(a1, .21)], BRS, (0, 0, 1))
bx(2.2, 1.12, 3.35, 3.6, 1.24, 3.95, NV, .03); bx(2.2, 1.24, 3.35, 3.6, 1.72, 3.68, TE, .05); bx(2.15, 1.62, 3.33, 3.65, 1.80, 3.98, STL, .05)
for x in (2.55, 3.25):
    b.lathe(LOC, x, 3.86, [(.07, 1.50), (.07, 1.62)], STL, seg=9); add(tube('k', c, [(x, 1.53, 3.86), (x, 1.50, 4.08)], .022, NV, seg=5)); b.lathe(LOC, x, 3.86, [(r, 1.24 + h) for r, h in CUP], CRM, seg=8)
for x in (2.35, 2.65, 2.95, 3.25, 3.5): b.lathe(LOC, x, 3.66, [(r, 1.80 + h) for r, h in CUP], CRM, seg=7)
bx(-3.9, 1.12, 3.45, -2.1, 1.18, 4.02, BRS, .015); bx(-3.9, 1.62, 3.45, -2.1, 1.66, 4.02, BRS, .012); [cb(x - .015, x + .015, z - .015, z + .015, 1.18, 1.62, BRS, 'tb') for x in (-3.88, -2.12) for z in (3.47, 4.0)]
q([(-3.88, 1.18, 4.0), (-2.12, 1.18, 4.0), (-2.12, 1.62, 4.0), (-3.88, 1.62, 4.0)], 'dtB_clearglass', (0, 0, 1))
for k in range(6):
    x = -3.65 + .26 * k; b.lathe(LOC, x, 3.62, [(.06, 1.18), (.075, 1.23), (.09, 1.25), (.06, 1.31), (0, 1.32)], COF if k % 2 else PAS, seg=7); add(tube('k', c, [(x - .08, 1.215, 3.88), (x - .05, 1.24, 3.84), (x + .05, 1.24, 3.84), (x + .08, 1.215, 3.88)], .035, PAS, seg=5))
for x in (-3.2, -1.1, 1.1, 3.2): b.lathe(LOC, x, 3.0, [(.01, 3.2), (.01, 3.7)], NV, seg=3); b.lathe(LOC, x, 3.0, [(.05, 3.2), (.20, 3.0), (.21, 2.96)], BRS, seg=10); b.lathe(LOC, x, 3.0, [(.17, 2.98), (.09, 2.89), (0, 2.87)], 'dtB_lampglow', seg=8)
# ---- awning: 21 scalloped strips, forest green and cream
AZ0, AZ1, AY0, AY1, AW = D_ + .02, 6.05, 3.62, 2.78, 5.35; N = 21; w_ = 2 * AW / N
def aw(t): return AZ0 + (AZ1 - AZ0) * t, AY0 - (AY0 - AY1) * t ** 1.5
for mi, m in enumerate((FG, 'dtB_awning_cream')):
    Vv, F = [], []; K = 5
    for i in range(mi, N, 2):
        x0, x1 = -AW + w_ * i, -AW + w_ * (i + 1); j = len(Vv)
        for k in range(K): z, y = aw(k / (K - 1)); Vv += [(x0, y, z), (x1, y, z)]
        F += [(j + 2 * k, j + 2 * k + 1, j + 2 * k + 3, j + 2 * k + 2) for k in range(K - 1)]
        z, y = aw(1); j = len(Vv); pr = [(x0, y), (x0, y - .13)] + [((x0 + x1) / 2 - w_ / 2 * math.cos(math.pi * k / 5), y - .13 - .15 * math.sin(math.pi * k / 5)) for k in range(1, 5)] + [(x1, y - .13), (x1, y)]; Vv += [(a, e, z) for a, e in pr]; F.append(tuple(range(j, j + len(pr))))
    add(custom('k', c, Vv, F, m, closed=False))
for s in (-1, 1): add(tube('k', c, [(s * (AW - .1), 2.75, D_), (s * (AW - .1), 2.70, AZ1 - .05)], .03, BRS, seg=6)); q([(s * AW, AY0, AZ0), (s * AW, aw(.5)[1], aw(.5)[0]), (s * AW, AY1, AZ1), (s * AW, AY1, AZ0)], FG, (s, 0, 0))
add(tube('k', c, [(-AW, AY1 - .02, AZ1 - .03), (AW, AY1 - .02, AZ1 - .03)], .028, BRS, seg=6))
# ---- the roof: one sweeping saddle, high at the ends, 22 cm thick, brass edge
RX, RZ, NX, NZ = 6.95, 4.95, 14, 6
def ry(x, z): return 4.12 + 1.0 * (x / RX) ** 2 - .22 * (z / RZ) ** 2
G_ = [[(-RX + 2 * RX * i / NX, -RZ + 2 * RZ * j / NZ) for i in range(NX + 1)] for j in range(NZ + 1)]
def sheet(dy, m, up, g=1.0):
    for j in range(NZ):
        for i in range(NX):
            P = [G_[j][i], G_[j][i + 1], G_[j + 1][i + 1], G_[j + 1][i]]; b.face(LOC, [(x * g, z * g, ry(x, z) + dy) for x, z in P], m, (0, 0, up), smooth=True)
sheet(.24, 'osB_rooftile', 1); sheet(0, OAK, -1)
edge = [(x, -RZ) for x, z in G_[0]] + [(RX, z) for z in [r[0][1] for r in G_][1:]] + [(x, RZ) for x, z in G_[0][::-1]][1:] + [(-RX, z) for z in [r[0][1] for r in G_][::-1]][1:]
for p, r in zip(edge, edge[1:]):
    nx, nz = r[1] - p[1], -(r[0] - p[0]); nx, nz = (nx, nz) if nx * p[0] + nz * p[1] > 0 else (-nx, -nz); l = math.hypot(nx, nz); u = (nx / l * .06, nz / l * .06)
    for y0, y1, o0, o1, m in ((0, .05, 0, 1, CRM), (.05, .19, 1, 1, CRM), (.19, .27, 1, 1, BRS), (.27, .24, 1, 0, BRS)): b.face(LOC, [(p[0] + u[0] * o0, p[1] + u[1] * o0, ry(*p) + y0), (r[0] + u[0] * o0, r[1] + u[1] * o0, ry(*r) + y0), (r[0] + u[0] * o1, r[1] + u[1] * o1, ry(*r) + y1), (p[0] + u[0] * o1, p[1] + u[1] * o1, ry(*p) + y1)], m, (nx, nz, 0) if y1 != .24 else (0, 0, 1))
# gable walls follow the roof: a dark clerestory band between wall top and roof
for i in range(NX):
    x0, x1 = G_[0][i][0], G_[0][i + 1][0]; xa, xb = max(-W, x0), min(W, x1)
    if xb > xa: [q([(xa, HW, z), (xb, HW, z), (xb, ry(xb, z) + .02, z), (xa, ry(xa, z) + .02, z)], 'dtB_lobby' if z > 0 else OKD, (0, 0, z)) for z in (D_ - .05, -D_ + .05)]
for s in (-1, 1): q([(s * (W - .05), HW, -D_), (s * (W - .05), HW, D_), (s * (W - .05), ry(W, D_) + .02, D_), (s * (W - .05), ry(W, 0), 0), (s * (W - .05), ry(W, -D_) + .02, -D_)], OKD, (s, 0, 0))
# ---- sign: a dark board standing in the dip of the roof, lit script letters, brass frame and posts
bx(-2.5, 4.42, 4.55, 2.5, 5.62, 4.72, FG, .06); [bx(x0, y0, 4.52, x1, y1, 4.76, BRS, .015) for x0, x1, y0, y1 in ((-2.56, 2.56, 5.60, 5.67), (-2.56, 2.56, 4.37, 4.44), (-2.57, -2.49, 4.37, 5.67), (2.49, 2.57, 4.37, 5.67))]
add(text('k', c, 'Saddle', .78, (0, 5.02, 4.72), 'osB_sign', depth=.08, bold=.02, res=6))
for s in (-1, 1): add(tube('k', c, [(s * 1.8, 4.3, 4.0), (s * 1.8, 5.2, 4.55)], .035, NV, seg=5))
# ---- deck: planks on the ground (her feet stay at y 0), oak edge, two light poles and strings of bulbs
DX, DZ1 = 5.7, 12.0
q([(-DX, .03, 4.1), (DX, .03, 4.1), (DX, .03, DZ1), (-DX, .03, DZ1)], 'dtB_deck', (0, 1, 0)); 
for x0, x1, z0, z1 in ((-DX - .14, -DX, 4.1, DZ1 + .14), (DX, DX + .14, 4.1, DZ1 + .14), (-DX, DX, DZ1, DZ1 + .14)): cb(x0, x1, z0, z1, 0, .045, OKD)
for s in (-1, 1): b.lathe(LOC, s * 5.55, 11.85, [(.17, 0), (.17, .08), (.10, .14), (.055, .3), (.045, 3.5), (.08, 3.54), (.08, 3.6), (.03, 3.66), (0, 3.7)], NV, seg=8, mats=[NV] * 5 + [BRS] * 3)
def strand(p0, p1, sag, n):
    P = [tuple(p0[i] + (p1[i] - p0[i]) * k / n - (sag * math.sin(math.pi * k / n) if i == 1 else 0) for i in range(3)) for k in range(n + 1)]; add(tube('k', c, P, .010, NV, seg=3))
    for p in P[1:-1]: b.lathe(LOC, p[0], p[2], [(.025, p[1] - .01), (.055, p[1] - .10), (0, p[1] - .16)], LED, seg=5)
for x in (-1, 1): strand((x * 6.0, 4.5, 4.9), (x * 5.55, 3.55, 11.85), .45, 9)
strand((-5.55, 3.55, 11.85), (5.55, 3.55, 11.85), .5, 12)
# menu easel at the corner of the deck, readable from the plaza (big letters on dark, cream header)
EX, EZ = 3.95, 11.35
for s in (-1, 1): bx(EX + s * .60 - .04, .03, EZ - .04, EX + s * .60 + .04, 1.95, EZ + .04, OAK, .012); add(tube('k', c, [(EX + s * .60, 1.5, EZ - .03), (EX + s * .60, .04, EZ - .55)], .028, OAK, seg=5))
bx(EX - .58, .38, EZ - .025, EX + .58, 1.86, EZ + .025, NV, .012); bx(EX - .58, 1.50, EZ + .02, EX + .58, 1.86, EZ + .04, FG, .01); bx(EX - .66, 1.93, EZ - .06, EX + .66, 2.0, EZ + .06, BRS, .015)
add(text('k', c, 'MENU', .20, (EX, 1.68, EZ + .042), 'osB_sign', depth=.012, bold=.012, res=3))
for k, t_ in enumerate(('LATTE', 'KARAK', 'MOCHA', 'CAKE')): add(text('k', c, t_, .165, (EX, 1.33 - .245 * k, EZ + .027), CRM, depth=.01, bold=.012, res=2, width=.95))
cafe = place(join(out + [b.done('k', c)], 'osB_cafe'), CAFE)
# ---- bus shelter on the game's spot (4 x 1.6 m, back = -z)
b = B5(); out = []
for x in (-1.9, 1.9): bx(x - .06, 0, -.72, x + .06, 2.5, -.60, TE, .02); bx(x - .06, 0, .55, x + .06, 2.5, .67, TE, .02)
bx(-2.25, 2.5, -1.0, 2.25, 2.66, 1.0, CRM, .06); bx(-2.27, 2.54, .98, 2.27, 2.62, 1.03, TE, .01); bx(-2.0, 2.44, -.8, 2.0, 2.5, .75, OAK, .01)
q([(-1.84, .25, -.66), (1.84, .25, -.66), (1.84, 2.3, -.66), (-1.84, 2.3, -.66)], 'dtB_clearglass', (0, 0, 1)); q([(-1.9, .25, -.6), (-1.9, .25, .55), (-1.9, 2.3, .55), (-1.9, 2.3, -.6)], 'dtB_clearglass', (1, 0, 0))
for z in (-.42, -.27, -.12): bx(-1.5, .44, z - .06, 1.5, .49, z + .06, OAK, .01)
for x in (-1.2, 1.2): bx(x - .05, 0, -.45, x + .05, .44, -.1, NV, .015)
bx(1.45, .35, .5, 2.35, 2.25, .72, NV, .04); q([(1.53, .45, .725), (2.27, .45, .725), (2.27, 2.15, .725), (1.53, 2.15, .725)], 'dtB_litpanel', (0, 0, 1))
b.lathe(LOC, -2.55, .5, [(.05, 0), (.05, 3.0)], NV, seg=6); bx(-2.95, 2.75, .47, -2.15, 3.35, .53, TE, .03); add(text('k', c, 'BUS', .22, (-2.55, 3.05, .53), CRM, depth=.015, res=2))
sh = place(join(out + [b.done('k', c)], 'osB_shelter'), OS['shelter'])
v = cafe.data.vertices; say(cafe=tris([cafe]), shelter=tris([sh]), local=[round(f([p.co[i] for p in v]), 2) for i in (0, 1, 2) for f in (min, max)], degenerate=sum(p.area < 1e-8 for p in cafe.data.polygons)); save('cafe')
