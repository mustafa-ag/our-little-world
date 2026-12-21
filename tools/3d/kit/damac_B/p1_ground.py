# Damac B, part 1: the ground. One constrained Delaunay triangulation of every outline (roads, footways, lots, beach rings, lawn, desert),
# each triangle classified by its centre, one flat partition at y = 0 (nothing stacked), then kerbs, terracotta edge, foam, road dashes.
# Collection dm_ground. Cache for other parts: cache/ground.json.
import os, time
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/damac_B/lib.py')).read(), L); globals().update({k: v for k, v in L.items() if not k.startswith('__')})
import numpy as np
from collections import defaultdict
t0 = time.time(); H = D['half']; V = []; E = []; idx = {}
def vi(p):
    p = (max(-H, min(H, p[0])), max(-H, min(H, p[1]))); k = (round(p[0], 2), round(p[1], 2))
    if k not in idx: idx[k] = len(V); V.append(k)
    return idx[k]
def line(P, closed=False):
    I = [vi(p) for p in P]
    for a, b in zip(I, I[1:] + (I[:1] if closed else [])):
        if a != b: E.append((a, b))
HOUSES = [h[:3] for k in ('th_a', 'th_b', 'th_c') for h in D[k]]
rect = lambda o, x0, z0, x1, z1: [to_world(o, *p) for p in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
line([(-H, -H), (H, -H), (H, H), (-H, H)], True)
# --- roads: offset outlines with mitred joints, half-round ends
WALK = 2.0
def clean(P):
    o = [tuple(P[0])]
    for p in P[1:]:
        if math.dist(p, o[-1]) > .6: o.append(tuple(p))
    return o
LINES = [(l['w'] / 2, clean(l['p'])) for l in D['lines']]; LINES = [(w, p) for w, p in LINES if len(p) > 1 and all(abs(c) <= H + 90 for q in p for c in q)]
def offset(P, d):
    o = []
    for i in range(len(P)):
        a = Vector(P[max(i - 1, 0)]); p = Vector(P[i]); b = Vector(P[min(i + 1, len(P) - 1)]); d0 = (p - a) if i else (b - p); d1 = (b - p) if i < len(P) - 1 else (p - a); d0, d1 = d0.normalized(), d1.normalized()
        n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x)); m = (n0 + n1); m = m.normalized() if m.length > .05 else n0; o.append(tuple(p + m * d / max(.45, m.dot(n0))))
    return o
for w, P in LINES:
    for ww in (w, w + WALK):
        for s in (-1, 1): line(offset(P, s * ww))
        for q, r in ((P[0], P[1]), (P[-1], P[-2])):
            a0 = math.atan2(q[1] - r[1], q[0] - r[0]); line([(q[0] + ww * math.cos(a0 + math.pi * (k / 10 - .5)), q[1] + ww * math.sin(a0 + math.pi * (k / 10 - .5))) for k in range(11)])
S = np.array([(*a, *b, w) for w, P in LINES for a, b in zip(P, P[1:])])
def road_d(X, Z):
    out = np.full(len(X), 1e9); dx, dz = S[:, 2] - S[:, 0], S[:, 3] - S[:, 1]; l2 = np.maximum(dx * dx + dz * dz, 1e-9)
    for i in range(0, len(X), 4000):
        x, z = X[i:i + 4000, None], Z[i:i + 4000, None]; t = np.clip(((x - S[:, 0]) * dx + (z - S[:, 1]) * dz) / l2, 0, 1); out[i:i + 4000] = (np.hypot(x - S[:, 0] - dx * t, z - S[:, 1] - dz * t) - S[:, 4]).min(1)
    return out
# --- houses that stand on another street: their lot interrupts it
ang = np.linspace(0, 2 * math.pi, 289)[:-1]; ring = lambda off: [(C[0] + math.cos(a) * (rad(a) + off), C[1] + math.sin(a) * (rad(a) + off)) for a in ang]
OFFR = [-1.8, 1.1, 6.8, 7.15, 10.2]
wob = lambda a: .35 * math.sin(a * 9 + 1) + .25 * math.sin(a * 23)
for o in OFFR: line([(C[0] + math.cos(a) * (rad(a) + o + (wob(a) if o == 1.1 else 0)), C[1] + math.sin(a) * (rad(a) + o + (wob(a) if o == 1.1 else 0))) for a in ang], True)
LOT = (-4.7, -6.6, 4.7, 7.5); chk = [(x, z) for x in np.linspace(LOT[0], LOT[2], 6) for z in np.linspace(LOT[1], LOT[3], 9)]
lots = []
for h in HOUSES:
    q = np.array([to_world(h, *p) for p in chk]); 
    if road_d(q[:, 0], q[:, 1]).min() < -.25: lots.append(h); line(rect(h, *LOT), True)
    line(rect(h, -3.8, -5.3, 3.8, 5.3), True)
