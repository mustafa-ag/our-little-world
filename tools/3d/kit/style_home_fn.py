# Home · Apartment 1701 (LOC 'home'), style B ("Cartoon" in the game): Juju and Moomoo's own Downtown flat on the 17th
# floor. A cozy, lived-in living room with a big L-shaped sofa, a kitchen with an island, a wall of windows with the
# Dubai skyline (Burj Khalifa, the lake and the fountain far below; lit windows at night), a balcony with bougainvillea,
# plants, framed pictures, rugs, and Tiger's things (cat tree, bed, bowls, toys).
# Builds its own scene "style_home" (nothing else in the file is touched). Helpers are the ones from
# style_mamahouse_fn.py (lathe, tube, cushion, leaf, extrude2d, curtain...).
# Run as is -> preview renders in kit/preview/ (SHOTS='abcd'). Run with EXPORT=<path.glb> -> joins meshes by material
# and exports. Coordinates: GAME coordinates (x right, y up, z towards the front door); G() -> Blender (x, -z, y).
# The game room (buildHome): x -5.5..5.5, z -4..4, door gap in the front wall at x -2..2. Collision for the furniture
# is added by tools/3d/v20/interiors_v20.js (HM_BLDS there must match the furniture here).
import bpy, bmesh, math, os, random
from math import sin, cos, pi
from mathutils import Vector, Matrix


random.seed(11)
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
OUT = os.path.join(KIT, 'preview')
os.makedirs(OUT, exist_ok=True)
SCN = 'style_home'
sc = bpy.data.scenes.get(SCN)
if sc:
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    sc = bpy.data.scenes.new(SCN)
bpy.context.window.scene = sc
col = sc.collection
W, D0, D1, H = 5.5, -4, 4, 3.2


def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)


MATS = {}


def mat(name, rgb, rough=.5, coat=0.0, sheen=0.0, emit=0.0, spec=.45):
    key = 'hm_' + name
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


def cushion(w, h, d, pinch=.45, round_=.55, n=6):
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




def gmat(name, rgb, alpha=.15, rough=.05):
    """see-through glass (alpha blend; it casts no shadow in the game: interiors_v20.js turns that off by name)"""
    m = mat(name, rgb, rough, spec=.9)
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Alpha'].default_value = alpha
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    try:
        m.blend_method = 'BLEND'
    except Exception:
        pass
    return m


def emat(name, rgb, emit_rgb, strength):
    m = mat(name, rgb, .4)
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Emission Color'].default_value = lin(emit_rgb)
    b.inputs['Emission Strength'].default_value = strength
    return m


NIGHT = globals().get('NIGHT', 0)
M = dict(
    oakA=mat('oakA', (214, 160, 108), .5, coat=.3), oakB=mat('oakB', (200, 146, 98), .5, coat=.3), oakC=mat('oakC', (224, 172, 118), .5, coat=.3),
    wall=mat('wall', (255, 238, 222), .85), rose=mat('rose', (240, 168, 160), .85), ceil=mat('ceil', (255, 248, 240), .9),
    white=mat('white', (252, 250, 246), .35, coat=.2), trim=mat('trim', (255, 252, 246), .4, coat=.2),
    frameD=mat('frameD', (56, 58, 70), .35, coat=.3),
    sofa=mat('sofa', (26, 150, 150), .75, sheen=.7), sofaD=mat('sofaD', (18, 118, 120), .75, sheen=.7),
    pilP=mat('pilP', (255, 120, 160), .75, sheen=.6), pilY=mat('pilY', (255, 196, 50), .75, sheen=.6),
    pilC=mat('pilC', (255, 244, 226), .8, sheen=.7), pilO=mat('pilO', (255, 128, 70), .75, sheen=.6),
    knit=mat('knit', (255, 236, 214), .9, sheen=.8),
    wood=mat('wood', (176, 112, 66), .5, coat=.3), woodD=mat('woodD', (116, 72, 44), .5, coat=.3), woodL=mat('woodL', (236, 190, 130), .45, coat=.35),
    cab=mat('cab', (120, 186, 236), .35, coat=.45), marble=mat('marble', (250, 248, 244), .2, coat=.6),
    steel=mat('steel', (200, 208, 218), .22, spec=.8), black=mat('black', (44, 44, 54), .4), gold=mat('gold', (240, 190, 70), .22, spec=.9),
    tileA=mat('tileA', (60, 170, 190), .25, coat=.5), tileB=mat('tileB', (250, 246, 236), .25, coat=.5), tileC=mat('tileC', (255, 170, 90), .25, coat=.5),
    fridge=mat('fridge', (255, 236, 200), .3, coat=.6),
    rugA=mat('rugA', (232, 96, 76), .95, sheen=.4), rugB=mat('rugB', (255, 240, 220), .95, sheen=.4), rugC=mat('rugC', (40, 140, 150), .95, sheen=.4),
    rugD=mat('rugD', (255, 196, 70), .95, sheen=.4),
    leaf=mat('leaf', (64, 176, 84), .45, coat=.2), leafD=mat('leafD', (30, 128, 64), .45, coat=.25), leafY=mat('leafY', (150, 210, 70), .45, coat=.2),
    stem=mat('stem', (110, 150, 60), .5), soil=mat('soil', (92, 60, 40), .9),
    pot=mat('pot', (232, 118, 76), .5, coat=.2), potW=mat('potW', (250, 245, 236), .4, coat=.3), potB=mat('potB', (60, 90, 160), .35, coat=.4),
    lamp=mat('lamp', (255, 236, 180), .4, emit=3.0), shade=mat('shade', (255, 226, 160), .6, sheen=.3), rattan=mat('rattan', (220, 170, 100), .6),
    bookR=mat('bookR', (236, 70, 90), .5), bookB=mat('bookB', (70, 140, 236), .5), bookY=mat('bookY', (255, 200, 60), .5),
    bookG=mat('bookG', (90, 200, 120), .5), bookV=mat('bookV', (170, 110, 230), .5),
    canvas=mat('canvas', (255, 250, 236), .7), pink=mat('pink', (255, 150, 180), .6), red=mat('red', (236, 56, 70), .3, coat=.5),
    catG=mat('catG', (150, 156, 172), .7), sisal=mat('sisal', (214, 182, 130), .95), carpet=mat('carpet', (246, 226, 200), .95, sheen=.5),
    bowl=mat('bowl', (60, 170, 250), .3, coat=.5), yarn=mat('yarn', (255, 100, 150), .9, sheen=.6), mouse=mat('mouse', (170, 170, 180), .9, sheen=.6),
    stone=mat('stone', (236, 226, 210), .6), bloom=mat('bloom', (236, 40, 150), .6, sheen=.3), blue=mat('blue', (70, 130, 230), .4, coat=.3),
    skyP=mat('skyP', (150, 210, 255), .6), sunP=mat('sunP', (255, 200, 40), .5), sea=mat('sea', (40, 170, 220), .3, coat=.5), sand=mat('sand', (250, 210, 140), .7),
    glass=gmat('glass', (220, 240, 255), .04), rail=gmat('railglass', (200, 235, 250), .2),
    # the city outside (the game swaps these for night: lit windows, darker glass)
    tGlass=mat('tw_glass', (54, 108, 170), .15, coat=.6, spec=.8), tGlassG=mat('tw_glassg', (46, 134, 142), .15, coat=.6, spec=.8),
    tStone=mat('tw_stone', (196, 166, 128), .6), tWhite=mat('tw_white', (206, 204, 200), .4, coat=.2), tSilver=mat('tw_silver', (166, 176, 192), .2, spec=.9),
    cwin=emat('tw_win', (170, 205, 236), (255, 214, 140), 0.0), cwin2=mat('tw_win2', (160, 196, 230), .2, coat=.5), burjL=emat('tw_beacon', (255, 255, 255), (255, 240, 220), 1.0),
    ground=mat('tw_ground', (196, 168, 126), .9), road=mat('tw_road', (120, 124, 136), .8), park=mat('tw_park', (110, 190, 90), .8),
    lake=mat('tw_lake', (40, 150, 210), .1, coat=.8), lowA=mat('tw_lowA', (214, 192, 160), .7), lowB=mat('tw_lowB', (186, 156, 124), .7),
)
BOOKS = [M['bookR'], M['bookB'], M['bookY'], M['bookG'], M['bookV']]
NOSH = []  # objects that must not cast shadows in the game (glass, the city)

# ---------------- the room: oak floor, walls, ceiling ----------------
pl = [M['oakA'], M['oakB'], M['oakC']]
z, i = D0, 0
while z < D1:
    z2 = min(D1, z + .32)
    x, j = -W, 0
    off = random.uniform(0, 1.6)
    while x < W:
        x2 = min(W, x + (off if j == 0 and off > .3 else random.choice((1.6, 2.2, 2.8))))
        box('fl_%d_%d' % (i, j), x + .006, z + .006, x2 - .006, z2 - .006, -.06, 0, pl[(i + j) % 3], .01, 1)
        x, j = x2, j + 1
    z, i = z2, i + 1


def wall_x(name, x, sign, m):
    box(name, x, D0 - .3, x + sign * .3, D1 + .3, 0, H, m, 0)
    box(name + '_skirt', x - sign * .05, D0, x, D1, 0, .14, M['trim'], .02, 1)
    box(name + '_cornice', x - sign * .08, D0, x, D1, H - .12, H, M['trim'], .03, 2)


wall_x('wall_l', -W, -1, M['rose'])
wall_x('wall_r', W, 1, M['wall'])
# ceiling: one-sided (faces down) so it vanishes when the camera looks from above
cm = mat('ceilc', (255, 248, 240), .9)
cm.use_backface_culling = True
me = bpy.data.meshes.new('ceiling')
me.from_pydata([G(-W - .3, H, D0 - .3), G(W + .3, H, D0 - .3), G(W + .3, H, D1 + .3), G(-W - .3, H, D1 + .3)], [], [(0, 1, 2, 3)])
o = link('ceiling', me, cm)
if o.data.polygons[0].normal.z > 0:
    o.data.flip_normals()
for x, z in ((-3.4, -1.5), (-3.4, 1.6), (0, -1.5), (0, 1.6), (4.2, -2.6), (4.2, 1.0), (0, 3.2)):
    put_lathe('downlight', [(0, 0), (.1, 0), (.11, .02), (0, .02)], M['trim'], (x, H - .02, z), 16)
    put_lathe('downlight_glow', [(0, 0), (.075, 0), (0, .001)], M['lamp'], (x, H - .025, z), 16, pitch=pi)

