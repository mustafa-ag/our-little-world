# Downtown B, part 1.3: quay walls along every shore, from under the coping (-0.10) down to -1.10 (water at -0.75).
# Stone blocks (shared B stone tile) above, a darker wet band from -0.50 down. The face sits 0.12 behind the coping's
# nose (a shadow line) and leans out 5 cm at the bottom (batter). One-sided: it is only ever seen from the water side.
import os
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
L = {}; exec(open(KIT + 'downtown_B/lib.py').read(), L)
c = L['coll']('dtB_quay'); [L['bpy'].data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith('dtB_quay')]
UP = [(0.0, -.10), (.016, -.50)]           # (out = towards the water, up)
WET = [(.016, -.50), (.05, -1.10)]
objs = []
for i, (pts, closed) in enumerate(L['shore_runs']()):
    objs.append(L['sweep']('dtB_quay_%02d' % i, c, pts, UP, 'dtB_quay', closed=closed))
    objs.append(L['sweep']('dtB_quaywet_%02d' % i, c, pts, WET, 'dtB_wetstone', closed=closed))
inland = L['land_test']()
flips = [L['face_water'](o, inland) for o in objs]
result = {'objects': len(objs), 'tris': L['tris'](objs), 'flipped': sum(1 for a, b in flips if a > b)}
