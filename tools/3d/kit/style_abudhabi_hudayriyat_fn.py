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

# ---------------- the food-truck court and the cycle track ----------------
# The mission plans its court and track at runtime (TK.plan), so both are built round the origin as their own meshes
# (court_*, track_*): the game moves them onto the plan (centre / track centre, turned along the track), and when no
# mission is running leaves them where the plan usually lands. Local axes: +x from the bench towards the court, +z along the track.
Ctx.prefix = 'court'
CC, CR = (0.0, 0.0), 16.5
U = (1.0, 0.0)
A_ = (0.0, 1.0)
TC = (0.0, 0.0)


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
Ctx.prefix = 'track'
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

Ctx.prefix = ''

# ---------------- cartoon food trucks (swapped in for the mission's box trucks; the game recolours trk_c1 / trk_c2) ----------------
# Same layout as tkTruck in trucks_v18.js: forward +z, serving hatch on the +x side, body z -2.4..1.5, cab to z 2.78.
C1 = mat('trk_c1', (255, 111, 97), .35, coat=.6)
C2 = mat('trk_c2', (255, 194, 63), .35, coat=.6)
TW = mat('trk_white', (250, 248, 244), .35, coat=.4)
TD = mat('trk_dark', (40, 36, 44), .5)
TG = mat('trk_glass', (150, 214, 240), .05, coat=1.0, spec=.8)
TL = mat('trk_light', (255, 246, 210), .2, emit=1.5)
TR = mat('trk_red', (230, 50, 50), .3, emit=.6)
TC_ = mat('trk_chrome', (220, 226, 232), .15, spec=.9, metal=.8)
Ctx.prefix = 'truck'
rbox('t_body', C1, (0, 1.72, -.45), (2.16, 2.1, 3.9), bev=.28, seg=3)
rbox('t_skirt', C2, (0, .78, -.45), (2.2, .3, 3.94), bev=.1, seg=2)
rbox('t_roof', TW, (0, 2.83, -.45), (2.0, .14, 3.7), bev=.06, seg=2)
rbox('t_cab', C2, (0, 1.32, 2.1), (2.04, 1.5, 1.4), bev=.3, seg=3)
rbox('t_bonnet', C2, (0, .95, 2.62), (1.9, .7, .5), bev=.2, seg=3)
rbox('t_wind', TG, (0, 1.68, 2.72), (1.7, .62, .08), bev=.05, seg=2, pitch=-.25)
for sx in (-1, 1):
    rbox('t_sidewin', TG, (sx * 1.03, 1.65, 2.05), (.06, .55, .8), bev=.04)
    put_lathe('t_head', [(0, 0), (.13, 0), (.14, .04), (0, .06)], TL, (sx * .7, .95, 2.88), 12, pitch=pi / 2)
    rbox('t_mirror', TD, (sx * 1.18, 1.75, 2.45), (.1, .22, .14), bev=.03)
    put_lathe('t_tail', [(0, 0), (.09, 0), (.1, .03), (0, .05)], TR, (sx * .8, 1.05, -2.42), 10, pitch=-pi / 2)
rbox('t_grille', TC_, (0, .82, 2.88), (1.0, .26, .06), bev=.03)
rbox('t_bumperF', TC_, (0, .55, 2.9), (2.0, .16, .16), bev=.06)
rbox('t_bumperB', TC_, (0, .62, -2.45), (2.0, .16, .16), bev=.06)
# the serving hatch: a frame, dark inside, a counter shelf, a striped awning with a scalloped hem
rbox('t_hatchin', TD, (1.06, 1.95, -.45), (.06, .95, 2.35), bev=.02)
for z in (-1.65, .75):
    rbox('t_hframe', TW, (1.1, 1.95, z), (.1, 1.1, .12), bev=.03)
for y in (1.45, 2.47):
    rbox('t_hframe', TW, (1.1, y, -.45), (.1, .1, 2.5), bev=.03)
rbox('t_counter', TW, (1.3, 1.45, -.45), (.5, .08, 2.5), bev=.03)
for k in range(8):
    z0 = -1.8 + k * 2.7 / 8
    z1 = z0 + 2.7 / 8
    c = C2 if k % 2 == 0 else TW
    mk_raw('t_awn', [(1.08, 2.66, z0), (1.08, 2.66, z1), (2.0, 2.38, z1), (2.0, 2.38, z0)], [(0, 1, 2, 3)], c)
    mk_raw('t_awnv', [(2.0, 2.38, z0), (2.0, 2.38, z1), (2.0, 2.18, (z0 + z1) / 2)], [(0, 1, 2)], c)
for z in (-1.75, .85):
    put_tube('t_strut', [(1.08, 2.2, z), (1.95, 2.38, z)], .025, TD, 6)