# front wall with the door (its own object 'hm_front': the game hides it when the camera is behind it)
fw = []
for nm, x0, x1 in (('a', -W - .3, -.6), ('b', .6, W + .3)):
    fw.append(box('front_' + nm, x0, D1, x1, D1 + .3, 0, H, M['wall'], 0))
fw.append(box('front_top', -.6, D1, .6, D1 + .3, 2.3, H, M['wall'], 0))
fw.append(box('front_skirt', -W, D1 - .05, -.6, D1, 0, .14, M['trim'], .02, 1))
fw.append(box('front_skirt', .6, D1 - .05, W, D1, 0, .14, M['trim'], .02, 1))
fw.append(box('door', -.55, D1 - .03, .55, D1 + .08, 0, 2.25, M['woodL'], .04))
for a, b, c, d in ((-.68, -.55, 0, 2.38), (.55, .68, 0, 2.38), (-.68, .68, 2.25, 2.38)):
    fw.append(box('door_trim', a, D1 - .06, b, D1, c, d, M['trim'], .02, 2))
fw.append(box('door_panel', -.4, D1 - .05, .4, D1 - .02, .3, 2.0, M['woodL'], .03))
fw.append(put_lathe('door_knob', [(0, 0), (.03, 0), (.03, .04), (.07, .07), (.06, .11), (0, .12)], M['gold'], (.42, 1.05, D1 - .03), 14, pitch=-pi / 2))
# the flat number, gold: 1701 (on the inside it is a little plaque over the door)
for o in fw:
    o['front'] = 1


