# Kite B, part 1: sand (dunes, the bay, sea bed), sea sheet, boardwalk + kiosk deck, stairs, rope rail. Run: bl.sh - p1_ground.py
import os, math
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/kite_B/lib.py')).read(), L); globals().update({k: v for k, v in L.items() if not k.startswith('__')})
from mathutils import noise
c = coll('kb_ground')
XS = sorted({s * x for s in (1, -1) for x in [0, 6, 12, 18, 24, 30, 33, 37, 42, 48, 55, 63, 72, 82, 94, 108, 125, 145, 170, 200, 235, 275, 320, 370, 430, 500, 580, 680, 800]})
DS = [-900, -500, -260, -150, -96, -72, -58, -50, -44, -39, -35, -31, -27, -23, -20, -14, -8, -4, -1.5, 0, 2, 5, 10, 20, 34]
def ground(x, d):
    if d > 0: return -.07 * d if d < 12 else -.84 - .02 * (d - 12)
    side = min(max((abs(x) - 32) / 12, 0), 1); back = min(max((-d - 35) / 9, 0), 1); w = max(side * min(max((-d - 3) / 9, 0), 1), back)
    far = min(max((-d - 60) / 60, 0), 1); n = noise.noise((x * .055, d * .075, 3.1)) + .5 * noise.noise((x * .13, d * .17, 9))
    bw = 1 - min(max((abs(d + 25) - 3.5) / 3, 0), 1) if abs(x) < 100 else 0                            # level under the boardwalk
    return (.30 + .62 * n) * w * (1 - .8 * far) * (1 - bw)
b = B(1); V = [(x, ground(x, d), shore(x) + d) for d in DS for x in XS]; n = len(XS)
F = [[j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1] for j in range(len(DS) - 1) for i in range(n - 1)]
b.add('kiB_sand', V, F, smooth=True); o = b.obj('kiB_sand', c, False); inn = [v for v in V if abs(v[0]) <= 30 and -8 <= v[2] <= 12]
assert all(abs(v[1]) < 1e-6 for v in inn), 'walk area is not flat'
SX = [-3200, -1500] + XS + [1500, 3200]; SD = [-9, 0, 20, 70, 260, 3200]; shc = lambda x: shore(max(-800, min(800, x)))
b = B(1); n = len(SX); b.add('kiB_sea', [(x, .03, shc(x) + d if d < 3000 else 3400) for d in SD for x in SX], [[j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1] for j in range(len(SD) - 1) for i in range(n - 1)]); sea = b.obj('kiB_sea', c, False)
# ---- boardwalk
T = .30; b = B(0); P = 'kiB_paint'; X = [-96 + 3 * i for i in range(65)]; za, zb = -14.8, -11.2; dz = lambda x: bway(x)
for x0, x1 in zip(X, X[1:]):
    a, q = dz(x0), dz(x1); U = lambda x, z: (x / 2, -z / 2)
    b.add('kiB_deck', [(x0, T, zb + a), (x1, T, zb + q), (x1, T, za + q), (x0, T, za + a)], [[0, 1, 2, 3]], uv=[[U(x0, zb), U(x1, zb), U(x1, za), U(x0, za)]])
    for z, s in ((zb, 1), (za, -1)):                                      # edge beam, proud of the boards, over a dark skirt
        if s < 0 and -27 <= x0 and x1 <= 27: continue
        ring = [(z + s * .02, .0), (z + s * .02, .10), (z + s * .10, .10), (z + s * .12, .13), (z + s * .12, T), (z + s * .09, T + .035), (z - s * .06, T + .035), (z - s * .09, T)]; V = [(x0, y, zz + a) for zz, y in ring] + [(x1, y, zz + q) for zz, y in ring]; m = len(ring)
        b.paint(None, V, [[k, k + m, k + m + 1, k + 1] if s > 0 else [k + 1, k + m + 1, k + m, k] for k in range(m - 1)], cols=['soil'] + ['post'] * 2 + ['woodl'] * 4)
for x in range(-27, 27, 3): b.add('kiB_deck', [(x, T, za), (x + 3, T, za), (x + 3, T, -22), (x, T, -22)], [[0, 1, 2, 3]], uv=[[(z_ / 2 + .5, x_ / 2) for x_, z_ in ((x, za), (x + 3, za), (x + 3, -22), (x, -22))]])   # kiosk deck: boards the other way
b.box(P, -27, T - .02, za - .10, 27, T + .025, za + .06, .015, 'woodl')
for x0, z0, x1, z1 in ((-27.1, -22.12, 27.1, -21.94), (-27.12, -22, -26.94, za - .1), (26.94, -22, 27.12, za - .1)): b.box(P, x0, 0, z0, x1, T + .035, z1, .02, 'post')
ST = (-15, 0, 15)
for x in ST:                                                            # stairs: two treads, stringers
    for i, (z0, y) in enumerate(((-11.08, .20), (-10.76, .10))):
        for k in (0, 1): b.box(P, x - 1.5, y - .05, z0 + .16 * k + .008, x + 1.5, y, z0 + .16 * (k + 1) - .008, .012, 'woodl' if (i + k) % 2 else (.47, .25, .10))
        b.box(P, x - 1.45, 0, z0 + .02, x + 1.45, y - .05, z0 + .30, .0, 'soil')
    for s in (-1, 1): b.box(P, x + s * 1.56 - .06, 0, -11.1, x + s * 1.56 + .06, .17, -10.40, .02, 'post')
def rope(x0, x1):                                                          # posts with a sagging rope, sea side
    m = max(1, round((x1 - x0) / 2.6)); q = [x0 + (x1 - x0) * i / m for i in range(m + 1)]
    for x in q:
        z = -11.40 + dz(x); b.box(P, x - .075, T, z - .075, x + .075, 1.10, z + .075, .025, 'post'); b.lathe(P, [(.10, 1.10), (.115, 1.13), (.115, 1.17), (.07, 1.21)], (x, 0, z), 8, 'trim'); b.lathe(P, [(.09, .93), (.105, .955), (.105, .985), (.09, 1.01)], (x, 0, z), 8, 'rope', top=False)
    for u, v in zip(q, q[1:]):
        pts = [(u + (v - u) * t, .97 - .17 * 4 * t * (1 - t), -11.40 + dz(u) + (dz(v) - dz(u)) * t) for t in (0, .2, .4, .6, .8, 1)]; b.tube(P, pts, .028, 5, 'rope')
gaps = [-96] + [x + s * 1.62 for x in ST for s in (-1, 1)] + [96]
for i in range(0, len(gaps), 2): rope(gaps[i], gaps[i + 1])
o2 = b.obj('kiB_walk', c); print('PART1', {q.name: (tris(q), bbox(q)) for q in (o, sea, o2)}); backup()
