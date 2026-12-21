# Downtown B, part 4.5: numeric checks of the furniture placement (no renders).
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
F = json.load(open(KIT + 'downtown_B/cache/furniture.json')); inland = land_test(); kd = shore_kd(shore_edges(), .1)
def d_shore(x, z): return kd.find((x, z, 0))[2]
def seg_d(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1))); return math.dist((a[0] + t * dx, a[1] + t * dz), p)
def solid_d(p, R):
    ins = False; best = min(seg_d(p, R[j - 1], R[j]) for j in range(len(R)))
    for j in range(len(R)):
        a, b = R[j - 1], R[j]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: ins = not ins
    return -best if ins else best
def ends(r): co, si = math.cos(r[2]), math.sin(r[2]); h = 1.2 * r[3]; return (r[0] - co * h, r[1] + si * h), (r[0] + co * h, r[1] - si * h)
Rl = [ends(r) for r in F['rail']]; res = {}
pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in Rl for t in (0, .25, .5, .75, 1)]
ds = [d_shore(*p) for p in pts]
res['rail_off_land'] = sum(not inland(*p) for p in pts); res['rail_to_shore_m'] = [round(min(ds), 2), round(max(ds), 2)]
free = [p for a, b in Rl for p in (a, b) if sum(math.dist(p, q) < .06 for s in Rl for q in s) < 2]
res['open_rail_ends'] = len(free); res['end_posts'] = len(F['railpost'])
bad = []
for s in DATA['shore']:                                               # every railing point of the game must still have a rail by it
    p = (s[0] - .4 * s[2], s[1] - .4 * s[3])
    if min(seg_d(p, a, b) for a, b in Rl) > .35: bad.append([round(v, 1) for v in p])
res['game_rail_points_missed'] = [len(bad), bad[:6]]
big = [b for b in DATA['L']] + [b for b in DATA['M'] if b['h'] != .5]
def clear(name, r): return sorted((round(min(solid_d((x, z), b['r']) for b in big), 2), round(x, 1), round(z, 1)) for x, z, *_ in F[name])[:3]
res['nearest_building'] = {k: clear(k, 0) for k in ('lamp', 'bench')}
lb = sorted(round(min(math.dist(a[:2], b[:2]) for b in F['bench']), 2) for a in F['lamp']); res['lamp_to_bench_min'] = lb[:4]
res['lamp_on_land'] = sum(inland(*l[:2]) for l in F['lamp']); res['lamp_to_rail_min'] = round(min(min(seg_d(l[:2], a, b) for a, b in Rl) for l in F['lamp']), 2)
res['bench_off_land'] = sum(not inland(*l[:2]) for l in F['bench'])
out = []; sq = [b['r'] for b in DATA['M'] if b['h'] == .5]              # bench corners and bins against their solids
for b, R in zip(F['bench'], sq):
    co, si = math.cos(b[2]), math.sin(b[2])
    for x in (-.88, .88):
        for z in (-.30, .30): out.append(solid_d((b[0] + co * x + si * z, b[1] - si * x + co * z), R))
res['bench_outside_solid_max'] = round(max(out), 2); res['bin_outside_solid_max'] = round(max(min(solid_d(q[:2], R) for R in sq) + .22 for q in F['bin']), 2)
hist = {}
for b in DATA['M']:
    if b['h'] == 1.6: hist[round(b['r'][0][0]), round(b['r'][0][1])] = [round(math.dist(b['r'][i], b['r'][i - 1]), 1) for i in range(2)]
res['M_1.6_sample'] = list(hist.items())[:4]; res['M16_lamp_near'] = sorted(round(min(math.dist(l[:2], k) for k in hist), 1) for l in F['lamp'])[:3]
res['in_road'] = None
result = res
