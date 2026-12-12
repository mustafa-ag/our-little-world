# Yas Acres (abudhabi_yas), style B ("Cartoon"): modern golf-side villas, Baba's villa, the few other buildings.
# Builds scene "style_abudhabi_yas". The GLB holds:
#   nbbaked              : the generic buildings that are left in the city json (laid out in GAME coordinates)
#   nbyvilla, nbyvilla_far: the modern villa shape, drawn by the game hook at every villa the game placed (instanced)
#   nbbaba               : Baba's villa (placed at YSC.villa by the hook), with his plaque, olive tree, garden table
#   nbpalm, nblamp       : palm and street lamp shapes (instanced at the game's palms and lamps)
# Local frame of the villa shapes = the old BABA set: front +z, house 14 x 12 centred, garden wall at z ~ +11.9.
import os, json, math, random
from math import sin, cos, pi, atan2, hypot
KITD = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
exec(compile(open(os.path.join(KITD, 'style_nb_lib.py')).read(), 'style_nb_lib.py', 'exec'), globals())
sc = nb_scene('style_abudhabi_yas')
exec(compile(open(os.path.join(KITD, 'style_nb_build.py')).read(), 'style_nb_build.py', 'exec'), globals())
D = json.load(open(os.path.join(KITD, 'nb_dump', 'abudhabi_yas.json')))
C = D['city']
random.seed(9)
YW = mat('ywall', (255, 255, 255), .7, coat=.15)  # tinted per villa in the game
YT = mat('ytimber', (206, 136, 80), .5, coat=.3)
YTD = mat('ytimberD', (168, 104, 60), .5, coat=.3)
YG = mat('ygrey', (70, 78, 92), .4, coat=.3)
LAWN = mat('lawn', (110, 200, 80), .85)
POOLM = mat('pool', (50, 200, 235), .04, coat=1.0, spec=.9)
OLIVE = mat('olive', (130, 160, 90), .6, sheen=.2)
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
NODES = {}


def node(name, prefix):
    objs = finish(sc.collection, prefix)
    e = bpy.data.objects.new(name, None)
    sc.collection.objects.link(e)
    for o in objs:
        o.parent = e
    NODES[name] = (e, objs)
    return e


def glass_panel(x0, x1, y0, y1, z, nz, warm=True, mull=4, far=False):
    """a big glazed wall: warm-lit glass with dark mullions, facing nz (+1 / -1 along z)"""
    face(GLASSW if warm else GLASS, [(x0, y0, z + .04 * nz), (x1, y0, z + .04 * nz), (x1, y1, z + .04 * nz), (x0, y1, z + .04 * nz)], (0, 0, nz))
    if far:
        return
    for k in range(mull + 1):
        x = x0 + (x1 - x0) * k / mull
        box(YG, x, (y0 + y1) / 2, z + .07 * nz, .09, y1 - y0, .08)
    box(YG, (x0 + x1) / 2, y0 + .04, z + .07 * nz, x1 - x0, .08, .1)
    box(YG, (x0 + x1) / 2, y1 - .04, z + .07 * nz, x1 - x0, .08, .1)