# --- Mama's plot
line(rect(MO, -5.4, 5.9, 5.4, 10.6), True); line(rect(MO, -.8, 10.6, .8, 12.4), True); line(rect(MO, -5.3, -5.8, 5.3, 5.7), True)
# --- palm pits where a palm stands on hard ground
pal = [m for k in D['kids'] if k.get('bb') and k['bb'][1][1] == 8 for m in k['M']]; PX = np.array([(p[0], p[2]) for p in pal]); rdp = road_d(PX[:, 0], PX[:, 1])
offl = lambda x, z: math.hypot(x - C[0], z - C[1]) - rad(math.atan2(z - C[1], x - C[0]))
pits = [i for i in range(len(pal)) if rdp[i] < WALK - .3 or offl(*PX[i]) < 11.2]
for i in pits: line([(PX[i][0] + .95 * math.cos(k / 8 * 6.28319), PX[i][1] + .95 * math.sin(k / 8 * 6.28319)) for k in range(8)], True)
# --- lawn outline: marching squares over a soft field (houses, streets, the lagoon ring), smoothed
g = 5.0; N = int(2 * H / g) + 1; gx = -H + np.arange(N) * g; X, Zz = np.meshgrid(gx, gx); fl = np.full((N, N), -99.)
for h in HOUSES + [MO]: fl = np.maximum(fl, 19 - np.hypot(X - h[0], Zz - h[1]))
A = np.arctan2(Zz - C[1], X - C[0]); fl = np.maximum(fl, np.interp(A % (2 * math.pi), np.linspace(0, 2 * math.pi, 361), [*D['rad'], D['rad'][0]]) + 34 + 7 * np.sin(A * 3) + 4 * np.sin(A * 7 + 1) - np.hypot(X - C[0], Zz - C[1]))
for _ in range(3): fl = (fl + np.roll(fl, 1, 0) + np.roll(fl, -1, 0) + np.roll(fl, 1, 1) + np.roll(fl, -1, 1)) / 5
fl[0] = fl[-1] = -50; fl[:, 0] = fl[:, -1] = -50; seg = {}
def cut(i0, j0, i1, j1): a, b = fl[j0, i0], fl[j1, i1]; t = a / (a - b); return (round(gx[i0] + (gx[i1] - gx[i0]) * t, 3), round(gx[j0] + (gx[j1] - gx[j0]) * t, 3))
nxt = defaultdict(list)
for j in range(N - 1):
    for i in range(N - 1):
        c_ = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; s_ = [fl[q[1], q[0]] > 0 for q in c_]
        if all(s_) or not any(s_): continue
        ex = [cut(*c_[k], *c_[(k + 1) % 4]) for k in range(4) if s_[k] != s_[(k + 1) % 4]]; en = [s_[k] for k in range(4) if s_[k] != s_[(k + 1) % 4]]
        for k in range(0, len(ex)):
            if en[k]: nxt[ex[k]].append(ex[(k + 1) % len(ex)] if True else 0)
LOOPS = []; used = set()
for s0 in list(nxt):
    if s0 in used: continue
    P = [s0]; used.add(s0); q = nxt[s0][0]
    while q != s0 and q in nxt and q not in used: P.append(q); used.add(q); q = nxt[q][0]
    if len(P) < 8: continue
    P = P[::2]
    for _ in range(1): P = [((a[0] * k + b[0] * (4 - k)) / 4, (a[1] * k + b[1] * (4 - k)) / 4) for a, b in zip(P, P[1:] + P[:1]) for k in (3, 1)]
    LOOPS.append(P); line(P, True)
