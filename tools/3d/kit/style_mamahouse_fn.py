# Mama's house (mama_house_in), style B ("Cartoon" in the game): a cozy home with soft shading, chunky toy-like
# furniture with proper shapes (puffy pinched cushions, turned pots and vases, real leaves, a kettle and a dallah, folded
# curtains), plain colours (the glTF exporter can't carry procedural textures), warm daylight with a sky-blue fill.
# Builds its own scene "style_mamahouse" (nothing else in the file is touched).
# Run as is -> preview renders in kit/preview/ (SHOTS='abcd' picks them). Run with EXPORT=<path.glb> -> joins meshes by
# material and exports.
# Coordinates: everything is written in GAME coordinates (x right, y up, z towards the front door); G() turns them into
# Blender's (x, -z, y), which the y-up glTF export turns back, so the game adds the model at the origin, unrotated.
# Furniture tops must match A2_PLATS in tools/3d/v20/house_v20.js (Tiger climbs them).
import bpy, bmesh, math, os, random
from math import sin, cos, pi
from mathutils import Vector, Matrix

random.seed(11)
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
OUT = os.path.join(KIT, 'preview')
os.makedirs(OUT, exist_ok=True)
SCN = 'style_mamahouse'
sc = bpy.data.scenes.get(SCN)
if sc:
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    sc = bpy.data.scenes.new(SCN)
bpy.context.window.scene = sc
col = sc.collection
W, D0, D1, H = 8, -5, 6, 4.4


def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)


MATS = {}


def mat(name, rgb, rough=.5, coat=0.0, sheen=0.0, emit=0.0, spec=.45):
    key = 'mh_' + name
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.get(key) or bpy.data.materials.new(key)
    m.use_nodes = True
    m.use_backface_culling = False
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    c = lin(rgb)
    b.inputs['Base Color'].default_value = c
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
    if emit:
        b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = emit
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = c
    m.roughness = rough
    MATS[key] = m
    return m


def G(x, y, z):
    return Vector((x, -z, y))


def link(name, me, m):
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    me.materials.append(m)
    return o


