# Saadiyat (abudhabi_saadiyat), style B ("Cartoon" in the game): Mamsha al Saadiyat's promenade and beach, and out on
# the water the landmark, a cartoon Louvre Abu Dhabi: a wide shallow dome whose star lattice is built as geometry
# (three crossing families of white ribs over a darker silver shell, gold star medallions at the crossings), resting
# over a little medina of white cubes on a plinth in the sea. The dome sits offshore, outside the walkable map.
# Needs style_abudhabi_kit_fn.py and kit/data/city_saadiyat.json. SHOTS / EXPORT as in the other place scripts.
import bpy, os, json, math, random
from math import sin, cos, pi, sqrt
KITD = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
_g = globals()
_g['LIB_ONLY'] = 1
exec(compile(open(os.path.join(KITD, 'style_abudhabi_kit_fn.py')).read(), 'style_abudhabi_kit_fn.py', 'exec'), _g)
city = json.load(open(os.path.join(KITD, 'data', 'city_saadiyat.json')))
sc = new_scene('style_abudhabi_saadiyat')
P = place_mats()
K = palette()
objs = build_ground(city, P, base='paving')
objs += build_buildings(city, P, seed=7)
bo, spots = beach_dressing(city, P, K, every=24, inland=10)
objs += pontoons(city, P)

# ---------------- the Louvre Abu Dhabi, cartoon ----------------
LX, LZ = -40.0, -440.0      # out in the sea north of the beach
R, YR, CAP = 66.0, 26.0, 11.0  # dome radius, rim height, how far the top rises above the rim
shell = mat('louvre_shell', (150, 166, 186), .35, coat=.4)
under = mat('louvre_under', (96, 110, 130), .6)
rib = mat('louvre_rib', (250, 250, 252), .3, coat=.5, spec=.7)
star = mat('louvre_star', (246, 200, 90), .25, spec=.9, metal=.4)
cube = mat('louvre_cube', (252, 250, 244), .55)
cubeS = mat('louvre_cubeS', (236, 232, 224), .6)
plinth = mat('louvre_plinth', (232, 222, 206), .7)
lgl = mat('louvre_glass', (120, 200, 236), .06, coat=1.0, spec=.8)
# a sphere through the rim circle and the top
SR = (R * R + CAP * CAP) / (2 * CAP)
def dome_y(x, z, lift=0.0):
    r2 = (x - LX) ** 2 + (z - LZ) ** 2
    return YR + CAP - SR + sqrt(max(0, SR * SR - r2)) + lift


# shell (top) and underside
prof = []
for i in range(17):
    r = R * i / 16
    prof.append((r, YR + CAP - SR + sqrt(SR * SR - r * r)))
V, F = lathe(prof[::-1], 64)
objs.append(mk('lv_shell', xf(V, (LX, 0, LZ)), F, shell))
V, F = lathe([(R + 1.2, YR - 2.2), (R + 1.2, YR + .4), (R, YR + .6)], 64)
objs.append(mk('lv_rim', xf(V, (LX, 0, LZ)), F, rib))
V, F = lathe([(0, YR - 4.5), (R * .6, YR - 3.6), (R + 1.2, YR - 2.2)], 48)
objs.append(mk('lv_under', xf(V, (LX, 0, LZ)), F, under))
# the lattice: three crossing families of straight ribs (seen from above) laid over the shell, plus a finer offset set
for fam, (ang, sp, w, lift) in enumerate(((0, 7.5, .9, .35), (pi / 3, 7.5, .9, .35), (2 * pi / 3, 7.5, .9, .35),
                                          (pi / 6, 7.5, .45, .2), (pi / 2, 7.5, .45, .2), (5 * pi / 6, 7.5, .45, .2))):
    ux, uz = cos(ang), sin(ang)
    vx, vz = -uz, ux
    k = -R
    while k <= R:
        half = sqrt(max(0, R * R - k * k)) - .8
        if half > 2:
            pts = []
            t = -half
            while t <= half + 1e-6:
                x, z = LX + vx * k + ux * t, LZ + vz * k + uz * t
                pts.append((x, dome_y(x, z, lift), z))
                t += 3.0
            objs.append(dome_strip(pts, w, rib))
        k += sp
# gold eight-point stars where the main ribs cross (every second crossing)
for i in range(-9, 10):
    for j in range(-9, 10):
        x = LX + 7.5 * (i + j * .5)
        z = LZ + 7.5 * j * sqrt(3) / 2
        if (x - LX) ** 2 + (z - LZ) ** 2 > (R - 4) ** 2 or (i + j) % 2:
            continue
        pts = []
        for q in range(16):
            a = q / 16 * 2 * pi
            rr_ = 1.5 if q % 2 == 0 else .7
            pts.append((cos(a) * rr_, sin(a) * rr_))
        V, F = extrude2d(pts, .25)
        y = dome_y(x, z, .55)
        objs.append(mk('lv_star', xf([(a, c, b) for a, b, c in V], (x, y, z)), F, star, smooth=False))
# the plinth and the medina of white cubes under the dome, a glass lobby, the four piers
V, F = lathe([(0, 1.6), (R + 12, 1.6), (R + 12.5, 1.2), (R + 13, -1.5)], 64)
objs.append(mk('lv_plinth', xf(V, (LX, 0, LZ)), F, plinth))
rr = random.Random(5)
placed = []
for t in range(400):
    if len(placed) >= 44:
        break
    a = rr.uniform(0, 2 * pi)
    d = R * sqrt(rr.uniform(.02, .9))
    x, z = LX + cos(a) * d, LZ + sin(a) * d
    w, dd = rr.uniform(8, 16), rr.uniform(8, 16)
    if any(abs(x - px) < (w + pw) / 2 + 2.5 and abs(z - pz) < (dd + pd) / 2 + 2.5 for px, pz, pw, pd in placed):
        continue
    h = rr.uniform(6, min(18, dome_y(x, z) - 8))
    placed.append((x, z, w, dd))
    objs.append(rbox('lv_cube', cube if rr.random() < .7 else cubeS, (x, 1.6 + h / 2, z), (w, h, dd), 0, bev=.5, seg=2))
    if rr.random() < .5:  # a slit window or two
        objs.append(rbox('lv_win', lgl, (x, 1.6 + h * .55, z + dd / 2 + .05), (w * .5, 1.2, .1), 0, bev=0))
for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4):
    x, z = LX + cos(a) * (R - 8), LZ + sin(a) * (R - 8)
    objs.append(rbox('lv_pier', cube, (x, (1.6 + YR) / 2, z), (6, YR - 1.6, 6), a, bev=.6))
objs.append(rbox('lv_lobby', lgl, (LX, 4.5, LZ + R + 4), (24, 5.8, .6), 0, bev=.1))
objs.append(rbox('lv_lobcap', rib, (LX, 7.6, LZ + R + 5), (27, .5, 4), 0, bev=.15))

PV = [('palm', 20, 30, .3, 1.1), ('bench', 30, 36, 3.1, 1), ('lamp', 26, 33, 0, 1.25)]
VIEWS = {'a': ((10, 6, -40), (-40, 18, -440)), 'b': ((140, 60, -300), (-40, 20, -440)), 'c': ((60, 22, 60), (100, 5, 0)),
         'd': ((-40, 120, -310), (-40, 20, -440))}
result = finish(sc, 'saadiyat', PV, VIEWS)