def text(s, x, y, z, size, m, yaw=0.0, depth=.01, name='txt'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = s
    cu.size = size
    cu.resolution_u = 2  # light letters (a phone has to draw them)
    cu.extrude = depth
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    ob = bpy.data.objects.new(name, cu)
    col.objects.link(ob)
    ob.location = G(x, y, z)
    ob.rotation_euler = (pi / 2, 0, yaw)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    o = link(name, me, m)
    o.location = G(x, y, z)
    o.rotation_euler = (pi / 2, 0, yaw)
    return o


# ---------------- the window wall (back, z = -4) with a sliding door to the balcony ----------------
WT = 2.78  # top of the glass
box('wall_b_top', -W - .3, D0 - .3, W + .3, D0, WT + .1, H, M['wall'], 0)
box('wall_b_cornice', -W, D0, W, D0 + .08, H - .12, H, M['trim'], .03, 2)
box('wall_b_sill', -W, D0 - .3, W, D0 + .06, -.06, .06, M['frameD'], .02, 1)
box('wall_b_head', -W, D0 - .3, W, D0 + .04, WT, WT + .1, M['frameD'], .02, 1)
posts = [-W, -3.4, -1.3, .8, 2.9, W]
for xp in posts:
    box('mullion', xp - .05, D0 - .2, xp + .05, D0 + .04, 0, WT + .05, M['frameD'], .02, 2)
for a, b in zip(posts, posts[1:]):
    if abs(a - .8) < .01:  # the sliding door: open, its pane parked behind the next one
        box('slide_pane', 2.95, D0 - .22, 4.85, D0 - .19, .04, WT, M['glass'], 0)
        box('slide_frame', 2.95, D0 - .24, 3.02, D0 - .17, .04, WT, M['frameD'], .01, 1)
        put_tube('slide_handle', [(3.1, 1.0, D0 - .25), (3.1, 1.0, D0 - .29), (3.1, 1.3, D0 - .29), (3.1, 1.3, D0 - .25)], .015, M['steel'], 6)
        box('slide_track', a, D0 - .3, b, D0 + .02, 0, .02, M['steel'], .005, 1)
        continue
    box('pane', a + .05, D0 - .13, b - .05, D0 - .11, .06, WT, M['glass'], 0)
    box('rail_mid', a + .05, D0 - .16, b - .05, D0 - .08, .9, .96, M['frameD'], .01, 1)
# curtains, tied back at both ends, and a thin rail
for x, side in ((-W + .45, -1), (W - .45, 1)):
    zc = D0 + .22
    cols, rows = 18, 14
    V, F = [], []
    tie = 1.1
    for r in range(rows + 1):
        y = WT + .05 - (WT - .04) * r / rows
        g = 1 - .55 * math.exp(-((y - tie) / .45) ** 2)
        for c in range(cols + 1):
            u = c / cols - .5
            xx = x + u * .9 * g - side * (1 - g) * .2
            zz = zc + .06 * sin(c / cols * 2 * pi * 3.5) * (1.1 - .5 * g)
            V.append((xx, y, zz))
    for r in range(rows):
        for c in range(cols):
            a = r * (cols + 1) + c
            F.append((a, a + 1, a + cols + 2, a + cols + 1))
    mk('curtain', V, F, M['pilC'], fix=False)
    put_tube('tieback', [(x - side * .1 + .2 * cos(t), tie, zc + .1 * sin(t)) for t in [i / 14 * 2 * pi for i in range(15)]], .02, M['gold'], 6, False)
put_tube('curtain_rod', [(-W + .05, WT + .05, D0 + .2), (W - .05, WT + .05, D0 + .2)], .02, M['gold'], 8)

# ---------------- the balcony (x -.4..5.4, z -4.3..-6.3), out through the sliding door ----------------
BZ0, BZ1, BX0, BX1 = D0 - .3, -6.3, -.4, 5.4
for a in range(int((BX1 - BX0) / .6)):
    for b in range(int(round((BZ0 - BZ1) / .6))):
        x0, z0 = BX0 + a * .6, BZ1 + b * .6
        box('bal_tile', x0 + .01, z0 + .01, x0 + .59, min(BZ0, z0 + .6) - .01, -.05, 0, M['stone'] if (a + b) % 2 else M['tileB'], .01, 1)
box('bal_slab', BX0 - .1, BZ1 - .1, BX1 + .1, BZ0, -.35, -.05, M['tWhite'], .04)
for x0, x1, z0, z1 in ((BX0, BX1, BZ1 - .05, BZ1 + .02), (BX1 - .02, BX1 + .05, BZ1, BZ0), (BX0 - .05, BX0 + .02, BZ1, BZ0)):
    box('bal_glass', x0, z0, x1, z1, .05, 1.0, M['rail'], 0)
put_tube('bal_rail', [(BX0, 1.04, BZ0), (BX0, 1.04, BZ1), (BX1, 1.04, BZ1), (BX1, 1.04, BZ0)], .035, M['steel'], 10, True)
for k in range(9):
    x = BX0 + .1 + k * (BX1 - BX0 - .2) / 8
    put_tube('bal_post', [(x, 0, BZ1), (x, 1.04, BZ1)], .02, M['steel'], 6)
box('bal_roof', BX0 - .3, BZ1 - .2, BX1 + .2, BZ0, H + .05, H + .25, M['tWhite'], .05)
# two rattan lounge chairs facing out, a little table with tea
def lounge(x, z, yaw):
    """a papasan chair: a woven bowl tilted back on a ring base, with a big puffy round cushion"""
    put_lathe('ln_base', [(0, 0), (.3, 0), (.34, .04), (.3, .08), (.2, .3), (.24, .34), (0, .34)], M['rattan'], (x, 0, z), 24)
    shell = [(.08 * sin(t) + .55 * sin(t), -.42 * cos(t)) for t in [i / 10 * pi / 2 for i in range(11)]]
    shell += [(r - .04, y) for r, y in shell[::-1]]
    put_lathe('ln_bowl', shell, M['rattan'], (x, .78, z), 28, pitch=-.45, yaw=yaw)
    V, F = cushion(1.05, .2, 1.05, pinch=.35, round_=.85)
    mk('ln_cushion', xf(V, (x, .5, z), yaw=yaw, pitch=-.45), F, M['pilC'])
    put_cushion('ln_pillow', M['pilO'], xf([(0, .3, .36)], (x, .5, z), yaw=yaw)[0], .42, .14, .36, yaw=yaw, pitch=-1.0, pinch=.5, round_=.6)


lounge(.95, -5.5, -.3)
lounge(3.85, -5.5, .3)
put_lathe('bal_table', [(0, 0), (.16, 0), (.06, .04), (.04, .4), (.28, .42), (.3, .46), (0, .47)], M['gold'], (4.95, 0, -4.75), 22)
for dx, mm in ((-.1, 'pilP'), (.1, 'bowl')):
    put_lathe('tea_glass', [(0, 0), (.03, 0), (.025, .03), (.04, .09), (.035, .09), (0, .02)], M['glass'] if False else M[mm], (4.95 + dx, .47, -4.73), 12)


def pot(name, x, y, z, r, h, m, seg=18):
    put_lathe(name, [(0, 0), (r * .72, 0), (r * .78, .04 * h / .3), (r * .95, h * .8), (r * 1.08, h * .82), (r * 1.1, h), (r * .92, h), (r * .9, h * .9), (0, h * .9)],
              m, (x, y, z), seg)
    put_lathe(name + '_soil', [(0, 0), (r * .9, 0), (r * .85, .015), (0, .03)], M['soil'], (x, y + h * .86, z), seg)


def bougainvillea(x, z, s=1.0):
    """a bushy bougainvillea in a big pot: woody stems, small leaves and papery magenta bract clusters"""
    pot('bg_pot', x, 0, z, .32 * s, .6 * s, M['potB'])
    for k in range(14):
        a = k * 2.399
        h = (.7 + (k % 4) * .22) * s
        r = (.25 + (k % 3) * .14) * s
        base = (x + cos(a) * .05, .55 * s, z + sin(a) * .05)
        tip = (x + cos(a) * r, .55 * s + h, z + sin(a) * r)
        mid = ((base[0] + tip[0]) / 2, base[1] + h * .6, (base[2] + tip[2]) / 2)
        put_tube('bg_stem', [base, mid, tip], .015 * s, M['woodD'], 5, False)
        for q in range(7):
            t = .3 + q * .1
            p = (base[0] + (tip[0] - base[0]) * t + cos(a + q) * .06, base[1] + (tip[1] - base[1]) * t, base[2] + (tip[2] - base[2]) * t + sin(a + q) * .06)
            put_leaf('bg_leaf', M['leaf' if q % 2 else 'leafD'], p, a + q * 1.3, .2, .13 * s, .08 * s, curl=.2, n=4, mw=2, heart=True)
        for c in range(3):  # a bract cluster: three papery heart petals round a tiny white flower
            cp = (tip[0] + cos(a + c * 2.4) * .11 * s, tip[1] - c * .05, tip[2] + sin(a + c * 2.4) * .11 * s)
            for p in range(3):
                put_leaf('bg_bract', M['bloom'], cp, a + c + p * 2.094, .7, .085 * s, .075 * s, curl=-.25, fold=.35, n=4, mw=2, heart=True)
            ball('bg_flower', cp[0], cp[1] + .015, cp[2], .012, M['white'], seg=6)


bougainvillea(.1, -5.85, 1.0)
bougainvillea(4.95, -5.85, .9)
pot('bal_herbs', 0, 0, -4.7, .18, .3, M['pot'])
for k in range(10):
    put_leaf('bal_herb', M['leaf' if k % 2 else 'leafY'], (0, .27 + (k % 3) * .04, -4.7), k * 2.4, .9 - (k % 3) * .25, .2, .1, curl=.3, n=5, mw=2)
# a lantern on the balcony floor
put_lathe('lantern', [(0, 0), (.12, 0), (.13, .03), (.11, .06), (0, .06)], M['gold'], (5.0, 0, -5.2), 6)
put_lathe('lantern_glow', [(0, 0), (.1, 0), (.1, .28), (0, .28)], M['lamp'], (5.0, .06, -5.2), 6)
for k in range(6):
    a = k / 6 * 2 * pi
    put_tube('lantern_bar', [(5.0 + cos(a) * .105, .06, -5.2 + sin(a) * .105), (5.0 + cos(a) * .105, .34, -5.2 + sin(a) * .105)], .012, M['gold'], 4)
put_lathe('lantern_cap', [(0, 0), (.13, 0), (.08, .06), (.02, .12), (.04, .16), (0, .17)], M['gold'], (5.0, .34, -5.2), 6)

# ---------------- living room ----------------
# the big L sofa: main part x -5.35..-1.55, z .85..2.0 (faces the windows), chaise along the left wall z -.95..85
box('sofa_base', -5.35, .85, -1.55, 2.0, .1, .32, M['sofaD'], .07)
box('sofa_base_ch', -5.35, -.95, -4.25, .9, .1, .32, M['sofaD'], .07)
for k in range(3):
    x0 = -4.95 + k * 1.03
    put_cushion('sofa_seat', M['sofa'], (x0 + .515, .43, 1.25), 1.02, .24, .78, pinch=.22, round_=.35)
    put_cushion('sofa_back', M['sofa'], (x0 + .515, .72, 1.8), 1.0, .62, .36, pitch=-.16, pinch=.22, round_=.4)
put_cushion('sofa_seat_ch', M['sofa'], (-4.62, .43, -.05), .78, .24, 1.75, pinch=.18, round_=.3)
for z in (-.5, .35):
    put_cushion('sofa_back_l', M['sofa'], (-5.13, .72, z), .36, .62, .86, roll=.16, pinch=.22, round_=.4)
put_cushion('sofa_back_c', M['sofa'], (-5.13, .72, 1.45), .36, .62, .86, roll=.16, pinch=.22, round_=.4)
put_cushion('sofa_arm', M['sofa'], (-1.72, .5, 1.42), .34, .5, 1.12, pinch=.12, round_=.45)
for x, z in ((-5.28, -.88), (-4.32, -.88), (-5.28, 1.92), (-1.62, .92), (-1.62, 1.92)):
    put_lathe('sofa_foot', [(0, 0), (.03, 0), (.045, .06), (.05, .1), (0, .1)], M['woodD'], (x, 0, z), 12)
for x, z, m, yaw, roll in ((-4.7, 1.55, 'pilP', .2, .1), (-3.95, 1.56, 'pilY', -.15, -.08), (-2.2, 1.55, 'pilC', -.25, .12), (-4.85, .6, 'pilO', 1.2, 0), (-4.85, -.55, 'pilP', 1.4, .1)):
    put_cushion('pillow', M[m], (x, .76, z), .55, .19, .52, yaw=yaw, pitch=-1.1, roll=roll, pinch=.55, round_=.6)
# a chunky knit throw folded on the chaise end, one fold hanging over the front
for k in range(3):
    put_cushion('throw', M['knit'], (-4.65, .58 + k * .05, -.62), .62, .05, .5, yaw=.12, pinch=.1, round_=.25)
V, F = [], []
prof = [(-4.4, .62), (-4.28, .6), (-4.22, .5), (-4.2, .36), (-4.21, .2)]
nz = 10
for i, (px, py) in enumerate(prof):
    for j in range(nz + 1):
        zz = -.88 + .5 * j / nz
        V.append((px + .012 * sin(j * 2.1) * (i / 4), py, zz))
for i in range(len(prof) - 1):
    for j in range(nz):
        a_ = i * (nz + 1) + j
        F.append((a_, a_ + 1, a_ + nz + 2, a_ + nz + 1))
o = mk('throw_drape', V, F, M['knit'], fix=False)
sm = o.modifiers.new('solid', 'SOLIDIFY')
sm.thickness = .035
for k in range(6):  # knit ridges across the hanging fold
    zz = -.84 + k * .085
    put_tube('knit_rib', [(-4.4, .635, zz), (-4.27, .615, zz), (-4.2, .5, zz), (-4.18, .3, zz), (-4.19, .2, zz)], .016, M['knit'], 6, False)

# round coffee table with turned legs, a tray, candles, books, a mug and a little succulent
CT = (-3.0, -.35)
put_lathe('ct_top', [(0, 0), (.55, 0), (.58, .02), (.58, .05), (.55, .07), (0, .07)], M['woodL'], (CT[0], .38, CT[1]), 40)
put_lathe('ct_shelf', [(0, 0), (.44, 0), (.44, .03), (0, .03)], M['wood'], (CT[0], .1, CT[1]), 32)
for k in range(4):
    a = k / 4 * 2 * pi + pi / 4
    put_lathe('ct_leg', [(0, 0), (.035, 0), (.045, .03), (.03, .12), (.045, .22), (.03, .32), (.04, .38), (0, .38)], M['wood'],
              (CT[0] + cos(a) * .42, 0, CT[1] + sin(a) * .42), 12)
put_lathe('tray', [(0, 0), (.22, 0), (.24, .02), (.25, .05), (.23, .05), (.22, .015), (0, .015)], M['gold'], (CT[0] - .15, .45, CT[1] + .05), 28)
for dx, h in ((-.06, .16), (.06, .11), (0, .08)):
    put_lathe('candle', [(0, 0), (.035, 0), (.035, h), (0, h)], M['pilC'], (CT[0] - .15 + dx, .465, CT[1] + .05 + (dx * 1.3 if h < .1 else .05)), 14)
    put_lathe('flame', [(0, 0), (.012, .01), (.01, .03), (0, .05)], M['lamp'], (CT[0] - .15 + dx, .465 + h + .005, CT[1] + .05 + (dx * 1.3 if h < .1 else .05)), 8)
for k in range(3):
    box('ct_book', CT[0] + .1, CT[1] - .35 + k * .01, CT[0] + .4, CT[1] - .12 + k * .01, .45 + k * .035, .48 + k * .035, BOOKS[k + 1], .01, 1)
put_lathe('mug', [(0, 0), (.045, 0), (.05, .01), (.05, .1), (.043, .1), (.04, .02), (0, .02)], M['pilY'], (CT[0] + .25, .45, CT[1] + .25), 16)
put_tube('mug_h', arc((CT[0] + .3, .5, CT[1] + .25), .03, -pi / 2, pi / 2, 8), .009, M['pilY'], 6, False)


def succulent(x, y, z, s=1.0, m='potW'):
    put_lathe('succ_pot', [(0, 0), (.06 * s, 0), (.08 * s, .07 * s), (.085 * s, .09 * s), (0, .09 * s)], M[m], (x, y, z), 14)
    for ring, (n, L, lift) in enumerate(((7, .07, .5), (5, .055, .9), (3, .04, 1.25))):
        for k in range(n):
            put_leaf('succ_leaf', M['leafY' if ring == 2 else 'leaf'], (x, y + .08 * s + ring * .012, z), k / n * 2 * pi + ring * .5, lift, L * s, .035 * s, curl=-.1, fold=.5, n=4, mw=2)


succulent(CT[0] + .2, .45, CT[1] - .05)

# the rug: a big rectangle with a border, a band of diamonds and a fringe at both ends
RX0, RX1, RZ0, RZ1 = -4.95, -1.05, -2.15, 1.35
box('rug', RX0, RZ0, RX1, RZ1, 0, .018, M['rugB'], .01, 1)
box('rug_border', RX0 + .12, RZ0 + .12, RX1 - .12, RZ1 - .12, .018, .021, M['rugA'], 0)
box('rug_field', RX0 + .24, RZ0 + .24, RX1 - .24, RZ1 - .24, .021, .024, M['rugB'], 0)
RCX, RCZ = (RX0 + RX1) / 2, (RZ0 + RZ1) / 2
for k in range(-2, 3):  # diamonds along the rug, alternating teal and mustard, each with a cream centre
    cz = RCZ + k * .62
    for r, m, y in ((.31, 'rugC' if k % 2 else 'rugD', .026), (.13, 'rugB', .03)):
        V, F = extrude2d([(r * 1.15, 0), (0, r), (-r * 1.15, 0), (0, -r)], .004)
        mk('rug_dia', xf(V, (RCX, y, cz), pitch=pi / 2), F, M[m])
    for sx in (-1, 1):  # little arrow marks either side
        V, F = extrude2d([(.07, 0), (0, .07), (-.07, 0), (0, -.07)], .004)
        mk('rug_dot', xf(V, (RCX + sx * .85, .026, cz), pitch=pi / 2), F, M['rugA'])
for z in (RZ0 + .4, RZ1 - .4):
    box('rug_stripe', RX0 + .3, z - .04, RX1 - .3, z + .04, .021, .026, M['rugC'], 0)
for z in (RZ0, RZ1):
    for k in range(40):
        x = RX0 + .05 + k * (RX1 - RX0 - .1) / 39
        put_tube('fringe', [(x, .006, z), (x + .01, .006, z + (.1 if z > 0 else -.1))], .01, M['rugB'], 4, False)

# an arc floor lamp leaning over the sofa
put_lathe('arc_base', [(0, 0), (.2, 0), (.2, .06), (.16, .08), (0, .08)], M['marble'], (-1.2, 0, 2.35), 24)
path = [(-1.2 - 1.15 * (1 - cos(t)), .08 + 2.05 * sin(t), 2.35 - .55 * (1 - cos(t))) for t in [i / 14 * pi / 2 * 1.1 for i in range(15)]]
put_tube('arc_pole', path, .018, M['gold'], 8, False)
tipx, tipy, tipz = path[-1]
put_lathe('arc_shade', [(.03, .02), (.1, 0), (.17, -.05), (.21, -.12), (.23, -.2), (.22, -.21), (.19, -.12), (.14, -.06), (.06, -.02)], M['gold'], (tipx, tipy, tipz), 28)
ball('arc_bulb', tipx, tipy - .17, tipz, .07, M['lamp'], seg=10)

# console behind the sofa: a table lamp, framed photos, flowers, a letter board
box('cons_top', -4.6, 2.08, -2.2, 2.42, .74, .8, M['woodL'], .03)
box('cons_shelf', -4.5, 2.12, -2.3, 2.38, .18, .22, M['wood'], .02)
for x in (-4.55, -2.25):
    for z in (2.12, 2.38):
        put_tube('cons_leg', [(x, 0, z), (x, .74, z)], .022, M['woodD'], 8)
put_lathe('tl_base', [(0, 0), (.1, 0), (.13, .06), (.14, .16), (.1, .26), (.04, .3), (.03, .34), (0, .34)], M['tileA'], (-4.15, .8, 2.25), 22)
put_lathe('tl_shade', [(.22, 0), (.23, .01), (.17, .26), (.16, .26), (.21, .01)], M['shade'], (-4.15, 1.12, 2.25), 26)
ball('tl_bulb', -4.15, 1.2, 2.25, .05, M['lamp'], seg=8)
for k, (x, w, h, m) in enumerate(((-3.6, .22, .28, 'gold'), (-3.3, .26, .2, 'white'), (-2.45, .2, .26, 'woodD'))):
    box('cons_frame', x - w / 2, 2.27, x + w / 2, 2.3, .8, .8 + h, M[m], .012, 1)
    box('cons_photo', x - w / 2 + .03, 2.255, x + w / 2 - .03, 2.27, .83, .77 + h, M['skyP' if k != 1 else 'pink'], 0)
    put_tube('cons_stand', [(x, .8, 2.3), (x, .8 + h * .6, 2.33)], .006, M[m], 4)
ball('cons_heart_bg', -3.3, .9, 2.252, .05, M['red'], (1, 1, .2), 8)
put_lathe('cons_vase', [(0, 0), (.05, 0), (.08, .06), (.08, .14), (.04, .22), (.05, .26), (0, .25)], M['bowl'], (-2.8, .8, 2.25), 18)


def tulip(base, tip, m):
    put_tube('tl_stem', [base, ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2 + .02, (base[2] + tip[2]) / 2), tip], .006, M['stem'], 4, False)
    for p in range(3):  # three cupped petals
        put_leaf('tl_petal', m, (tip[0], tip[1] - .02, tip[2]), p * 2.094, 1.25, .07, .05, curl=-.35, fold=.5, n=4, mw=2)
    put_leaf('tl_leaf', M['leaf'], (base[0], base[1] + .1, base[2]), random.uniform(0, 6), .9, .14, .04, curl=.3, n=4, mw=1)


