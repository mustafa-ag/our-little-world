# Downtown B, part 1.1: the ground partition.
# One constrained Delaunay triangulation (mathutils.geometry.delaunay_2d_cdt) of every outline: land rings, road rings,
# lawn rings, pool rings, plus offset lines along the shore (0.45 coping, 1.05/1.35 terracotta band, 6.0 promenade).
# Each triangle is classified by which outlines contain it (ring parity per polygon), priority pool > lawn > road > land,
# then by its distance to the shore. Everything is flat and shares edges, so nothing z-fights at a distance:
#   paving / promenade / terracotta / road at y 0.000, lawns at 0.040 (with a skirt down to 0), pools at -0.030.
# The 0.45 m strip under the coping stays (promenade): at sharp corners the rounded coping path leaves bits of it open.
# Writes kit/downtown_B/cache/ground.json (boundary edges for kerbs, lawn edging, pool rims; stats).
import os, json, math
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
L = {}; exec(open(KIT + 'downtown_B/lib.py').read(), L)
bpy, geometry, G = L['bpy'], L['geometry'], L['G']
D = L['DATA']
OFFS = (.45, 1.05, 1.35, 6.0)
Y = {'kerb': .05, 'paint': 0.0, 'paving': 0.0, 'promenade': 0.0, 'terracotta': 0.0, 'road': 0.0, 'lawn': .04, 'pool': -.03}
MAT = {'kerb': 'dtB_kerb', 'paint': 'dtB_roadpaint', 'paving': 'dtB_paving', 'promenade': 'dtB_promenade', 'terracotta': 'dtB_terracotta', 'road': 'dtB_asphalt',
       'lawn': 'dtB_lawn', 'pool': 'dtB_poolwater'}

# ---- input: vertices, ring faces, polygon membership
V, F, ring_poly = [], [], []            # ring_poly[i] = polygon id of input face i
polys = []                              # (kind, pid)
vid = {}
def vi(p):
    k = (round(p[0], 3), round(p[1], 3))
    if k not in vid: vid[k] = len(V); V.append(k)
    return vid[k]
for kind, key in (('land', 'land'), ('road', 'roads'), ('lawn', 'grass'), ('pool', 'pools')):
    for poly in D[key]:
        pid = len(polys); polys.append(kind)
        for r in L['rings_of'](poly):
            r = L['clean_ring'](r)
            if len(r) < 3: continue
            idx = [vi(p) for p in r]
            idx = [a for j, a in enumerate(idx) if a != idx[j - 1]]
            if len(idx) >= 3: F.append(idx); ring_poly.append(pid)
# ---- road paint (cut into the partition, so it never z-fights): centre dashes; on primary/trunk roads a double solid
# centre line and lane dashes at +-w/4. Dashes 3 m on / 4 m off, 0.15 wide; solid lines 0.12 wide, 0.20 apart.
def rect(a, b, off, w):
    dx, dz = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dz) or 1; nx, nz = -dz / n, dx / n
    o1, o2 = off - w / 2, off + w / 2
    return [(a[0] + nx * o1, a[1] + nz * o1), (b[0] + nx * o1, b[1] + nz * o1), (b[0] + nx * o2, b[1] + nz * o2), (a[0] + nx * o2, a[1] + nz * o2)]
PAINT = []
for rl in D['roadLines']:
    P_ = rl['p']; w = rl['w']; big = rl['c'] in ('primary', 'trunk')
    offs_d = [-w / 4, w / 4] if big else [0.0]
    for off in offs_d:
        ph = 0.0
        for a, b in zip(P_, P_[1:]):
            Ls = math.dist(a, b); t = 0.0
            while t < Ls:
                on = ph % 7.0 < 3.0; step = (3.0 - ph % 7.0) if on else (7.0 - ph % 7.0); step = min(step, Ls - t)
                if on and step > .6:
                    u0, u1 = t / Ls, (t + step) / Ls
                    pa = (a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0); pb = (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)
                    PAINT.append(rect(pa, pb, off, .15))
                t += step; ph += step
    if big:
        for a, b in zip(P_, P_[1:]):
            if math.dist(a, b) > .3:
                for off in (-.16, .16): PAINT.append(rect(a, b, off, .12))
for r in PAINT:
    idx = [vi(p) for p in r]
    if len(set(idx)) == 4: F.append(idx); ring_poly.append(-1)
# ---- shore offset lines (constraint edges only)
E_sh = L['shore_edges']()
Ecs = []
def off_pt(a, b, d):
    dx, dz = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dz) or 1
    return (-dz / n * d, dx / n * d)                               # left normal = land side
