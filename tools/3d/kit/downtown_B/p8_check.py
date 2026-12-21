# Downtown B, part 8.4: checks of palms and planters (bushes join in 8.3).
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p7_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
P = json.load(open(KIT + 'downtown_B/cache/plants.json')); fu = json.load(open(KIT + 'downtown_B/cache/furniture.json')); inl = land_test(); kd = shore_kd(shore_edges(), .1)
road = [[clean_ring(r) for r in rings_of(p)] for p in DATA['roads']]; BL = [[tuple(x) for x in b['r']] for b in DATA['L']]
def onroad(x, z): return any(sum(inside((x, z), r) for r in p) % 2 for p in road)
A, Q = P['palm'], P['planter']; pl = [(p[0], p[1]) for p in Q]; F = [f[:2] for f in fu['lamp'] + fu['bench'] + fu['bin']]
rail = [(r[0] + math.cos(r[2]) * t * r[3], r[1] - math.sin(r[2]) * t * r[3]) for r in fu['rail'] for t in (-1.2, -.8, -.4, 0, .4, .8, 1.2)]
dm = lambda p, S: min(math.dist(p, s) for s in S)
result = {'palms_off_land': [p[:2] for p in A if not inl(p[0], p[1])], 'palms_on_road': [p[:2] for p in A if onroad(p[0], p[1])], 'palms_in_building': sum(min(sdist(p[:2], r) for r in BL) < .3 for p in A),
          'palm_rail_min': round(min(dm(p[:2], rail) for p in A), 2), 'palm_furniture_min': round(min(dm(p[:2], F) for p in A), 2), 'palm_palm_min': round(min(math.dist(a[:2], b[:2]) for i, a in enumerate(A) for b in A[:i]), 2),
          'planter_rail_min': round(min(dm(p, rail) for p in pl), 2), 'planter_shore_min': round(min(kd.find((*p, 0))[2] for p in pl), 2), 'planter_furniture_min': round(min(dm(p, F) for p in pl), 2),
          'planter_planter_min': round(min(math.dist(a, b) for i, a in enumerate(pl) for b in pl[:i]), 2), 'planter_wall_min': round(min(min(sdist(p, r) for r in BL) for p in pl), 2), 'rocket_ring': [p for p in A if 32 < math.dist(p[:2], FC) < 56],
          'bushes_off_land': sum(not inl(p[0], p[1]) for k in ('bush', 'bushf') for p in P.get(k, [])), 'bushes_on_road': sum(onroad(p[0], p[1]) for k in ('bush', 'bushf') for p in P.get(k, [])),
          'bush_rail_min': round(min(dm(p[:2], rail) for k in ('bush', 'bushf') for p in P[k]), 2), 'bush_furniture_min': round(min(dm(p[:2], F) for k in ('bush', 'bushf') for p in P[k]), 2), 'bush_palm_min': round(min(dm(p[:2], [q[:2] for q in A]) for k in ('bush', 'bushf') for p in P[k]), 2),
          'beds': [(p[:2], 'spawn', round(math.dist(p[:2], SP), 1), 'furniture', round(dm(p[:2], F), 1), 'wall', round(min(sdist(p[:2], r) for r in BL), 1), 'fountain', round(math.dist(p[:2], FC), 1)) for p in P['bed']], 'pots': [p[:2] for p in P['pot']],
          'spawn_min': round(dm(SP, [p[:2] for p in A]), 1)}