for k in range(7):
    a = k * 2.399
    tulip((-2.8, .95, 2.25), (-2.8 + cos(a) * .1, 1.18 + (k % 3) * .05, 2.25 + sin(a) * .08), M[['pilP', 'pilY', 'red', 'pilO'][k % 4]])

# bookshelf on the left wall by the door
box('bs_body_b', -5.5, 2.35, -5.47, 3.85, 0, 2.0, M['wood'], 0)
for zz in (2.35, 3.75):
    box('bs_side', -5.5, zz, -5.12, zz + .1, 0, 2.0, M['woodL'], .02)
box('bs_top', -5.5, 2.3, -5.08, 3.9, 1.95, 2.03, M['woodL'], .02)
for y in (.06, .55, 1.05, 1.5):
    box('bs_shelf', -5.5, 2.45, -5.12, 3.75, y - .04, y, M['woodL'], .01, 1)
    if y > 1.4:
        succulent(-5.3, y, 2.75, 1.2, 'pot')
        ball('bs_cat', -5.3, y + .12, 3.4, .1, M['catG'], (1, 1.1, 1), 12)  # a little cat figurine: body, head, ears
        ball('bs_cat_h', -5.25, y + .26, 3.42, .07, M['catG'], seg=12)
        for s in (-1, 1):
            V, F = extrude2d([(-.025, 0), (.025, 0), (0, .05)], .015)
            mk('bs_cat_ear', xf(V, (-5.25, y + .31, 3.42 + s * .04), yaw=pi / 2, roll=-s * .3), F, M['catG'])
        continue
    zz = 2.48
    while zz < 3.68:
        h = random.uniform(.28, .4)
        t = random.uniform(.06, .11)
        b = box('book', -5.45, zz, -5.16, min(3.72, zz + t), y, y + h, random.choice(BOOKS), .012, 1)
        zz += t + .01
        if random.random() < .1:
            zz += .15

# the gallery wall over the chaise: their places, as little relief pictures
def frame(zz, y, w, h, m='gold'):
    box('frame', -W + .02, zz - w / 2 - .06, -W + .09, zz + w / 2 + .06, y - h / 2 - .06, y + h / 2 + .06, M[m], .02, 2)
    box('canvas', -W + .09, zz - w / 2, -W + .1, zz + w / 2, y - h / 2, y + h / 2, M['canvas'], 0)


def relief(pts, x, y, z, m, d=.015, s=1.0):
    V, F = extrude2d([(px * s, py * s) for px, py in pts], d)
    return mk('relief', xf(V, (x, y, z), yaw=pi / 2), F, m)


XR = -W + .115
# 1: the Burj at sunset with a heart
frame(-.7, 1.75, .5, .7)
box('p1_sky', -W + .1, -.95, -W + .105, -.45, 1.4, 2.1, M['pilO'], 0)
relief([(-.04, 0), (.04, 0), (.03, .2), (.02, .35), (.008, .5), (0, .62), (-.008, .5), (-.02, .35), (-.03, .2)], XR, 1.41, -.7, M['frameD'])
relief(heart_pts(.06), XR, 1.92, -.55, M['pilP'])
# 2: Kite Beach: sea, sand, a kite with a bow tail
frame(.15, 1.95, .7, .5, 'white')
box('p2_sky', -W + .1, -.2, -W + .105, .5, 1.7, 2.2, M['skyP'], 0)
box('p2_sea', -W + .105, -.2, -W + .11, .5, 1.78, 1.88, M['sea'], 0)
box('p2_sand', -W + .11, -.2, -W + .115, .5, 1.7, 1.78, M['sand'], 0)
relief([(0, .08), (.05, 0), (0, -.08), (-.05, 0)], XR, 2.07, .3, M['red'])
put_tube('p2_tail', [(XR, 1.99, .3), (XR, 1.95, .26), (XR, 1.92, .3), (XR, 1.88, .26)], .004, M['black'], 4, False)
ball('p2_sun', XR, 2.12, -.08, .04, M['sunP'], (.3, 1, 1), 8)
# 3: Edinburgh castle on its rock
frame(1.0, 1.65, .55, .45)
box('p3_sky', -W + .1, .725, -W + .105, 1.275, 1.425, 1.875, M['bookV'], 0)
relief([(-.27, -.22), (.27, -.22), (.2, -.12), (.12, -.08), (-.05, -.06), (-.2, -.1)], XR, 1.65, 1.0, M['leafD'])
relief([(-.14, -.08), (.12, -.08), (.12, .02), (.08, .02), (.08, .1), (.04, .1), (.04, .03), (-.04, .03), (-.04, .07), (-.08, .07), (-.08, .0), (-.14, 0)], XR + .003, 1.65, 1.0, M['frameD'])
# 4: Tiger's portrait, round frame
put_lathe('p4_frame', [(0, 0), (.24, 0), (.26, .02), (.25, .05), (.21, .05), (.2, .03), (0, .03)], M['woodL'], (-W + .02, 2.35, .6), 32, roll=-pi / 2)
put_lathe('p4_bg', [(0, 0), (.2, 0), (0, .001)], M['pilY'], (-W + .06, 2.35, .6), 32, roll=-pi / 2)
ball('p4_cat', XR - .03, 2.32, .6, .12, M['catG'], (.25, .85, 1), 14)
for s in (-1, 1):
    V, F = extrude2d([(-.045, 0), (.045, 0), (0, .09)], .02)
    mk('p4_ear', xf(V, (XR - .02, 2.41, .6 + s * .07), yaw=pi / 2, roll=-s * .3), F, M['catG'])
    ball('p4_eye', XR + .0, 2.34, .6 + s * .045, .018, M['bookY'], (.4, 1.2, 1), 8)
ball('p4_nose', XR + .005, 2.3, .6, .012, M['pink'], (.4, 1, 1), 6)
# 5: their initials in a heart
frame(-1.55, 2.25, .45, .45, 'white')
box('p5_bg', -W + .1, -1.775, -W + .105, -1.325, 2.025, 2.475, M['pilC'], 0)
relief(heart_pts(.17), XR, 2.24, -1.55, M['pilP'], d=.01)
text('J+M', XR + .012, 2.24, -1.55, .1, M['white'], yaw=pi / 2 + 0, name='p5_txt')

# a fiddle-leaf fig by the door and a monstera and a snake plant by the windows
def big_plant(x, z, s=1.0, m='pot'):
    pot('pl_pot', x, 0, z, .26 * s, .5 * s, M[m])
    put_tube('pl_trunk', [(x, .45 * s, z), (x + .03, 1.0 * s, z), (x - .02, 1.5 * s, z + .02)], .03 * s, M['woodD'], 6)
    for k in range(18):
        a = k * 2.399
        hgt = (.75 + (k / 18) * .9) * s
        r = (.18 + .1 * sin(k)) * s
        p = (x + cos(a) * r * .4, hgt, z + sin(a) * r * .4)
        put_leaf('fig_leaf', M['leaf' if k % 2 else 'leafD'], p, math.atan2(cos(a), sin(a)), .35 - (k / 18) * .3, .32 * s, .24 * s, curl=.25, fold=.3, n=7, mw=3, heart=True)


def monstera_leaf(L, Wd, n=16, mw=5):
    """a split monstera leaf: heart-shaped, folded, with slits cut in from the edges"""
    V, F = [], []
    for i in range(n + 1):
        u = i / n
        hw = Wd / 2 * (sin(pi * u ** .7) ** .7) * (.75 + .9 * u if u < .2 else 1)
        for j in range(-mw, mw + 1):
            v = j / mw
            V.append((v * hw, .3 * abs(v) * hw - .25 * L * u * u, u * L))
    cols = 2 * mw + 1
    for i in range(n):
        for j in range(cols - 1):
            v = (j + .5 - mw) / mw
            if abs(v) > .32 and i % 3 == 1 and 2 < i < n - 2:
                continue  # a slit
            a = i * cols + j
            F.append((a, a + 1, a + cols + 1, a + cols))
    return V, F


