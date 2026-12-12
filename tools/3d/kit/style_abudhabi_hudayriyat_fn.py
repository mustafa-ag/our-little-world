# Hudayriyat (abudhabi_hudayriyat), style B ("Cartoon" in the game): the beach park of the "Food Trucks" mission.
# Lush lawns with warm paved paths, a long sandy beach with striped umbrellas, loungers and lifeguard towers, rocks and a
# white coping along the rest of the shore, wooden pontoons in the marina, toy buildings on the game's own footprints, the
# food-truck court (a patterned round plaza with festoon-light poles round it) and a cycle track where the mission's is.
# Needs style_abudhabi_kit_fn.py (helpers + street props) and kit/data/city_hudayriyat.json next to it.
# Run as is -> preview renders in kit/preview/ (SHOTS='abcd'). EXPORT=<path.glb> -> joins by material and exports.
# Everything is in GAME coordinates, so the game adds the model at the origin, unrotated. Collision is untouched: the
# buildings stand on the game's footprints, and the street props are swapped in by tools/3d/v20/abudhabi_v20.js.
import bpy, os, json, math, random
from math import sin, cos, pi
KITD = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
_g = globals()
_g['LIB_ONLY'] = 1
exec(compile(open(os.path.join(KITD, 'style_abudhabi_kit_fn.py')).read(), 'style_abudhabi_kit_fn.py', 'exec'), _g)
city = json.load(open(os.path.join(KITD, 'data', 'city_hudayriyat.json')))
sc = new_scene('style_abudhabi_hudayriyat')
P = place_mats()
K = palette()
rnd = random.Random(21)
objs = []
objs += build_ground(city, P, base='lawn')
objs += build_buildings(city, P, seed=3)

# ---------------- the food-truck court (TK.plan for this map: centre, radius 16.5, bench, cycle track) ----------------
CC, CR = (-92.07, -108.97), 16.5
U = (0.9487, 0.3162)  # from the bench towards the court
A_ = (-U[1], U[0])     # along the cycle track
TC = (-127.54, -120.79)
BENCH = (-137.07, -123.97)


def circle(c, r, n=48):
    return [(c[0] + cos(i / n * 2 * pi) * r, c[1] + sin(i / n * 2 * pi) * r) for i in range(n)]


objs.append(flat_poly('ct_base', [circle(CC, CR + 4.5, 64)], .04, P['paving']))
for r, w, m in ((CR + 4.2, .6, P['pavingB']), (CR, .9, P['trims'][3]), (CR - 1.2, .5, P['pavingC']), (CR - 5, 2.2, P['pavingB']), (6.5, .7, P['trims'][1]), (3, .5, P['pavingC'])):
    objs.append(put_ribbon('ct_ring', circle(CC, r, 64), w, .046, m, closed=True))
for k in range(8):  # a sun of eight rays in the middle
    a = k / 8 * 2 * pi
    pts = [(CC[0] + cos(a) * 3.3, CC[1] + sin(a) * 3.3), (CC[0] + cos(a) * 6.2, CC[1] + sin(a) * 6.2)]
    objs.append(put_ribbon('ct_ray', pts, .7, .045, P['awn'][2]))
objs.append(flat_poly('ct_mid', [circle(CC, 2.7, 32)], .047, P['awn'][2]))
# festoon-light poles round the court with strings of bulbs between them
NP = 10
poles = [(CC[0] + cos((k + .5) / NP * 2 * pi) * (CR + 3.2), CC[1] + sin((k + .5) / NP * 2 * pi) * (CR + 3.2)) for k in range(NP)]
bulb = mat('bulb', (255, 214, 120), .3, emit=3.0)
for k, (x, z) in enumerate(poles):
    V, F = lathe([(0, 0), (.16, 0), (.16, .1), (.07, .18), (.06, 4.3), (.09, 4.35), (.04, 4.5), (0, 4.52)], 10)
    objs.append(mk('ct_pole', xf(V, (x, 0, z)), F, K['iron']))
    objs.append(ball('ct_top', x, 4.55, z, .08, K['gold'], seg=8))
    x2, z2 = poles[(k + 1) % NP]
    path = []
    for i in range(13):
        t = i / 12
        path.append((x + (x2 - x) * t, 4.25 - .9 * sin(pi * t), z + (z2 - z) * t))
    objs.append(put_tube('ct_wire', path, .015, K['iron'], 4, False))
    for i in range(1, 12, 1):
        t = i / 12
        bx, by, bz = x + (x2 - x) * t, 4.25 - .9 * sin(pi * t) - .12, z + (z2 - z) * t
        V, F = lathe([(0, .1), (.06, .0), (0, -.08)], 6)
        objs.append(mk('ct_bulb', xf(V, (bx, by, bz)), F, bulb))

