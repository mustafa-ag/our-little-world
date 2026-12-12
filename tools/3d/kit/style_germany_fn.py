# Frankfurt · Römerberg (germany, crafted 'fra') in the Cartoon look ("style B"): half-timbered Ostzeile houses with
# jettied upper floors, dark oak framing with braces, flower boxes and steep slate roofs; the Römer's stepped gables;
# Christmas-market stalls; the Justitia fountain; a big decorated fir tree; the red-sandstone Kaiserdom tower; and every
# other OSM building as a chunky German town house (pastel plaster, red sandstone, tiled roofs) on its exact footprint.
# The market houses, stalls and tree positions are worked out by the game at runtime (placeFra), so the model carries
# them as kits at the origin (K_fw_*, K_sg_*, K_stall_*) and europe_v20.js copies them onto the game's own instances,
# tinted with the game's own house colours. Data: kit/europe_germany.json (tools/3d/kit/europe_data.py).
import os, math, json, random, re
SCN = 'style_germany'
_kit = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
exec(compile(open(os.path.join(_kit, 'style_europe_lib.py')).read(), 'style_europe_lib.py', 'exec'))
D = json.load(open(os.path.join(KIT, 'europe_germany.json')))
random.seed(4)
UK_OPT = {'shops': True, 'lintels': False, 'wsp': 3.8, 'cornice': 2,
          'styles': ['putzY', 'putzR', 'putzB', 'putzG', 'putzW', 'sand', 'putzY', 'putzR'],
          'shopc': ['shopR', 'shopN', 'shopG', 'shopK', 'shopT']}
exec(compile(open(os.path.join(_kit, 'style_europe_uk.py')).read(), 'style_europe_uk.py', 'exec'))
for k, rgb in (('putzY', (240, 212, 150)), ('putzR', (232, 168, 148)), ('putzB', (190, 210, 218)), ('putzG', (204, 216, 172)),
               ('putzW', (246, 238, 222)), ('sand', (186, 92, 76)), ('sandD', (150, 70, 58)), ('sandL', (222, 170, 146))):
    M[k] = mat(k, rgb, .7)
STY.update({'putzY': ('putzY', 'sandD', 'trim'), 'putzR': ('putzR', 'sandD', 'trim'), 'putzB': ('putzB', 'sandD', 'trim'),
            'putzG': ('putzG', 'sandD', 'trim'), 'putzW': ('putzW', 'sandD', 'trim'), 'sand': ('sand', 'sandD', 'sandL')})
# Frankfurt's roofs: red clay tile on the town houses (the slate material and its dormers turn red)
_b = M['slate'].node_tree.nodes.get('Principled BSDF')
_b.inputs['Base Color'].default_value = lin((176, 78, 58))
M['slate'].diffuse_color = lin((176, 78, 58))
M.update(dict(
    oak=mat('oak', (74, 50, 38), .55, coat=.2), plasterT=mat('plasterT', (255, 255, 255), .7), slateD=mat('slateD', (70, 80, 98), .5, coat=.3),
    geran=mat('geran', (226, 40, 52), .5, coat=.2), leafB=mat('leafB', (54, 140, 60), .5), boxW=mat('boxW', (120, 80, 50), .6),
    fir=mat('fir', (36, 120, 70), .6, sheen=.3), firL=mat('firL', (60, 150, 84), .6, sheen=.3), bark=mat('bark', (110, 74, 50), .7),
    bulb=mat('bulb', (255, 210, 120), .3, emit=2.0), red=mat('red', (222, 34, 40), .3, coat=.6), gold=mat('gold', (246, 196, 72), .25, spec=.9, metal=.35, coat=.4),
    wood=mat('wood', (176, 118, 70), .55, coat=.2), woodD=mat('woodD', (120, 80, 50), .6), snow=mat('snow', (250, 252, 255), .5, sheen=.2),
    water=mat('water', (60, 160, 210), .05, coat=1.0, spec=1.0), pave=mat('pave', (200, 192, 180), .9), asph=mat('asph', (70, 74, 84), .9),
))


