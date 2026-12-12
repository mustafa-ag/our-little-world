# Noya Plaza (abudhabi_noya), style B ("Cartoon"): a quiet Yas community of family houses and low apartment blocks.
# Builds scene "style_abudhabi_noya" from the layout dump kit/nb_dump/abudhabi_noya.json (footprints, palms, lamps as the
# game placed them). Run as is -> preview renders; EXPORT=<path.glb> -> the place (no ground), in GAME coordinates.
import os, json, math, random
from math import sin, cos, pi, atan2, hypot
KITD = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
exec(compile(open(os.path.join(KITD, 'style_nb_lib.py')).read(), 'style_nb_lib.py', 'exec'), globals())
sc = nb_scene('style_abudhabi_noya')
exec(compile(open(os.path.join(KITD, 'style_nb_build.py')).read(), 'style_nb_build.py', 'exec'), globals())
D = json.load(open(os.path.join(KITD, 'nb_dump', 'abudhabi_noya.json')))
C = D['city']
SP = C['spawn']
random.seed(6)


def seg_dist(px, pz, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dz * dz or 1
    t = max(0, min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / L2))
    return hypot(px - a[0] - dx * t, pz - a[1] - dz * t)


def road_dist(x, z):
    d = 1e9
    for rl in C['roadLines']:
        P = rl['p']
        for i in range(len(P) - 1):
            d = min(d, seg_dist(x, z, P[i], P[i + 1]) - rl['w'] / 2)
    return d


def front_edge(r):
    E = edges(ccw(r))
    best, bi = 1e9, 0
    for i, (a, b, L, u, n) in enumerate(E):
        if L < 3:
            continue
        mx, mz = (a[0] + b[0]) / 2 + n[0] * 2, (a[1] + b[1]) / 2 + n[1] * 2
        d = road_dist(mx, mz)
        if d < best:
            best, bi = d, i
    return bi


# ---------------- 1. every generic building ----------------
nb = {'villa': 0, 'block': 0}
for bi, b in enumerate(C['buildings']):
    r = b['p'][0]
    if len(r) < 3:
        continue
    A = abs(area2(r)) / 2
    c = centroid(r)
    dist = hypot(c[0] - SP[0], c[1] - SP[1])
    det = 2 if dist < 150 else 1 if dist < 230 else 0
    seed = bi * 7 + 3
    ONLY = globals().get('ONLY')
    isv = b['h'] <= 11 and A < 400
    if ONLY and ONLY != ('villa' if isv else 'block'):
        continue
    if isv:
        villa(r, scheme=[0, 1, 3, 2, 4, 6][bi % 6], front=front_edge(r), detail=det, seed=seed,
              roof='hip' if len(r) == 4 and (bi // 2) % 3 != 2 else 'flat')
        nb['villa'] += 1
    else:
        h = b['h']
        block(r, h, scheme=[1, 0, 2, 4, 5, 3, 6][bi % 7], front=front_edge(r), detail=det if h < 60 else 1, seed=seed,
              crown=False, podium=4.0, balconies=True)
        nb['block'] += 1

for k in D['kids']:
    g = k.get('g') or ''
    if g == 'palmT':
        for i, L in enumerate(k.get('L', [])):
            palm(L[0], L[2], L[4], seed=i * 13 + 5)
    if g == 'ASSET.lamp' and k.get('c'):
        seen = set()
        for L in k.get('L', []):
            key = (round(L[0], 1), round(L[2], 1))
            if key in seen:
                continue
            seen.add(key)
            street_lamp(L[0], L[2], 1.0, L[3])
place = finish(sc.collection, 'noyafn')
if not globals().get('EXPORT'):
    ground(C)
    for o in finish(sc.collection, 'pv'):
        o['preview'] = 1
tris = tris_of(place)
if globals().get('EXPORT'):
    size = nb_export(sc, EXPORT, place)
    result = {'export': EXPORT, 'bytes': size, 'tris': tris, 'objects': len(place), 'n': nb}
else:
    nb_light(sc, (50, 0, 140), night=bool(globals().get('NIGHT')))
    out = []
    V = {'a': ((SP[0] + 30, 14, SP[1] + 40), (SP[0] - 20, 4, SP[1] - 30), 26), 'b': ((SP[0] - 150, 110, SP[1] + 150), (SP[0], 0, SP[1]), 30)}
    for k in globals().get('SHOTS', 'ab'):
        if k in V:
            loc, tgt, lens = V[k]
            out.append(nb_shot(sc, 'noya_fn_%s%s.png' % (k, '_n' if globals().get('NIGHT') else ''), loc, tgt, lens))
    result = {'tris': tris, 'objects': len(place), 'n': nb, 'shots': out}
