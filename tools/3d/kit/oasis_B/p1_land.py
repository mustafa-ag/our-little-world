# Oasis B, part 1.1: the ground, one flat partition (same method as downtown_B/p1_land.py: constrained Delaunay, each
# triangle classified once, so nothing overlaps or flickers). paving / plaza / band / road / paint at y 0, kerb .05, lawn .04,
# pool -.03. Our own additions: the plaza round SO2 and the café (promenade tile with a terracotta band), a zebra crossing on
# the tower's axis, the café terrace paved over the little service road (the game puts the café tables there), and desert
# outside the 640 m map square (buildings stand up to 380 m out; before, they floated over nothing).
import os, json, math
import numpy as np
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
L = {}; exec(open(KIT + 'oasis_B/lib.py').read(), L); globals().update({k: v for k, v in L.items() if not k.startswith('__')})
FACT['osB_sand'] = ((.62, .40, .20), .95, 0, {})
D = OS; H = D['half']; KERB, KERB_R = .25, 330.0
Y = {'kerb': .05, 'lawn': .04, 'pool': -.03}; MAT = {'kerb': 'dtB_kerb', 'paint': 'dtB_roadpaint', 'paving': 'dtB_paving', 'plaza': 'dtB_promenade', 'band': 'dtB_terracotta', 'road': 'dtB_asphalt', 'lawn': 'dtB_lawn', 'pool': 'dtB_poolwater'}
def box_ring(o, x0, z0, x1, z1): return [tw(o, x0, z0), tw(o, x1, z0), tw(o, x1, z1), tw(o, x0, z1)]
PZ = box_ring(CR, -36, -16.4, 36, 54); _a, _d = (-59.6, -6.27), (.5915, .8063); _q = lambda s_, w: (_a[0] + _d[0] * s_ - _d[1] * w, _a[1] + _d[1] * s_ + _d[0] * w); TER = [_q(0, -6), _q(14, -6), _q(14, 6), _q(0, 6)]; DK = box_ring(CAFE, -6.4, 3.9, 6.4, 12.8)   # DK: under the cafe deck
V, F, vid = [], [], {}
def vi(p):
    k = (round(p[0], 3), round(p[1], 3))
    if k not in vid: vid[k] = len(V); V.append(k)
    return vid[k]
def add(r):
    idx = [vi(p) for p in clean_ring(r)]; idx = [a for j, a in enumerate(idx) if a != idx[j - 1]]
    if len(idx) >= 3: F.append(idx)
KEYS = (('land', 'land'), ('road', 'roads'), ('lawn', 'grass'), ('pool', 'pools'))
for kind, key in KEYS:
    for poly in D[key]:
        for r in rings_of(poly): add(r)
GARD = []
for b in D['L']:
    if b['h'] < 11 and abs(area(b['r'])) < 400: r = clean_ring(b['r']); r = r if area(r) > 0 else r[::-1]; GARD.append(grow(r, 2.4)); add(GARD[-1])
def rect(a, b, off, w):
    dx, dz = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dz) or 1; nx, nz = -dz / n, dx / n; o1, o2 = off - w / 2, off + w / 2
    return [(a[0] + nx * o1, a[1] + nz * o1), (b[0] + nx * o1, b[1] + nz * o1), (b[0] + nx * o2, b[1] + nz * o2), (a[0] + nx * o2, a[1] + nz * o2)]
PAINT = []
for rl in D['roadLines']:
    P_, w = rl['p'], rl['w']; ph = 0.0
    if w < 8: continue
    for off in ((-w / 6, w / 6) if w >= 10 else (0.0,)):
        ph = 0.0
        for a, b in zip(P_, P_[1:]):
            Ls = math.dist(a, b); t = 0.0
            while t < Ls:
                on = ph % 7.0 < 3.0; step = min((3.0 - ph % 7.0) if on else (7.0 - ph % 7.0), Ls - t)
                if on and step > .6:
                    q = lambda s: (a[0] + (b[0] - a[0]) * s / Ls, a[1] + (b[1] - a[1]) * s / Ls); PAINT.append(rect(q(t), q(t + step), off, .16))
                t += step; ph += step