def K(name, Acc_):
    """finish a kit: one object per material named K_<name>_<mat>, kept apart, not rendered at the origin"""
    out = []
    for o in Acc_.done():
        o.name = 'K_%s_%s' % (name, o.data.materials[0].name[len(PFX):])
        o['apart'] = o.name
        out.append(o)
    return out


def bx(A, m, x, y, z, sx, sy, sz, bev=0.0, yaw=0.0, pitch=0.0, roll=0.0):
    V, F = rbox(sx, sy, sz, bev, 1 if bev else 1)
    A.add(m, xf(V, (x, y, z), yaw, pitch, roll), F)


# ---------------- the half-timbered house kit (front +z, footprint x ±4.1, z -5.2..5.6, height 16) ----------------
def timber_face(A, x0, x1, y0, y1, z, out=1, wins=(), brace=True):
    """oak framing on a plaster face in the plane z (facing +z if out>0): sill and head rails, posts, braces, windows"""
    d = .12 * out
    bx(A, M['oak'], (x0 + x1) / 2, y0, z + d / 2, x1 - x0, .22, abs(d))
    bx(A, M['oak'], (x0 + x1) / 2, y1 - .22, z + d / 2, x1 - x0, .22, abs(d))
    n = max(2, int((x1 - x0) / 1.05))
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for i, x in enumerate(xs):
        bx(A, M['oak'], min(max(x, x0 + .1), x1 - .1), y0, z + d / 2, .2, y1 - y0, abs(d))
    for i in range(n):
        xa, xb = xs[i], xs[i + 1]
        xm = (xa + xb) / 2
        if any(abs(xm - w) < .6 for w in wins):
            continue
        if brace:
            # a "Mann" brace: two diagonals rising to the post
            for s_ in (1, -1) if i % 2 else (1,):
                p0 = (xa + .1, y0 + .2, z + d / 2) if s_ > 0 else (xb - .1, y0 + .2, z + d / 2)
                p1 = (xb - .1, y1 - .3, z + d / 2) if s_ > 0 else (xa + .1, y1 - .3, z + d / 2)
                L = hypot(p1[0] - p0[0], p1[1] - p0[1])
                bx(A, M['oak'], (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - .09, p0[2], L, .18, abs(d), roll=atan2(p1[1] - p0[1], p1[0] - p0[0]))
    for w in wins:     # small-paned windows with a flower box
        yb = y0 + .85
        bx(A, M['trim'], w, yb, z + d * 1.2, 1.15, 1.45, .1)
        bx(A, M['glassLit' if int(w * 10 + y0) % 2 else 'glass'], w, yb + .1, z + d * 1.7, .95, 1.25, .04)
        bx(A, M['trim'], w, yb + .1, z + d * 2.0, .06, 1.25, .05)
        bx(A, M['trim'], w, yb + .7, z + d * 2.0, .95, .06, .05)
        bx(A, M['boxW'], w, yb - .25, z + d * 3, 1.25, .25, .32)
        for k in range(5):
            V, F = blob_vf(.12, 6, 4, .2, k)
            A.add(M['geran' if k % 2 else 'leafB'], xf(V, (w - .45 + k * .22, yb + .05, z + d * 3.2)), F)


def fachwerk_kit():
    A = Acc('fw')
    # ground floor: red sandstone arcade with an arched door
    bx(A, M['sand'], 0, -.4, .2, 8.2, 3.8, 10.8)
    bx(A, M['sandD'], 0, -.4, .2, 8.4, .6, 11.0)
    L_ = [(-.7, 0), (.7, 0)] + [(.7 * cos(t), 1.6 + .7 * sin(t)) for t in [i / 8 * pi for i in range(9)]]
    V, F = extrude2d(L_, .2)
    A.add(M['woodD'], xf(V, (-1.8, .0, 5.62)), F)
    V, F = frame2d([(x * 1.3, y * 1.1) for x, y in L_], L_, .2)
    A.add(M['sandL'], xf(V, (-1.8, 0, 5.6)), F)
    for wx in (1.2, 2.9):
        bx(A, M['sandL'], wx, .9, 5.62, 1.3, 1.6, .16)
        bx(A, M['glassLit'], wx, 1.0, 5.72, 1.05, 1.4, .05)
    # two jettied plaster floors (tinted per house by the game's palette) with oak framing
    for f, (y0, y1, ox, oz) in enumerate(((3.4, 6.4, 4.45, 5.95), (6.4, 9.4, 4.8, 6.3))):
        bx(A, M['plasterT'], 0, y0, (oz - 5.2) / 2, ox * 2, y1 - y0, oz + 5.2)
        bx(A, M['oak'], 0, y0 - .2, (oz - 5.2) / 2, ox * 2 + .1, .25, oz + 5.3)        # the jetty beam
        timber_face(A, -ox, ox, y0, y1, oz, 1, wins=(-2.6, 0, 2.6))
        for sx in (-1, 1):
            # side faces: built facing +z in a plane, then turned to face +-x (yaw +-90 degrees) onto the side wall
            A2 = Acc('_s')
            timber_face(A2, -oz if sx > 0 else -5.2, 5.2 if sx > 0 else oz, y0, y1, 0, 1, wins=(-2.0, 1.8) if f else (0.0,))
            for m, V, F in A2.parts.values():
                A.add(m, [(sx * (ox + vz), vy, -vx if sx > 0 else vx) for vx, vy, vz in V], F)
            A2.parts = {}
    # the front gable: plaster triangle with framing, and the steep slate roof
    ge = 6.3
    V = [(-4.8, 9.4, ge), (4.8, 9.4, ge), (0, 15.6, ge)]
    A.add(M['plasterT'], V, [(0, 1, 2)])
    V = [(-4.8, 9.4, -5.2), (4.8, 9.4, -5.2), (0, 15.6, -5.2)]
    A.add(M['plasterT'], V, [(0, 2, 1)])
    for t in (0, .33, .66):
        x = 4.8 * (1 - t)
        bx(A, M['oak'], 0, 9.4 + 6.2 * t, ge + .06, 2 * x, .2, .12)
    for x in (-2.4, 0, 2.4):
        top = 9.4 + 6.2 * (1 - abs(x) / 4.8)
        bx(A, M['oak'], x, 9.4, ge + .06, .2, top - 9.4 - .1, .12)
    bx(A, M['trim'], 0, 11.0, ge + .12, 1.1, 1.3, .1)
    bx(A, M['glassLit'], 0, 11.1, ge + .18, .9, 1.1, .05)
    for sx in (-1, 1):                                          # roof slopes with a thick eave
        V = [(sx * 5.3, 9.1, -5.6), (sx * 5.3, 9.1, 6.8), (0, 16.0, 6.8), (0, 16.0, -5.6),
             (sx * 5.3, 8.8, -5.6), (sx * 5.3, 8.8, 6.8), (0, 15.7, 6.8), (0, 15.7, -5.6)]
        F = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 7, 4, 0)]
        A.add(M['slateD'], V, F)
    V, F = tube([(0, 16.05, -5.7), (0, 16.05, 6.9)], .16, 6, True)
    A.add(M['oak'], V, F)
    for z in (-2.5, 2.0):                                     # dormers
        for sx in (-1, 1):
            bx(A, M['slateD'], sx * 2.8, 11.2, z, 1.6, 1.8, 1.4, yaw=0)
            bx(A, M['trim'], sx * 3.6, 11.5, z, .1, 1.0, .9)
            bx(A, M['glassLit'], sx * 3.66, 11.6, z, .05, .8, .7)
    bx(A, M['sandD'], 1.5, 14.0, -1.0, .9, 3.0, .7)               # chimney
    return K('fw', A)


