# West End · Soho (london_westend, crafted 'we') in the Cartoon look ("style B"): every OSM building as a chunky London
# building (stock and red brick, cream and pastel stucco, Portland stone) on its exact footprint, with painted shopfronts,
# fascia signs and striped awnings on the street sides, theatre fronts with bulb-lit marquees and tall blade signs on the
# West End theatres, bunting strung across Soho's narrow streets, and the mock-Tudor hut in Soho Square.
# Phone boxes are not placed here: the game puts its own at runtime, so the model carries one K_phone kit that
# europe_v20.js copies onto each of them.
# Data: kit/europe_westend.json from tools/3d/kit/europe_data.py. Run via kit/europe_run.py (PLACE='westend').
import os, math, json, random, re
SCN = 'style_westend'
_kit = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
exec(compile(open(os.path.join(_kit, 'style_europe_lib.py')).read(), 'style_europe_lib.py', 'exec'))
D = json.load(open(os.path.join(KIT, 'europe_westend.json')))
random.seed(9)
UK_OPT = {'shops': True, 'lintels': False, 'wsp': 4.1, 'cornice': 1, 'dsp': 8.0, 'styles': ['stock', 'stock', 'redb', 'stuccoY', 'stucco', 'stuccoB', 'stock', 'redb', 'portland', 'stuccoP']}
exec(compile(open(os.path.join(_kit, 'style_europe_uk.py')).read(), 'style_europe_uk.py', 'exec'))
# Soho's painted stucco
M['stuccoY'] = mat('stuccoY', (240, 214, 150), .6, coat=.1)
M['stuccoB'] = mat('stuccoB', (196, 214, 222), .6, coat=.1)
M['stuccoP'] = mat('stuccoP', (236, 194, 182), .6, coat=.1)
STY.update({'stuccoY': ('stuccoY', 'stuccoD', 'trim'), 'stuccoB': ('stuccoB', 'stuccoD', 'trim'), 'stuccoP': ('stuccoP', 'stuccoD', 'trim')})
M['lampG'] = mat('lampG', (255, 238, 190), .3, emit=1.5)
M['gold'] = mat('gold', (246, 196, 72), .25, spec=.9, metal=.35, coat=.4)
M['timber'] = mat('timber', (58, 42, 36), .6)
M['plaster'] = mat('plaster', (248, 242, 228), .7)
M['tile'] = mat('tile', (168, 74, 52), .6, coat=.2)
for c, rgb in (('flagR', (226, 40, 52)), ('flagB', (30, 80, 190)), ('flagW', (250, 250, 250)), ('flagY', (250, 200, 40)), ('flagG', (40, 170, 90))):
    M[c] = mat(c, rgb, .6, sheen=.3)
M['theaR'] = mat('theaR', (180, 24, 40), .35, coat=.5)
M['theaK'] = mat('theaK', (30, 30, 36), .35, coat=.5)
M['red'] = mat('red', (222, 34, 40), .3, coat=.6)
M['white'] = mat('white', (250, 250, 248), .4, coat=.2)
M['grass'] = mat('grass', (110, 196, 84), .8)
M['pave'] = mat('pave', (214, 208, 196), .9)
M['asph'] = mat('asph', (70, 74, 84), .9)

# ---------------- bunting across the narrow streets ----------------
BCOL = ['flagR', 'flagB', 'flagW', 'flagY', 'flagG']


def bunting_proto(width):
    """a sagging cord across a street of this width (local x), with triangle flags; one proto per flag colour"""
    sag = .9
    yv = lambda x: -sag * (1 - (2 * x / width) ** 2)
    pts = [(-width / 2 + width * i / 16, yv(-width / 2 + width * i / 16), 0) for i in range(17)]
    make_proto('bline%d' % width, M['timber'], [tube(pts, .025, 4, False)])
    nfl = int(width / .55)
    per = {c: [] for c in BCOL}
    for i in range(1, nfl):
        x = -width / 2 + width * i / nfl
        y = yv(x)
        c = BCOL[i % len(BCOL)]
        per[c].append(([(x - .2, y, 0), (x + .2, y, 0), (x, y - .45, 0)], [(0, 1, 2)]))
    for c in BCOL:
        make_proto('bflag%d_%s' % (width, c), M[c], per[c])


BW = (8, 10, 12, 14)
for w in BW:
    bunting_proto(w)


