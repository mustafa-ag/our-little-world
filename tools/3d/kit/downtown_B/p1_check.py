# Downtown B, part 1.6: numeric checks of the ground (no renders).
#  - 2 m ray grid within R of the spawn: on land every ray must hit ground at 0.00..0.06 (0.30 on pool rims, 0.04 on
#    the coping); over water nothing may be hit except within 0.3 m of the shore (coping nose / quay).
#  - rocket ring (32..56 m round the fountain centre): nothing above 5 m.
#  - triangle counts per zone (hero/mid/far by distance of each triangle's centre to the spawn).
import os, math
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
L = {}; exec(open(KIT + 'downtown_B/lib.py').read(), L)
bpy = L['bpy']; from mathutils.bvhtree import BVHTree; from mathutils import Vector
R = globals().get('R', 160.0); STEP = globals().get('STEP', 2.0)
objs = [o for cn in ('dtB_ground', 'dtB_quay') for o in bpy.data.collections[cn].objects if o.type == 'MESH']
dg = bpy.context.evaluated_depsgraph_get(); V = []; F = []; zone_t = {'hero': 0, 'mid': 0, 'far': 0}; ymax_ring = -9
for o in objs:
    e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world; b = len(V)
    V += [mw @ v.co for v in me.vertices]
    for p in me.polygons:
        F.append([b + i for i in p.vertices])
        w = mw @ p.center; d = L['zone_d'](w.x, -w.y); n = len(p.vertices) - 2
        zone_t['hero' if d < 160 else 'mid' if d < 320 else 'far'] += n
        if 32 <= math.hypot(w.x - L['FC'][0], -w.y - L['FC'][1]) <= 56: ymax_ring = max(ymax_ring, w.z)
    e.to_mesh_clear()
T = BVHTree.FromPolygons(V, F)
inland = L['land_test'](); kd = L['shore_kd'](L['shore_edges'](), .2)
holes, high, wet_hits, n_land, n_water = [], [], [], 0, 0; hmax = -9
x0, z0 = L['SP']
k = int(R / STEP)
for i in range(-k, k + 1):
    for j in range(-k, k + 1):
        x, z = x0 + i * STEP, z0 + j * STEP
        if math.hypot(x - x0, z - z0) > R: continue
        hit = T.ray_cast(Vector((x, -z, 20)), Vector((0, 0, -1)), 40)
        y = hit[0].z if hit[0] else None
        if inland(x, z):
            n_land += 1
            if y is None: holes.append((round(x, 1), round(z, 1)))
            else:
                hmax = max(hmax, y)
                if y > .31 or y < -.04: high.append((round(x, 1), round(z, 1), round(y, 3)))
        else:
            n_water += 1
            if y is not None and y > -.6 and kd.find((x, z, 0))[2] > .35: wet_hits.append((round(x, 1), round(z, 1), round(y, 3)))
result = {'grid_land': n_land, 'grid_water': n_water, 'holes': len(holes), 'holes_eg': holes[:8], 'too_high_or_low': len(high),
          'high_eg': high[:8], 'hits_over_open_water': len(wet_hits), 'water_eg': wet_hits[:8], 'max_land_y': round(hmax, 3),
          'rocket_ring_max_y': round(ymax_ring, 3), 'tris_by_zone': zone_t, 'tris_total': sum(zone_t.values())}
