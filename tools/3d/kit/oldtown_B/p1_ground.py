# Old Town B, part 1: the ground, ONE flat partition at y 0 (no stacked layers): constrained triangulation of every land,
# road, lawn and path edge, each triangle given to exactly one material. Kerbs are chamfered stones on the road edges.
# Blender (only for the triangulator):  bl.sh - p1_ground.py
import sys, os; sys.path.insert(0, os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/oldtown_B'))
from geo import *
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
roads = [[clean_ring(r) for r in p] for p in D['roads']]; grass = [clean_ring(p[0]) for p in D['grass']]
rb = [(min(q[0] for q in p[0]), min(q[1] for q in p[0]), max(q[0] for q in p[0]), max(q[1] for q in p[0])) for p in roads]
gb = [(min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p)) for p in grass]
in_road = lambda x, z: any(q[0] <= x <= q[2] and q[1] <= z <= q[3] and in_ring(x, z, p[0]) and not any(in_ring(x, z, h) for h in p[1:]) for p, q in zip(roads, rb))
in_grass = lambda x, z: any(q[0] <= x <= q[2] and q[1] <= z <= q[3] and in_ring(x, z, p) for p, q in zip(grass, gb))
def near_rock(x, z, d=40):
    """the gardens run up to the foot of the crag (not across the ramp to the Royal Mile)"""
    return x < 175 and min(seg_dist(x, z, PLAT[i], PLAT[(i + 1) % len(PLAT)]) for i in range(len(PLAT))) < d and not (x > 60 and -30 < z < 60)
OT = lambda x, z: (140 < x < 400 and -120 < z < 75) or (-80 < x < 270 and 120 < z < 290)
V, E = [], []; idx = {}
def vid(x, z):
    k = (round(x, 2), round(z, 2))
    if k not in idx: idx[k] = len(V); V.append(Vector(k))
    return idx[k]
def ring(r):
    n = len(r)
    for i in range(n):
        a, b = vid(*r[i]), vid(*r[(i + 1) % n])
        if a != b: E.append((a, b))
ring([(-380, -380), (380, -380), (380, 380), (-380, 380)])
for p in roads:
    for r in p:
        if len(r) > 2: ring(r)
for r in grass:
    if len(r) > 2: ring(r)
PO = PLAT if area2(PLAT) > 0 else PLAT[::-1]; OFF = []                     # edge of the crag gardens: the plateau's outline 40 m out
for i in range(len(PO)):
    a, b, c = PO[i - 1], PO[i], PO[(i + 1) % len(PO)]; n0, n1 = [((q[1] - p[1]) / hypot(q[0] - p[0], q[1] - p[1]), -(q[0] - p[0]) / hypot(q[0] - p[0], q[1] - p[1])) for p, q in ((a, b), (b, c))]
    t0, t1 = atan2(n0[1], n0[0]), atan2(n1[1], n1[0]); da = (t1 - t0 + pi) % (2 * pi) - pi
    for k in range(5): OFF.append((b[0] + 40 * cos(t0 + da * k / 4), b[1] + 40 * sin(t0 + da * k / 4)))
ring(OFF)
STR = []
for f in D['footLines']:
    for i in range(len(f) - 1):
        a, b = f[i], f[i + 1]; L = hypot(b[0] - a[0], b[1] - a[1]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if L < .3 or max(abs(v) for v in a + b) > 378: continue
        gr = in_grass(*m) or in_grass(*a) or in_grass(*b) or near_rock(*m)
        if not gr and not (OT(*m) and not in_road(*m)): continue
        w = 1.4 if gr else 2.3; u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-u[1], u[0]); STR.append((a, b, w, gr)); e = .25 * w
        ring([(a[0] + n[0] * w - u[0] * e, a[1] + n[1] * w - u[1] * e), (b[0] + n[0] * w + u[0] * e, b[1] + n[1] * w + u[1] * e), (b[0] - n[0] * w + u[0] * e, b[1] - n[1] * w + u[1] * e), (a[0] - n[0] * w - u[0] * e, a[1] - n[1] * w - u[1] * e)])
def strip(x, z):
    for a, b, w, gr in STR:
        if min(a[0], b[0]) - 3 < x < max(a[0], b[0]) + 3 and min(a[1], b[1]) - 3 < z < max(a[1], b[1]) + 3:
            L = hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); s = (x - a[0]) * u[0] + (z - a[1]) * u[1]; o = abs((x - a[0]) * u[1] - (z - a[1]) * u[0])
            if -.25 * w <= s <= L + .25 * w and o <= w: return 1 if gr else 2
    return 0
for k in range(-342, 380, 95):                                             # square cuts so big triangles do not span map squares
    for a, b in (((k, -380), (k, 380)), ((-380, k), (380, k))): E.append((vid(*a), vid(*b)))
v2, e2, f2, *_ = delaunay_2d_cdt(V, E, [], 0, .01); tot = 0; cnt = {}
for f in f2:
    p = [v2[i] for i in f]; x, z = sum(q.x for q in p) / 3, sum(q.y for q in p) / 3
    if max(abs(x), abs(z)) > 380: continue
    ar = abs((p[1].x - p[0].x) * (p[2].y - p[0].y) - (p[2].x - p[0].x) * (p[1].y - p[0].y)) / 2
    if ar < 1e-3: continue
    if all(in_ring(q.x, q.y, PLAT) for q in p): continue                 # under the castle plateau
    g = in_grass(x, z) or (near_rock(x, z) and not in_road(x, z)); s = strip(x, z); m = 'flags' if s == 1 and g else 'lawn' if g else 'setts' if in_road(x, z) or s == 2 else 'flags'
    tint = lambda q: {'flags': (.90, .87, .82), 'setts': (.92, .90, .88), 'lawn': (.98, .93, .86)}[m]
    c = [mul(tint(q), .88 + .12 * sin(q.x * .13 + q.y * .09) * cos(q.y * .11 - q.x * .05)) for q in p]
    if m == 'flags' and s == 1: c = [mul(q, 1.08) for q in c]
    at('b', x, z); P = [(q.x, 0.0, q.y) for q in p]; quad(m, P, UP, [(0, 0)] * 3, c); tot += ar; cnt[m] = cnt.get(m, 0) + round(ar)
at('b', 0, 0); quad('flags', [(-380, -.22, -380), (380, -.22, -380), (380, -.22, 380), (-380, -.22, 380)], UP, [(0, 0)] * 4, (.66, .63, .58))   # one sheet under everything: no dark hairlines at the joints
print('area', round(tot), cnt)
for p in roads:                                                            # kerbs, shown near her
    for r in p:
        for i in range(len(r)):
            a, b = r[i], r[(i + 1) % len(r)]; L = hypot(b[0] - a[0], b[1] - a[1])
            if L < .3 or max(abs(v) for v in a + b) > 379: continue
            U = ((b[0] - a[0]) / L, 0, (b[1] - a[1]) / L); N = (U[2], 0, -U[0]); m = max(1, int(L / 24))
            for k in range(m):
                u0, u1 = L * k / m, L * (k + 1) / m; at('d', a[0] + U[0] * (u0 + u1) / 2, a[1] + U[2] * (u0 + u1) / 2)
                box('stone', (a[0], 0, a[1]), U, UP, N, u0 - .05 * (k == 0), u1 + .05 * (k == m - 1), -.02, .085, -.17, .17, (.70, .68, .64), skip='u', ch=.03)
save('p1')
