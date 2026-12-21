# Downtown B, part 8.3b: place bushes (the game's 209 spots), greenery in the palm planters, 2 kiosk pots and 4 flower beds.
# Adds bush / bushf / planting / pot / bed to cache/plants.json. planting, pot and bed share their spot with their stone part.
import os, random
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p7_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_plants'); KS = ('bush', 'bushf', 'planting', 'pot', 'bed'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith(tuple('dtB_i_' + k for k in KS))]
P = json.load(open(KIT + 'downtown_B/cache/plants.json')); fu = json.load(open(KIT + 'downtown_B/cache/furniture.json')); old = json.load(open(KIT + 'downtown_B/cache/old_inst.json'))['inst']
FUR = [f[:2] for f in fu['lamp'] + fu['bench'] + fu['bin']]; PAL = [p[:2] for p in P['palm']]; PLN = [p[:2] for p in P['planter']]; inl = land_test(); kd = shore_kd(shore_edges(), .2)
road = [[clean_ring(r) for r in rings_of(p)] for p in DATA['roads']]; BL = [[tuple(x) for x in b['r']] for b in DATA['L']] + [[tuple(x) for x in b['r']] for b in DATA['M']]; bb = [(min(p[0] for p in r) - 6, min(p[1] for p in r) - 6, max(p[0] for p in r) + 6, max(p[1] for p in r) + 6) for r in BL]
rail = [(r[0] + math.cos(r[2]) * t * r[3], r[1] - math.sin(r[2]) * t * r[3]) for r in fu['rail'] for t in (-1.2, -.6, 0, .6, 1.2)]; rk = kdtree.KDTree(len(rail)); [rk.insert((*p, 0), i) for i, p in enumerate(rail)]; rk.balance()
def onroad(x, z): return any(sum(inside((x, z), r) for r in p) % 2 for p in road)
def wall(x, z): return min([sdist((x, z), r if area(r) > 0 else r[::-1]) for r, q in zip(BL, bb) if q[0] < x < q[2] and q[1] < z < q[3]] + [6.0])
def near(p, S): return min(math.dist(p, q) for q in S)
def ok(x, z, m): return inl(x, z) and kd.find((x, z, 0))[2] > m + .2 and rk.find((x, z, 0))[2] > m + .05 and near((x, z), FUR) > m + .45 and near((x, z), PAL) > m + .25 and near((x, z), PLN) > m + .95 and wall(x, z) > m + .05 and not any(onroad(x + m * math.cos(a), z + m * math.sin(a)) for a in (0, 1.57, 3.14, 4.71))
for k in KS: P[k] = []
moved = 0; dropped = []
for k in ('bush', 'bushf'):
    for x, z, a, s in old[k]:
        m = .62 * s; q = next(((x + R_ * math.cos(t), z + R_ * math.sin(t)) for R_ in (0, .4, .8, 1.2, 1.6, 2.0) for t in [j * math.pi / 8 for j in range(16 if R_ else 1)] if ok(x + R_ * math.cos(t), z + R_ * math.sin(t), m) and all(math.dist((x + R_ * math.cos(t), z + R_ * math.sin(t)), w[:2]) > .8 for w in P['bush'] + P['bushf'])), None)
        if not q: dropped.append((round(x), round(z))); continue
        moved += q != (x, z); P[k].append([*q, a, s])
rn = random.Random(2); P['planting'] = [[x, z, rn.uniform(0, 6.28), 1.0] for x, z, *_ in P['planter']]
K_ = DATA['kiosk']; co, si = math.cos(K_['rot']), math.sin(K_['rot'])
solids = bpy.data.objects['dtB_kiosk']; P['pot'] = []
for sx in (-1, 1): u, v = sx * 3.45, 1.75; P['pot'].append([K_['x'] + co * u + si * v, K_['z'] - si * u + co * v, sx * .8, 1.0])
# flower beds on the arrival plaza: open paving 13-32 m from the spawn, off the line to the lake, the entrance and the kiosk, mirrored either side
E = (DATA['ent']['x'], DATA['ent']['z']); KP = (K_['x'], K_['z']); cand = []
occ = [o for o in bpy.data.scenes[SCN].objects if o.type == 'MESH' and o.name.startswith(('dtB_kiosk', 'dtB_cafe', 'dtB_stool', 'dtB_i_', 'dtB_parasol')) and not o.hide_render]; OC = [(o.matrix_world.translation.x, -o.matrix_world.translation.y) for o in occ]
for gx in range(-45, 46):
    for gz in range(-30, 46):
        x, z = SP[0] + gx, SP[1] + gz; d = math.hypot(gx, gz)
        if 14 < d < 32 and ok(x, z, 2.9) and near((x, z), OC) > 3.6 and min(segd((x, z), SP, E), segd((x, z), SP, KP), segd((x, z), SP, FC)) > 4.5 and math.dist((x, z), FC) > 57.5: cand.append((d, x, z))
cand.sort()
for d, x, z in cand:
    if len(P['bed']) < 4 and all(math.dist((x, z), b[:2]) > 12 for b in P['bed']): P['bed'].append([x, z, len(P['bed']) * 1.3, 1.0])
json.dump({k: [[round(q, 3) for q in v] for v in w] for k, w in P.items()}, open(KIT + 'downtown_B/cache/plants.json', 'w'))
drawn = {}; FULL = globals().get('FULL', [])
for k in KS:
    for x, z, rot, s in P[k]:
        d = 0 if any(math.dist((x, z), q) < 25 for q in FULL) else zone_d(x, z)
        names = {'bush': ['bush' + ('' if d < 22 else '_lod1' if d < 60 else '_lod2')], 'bushf': ['bushf' + ('' if d < 22 else '_lod1' if d < 60 else '_lod2')], 'planting': ['planting' + ('' if d < 30 else '_lod1')], 'pot': ['potbase', 'pot'], 'bed': ['bedbase', 'bed' + ('' if d < 35 else '_lod1')]}[k]
        for n in names: o = bpy.data.objects.new('dtB_i_' + k, bpy.data.objects['dtB_proto_' + n].data); c.objects.link(o); o.location = G(x, 0, z); o.rotation_euler = (0, 0, rot); o.scale = (s, s, s); drawn[n] = drawn.get(n, 0) + 1
bpy.context.view_layer.update()
result = {'counts': {k: len(v) for k, v in P.items()}, 'moved': moved, 'dropped': dropped, 'drawn': drawn, 'tris': sum(v * tris([bpy.data.objects['dtB_proto_' + k]]) for k, v in drawn.items()), 'beds': P['bed'], 'cand': len(cand),
          'downtown_total': sum(tris([o]) for o in bpy.data.scenes[SCN].objects if o.type == 'MESH' and not o.hide_render and not o.name.startswith('dt_rev'))}