for d in OFFS:
    for a, b in E_sh:
        o = off_pt(a, b, d)
        p, q = (a[0] + o[0], a[1] + o[1]), (b[0] + o[0], b[1] + o[1])
        if math.dist(p, q) > .05: Ecs.append((vi(p), vi(q)))
# ---- kerb: a 0.25 band on the non-road side of every road outline (road rings oriented road-on-left, offset right)
KERB = .25
road_E = []
for poly in D['roads']:
    for i, r in enumerate(L['rings_of'](poly)):
        r = L['clean_ring'](r)
        if len(r) < 3: continue
        A = sum(r[j - 1][0] * r[j][1] - r[j][0] * r[j - 1][1] for j in range(len(r))) / 2
        if (A > 0) != (i == 0): r = r[::-1]
        for j in range(len(r)): road_E.append((r[j - 1], r[j]))
KERB_R = 360.0                                                  # kerbs within this of the spawn (triangle budget)
road_E = [(a, b) for a, b in road_E if min(L['zone_d'](*a), L['zone_d'](*b)) < KERB_R]
for a, b in road_E:
    o = off_pt(a, b, -KERB)                                    # right side
    p, q = (a[0] + o[0], a[1] + o[1]), (b[0] + o[0], b[1] + o[1])
    if math.dist(p, q) > .05: Ecs.append((vi(p), vi(q)))
kd_road = L['shore_kd'](road_E, .1)
out = geometry.delaunay_2d_cdt([tuple(v) for v in V], Ecs, F, 0, 1e-4, True)
OV, OE, OF, ov_orig, oe_orig, of_orig = out
kd = L['shore_kd'](E_sh)

# ---- classify: our own point-in-polygon on each triangle's centre (the CDT's orig-face lists are unreliable where
# input faces overlap), ring parity per polygon, vectorised with numpy
import numpy as np
CEN = np.array([[sum(OV[i][0] for i in f) / len(f), sum(OV[i][1] for i in f) / len(f)] for f in OF])
def pip(P, r):
    r = np.asarray(r); x0, z0 = r[:, 0], r[:, 1]; x1, z1 = np.roll(x0, -1), np.roll(z0, -1)
    inside = np.zeros(len(P), bool)
    lo = np.array([r[:, 0].min(), r[:, 1].min()]); hi = np.array([r[:, 0].max(), r[:, 1].max()])
    sel = np.where((P[:, 0] >= lo[0]) & (P[:, 0] <= hi[0]) & (P[:, 1] >= lo[1]) & (P[:, 1] <= hi[1]))[0]
    if not len(sel): return inside
    px, pz = P[sel, 0][:, None], P[sel, 1][:, None]
    cross = ((z0 > pz) != (z1 > pz)) & (px < (x1 - x0) * (pz - z0) / np.where(z1 == z0, 1e-12, z1 - z0) + x0)
    inside[sel] = (cross.sum(1) % 2) == 1
    return inside
member = {k: np.zeros(len(CEN), bool) for k in ('land', 'road', 'lawn', 'pool')}
for kind, key in (('land', 'land'), ('road', 'roads'), ('lawn', 'grass'), ('pool', 'pools')):
    for poly in D[key]:
        par = np.zeros(len(CEN), bool)
        for r in L['rings_of'](poly):
            r = L['clean_ring'](r)
            if len(r) >= 3: par ^= pip(CEN, r)
        member[kind] |= par
paint = np.zeros(len(CEN), bool)
for r in PAINT: paint |= pip(CEN, r)
dsh = np.array([kd.find((c_[0], c_[1], 0))[2] for c_ in CEN])
cls = []
for i in range(len(CEN)):
    ld = member['land'][i]
    if member['pool'][i] and ld: k = 'pool'
    elif member['road'][i]: k = 'paint' if paint[i] else 'road'
    elif ld and kd_road.find((CEN[i][0], CEN[i][1], 0))[2] < KERB: k = 'kerb'
    elif member['lawn'][i] and ld: k = 'lawn'
    elif ld:
        d = dsh[i]
        k = 'promenade' if d < OFFS[1] else 'terracotta' if d < OFFS[2] else 'promenade' if d < OFFS[3] else 'paving'
    else: k = None
    cls.append(k)

# ---- build one mesh per class (+ lawn skirts)
c = L['coll']('dtB_ground'); L['clear'](c)
for o in [o for o in bpy.data.objects if o.name.startswith('dtB_g_') and not o.users_collection]: bpy.data.objects.remove(o)
from collections import defaultdict
faces_by = defaultdict(list)
for f, k in zip(OF, cls):
    if k: faces_by[k].append(f)