# the sign board (the game's own name sign hangs in front of it)
rbox('t_board', C2, (1.0, 3.25, -.45), (.1, 1.0, 2.75), bev=.04)
rbox('t_boardT', TW, (1.0, 3.78, -.45), (.14, .08, 2.8), bev=.03)
# chimney vent and a roof rail
put_lathe('t_vent', [(0, 0), (.14, 0), (.14, .35), (.2, .38), (.2, .45), (0, .47)], TC_, (-.5, 2.9, -1.6), 12)
# wheels: one, round the x axis (the game spins them about x)
Ctx.prefix = 'twheel'
V, F = lathe([(.2, -.15), (.33, -.16), (.41, -.12), (.42, 0), (.41, .12), (.33, .16), (.2, .15)], 16)
mk('w_tyre', xf(V, (0, 0, 0), roll=pi / 2), F, TD)
V, F = lathe([(0, .16), (.2, .15), (.24, .1), (0, .12)], 12)
mk('w_hub', xf(V, (0, 0, 0), roll=-pi / 2), F, TC_)
mk('w_hub', xf(V, (0, 0, 0), roll=pi / 2), F, TC_)
# a big fun thing on each roof: a burger (Smash Dash), a takeaway cup (Saddle), a bowl of luqaimat (Luqma Lab)
Ctx.prefix = 'ttop0'
bun = mat('trk_bun', (236, 160, 70), .45, coat=.3)
put_lathe('tp_bunB', [(0, 0), (.7, 0), (.78, .08), (.75, .2), (0, .22)], bun, (0, 2.9, -.6), 20)
put_lathe('tp_patty', [(0, .22), (.8, .22), (.84, .3), (.8, .4), (0, .4)], mat('trk_patty', (110, 60, 36), .6), (0, 2.9, -.6), 20)
V, F = [], []
for k in range(17):
    a = k / 16 * 2 * pi
    r = .9 + .08 * sin(a * 6)
    V += [(r * cos(a), .43 - .05 * (k % 2), r * sin(a)), (.0, .45, .0)]
mk('tp_cheese', xf([(x, y, z) for x, y, z in V], (0, 2.9, -.6)), [(i * 2, i * 2 + 2, i * 2 + 1) for i in range(16)], mat('trk_cheese', (255, 200, 40), .4), fix=False)
put_lathe('tp_lettuce', [(0, .45), (.86, .45), (.9, .5), (0, .52)], mat('trk_lettuce', (110, 200, 60), .5), (0, 2.9, -.6), 20)
put_lathe('tp_bunT', [(0, .5), (.8, .5), (.82, .62), (.72, .9), (.45, 1.08), (0, 1.14)], bun, (0, 2.9, -.6), 20)
for k in range(9):
    a = k * 2.4
    ball('tp_seed', cos(a) * .45 * (k % 3 + 1) / 3, 2.9 + 1.0 - .1 * (k % 3), -.6 + sin(a) * .45 * (k % 3 + 1) / 3, .05, TW, (1, .5, 1), 6)
Ctx.prefix = 'ttop1'
put_lathe('tp_cup', [(0, 0), (.5, 0), (.68, 1.4), (0, 1.4)], TW, (0, 2.9, -.6), 20)
put_lathe('tp_sleeve', [(.55, .4), (.62, .95)], mat('trk_sleeve', (170, 120, 80), .6), (0, 2.9, -.6), 20)
put_lathe('tp_lid', [(0, 1.4), (.74, 1.4), (.74, 1.5), (.6, 1.62), (0, 1.66)], TD, (0, 2.9, -.6), 20)
put_tube('tp_steam', [(0, 4.7, -.6), (.15, 4.95, -.6), (-.1, 5.2, -.6), (.1, 5.45, -.6)], .06, TW, 6)
Ctx.prefix = 'ttop2'
put_lathe('tp_bowl', [(0, 0), (.55, 0), (.95, .4), (.98, .5), (0, .45)], mat('trk_bowl', (40, 180, 180), .3, coat=.5), (0, 2.9, -.6), 20)
rr2 = random.Random(9)
for k in range(14):
    a, d = rr2.uniform(0, 6.28), rr2.uniform(0, .6)
    ball('tp_luq', cos(a) * d, 2.9 + .55 + rr2.uniform(0, .2), -.6 + sin(a) * d, .2, mat('trk_luq', (214, 140, 50), .3, coat=.6), (1, .9, 1), 10)
put_tube('tp_drip', [(-.6, 3.8, -.9), (0, 3.85, -.5), (.5, 3.8, -.2)], .05, mat('trk_honey', (180, 90, 20), .2, coat=.8), 6)
Ctx.prefix = ''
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
def _place_moving():
    import mathutils
    for o in sc.objects:
        pre = o.get('prefix')
        if pre == 'court':
            o.location = G(-92.07, 0, -108.97)
        elif pre == 'track':
            o.location = G(-127.54, 0, -120.79)
            o.rotation_euler = (0, 0, math.atan2(-0.9487, -0.3162) * -1)
FINISH_HOOK = None if globals().get('EXPORT') else _place_moving
result = finish(sc, 'hudayriyat', PV, VIEWS)