def soft(o, w=.05, seg=3):
    if w <= 0:
        return o
    md = o.modifiers.new('bevel', 'BEVEL')
    md.width = w
    md.segments = seg
    md.limit_method = 'ANGLE'
    md.harden_normals = True
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def box(name, x0, z0, x1, z1, y0, y1, m, bev=.05, seg=3):
    """axis-aligned rounded box from game-space bounds"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    sx, sy, sz = abs(x1 - x0), abs(z1 - z0), abs(y1 - y0)
    me.transform(Matrix.Diagonal((sx, sy, sz, 1)))
    o = link(name, me, m)
    o.location = G((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bev = min(bev, sx / 2.2, sy / 2.2, sz / 2.2)
    return soft(o, bev, seg)


# ---------------- shape builders (local shapes, then placed with xf) ----------------
def mk(name, verts, faces, m, smooth=True, fix=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([G(*v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    if fix:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    return link(name, me, m)


def xf(V, pos=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
    """scale, roll (about z), pitch (about x), yaw (about y), then move"""
    cy, sy, cp, sp, cr, sr = cos(yaw), sin(yaw), cos(pitch), sin(pitch), cos(roll), sin(roll)
    sx_, sy_, sz_ = (s, s, s) if not isinstance(s, tuple) else s
    out = []
    for x, y, z in V:
        x, y, z = x * sx_, y * sy_, z * sz_
        x, y = x * cr - y * sr, x * sr + y * cr
        y, z = y * cp - z * sp, y * sp + z * cp
        x, z = x * cy + z * sy, -x * sy + z * cy
        out.append((x + pos[0], y + pos[1], z + pos[2]))
    return out


def lathe(prof, seg=24):
    """profile [(radius, y)...] spun around the y axis"""
    V, F = [], []
    for r, y in prof:
        for k in range(seg):
            a = k / seg * 2 * pi
            V.append((r * cos(a), y, r * sin(a)))
    for i in range(len(prof) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F.append((a, a + seg, b + seg, b))
    return V, F


def put_lathe(name, prof, m, pos, seg=24, **kw):
    V, F = lathe(prof, seg)
    return mk(name, xf(V, pos, **kw), F, m)


def tube(path, radii, seg=10, cap=True):
    """a round tube along path (list of xyz), radius per point"""
    V, F = [], []
    n = len(path)
    P = [Vector(p) for p in path]
    up = Vector((0, 1, 0))
    for i in range(n):
        t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        ref = up if abs(t.dot(up)) < .9 else Vector((1, 0, 0))
        nx = t.cross(ref).normalized()
        ny = t.cross(nx).normalized()
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        for k in range(seg):
            a = k / seg * 2 * pi
            q = P[i] + (nx * cos(a) + ny * sin(a)) * r
            V.append(tuple(q))
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F.append((a, b, b + seg, a + seg))
    if cap:
        F.append(tuple(range(seg))[::-1])
        F.append(tuple(range((n - 1) * seg, n * seg)))
    return V, F


def put_tube(name, path, radii, m, seg=10, cap=True):
    V, F = tube(path, radii, seg, cap)
    return mk(name, V, F, m)


def arc(c, r, a0, a1, n, plane='xy'):
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        if plane == 'xy':
            pts.append((c[0] + r * cos(a), c[1] + r * sin(a), c[2]))
        else:  # zy
            pts.append((c[0], c[1] + r * sin(a), c[2] + r * cos(a)))
    return pts


def cushion(w, h, d, pinch=.45, round_=.55, n=8):
    """a puffy cushion: a subdivided cube pushed towards a ball, thinner at the edges and corners (pinched seams)"""
    V, F, idx = [], [], {}

    def vid(p):
        key = tuple(round(c, 5) for c in p)
        if key not in idx:
            x, y, z = p
            L = math.sqrt(x * x + y * y + z * z) or 1
            sx, sy, sz = x / L * 1.15, y / L * 1.15, z / L * 1.15
            x, y, z = x + (sx - x) * round_, y + (sy - y) * round_, z + (sz - z) * round_
            f = (1 - pinch * min(1, x * x)) * (1 - pinch * min(1, z * z))
            idx[key] = len(V)
            V.append((x * w / 2, y * h / 2 * f, z * d / 2))
        return idx[key]

    g = [(-1 + 2 * i / n) for i in range(n + 1)]
    for axis in range(3):
        for s in (-1, 1):
            for i in range(n):
                for j in range(n):
                    q = []
                    for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                        p = [0, 0, 0]
                        p[axis] = s
                        p[(axis + 1) % 3] = g[a]
                        p[(axis + 2) % 3] = g[b]
                        q.append(vid(tuple(p)))
                    F.append(tuple(q) if s > 0 else tuple(q[::-1]))
    return V, F


def put_cushion(name, m, pos, w, h, d, yaw=0.0, pitch=0.0, roll=0.0, **kw):
    V, F = cushion(w, h, d, **kw)
    return mk(name, xf(V, pos, yaw, pitch, roll), F, m)


def leaf(L, Wd, curl=.35, fold=.25, n=8, mw=3, heart=False):
    """a leaf lying along +z from its stalk end: pointed tip, folded along the midrib, drooping towards the tip"""
    V, F = [], []
    for i in range(n + 1):
        u = i / n
        hw = Wd / 2 * (sin(pi * u ** (.75 if heart else 1.0)) ** .8)
        if heart and u < .25:
            hw *= .7 + 1.2 * u
        for j in range(-mw, mw + 1):
            v = j / mw
            x = v * hw
            y = fold * abs(v) * hw - curl * L * u * u
            V.append((x, y, u * L))
    cols = 2 * mw + 1
    for i in range(n):
        for j in range(cols - 1):
            a = i * cols + j
            F.append((a, a + 1, a + cols + 1, a + cols))
    return V, F


def put_leaf(name, m, pos, yaw, lift, L, Wd, roll=0.0, **kw):
    V, F = leaf(L, Wd, **kw)
    return mk(name, xf(V, pos, yaw=yaw, pitch=-lift, roll=roll), F, m, fix=False)


def extrude2d(pts, depth):
    """a flat shape (polygon in local xy) with thickness along z"""
    n = len(pts)
    V = [(x, y, -depth / 2) for x, y in pts] + [(x, y, depth / 2) for x, y in pts]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        F.append((i, j, j + n, i + n))
    return V, F


def heart_pts(s, n=28):
    P = []
    for i in range(n):
        t = i / n * 2 * pi
        P.append((s * 16 * sin(t) ** 3 / 17, s * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 17))
    return P


def ball(name, x, y, z, r, m, s=(1, 1, 1), seg=16):
    prof = [(r * sin(a), -r * cos(a)) for a in [i / seg * pi for i in range(seg + 1)]]
    V, F = lathe(prof, seg)
    return mk(name, xf(V, (x, y, z), s=s), F, m)


# ---------------- palette (bright, saturated, warm) ----------------
M = dict(
    plankA=mat('plankA', (198, 140, 94), .5, coat=.3), plankB=mat('plankB', (184, 128, 86), .5, coat=.3),
    plankC=mat('plankC', (210, 154, 104), .5, coat=.3),  # the game's Cartoon grade adds saturation: keep the wood a little muted
    tileA=mat('tileA', (246, 240, 228), .3, coat=.3), tileB=mat('tileB', (52, 150, 230), .3, coat=.35),
    wall=mat('wall', (255, 226, 190), .8), wain=mat('wain', (70, 196, 200), .45, coat=.2), skirt=mat('skirt', (255, 250, 242), .4),
    white=mat('white', (252, 250, 246), .35, coat=.2),
    sofa=mat('sofa', (40, 110, 230), .7, sheen=.6), sofaD=mat('sofaD', (30, 84, 190), .7, sheen=.6),
    pillowY=mat('pillowY', (255, 190, 40), .7, sheen=.5), pillowP=mat('pillowP', (255, 100, 140), .7, sheen=.5),
    blanket=mat('blanket', (255, 244, 226), .85, sheen=.7), blanketS=mat('blanketS', (255, 120, 120), .85, sheen=.7),
    wood=mat('wood', (168, 108, 62), .5, coat=.3), woodD=mat('woodD', (120, 74, 44), .5, coat=.3),
    woodL=mat('woodL', (240, 180, 110), .45, coat=.35),
    mint=mat('mint', (84, 214, 178), .3, coat=.4), marble=mat('marble', (250, 248, 244), .2, coat=.5),
    steel=mat('steel', (196, 206, 216), .25, spec=.8), black=mat('black', (44, 44, 54), .4),
    gold=mat('gold', (240, 190, 70), .25, spec=.9),
    fridge=mat('fridge', (255, 160, 170), .3, coat=.5),
    sky=mat('sky', (150, 210, 255), .1, emit=2.2), cloud=mat('cloud', (255, 255, 255), .5, emit=1.2),
    curtain=mat('curtain', (255, 120, 110), .8, sheen=.5),
    rugA=mat('rugA', (214, 66, 80), .9, sheen=.4), rugB=mat('rugB', (255, 200, 90), .9, sheen=.4),
    rugC=mat('rugC', (40, 70, 140), .9, sheen=.4), rugD=mat('rugD', (255, 246, 230), .9, sheen=.4),
    leaf=mat('leaf', (64, 176, 84), .45, coat=.2), leafD=mat('leafD', (36, 132, 66), .45, coat=.2),
    leafY=mat('leafY', (150, 210, 70), .45, coat=.2), stem=mat('stem', (110, 150, 60), .5),
    pot=mat('pot', (232, 110, 70), .5, coat=.2), potB=mat('potB', (250, 245, 236), .4, coat=.3), soil=mat('soil', (92, 60, 40), .9),
    lamp=mat('lamp', (255, 236, 180), .4, emit=3.0), shade=mat('shade', (255, 214, 120), .5, sheen=.3),
    bookR=mat('bookR', (236, 70, 90), .5), bookB=mat('bookB', (70, 140, 236), .5), bookY=mat('bookY', (255, 200, 60), .5),
    bookG=mat('bookG', (90, 200, 120), .5), bookV=mat('bookV', (170, 110, 230), .5),
    canvas=mat('canvas', (255, 250, 236), .7), hill=mat('hill', (110, 200, 90), .6), skyP=mat('skyP', (150, 210, 255), .6),
    sunP=mat('sunP', (255, 200, 40), .5), catG=mat('catG', (150, 156, 170), .7), pink=mat('pink', (255, 150, 180), .6),
    apple=mat('apple', (230, 40, 50), .25, coat=.6), orange=mat('orange', (255, 140, 20), .45, coat=.3),
    banana=mat('banana', (255, 222, 70), .4, coat=.3), brown=mat('brown', (90, 60, 40), .6),
    bowl=mat('bowl', (60, 170, 250), .3, coat=.5), red=mat('red', (240, 60, 60), .3, coat=.5),
)
BOOKS = [M['bookR'], M['bookB'], M['bookY'], M['bookG'], M['bookV']]

# ---------------- the room ----------------
KZ = -2.4  # the kitchen floor runs from the back wall to here
pl = [M['plankA'], M['plankB'], M['plankC']]
z, i = KZ, 0
while z < D1:
    z2 = min(D1, z + .55)
    x, j = -W, 0
    while x < W:
        x2 = min(W, x + random.choice((2.6, 3.4, 4.2)) if j else x + random.choice((1.2, 2.0, 3.0)))
        box('fl_%d_%d' % (i, j), x + .01, z + .01, x2 - .01, z2 - .01, -.06, 0, pl[(i + j) % 3], .012, 1)
        x, j = x2, j + 1
    z, i = z2, i + 1
TS = .8
for a in range(int(2 * W / TS)):
    for b in range(int(round((KZ - D0) / TS))):
        x0, z0 = -W + a * TS, D0 + b * TS
        box('tile_%d_%d' % (a, b), x0 + .01, z0 + .01, x0 + TS - .01, min(KZ, z0 + TS) - .01, -.05, 0,
            M['tileA'] if (a + b) % 2 else M['tileB'], .015, 1)


def wall_x(name, x, sign):
    box(name, x, D0 - .3, x + sign * .3, D1 + .3, 0, H, M['wall'], .0)
    box(name + '_wain', x - sign * .04, D0, x, D1, .12, 1.25, M['wain'], .02, 1)
    box(name + '_rail', x - sign * .07, D0, x, D1, 1.25, 1.33, M['skirt'], .02, 1)
    box(name + '_skirt', x - sign * .06, D0, x, D1, 0, .16, M['skirt'], .02, 1)


def wall_z(name, z, sign):
    box(name, -W - .3, z, W + .3, z + sign * .3, 0, H, M['wall'], .0)
    box(name + '_wain', -W, z - sign * .04, W, z, .12, 1.25, M['wain'], .02, 1)
    box(name + '_rail', -W, z - sign * .07, W, z, 1.25, 1.33, M['skirt'], .02, 1)
    box(name + '_skirt', -W, z - sign * .06, W, z, 0, .16, M['skirt'], .02, 1)


wall_x('wall_l', -W, -1)
wall_x('wall_r', W, 1)
wall_z('wall_b', D0, -1)
# front wall with the door: its own object ('mh_front') so the game can keep it out of the camera's way
fw = []
for nm, x0, x1 in (('a', -W - .3, -.9), ('b', .9, W + .3)):
    fw.append(box('front_' + nm, x0, D1, x1, D1 + .3, 0, H, M['wall'], 0))
fw.append(box('front_top', -.9, D1, .9, D1 + .3, 2.6, H, M['wall'], 0))
fw.append(box('door', -.8, D1 - .02, .8, D1 + .1, 0, 2.55, M['woodD'], .04))
for y0, y1 in ((.3, 1.1), (1.35, 2.3)):
    for x0, x1 in ((-.65, -.08), (.08, .65)):
        fw.append(box('door_panel', x0, D1 - .06, x1, D1 - .01, y0, y1, M['wood'], .03))
fw.append(put_lathe('door_knob', [(0, 0), (.03, 0), (.03, .04), (.07, .07), (.06, .11), (0, .12)], M['gold'], (.55, 1.2, D1 - .02), 14, pitch=-pi / 2))
for o in fw:
    o['front'] = 1


# ---- windows: the big one on the right wall with clouds outside, a small one over the kitchen sink side ----
def clouds(x, zc, yc, w):
    for k, (dz, dy, r) in enumerate(((-.55, .35, .22), (-.35, .45, .28), (-.12, .37, .22), (.6, -.2, .16), (.78, -.12, .2), (.95, -.22, .15))):
        ball('cloud', x + .05, yc + dy, zc + dz * w / 2, r, M['cloud'], (.3, .8, 1.2), 12)


def curtain(x, zc, top, bottom, width, tie_y, side):
    """a hanging curtain with folds, gathered at the tie-back, flaring out at the bottom; side pushes the tie away from the glass"""
    cols, rows = 22, 14
    V, F = [], []
    for r in range(rows + 1):
        y = top - (top - bottom) * r / rows
        g = 1 - .55 * math.exp(-((y - tie_y) / .45) ** 2)
        g *= 1 + .08 * max(0, (tie_y - y) / (tie_y - bottom))
        for c in range(cols + 1):
            u = c / cols - .5
            zz = zc + u * width * g + side * (1 - g) * width * .35
            xx = x - .1 - .05 * sin(c / cols * 2 * pi * 4) * (1.1 - .5 * g)
            V.append((xx, y, zz))
    for r in range(rows):
        for c in range(cols):
            a = r * (cols + 1) + c
            F.append((a, a + 1, a + cols + 2, a + cols + 1))
    mk('curtain', V, F, M['curtain'], fix=False)
    cz = zc + side * width * .2
    put_tube('tieback', [(x - .1 + .09 * cos(t), tie_y, cz + .24 * sin(t)) for t in [i / 14 * 2 * pi for i in range(15)]], .025, M['gold'], 6, False)


def window_r(zc, yc, w, h):
    x = W - .02
    box('win_sky', x - .02, zc - w / 2, x + .02, zc + w / 2, yc - h / 2, yc + h / 2, M['sky'], 0)
    clouds(x - .06, zc, yc, w)
    f = .12
    for a, b, c, d in ((zc - w / 2 - f, zc - w / 2, yc - h / 2 - f, yc + h / 2 + f), (zc + w / 2, zc + w / 2 + f, yc - h / 2 - f, yc + h / 2 + f),
                       (zc - w / 2, zc + w / 2, yc - h / 2 - f, yc - h / 2), (zc - w / 2, zc + w / 2, yc + h / 2, yc + h / 2 + f),
                       (zc - .04, zc + .04, yc - h / 2, yc + h / 2), (zc - w / 2, zc + w / 2, yc - .04, yc + .04)):
        box('win_f', x - .14, a, x, b, c, d, M['white'], .03, 2)
    box('win_sill', x - .32, zc - w / 2 - .25, x, zc + w / 2 + .25, yc - h / 2 - .2, yc - h / 2 - .08, M['white'], .04)
    for s in (-1, 1):
        curtain(x - .2, zc + s * (w / 2 + .3), yc + h / 2 + .3, .45, .9, yc - .2, s)
    put_tube('rod', [(x - .3, yc + h / 2 + .34, zc - w / 2 - .85), (x - .3, yc + h / 2 + .34, zc + w / 2 + .85)], .035, M['gold'], 10)
    for s in (-1, 1):
        ball('rod_end', x - .3, yc + h / 2 + .34, zc + s * (w / 2 + .9), .07, M['gold'], seg=10)


window_r(3.0, 2.3, 3.0, 1.9)
zc = D0 + .02
box('kwin_sky', 6.0, zc - .02, 7.4, zc + .02, 1.7, 2.9, M['sky'], 0)
for dz, dy, r in ((-.2, .3, .14), (0, .38, .18), (.2, .3, .13)):
    ball('cloud', 6.4 + dz, 2.3 + dy, zc + .05, r, M['cloud'], (1.2, .8, .3), 12)
for a, b, c, d in ((5.88, 6.0, 1.58, 3.02), (7.4, 7.52, 1.58, 3.02), (6.0, 7.4, 1.58, 1.7), (6.0, 7.4, 2.9, 3.02), (6.66, 6.74, 1.7, 2.9)):
    box('kwin_f', a, zc, b, zc + .14, c, d, M['white'], .03, 2)
box('kwin_sill', 5.75, zc, 7.65, zc + .3, 1.5, 1.6, M['white'], .03)


def pot(name, x, y, z, r, h, m, seg=18):
    """a flower pot with a rolled rim and soil"""
    put_lathe(name, [(0, 0), (r * .72, 0), (r * .78, .04 * h / .3), (r * .95, h * .8), (r * 1.08, h * .82), (r * 1.1, h), (r * .92, h), (r * .9, h * .9), (0, h * .9)],
              m, (x, y, z), seg)
    put_lathe(name + '_soil', [(0, 0), (r * .9, 0), (r * .85, .015), (0, .03)], M['soil'], (x, y + h * .86, z), seg)


def herbs(x, y, z, s=1.0):
    pot('herb_pot', x, y, z, .11 * s, .2 * s, M['pot'], 14)
    for k in range(9):
        a = k * 2.4
        put_leaf('herb_leaf', M['leaf' if k % 2 else 'leafY'], (x + cos(a) * .02, y + .17 * s + (k % 3) * .04, z + sin(a) * .02), a,
                 .9 - (k % 3) * .25, .17 * s, .1 * s, curl=.3, n=5, mw=2)


for xx in (6.2, 7.1):
    herbs(xx, 1.6, zc + .16)

# ---------------- living room ----------------
# sofa: seat top .5 (x -6..-2, z 2.4..3.4), back top 1.05 (z 3.4..4), arms top .75 (x -6.3..-6 and -2..-1.7)
box('sofa_base', -6.25, 2.35, -1.75, 4.0, .1, .32, M['sofaD'], .08)
for k in range(2):
    x0 = -6 + k * 2
    put_cushion('sofa_seat', M['sofa'], (x0 + 1, .41, 2.95), 1.96, .26, 1.1, pinch=.25, round_=.35)
    put_cushion('sofa_back', M['sofa'], (x0 + 1, .7, 3.72), 1.96, .72, .5, pitch=-.12, pinch=.22, round_=.38)
for xa in (-6.15, -1.85):
    put_cushion('sofa_arm', M['sofa'], (xa, .45, 3.18), .34, .66, 1.68, pinch=.12, round_=.45)
for x in (-6.05, -1.95):
    for z in (2.5, 3.85):
        put_lathe('sofa_foot', [(0, 0), (.035, 0), (.05, .06), (.06, .1), (0, .1)], M['woodD'], (x, 0, z), 12)
put_cushion('pillow', M['pillowY'], (-5.3, .78, 3.3), .62, .2, .58, yaw=.25, pitch=-1.15, pinch=.55, round_=.6)
put_cushion('pillow', M['pillowP'], (-2.75, .78, 3.3), .58, .2, .58, yaw=-.3, pitch=-1.2, roll=.12, pinch=.55, round_=.6)
put_cushion('pillow', M['blanketS'], (-4.1, .7, 3.32), .5, .18, .44, yaw=.1, pitch=-1.25, pinch=.5, round_=.6)
# a knitted blanket draped over the right arm: a cloth strip following the arm's shape, with red stripes
prof = [(-2.35, .56), (-2.12, .7), (-2.0, .82), (-1.85, .86), (-1.7, .8), (-1.6, .6), (-1.57, .3)]
for part, (z0, z1, m) in enumerate(((2.6, 2.78, 'blanket'), (2.78, 2.86, 'blanketS'), (2.86, 3.2, 'blanket'), (3.2, 3.28, 'blanketS'), (3.28, 3.45, 'blanket'))):
    V, F = [], []
    nz = 3
    for i, (px, py) in enumerate(prof):
        for j in range(nz + 1):
            zz = z0 + (z1 - z0) * j / nz
            V.append((px, py + .012 * sin(zz * 9 + i), zz))
    for i in range(len(prof) - 1):
        for j in range(nz):
            a = i * (nz + 1) + j
            F.append((a, a + 1, a + nz + 2, a + nz + 1))
    mk('blanket', V, F, M[m], fix=False)

# coffee table: top .48 (x -1.2..0.2, z 1.2..2.2), turned legs
box('ct_top', -1.2, 1.2, .2, 2.2, .38, .48, M['woodL'], .05)
box('ct_shelf', -1.1, 1.3, .1, 2.1, .1, .16, M['wood'], .03)
for x in (-1.08, .08):
    for z in (1.32, 2.08):
        put_lathe('ct_leg', [(0, 0), (.04, 0), (.05, .03), (.035, .1), (.05, .2), (.035, .3), (.045, .38), (0, .38)], M['wood'], (x, 0, z), 12)
# fruit bowl: a shiny bowl with an apple (stem and leaf), an orange and a banana
put_lathe('fbowl', [(0, 0), (.08, 0), (.09, .02), (.2, .1), (.22, .13), (.2, .13), (.17, .1), (0, .04)], M['bowl'], (-.85, .48, 1.6), 24)


def apple(x, y, z, r=.075):
    prof = []
    for i in range(13):
        a = i / 12 * pi
        rr = r * sin(a) * (1 + .1 * sin(a))
        yy = -r * cos(a) * .92
        if i in (0, 12):
            yy += -.02 * r if i == 0 else -.25 * r
        prof.append((rr, yy))
    prof[-1] = (0, r * .62)
    put_lathe('apple', prof, M['apple'], (x, y, z), 16)
    put_tube('apple_stem', [(x, y + r * .6, z), (x + .01, y + r * 1.05, z + .005), (x + .025, y + r * 1.3, z)], .007, M['brown'], 5)
    put_leaf('apple_leaf', M['leaf'], (x + .01, y + r * 1.05, z), .8, .5, .07, .04, curl=.2, n=4, mw=2)


def orange(x, y, z, r=.08):
    put_lathe('orange', [(r * sin(a), -r * cos(a) * .9) for a in [i / 12 * pi for i in range(13)]], M['orange'], (x, y, z), 16)
    ball('orange_nub', x, y + r * .9, z, .012, M['stem'], seg=6)


def banana(x, y, z, yaw):
    path, rad = [], []
    for i in range(9):
        t = i / 8
        a = -.9 + 1.8 * t
        path.append((sin(a) * .2, (1 - cos(a)) * .2 * .6, 0))
        rad.append(.035 * (sin(pi * (.1 + .8 * t)) ** .6))
    V, F = tube(path, rad, 8)
    mk('banana', xf(V, (x, y, z), yaw=yaw), F, M['banana'])
    for e in (path[0], path[-1]):
        ball('banana_tip', *xf([e], (x, y, z), yaw=yaw)[0], .014, M['brown'], seg=6)


apple(-.92, .66, 1.55)
orange(-.75, .66, 1.66)
banana(-.86, .65, 1.6, .9)
# magazines and a mug
for k in range(3):
    box('mag', -.35 + k * .05, 1.75 - k * .04, .05 + k * .05, 2.05 - k * .04, .48 + k * .02, .5 + k * .02, BOOKS[k], .005, 1)
put_lathe('mug', [(0, 0), (.055, 0), (.06, .01), (.06, .11), (.052, .11), (.05, .02), (0, .02)], M['pink'], (-.2, .48, 1.42), 16)
put_tube('mug_h', arc((-.2 + .06, .54, 1.42), .035, -pi / 2, pi / 2, 8), .011, M['pink'], 6, False)

# a round rug with rings and a fringe
for k, (r, m) in enumerate(((2.3, 'rugC'), (2.05, 'rugA'), (1.7, 'rugD'), (1.45, 'rugB'), (.9, 'rugA'), (.6, 'rugD'))):
    put_lathe('rug', [(0, 0), (r, 0), (r - .02, .012 + k * .003), (0, .012 + k * .003)], M[m], (-1.6, 0, 2.3), 48)
for k in range(56):
    a = k / 56 * 2 * pi
    put_tube('fringe', [(-1.6 + cos(a) * 2.3, .006, 2.3 + sin(a) * 2.3), (-1.6 + cos(a) * 2.42, .006, 2.3 + sin(a) * 2.42)], .012, M['rugD'], 4, False)

# bookshelf: top 2.05 (x -7.4..-6.6, z -1.2..1.6), open towards the room (+x)
box('bs_back', -7.4, -1.2, -7.28, 1.6, 0, 2.05, M['wood'], .02, 1)
for zz in (-1.2, 1.48):
    box('bs_side', -7.4, zz, -6.6, zz + .12, 0, 2.05, M['wood'], .03)
box('bs_top', -7.45, -1.25, -6.55, 1.65, 1.93, 2.05, M['woodD'], .04)
box('bs_plinth', -7.4, -1.15, -6.62, 1.55, 0, .12, M['woodD'], .02)
for y in (.12, .7, 1.3):
    box('bs_shelf', -7.4, -1.1, -6.6, 1.5, y - .06, y, M['wood'], .02)
    zz = -1.04
    while zz < 1.36:
        if random.random() < .1 and zz < 1.0:  # a little stack lying flat
            for s in range(random.randint(2, 4)):
                box('book', -7.2, zz, -6.78, zz + .36, y + s * .07, y + s * .07 + .065, random.choice(BOOKS), .012, 1)
            zz += .42
            continue
        h = random.uniform(.36, .52)
        t = random.uniform(.08, .15)
        bm_ = random.choice(BOOKS)
        b = box('book', -7.26, zz, -6.72, zz + t, y, y + h, bm_, .015, 1)
        if random.random() < .5:
            box('book_band', -6.725, zz + .01, -6.715, zz + t - .01, y + h * .78, y + h * .84, M['gold'], 0)
        if random.random() < .06:
            b.rotation_euler.x = math.radians(-9)
        zz += t + .012
        if random.random() < .08:
            zz += .22
# a trailing plant on top of the bookshelf, vines hanging down the front
pot('bs_pot', -7.0, 2.05, -.75, .15, .24, M['potB'])
for v in range(4):
    a = v * 1.7
    path = [(-7.0 + cos(a) * .1, 2.26, -.75 + sin(a) * .1)]
    for i in range(1, 7):
        path.append((-6.62 + i * .015, 2.26 - i * .16 * (1 + v * .15), -.75 + (v - 1.5) * .12 + sin(i + v) * .04))
    put_tube('vine', path, .012, M['stem'], 4, False)
    for i, p in enumerate(path[1:]):
        put_leaf('vine_leaf', M['leaf' if (i + v) % 2 else 'leafY'], p, pi / 2 + (i % 2 - .5) * 1.4, -.3, .14, .1, curl=.15, n=5, mw=2, heart=True)
for k in range(6):
    a = k * 1.05
    put_leaf('bs_leaf', M['leaf'], (-7.0, 2.27, -.75), a, .6, .16, .12, curl=.25, n=5, mw=2, heart=True)

# corner cabinet (x -7.4..-6.4, z -4.6..-2.7) and dresser (x -6.4..-4.6, z -4.6..-3.6): tops at 2.75
box('cab_body', -7.4, -4.6, -6.4, -2.7, 0, 2.62, M['mint'], .06)
box('cab_top', -7.45, -4.65, -6.35, -2.65, 2.62, 2.75, M['white'], .04)
for z0, z1 in ((-4.5, -3.7), (-3.65, -2.8)):
    box('cab_door', -6.42, z0, -6.36, z1, .15, 2.45, M['white'], .03)
    box('cab_inset', -6.37, z0 + .1, -6.33, z1 - .1, .3, 2.3, M['mint'], .02)
    ball('cab_knob', -6.3, 1.3, (z0 + z1) / 2 + (.3 if z0 < -4 else -.3), .045, M['gold'], seg=10)
box('dr_body', -6.4, -4.6, -4.6, -3.6, 0, 2.62, M['mint'], .06)
box('dr_top', -6.4, -4.65, -4.55, -3.55, 2.62, 2.75, M['white'], .04)
box('dr_back', -6.3, -4.6, -4.7, -4.5, 1.3, 2.5, M['white'], 0)
box('dr_shelf', -6.3, -4.5, -4.7, -3.7, 1.86, 1.9, M['white'], .01, 1)
for k in range(4):  # plates standing on the lower shelf, rim and well
    put_lathe('plate', [(0, 0), (.1, 0), (.11, .015), (.17, .03), (.18, .04), (.17, .045), (.11, .028), (0, .025)],
              M['bowl'] if k % 2 else M['white'], (-6.0 + k * .4, 1.52, -4.4), 24, pitch=1.35)
for k, (prof, m) in enumerate((([(0, 0), (.07, 0), (.1, .08), (.11, .16), (.06, .28), (.045, .34), (.06, .38), (0, .37)], 'pot'),
                               ([(0, 0), (.06, 0), (.12, .1), (.13, .18), (.1, .24), (.05, .28), (.05, .3), (0, .3)], 'bowl'),
                               ([(0, 0), (.05, 0), (.08, .12), (.07, .3), (.04, .42), (.06, .48), (0, .47)], 'bookY'))):
    put_lathe('vase', prof, M[m], (-5.95 + k * .55, 1.9, -4.1), 20)
for k in range(3):
    y = .15 + k * .38
    box('dr_drawer', -6.3, -3.64, -4.7, -3.58, y, y + .33, M['white'], .03)
    box('dr_pull', -5.7, -3.6, -5.4, -3.54, y + .14, y + .19, M['gold'], .02, 1)

# floor lamp in the front-left corner
put_lathe('fl_base', [(0, 0), (.22, 0), (.22, .03), (.12, .06), (0, .07)], M['black'], (-7.3, 0, 5.4), 24)
put_tube('fl_pole', [(-7.3, .05, 5.4), (-7.3, 1.9, 5.4)], .02, M['gold'], 8)
put_lathe('fl_shade', [(.4, 0), (.42, .02), (.3, .45), (.28, .45), (.38, 0.02)], M['shade'], (-7.3, 1.75, 5.4), 28)
ball('fl_bulb', -7.3, 1.95, 5.4, .09, M['lamp'], seg=10)


def big_plant(x, z, s=1.0):
    """a fiddle-leaf style plant: a turned pot, arching stalks, big glossy leaves"""
    pot('pl_pot', x, 0, z, .3 * s, .55 * s, M['pot'])
    for k in range(13):
        a = k * 2.399
        layer = k % 3
        h = (.4 + layer * .35 + random.random() * .12) * s
        reach = (.32 - layer * .07) * s
        base = (x + cos(a) * .04, .5 * s, z + sin(a) * .04)
        tip = (x + cos(a) * reach, .5 * s + h, z + sin(a) * reach)
        mid = ((base[0] + tip[0]) / 2 - cos(a) * .05, base[1] + h * .7, (base[2] + tip[2]) / 2 - sin(a) * .05)
        put_tube('pl_stalk', [base, mid, tip], .018 * s, M['stem'], 5, False)
        yaw = math.atan2(cos(a), sin(a))
        put_leaf('pl_leaf', M['leaf' if k % 2 else 'leafD'], tip, yaw, .35 - layer * .2, (.42 - layer * .05) * s, (.28 - layer * .03) * s,
                 curl=.3, fold=.3, n=7, mw=3, heart=True)


def snake_plant(x, z, s=1.0):
    """tall upright pointed leaves with yellow edges (a snake plant), in a white pot"""
    pot('sp_pot', x, 0, z, .22 * s, .4 * s, M['potB'])
    for k in range(9):
        a = k * 2.399
        L = (.7 + random.random() * .5) * s
        put_leaf('sp_leaf', M['leafD'], (x + cos(a) * .07, .36 * s, z + sin(a) * .07), math.atan2(cos(a), sin(a)),
                 1.35 + random.random() * .12, L, .13 * s, curl=-.05, fold=.15, n=6, mw=2)


big_plant(7.2, 5.3, 1.1)
snake_plant(7.3, -1.4, .95)
big_plant(-7.45, 2.4, .75)

# framed pictures: a sunny hill, a heart, and Tiger's face
def frame(zz, y, w, h):
    box('frame', -W + .02, zz - w / 2 - .07, -W + .1, zz + w / 2 + .07, y - h / 2 - .07, y + h / 2 + .07, M['gold'], .025, 2)
    box('canvas', -W + .1, zz - w / 2, -W + .12, zz + w / 2, y - h / 2, y + h / 2, M['canvas'], 0)


frame(-.6, 3.05, .74, .56)
box('p1_sky', -W + .12, -.95, -W + .13, -.25, 2.83, 3.31, M['skyP'], 0)
for dz, r, m in ((-.12, .3, 'leafY'), (.16, .26, 'hill')):  # two rolling hills (half-ellipses) on the canvas
    V, F = extrude2d([(r * cos(t), .22 * sin(t)) for t in [i / 16 * pi for i in range(17)]], .02 + dz * .02 + .01)
    mk('p1_hill', xf(V, (-W + .14, 2.83, -.6 - dz), yaw=pi / 2), F, M[m])
ball('p1_sun', -W + .14, 3.17, -.35, .07, M['sunP'], (.2, 1, 1), 10)
frame(.4, 3.2, .58, .74)
V, F = extrude2d(heart_pts(.2), .03)
mk('p2_heart', xf(V, (-W + .14, 3.18, .4), yaw=pi / 2), F, M['pillowP'])
frame(1.25, 2.95, .6, .5)
ball('p3_cat', -W + .14, 2.92, 1.25, .16, M['catG'], (.25, .85, 1), 14)
for s in (-1, 1):
    V, F = extrude2d([(-.06, 0), (.06, 0), (0, .12)], .03)
    mk('p3_ear', xf(V, (-W + .14, 3.03, 1.25 + s * .09), yaw=pi / 2, roll=-s * .3), F, M['catG'])
    ball('p3_eye', -W + .175, 2.95, 1.25 + s * .055, .022, M['black'], (.4, 1.2, 1), 8)
ball('p3_nose', -W + .175, 2.9, 1.25, .015, M['pink'], (.4, 1, 1), 6)

# a wall clock above the corner, with ticks and shaped hands
CX, CY, CZ = -4.0, 3.35, D0 + .02
put_lathe('clock', [(0, 0), (.36, 0), (.38, .03), (.37, .08), (.32, .085), (.31, .06), (0, .06)], M['red'], (CX, CY, CZ), 32, pitch=pi / 2)
put_lathe('clock_face', [(0, 0), (.31, 0), (0, .001)], M['white'], (CX, CY, CZ + .062), 32, pitch=pi / 2)
for k in range(12):
    a = k / 12 * 2 * pi
    r0, r1 = (.22, .28) if k % 3 else (.19, .28)
    put_tube('tick', [(CX + sin(a) * r0, CY + cos(a) * r0, CZ + .07), (CX + sin(a) * r1, CY + cos(a) * r1, CZ + .07)], .012 if k % 3 else .02, M['black'], 4)
for a, L, wd in ((-2.1, .16, .022), (.5, .24, .015)):
    V, F = extrude2d([(-wd, -.03), (wd, -.03), (wd * .5, L), (0, L + .03), (-wd * .5, L)], .01)
    mk('clock_hand', xf(V, (CX, CY, CZ + .08), roll=-a), F, M['black'])
ball('clock_pin', CX, CY, CZ + .09, .025, M['gold'], (1, 1, .5), 8)

# Tiger's corner: a fish-shaped mat with a food bowl and a water bowl
V, F = extrude2d([(cos(t) * .55, sin(t) * .3) for t in [i / 20 * 2 * pi for i in range(20)]] , .02)
mk('tg_mat', xf(V, (6.05, .01, -1.85), pitch=pi / 2), F, M['pillowP'])
V, F = extrude2d([(.5, 0), (.75, .2), (.75, -.2)], .02)
mk('tg_mat_tail', xf(V, (6.05, .01, -1.85), pitch=pi / 2), F, M['pillowP'])
for xx, m in ((5.82, 'bowl'), (6.28, 'bookY')):
    put_lathe('tg_bowl', [(0, 0), (.13, 0), (.16, .02), (.19, .09), (.17, .1), (.13, .04), (0, .04)], M[m], (xx, .02, -1.85), 22)
for k in range(5):
    ball('kibble', 5.82 + (k % 3 - 1) * .04, .08, -1.85 + (k // 3 - .5) * .05, .025, M['brown'], seg=6)

# ---------------- kitchen ----------------
# base cabinets + counter: top .95 (x -3.8..3.4, z -4.6..-3.4)
box('k_base', -3.8, -4.6, 3.4, -3.5, .1, .88, M['white'], .04)
box('k_kick', -3.75, -4.6, 3.35, -3.6, 0, .1, M['woodD'], .01, 1)
box('k_counter', -3.85, -4.62, 3.45, -3.4, .88, .95, M['marble'], .03)
for k in range(6):
    x0 = -3.7 + k * 1.2
    box('k_door', x0, -3.52, x0 + 1.1, -3.46, .16, .82, M['mint'], .03)
    box('k_inset', x0 + .1, -3.47, x0 + 1.0, -3.44, .24, .74, M['mint'], .02)
    put_tube('k_pull', [(x0 + .38, .7, -3.42), (x0 + .38, .72, -3.37), (x0 + .72, .72, -3.37), (x0 + .72, .7, -3.42)], .014, M['gold'], 6)
for a in range(18):
    for b in range(3):
        x0 = -3.8 + a * .4
        box('splash', x0 + .01, -4.62, x0 + .39, -4.58, .95 + b * .24 + .01, .95 + b * .24 + .23,
            M['tileB'] if (a + b) % 2 else M['tileA'], .01, 1)
# upper cupboards: top 3.45 (x -3.8..3.4, z -4.6..-3.7)
box('k_upper', -3.8, -4.6, 3.4, -3.7, 1.67, 3.35, M['white'], .04)
box('k_cornice', -3.85, -4.62, 3.45, -3.66, 3.35, 3.45, M['mint'], .03)
for k in range(6):
    x0 = -3.7 + k * 1.2
    box('k_udoor', x0, -3.72, x0 + 1.1, -3.66, 1.75, 3.28, M['mint'], .03)
    box('k_uinset', x0 + .1, -3.67, x0 + 1.0, -3.64, 1.85, 3.18, M['mint'], .02)
    ball('k_uknob', x0 + (.95 if k % 2 == 0 else .15), 1.9, -3.62, .035, M['gold'], seg=8)
# the sink with a gooseneck tap
# a sunken basin: a steel rim round a dark well, with a plug hole
for a, b, c, d in ((-1.6, -.4, -4.4, -4.3), (-1.6, -.4, -3.75, -3.65), (-1.6, -1.5, -4.3, -3.75), (-.5, -.4, -4.3, -3.75)):
    box('sink_rim', a, c, b, d, .93, .97, M['steel'], .015, 2)
box('sink_in', -1.5, -4.3, -.5, -3.75, .9, .91, M['steel'], .01, 1)
for a, b, c, d in ((-1.5, -.5, -4.3, -4.28), (-1.5, -.5, -3.77, -3.75), (-1.5, -1.48, -4.3, -3.75), (-.52, -.5, -4.3, -3.75)):
    box('sink_wall', a, c, b, d, .9, .95, M['steel'], 0)
put_lathe('plug', [(0, 0), (.04, 0), (.035, .006), (0, .006)], M['black'], (-1.0, .91, -4.02), 12)
put_lathe('tap_base', [(0, 0), (.05, 0), (.045, .05), (.03, .06), (0, .06)], M['steel'], (-1.0, .95, -4.48), 14)
put_tube('tap', [(-1.0, 1.0, -4.48)] + arc((-1.0, 1.3, -4.33), .15, pi, 0, 8, 'zy')[0:] + [(-1.0, 1.2, -4.18)], .022, M['steel'], 8)
for s in (-1, 1):
    put_lathe('tap_knob', [(0, 0), (.03, 0), (.04, .04), (0, .06)], M['steel'], (-1.0 + s * .15, .95, -4.48), 10)
# hob with burners and a pot of soup
box('hob', 1.0, -4.4, 2.6, -3.6, .95, .98, M['black'], .02)
for x in (1.38, 2.22):
    for z in (-4.2, -3.8):
        put_lathe('burner', [(0, 0), (.14, 0), (.14, .012), (.09, .02), (.05, .015), (0, .02)], M['steel'], (x, .98, z), 18)
put_lathe('soup_pot', [(0, 0), (.17, 0), (.18, .02), (.18, .2), (.19, .21), (.17, .21), (0, .2)], M['red'], (1.38, 1.0, -4.2), 22)
put_lathe('soup_lid', [(0, 0), (.185, 0), (.15, .04), (.03, .06), (.035, .09), (0, .095)], M['steel'], (1.38, 1.21, -4.2), 22)
for s in (-1, 1):
    put_tube('pot_h', arc((1.38 + s * .2, 1.17, -4.2), .04, -pi / 2, pi / 2, 6) if s > 0 else
             [(1.38 - .2 - .04 * cos(a), 1.17 + .04 * sin(a), -4.2) for a in [-pi / 2 + i * pi / 6 for i in range(7)]], .012, M['black'], 6, False)


def kettle(x, y, z):
    put_lathe('kettle', [(0, 0), (.15, 0), (.18, .03), (.2, .12), (.18, .22), (.12, .28), (.09, .29), (0, .29)], M['red'], (x, y, z), 24)
    put_lathe('kettle_lid', [(0, 0), (.09, 0), (.07, .025), (.03, .035), (.035, .07), (0, .08)], M['red'], (x, y + .29, z), 16)
    put_tube('kettle_spout', [(x + .16, y + .08, z), (x + .24, y + .16, z), (x + .3, y + .26, z)], [.045, .032, .022], M['red'], 10)
    put_tube('kettle_h', [(x - .1, y + .27, z)] + [(x - .1 + .2 * (1 - cos(a)) / 2, y + .27 + .14 * sin(a), z) for a in [i / 8 * pi for i in range(1, 8)]] + [(x + .1, y + .27, z)],
             .022, M['black'], 8)


kettle(-2.8, .95, -4.1)
put_lathe('jar', [(0, 0), (.11, 0), (.12, .02), (.12, .26), (.1, .28), (0, .28)], M['potB'], (3.0, .95, -4.3), 18)
put_lathe('jar_lid', [(0, 0), (.115, 0), (.115, .04), (.04, .05), (.04, .08), (0, .08)], M['woodL'], (3.0, 1.23, -4.3), 18)
put_lathe('jar2', [(0, 0), (.08, 0), (.09, .02), (.09, .2), (.07, .22), (0, .22)], M['potB'], (2.75, .95, -4.35), 16)
put_lathe('jar2_lid', [(0, 0), (.085, 0), (.085, .03), (.03, .04), (.03, .06), (0, .06)], M['woodL'], (2.75, 1.17, -4.35), 16)
# a chopping board with a loaf
box('board', -2.3, -4.35, -1.85, -3.85, .95, .98, M['woodL'], .02)
put_cushion('loaf', M['orange'], (-2.08, 1.05, -4.1), .32, .16, .2, pinch=.1, round_=.7)
# pendant lights over the counter and the dining table
for x, z, yb in ((-1.8, -3.6, 3.0), (1.8, -3.6, 3.0), (6.4, 1.8, 2.3)):
    put_tube('cord', [(x, H + .5, z), (x, yb, z)], .012, M['black'], 6)
    put_lathe('pendant', [(0, 0), (.02, 0), (.04, .02), (.12, -.08), (.24, -.22), (.32, -.3), (.3, -.31), (.02, -.05)], M['shade'], (x, yb, z), 28)
    ball('bulb', x, yb - .22, z, .09, M['lamp'], seg=10)

# fridge: top 2.3 (x 4.2..5.4, z -4.6..-3.4), rounded retro, with chrome handles and magnets
box('fridge', 4.2, -4.6, 5.4, -3.45, .05, 2.3, M['fridge'], .2, 4)
box('fridge_gap', 4.22, -3.47, 5.38, -3.43, 1.46, 1.5, M['woodD'], .01, 1)
for y0, y1 in ((.6, 1.3), (1.65, 2.05)):
    put_tube('fridge_h', [(5.2, y0, -3.45), (5.2, y0 + .02, -3.37), (5.2, y1 - .02, -3.37), (5.2, y1, -3.45)], .025, M['steel'], 8)
V, F = extrude2d(heart_pts(.07), .03)
mk('magnet', xf(V, (4.5, 1.15, -3.44)), F, M['red'])
ball('magnet', 4.75, 1.0, -3.44, .05, M['bookY'], (1, 1, .4), 10)
box('note', 4.6, -3.45, 4.9, -3.43, .65, .95, M['canvas'], .005, 1)
ball('magnet', 4.75, .93, -3.42, .035, M['bowl'], (1, 1, .4), 8)
for xx, m in ((4.45, 'hill'), (4.9, 'bookV')):
    ball('magnet', xx, 1.35, -3.44, .045, M[m], (1, 1, .4), 8)

# dining table: top .75 (x 5.6..7.2, z 1..2.6), four chairs (seat tops .5) at z .45..1.0 and 2.6..3.15
box('dt_top', 5.6, 1.0, 7.2, 2.6, .64, .75, M['woodL'], .05)
box('dt_apron', 5.7, 1.1, 7.1, 2.5, .52, .64, M['wood'], .02)
for x in (5.75, 7.05):
    for z in (1.15, 2.45):
        put_lathe('dt_leg', [(0, 0), (.05, 0), (.06, .04), (.04, .15), (.06, .3), (.04, .45), (.055, .6), (.05, .64), (0, .64)], M['wood'], (x, 0, z), 12)
box('runner', 6.15, 1.0, 6.65, 2.6, .75, .765, M['rugA'], .01, 1)
for z in (1.0, 2.6):
    for k in range(5):
        put_tube('tassel', [(6.2 + k * .1, .76, z), (6.2 + k * .1, .66, z + (.02 if z > 2 else -.02))], .01, M['rugB'], 4)


def dallah(x, y, z, s=1.0):
    """the Arabic coffee pot: a waisted body, a tall neck, a crowned lid and a long beak spout"""
    put_lathe('dallah', [(0, 0), (.1, 0), (.11, .02), (.07, .07), (.12, .14), (.12, .19), (.06, .27), (.045, .33), (.065, .37), (.06, .38), (0, .38)],
              M['gold'], (x, y, z), 24, s=s)
    put_lathe('dallah_lid', [(0, 0), (.06, 0), (.07, .02), (.04, .06), (.02, .1), (.03, .12), (0, .15)], M['gold'], (x, y + .38 * s, z), 16, s=s)
    put_tube('dallah_spout', [(x + .09 * s, y + .17 * s, z), (x + .16 * s, y + .26 * s, z), (x + .2 * s, y + .36 * s, z), (x + .27 * s, y + .41 * s, z)],
             [.035 * s, .025 * s, .018 * s, .012 * s], M['gold'], 8)
    put_tube('dallah_h', [(x - .055 * s, y + .33 * s, z), (x - .17 * s, y + .3 * s, z), (x - .17 * s, y + .17 * s, z), (x - .11 * s, y + .12 * s, z)], .014 * s, M['gold'], 6)


dallah(6.4, .765, 1.55)
for k in range(3):  # little finjan cups around it
    a = k * 2.1
    put_lathe('finjan', [(0, 0), (.03, 0), (.045, .05), (.04, .055), (0, .01)], M['white'], (6.4 + cos(a) * .25, .765, 1.55 + sin(a) * .25), 12)
put_lathe('flower_vase', [(0, 0), (.06, 0), (.09, .08), (.08, .18), (.045, .26), (.06, .3), (0, .29)], M['bowl'], (6.4, .765, 2.2), 18)
for k in range(6):
    a = k * 2.399
    tip = (6.4 + cos(a) * .12, 1.2 + (k % 3) * .06, 2.2 + sin(a) * .12)
    put_tube('fl_stem', [(6.4, 1.0, 2.2), tip], .008, M['stem'], 4, False)
    c = [M['pillowP'], M['bookY'], M['rugD'], M['red']][k % 4]
    for p in range(5):
        b = p / 5 * 2 * pi
        ball('petal', tip[0] + cos(b) * .035, tip[1], tip[2] + sin(b) * .035, .03, c, (1, .4, 1), 8)
    ball('fl_mid', *tip, .02, M['sunP'], seg=6)


def chair(x0, z0, back_far):
    box('ch_seat', x0, z0, x0 + .5, z0 + .55, .38, .45, M['woodL'], .04)
    put_cushion('ch_pad', M['pillowY'], (x0 + .25, .47, z0 + .275), .46, .07, .5, pinch=.3, round_=.5)
    for dx in (.05, .45):
        for dz in (.05, .5):
            put_lathe('ch_leg', [(0, 0), (.025, 0), (.03, .1), (.02, .25), (.03, .38), (0, .38)], M['wood'], (x0 + dx, 0, z0 + dz), 10)
    zb = z0 + (.5 if back_far else .05)
    for dx in (.05, .45):
        put_tube('ch_post', [(x0 + dx, .45, zb), (x0 + dx, 1.05, zb)], .025, M['wood'], 8)
    for k in range(3):
        box('ch_slat', x0 + .1 + k * .12, zb - .015, x0 + .16 + k * .12, zb + .015, .55, .95, M['wood'], .01, 1)
    put_tube('ch_rail', [(x0 + .05, 1.0, zb), (x0 + .25, 1.06, zb), (x0 + .45, 1.0, zb)], .035, M['wood'], 8)


for x0 in (5.75, 6.55):
    chair(x0, .45, False)
    chair(x0, 2.6, True)

# ---------------- light: a warm sun through the windows, sky-blue fill, punchy grade ----------------
ld = bpy.data.lights.new('mh_sun', 'SUN')
ld.energy = 5.0
ld.color = (1, .92, .8)
ld.angle = math.radians(4)
sun = bpy.data.objects.new('mh_sun', ld)
col.objects.link(sun)
sun.rotation_euler = (0, math.radians(56), math.radians(25))  # from the big window side (+x)
ld2 = bpy.data.lights.new('mh_fill', 'AREA')
ld2.energy = 450
ld2.size = 12
ld2.color = (1, .94, .86)
fill = bpy.data.objects.new('mh_fill', ld2)
col.objects.link(fill)
fill.location = G(0, H + 2.5, .5)
w = sc.world or bpy.data.worlds.new('mh_world')
sc.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
bgn.inputs[0].default_value = lin((150, 200, 255))
bgn.inputs[1].default_value = .8
sc.render.engine = 'BLENDER_EEVEE'
for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('gtao_distance', 1.0),
                  ('use_fast_gi', True), ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('taa_render_samples', 48)):
    try:
        setattr(sc.eevee, attr, val)
    except Exception:
        pass
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = .25
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, 100
sc.render.use_compositing = False

meshes = [o for o in col.objects if o.type == 'MESH']
if globals().get('EXPORT'):
    # apply the bevels, then join everything that shares a material (few draw calls for the phone); the front wall
    # pieces stay apart as 'mh_front' so the game can hide them when the camera is behind them
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.convert(target='MESH')
    groups = {}
    for o in [o for o in col.objects if o.type == 'MESH']:
        k = 'mh_front' if o.get('front') else o.data.materials[0].name
        groups.setdefault(k, []).append(o)
    for k, objs in groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1:
            bpy.ops.object.join()
        objs[0].name = k
    bpy.ops.object.select_all(action='DESELECT')
    for o in col.objects:
        o.select_set(o.type == 'MESH')
    bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True,
                              export_apply=True, export_yup=True, export_animations=False, export_lights=False)
    result = {'export': EXPORT, 'bytes': os.path.getsize(EXPORT), 'objects': len(groups),
              'tris': sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects if o.type == 'MESH')}
else:
    cam_d = bpy.data.cameras.new('mh_cam')
    cam_d.lens = globals().get('LENS', 24)
    cam = bpy.data.objects.new('mh_cam', cam_d)
    col.objects.link(cam)
    sc.camera = cam
    for o in meshes:  # cutaway: the front wall doesn't block the camera (the game does the same)
        if o.get('front'):
            o.visible_camera = False

    def shot(name, loc, target):
        cam.location = G(*loc)
        cam.rotation_euler = (G(*target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, name)
        bpy.ops.render.render(write_still=True)

    shots = globals().get('SHOTS', 'abcd')
    for key, nm, loc, tgt in (('a', 1, (1.5, 4.2, 9.5), (-.5, 1.0, -1.5)), ('b', 2, (-3.5, 2.6, 4.6), (2.5, 1.4, -4.2)),
                              ('c', 3, (5.5, 3.6, 3.5), (-6.5, 1.6, -2.5)), ('d', 4, (-6.5, 2.0, -1.0), (7.5, 1.6, 2.8)),
                              ('e', 5, (-2.2, 1.5, .4), (-3.6, .7, 3.2)), ('f', 6, (4.4, 1.6, -.6), (6.4, .8, 1.8)),
                              ('g', 7, (-4.8, 2.4, .4), (-6.8, 1.8, -.4)), ('h', 8, (0, 2.0, -1.5), (0, 1.2, -4.3))):
        if key in shots:
            shot('mamahouse_fn_%d.png' % nm, loc, tgt)
    result = {'ok': True, 'objects': len(meshes), 'faces': sum(len(o.data.polygons) for o in meshes)}
