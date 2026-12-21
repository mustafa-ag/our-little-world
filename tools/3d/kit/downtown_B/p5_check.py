# Downtown B, part 5.4: numeric checks of the souk and the west arm.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p5_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
def sd(p, R):
    ins = False; best = 1e9
    for j in range(len(R)):
        a, b = R[j - 1], R[j]; dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz))); best = min(best, math.dist((a[0] + t * dx, a[1] + t * dz), p))
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: ins = not ins
    return -best if ins else best
def pts(o): return [(q.x, q.z, -q.y) for q in (o.matrix_world @ v.co for v in o.data.vertices)]
res = {}; low = -9; hi = -9; ring = 0; top = 0; deg = 0; stray = 0
souk = [o for o in bpy.data.collections['dtB_souk'].objects if o.type == 'MESH']
for o in souk:
    deg += sum(p.area < 1e-7 for p in o.data.polygons)
    for x, y, z in pts(o):
        s = sd((x, z), SR); low = max(low, s) if y < 3 else low; hi = max(hi, s); top = max(top, y); ring += 32 <= math.dist((x, z), FC) <= 56 and y > 5
res['souk'] = {'over_line_below_3m': round(low, 3), 'over_line_above_3m': round(hi, 2), 'top': round(top, 2), 'in_rocket_ring': ring, 'degenerate': deg, 'tris': tris(souk)}
F = json.load(open(KIT + 'downtown_B/cache/furniture.json'))
res['lamp_to_souk_min'] = round(min(sd(l[:2], SR) for l in F['lamp']), 2)
# light leaks: level rays shot at the lake walls from outside must hit stone, wood or glass, never pass through
from mathutils.bvhtree import BVHTree
V, Fc = [], []
for o in souk:
    k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; Fc += [[k + i for i in p.vertices] for p in o.data.polygons]
t = BVHTree.FromPolygons(V, Fc); miss = back = n = 0; far = []
nrm = [p.normal for o in souk for p in o.data.polygons]
for e in range(len(SR)):
    (o, tt, nn), l = edge_frame(e)
    for i in range(int(l / .31)):
        for y in (.2, 1.3, 2.9, 4.0, 5.2, 7.3, 9.0, 11.1, 12.9, 13.8):
            a = .15 + i * .31
            if a > l - .15: continue
            h = t.ray_cast(G(o[0] + tt[0] * a - nn[0] * 1.2, y, o[1] + tt[1] * a - nn[1] * 1.2), G(nn[0], 0, nn[1])); n += 1
            if h[0] is None or h[3] > 6: miss += 1; far.append((e, round(a, 1), y))
            elif h[1].dot(G(nn[0], 0, nn[1])) > 1e-4: back += 1; far.append((e, round(a, 1), y, 'back'))
res['rays'] = {'n': n, 'holes': miss, 'back_faces': back, 'where': far[:12]}
w = [o for o in bpy.data.collections['dtB_west'].objects if o.type == 'MESH']
res['west'] = {'tris': tris(w), 'degenerate': sum(p.area < 1e-7 for o in w for p in o.data.polygons), 'ticket_over_solid_below_2.6m': [round(max(sd((x, z), [tuple(p) for p in R]) for x, y, z in pts(bpy.data.objects['dtB_ticket_%d' % i]) if y < 2.6), 2) for i, R in enumerate(q['r'] for q in DATA['M'] if q['h'] == 7)]}
result = res