def monstera(x, z, s=1.0):
    pot('ms_pot', x, 0, z, .3 * s, .45 * s, M['potW'])
    for k in range(12):
        a = k * 2.399
        h = (.45 + (k % 3) * .28) * s
        r = (.32 + (k % 2) * .18) * s
        base = (x + cos(a) * .04, .4 * s, z + sin(a) * .04)
        tip = (x + cos(a) * r, h + .4 * s, z + sin(a) * r)
        put_tube('ms_stalk', [base, ((base[0] + tip[0]) / 2, tip[1] - .05, (base[2] + tip[2]) / 2), tip], .016 * s, M['stem'], 5, False)
        V, F = monstera_leaf(.62 * s, .62 * s)
        mk('ms_leaf', xf(V, tip, yaw=math.atan2(cos(a), sin(a)), pitch=.25 - (k % 3) * .15), F, M['leaf' if k % 2 else 'leafD'], fix=False)


def snake_plant(x, z, s=1.0):
    pot('sp_pot', x, 0, z, .2 * s, .38 * s, M['pot'])
    for k in range(9):
        a = k * 2.399
        L = (.6 + random.random() * .45) * s
        put_leaf('sp_leaf', M['leafD'], (x + cos(a) * .06, .34 * s, z + sin(a) * .06), math.atan2(cos(a), sin(a)),
                 1.35 + random.random() * .12, L, .12 * s, curl=-.05, fold=.15, n=6, mw=2)


big_plant(-.3, -3.45, 1.0, 'potB')
monstera(-2.35, -3.4, 1.0)
snake_plant(5.17, -2.05, .9)
# a hanging pothos in a macrame sling over the little dining table
HX, HZ, HY = 4.55, -3.45, 2.05
for k in range(3):
    a = k / 3 * 2 * pi
    put_tube('macrame', [(HX, H, HZ), (HX + cos(a) * .12, HY + .3, HZ + sin(a) * .12), (HX + cos(a) * .14, HY + .05, HZ + sin(a) * .14)], .008, M['knit'], 4, False)
put_lathe('hang_pot', [(0, 0), (.08, 0), (.14, .08), (.15, .18), (.13, .2), (0, .2)], M['potW'], (HX, HY - .05, HZ), 16)
for v in range(6):
    a = v * 1.05
    path = [(HX + cos(a) * .1, HY + .15, HZ + sin(a) * .1)]
    for i in range(1, 7):
        path.append((HX + cos(a) * (.15 + i * .03), HY + .15 - i * .14 * (.7 + v * .1), HZ + sin(a) * (.15 + i * .03)))
    put_tube('vine', path, .008, M['stem'], 4, False)
    for i, p in enumerate(path[1:]):
        put_leaf('vine_leaf', M['leaf' if (i + v) % 2 else 'leafY'], p, a + (i % 2 - .5) * 1.4, -.3, .1, .075, curl=.15, n=5, mw=2, heart=True)

# ---------------- kitchen along the right wall (x 4.85..5.5, z -1.6..2.55), fridge, island ----------------
KX = 4.85
box('k_base', KX, -1.6, W, 2.55, .1, .88, M['white'], .04)
box('k_kick', KX + .06, -1.6, W, 2.55, 0, .1, M['woodD'], .01, 1)
box('k_counter', KX - .05, -1.65, W, 2.6, .88, .95, M['marble'], .03)
doors = [(-1.55, -.55), (-.5, .5), (.55, 1.05), (1.1, 2.0), (2.05, 2.5)]
for z0, z1 in doors:
    box('k_door', KX - .06, z0, KX, z1, .16, .82, M['cab'], .03)
    box('k_inset', KX - .08, z0 + .08, KX - .05, z1 - .08, .24, .74, M['cab'], .02)
    put_tube('k_pull', [(KX - .06, .72, (z0 + z1) / 2 - .12), (KX - .11, .72, (z0 + z1) / 2 - .12), (KX - .11, .72, (z0 + z1) / 2 + .12), (KX - .06, .72, (z0 + z1) / 2 + .12)], .012, M['gold'], 6)
# zellige-style backsplash, three colours
for a in range(int(4.2 / .2)):
    for b in range(3):
        z0 = -1.6 + a * .2
        box('splash', W - .04, z0 + .006, W, z0 + .194, .95 + b * .2 + .006, .95 + b * .2 + .194,
            [M['tileA'], M['tileB'], M['tileC']][(a * 2 + b * 3) % 5 % 3], .01, 1)
# upper cabinets and an open shelf with jars
box('k_upper', W - .38, -1.6, W, .5, 1.62, 2.5, M['white'], .03)
for z0, z1 in ((-1.55, -.55), (-.5, .45)):
    box('k_udoor', W - .42, z0, W - .37, z1, 1.66, 2.46, M['cab'], .03)
    ball('k_uknob', W - .44, 1.72, z1 - .1, .03, M['gold'], seg=8)
box('k_ushelf', W - .3, 1.95, W, 2.55, 1.85, 1.9, M['woodL'], .01, 1)
for k, mm in enumerate(('tileC', 'tileA', 'pilP')):
    z = 2.05 + k * .17
    put_lathe('jar', [(0, 0), (.06, 0), (.065, .02), (.065, .16), (.05, .17), (0, .17)], M['potW'], (W - .15, 1.9, z), 14)
    put_lathe('jar_lid', [(0, 0), (.062, 0), (.062, .03), (.02, .04), (.02, .06), (0, .06)], M[mm], (W - .15, 2.07, z), 14)
# a sink with a gooseneck tap
for a, b, c, d in ((KX + .05, W - .1, -.05, .05), (KX + .05, W - .1, .95, 1.05), (KX + .05, KX + .15, .05, .95), (W - .2, W - .1, .05, .95)):
    box('sink_rim', a, c, b, d, .93, .97, M['steel'], .015, 2)
box('sink_in', KX + .15, .05, W - .2, .95, .9, .91, M['steel'], .01, 1)
put_lathe('plug', [(0, 0), (.035, 0), (.03, .006), (0, .006)], M['black'], (5.17, .91, .5), 12)
put_lathe('tap_base', [(0, 0), (.045, 0), (.04, .05), (.028, .06), (0, .06)], M['steel'], (W - .12, .95, .5), 14)
put_tube('tap', [(W - .12, 1.0, .5)] + [(W - .12 - .13 + .13 * cos(t), 1.25 + .13 * sin(t), .5) for t in [i / 8 * pi for i in range(9)]] + [(W - .38, 1.15, .5)], .02, M['steel'], 8)
# hob, a hood, a kettle and a pan
box('hob', KX + .1, 1.2, W - .1, 1.95, .95, .975, M['black'], .02)
for x in (5.02, 5.3):
    for z in (1.38, 1.77):
        put_lathe('burner', [(0, 0), (.1, 0), (.1, .01), (.07, .018), (.04, .012), (0, .018)], M['steel'], (x, .975, z), 16)
put_lathe('hood', [(.45, 0), (.45, .06), (.14, .45), (.14, 1.0), (0, 1.0)], M['steel'], (W - .2, 1.85, 1.575), 4, yaw=pi / 4)
def kettle(x, y, z):
    put_lathe('kettle', [(0, 0), (.12, 0), (.15, .03), (.16, .1), (.14, .18), (.09, .22), (.07, .23), (0, .23)], M['red'], (x, y, z), 22)
    put_lathe('kettle_lid', [(0, 0), (.07, 0), (.055, .02), (.02, .03), (.025, .06), (0, .065)], M['red'], (x, y + .23, z), 14)
    put_tube('kettle_spout', [(x - .13, y + .07, z), (x - .2, y + .14, z), (x - .25, y + .21, z)], [.035, .025, .018], M['red'], 10)
    put_tube('kettle_h', [(x, y + .21, z - .08)] + [(x, y + .21 + .11 * sin(a), z - .08 + .16 * (1 - cos(a)) / 2) for a in [i / 8 * pi for i in range(1, 8)]] + [(x, y + .21, z + .08)], .018, M['black'], 8)
kettle(5.3, .975, 1.38)
put_lathe('pan', [(0, 0), (.15, 0), (.16, .01), (.17, .05), (.15, .05), (0, .012)], M['black'], (5.02, .975, 1.77), 22)
put_tube('pan_h', [(5.02 - .16, 1.01, 1.77), (5.02 - .4, 1.04, 1.77)], .015, M['woodD'], 6)
# coffee machine, a fruit bowl, herbs and a chopping board
box('cm_body', 5.05, -1.4, 5.4, -1.05, .95, 1.35, M['red'], .05)
box('cm_drip', 4.98, -1.36, 5.1, -1.09, .95, 1.0, M['black'], .02)
put_lathe('cm_cup', [(0, 0), (.03, 0), (.04, .06), (0, .06)], M['white'], (5.04, 1.0, -1.225), 12)
box('board', 4.95, -.45, 5.35, -.15, .95, .975, M['woodL'], .02)
for k in range(3):
    put_lathe('herb_pot', [(0, 0), (.06, 0), (.07, .1), (.075, .12), (0, .12)], M['tileC'], (5.3, .95, -.85 + k * .18), 12)
    for q in range(7):
        put_leaf('herb', M['leaf' if q % 2 else 'leafY'], (5.3, 1.05 + (q % 3) * .03, -.85 + k * .18), q * 2.4, .9 - (q % 3) * .25, .12, .07, curl=.3, n=4, mw=2)
# the fridge: rounded retro, magnets, a heart and two little polaroids
box('fridge', 4.75, 2.65, W, 3.8, .04, 2.15, M['fridge'], .16, 4)
box('fridge_gap', 4.73, 2.7, 4.77, 3.75, 1.38, 1.42, M['woodD'], .01, 1)
for y0, y1 in ((.55, 1.25), (1.55, 1.95)):
    put_tube('fridge_h', [(4.75, y0, 2.78), (4.68, y0 + .02, 2.78), (4.68, y1 - .02, 2.78), (4.75, y1, 2.78)], .02, M['steel'], 8)
