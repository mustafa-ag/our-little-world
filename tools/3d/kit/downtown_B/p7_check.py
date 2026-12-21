# Downtown B, part 7.3: numeric checks of the city.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p7_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
from mathutils.bvhtree import BVHTree
C = json.load(open(KIT + 'downtown_B/cache/city.json')); ob = [o for o in bpy.data.collections['dtB_city'].objects if o.type == 'MESH']; res = {'tris': {o.name: tris([o]) for o in ob}}
V, F = [], []
for o in ob:
    k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[k + i for i in p.vertices] for p in o.data.polygons]
t = BVHTree.FromPolygons(V, F); dev = {'near': 0, 'far': 0}; worst = []; hole = back = n = roof = 0; where = []; foot = 0
low = [(v.x, -v.y) for v in V if v.z < 3]
for i, q in C.items():
    i = int(i); raw = clean_ring(DATA['L'][i]['r']); raw = raw if area(raw) > 0 else raw[::-1]; r = [tuple(p) for p in q['r']]; ds = min(segd(SP, raw[j - 1], raw[j]) for j in range(len(raw)))
    e = max([abs(sdist(p, r)) for p in raw] + [abs(sdist(p, raw)) for p in r]); z = 'near' if ds < 320 else 'far'; dev[z] = max(dev[z], e); worst.append((round(e, 2), i))
    if abs(area(r) - abs(area(raw))) > .06 * abs(area(raw)): where.append(('area', i, round(area(r)), round(abs(area(raw)))))
    OFF = 4.0 if i == 16 else 1.0
    for j in range(len(r)):                                           # level rays at every wall, from 1 m outside
        a, b = r[j - 1], r[j]; l = math.dist(a, b)
        if l < 1.2: continue
        nx, nz = (b[1] - a[1]) / l, -(b[0] - a[0]) / l
        for f in (.2, .5, .8):
            p = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            if inside((p[0] + nx * 1.0, p[1] + nz * 1.0), r) or any(int(k) != i and inside((p[0] + nx * 1.2, p[1] + nz * 1.2), [tuple(x) for x in w['r']]) for k, w in C.items()): continue
            for y in ((1.5, 4.0, q['h'] * .5) if q['y0'] == 0 else (q['y0'] + 6, q['h'] * .55)):
                h = t.ray_cast(G(p[0] + nx * OFF, y, p[1] + nz * OFF), G(-nx, 0, -nz)); n += 1
                if h[0] is None or h[3] > 12: hole += 1; where.append(('hole', i, j, round(y)))
                elif h[1].dot(G(-nx, 0, -nz)) > 1e-4: back += 1; where.append(('back', i, j, round(y)))
    for d, x, z_ in spot(r, 5, 6):                                     # roofs: straight down must hit a face looking up
        h = t.ray_cast(G(x, 900, z_), Vector((0, 0, -1))); roof += h[0] is None or h[1].z < 0 or h[0].z < q['h'] - (30 if q['kind'] == 'leaf' else 1.6)
        if h[0] is None or h[1].z < 0 or h[0].z < q['h'] - (30 if q['kind'] == 'leaf' else 1.6): where.append(('roof', i, round(x), round(z_), None if h[0] is None else round(h[0].z, 1)))
ring = [(round(v.x), round(v.z)) for v in V if 32 <= math.dist((v.x, -v.y), FC) <= 56 and v.z > 5]
res.update({'outline_max_dev': {k: round(v, 2) for k, v in dev.items()}, 'worst': sorted(worst, reverse=True)[:4], 'rays': n, 'holes': hole, 'back': back, 'bad_roofs': roof, 'where': [w for w in where if not (w[0]=='hole' and w[1]==16)][:30], 'rocket_ring': len(ring),
            'degenerate': sum(p.area < 1e-6 for o in ob for p in o.data.polygons), 'off_map': [int(i) for i, q in C.items() if min(max(abs(p[0]), abs(p[1])) for p in q['r']) > 480]})
fz = []                                                               # walls of two buildings lying in one plane and overlapping would flicker
K_ = list(C.items())
for a in range(len(K_)):
    for b_ in range(a + 1, len(K_)):
        A, B_ = K_[a][1], K_[b_][1]; RA, RB = [tuple(p) for p in A['r']], [tuple(p) for p in B_['r']]
        m = sum(sdist(p, RB) < -.3 for p in RA) + sum(sdist(p, RA) < -.3 for p in RB)
        if m and not (A['y0'] >= B_['h'] - 1.3 or B_['y0'] >= A['h'] - 1.3): fz.append((int(K_[a][0]), int(K_[b_][0]), m, A['h'], B_['h']))
res['overlapping_pairs'] = fz[:12]
result = res