def yvilla(far=False, baba=False):
    W, Dd = 14.0, 12.0
    # ground floor and the upper box (set back), both with soft corners and chunky roof slabs
    g = fillet(ccw(rect(-W / 2, -Dd / 2, W / 2, Dd / 2)), .35, 0 if far else 1)
    prism(STONE, offset(g, .08), 0, .2, top=False)
    walls(YW, g, .2, 3.8)
    slab(YW, offset(g, .15), 3.7, 4.05, .08)
    u = fillet(ccw(rect(-6.7, -5.6, 4.3, 4.4)), .35, 0 if far else 1)
    walls(YW, u, 4.05, 7.3)
    slab(YW, offset(u, .35), 7.2, 7.6, .1)
    cap(ROOFG, offset(u, .2), 7.61, True)
    # front (+z): living-room glazing left, timber door, glass corner right
    glass_panel(-6.6, -.2, .3, 3.3, Dd / 2, 1, True, 4, far)
    face(YT, [(1.85, .2, Dd / 2 + .04), (3.35, .2, Dd / 2 + .04), (3.35, 3.2, Dd / 2 + .04), (1.85, 3.2, Dd / 2 + .04)], (0, 0, 1))
    if not far:
        for k in range(6):
            box(YTD, 1.95 + k * .28, 1.7, Dd / 2 + .07, .06, 2.9, .05)
        box(STEEL, 2.05, 1.5, Dd / 2 + .12, .05, 1.1, .05)
        box(STONE, 2.6, .1, Dd / 2 + .6, 2.4, .2, 1.2)
    glass_panel(4.0, 6.8, .3, 2.8, Dd / 2, 1, False, 2, far)
    # entrance canopy (cantilevered slab with an LED strip)
    rbox(YW, 3.0, 3.35, Dd / 2 + 1.4, 4.6, .25, 2.8, 0, .08, 0 if far else 1)
    if not far:
        box(LAMP, 3.0, 3.2, Dd / 2 + 2.78, 4.3, .05, .05)
    # upper floor front: glass left, timber slat screen right, glass balustrade along the ground-floor roof
    glass_panel(-6.5, -1.8, 4.4, 6.9, 4.4, 1, True, 3, far)
    face(YT, [(-1.4, 4.2, 4.42), (4.1, 4.2, 4.42), (4.1, 7.1, 4.42), (-1.4, 7.1, 4.42)], (0, 0, 1))
    if not far:
        for k in range(14):
            box(YTD, -1.25 + k * .39, 5.65, 4.5, .1, 2.9, .12)
        rbox(RAIL, 0, 4.55, Dd / 2 - .1, W - .4, 1.0, .05, 0, .02, 1)
        box(YG, 0, 5.05, Dd / 2 - .1, W - .3, .07, .08)
    # sides and back
    for sx in (-1, 1):
        x = sx * W / 2
        face(GLASS, [(x + .04 * sx, 1.0, -2.5), (x + .04 * sx, 1.0, 1.5), (x + .04 * sx, 2.8, 1.5), (x + .04 * sx, 2.8, -2.5)], (sx, 0, 0))
        if not far:
            box(SILL, x + .1 * sx, .95, -.5, .25, .1, 4.3)
    face(GLASS, [(4.34, 4.8, -3.0), (4.34, 4.8, 1.0), (4.34, 6.6, 1.0), (4.34, 6.6, -3.0)], (1, 0, 0))
    glass_panel(-6.0, 3.0, .3, 3.1, -Dd / 2, -1, True, 6, far)
    glass_panel(-5.6, -2.4, 4.5, 6.7, -5.6, -1, True, 2, far)
    face(YT, [(-1.8, 4.2, -5.62), (3.9, 4.2, -5.62), (3.9, 7.1, -5.62), (-1.8, 7.1, -5.62)], (0, 0, -1))
    # carport roof cantilevered off the right side (no posts: nothing to bump into)
    rbox(YW, 9.6, 3.05, 1.5, 5.4, .3, 6.8, 0, .1, 0 if far else 1)
    if not far:
        # rooftop: pergola corner and AC units
        for x in (-6.0, -3.2):
            for z in (-4.8, -1.8):
                box(YG, x, 8.6, z, .14, 2.0, .14)
        for k in range(7):
            box(YT, -6.3 + k * .5, 9.65, -3.3, .1, .14, 3.6)
        rbox(AC, 2.5, 8.05, -3.5, 1.2, .9, .8, 0, .06, 1)
        rbox(AC, 2.5, 8.05, -2.2, 1.2, .9, .8, 0, .06, 1)
    # front garden: lawn, path, wall with timber gate, planting along the wall
    face(LAWN, [(-6.8, .03, 6.2), (6.8, .03, 6.2), (6.8, .03, 11.6), (-6.8, .03, 11.6)], (0, 1, 0))
    face(STONE, [(1.9, .05, 6.2), (3.3, .05, 6.2), (3.3, .05, 11.8), (1.9, .05, 11.8)], (0, 1, 0))
    GZ = 11.9
    rbox(YW, -5.1, .65, GZ, 9.4, 1.3, .3, 0, .06, 0 if far else 1)
    rbox(YW, 5.6, .65, GZ, 3.0, 1.3, .3, 0, .06, 0 if far else 1)
    rbox(YW, -7.0, .65, 8.95, .3, 1.3, 5.9, 0, .06, 0 if far else 1)
    for x in (1.65, 3.55):
        rbox(YG, x, .8, GZ, .4, 1.6, .4, 0, .04, 0 if far else 1)
    if not far:
        for k in range(8):
            box(YT, 1.95 + k * .2, .7, GZ, .1, 1.2, .06)
        for k in range(9):
            bush(-9.0 + k * 1.0 if k < 5 else 4.6 + (k - 5) * .7, GZ - .55, .38, 70 + k, flowers=[FLOWR, FLOWW, FLOWY][k % 3])
        # bollard lights in the lawn
        for x in (-6.0, -3.0):
            box(YG, x, .25, GZ - .3, .12, .5, .12)
            box(LAMP, x, .52, GZ - .3, .14, .06, .14)
        # back: terrace, pool, sun loungers
        face(STONE, [(-7, .04, -6.1), (7, .04, -6.1), (7, .04, -12.5), (-7, .04, -12.5)], (0, 1, 0))
        face(POOLM, [(.3, .07, -8.1), (5.3, .07, -8.1), (5.3, .07, -11.1), (.3, .07, -11.1)], (0, 1, 0))
        prism(TRIM, ccw(rect(.1, -11.3, 5.5, -7.9)), 0, .1, top=False)
        for x in (-5.5, -3.8):
            rbox(TRIM, x, .3, -9.5, .7, .12, 1.8, 0, .03, 1)
            rbox(ACCENTS[1], x, .45, -9.0, .62, .1, 1.0, 0, .03, 1)
            rbox(ACCENTS[1], x, .65, -10.1, .62, .1, .6, 0, .03, 1, pitch=.8)
        tree(-5.2, 9.2, .85, 5) if not baba else None
    if baba:
        # Baba's: brass plaque by the gate, an olive tree, a garden table with chairs, and his carport posts
        box(SIGN, -.5, 1.0, GZ + .17, .9, .3, .05)
        text_mesh(YG, 'Baba', .18, (-.5, .98, GZ + .2), 0, .015)
        tube(TRUNK, [(-4.5, 0, 9.0), (-4.4, 1.0, 9.1), (-4.6, 1.9, 8.9)], [.18, .14, .1], 7)
        for k in range(7):
            a = k * .9
            blob(OLIVE, -4.5 + cos(a) * .7, 2.4 + .35 * (k % 3), 9.0 + sin(a) * .7, .75, (1, .75, 1), 1, 90 + k)
        lathe(TRIM, [(0, 0), (.3, 0), (.06, .1), (.05, .72), (.5, .74), (.5, .78), (0, .78)], (5.3, 0, 8.8), 14)
        for k in range(4):
            a = k * pi / 2 + .5
            cx, cz = 5.3 + cos(a) * .8, 8.8 + sin(a) * .8
            rbox(YT, cx, .45, cz, .45, .06, .45, -a, .02, 1)
            rbox(YT, cx + cos(a) * .2, .75, cz + sin(a) * .2, .45, .5, .06, -a + pi / 2, .02, 1)
            for q in (-1, 1):
                tube(YG, [(cx + cos(a + q) * .2, 0, cz + sin(a + q) * .2), (cx + cos(a + q) * .2, .44, cz + sin(a + q) * .2)], .025, 5, False)
        for z in (-1.6, 4.6):  # carport posts (game solids at x 12.35..12.65)
            lathe(YG, [(0, 0), (.15, 0), (.13, 2.95), (0, 2.95)], (12.5, 0, z), 8)


