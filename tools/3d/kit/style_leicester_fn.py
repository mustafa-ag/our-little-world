# Oadby, Leicester (leicester, crafted 'oadby') in the Cartoon look ("style B"): 1930s red-brick semis with two-storey
# bay windows, pebble-dash render, hipped tile roofs, chimney stacks, porches and coloured front doors behind low brick
# garden walls with privet; detached houses and a terrace row; St Peter's spire; and the OSM buildings (shops, flats,
# the church) as chunky red-brick English buildings on their exact footprints.
# The houses along the streets are placed by the game at runtime (placeOadby), so the model carries them as kits at the
# origin (K_semi_*, K_det_*, K_terr_*, K_spire_*) and europe_v20.js copies them onto the game's own houses, with the
# game's own brick / render / door colours. Data: kit/europe_leicester.json (tools/3d/kit/europe_data.py).
import os, math, json, random, re
SCN = 'style_leicester'
_kit = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
exec(compile(open(os.path.join(_kit, 'style_europe_lib.py')).read(), 'style_europe_lib.py', 'exec'))
D = json.load(open(os.path.join(KIT, 'europe_leicester.json')))
random.seed(6)
UK_OPT = {'shops': True, 'lintels': False, 'styles': ['redb', 'redb', 'redb', 'stock', 'stucco', 'redb']}
exec(compile(open(os.path.join(_kit, 'style_europe_uk.py')).read(), 'style_europe_uk.py', 'exec'))
M.update(dict(
    brickT=mat('brickT', (255, 255, 255), .85), renderT=mat('renderT', (255, 255, 255), .9), doorT=mat('doorT', (255, 255, 255), .3, coat=.6),
    tileR=mat('tileR', (150, 70, 52), .6, coat=.2), privet=mat('privet', (60, 140, 64), .6, sheen=.3), sandL=mat('sandL', (226, 210, 180), .7),
    spireS=mat('spireS', (196, 178, 150), .75), gold=mat('gold', (246, 196, 72), .25, spec=.9, metal=.35, coat=.4),
    pave=mat('pave', (200, 192, 180), .9),
))


def K(name, A):
    out = []
    for o in A.done():
        o.name = 'K_%s_%s' % (name, o.data.materials[0].name[len(PFX):])
        o['apart'] = o.name
        o.hide_render = True
        out.append(o)
    return out


def bx(A, m, x, y, z, sx, sy, sz, bev=0.0, yaw=0.0, pitch=0.0, roll=0.0):
    V, F = rbox(sx, sy, sz, bev, 1)
    A.add(m, xf(V, (x, y, z), yaw, pitch, roll), F)


def sash(A, x, y, z, w=1.3, h=1.4, m_glass='glass'):
    bx(A, M['trim'], x, y, z + .02, w, h, .1)
    bx(A, M[m_glass], x, y + .1, z + .08, w - .2, h - .2, .04)
    bx(A, M['trim'], x, y + h * .55, z + .1, w - .2, .06, .05)
    bx(A, M['trim'], x, y + .1, z + .1, .05, h - .2, .05)
    bx(A, M['trim'], x, y - .1, z + .1, w + .2, .1, .22)


def hip(A, m, x0, x1, z0, z1, y, H, over=.45):
    """a hipped roof over a rectangle (ridge along the longer side)"""
    x0, x1, z0, z1 = x0 - over, x1 + over, z0 - over, z1 + over
    W, Dd = x1 - x0, z1 - z0
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    if W >= Dd:
        r = (W - Dd) / 2
        R1, R2 = (cx - r, y + H, cz), (cx + r, y + H, cz)
        V = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), R1, R2]
        F = [(0, 4, 5, 1), (2, 5, 4, 3), (1, 5, 2), (3, 4, 0)]
    else:
        r = (Dd - W) / 2
        R1, R2 = (cx, y + H, cz - r), (cx, y + H, cz + r)
        V = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), R1, R2]
        F = [(1, 4, 5, 2), (3, 5, 4, 0), (0, 4, 1), (2, 5, 3)]
    A.add(m, V, F)
    bx(A, M['trim'], cx, y - .3, cz, W - .1, .3, Dd - .1)        # white fascia