print('GROUND in', len(V), 'verts', len(E), 'edges', 'lots on roads', len(lots), 'pits', len(pits), 'lawn loops', len(LOOPS), round(time.time() - t0, 1), 's')
OV, OE, OF, *_ = geometry.delaunay_2d_cdt([Vector(v) for v in V], E, [], 0, 1e-3, False)
P2 = np.array([(v.x, v.y) for v in OV]); T_ = np.array([f[:3] for f in OF]); cen = P2[T_].mean(1); cx, cz = cen[:, 0], cen[:, 1]; n = len(cen); print('CDT', len(OV), n, round(time.time() - t0, 1), 's')
def in_rects(hs, r):
    out = np.zeros(n, bool)
    for h in hs:
        near = np.where((np.abs(cx - h[0]) < 14) & (np.abs(cz - h[1]) < 14))[0]; c_, s_ = math.cos(h[2]), math.sin(h[2]); dx, dz = cx[near] - h[0], cz[near] - h[1]; lx, lz = dx * c_ - dz * s_, dx * s_ + dz * c_
        out[near[(lx > r[0]) & (lx < r[2]) & (lz > r[1]) & (lz < r[3])]] = True
    return out
def pip(r):
    r = np.asarray(r); a, b = r, np.roll(r, -1, 0); out = np.zeros(n, int)
    for i in range(0, n, 3000): px, pz = cx[i:i + 3000, None], cz[i:i + 3000, None]; out[i:i + 3000] = (((a[:, 1] > pz) != (b[:, 1] > pz)) & (px < (b[:, 0] - a[:, 0]) * (pz - a[:, 1]) / np.where(a[:, 1] == b[:, 1], 1e-12, b[:, 1] - a[:, 1]) + a[:, 0])).sum(1)
    return out % 2 == 1
an = np.arctan2(cz - C[1], cx - C[0]); off = np.hypot(cx - C[0], cz - C[1]) - np.interp(an % (2 * math.pi), np.linspace(0, 2 * math.pi, 361), [*D['rad'], D['rad'][0]]); rd = road_d(cx, cz)
lawn = np.zeros(n, bool)
for P in LOOPS: lawn ^= pip(P)
cls = np.full(n, 'desert', dtype=object); cls[lawn] = 'lawn'; cls[rd < WALK] = 'paving'; cls[off < 10.2] = 'promenade'; cls[off < 7.15] = 'edge'; cls[off < 6.8] = 'sand'
wo = np.array([wob(a) for a in an]); cls[off < 1.1 + wo] = 'wetsand'; cls[rd < 0] = 'asphalt'; lo = in_rects(lots, LOT); cls[lo & (rd < 0)] = 'lawn'
pc = np.array([PX[i] for i in pits]); 
for i in range(0, n, 3000): near = (np.hypot(cx[i:i + 3000, None] - pc[:, 0], cz[i:i + 3000, None] - pc[:, 1]).min(1) < .95); k = np.arange(i, min(n, i + 3000)); cls[k[near]] = 'pit'
cls[in_rects([MO], (-5.4, 5.9, 5.4, 10.6))] = 'lawn'; cls[in_rects([MO], (-.8, 10.6, .8, 12.4)) & (off > 7.15)] = 'paving'
cls[in_rects(HOUSES, (-3.8, -5.3, 3.8, 5.3)) | in_rects([MO], (-5.3, -5.8, 5.3, 5.7)) | (off < -1.8)] = None
MATN = dict(desert='dmB_desert', lawn='dmB_lawn', paving='dmB_paving', promenade='dmB_promenade', sand='dmB_sand', wetsand='dmB_wetsand', asphalt='dmB_asphalt', edge='dmB_paint', pit='dmB_paint')
c = coll('dm_ground'); area = {}
for k, m in MATN.items():
    f = T_[cls == k]; 
    if not len(f): continue
    bm = bmesh.new(); u = np.unique(f); mp = {int(a): bm.verts.new(G(P2[a][0], 0, P2[a][1])) for a in u}
    for t in f: 
        q = [mp[int(a)] for a in t]; e1, e2 = q[1].co - q[0].co, q[2].co - q[0].co
        try: bm.faces.new(q if e1.cross(e2).z > 0 else q[::-1])
        except ValueError: pass
    area[k] = round(sum(x.calc_area() for x in bm.faces)); bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges, delimit=set()); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    F_ = [[v.index for v in x.verts] for x in bm.faces] if not bm.verts.index_update() else 0; b = B(0); b.add(m, [(v.co.x, v.co.z, -v.co.y) for v in bm.verts], F_, {'edge': (.62, .22, .09), 'pit': (.10, .055, .03)}.get(k)); bm.free(); o = b.obj('g_' + k, c, weighted=False); print('  ', k, len(o.data.polygons), 'tris', area[k], 'm2')
# --- boundaries -> kerbs (road), low edging (lawn against paving), pit rims
ed = defaultdict(list)
for i, t in enumerate(T_):
    for a, b_ in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): ed[(min(a, b_), max(a, b_))].append((cls[i], i))
