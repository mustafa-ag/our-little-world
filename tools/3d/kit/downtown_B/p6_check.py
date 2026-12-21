# Downtown B, part 6.4: numeric checks of the Burj.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p5_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
from mathutils.bvhtree import BVHTree
BX, BZ = DATA['burj']; BOX = [DATA['L'][i]['r'] for i in (77, 78, 79)]; res = {}
def sd(p, R):
    ins = False; best = 1e9
    for j in range(4):
        a, b = R[j - 1], R[j]; dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz))); best = min(best, math.dist((a[0] + t * dx, a[1] + t * dz), p))
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: ins = not ins
    return -best if ins else best
for nm in ('dtB_burj', 'dtB_burj_lod1'):
    o = bpy.data.objects[nm]; V = [o.matrix_world @ v.co for v in o.data.vertices]; P = [(v.x, v.z, -v.y) for v in V]
    t = BVHTree.FromPolygons(V, [list(p.vertices) for p in o.data.polygons]); miss = back = n = 0; where = []; err = []
    f = [60.0] * 3
    for k in range(27):
        r, rc = (32 - 11 * k * 21.5 / 600) / 2, 18 - 8 * k * 21.5 / 600
        if k >= 3: f[k % 3] = max(0, f[k % 3] - 6.4)
        for y in (k * 21.5 + .9, k * 21.5 + 10.3, k * 21.5 + 17.3, k * 21.5 + 20.3, k * 21.5 + 21.0):
            for q in range(72):
                a = 2 * math.pi * (q + .37) / 72; d = G(-math.cos(a), 0, -math.sin(a)); h = t.ray_cast(G(BX + 90 * math.cos(a), y, BZ + 90 * math.sin(a)), d); n += 1
                if h[0] is None: miss += 1; where.append((k, round(y, 1), q)); continue
                if h[1].dot(d) > 1e-4: back += 1; where.append((k, round(y, 1), q, 'back'))
        for i in range(3):                                           # tip of every wing against the recipe, mid tier
            a = math.pi / 2 + i * 2 * math.pi / 3 + .02; h = t.ray_cast(G(BX + 90 * math.cos(a), k * 21.5 + 12, BZ + 90 * math.sin(a)), G(-math.cos(a), 0, -math.sin(a))); want = f[i] if f[i] > rc + 3 else rc; err.append(round(90 - h[3] - want, 2) if h[0] else 99)
    e = {tuple(sorted(x.vertices)): 0 for x in o.data.edges}
    for p in o.data.polygons:
        for x in p.edge_keys: e[tuple(sorted(x))] += 1
    res[nm] = {'tris': tris([o]), 'top': round(max(p[1] for p in P), 1), 'base': round(min(p[1] for p in P), 2), 'rays': n, 'holes': miss, 'back': back, 'where': where[:8], 'tip_vs_recipe': [min(err), max(err)],
               'past_solids_below_3m': round(max(min(sd((x, z), R) for R in BOX) for x, y, z in P if y < 3), 2), 'degenerate': sum(p.area < 1e-6 for p in o.data.polygons)}
result = res