def semi_half(A, s, hw, hd, ox=0.0):
    """one house of a pair (s = -1 left, +1 right of the party wall at x = ox), front +z"""
    x0, x1 = (ox - hw, ox) if s < 0 else (ox, ox + hw)
    xm = (x0 + x1) / 2
    bx(A, M['brickT'], xm, -.2, 0, x1 - x0, 3.1, 2 * hd)
    bx(A, M['renderT'], xm, 2.9, 0, x1 - x0, 2.7, 2 * hd)          # pebble-dash upper storey
    bx(A, M['sandL'], xm, 2.85, 0, x1 - x0 + .1, .14, 2 * hd + .1)
    # the two-storey bay (outer half), with its own little hipped roof
    bxw = (x1 - x0) * .48
    bxc = (x0 + x1) / 2 + s * ((x1 - x0) * .18)
    bx(A, M['brickT'], bxc, -.2, hd + .45, bxw, 3.1, .9)
    bx(A, M['renderT'], bxc, 2.9, hd + .45, bxw, 2.5, .9)
    for yy in (.8, 3.4):
        sash(A, bxc, yy, hd + .9, bxw - .5, 1.6, 'glassLit' if (yy < 2) == (s < 0) else 'glass')
        for sx in (-1, 1):
            V, F = rbox(.1, 1.6, .6, 0, 1)
            A.add(M['trim'], xf(V, (bxc + sx * (bxw / 2 - .05), yy, hd + .55)), F)
    hip(A, M['tileR'], bxc - bxw / 2, bxc + bxw / 2, hd, hd + .9, 5.4, .7, .15)
    # the front door (inner side, by the party wall) under a little tiled porch hood
    dx = ox + s * .9
    bx(A, M['doorT'], dx, 0, hd + .02, 1.0, 2.15, .1)
    bx(A, M['glassLit'], dx, 1.55, hd + .08, .5, .4, .04)
    V, F = lathe([(0, 0), (.06, .02), (.06, .06), (0, .08)], 6)
    A.add(M['gold'], xf(V, (dx + .35 * -s, 1.05, hd + .1), pitch=pi / 2), F)
    hip(A, M['tileR'], dx - .8, dx + .8, hd, hd + .8, 2.5, .45, .05)
    for sx in (-1, 1):
        bx(A, M['trim'], dx + sx * .75, 0, hd + .65, .12, 2.5, .12)
    bx(A, M['sandL'], dx, -.2, hd + .7, 1.6, .2, 1.2)                # step
    sash(A, dx, 3.5, hd + .02, .9, 1.2)                               # landing window over the door
    # front garden: a low brick wall with copings, gate piers and a privet hedge
    gz = hd + 5.0
    bx(A, M['brickT'], xm + s * .6, 0, gz, (x1 - x0) - 1.2, .7, .3)
    bx(A, M['sandL'], xm + s * .6, .7, gz, (x1 - x0) - 1.1, .1, .4)
    for px in (ox + s * .1, ox + s * 1.6):
        bx(A, M['brickT'], px, 0, gz, .4, .95, .4)
        bx(A, M['sandL'], px, .95, gz, .5, .1, .5)
    for k in range(int((x1 - x0) / .9)):
        V, F = blob_vf(.48, 8, 5, .15, k)
        A.add(M['privet'], xf(V, (min(x0, x1) + .6 + k * .9 + (1.4 if s > 0 else 0) * 0, .95, gz - .45), s=(1, .85, .8)), F)


def semi_kit(name='semi', hw=6.9, hd=4.6):
    A = Acc(name)
    for s in (-1, 1):
        semi_half(A, s, hw, hd)
    hip(A, M['tileR'], -hw, hw, -hd, hd, 5.4, 3.6)
    bx(A, M['brickT'], 0, 7.0, 0, 1.2, 2.4, 2.4)                      # the shared chimney stack
    bx(A, M['sandL'], 0, 9.4, 0, 1.4, .15, 2.6)
    for z in (-.6, 0, .6):
        V, F = lathe([(.16, 0), (.13, .5), (.16, .55), (0, .5)], 6)
        A.add(M['tileR'], xf(V, (0, 9.55, z)), F)
    return K(name, A)


def det_kit(hw=7.4, hd=4.6):
    A = Acc('det')
    semi_half(A, -1, hw * .55, hd, 0)
    semi_half(A, 1, hw * .45, hd, 0)
    hip(A, M['tileR'], -hw * .55, hw * .45, -hd, hd, 5.4, 3.4)
    bx(A, M['brickT'], 2.5, 7.0, -1.5, 1.2, 2.2, 1.0)
    return K('det', A)