def stepgable_kit():
    A = Acc('sg')
    bx(A, M['sandD'], 0, -.4, .2, 8.4, .8, 11.0)
    bx(A, M['plasterT'], 0, -.2, .2, 8.2, 10.6, 10.8)              # the tinted body
    for y in (3.6, 7.0, 10.2):
        bx(A, M['sandL'], 0, y, .2, 8.5, .3, 11.1)
    for f, yb in enumerate((1.2, 4.4, 7.6)):
        for wx in (-2.6, 0, 2.6):
            L_ = [(-.55, 0), (.55, 0)] + [(.55 * cos(t), 1.75 + .55 * sin(t)) for t in [i / 6 * pi for i in range(7)]]
            V, F = frame2d([(x * 1.3, y * 1.08) for x, y in L_], L_, .16)
            A.add(M['sandL'], xf(V, (wx, yb, 5.6)), F)
            V, F = extrude2d(L_, .05)
            A.add(M['glassLit' if (f + int(wx)) % 3 == 0 else 'glass'], xf(V, (wx, yb, 5.63)), F)
    # stepped gables front and back: 5 steps each side, a little finial on every step
    for zf, sgn in ((5.6, 1), (-5.2, -1)):
        steps = 5
        for i in range(steps):
            w = 8.2 * (1 - i / steps)
            y0 = 10.4 + i * 1.15
            bx(A, M['plasterT'], 0, y0, zf - sgn * .35, w, 1.15, .7)
            bx(A, M['sandL'], 0, y0 + 1.15, zf - sgn * .35, w + .2, .14, .8)
            for sx in (-1, 1):
                V, F = lathe([(.14, 0), (.1, .25), (0, .5)], 6)
                A.add(M['sandL'], xf(V, (sx * (w / 2 - .1), y0 + 1.28, zf - sgn * .35)), F)
        V, F = lathe([(0, 0), (.25, .1), (.2, .5), (0, .9)], 8)
        A.add(M['gold'], xf(V, (0, 10.4 + steps * 1.15 + .2, zf - sgn * .35)), F)
    V = [(-4.2, 10.3, -4.6), (4.2, 10.3, -4.6), (4.2, 10.3, 5.0), (-4.2, 10.3, 5.0), (0, 16.0, -4.6), (0, 16.0, 5.0)]
    A.add(M['slateD'], V, [(0, 4, 5, 3)[::-1], (1, 2, 5, 4)[::-1]])
    # a small balcony with a red-and-white flag pole on the middle house front
    bx(A, M['sandL'], 0, 4.0, 6.0, 4.6, .25, 1.0)
    for k in range(9):
        bx(A, M['oak'], -2.2 + k * .55, 4.25, 6.45, .06, .8, .06)
    bx(A, M['oak'], 0, 5.0, 6.45, 4.6, .08, .08)
    # the shop door
    L_ = [(-.8, 0), (.8, 0)] + [(.8 * cos(t), 2.0 + .8 * sin(t)) for t in [i / 8 * pi for i in range(9)]]
    V, F = extrude2d(L_, .2)
    A.add(M['woodD'], xf(V, (0, 0, 5.62)), F)
    return K('sg', A)


