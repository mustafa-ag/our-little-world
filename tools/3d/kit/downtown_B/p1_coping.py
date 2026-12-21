# Downtown B, part 1.2: the cream coping along every shore (lake, channels): top 0.04, 0.45 deep on the land side,
# a rounded nose 0.12 out over the water, underside at -0.10 (the quay wall below sits 0.12 back: a shadow line).
# Swept along the shore runs with filleted corners. Land is on the LEFT of each run ((-dz, dx)); lib.sweep's 'out' is
# the right side (dz, -dx) = the water, so the land side has negative 'out' in the profile.
import os, math
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
L = {}; exec(open(KIT + 'downtown_B/lib.py').read(), L)
c = L['coll']('dtB_quay'); [L['bpy'].data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith('dtB_coping')]
LAND = .45
# open profile (the underside sits on the quay wall and is never seen): water face, rounded nose, top, land-side step
PROF = {'near': [(.12, -.10), (.12, .012), (.10, .034), (.075, .04), (-LAND, .04), (-LAND, 0.0)],
        'far': [(.12, -.10), (.12, .04), (-LAND, .04), (-LAND, 0.0)]}
def split_by_zone(pts, closed, lim=320.0):
    # consecutive pieces of a run, near or far from the spawn (pieces overlap by one point so they join)
    out, cur, kind = [], [pts[0]], None
    for p in pts[1:] + ([pts[0]] if closed else []):
        k = 'near' if L['zone_d'](*p) < lim else 'far'
        if kind is None: kind = k
        cur.append(p)
        if k != kind: out.append((cur, kind)); cur, kind = [p], k
    out.append((cur, kind or 'near'))
    return out
objs = []
for i, (pts, closed) in enumerate(L['shore_runs']()):
    pieces = split_by_zone(pts, closed)
    if len(pieces) == 1 and closed:
        objs.append(L['sweep']('dtB_coping_%02d' % i, c, pts, PROF[pieces[0][1]], 'dtB_coping', closed=True))
    else:
        for j, (pp, kind) in enumerate(pieces):
            if len(pp) >= 2: objs.append(L['sweep']('dtB_coping_%02d_%d' % (i, j), c, pp, PROF[kind], 'dtB_coping'))
# checks: every coping vertex within the band [-0.13, +0.46] of the shore line, land side inward
kd = L['shore_kd'](L['shore_edges'](), .1)
far = 0; n = 0
for o in objs:
    for v in o.data.vertices:
        w = o.matrix_world @ v.co; d = kd.find((w.x, -w.y, 0))[2]; n += 1
        if d > LAND + .35: far += 1
result = {'runs': len(objs), 'tris': L['tris'](objs), 'verts': n, 'verts_far_from_shore': far}