# ---------------- the cycle track where the mission lays its own ----------------
s0, s1 = -46, 14
cl = [(TC[0] + A_[0] * s, TC[1] + A_[1] * s) for s in range(s0, s1 + 1, 2)]
objs.append(put_ribbon('tr_base', cl, 6.6, .042, P['track']))
for off in (-3.0, 3.0):
    objs.append(put_ribbon('tr_edge', [(x + U[0] * off, z + U[1] * off) for x, z in cl], .16, .047, P['line']))
for s in range(s0 + 1, s1 - 1, 5):
    a = (TC[0] + A_[0] * s, TC[1] + A_[1] * s)
    b = (TC[0] + A_[0] * (s + 2.4), TC[1] + A_[1] * (s + 2.4))
    objs.append(put_ribbon('tr_dash', [a, b], .14, .047, P['line']))
for s in (s0 + 8, -6, s1 - 6):  # little bicycle symbols painted on each lane
    for lane in (-1.5, 1.5):
        cx, cz = TC[0] + A_[0] * s + U[0] * lane, TC[1] + A_[1] * s + U[1] * lane
        for wo in (-.55, .55):
            objs.append(put_ribbon('tr_bike', circle((cx + A_[0] * wo, cz + A_[1] * wo), .32, 16), .07, .048, P['line'], closed=True))
        objs.append(put_ribbon('tr_bike', [(cx - A_[0] * .55, cz - A_[1] * .55), (cx, cz), (cx + A_[0] * .55, cz + A_[1] * .55)], .07, .048, P['line']))
        objs.append(put_ribbon('tr_bike', [(cx, cz), (cx + A_[0] * .2 + U[0] * .05, cz + A_[1] * .2 + U[1] * .05)], .07, .048, P['line']))

# ---------------- beach dressing and the marina pontoons ----------------
bo, spots = beach_dressing(city, P, K)
objs += bo
objs += pontoons(city, P)

PV = [('palm', -134.4, -133.1, -.27, 1.19), ('palm', -131.8, -135.8, 2.15, 1.16), ('palm', -132.24, -142.41, 2.86, 1.18), ('rplanter', -132.24, -142.41, 0, 1),
      ('palm', -114.77, -103.11, 3, 1.14), ('rplanter', -114.77, -103.11, 0, 1), ('palm', -105.17, -90.19, -.39, 1), ('rplanter', -105.17, -90.19, 0, 1),
      ('palm', -153.99, -157.8, 2.51, .98), ('rplanter', -153.99, -157.8, 0, 1), ('palm', -170.05, -153.89, -1.22, 1.09), ('rplanter', -170.05, -153.89, 0, 1),
      ('bench', -136.13, -135.93, .76, 1), ('bench', -119.09, -125.17, -.16, 1), ('bench', -118.94, -126.05, 2.98, 1), ('bench', -113, -139.19, -.36, 1),
      ('bench', -93, -127.17, 1.51, 1), ('bench', -93.9, -127.23, -1.63, 1), ('lamp', -104.73, -98.83, 0, 1.25), ('lamp', -76.45, -125.89, 0, 1.25),
      ('shrub', -112.68, -117.31, 1.21, .9), ('shrub', -93.73, -113.04, 2.82, 1.39), ('shrub', -92.5, -113.24, -1.35, 1.16), ('shrub', -93.28, -114.43, -.77, 1.32),
      ('bin', -117.01, -125.61, 0, 1), ('bin', -111.5, -138.63, 0, 1), ('bin', -91.45, -127.2, 0, 1)]
VIEWS = {'a': ((-150, 9, -160), (-100, 1, -108)), 'b': ((-128, 3.2, -137), (-95, 2, -105)), 'c': ((-60, 60, -170), (-40, 0, -40)),
         'd': ((-30, 14, 40), (60, 0, 20)), 'e': ((150, 30, 160), (60, 0, 40))}
result = finish(sc, 'hudayriyat', PV, VIEWS)