def stall_kit():
    """a Christmas-market hut: wooden walls, an open counter with lit goods, a snowy pitched roof with a garland"""
    A = Acc('st')
    bx(A, M['wood'], 0, 0, -.6, 3.4, 2.4, 1.9)
    for sx in (-1, 1):
        bx(A, M['wood'], sx * 1.62, 0, .55, .16, 2.4, 1.3)
    bx(A, M['woodD'], 0, 0, 1.15, 3.4, 1.0, .2)                     # counter front
    bx(A, M['woodD'], 0, 1.0, 1.15, 3.6, .1, .5)                    # counter top
    for k in range(6):                                              # goods: gingerbread hearts, mugs
        if k % 2:
            V, F = extrude2d([(.16 * 16 * sin(t) ** 3 / 17, .16 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 17) for t in [i / 16 * 2 * pi for i in range(16)]], .05)
            A.add(M['woodD'], xf(V, (-1.3 + k * .52, 1.9, 1.24)), F)
        else:
            V, F = lathe([(0, 0), (.08, 0), (.09, .16), (0, .16)], 8)
            A.add(M['red'], xf(V, (-1.3 + k * .52, 1.1, 1.05)), F)
    bx(A, M['bulb'], 0, 1.9, .3, 3.0, .12, .12)
    for sx in (-1, 1):
        V = [(0, 3.5, -1.8), (0, 3.5, 1.9), (sx * 2.1, 2.3, 1.9), (sx * 2.1, 2.3, -1.8)]
        A.add(M['woodD'], V, [(0, 1, 2, 3)])
        V = [(0, 3.56, -1.8), (0, 3.56, 1.9), (sx * 2.1, 2.36, 1.9), (sx * 2.1, 2.36, -1.8)]
        A.add(M['snow'], [(x * .96, y, z * .97) for x, y, z in V], [(0, 1, 2, 3)])
    V = [(-1.7, 2.4, 1.9), (1.7, 2.4, 1.9), (0, 3.5, 1.9)]
    A.add(M['wood'], V, [(0, 1, 2)])
    pts = [(-2.0 + 4 * i / 16, 2.35 - .25 * sin(pi * i / 16), 1.95) for i in range(17)]
    V, F = tube(pts, .1, 5, True)
    A.add(M['fir'], V, F)
    for i in range(1, 16, 3):
        V, F = lathe([(0, -.08), (.08, 0), (0, .08)], 6)
        A.add(M['bulb'], xf(V, pts[i]), F)
    return K('stall', A)