# boundary edges between classes (for kerbs, lawn edging, pool rims)
edge_cls = defaultdict(set); edge_n = defaultdict(int)
for f, k in zip(OF, cls):
    for j in range(len(f)):
        a, b = f[j - 1], f[j]; edge_cls[(min(a, b), max(a, b))].add(k); edge_n[(min(a, b), max(a, b))] += 1
def bnd(k):
    """Edges with class k on exactly one side, oriented so k is on the LEFT."""
    res = []
    for f, kk in zip(OF, cls):
        if kk != k: continue
        for j in range(len(f)):
            a, b = f[j - 1], f[j]; s = edge_cls[(min(a, b), max(a, b))]
            if len(s) > 1 or None in s and len(s) == 1 and False: pass
            if s != {k}: res.append(([round(OV[a][0], 3), round(OV[a][1], 3)], [round(OV[b][0], 3), round(OV[b][1], 3)], sorted(str(x) for x in s - {k})))
    return res
stats = {}
for k, fl in faces_by.items():
    used = sorted({i for f in fl for i in f}); m = {i: n for n, i in enumerate(used)}
    Vk = [(OV[i][0], Y[k], OV[i][1]) for i in used]; Fk = [[m[i] for i in f] for f in fl]
    # faces must point up (+y): delaunay output is CCW in (x, z); G flips z, so reverse
    Fk = [f[::-1] for f in Fk]
    if k in ('lawn', 'kerb'):                          # skirt down to 0 along a raised class's outline
        for a, b, other in bnd(k):
            i0 = len(Vk); Vk += [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], Y[k], b[1]), (a[0], Y[k], a[1])]
            Fk.append([i0, i0 + 1, i0 + 2, i0 + 3][::-1])
    if k == 'pool':
        for a, b, other in bnd('pool'):
            i0 = len(Vk); Vk += [(a[0], Y[k], a[1]), (b[0], Y[k], b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])]
            Fk.append([i0, i0 + 1, i0 + 2, i0 + 3])           # (a,b along, then up): faces the pool (on the left)
    ntop = len(fl)
    mats_k = [MAT[k]] + (['dtB_kerb'] if k == 'lawn' else [])     # lawn sides are stone edging
    o = L['mesh_from']('dtB_g_' + k, c, Vk, Fk, mats_k, [0] * ntop + [len(mats_k) - 1] * (len(Fk) - ntop))
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    up = sum(1 for f in bm.faces if f.normal.z > .5); bm.free()
    stats[k] = {'faces': len(Fk), 'verts': len(Vk), 'up_faces': up}
def bnd_road():
    # road edge = edges with road or paint on one side and anything else on the other (paint inside a road is not an edge)
    res = []
    for f, kk in zip(OF, cls):
        if kk not in ('road', 'paint'): continue
        for j in range(len(f)):
            a, b = f[j - 1], f[j]; s_ = edge_cls[(min(a, b), max(a, b))] - {'road', 'paint'}
            if s_ or edge_n[(min(a, b), max(a, b))] == 1:
                res.append(([round(OV[a][0], 3), round(OV[a][1], 3)], [round(OV[b][0], 3), round(OV[b][1], 3)], sorted(str(x) for x in s_)))
    return res
cache = {'kerb': bnd_road(), 'lawn': bnd('lawn'), 'pool': bnd('pool'), 'shore': [[list(a), list(b)] for a, b in E_sh],
         'stats': stats}
os.makedirs(KIT + 'downtown_B/cache', exist_ok=True)
json.dump(cache, open(KIT + 'downtown_B/cache/ground.json', 'w'))
area = {}
for k, fl in faces_by.items():
    area[k] = round(sum(abs(sum(OV[f[j - 1]][0] * OV[f[j]][1] - OV[f[j]][0] * OV[f[j - 1]][1] for j in range(len(f)))) / 2 for f in fl))
result = {'paint_rects': len(PAINT), 'in_verts': len(V), 'in_faces': len(F), 'constraint_edges': len(Ecs), 'out_faces': len(OF),
          'classes': {k: len(v) for k, v in faces_by.items()}, 'area_m2': area, 'stats': stats,
          'kerb_edges': len(cache['kerb']), 'lawn_edges': len(cache['lawn']), 'pool_edges': len(cache['pool']),
          'shore_edges': len(E_sh)}