V, F = extrude2d(heart_pts(.07), .025)
mk('magnet', xf(V, (4.73, 1.7, 3.3), yaw=-pi / 2), F, M['red'])
for k, (y, z, mm) in enumerate(((1.0, 3.05, 'skyP'), (.95, 3.4, 'pilY'))):
    box('polaroid', 4.73, z - .1, 4.745, z + .1, y - .12, y + .12, M['white'], .005, 1)
    box('polaroid_pic', 4.725, z - .08, 4.73, z + .08, y - .06, y + .1, M[mm], 0)
    ball('pin', 4.72, y + .11, z, .02, M['bookG' if k else 'bookB'], (.5, 1, 1), 6)
# the island with three stools
box('isl_body', 2.65, -.6, 3.5, 1.6, .08, .88, M['cab'], .04)
box('isl_kick', 2.7, -.55, 3.45, 1.55, 0, .08, M['woodD'], .01, 1)
box('isl_top', 2.35, -.68, 3.58, 1.68, .88, .96, M['marble'], .03)
for z0 in (-.55, .15, .85):
    box('isl_panel', 3.5, z0 + .04, 3.53, z0 + .66, .16, .82, M['cab'], .02)
for z in (-.25, .5, 1.25):
    put_lathe('stool_seat', [(0, 0), (.19, 0), (.2, .03), (.19, .07), (.15, .08), (0, .08)], M['woodL'], (2.0, .66, z), 22)
    put_cushion('stool_pad', M['pilP'], (2.0, .76, z), .34, .05, .34, pinch=.3, round_=.6)
    for k in range(4):
        a = k / 4 * 2 * pi + pi / 4
        put_tube('stool_leg', [(2.0 + cos(a) * .12, .66, z + sin(a) * .12), (2.0 + cos(a) * .2, 0, z + sin(a) * .2)], .018, M['black'], 6)
    put_tube('stool_ring', [(2.0 + cos(t) * .16, .28, z + sin(t) * .16) for t in [i / 16 * 2 * pi for i in range(17)]], .01, M['gold'], 4, False)
put_lathe('fbowl', [(0, 0), (.07, 0), (.08, .02), (.18, .09), (.2, .12), (.18, .12), (.15, .09), (0, .035)], M['tileA'], (3.0, .96, -.15), 24)


def apple(x, y, z, r=.065, m='red'):
    prof = []
    for i in range(13):
        a = i / 12 * pi
        prof.append((r * sin(a) * (1 + .1 * sin(a)), -r * cos(a) * .92))
    prof[0] = (0, -r * .9)
    prof[-1] = (0, r * .62)
    put_lathe('apple', prof, M[m], (x, y, z), 14)
    put_tube('apple_stem', [(x, y + r * .6, z), (x + .01, y + r * 1.1, z)], .006, M['woodD'], 4)


def orange(x, y, z, r=.07):
    put_lathe('orange', [(r * sin(a), -r * cos(a) * .9) for a in [i / 12 * pi for i in range(13)]], M['pilO'], (x, y, z), 14)
    put_leaf('orange_leaf', M['leaf'], (x, y + r * .88, z), .5, .3, .06, .035, curl=.2, n=4, mw=2)


apple(2.95, 1.07, -.2)
apple(3.07, 1.07, -.08, m='leafY')
orange(3.02, 1.12, -.2)
orange(2.92, 1.06, -.05)
put_lathe('isl_vase', [(0, 0), (.05, 0), (.07, .05), (.07, .12), (.035, .2), (.045, .23), (0, .22)], M['potW'], (3.0, .96, 1.1), 16)
for k in range(5):
    a = k * 2.399
    tulip((3.0, 1.08, 1.1), (3.0 + cos(a) * .08, 1.32 + (k % 2) * .05, 1.1 + sin(a) * .07), M[['pilP', 'red', 'pilY'][k % 3]])
# pendant lights over the island
for z in (-.1, 1.0):
    put_tube('cord', [(3.0, H, z), (3.0, 2.15, z)], .01, M['black'], 6)
    put_lathe('pendant', [(0, 0), (.03, 0), (.1, -.02), (.16, -.07), (.19, -.14), (.2, -.2), (.19, -.21), (.15, -.12), (.08, -.05), (.02, -.03)], M['rattan'], (3.0, 2.15, z), 28)
    ball('bulb', 3.0, 1.98, z, .06, M['lamp'], seg=10)
# a little round dining table for two by the window
put_lathe('dt', [(0, 0), (.25, 0), (.08, .05), (.05, .7), (.38, .72), (.4, .76), (0, .77)], M['white'], (4.4, 0, -2.9), 30)
for x, yaw in ((3.75, pi / 2), (5.05, -pi / 2)):
    put_lathe('dchair_seat', [(0, 0), (.22, 0), (.23, .04), (0, .05)], M['woodL'], (x, .44, -2.9), 20)
    put_cushion('dchair_pad', M['pilY'], (x, .51, -2.9), .38, .05, .38, pinch=.3, round_=.6)
    for k in range(4):
        a = k / 4 * 2 * pi + pi / 4
        put_tube('dchair_leg', [(x + cos(a) * .14, .44, -2.9 + sin(a) * .14), (x + cos(a) * .19, 0, -2.9 + sin(a) * .19)], .017, M['wood'], 6)
    bx = x + (-.2 if x < 4.4 else .2)
    put_tube('dchair_back', [(bx + .0, .48, -3.1), (bx + (-.04 if x < 4.4 else .04), .95, -3.1), (bx + (-.05 if x < 4.4 else .05), .98, -2.9),
                             (bx + (-.04 if x < 4.4 else .04), .95, -2.7), (bx, .48, -2.7)], .022, M['wood'], 6, False)
for dz, mm in ((-.12, 'pilP'), (.12, 'tileA')):
    put_lathe('cup', [(0, 0), (.035, 0), (.045, .07), (.04, .07), (0, .01)], M[mm], (4.4 + dz * 1.5, .77, -2.9 + dz), 12)
    put_lathe('saucer', [(0, 0), (.07, 0), (.075, .01), (0, .008)], M['white'], (4.4 + dz * 1.5, .77, -2.9 + dz), 16)
put_lathe('dt_bud', [(0, 0), (.03, 0), (.04, .04), (.015, .12), (.02, .14), (0, .14)], M['bowl'], (4.4, .77, -2.75), 12)
tulip((4.4, .85, -2.75), (4.42, 1.05, -2.74), M['pilP'])

# ---------------- Tiger's things ----------------
# the cat tree by the window: carpeted base, sisal posts, a barrel cubby, a top bed, a dangling pompom
TX, TZ = -4.75, -3.2
box('ct_base', TX - .45, TZ - .45, TX + .45, TZ + .45, 0, .08, M['carpet'], .04)


def sisal(x0, z0, y0, y1, r=.07):
    n = int((y1 - y0) / .03)
    put_tube('sisal', [(x0, y0 + (y1 - y0) * i / n, z0) for i in range(n + 1)], [r * (1 + .1 * abs(sin(i * 1.7))) for i in range(n + 1)], M['sisal'], 10)


sisal(TX - .27, TZ - .27, .08, 1.62)
sisal(TX + .3, TZ - .2, .08, 1.0, .06)
sisal(TX - .2, TZ + .3, .08, 1.0, .06)
put_lathe('ct_cubby', [(0, -.26), (.26, -.26), (.28, -.23), (.28, .23), (.26, .26), (0, .26)], M['carpet'], (TX + .12, .36, TZ + .12), 24, pitch=pi / 2, yaw=pi / 4)
put_lathe('ct_hole', [(0, 0), (.17, 0), (.18, .005), (0, .006)], M['woodD'], (TX + .12 + .19, .36, TZ + .12 + .19), 22, pitch=pi / 2, yaw=pi / 4)
put_lathe('ct_plat1', [(0, 0), (.36, 0), (.38, .03), (.36, .06), (0, .06)], M['carpet'], (TX + .08, 1.0, TZ + .08), 26)
put_lathe('ct_bed', [(0, 0), (.24, 0), (.3, .04), (.32, .13), (.28, .14), (.22, .05), (0, .04)], M['carpet'], (TX - .22, 1.62, TZ - .22), 26)
put_cushion('ct_bed_pad', M['pilP'], (TX - .22, 1.69, TZ - .22), .4, .06, .4, pinch=.4, round_=.7)
put_tube('ct_string', [(TX + .42, 1.0, TZ + .2), (TX + .44, .75, TZ + .2)], .004, M['black'], 4)
for k in range(10):  # a fluffy pompom: little tufts in a ball
    a, b = k * 2.399, (k / 10 - .5) * pi
    put_leaf('pompom', M['yarn'], (TX + .44, .72, TZ + .2), a, b * 1.2, .06, .03, curl=0, fold=.2, n=3, mw=1)
# Tiger's donut bed in the sun by the window
put_lathe('cat_bed', [(0, 0), (.36, 0), (.42, .04), (.46, .14), (.42, .24), (.34, .26), (.27, .2), (.25, .1), (0, .08)], M['pilP'], (-1.3, 0, -2.6), 30)
put_cushion('cat_bed_pad', M['pilC'], (-1.3, .1, -2.6), .5, .08, .5, pinch=.4, round_=.75)
# a ball of yarn with a loose thread, a toy mouse, a feather wand
YX, YZ = -2.0, -1.65
ball('yarn', YX, .12, YZ, .1, M['yarn'], seg=14)
for k in range(7):
    a = k * .45
    put_tube('yarn_wrap', [(YX + .103 * cos(t) * cos(a), .12 + .103 * sin(t), YZ + .103 * cos(t) * sin(a)) for t in [i / 18 * 2 * pi for i in range(19)]], .008, M['yarn'], 4, False)
put_tube('yarn_thread', [(YX + .08, .05, YZ + .06), (YX + .3, .01, YZ + .2), (YX + .6, .01, YZ + .1), (YX + .8, .01, YZ + .35)], .007, M['yarn'], 4, False)
MX, MZ = .8, .35
put_lathe('toy_mouse', [(0, 0), (.04, .02), (.05, .06), (.04, .1), (.02, .13), (0, .14)], M['mouse'], (MX, .045, MZ), 12, pitch=pi / 2, yaw=.6)
for s in (-1, 1):
    put_lathe('mouse_ear', [(0, 0), (.025, 0), (.025, .006), (0, .008)], M['pink'], (MX + .07 * sin(.6) + s * .02 * cos(.6), .085, MZ + .07 * cos(.6) - s * .02 * sin(.6)), 10, pitch=pi / 2 - .3, yaw=.6)
