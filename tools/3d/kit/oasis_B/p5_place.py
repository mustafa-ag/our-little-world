# Oasis B, part 6-7: small prototypes of our own (palm ring, table far version, balcony shrub) and every prop spot -> cache/props.json:
# {kind: [[x, y, z, turn, sx, sy, sz], ...]} in game coordinates. Palms stand on the game's own .7 m solids.
import os, random
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/oasis_B/lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_protos'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith('osB_')]; O_ = bpy.data.objects
def keep(o, n): o.name = 'osB_proto_' + n; o.data.name = o.name; o.hide_render = True; return o
b = B5(); b.lathe(LOC, 0, 0, [(.98, 0), (.98, .11), (.92, .15), (.74, .15), (.70, .06)], 'osB_cream', seg=12, smooth=False); b.lathe(LOC, 0, 0, [(.70, .07), (0, .07)], 'dtB_soil', seg=12, smooth=False); keep(b.done('ring', c), 'ring')
b = B5(); b.lathe(LOC, 0, 0, [(.98, 0), (.90, .14), (0, .10)], 'osB_cream', seg=6, smooth=False); keep(b.done('ring1', c), 'ring_lod1')
def lod(src, n, ratio):
    s = O_['dtB_proto_' + src]; o = O_.new('d', s.data.copy()); c.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); O_.remove(o); me.validate(); keep(o := O_.new('d', me), n); c.objects.link(o); return tris([o])
T = {'table1': lod('table', 'table_lod1', .28), 'tableb1': lod('tableb', 'tableb_lod1', .28), 'chair1': lod('chair', 'chair_lod1', .22)}
rn = random.Random(4); road = [[clean_ring(r) for r in rings_of(p)] for p in OS['roads']]; RL = [rl['p'] for rl in OS['roadLines']]
def onroad(x, z): return any(sum(inside((x, z), r) for r in p) % 2 for p in road)
def nearroad(p): return min(((segd(p, q[j - 1], q[j]), q[j - 1], q[j]) for q in RL for j in range(1, len(q))), key=lambda e: e[0])
BL = [clean_ring(b_['r']) for b_ in OS['L']]; BL = [r if area(r) > 0 else r[::-1] for r in BL]; SO = [[tuple(p) for p in s['r']] for s in OS['solids']]; SO = [r if area(r) > 0 else r[::-1] for r in SO]
def wall(x, z): return min(sdist((x, z), r) for r in BL + SO)
P = {k: [] for k in ('palm', 'ring', 'lamp', 'bush', 'bushf', 'balc', 'potbase', 'pot', 'table', 'tableb', 'chair', 'bench', 'bin', 'bedbase', 'bed', 'planter', 'planting')}
def put(k, x, z, y=0, a=None, s=1.0): P[k].append([round(x, 3), round(y, 3), round(z, 3), round(rn.uniform(0, 6.28) if a is None else a, 3), s, s, s])
GR = [clean_ring(rings_of(p)[0]) for p in OS['grass']]
VI = [grow(r, 2.4) for r, b_ in zip(BL, OS['L']) if b_['h'] < 11 and abs(area(r)) < 450]
def green(x, z): return any(inside((x, z), r) for r in GR + VI) or sum(d < 10.5 for d in (min(segd((x, z), q[j - 1], q[j]) for j in range(1, len(q))) for q in [rl['p'] for rl in OS['roadLines'] if rl['w'] >= 10][:2])) == 2
for x, z in OS['P']:
    put('palm', x, z, s=round(rn.uniform(.86, 1.16), 3))
    if not green(x, z): put('ring', x, z)
FS, FC_ = lambda x, z: tw(CR, x, z), lambda x, z: tw(CAFE, x, z)
near_so = lambda x, z: abs(tl(CR, x, z)[0]) < 19 and -15 < tl(CR, x, z)[1] < 24
moved = 0
for x, z, a, s in OS['lamps']:
    d, p, q = nearroad((x, z)); l = math.dist(p, q); t = max(0, min(1, ((x - p[0]) * (q[0] - p[0]) + (z - p[1]) * (q[1] - p[1])) / l ** 2)); f = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); put('lamp', x, z, a=math.atan2(f[0] - x, f[1] - z), s=1.05)