# ---------------- the Kaiserdom tower ----------------
def dom_tower(c, ang):
    rot = -ang
    A = Acc('dom')
    W = lambda V: xf(V, (c[0], 0, c[1]), rot)
    S = 15.0
    V, F = rbox(S + 2, 3, S + 2, .3, 2)
    A.add(M['sandD'], W(xf(V, (0, -.5, 0))), F)
    V, F = rbox(S, 42, S, .3, 2)
    A.add(M['sand'], W(V), F)
    for y in (12, 24, 36, 41.5):
        V, F = rbox(S + .8, .6, S + .8, .2, 1)
        A.add(M['sandL'], W(xf(V, (0, y, 0))), F)
    for k in range(4):
        a = k * pi / 2
        for y, hh in ((14, 7), (26, 8)):
            for u in (-3.6, 0, 3.6):
                L_ = [(-.8, 0), (.8, 0)] + [(.8 * cos(t), hh - .8 + .8 * sin(t)) for t in [i / 6 * pi for i in range(7)]]
                V, F = extrude2d(L_, .2)
                A.add(M['glass'], W(xf(xf(V, (u, y, S / 2 + .02)), yaw=a)), F)
                V, F = frame2d([(x * 1.3, yy * 1.06) for x, yy in L_], L_, .25)
                A.add(M['sandL'], W(xf(xf(V, (u, y, S / 2)), yaw=a)), F)
    # the octagon with its open lancets and gables, then the cupola-spire with a lantern
    V, F = lathe([(7.4, 0), (7.4, 22), (7.8, 22.4), (7.8, 23)], 8, pi / 8)
    A.add(M['sand'], W(xf(V, (0, 42, 0))), F)
    for k in range(8):
        a = k / 8 * 2 * pi
        rr = 7.4 * cos(pi / 8) + .02
        L_ = [(-1.0, 0), (1.0, 0)] + [(1.0 * cos(t), 9.0 + 1.0 * sin(t)) for t in [i / 6 * pi for i in range(7)]]
        V, F = extrude2d(L_, .2)
        A.add(M['glass'], W(xf(xf(V, (0, 48, rr)), yaw=a)), F)
        V, F = extrude2d([(-2.6, 0), (2.6, 0), (0, 4.0)], .5)
        A.add(M['sandL'], W(xf(xf(V, (0, 65, rr - .1)), yaw=a)), F)
        b_ = a + pi / 8
        V, F = lathe([(.5, 0), (.4, 2.5), (0, 4.5)], 6)
        A.add(M['sandL'], W(xf(V, (7.6 * sin(b_), 65, 7.6 * cos(b_)))), F)
    prof = [(6.6, 0), (6.4, 2.0), (5.4, 6.0), (3.6, 10.0), (2.6, 12.0), (2.8, 12.6), (2.2, 13.0), (2.2, 16.0), (1.4, 16.4), (.8, 20.0), (.35, 26.0), (0, 27.0)]
    V, F = lathe(prof, 16)
    A.add(M['slateD'], W(xf(V, (0, 65, 0))), F)
    V, F = lathe([(0, 0), (.45, .2), (.4, .7), (0, 1.3)], 10)
    A.add(M['gold'], W(xf(V, (0, 92, 0))), F)
    V, F = rbox(.25, 2.4, .25, .05, 1)
    A.add(M['gold'], W(xf(V, (0, 93, 0))), F)
    V, F = rbox(1.2, .25, .25, .05, 1)
    A.add(M['gold'], W(xf(V, (0, 94.6, 0))), F)
    A.done()