put_tube('mouse_tail', [(MX - .04 * sin(.6), .03, MZ - .04 * cos(.6)), (MX - .12 * sin(.6) + .03, .01, MZ - .12 * cos(.6)), (MX - .18 * sin(.6) - .02, .01, MZ - .2 * cos(.6))], .005, M['pink'], 4, False)
put_tube('wand', [(-1.38, 0, .78), (-1.4, .9, .82)], .008, M['woodL'], 5)
put_tube('wand_string', [(-1.4, .9, .82), (-1.3, .75, .7), (-1.25, .55, .62)], .003, M['black'], 3, False)
for k in range(4):
    put_leaf('feather', M[['bookV', 'pilY', 'tileA', 'pilP'][k]], (-1.25, .55, .62), k * 1.6, -.9, .14, .04, curl=.1, fold=.2, n=5, mw=1)
# his feeding corner by the fridge: a fish mat with his name, food and water
V, F = extrude2d([(cos(t) * .45, sin(t) * .25) for t in [i / 24 * 2 * pi for i in range(24)]], .015)
mk('tg_mat', xf(V, (4.0, .008, 3.55), pitch=pi / 2), F, M['tileA'])
V, F = extrude2d([(.4, 0), (.62, .18), (.62, -.18)], .015)
mk('tg_mat_tail', xf(V, (4.0, .008, 3.55), pitch=pi / 2), F, M['tileA'])
for xx, m in ((3.8, 'pilY'), (4.15, 'bowl')):
    put_lathe('tg_bowl', [(0, 0), (.1, 0), (.12, .02), (.14, .07), (.12, .08), (.1, .03), (0, .03)], M[m], (xx, .015, 3.5), 20)
for k in range(5):
    ball('kibble', 3.8 + (k % 3 - 1) * .035, .06, 3.5 + (k // 3 - .5) * .04, .02, M['woodD'], seg=6)
put_lathe('water', [(0, 0), (.11, 0), (0, .001)], M['sea'], (4.15, .06, 3.5), 16)
t = text('TIGER', 4.0, .018, 3.72, .08, M['white'], name='tg_name')
t.rotation_euler = (0, 0, 0)

# ---------------- the entry: a doormat, a bench, hooks, a bag ----------------
box('doormat', -.6, 3.25, .6, 3.85, 0, .02, M['sisal'], .02, 1)
text('hi!', 0, .022, 3.55, .22, M['woodD'], name='mat_txt').rotation_euler = (0, 0, pi)
box('bench_top', 1.0, 3.55, 2.2, 3.95, .42, .48, M['woodL'], .03)
for x in (1.05, 2.15):
    box('bench_leg', x - .04, 3.58, x + .04, 3.92, 0, .42, M['woodD'], .02)
put_cushion('bench_pad', M['pilY'], (1.6, .52, 3.75), 1.1, .08, .36, pinch=.3, round_=.6)
box('hook_rail', .9, 3.94, 2.3, 4.0, 1.6, 1.72, M['woodL'], .02)
for k in range(4):
    x = 1.05 + k * .38
    put_tube('hook', [(x, 1.66, 3.94), (x, 1.66, 3.84), (x, 1.72, 3.82)], .012, M['gold'], 5)
put_cushion('tote', M['tileA'], (1.43, 1.32, 3.86), .38, .08, .4, pitch=pi / 2, pinch=.3, round_=.4)
put_tube('tote_h', [(1.33, 1.5, 3.86), (1.43, 1.68, 3.84), (1.53, 1.5, 3.86)], .012, M['tileA'], 5, False)
put_tube('scarf', [(2.19, 1.7, 3.84), (2.17, 1.4, 3.8), (2.2, 1.1, 3.82)], .045, M['pilP'], 8)
put_tube('scarf2', [(2.2, 1.7, 3.84), (2.25, 1.35, 3.85), (2.24, 1.0, 3.86)], .04, M['pilP'], 8)
# a wall clock over the kitchen door side of the front wall (inside face), and the flat number plaque
CX, CY, CZ = 3.3, 2.35, D1 - .02
fw2 = []
fw2.append(put_lathe('clock', [(0, 0), (.3, 0), (.32, .03), (.31, .07), (.27, .075), (.26, .05), (0, .05)], M['tileA'], (CX, CY, CZ), 32, pitch=-pi / 2))
fw2.append(put_lathe('clock_face', [(0, 0), (.26, 0), (0, .001)], M['white'], (CX, CY, CZ - .052), 32, pitch=-pi / 2))
for k in range(12):
    a = k / 12 * 2 * pi
    fw2.append(put_tube('tick', [(CX + sin(a) * .19, CY + cos(a) * .19, CZ - .06), (CX + sin(a) * .23, CY + cos(a) * .23, CZ - .06)], .01 if k % 3 else .016, M['black'], 4))
fw2.append(text('1701', 0, 2.47, D1 - .03, .14, M['gold'], yaw=pi, name='plaque'))
for o in fw2:
    o['front'] = 1

# ---------------- the city below: Downtown from the 17th floor ----------------
# (the floor of the flat is ~55 m up; the city ground is at y = -55). Towers have proper shapes (setbacks, crowns,
# round and twisting ones, the Burj Khalifa) and window bands in their own material (tw_win), which the game lights at night.
GY = -55.0
CITY = []


def cmk(name, V, F, m):
    o = mk(name, V, F, m, smooth=True)  # smooth: shared vertices keep the file small; the towers read as soft and rounded
    CITY.append(o)
    return o


def cbox(V, F, x0, x1, y0, y1, z0, z1):
    b = len(V)
    V += [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]
    F += [(b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7), (b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)]


def rbox_ring(w, d, r, n=2):
    """a rounded-rectangle outline (local x,z) for towers"""
    P = []
    for cx, cz, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, pi / 2), (-w / 2 + r, -d / 2 + r, pi), (w / 2 - r, -d / 2 + r, 3 * pi / 2)):
        for k in range(n + 1):
            a = a0 + k / n * pi / 2
            P.append((cx + r * cos(a), cz + r * sin(a)))
    return P


def prism(V, F, ring, y0, y1, pos, yaw=0.0, s0=1.0, s1=1.0, cap=True):
    """extrude a ring (local x,z) from y0 to y1, scaled s0 -> s1 (a taper), placed at pos, turned by yaw"""
    b = len(V)
    n = len(ring)
    for y, s in ((y0, s0), (y1, s1)):
        for x, z in ring:
            X, Z = x * s * cos(yaw) + z * s * sin(yaw), -x * s * sin(yaw) + z * s * cos(yaw)
            V.append((pos[0] + X, y, pos[2] + Z))
    for i in range(n):
        j = (i + 1) % n
        F.append((b + i, b + j, b + n + j, b + n + i))
    if cap:
        F.append(tuple(b + n + i for i in range(n))[::-1])


def tower(x, z, w, d, h, kind, body, yaw=0.0):
    V, F = [], []
    WA, WB = ([], []), ([], [])
    pick = lambda: WA if random.random() < .55 else WB
    r = min(w, d) * .2
    if kind == 'slab':  # two or three setbacks and a crown
        tiers = [(0, h * .62, 1.0), (h * .62, h * .88, .8), (h * .88, h, .6)]
        for (y0, y1, s) in tiers:
            ring = rbox_ring(w * s, d * s, r * s)
            prism(V, F, ring, GY + y0, GY + y1, (x, 0, z), yaw)
            y = y0 + 3
            while y < y1 - 2:
                prism(*pick(), rbox_ring(w * s + .5, d * s + .5, r * s + .25, 1), GY + y, GY + y + 2.2, (x, 0, z), yaw, cap=False)
                y += 8
        prism(V, F, rbox_ring(w * .3, d * .3, r * .3), GY + h, GY + h + h * .06, (x, 0, z), yaw, 1, .4)
    elif kind == 'round':  # a cylinder tower with a tapering crown and a spire
        ring = [(w / 2 * cos(a), w / 2 * sin(a)) for a in [k / 12 * 2 * pi for k in range(12)]]
        prism(V, F, ring, GY, GY + h, (x, 0, z), cap=False)
        prism(V, F, ring, GY + h, GY + h * 1.1, (x, 0, z), 0, 1, .55)
        y = 3
        while y < h - 2:
            prism(*pick(), [(p[0] * 1.03, p[1] * 1.03) for p in ring], GY + y, GY + y + 2.2, (x, 0, z), cap=False)
            y += 8
        prism(V, F, [(1.0 * cos(a), 1.0 * sin(a)) for a in [k / 6 * 2 * pi for k in range(6)]], GY + h * 1.1, GY + h * 1.3, (x, 0, z), 0, 1, .1)
    elif kind == 'twist':  # turning floor plates (a twisting tower)
        n = int(h / 8)
        for k in range(n):
            y0 = k * h / n
            a = yaw + k / n * pi / 2
            prism(V, F, rbox_ring(w, d, r), GY + y0, GY + y0 + h / n * .78, (x, 0, z), a)
            prism(*pick(), rbox_ring(w * .94, d * .94, r * .94, 1), GY + y0 + h / n * .78, GY + y0 + h / n, (x, 0, z), a, cap=False)
    elif kind == 'stone':  # the sandstone Residences: arched balconies as bands, a little dome-ish roof
        prism(V, F, rbox_ring(w, d, r * .4), GY, GY + h, (x, 0, z), yaw)
        y = 4
        while y < h - 2:
            prism(*pick(), rbox_ring(w + .4, d + .4, r * .4 + .2, 1), GY + y, GY + y + 1.2, (x, 0, z), yaw, cap=False)
            y += 3.4
        prism(V, F, rbox_ring(w * .7, d * .7, r * .3), GY + h, GY + h + 4, (x, 0, z), yaw, 1, .8)
        prism(V, F, rbox_ring(w * .55, d * .55, r * .3), GY + h + 4, GY + h + 7, (x, 0, z), yaw, 1, .2)
    cmk('tower', V, F, body)
    for (bv, bf), m in ((WA, M['cwin']), (WB, M['cwin2'])):  # about half the bands light up at night
        if bf:
            cmk('tower_win', bv, bf, m)


random.seed(5)
spots = []
for k in range(40):
    for _ in range(40):
        ang = random.uniform(-1.15, 1.15)
        dist = random.uniform(160, 1400) if k > 6 else random.uniform(260, 600)
        x, z = sin(ang) * dist, -cos(ang) * dist
        if abs(x + 150) < 200 and z < -1250:
            continue  # leave room round the Burj and the lake
        if all(math.hypot(x - a, z - b) > 55 for a, b in spots):
            break
    spots.append((x, z))
    dist = math.hypot(x, z)
    kind = random.choice(('slab', 'slab', 'round', 'twist', 'slab'))
    h = random.uniform(70, 230) * (1.2 if dist > 600 else 1.0)
    body = random.choice((M['tGlass'], M['tGlass'], M['tGlassG'], M['tSilver'], M['tWhite']))
    tower(x, z, random.uniform(18, 32), random.uniform(18, 32), h, kind, body, random.uniform(0, pi))