def bunting():
    n = 0
    for rl in D['roadLines']:
        if rl['w'] > 9:
            continue
        p = rl['p']
        acc = 6.0
        for i in range(len(p) - 1):
            a, b = p[i], p[i + 1]
            L = hypot(b[0] - a[0], b[1] - a[1])
            if L < 1:
                continue
            ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            nx, nz = uz, -ux
            t = acc
            while t < L:
                x, z = a[0] + ux * t, a[1] + uz * t
                # buildings close on both sides: find the house fronts
                sides = []
                for sd in (-1, 1):
                    hit = None
                    for d in (rl['w'] / 2 + 1.5, rl['w'] / 2 + 3, rl['w'] / 2 + 4.5):
                        if hidden_side(x + nx * sd * d, z + nz * sd * d):
                            hit = d
                            break
                    sides.append(hit)
                if sides[0] and sides[1]:
                    span = sides[0] + sides[1] - 1.0
                    w = min(BW, key=lambda q: abs(q - span))
                    yaw = -atan2(nz, nx)          # local x across the street = (nx, nz)
                    off = (sides[1] - sides[0]) / 2
                    cx, cz = x + nx * off, z + nz * off
                    inst('bline%d' % w, (cx, 6.2, cz), yaw)
                    for c in BCOL:
                        inst('bflag%d_%s' % (w, c), (cx, 6.2, cz), yaw)
                    n += 1
                t += 15.0
            acc = t - L
    return n


# ---------------- theatre fronts ----------------
def theatre(b, r, eds, vis, shops):
    best, e = 0, None
    for k, ed in enumerate(eds):
        if (shops and shops[k] or vis[k]) and ed[2] > best:
            best, e = ed[2], ed
    if not e:
        return
    a, bb, L, ux, uz, nx, nz, yaw = e
    t = L / 2
    x, z = a[0] + ux * t, a[1] + uz * t
    A = Acc('thea')
    W = lambda V: xf(V, (x, 0, z), yaw)
    wd = min(L - 1, 12)
    V, F = rbox(wd, 1.1, 2.8, .12, 2)                            # the marquee canopy
    A.add(M['theaK'], W(xf(V, (0, 4.3, 1.4))), F)
    V, F = rbox(wd + .2, .5, .3, .06, 1)                          # its sign band
    A.add(M['theaR'], W(xf(V, (0, 4.45, 2.85))), F)
    for k in range(int(wd / .45)):                                # bulbs round the canopy edge
        bx_ = -wd / 2 + .25 + k * .45
        for yy in (4.25, 5.25):
            V, F = lathe([(0, -.1), (.1, 0), (0, .1)], 6)
            A.add(M['lampG'], W(xf(V, (bx_, yy, 2.83))), F)
    for xx in range(int(wd / .9)):                                # white letter blocks on the band
        V, F = rbox(.38, .3, .05, .02, 1)
        A.add(M['white'], W(xf(V, (-wd / 2 + .7 + xx * .9, 4.55, 3.02))), F)
    for sx in (-1, 1):                                            # poster cases
        V, F = rbox(1.4, 2.0, .18, .05, 1)
        A.add(M['gold'], W(xf(V, (sx * (wd / 2 - 1.2), 1.0, .09))), F)
        V, F = rbox(1.15, 1.75, .05, 0, 1)
        A.add(M['flagY' if sx > 0 else 'flagB'], W(xf(V, (sx * (wd / 2 - 1.2), 1.12, .19))), F)
    # the tall blade sign on the corner with the theatre's colour and bulbs
    h = min(b['h'] - 1, 16)
    bxp = -wd / 2 - .2
    V, F = rbox(.5, h - 6, 2.2, .1, 2)
    A.add(M['theaR'], W(xf(V, (bxp, 6.2, 1.3))), F)
    for k in range(int((h - 7) / .7)):
        for sd in (-1, 1):
            V, F = rbox(.06, .5, 1.4, .02, 1)
            A.add(M['white'], W(xf(V, (bxp + sd * .27, 6.8 + k * .7, 1.3))), F)
    for k in range(int((h - 6) / .5)):
        V, F = lathe([(0, -.09), (.09, 0), (0, .09)], 6)
        A.add(M['lampG'], W(xf(V, (bxp, 6.4 + k * .5, 2.45))), F)
    A.done()