for x, z, a in D['zebra']:
    u = (math.sin(a), math.cos(a)); PAINT.append(rect((x - u[0] * 1.6, z - u[1] * 1.6), (x + u[0] * 1.6, z + u[1] * 1.6), 0, .5))
# the axis crossing: walk the tower's axis over the ring road and stripe it
road_rings = [[clean_ring(r) for r in rings_of(p)] for p in D['roads']]
def onroad(x, z): return any(sum(inside((x, z), r) for r in p) % 2 for p in road_rings)
zs = [z / 10 for z in range(217, 340) if onroad(*tw(CR, 0, z / 10))]; za, zb = min(zs), max(zs); k = 0; z = za + .45
while z < zb - .3: PAINT.append([tw(CR, -1.9, z), tw(CR, 1.9, z), tw(CR, 1.9, z + .5), tw(CR, -1.9, z + .5)]); z += 1.0; k += 1
for r in PAINT:
    idx = [vi(p) for p in r]
    if len(set(idx)) == 4: F.append(idx)
Ecs = []
def ring_edges(r):
    for j in range(len(r)): Ecs.append((vi(r[j - 1]), vi(r[j])))
PZr = PZ if area(PZ) > 0 else PZ[::-1]; PZi = grow(PZr, -.35); ring_edges(PZr); ring_edges(PZi); ring_edges(TER); ring_edges(DK)
road_E = []
for poly in D['roads']:
    for i, r in enumerate(rings_of(poly)):
        r = clean_ring(r); r = r if (area(r) > 0) == (i == 0) else r[::-1]
        for j in range(len(r)): road_E.append((r[j - 1], r[j]))
road_E = [(a, b) for a, b in road_E if min(zone_d(*a), zone_d(*b)) < KERB_R and not border_edge(a, b, H)]
for a, b in road_E:
    dx, dz = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dz) or 1; o = (dz / n * KERB, -dx / n * KERB); p, q = (a[0] + o[0], a[1] + o[1]), (b[0] + o[0], b[1] + o[1])
    if math.dist(p, q) > .05: Ecs.append((vi(p), vi(q)))
kd_road = shore_kd(road_E, .1)
OV, OE, OF, *_ = geometry.delaunay_2d_cdt([Vector(v) for v in V], Ecs, F, 0, 1e-4, True)
CEN = np.array([[sum(OV[i][k] for i in f) / len(f) for k in (0, 1)] for f in OF])
def pip(P, r):
    r = np.asarray(r); x0, z0 = r[:, 0], r[:, 1]; x1, z1 = np.roll(x0, -1), np.roll(z0, -1); ins = np.zeros(len(P), bool); lo, hi = r.min(0), r.max(0)
    sel = np.where((P[:, 0] >= lo[0]) & (P[:, 0] <= hi[0]) & (P[:, 1] >= lo[1]) & (P[:, 1] <= hi[1]))[0]
    if not len(sel): return ins
    px, pz = P[sel, 0][:, None], P[sel, 1][:, None]; cr = ((z0 > pz) != (z1 > pz)) & (px < (x1 - x0) * (pz - z0) / np.where(z1 == z0, 1e-12, z1 - z0) + x0); ins[sel] = (cr.sum(1) % 2) == 1; return ins
mem = {}
for kind, key in KEYS:
    m = np.zeros(len(CEN), bool)
    for poly in D[key]:
        par = np.zeros(len(CEN), bool)
        for r in rings_of(poly):
            r = clean_ring(r)
            if len(r) >= 3: par ^= pip(CEN, r)
        m |= par
    mem[kind] = m
