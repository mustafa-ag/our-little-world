# Downtown B, part 3.6: numeric checks of the entrance, kiosk and café (no renders).
import os, math
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/lib.py')).read(), L)
bpy, D = L['bpy'], L['DATA']; bpy.context.view_layer.update()
SOL = [D['L'][i]['r'] for i in (76, 80, 81, 82)] + [D['M'][i]['r'] for i in (2, 3, 4, 5)]
def out_d(p, R):
    ins = False; best = 1e9
    for j in range(len(R)):
        a, b = R[j - 1], R[j]; dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1)))
        best = min(best, math.dist((a[0] + t * dx, a[1] + t * dz), p))
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < dx * (p[1] - a[1]) / dz + a[0]: ins = not ins
    return 0.0 if ins else best
def loc(w, fr):
    co, s = math.cos(fr['rot']), math.sin(fr['rot']); dx, dz = w[0] - fr['x'], w[2] - fr['z']; return (co * dx - s * dz, w[1], s * dx + co * dz)
def verts(o): return [(w.x, w.z, -w.y) for w in (o.matrix_world @ v.co for v in o.data.vertices)]
ent, kio = bpy.data.objects['dtB_entrance'], bpy.data.objects['dtB_kiosk']
res = {}
for o in (ent, kio):
    far = {}
    for w in verts(o):
        if .05 < w[1] < 2.4:
            d = min(out_d((w[0], w[2]), R) for R in SOL)
            if d > .05: q = loc(w, D['ent'] if o is ent else D['kiosk']); far[tuple(round(v, 1) for v in q)] = round(d, 2)
    res[o.name + '_outside_solids'] = [len(far), max(far.values(), default=0), sorted(far.items(), key=lambda t: -t[1])[:6]]
clear = []
for o in bpy.data.collections['dtB_kiosk'].objects:
    for w in verts(o):
        q = loc(w, D['kiosk'])
        if abs(q[0]) < 1.2 and 2.3 < q[2] < 4.0 and .05 < q[1] < 2.4: clear.append((o.name, [round(v, 2) for v in q]))
res['cutscene_space_hits'] = [len(clear), clear[:4]]
res['tables_at'] = [[round(v, 2) for v in loc((o.location.x, o.location.z, -o.location.y), D['kiosk'])] for o in bpy.data.collections['dtB_kiosk'].objects if 'table' in o.name]
V = [loc(w, D['ent']) for w in verts(ent)]; res['entrance_box'] = [[round(min(v[i] for v in V), 2), round(max(v[i] for v in V), 2)] for i in range(3)]
V = [loc(w, D['kiosk']) for w in verts(kio)]; res['kiosk_box'] = [[round(min(v[i] for v in V), 2), round(max(v[i] for v in V), 2)] for i in range(3)]
# shell in front of the portal? largest z of the mall shell/bays between the pylons above the beam, against the portal glass (2.10)
m = -9
for n in ('dtB_mall_shell_upper', 'dtB_mall_bays'):
    me = bpy.data.objects[n].data
    P = [loc((v.co.x, v.co.z, -v.co.y), D['ent']) for v in me.vertices]
    for e in me.edges:
        a, b = (P[i] for i in e.vertices)
        for t in (0, .25, .5, .75, 1):
            q = [a[i] + (b[i] - a[i]) * t for i in range(3)]
            if abs(q[0]) < 8.97 and 0 < q[1] < 18.5 and abs(q[2]) < 12: m = max(m, q[2])
res['mall_front_between_pylons_z'] = round(m, 2)
# holes: rays from the promenade at the facade from the left pylon to the first right pier must hit something
from mathutils import Vector
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.data.scenes[L['SCN']]; E = D['ent']; co, s = math.cos(E['rot']), math.sin(E['rot']); miss = []
for i in range(141):
    x = -15 + i * .25
    for y in (.5, 2, 4, 5.8, 6.3, 8, 12, 15, 18, 20):
        a = L['G'](E['x'] + co * x + s * 12, y, E['z'] - s * x + co * 12); h = sc.ray_cast(dg, a, L['G'](-s, 0, -co), distance=19)
        if not h[0]: miss.append((x, y))
res['facade_holes'] = [len(miss), miss[:8]]
res['tris'] = {o.name: L['tris']([o]) for o in (ent, kio)}; res['tris']['cafe_all'] = L['tris'](list(bpy.data.collections['dtB_kiosk'].objects)) - L['tris']([kio])
res['degenerate'] = sum(1 for o in (ent, kio) for p in o.data.polygons if p.area < 1e-8)
result = res