# ---------------- the Justitia fountain and the Christmas tree ----------------
def justitia(x, z):
    A = Acc('just')
    V, F = lathe([(3.6, 0), (3.6, .9), (3.3, 1.0), (3.2, .3), (0, .3)], 8, pi / 8)
    A.add(M['sandL'], xf(V, (x, 0, z)), F)
    V = [(x, .75, z)] + [(x + 3.25 * cos(k / 16 * 2 * pi), .75, z + 3.25 * sin(k / 16 * 2 * pi)) for k in range(16)]
    A.add(M['water'], V, [(0, k + 1, (k + 1) % 16 + 1) for k in range(16)])
    V, F = lathe([(.9, 0), (.8, .6), (.45, 1.0), (.4, 3.2), (.7, 3.5), (.7, 3.8), (0, 3.8)], 12)
    A.add(M['sand'], xf(V, (x, .3, z)), F)
    # Justitia: a robed figure with a crown, the scales held out, a sword at her side (gilded)
    y0 = 4.1
    V, F = lathe([(.0, 0), (.55, 0), (.5, .4), (.36, 1.3), (.28, 1.9), (.3, 2.1), (.0, 2.2)], 12)
    A.add(M['gold'], xf(V, (x, y0, z)), F)
    ball('j_head', x, y0 + 2.45, z, .26, M['gold'], seg=10)
    V, F = lathe([(.22, 0), (.25, .12), (.18, .22), (0, .2)], 8)
    A.add(M['gold'], xf(V, (x, y0 + 2.66, z)), F)
    V, F = tube([(x, y0 + 1.95, z), (x + .55, y0 + 2.2, z + .1), (x + .9, y0 + 2.5, z + .1)], .07, 6, True)
    A.add(M['gold'], V, F)
    V, F = tube([(x + .5, y0 + 2.5, z + .1), (x + 1.3, y0 + 2.5, z + .1)], .03, 4, True)
    A.add(M['gold'], V, F)
    for px in (x + .5, x + 1.3):
        V, F = tube([(px, y0 + 2.5, z + .1), (px, y0 + 2.05, z + .1)], .015, 4, False)
        A.add(M['gold'], V, F)
        V, F = lathe([(0, 0), (.2, .02), (.22, .08), (0, .06)], 10)
        A.add(M['gold'], xf(V, (px, y0 + 1.98, z + .1)), F)
    V, F = tube([(x - .4, y0 + 1.8, z), (x - .55, y0 + .5, z + .05)], .05, 4, True)
    A.add(M['gold'], V, F)
    for k in range(4):                                           # water spouts
        a = k / 4 * 2 * pi
        V, F = tube([(x + .45 * cos(a), 2.8, z + .45 * sin(a)), (x + 1.4 * cos(a), 2.4, z + 1.4 * sin(a)), (x + 2.0 * cos(a), 1.0, z + 2.0 * sin(a))], [.08, .07, .05], 5, False)
        A.add(M['water'], V, F)
    A.done()