# the Residences round the flat: sandstone, lower, close by
for x, z, h in ((-75, -95, 62), (90, -120, 70), (-20, -190, 58), (160, -60, 50), (-170, -70, 55), (40, -260, 66)):
    tower(x, z, 26, 22, h, 'stone', M['tStone'], random.uniform(-.3, .3))
# the Burj Khalifa: three wings stepping back in a spiral round a core, then the spire
BX, BZ, BH = -110, -1150, 540
V, F = [], []
n = 24
for k in range(n):
    y0, y1 = k * BH * .82 / n, (k + 1) * BH * .82 / n
    core = 11 * (1 - k / n * .6)
    prism(V, F, [(core * cos(a), core * sin(a)) for a in [q / 12 * 2 * pi for q in range(12)]], GY + y0, GY + y1, (BX, 0, BZ))
    for wing in range(3):
        L = 44 * (1 - (k + wing / 3) / n) ** .9
        if L < 3:
            continue
        a = wing * 2 * pi / 3 + .3
        cx, cz = BX + cos(a) * L / 2, BZ + sin(a) * L / 2
        prism(V, F, rbox_ring(L, 14 * (1 - k / n * .5), 4.5), GY + y0, GY + y1, (cx, 0, cz), -a)
prism(V, F, [(2.5 * cos(a), 2.5 * sin(a)) for a in [q / 10 * 2 * pi for q in range(10)]], GY + BH * .82, GY + BH, (BX, 0, BZ), 0, 1, .15)
cmk('burj', V, F, M['tSilver'])
WV, WF = [], []
for k in range(0, n, 1):
    y = k * BH * .82 / n + BH * .82 / n * .6
    prism(WV, WF, [(11.8 * (1 - k / n * .6) * cos(a), 11.8 * (1 - k / n * .6) * sin(a)) for a in [q / 12 * 2 * pi for q in range(12)]], GY + y, GY + y + 3, (BX, 0, BZ), cap=False)
cmk('burj_win', WV, WF, M['cwin'])
V, F = [], []
prism(V, F, [(1.6 * cos(a), 1.6 * sin(a)) for a in [q / 8 * 2 * pi for q in range(8)]], GY + BH - 6, GY + BH + 2, (BX, 0, BZ), 0, 1, .3)
cmk('burj_beacon', V, F, M['burjL'])
# the ground: sand-coloured city, a grid of roads, parks, low blocks, and the lake with the fountain
V, F = [], []
cbox(V, F, -3500, 3500, GY - 1, GY, -4000, 200)
cmk('ground', V, F, M['ground'])
V, F = [], []
for k in range(-12, 13):
    cbox(V, F, k * 220 - 7, k * 220 + 7, GY, GY + .2, -4000, 200)
for k in range(0, 18):
    cbox(V, F, -3500, 3500, GY, GY + .2, -k * 230 - 120 - 7, -k * 230 - 120 + 7)
cmk('roads', V, F, M['road'])
V, F, V2, F2, V3, F3 = [], [], [], [], [], []
random.seed(9)
for k in range(260):
    x, z = random.uniform(-2400, 2400), random.uniform(-3200, -60)
    if math.hypot(x, z) < 70 or (abs(x - BX) < 330 and abs(z - BZ + 230) < 260):
        continue
    w, d = random.uniform(25, 70), random.uniform(25, 70)
    if random.random() < .25:
        cbox(V3, F3, x - w, x + w, GY + .1, GY + .3, z - d, z + d)  # a park
    else:
        cbox(V if k % 2 else V2, F if k % 2 else F2, x - w / 2, x + w / 2, GY, GY + random.uniform(6, 22), z - d / 2, z + d / 2)
cmk('low', V, F, M['lowA'])
cmk('low2', V2, F2, M['lowB'])
cmk('parks', V3, F3, M['park'])
V, F = [], []
ring = [(260 * cos(a), 110 * sin(a) + 25 * sin(3 * a)) for a in [q / 40 * 2 * pi for q in range(40)]]
prism(V, F, ring, GY + .05, GY + .35, (BX + 40, 0, BZ + 230))
cmk('lake', V, F, M['lake'])
V, F = [], []
for k in range(24):  # the fountain: a ring of white jets in the lake
    a = k / 24 * 2 * pi
    px, pz = BX + 40 + cos(a) * 120, BZ + 230 + sin(a) * 40
    prism(V, F, [(1.2 * cos(q), 1.2 * sin(q)) for q in [i / 6 * 2 * pi for i in range(6)]], GY + .3, GY + 18 + 10 * (k % 3), (px, 0, pz), 0, 1, .2)
cmk('fountain', V, F, M['tWhite'])

# ---------------- light: afternoon sun through the window wall, sky-blue fill, warm lamps; or night ----------------
if NIGHT:
    M['cwin'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.0
    M['burjL'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 6.0
ld = bpy.data.lights.new('hm_sun', 'SUN')
ld.energy = .3 if NIGHT else 6.0
ld.color = (.6, .7, 1) if NIGHT else (1, .9, .76)
ld.angle = math.radians(3)
sun = bpy.data.objects.new('hm_sun', ld)
col.objects.link(sun)
d = (G(.45, -.55, 1) - G(0, 0, 0)).normalized()
sun.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
ld2 = bpy.data.lights.new('hm_fill', 'AREA')
ld2.energy = 60 if NIGHT else 220
ld2.size = 9
ld2.color = (1, .94, .86)
fill = bpy.data.objects.new('hm_fill', ld2)
col.objects.link(fill)
fill.location = G(0, H - .1, 0)
for x, y, z, e in ((-1.9, 1.85, 1.0, 40), (-4.15, 1.15, 2.25, 25), (3.0, 1.9, .45, 50), (5.0, .4, -5.2, 15)):
    lp = bpy.data.lights.new('hm_lampL', 'POINT')
    lp.energy = e * (2.2 if NIGHT else 1)
    lp.color = (1, .8, .55)
    lp.shadow_soft_size = .2
    lo = bpy.data.objects.new('hm_lampL', lp)
    col.objects.link(lo)
    lo.location = G(x, y, z)
w = bpy.data.worlds.get('hm_world') or bpy.data.worlds.new('hm_world')
sc.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
bgn.inputs[0].default_value = lin((20, 26, 60)) if NIGHT else lin((140, 196, 255))
bgn.inputs[1].default_value = .5 if NIGHT else .55
sc.render.engine = 'BLENDER_EEVEE'
for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('gtao_distance', 1.0),
                  ('use_fast_gi', True), ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('taa_render_samples', 32)):
    try:
        setattr(sc.eevee, attr, val)
    except Exception:
        pass
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = 0
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, 100
sc.render.use_compositing = False
sc.render.film_transparent = False
cam_d = bpy.data.cameras.get('hm_cam') or bpy.data.cameras.new('hm_cam')
cam_d.clip_end = 6000
meshes = [o for o in col.objects if o.type == 'MESH']


def join_by_material(objs, key):
    """apply modifiers and merge objects into one mesh per key (data API only: fast, no operators)"""
    dg = bpy.context.evaluated_depsgraph_get()
    groups = {}
    for o in objs:
        groups.setdefault(key(o), []).append(o)
    out = []
    for k, lst in groups.items():
        bm = bmesh.new()
        nrm = []
        for o in lst:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.transform(o.matrix_world)
            nrm += [tuple(n.vector) for n in me.corner_normals]  # keep the shading (hardened bevels, flat faces)
            bm.from_mesh(me)
            ev.to_mesh_clear()
        old = bpy.data.meshes.get(k)
        if old and old.users == 0:
            bpy.data.meshes.remove(old)
        me = bpy.data.meshes.new(k)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        if len(nrm) == len(me.loops):
            me.normals_split_custom_set(nrm)
        me.materials.append(lst[0].data.materials[0])
        for o in lst:
            bpy.data.objects.remove(o, do_unlink=True)
        ob = bpy.data.objects.new(k, me)
        col.objects.link(ob)
        ob.name = k
        out.append(ob)
    return out


if globals().get('EXPORT'):
    # apply the bevels, then join everything that shares a material (few draw calls for the phone); the front wall
    # pieces stay apart as 'hm_front' so the game can hide them when the camera is behind them
    for o in meshes:
        o.data.materials[0]  # every mesh has one material
    joined = join_by_material(meshes, lambda o: 'hm_front' if o.get('front') else o.data.materials[0].name)
    bpy.ops.object.select_all(action='DESELECT')
    for o in joined:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True,
                              export_apply=True, export_yup=True, export_animations=False, export_lights=False)
    result = {'export': EXPORT, 'bytes': os.path.getsize(EXPORT), 'objects': len(joined),
              'tris': sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in joined)}
else:
    cam = bpy.data.objects.new('hm_cam', cam_d)
    cam_d.lens = globals().get('LENS', 22)
    col.objects.link(cam)
    sc.camera = cam
    for o in meshes:
        if o.get('front'):
            o.visible_camera = False

    def shot(name, loc, target):
        cam.location = G(*loc)
        cam.rotation_euler = (G(*target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, name)
        bpy.ops.render.render(write_still=True)
    shots = globals().get('SHOTS', 'ab')
    tag = '_night' if NIGHT else ''
    for key, nm, loc, tgt in (('a', 1, (4.2, 2.9, 3.7), (-2.0, .7, -1.8)), ('b', 2, (0, 1.7, 3.6), (0, 1.3, -6)),
                              ('c', 3, (-.3, 1.5, -2.6), (-4.2, .6, 1.3)), ('d', 4, (.6, 1.8, -.8), (5.2, 1.0, 1.6)),
                              ('e', 5, (-2.4, 1.4, -.8), (-4.8, 1.0, -3.4)), ('f', 6, (1.9, 1.5, -2.2), (1.9, .8, -9)),
                              ('g', 7, (-4.2, 2.6, 3.6), (2.0, .8, -2.5)), ('h', 8, (2.4, 1.4, .6), (4.2, .3, 3.6))):
        if key in shots:
            shot('home_fn_%d%s.png' % (nm, tag), loc, tgt)
    result = {'ok': True, 'objects': len(meshes), 'faces': sum(len(o.data.polygons) for o in meshes)}
