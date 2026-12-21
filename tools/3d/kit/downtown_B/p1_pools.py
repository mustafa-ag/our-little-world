# Downtown B, part 1.5: rims round the ornamental pools: 0.40 wide, 0.30 high, rounded top, the water at -0.03 inside.
# Swept along each pool outline (pool on the left; lib.sweep's positive 'out' = the right = away from the pool).
import os, json, math
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
L = {}; exec(open(KIT + 'downtown_B/lib.py').read(), L)
c = L['coll']('dtB_ground'); [L['bpy'].data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith('dtB_poolrim')]
W, H = .40, .30
PROF = [(0.0, -.03), (0.0, H - .05), (.02, H - .01), (.06, H), (W - .06, H), (W - .02, H - .01), (W, H - .05), (W, 0.0)]
objs = []
for poly in L['DATA']['pools']:
    for i, r in enumerate(L['rings_of'](poly)):
        r = L['clean_ring'](r)
        A = sum(r[j - 1][0] * r[j][1] - r[j][0] * r[j - 1][1] for j in range(len(r))) / 2
        if (A > 0) != (i == 0): r = r[::-1]
        objs.append(L['sweep']('dtB_poolrim_%02d' % len(objs), c, L['fillet'](r, True, r=.5), PROF, 'dtB_rim', closed=True))
# outward check: the rim's top centre line must be outside the pool
import numpy as np
res = []
for o, poly in zip(objs, L['DATA']['pools']):
    ring = np.array(L['rings_of'](poly)[0])
    top = [o.matrix_world @ v.co for v in o.data.vertices if abs(v.co.z - H) < 1e-4]
    x0, z0 = ring[:, 0], ring[:, 1]; x1, z1 = np.roll(x0, -1), np.roll(z0, -1)
    inside = 0
    for w in top[::5]:
        x, z = w.x, -w.y
        cr = ((z0 > z) != (z1 > z)) & (x < (x1 - x0) * (z - z0) / np.where(z1 == z0, 1e-12, z1 - z0) + x0)
        inside += int(cr.sum() % 2)
    res.append([len(top[::5]), inside])
result = {'rims': len(objs), 'tris': L['tris'](objs), 'top_samples_inside_pool': res}