# SO2 planters: two palms each, flowering shrubs between; pots by the lobby; roof palms; balcony shrubs on the solid parapets
for s in (-1, 1):
    for z, h in ((15.2, .72), (19.6, .62)): put('palm', *FS(s * 12.24, z), y=.62, s=h)
    for k in range(13): x, z = s * 12.24 + (.72 if k % 2 else -.72), 13.95 + k * .59; put('bushf' if k % 3 else 'bush', *FS(x, z), y=.62, s=round(rn.uniform(.62, .78), 2))
    for x, z in ((9.4, 14.0),): put('potbase', *FS(s * x, z), y=.45, a=0, s=1.45); put('pot', *FS(s * x, z), y=.45, s=1.45)
    put('potbase', *FS(s * 5.0, 9.0), y=.46, a=0, s=1.3); put('pot', *FS(s * 5.0, 9.0), y=.46, s=1.3)
    for x, z in ((9.6, 10.6), (15.4, 8.6)): put('palm', *FS(s * x, z), y=39.3, s=.5)
    for x in (7.4, 11.6): put('bushf', *FS(s * x, 11.6), y=39.3, s=1.1)
for s in (-1, 1):                                                     # two flower planters at the head of the ramp: 6 m clear between them
    put('planter', *FS(s * 4.0, 19.0), y=.45, a=CR['rot']); put('planting', *FS(s * 4.0, 19.0), y=.45)
XB = [3.95, 8.1, 12.25, 15.6]
for f in range(9):
    for s in (-1, 1):
        for k in range(3):
            if (f + k + (s > 0)) % 3 == 0:
                for u in (.2, .5, .8): put('balc', *FS(s * (XB[k] + (XB[k + 1] - XB[k]) * u), 13.02), y=7 + f * 3.3 + (.38 if f == 0 else .20) + .60, s=round(rn.uniform(.55, .72), 2))
# café: the game's four tables, three chairs each, four pots
for i, (x, z) in enumerate(((-2.6, 6.4), (2.6, 6.4), (-2.6, 9.6), (2.6, 9.6))):
    put('tableb' if i % 3 else 'table', *FC_(x, z), y=.03, a=CAFE['rot'])
    for k in range(3): a = 2.09 * k + .5 + i; u = (x + .78 * math.cos(a), z + .78 * math.sin(a)); put('chair', *FC_(*u), y=.03, a=math.atan2(-math.cos(a), -math.sin(a)) + CAFE['rot'])
for x, z in ((-5.4, 11), (5.4, 11), (-5.4, 4.8), (5.4, 4.8)): put('potbase', *FC_(x, z), y=.03, a=0, s=1.35); put('pot', *FC_(x, z), y=.03, s=1.35)
# plaza: benches, bins and flower beds (these get solids in the hook), clear of the walk from the spawn to the doors and to the café
DOOR = FS(0, 20); CF = FC_(0, 9); PAL = OS['P']; LAM = [(l[0], l[1]) for l in OS['lamps']]; CARS = OS['cars']; taken = []
def free(x, z, r): return wall(x, z) > r + .8 and not any(onroad(x + (r + .5) * math.cos(t), z + (r + .5) * math.sin(t)) for t in [k * .785 for k in range(8)]) and min(math.dist((x, z), q) for q in PAL + LAM + CARS) > r + 1.0 and min(segd((x, z), SP, DOOR), segd((x, z), SP, CF), segd((x, z), DOOR, CF)) > r + 2.2 and math.dist((x, z), SP) > r + 4.5 and all(math.dist((x, z), t[:2]) > r + t[2] + 1.5 for t in taken) and math.dist((x, z), (OS['shelter']['x'], OS['shelter']['z'])) > 5
cand = sorted((math.dist((lx, lz), (0, 35)), lx, lz) for lx in range(-34, 35) for lz in range(24, 54))
for kind_, r_, n_ in (('bed', 1.6, 4), ('bench', 1.0, 6)):
    k = 0
    for d, lx, lz in cand:
        x, z = FS(lx, lz)
        if k < n_ and free(x, z, r_) and (kind_ == 'bed' or all(math.dist((x, z), t[:2]) > 5 for t in taken)):
            taken.append((x, z, r_)); k += 1
            if kind_ == 'bed': put('bedbase', x, z); put('bed', x, z)
            else:
                a = math.atan2(SP[0] - x, SP[1] - z); put('bench', x, z, a=a)
                if k % 2: put('bin', x + 1.45 * math.cos(a), z - 1.45 * math.sin(a), a=a)