def xtree(x, z):
    A = Acc('xtree')
    V, F = lathe([(.6, 0), (.5, 2.5), (0, 2.6)], 8)
    A.add(M['bark'], xf(V, (x, 0, z)), F)
    for k, (y, r, h) in enumerate(((1.8, 4.2, 5.0), (5.0, 3.4, 4.5), (8.2, 2.6, 4.0), (11.0, 1.9, 3.6), (13.6, 1.2, 3.2))):
        V, F = lathe([(0, 0), (r, 0), (r * .92, .35), (r * .3, h * .7), (0, h)], 14)
        # frilly hem: pull every other rim vertex down
        V = [(vx, vy - (.25 if (i // 14 == 1 and i % 2) else 0), vz) for i, (vx, vy, vz) in enumerate(V)]
        A.add(M['fir'] if k % 2 else M['firL'], xf(V, (x, y, z)), F)
        n = int(r * 3)
        for i in range(n):
            a = i / n * 2 * pi + k
            ball('bauble', x + cos(a) * r * .85, y + .3, z + sin(a) * r * .85, .22, M['red'] if i % 2 else M['gold'], seg=8)
            V, F = lathe([(0, -.1), (.1, 0), (0, .1)], 6)
            A.add(M['bulb'], xf(V, (x + cos(a + .3) * r * .6, y + 1.2, z + sin(a + .3) * r * .6)), F)
    star = []
    for k in range(10):
        a = pi / 2 + k * pi / 5
        rr = 1.0 if k % 2 == 0 else .42
        star.append((cos(a) * rr, sin(a) * rr))
    V, F = extrude2d(star, .25)
    A.add(M['gold'], xf(V, (x, 17.6, z)), F)
    A.done()


# ---------------- build ----------------
nb = 0
for bi, b in enumerate(D['buildings']):
    uk_building(b, bi)
    nb += 1
WALL.done(soft=('trim', 'sandD', 'sandL', 'stuccoD', 'portlandD'))
ROOF.done(soft=('trim',))
kits = fachwerk_kit() + stepgable_kit() + stall_kit()
for o in kits:
    o.hide_render = True
if D.get('dom'):
    dom_tower(D['dom']['c'], D['dom']['ang'])
sq = D['sq']
jx, jz = sq[0] - 4, sq[1] + 12
for w in D['water']:
    c = [sum(p[0] for p in w[0]) / len(w[0]), sum(p[1] for p in w[0]) / len(w[0])]
    if hypot(c[0] - sq[0], c[1] - sq[1]) < 30:
        jx, jz = c
        break
justitia(jx, jz)
xtree(sq[0] + 8, sq[1] - 16)
ninst = flush_instances()

sun = setup_world(sun_rot=(40, 0, -150), sun_e=5.0, sky=(80, 160, 255), sky_s=.7, exposure=.3)
if globals().get('EXPORT'):
    result = export_glb(EXPORT)
    result.update({'buildings': nb, 'fountain': [jx, jz]})
else:
    PG = Acc('pv')
    PG.add(M['pave'], [(-400, -.02, -400), (400, -.02, -400), (400, -.02, 400), (-400, -.02, 400)], [(0, 1, 2, 3)][::-1])
    for o in PG.done():
        o['preview'] = 1
    sun.rotation_euler = G(-1, -1.3, -.6).to_track_quat('-Z', 'Y').to_euler()
    # show the kits lined up beside the square for the preview
    for i, o in enumerate(kits):
        o.hide_render = False
        n = o.name.split('_')[1]
        o.location = G(sq[0] - 40 + {'fw': 0, 'sg': 12, 'stall': 24}[n], 0, sq[1] - 30)
    V_ = {'a': ((sq[0] - 25, 6, sq[1] - 5), (sq[0] - 16, 6, sq[1] - 30), 24),
          'b': ((sq[0] + 30, 30, sq[1] + 40), (sq[0] - 5, 5, sq[1]), 24),
          'c': ((D['dom']['c'][0] - 60, 20, D['dom']['c'][1] + 60), (D['dom']['c'][0], 45, D['dom']['c'][1]), 24)}
    done = []
    for k in globals().get('SHOTS', 'a'):
        loc, tgt, lens = V_[k]
        done.append(shoot('germany_fn_%s.png' % k, loc, tgt, lens))
    result = {'renders': done, 'buildings': nb, 'instances': ninst}