def terr_kit(hw=10.6, hd=4.4):
    A = Acc('terr')
    for i, ox in enumerate((-5.2, 5.2)):
        for s in (-1, 1):
            semi_half(A, s, 2.6, hd, ox)
    hip(A, M['tileR'], -hw, hw, -hd, hd, 5.4, 3.0)
    for x in (-5.2, 0, 5.2):
        bx(A, M['brickT'], x, 6.8, 0, .9, 2.0, 1.8)
    return K('terr', A)


def spire_kit():
    """St Peter's: a square stone tower with clock and louvres under a broach spire (7 m square, 40 m)"""
    A = Acc('spire')
    bx(A, M['spireS'], 0, -.3, 0, 7.4, 1.0, 7.4)
    bx(A, M['spireS'], 0, 0, 0, 6.4, 18.0, 6.4)
    for y in (6.0, 12.0, 17.6):
        bx(A, M['sandL'], 0, y, 0, 6.8, .4, 6.8)
    for k in range(4):
        a = k * pi / 2
        L_ = [(-.6, 0), (.6, 0)] + [(.6 * cos(t), 2.4 + .6 * sin(t)) for t in [i / 6 * pi for i in range(7)]]
        V, F = extrude2d(L_, .2)
        A.add(M['black'], xf(xf(V, (0, 13.6, 3.22)), yaw=a), F)
        V, F = lathe([(0, 0), (1.0, 0), (1.0, .15), (0, .15)], 20)
        A.add(M['trim'], xf(xf(V, (0, 9.6, 3.2), pitch=pi / 2), yaw=a), F)
        V, F = lathe([(1.08, -.05), (1.16, 0), (1.08, .05)], 20)
        A.add(M['gold'], xf(xf(V, (0, 9.6, 3.32), pitch=pi / 2), yaw=a), F)
        for t, L, w in ((0, .7, .1), (2.2, .5, .14)):
            V, F = rbox(w, L, .05, 0, 1)
            A.add(M['black'], xf(xf(V, (0, 9.6, 3.45), roll=-t), yaw=a), F)
    V, F = lathe([(4.4, 0), (3.2, 1.0), (1.6, 8.0), (.4, 20.0), (0, 21.0)], 8, pi / 8)
    A.add(M['slate'], xf(V, (0, 18.0, 0)), F)
    V, F = lathe([(0, 0), (.3, .2), (0, .9)], 8)
    A.add(M['gold'], xf(V, (0, 38.9, 0)), F)
    V, F = rbox(.12, 1.6, .12, 0, 1)
    A.add(M['gold'], xf(V, (0, 39.6, 0)), F)
    return K('spire', A)


# ---------------- build ----------------
nb = 0
for bi, b in enumerate(D['buildings']):
    uk_building(b, bi)
    nb += 1
WALL.done(soft=('trim', 'redbD', 'stockD', 'stuccoD', 'portlandD'))
ROOF.done(soft=('trim',))
kits = semi_kit() + det_kit() + terr_kit() + spire_kit()
ninst = flush_instances()

sun = setup_world(sun_rot=(40, 0, -150), sun_e=5.0, sky=(80, 160, 255), sky_s=.7, exposure=.3)
if globals().get('EXPORT'):
    result = export_glb(EXPORT)
    result.update({'buildings': nb})
else:
    PG = Acc('pv')
    PG.add(M['pave'], [(-400, -.02, -400), (400, -.02, -400), (400, -.02, 400), (-400, -.02, 400)], [(0, 1, 2, 3)][::-1])
    for o in PG.done():
        o['preview'] = 1
    sun.rotation_euler = G(-1, -1.3, -.6).to_track_quat('-Z', 'Y').to_euler()
    for b_, c_ in ((M['brickT'], (176, 86, 62)), (M['renderT'], (243, 230, 200)), (M['doorT'], (122, 31, 36))):
        b_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin(c_)
    off = {'semi': 0, 'det': 18, 'terr': 36, 'spire': 60}
    for o in kits:
        o.hide_render = False
        o.location = G(off[o.name.split('_')[1]], 0, 0)
    V_ = {'a': ((16, 6, 24), (16, 4, 0), 24), 'b': ((60, 12, 40), (60, 20, 0), 26)}
    done = []
    for k in globals().get('SHOTS', 'a'):
        loc, tgt, lens = V_[k]
        done.append(shoot('leicester_fn_%s.png' % k, loc, tgt, lens))
    result = {'renders': done, 'buildings': nb, 'instances': ninst}