# ---------------- the Soho Square hut: mock-Tudor, half-timbered, under a steep tiled roof ----------------
def soho_hut(c, ang):
    yaw = -ang + pi / 2
    A = Acc('hut')
    W = lambda V: xf(V, (c[0], 0, c[1]), yaw)
    S = 4.6
    V, F = rbox(S + .4, .4, S + .4, .08, 2)
    A.add(M['portlandD'], W(xf(V, (0, -.1, 0))), F)
    V, F = rbox(S, 3.2, S, .05, 1)
    A.add(M['plaster'], W(xf(V, (0, .3, 0))), F)
    for k in range(4):
        a = k * pi / 2
        R = lambda V: xf(V, (0, 0, 0), a)
        for u in (-S / 2 + .1, -S / 6, S / 6, S / 2 - .1):
            V, F = rbox(.18, 3.2, .1, .02, 1)
            A.add(M['timber'], W(R(xf(V, (u, .3, S / 2 + .02)))), F)
        for yy in (.3, 1.75, 3.4):
            V, F = rbox(S, .18, .1, .02, 1)
            A.add(M['timber'], W(R(xf(V, (0, yy, S / 2 + .02)))), F)
        for sx in (-1, 1):                                 # diagonal braces
            V, F = tube([(sx * (S / 2 - .1), 1.8, S / 2 + .04), (sx * S / 6, 3.3, S / 2 + .04)], .06, 4, True)
            A.add(M['timber'], W(R(V)), F)
        if k == 0:
            V, F = rbox(1.0, 2.0, .12, .04, 1)
            A.add(M['theaR'], W(R(xf(V, (0, .3, S / 2 + .04)))), F)
        else:
            V, F = rbox(1.0, .8, .06, 0, 1)
            A.add(M['glass'], W(R(xf(V, (0, 2.1, S / 2 + .03)))), F)
            for xx in (-.25, 0, .25):
                V, F = rbox(.04, .8, .08, 0, 1)
                A.add(M['timber'], W(R(xf(V, (xx, 2.1, S / 2 + .05)))), F)
    # steep pyramid roof with flared eaves, a little cupola and a weathervane
    V, F = lathe([(S * .78, 0), (S * .7, .25), (S * .38, 2.6), (.5, 4.0), (0, 4.2)], 4, pi / 4)
    A.add(M['tile'], W(xf(V, (0, 3.5, 0))), F)
    V, F = lathe([(.55, 0), (.55, .9), (.75, 1.0), (.1, 2.0), (0, 2.1)], 8, pi / 8)
    A.add(M['plaster'], W(xf(V, (0, 7.3, 0))), F)
    V, F = tube([(0, 9.2, 0), (0, 10.4, 0)], .04, 4, True)
    A.add(M['timber'], W(V), F)
    V, F = extrude2d([(-.45, 0), (.35, 0), (.45, .15), (.35, .3), (-.45, .3), (-.3, .15)], .04)
    A.add(M['gold'], W(xf(V, (0, 10.1, 0))), F)
    A.done()


# ---------------- build ----------------
nb = 0
THEA = re.compile('theatre', re.I)
for bi, b in enumerate(D['buildings']):
    out = uk_building(b, bi)
    nb += 1
    if out and THEA.search(b.get('n', '')):
        theatre(b, *out)
WALL.done(soft=('trim', 'portlandD', 'stuccoD', 'stockD', 'redbD'))
ROOF.done(soft=('trim',))
if D.get('hut'):
    soho_hut(D['hut']['c'], D['hut']['ang'])
nbunt = bunting()
# one phone box kit at the origin: the game copies it onto its own phone boxes
for o in phone_box(0, 0, 0):
    o.name = 'K_' + o.name
    o['apart'] = o.name
    o.hide_render = True
ninst = flush_instances()

if not globals().get('EXPORT'):
    PG = Acc('pv')
    for poly in D['land']:
        r = poly[0]
        PG.add(M['pave'], [(x, 0, z) for x, z in r], [tuple(range(len(r)))[::-1]])
    for poly in D['grass']:
        r = poly[0]
        PG.add(M['grass'], [(x, .04, z) for x, z in r], [tuple(range(len(r)))[::-1]])
    for rl in D['roadLines']:
        p = rl['p']
        for i in range(len(p) - 1):
            a, b = p[i], p[i + 1]
            L = hypot(b[0] - a[0], b[1] - a[1])
            if L < .1:
                continue
            nx, nz = -(b[1] - a[1]) / L * rl['w'] / 2, (b[0] - a[0]) / L * rl['w'] / 2
            PG.add(M['asph'], [(a[0] + nx, .03, a[1] + nz), (b[0] + nx, .03, b[1] + nz), (b[0] - nx, .03, b[1] - nz), (a[0] - nx, .03, a[1] - nz)], [(0, 1, 2, 3)])
    for o in PG.done():
        o['preview'] = 1

sun = setup_world(sun_rot=(40, 0, -150), sun_e=5.0, sky=(80, 160, 255), sky_s=.7, exposure=.3)
if globals().get('EXPORT'):
    result = export_glb(EXPORT)
    result.update({'buildings': nb, 'bunting': nbunt})
else:
    from mathutils import Vector
    sun.rotation_euler = G(-1, -1.3, -.6).to_track_quat('-Z', 'Y').to_euler()
    sp = D.get('spawn_game', D['spawn'])
    V_ = {'a': ((sp[0] - 6, 3.0, sp[1] - 14), (sp[0] + 4, 3, sp[1] + 20), 24),
          'b': ((sp[0] + 160, 120, sp[1] + 160), (sp[0], 0, sp[1]), 26),
          'c': ((150, 2.5, -100), (100, 5, -60), 24)}
    done = []
    for k in globals().get('SHOTS', 'a'):
        loc, tgt, lens = V_[k]
        done.append(shoot('westend_fn_%s.png' % k, loc, tgt, lens))
    result = {'renders': done, 'buildings': nb, 'bunting': nbunt, 'instances': ninst}