# ---------------- 1. the generic buildings left in the city json (baked, game coords) ----------------
nbk = 0
for bi, b in enumerate(C['buildings']):
    r = b['p'][0]
    if len(r) < 3:
        continue
    A = abs(area2(r)) / 2
    seed = bi * 5 + 1
    if A < 450 and len(r) <= 6:
        villa(r, scheme=[4, 0, 5, 3][bi % 4], front=0, detail=1, seed=seed, roof='flat')
    else:
        block(r, max(b['h'], 7.5), scheme=[4, 0, 5][bi % 3], front=None, detail=1, seed=seed, podium=3.6, balconies=False)
    nbk += 1
node('nbbaked', 'yb')
# ---------------- 2. shapes ----------------
yvilla(); node('nbyvilla', 'yv')
yvilla(True); node('nbyvilla_far', 'yvf')
yvilla(False, True); node('nbbaba', 'ybaba')
palm(0, 0, 1.0, seed=7); node('nbpalm', 'palm')
street_lamp(0, 0, 1.0, 0); node('nblamp', 'lamp')
TRIS = {k: tris_of(v[1]) for k, v in NODES.items()}

if globals().get('EXPORT'):
    for o in sc.collection.all_objects:
        o.select_set(False)
    for e, objs in NODES.values():
        e.select_set(True)
        for o in objs:
            o.select_set(True)
    import logging
    logging.disable(logging.INFO)
    try:
        bpy.ops.export_scene.gltf(filepath=EXPORT, **EXPORT_KW)
    finally:
        logging.disable(logging.NOTSET)
    result = {'export': EXPORT, 'bytes': os.path.getsize(EXPORT), 'tris': TRIS, 'baked': nbk}
else:
    V = D['crafted']['YSC']['villa']
    NODES['nbbaba'][0].location = G(V['x'], 0, V['z'])
    NODES['nbbaba'][0].rotation_euler = (0, 0, V['rot'])
    for i, v in enumerate(D['crafted']['YSC']['villas']):  # preview: linked copies of the villa at the game's villas
        for o in NODES['nbyvilla'][1]:
            c = bpy.data.objects.new('pv_v%d_%s' % (i, o.name), o.data)
            sc.collection.objects.link(c)
            c.location = G(v['x'], 0, v['z'])
            c.rotation_euler = (0, 0, v['rot'])
            c.scale = (.92, .92, .92)
    ground(C)
    for o in finish(sc.collection, 'pv'):
        o['preview'] = 1
    nb_light(sc, (50, 0, 150), night=bool(globals().get('NIGHT')))
    out = []
    bx, bz = tw(V, 4, 26)
    Vw = {'a': ((bx, 5, bz), (V['x'], 3, V['z']), 26)}
    for k in globals().get('SHOTS', 'a'):
        if k in Vw:
            loc, tgt, lens = Vw[k]
            out.append(nb_shot(sc, 'yas_fn_%s%s.png' % (k, '_n' if globals().get('NIGHT') else ''), loc, tgt, lens))
    result = {'tris': TRIS, 'shots': out}