paint = np.zeros(len(CEN), bool)
for r in PAINT: paint |= pip(CEN, r)
inP, inPi, inT = pip(CEN, PZr), pip(CEN, PZi), pip(CEN, TER) | pip(CEN, DK); cls = []; garden = np.zeros(len(CEN), bool)
for r in GARD: garden |= pip(CEN, r)
BIG = [rl['p'] for rl in D['roadLines'] if rl['w'] >= 10]
def median(p): return len(BIG) > 1 and all(min(segd(p, q[j - 1], q[j]) for j in range(1, len(q))) < 10.5 for q in BIG[:2])
for i in range(len(CEN)):
    ld = mem['land'][i]
    if mem['pool'][i] and ld: k_ = 'pool'
    elif inT[i]: k_ = 'plaza'
    elif mem['road'][i]: k_ = 'paint' if paint[i] else 'road'
    elif not ld: k_ = None
    elif kd_road.find((*CEN[i], 0))[2] < KERB: k_ = 'kerb'
    elif mem['lawn'][i] or garden[i] or median(CEN[i]): k_ = 'lawn'
    elif inP[i]: k_ = 'plaza' if inPi[i] else 'band'
    else: k_ = 'paving'
    cls.append(k_)
c = coll('osB_ground'); clear(c)
from collections import defaultdict
fb = defaultdict(list); ec = defaultdict(set)
for f, k_ in zip(OF, cls):
    if k_: fb[k_].append(f)
    for j in range(len(f)): ec[(min(f[j - 1], f[j]), max(f[j - 1], f[j]))].add(k_)
def bnd(k_): return [(f[j - 1], f[j]) for f in fb[k_] for j in range(len(f)) if ec[(min(f[j - 1], f[j]), max(f[j - 1], f[j]))] != {k_}]
stats = {}
for k_, fl in fb.items():
    y = Y.get(k_, 0.0); used = sorted({i for f in fl for i in f}); m = {i: n for n, i in enumerate(used)}
    Vk = [(OV[i][0], y, OV[i][1]) for i in used]; Fk = [[m[i] for i in f][::-1] for f in fl]; nt = len(Fk)
    if y:
        for a, b in bnd(k_):
            A, B = OV[a], OV[b]; i0 = len(Vk); lo, hi = min(0, y), max(0, y); Vk += [(A[0], lo, A[1]), (B[0], lo, B[1]), (B[0], hi, B[1]), (A[0], hi, A[1])]; q = [i0, i0 + 1, i0 + 2, i0 + 3]; Fk.append(q[::-1] if y > 0 else q)
    mk = [MAT[k_]] + (['dtB_kerb'] if k_ in ('lawn', 'pool') else []); o = mesh_from('osB_g_' + k_, c, Vk, Fk, mk, [0] * nt + [len(mk) - 1] * (len(Fk) - nt)); stats[k_] = tris([o])
# desert apron, with long low dunes to end the view
b = [(-H, -H), (H, -H), (H, H), (-H, H)]; V2, F2 = [], []; N = 24
def ringpts(R, sq):
    P = []
    for i in range(4 * N):
        s, t = divmod(i, N); t = t / N * 2 - 1; p = [(t, -1), (1, t), (-t, 1), (-1, -t)][s]
        if not sq: l = math.hypot(*p); p = (p[0] / l, p[1] / l)
        P.append((p[0] * R, p[1] * R))
    return P
RG = [(H, 1, 0), (430, 1, -.02), (560, 0, .4), (700, 0, 7), (820, 0, 13), (980, 0, 4)]; RG[2] = (640, 0, .3)
for j, (R_, sq, y) in enumerate(RG):
    for i, p in enumerate(ringpts(R_, sq)):
        hgt = y * (.55 + .45 * math.sin(i * .41 + j) + .35 * math.sin(i * .17 + 2)) if j > 2 else y; V2.append((p[0], max(-.02, hgt) if j else 0.0, p[1]))
for j in range(len(RG) - 1):
    for i in range(4 * N): a, d = j * 4 * N + i, j * 4 * N + (i + 1) % (4 * N); F2.append((a, d, d + 4 * N, a + 4 * N))
o = mesh_from('osB_g_desert', c, V2, F2, ['osB_sand'], [0] * len(F2), smooth=True); up = sum(p.normal.z > 0 for p in o.data.polygons)
if up < len(F2) / 2: [p.flip() for p in o.data.polygons]
stats['desert'] = tris([o]); neg = {o.name: sum(1 for p in o.data.polygons if p.normal.z < -.5) for o in c.objects}
say(tris=stats, total=sum(stats.values()), crossing=[za, zb, k], down_faces=neg, bb={o.name: bb(o) for o in c.objects}); save('ground')
