# Downtown B, parts 3.1-3.3: the Dubai Mall's waterfront entrance in its local frame (see TASK_3_entrance.md).
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p3_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_entrance'); clear(c)
S, GO, BR = 'dtB_mallstone', 'dtB_gold', 'dtB_bronze'
out = []


def add(o): out.append(o); return o


def arch_face(fmap, want, W0, W1, Y0, Y1, A, back, m=S):
    """Stone slab front W0..W1 x Y0..Y1 with an arched opening A (polygon from arch_pts, centred); fmap(u, y, depth)."""
    n = len(A); a = A[1][0]; sill = A[0][1]; arch = A[1:] + A[:1]                     # from bottom right over the arch to bottom left
    V, F = [], []
    def q(*pts): i = len(V); V.extend(fmap(*p) for p in pts); F.append(tuple(range(i, i + len(pts))))
    q((W0, Y0, 0), (W1, Y0, 0), (W1, sill, 0), (W0, sill, 0))
    top = A[2:]                                                                        # spring right .. apex .. spring left
    spring = top[0][1]
    q((a, sill, 0), (W1, sill, 0), (W1, spring, 0), (a, spring, 0)); q((W0, sill, 0), (-a, sill, 0), (-a, spring, 0), (W0, spring, 0))
    q((a, spring, 0), (W1, spring, 0), (W1, Y1, 0), (a, Y1, 0)); q((W0, spring, 0), (-a, spring, 0), (-a, Y1, 0), (W0, Y1, 0))
    for p0, p1 in zip(top, top[1:]): q((p1[0], p1[1], 0), (p0[0], p0[1], 0), (p0[0], Y1, 0), (p1[0], Y1, 0))
    add(custom('face', c, V, F, m, want=want, closed=False))
    V, F = [], []; cen = fmap(0, (sill + spring) / 2, back / 2)                        # reveal, looking into the opening
    for p0, p1 in zip(A, A[1:] + A[:1]):
        if math.dist(p0, p1) < 1e-6: continue
        mid = fmap((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, back / 2)
        add(custom('reveal', c, [fmap(*p0, 0), fmap(*p1, 0), fmap(*p1, back), fmap(*p0, back)], [(0, 1, 2, 3)], m,
                   want=tuple(cen[i] - mid[i] for i in range(3)), closed=False))


def panel(fmap, want, A, depth, m):
    P = [p for i, p in enumerate(A) if math.dist(p, A[i - 1]) > 1e-6]
    add(custom('panel', c, [fmap(x, y, depth) for x, y in P], [tuple(range(len(P)))], m, want=want, closed=False))


def bar(fmap, p0, p1, w, d0, d1, m):
    """Flat bar between two (u, y) points: front and two sides (d0 = front depth, d1 = back depth)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; l = math.hypot(dx, dy); nx, ny = -dy / l * w / 2, dx / l * w / 2
    V = [fmap(p[0] + s * nx, p[1] + s * ny, d) for d in (d0, d1) for p in (p0, p1) for s in (-1, 1)]
    add(custom('bar', c, V, [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)], m))


def arch_trim(fmap, A, r, m):
    P = [p for i, p in enumerate(A) if math.dist(p, A[i - 1]) > 1e-6]
    add(tube('trim', c, [fmap(x, y, 0) for x, y in P], r, m, seg=6, closed=True))


# ---- 3.1 pylons
X0, X1, ZB, ZF, REC = 9.02, 14.25, -1.0, 6.77, .35
for s in (-1, 1):
    xm = s * (X0 + X1) / 2; w2 = (X1 - X0) / 2 - .06; zf = ZF - .06
    faces = [(lambda u, y, d: (xm + u, y, zf - d), (0, 0, 1), -w2, w2, 1.65, 5.3)]
    zm, zl = (ZB + zf) / 2, (zf - ZB) / 2
    for sx in (-1, 1):                                                  # the inner side starts behind the portal: centre its arch on the part you see
        inner = sx == -s; zc = 4.73 if inner else zm
        faces.append((lambda u, y, d, sx=sx, zc=zc: (xm + sx * (w2 - d), y, zc + u), (sx, 0, 0), ZB - zc, zf - zc, 1.4 if inner else 2.2, 6.7 if inner else 5.3))
    for fm, want, wa, wb, a, sill in faces:
        A = arch_pts(a, sill, 15.2, 19.2)
        arch_face(fm, want, wa, wb, .8, 21.2, A, REC); panel(fm, want, A, REC, 'dtB_litpanel'); arch_trim(fm, A, .09, GO)
        st = 1.5                                                                        # diamond lattice
        for sg in (-1, 1):
            for k in range(-4, 20):
                cl = clip(A, (0, sill + k * st), (1, sg * 1.5))
                if cl: bar(fm, (cl[0], sill + k * st + sg * 1.5 * cl[0]), (cl[1], sill + k * st + sg * 1.5 * cl[1]), .09, REC - .10, REC, GO)
    xa, xb = sorted((s * X0, s * X1))
    add(box('plinth', c, xa, 0, ZB, xb, .8, ZF, S, bev=.04, seg=1))
    for y, h, p in ((4.4, .28, .07), (20.3, .22, .07)): add(box('band', c, xa - p + .06, y, ZB, xb + p - .06, y + h, zf + p, GO, bev=.03, seg=1))
    add(box('cap', c, xa - .12, 21.2, ZB, xb + .12, 21.55, ZF + .12, S, bev=.04, seg=1))
    add(box('cap', c, xa - .30, 21.55, ZB, xb + .30, 22.0, ZF + .30, S, bev=.06, seg=1))
    add(box('sconce', c, xm - .16, 3.05, zf, xm + .16, 3.95, zf + .22, BR, bev=.03, seg=1))
    add(box('sconce_glow', c, xm - .11, 3.13, zf + .20, xm + .11, 3.87, zf + .27, 'dtB_led', bev=.02, seg=1))

# ---- 3.2 portal
PX, PZ = 9.10, 2.75                                                        # 2 cm into the pylons' side faces (9.08)
fm = lambda u, y, d: (u, y, PZ - d)
A = arch_pts(7.4, 6.9, 10.2, 14.3, seg=12)
arch_face(fm, (0, 0, 1), -PX, PX, 6.0, 18.0, A, .65); panel(fm, (0, 0, 1), A, .65, 'dtB_mallglass'); arch_trim(fm, A, .11, GO)
for k in range(-4, 5):
    cl = clip(A, (k * 1.5, 0), (0, 1))
    if cl: bar(fm, (k * 1.5, cl[0]), (k * 1.5, cl[1]), .10, .48, .65, GO)
for y in (9.0, 12.0):
    cl = clip(A, (0, y), (1, 0)); bar(fm, (cl[0], y), (cl[1], y), .16, .44, .65, GO)
add(box('cornice', c, -PX, 18.0, 1.0, PX, 18.3, PZ + .18, S, bev=.04, seg=1)); add(box('cornice', c, -PX, 18.3, 1.0, PX, 18.7, PZ + .36, S, bev=.06, seg=1))
add(box('strip', c, -PX, 14.85, PZ - .02, PX, 15.0, PZ + .08, GO, bev=.02, seg=1))
add(text('letters', c, 'THE DUBAI MALL', 1.4, (0, 16.5, PZ - .01), GO, depth=.16, bold=.012, width=15.5))
add(box('beam', c, -PX, 5.6, 1.30, PX, 6.02, PZ + .06, S, bev=.03, seg=1))

# ---- 3.3 canopy
CZ = 8.3
add(box('canopy_front', c, -8.9, 5.72, CZ - .18, 8.9, 6.1, CZ, GO, bev=.04, seg=1))
add(box('canopy_led', c, -8.7, 5.69, CZ - .13, 8.7, 5.73, CZ - .05, 'dtB_led', bev=0))
for k in range(9):
    x = -8.8 + 17.6 * k / 8
    V = [(x + sx * .05, y, z) for sx in (-1, 1) for y, z in ((6.05, PZ), (5.62, PZ), (5.80, CZ - .1), (6.05, CZ - .1))]
    add(custom('rib', c, V, [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], BR))
add(custom('canopy_glass', c, [(-8.9, 6.09, PZ), (8.9, 6.09, PZ), (8.9, 6.09, CZ - .1), (-8.9, 6.09, CZ - .1)], [(0, 1, 2, 3)], 'dtB_clearglass', want=(0, 1, 0), closed=False))
for x in (-8.25, 8.25): add(tube('rod', c, [(x, 10.6, PZ - .05), (x, 6.05, CZ - .3)], .05, GO, seg=6))
for s in (-1, 1): xa, xb = sorted((s * 8.88, s * 9.10)); add(box('jamb', c, xa, 0, 1.25, xb, 5.62, 1.95, S, bev=0))      # closes the slit at each pylon
# glazed wall
GZ, DX, DR = 1.52, 5.4, 1.55
def pane(x0, x1, y0, y1): add(custom('pane', c, [(x0, y0, GZ), (x1, y0, GZ), (x1, y1, GZ), (x0, y1, GZ)], [(0, 1, 2, 3)], 'dtB_clearglass', want=(0, 0, 1), closed=False))
pane(-PX, PX, 3.6, 5.6)
edges = [-PX, -DX - DR, -DX + DR, -DR, DR, DX - DR, DX + DR, PX]
for x0, x1 in zip(edges[::2], edges[1::2]): pane(x0, x1, .1, 3.45); add(box('sill', c, x0, .03, GZ - .05, x1, .16, GZ + .05, GO, bev=0))
for x in edges: add(box('post', c, x - .05, .03, GZ - .07, x + .05, 3.45, GZ + .07, GO, bev=0))
for k in range(-5, 6): add(box('mull', c, k * 1.6 - .035, 3.6, GZ - .06, k * 1.6 + .035, 5.6, GZ + .06, GO, bev=0))
add(box('transom', c, -PX, 3.42, GZ - .09, PX, 3.62, GZ + .09, GO, bev=.02, seg=1))
# revolving doors on the game's solids
for x in (-DX, 0, DX):
    cz = 2.2
    add(lathe('drum_top', c, [(0, 3.1), (DR + .03, 3.1), (DR + .05, 3.14), (DR + .05, 3.36), (DR, 3.4), (0, 3.4)], (x, 0, cz), GO, seg=28))
    add(lathe('drum_led', c, [(1.0, 3.085), (1.12, 3.085), (1.12, 3.11)], (x, 0, cz), 'dtB_led', seg=20, caps=False))
    for sx in (-1, 1):
        an = [math.radians(-48 + 96 * k / 6) for k in range(7)]; P = [(x + sx * DR * math.cos(a), cz + DR * math.sin(a)) for a in an]
        V = [(px, y, pz) for y in (.05, 3.1) for px, pz in P]
        o = add(custom('drum_glass', c, V, [(k, k + 1, k + 8, k + 7) for k in range(6)], 'dtB_clearglass', want=(sx, 0, 0), closed=False))
        for px, pz in (P[0], P[-1]): add(tube('jamb', c, [(px, .03, pz), (px, 3.12, pz)], .05, GO, seg=6))
    add(tube('shaft', c, [(x, .03, cz), (x, 3.12, cz)], .06, GO, seg=8))
    for q in range(4):
        a = math.radians(28 + 90 * q); ca, sa = math.cos(a), math.sin(a); r = 1.43
        add(custom('wing', c, [(x, .2, cz), (x + r * ca, .2, cz + r * sa), (x + r * ca, 3.0, cz + r * sa), (x, 3.0, cz)], [(0, 1, 2, 3)], 'dtB_clearglass', closed=False))
        add(tube('wing_frame', c, [(x + .05 * ca, .14, cz + .05 * sa), (x + r * ca, .14, cz + r * sa), (x + r * ca, 3.03, cz + r * sa), (x + .05 * ca, 3.03, cz + .05 * sa)], .035, GO, seg=5))
        add(tube('push', c, [(x + .35 * ca, 1.1, cz + .35 * sa), (x + 1.2 * ca, 1.1, cz + 1.2 * sa)], .03, BR, seg=5))
# shallow real lobby behind the glass
LB = -6.5
add(custom('lobby_back', c, [(-9, 0, LB), (9, 0, LB), (9, 6, LB), (-9, 6, LB)], [(0, 1, 2, 3)], 'dtB_shopwin', want=(0, 0, 1), closed=False))
add(custom('lobby_floor', c, [(-9, .04, LB), (9, .04, LB), (9, .04, 1.5), (-9, .04, 1.5)], [(0, 1, 2, 3)], 'dtB_marble', want=(0, 1, 0), closed=False))
add(custom('lobby_ceil', c, [(-9, 5.58, LB), (9, 5.58, LB), (9, 5.58, 1.5), (-9, 5.58, 1.5)], [(0, 1, 2, 3)], 'dtB_lobby', want=(0, -1, 0), closed=False))
for s in (-1, 1): add(custom('lobby_side', c, [(s * 8.97, 0, LB), (s * 8.97, 0, 1.5), (s * 8.97, 5.6, 1.5), (s * 8.97, 5.6, LB)], [(0, 1, 2, 3)], 'dtB_lobby', want=(-s, 0, 0), closed=False))
for x in (-6, -2, 2, 6): add(box('lobby_light', c, x - .12, 5.45, LB + .6, x + .12, 5.57, 1.0, 'dtB_led', bev=0))
for x in (-2.7, 2.7): add(lathe('lobby_col', c, [(.42, .04), (.42, .3), (.32, .36), (.30, 5.1), (.42, 5.25), (.42, 5.58)], (x, 0, -3.4), S, seg=14, caps=False))
# forecourt: marble cells and gold inlay cut into ONE level (no stacked sheets)
def cuts(lo, hi, lines): q = [lo] + [v for l in lines for v in (l - .05, l + .05)] + [hi]; return [(q[i], q[i + 1], i % 2 == 1) for i in range(len(q) - 1)]
Vm, Fm, Vg, Fg = [], [], [], []; F0, F1 = 1.5, 13.0
for x0, x1, gx in cuts(-8.95, 8.95, (-8.4, -4.2, 0, 4.2, 8.4)):
    for z0, z1, gz in cuts(F0, F1, (4.4, 8.4, 12.45)):
        V, F = (Vg, Fg) if gx or gz else (Vm, Fm); i = len(V)
        V += [(x0, .04, z0), (x1, .04, z0), (x1, .04, z1), (x0, .04, z1)]; F.append((i, i + 1, i + 2, i + 3))
add(custom('court', c, Vm, Fm, 'dtB_marble', want=(0, 1, 0), closed=False)); add(custom('inlay', c, Vg, Fg, GO, want=(0, 1, 0), closed=False))
for (xa, za), (xb, zb), w in (((-8.95, F1), (8.95, F1), (0, 0, 1)), ((-8.95, F0), (-8.95, F1), (-1, 0, 0)), ((8.95, F0), (8.95, F1), (1, 0, 0))):
    add(custom('court_edge', c, [(xa, 0, za), (xb, 0, zb), (xb, .04, zb), (xa, .04, za)], [(0, 1, 2, 3)], 'dtB_marble', want=w, closed=False))
# infill between the right pylon and the first pier (mall line there: z = 1.5 + 0.1127 (x - 11.27))
zl = lambda x: 1.5 + .1127 * (x - 11.27)
for y0, y1, i0 in ((0, .35, .20), (.35, 5.5, .30), (5.5, 6.02, 0.0)):
    add(plan_prism('infill', c, [(14.1, zl(14.1) - i0), (17.8, zl(17.8) - i0), (17.8, zl(17.8) - .9), (14.1, zl(14.1) - .9)], y0, y1, S))
z0_ = lambda x: zl(x) - .30
def poster(x0, x1, y0, y1, d0, d1, m, uv=False):
    o = add(custom('poster', c, [(x, y, z0_(x) + d) for d in (d0, d1) for y in (y0, y1) for x in (x0, x1)],
                   [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)], m)); return o
poster(14.95, 17.05, 1.0, 4.3, -.02, .10, BR); poster(15.07, 16.93, 1.12, 4.18, .08, .115, 'dtB_litpanel')
poster(15.55, 16.45, 2.2, 3.5, .10, .14, 'dtB_teal')
n_parts = len(out); ent = place(join(out, 'dtB_entrance'), DATA['ent'])
result = {'parts_joined': n_parts, 'tris': tris([ent]), 'mats': len(ent.data.materials)}