def chains(sel):
    adj = defaultdict(list)
    for a, b_ in sel: adj[a].append(b_); adj[b_].append(a)
    seen = set(); out = []
    for st in sorted(adj, key=lambda q: len(adj[q]) == 2):
        for q in adj[st]:
            if (min(st, q), max(st, q)) in seen: continue
            P = [st, q]; seen.add((min(st, q), max(st, q)))
            while len(adj[P[-1]]) == 2:
                r = [w for w in adj[P[-1]] if (min(P[-1], w), max(P[-1], w)) not in seen]
                if not r: break
                seen.add((min(P[-1], r[0]), max(P[-1], r[0]))); P.append(r[0])
            out.append(P)
    return out
def strip(b, P, w, h, col, lod):
    """A low rounded strip centred on a polyline of vertex ids (3 faces near, 1 far)."""
    Q = [Vector(P2[a]) for a in P]; Q = [Q[0]] + [q for q, r in zip(Q[1:], Q) if (q - r).length > .05]
    if len(Q) < 2: return
    R0 = [Q[0]]                                                                            # straighten nearly straight runs
    for i in range(1, len(Q) - 1):
        if abs((Q[i] - R0[-1]).normalized().angle_signed((Q[i + 1] - Q[i]).normalized(), 0)) > .03 or (Q[i] - R0[-1]).length > 60: R0.append(Q[i])
    Q = R0 + [Q[-1]]; clo = (Q[0] - Q[-1]).length < .06; prof = [(-w / 2, 0), (-w / 2 + .02, h), (w / 2 - .02, h), (w / 2, 0)] if lod == 0 else [(-w / 2, h * .6), (w / 2, h * .6)]; V_ = []; F_ = []
    for i, p in enumerate(Q):
        d0 = (p - Q[i - 1]) if i else ((Q[-1] - Q[-2]) if clo else (Q[1] - p)); d1 = (Q[i + 1] - p) if i < len(Q) - 1 else ((Q[1] - Q[0]) if clo else d0); d0, d1 = d0.normalized(), d1.normalized(); n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x)); m = n0 + n1; m = m.normalized() if m.length > .1 else n0; k = 1 / max(.5, m.dot(n0))
        V_ += [(p.x + m.x * q * k, y, p.y + m.y * q * k) for q, y in prof]
    r = len(prof)
    for i in range(len(Q) - 1): F_ += [[i * r + j, i * r + j + 1, (i + 1) * r + j + 1, (i + 1) * r + j] for j in range(r - 1)]
    a, b_, c_ = (Vector(V_[q]) for q in F_[len(F_) // 2][:3])
    if (b_ - a).cross(c_ - a).y < 0: F_ = [f[::-1] for f in F_]
    b.add('dmB_paint', V_, F_, col, smooth=False)
kb = B(0); nk = 0
kerb = [e for e, s_ in ed.items() if sum(q == 'asphalt' for q, _ in s_) == 1 and len(s_) == 2]; near = [e for e in kerb if min(math.dist(P2[e[0]], SP), math.dist(P2[e[1]], SP)) < 170]; far = list(set(kerb) - set(near))
for P in chains(near): strip(kb, P, .20, .045, 'kerb', 0); nk += 1
for P in chains(far): strip(kb, P, .22, .045, 'kerb', 1)
for P in chains([e for e, s_ in ed.items() if {q for q, _ in s_} >= {'pit'} and len({q for q, _ in s_}) == 2]): strip(kb, P, .14, .05, 'kerb', 0 if math.dist(P2[P[0]], SP) < 120 else 1)
for P in chains([e for e, s_ in ed.items() if {q for q, _ in s_} in ({'lawn', 'promenade'}, {'lawn', 'paving'}) and min(math.dist(P2[a], SP) for a in e) < 150]): strip(kb, P, .10, .03, 'stone', 0)
RI = [(C[0] + math.cos(a) * (rad(a) + 6.98), C[1] + math.sin(a) * (rad(a) + 6.98)) for a in ang]                      # rounded terracotta coping between beach and promenade
pr = [(-.20, 0), (-.18, .03), (-.10, .045), (.10, .045), (.18, .03), (.20, 0)]; V_ = []; F_ = []; m_ = len(ang)
for a in ang: V_ += [(C[0] + math.cos(a) * (rad(a) + 6.98 + q), y, C[1] + math.sin(a) * (rad(a) + 6.98 + q)) for q, y in pr]
F_ = [[i * 6 + j, i * 6 + j + 1, (i + 1) % m_ * 6 + j + 1, (i + 1) % m_ * 6 + j][::-1] for i in range(m_) for j in range(5)]; kb.add('dmB_paint', V_, F_, (.62, .22, .09), smooth=True)
# foam: a thin broken line where the water meets the sand (the game lets it breathe)
V_ = []; F_ = []
for i in range(288): a = i / 288 * 2 * math.pi; w_ = .42 + .12 * math.sin(a * 31) + .07 * math.sin(a * 67 + 2); o_ = .12 + .18 * math.sin(a * 13) + .10 * math.sin(a * 41); V_ += [(math.cos(a) * (rad(a) + o_ - w_) + C[0], .062, math.sin(a) * (rad(a) + o_ - w_) + C[1]), (math.cos(a) * (rad(a) + o_ + w_ * .6) + C[0], .062, math.sin(a) * (rad(a) + o_ + w_ * .6) + C[1])]
F_ = [[2 * i, 2 * i + 1, 2 * ((i + 1) % 288) + 1, 2 * ((i + 1) % 288)][::-1] for i in range(288)]; fo = B(0); fo.add('dmB_foam', V_, F_); fo.obj('g_foam', c, weighted=False)
o = kb.obj('g_kerb', c, weighted=False); print('   kerb', tris(o))
# road dashes: only where the triangle under them is asphalt
from mathutils import kdtree
kd = kdtree.KDTree(n)
for i in range(n): kd.insert((cx[i], cz[i], 0), i)
kd.balance(); db = B(0); nd = 0; asp = [Vector((*P2[t].mean(0),)) for t in T_[cls == 'asphalt']]
HL = [(h, math.cos(h[2]), math.sin(h[2])) for h in lots]
def blocked(x, z): return any(abs((x - h[0]) * c_ - (z - h[1]) * s_) < 5.4 and -7.4 < (x - h[0]) * s_ + (z - h[1]) * c_ < 8.4 for h, c_, s_ in HL) or np.hypot(pc[:, 0] - x, pc[:, 1] - z).min() < 1.6
others = lambda x, z, own: any(((x - p[0]) ** 2 + (z - p[1]) ** 2) < (w + 1.5) ** 2 for w, P in LINES if P is not own for p in P)
for w, P in LINES:
    s0 = 4.
    for a, b_ in zip(P, P[1:]):
        ln = math.dist(a, b_); ux, uz = (b_[0] - a[0]) / ln, (b_[1] - a[1]) / ln
        while s0 < ln - 1.5:
            x, z = a[0] + ux * s0, a[1] + uz * s0; s0 += 8
            if abs(x) > H - 3 or abs(z) > H - 3 or blocked(x, z) or blocked(x + ux * 1.4, z + uz * 1.4) or others(x, z, P): continue
            q = [(x + ux * i * 1.4 - uz * j * .08, .012, z + uz * i * 1.4 + ux * j * .08) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; a_, b2, c2 = map(Vector, q[:3]); db.add('dmB_paint', q, [[0, 1, 2, 3] if (b2 - a_).cross(c2 - a_).y > 0 else [3, 2, 1, 0]], 'paint'); nd += 1
        s0 -= ln
        s0 = max(s0, 1.5)
db.obj('g_dash', c, weighted=False); print('   dashes', nd)
# skirt to the sea round the whole map
sk = B(0); q = [(-H, H), (H, H), (H, -H), (-H, -H)]
for a, b_ in zip(q, q[1:] + q[:1]): sk.add('dmB_stone', [(a[0], -1.6, a[1]), (b_[0], -1.6, b_[1]), (b_[0], 0, b_[1]), (a[0], 0, a[1])], [[0, 1, 2, 3]])
sk.obj('g_skirt', c, weighted=False)
json.dump(dict(area=area, pits=pits, lots=len(lots), lawn=[[list(p) for p in P] for P in LOOPS]), open(KIT + 'damac_B/cache_ground.json', 'w'))
tot = sum(tris(o) for o in c.objects); u_ = B(0); u_.add('dmB_paint', [(-H, -.45, H), (H, -.45, H), (H, -.45, -H), (-H, -.45, -H)], [[0, 1, 2, 3]], (.30, .24, .18)); u_.obj('g_under', c, weighted=False)   # shows through hairline gaps instead of the sea
print('GROUND tris', tot, 'area', sum(area.values()), 'of', round((2 * H) ** 2), round(time.time() - t0, 1), 's')