# gardens and verges: shrubs at the villas' corners (street sides), a line of shrubs down the median
clear_ = lambda x, z, r: not onroad(x, z) and min(math.dist((x, z), q) for q in PAL + CARS) > r + .5 and wall(x, z) > r
for i, r in enumerate(VI):
    g = grow(r, -.9)
    for j in range(len(g)):
        p, q = g[j - 1], g[j]; l = math.dist(p, q); n = max(1, int(l / 6.5))
        for k in range(n):
            t = (k + .12) / n; x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            if (i * 3 + j * 5 + k) % 5 < 3 and clear_(x, z, .6): put('bushf' if (i + j + k) % 3 == 0 else 'bush', x, z, s=round(rn.uniform(.9, 1.35), 2))
big = [rl['p'] for rl in OS['roadLines'] if rl['w'] >= 10][0]
for p, q in zip(big, big[1:]):
    l = math.dist(p, q); n = max(1, int(l / 4.2)); nx, nz = (q[1] - p[1]) / l, -(q[0] - p[0]) / l
    for k in range(n):
        for s in (-1, 1):
            hits = [o for o in [5.4 + u * .3 for u in range(20)] if not onroad(p[0] + (q[0] - p[0]) * k / n + nx * o * s, p[1] + (q[1] - p[1]) * k / n + nz * o * s)]
            if not hits: continue
            o = (hits[0] + hits[-1]) / 2; x, z = p[0] + (q[0] - p[0]) * k / n + nx * o * s, p[1] + (q[1] - p[1]) * k / n + nz * o * s
            if .9 < hits[-1] - hits[0] < 5.4 and green(x, z) and clear_(x, z, .5) and math.dist((x, z), (OS['shelter']['x'], OS['shelter']['z'])) > 4: put('bushf' if k % 3 == 0 else 'bush', x, z, s=round(rn.uniform(.8, 1.1), 2))
os.makedirs(KIT + 'oasis_B/cache', exist_ok=True); json.dump(P, open(KIT + 'oasis_B/cache/props.json', 'w'), separators=(',', ':'))
c2 = coll('osB_props'); clear(c2)
near = {'palm': [30, 70, 160], 'ring': [45], 'lamp': [45], 'bush': [22, 60], 'bushf': [22, 60], 'balc': [], 'table': [], 'tableb': [], 'chair': [], 'bench': [], 'bin': [], 'pot': [], 'potbase': [], 'bed': [35], 'bedbase': [], 'planter': [], 'planting': []}
for k, S in P.items():                                                # preview copies in Blender, LOD by distance to the spawn
    for x, y, z, a, s, *_ in S:
        d = zone_d(x, z); l = sum(d >= v for v in near[k]); n = ('bushf_lod1' if k == 'balc' else k + ('_lod%d' % l if l else '')); o0 = O_.get('osB_proto_' + n) or O_['dtB_proto_' + n]; o = O_.new('osB_i_' + k, o0.data); c2.objects.link(o); o.location = G(x, y, z); o.rotation_euler = (0, 0, a); o.scale = (s, s, s)
say(counts={k: len(v) for k, v in P.items()}, lods=T, bench=P['bench'], bed=P['bedbase']); save('props')
