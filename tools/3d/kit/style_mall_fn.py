# Yas Mall interior (LOC 'yas_mall_in', Baba's Card), style B ("Cartoon" in the game): a shiny cartoon mall.
# Polished terrazzo floor with inlays, fourteen 3D shopfronts (glass fronts, framed doors, sign boxes with their names,
# little stocked shops behind the glass), a mezzanine with glass balustrades and upper shops, a glass barrel vault and an
# atrium dome, two escalators, a tiered fountain, indoor palms in big planters, kiosk carts and the till.
# Builds its own scene "style_mall" (nothing else in the file is touched). Helpers are the ones from
# style_mamahouse_fn.py. Run as is -> preview renders in kit/preview/ (SHOTS='ab'). Run with EXPORT=<path.glb> -> joins
# meshes by material and exports. GAME coordinates (G() -> Blender). The game's mall (mall_v18.js buildMall): concourse
# x -9..9, z 0..84; atrium x -13..13, z 84..112; walls 6.5 high in the old look. Collision stays the game's, plus the
# fountain and the escalators (tools/3d/v20/interiors_v20.js, YM_BLDS).
import bpy, bmesh, math, os, random
from math import sin, cos, pi
from mathutils import Vector, Matrix


random.seed(11)
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
OUT = os.path.join(KIT, 'preview')
os.makedirs(OUT, exist_ok=True)
SCN = 'style_mall'
sc = bpy.data.scenes.get(SCN)
if sc:
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    sc = bpy.data.scenes.new(SCN)
bpy.context.window.scene = sc
col = sc.collection
W, L, AW, AL = 9, 84, 13, 112


def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)


MATS = {}


def mat(name, rgb, rough=.5, coat=0.0, sheen=0.0, emit=0.0, spec=.45):
    key = 'ym_' + name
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


def box(name, x0, z0, x1, z1, y0, y1, m, bev=.05, seg=2):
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


def put_lathe(name, prof, m, pos, seg=18, **kw):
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
    m = mat(name, rgb, rough, spec=.9)
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Alpha'].default_value = alpha
    for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
        try:
            setattr(m, attr, val)
        except Exception:
            pass
    return m


def text(s, x, y, z, size, m, yaw=0.0, depth=.01, name='txt', flat=False):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = s
    cu.size = size
    cu.resolution_u = 2  # light letters (a phone has to draw them)
    cu.extrude = 0  # flat letters (they sit on sign boxes): far fewer triangles than extruded ones
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    ob = bpy.data.objects.new(name, cu)
    col.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    o = link(name, me, m)
    o.location = G(x, y, z)
    o.rotation_euler = (0 if flat else pi / 2, 0, yaw)
    return o


M = dict(
    tileA=mat('tileA', (252, 244, 230), .15, coat=.7), tileB=mat('tileB', (232, 204, 166), .15, coat=.7),
    inlay=mat('inlay', (40, 160, 170), .15, coat=.7), inlayG=mat('inlayG', (240, 190, 70), .2, coat=.6, spec=.8),
    white=mat('white', (252, 250, 246), .35, coat=.3), cream=mat('cream', (255, 240, 220), .5, coat=.2),
    gold=mat('gold', (240, 190, 70), .22, spec=.9), steel=mat('steel', (205, 212, 222), .2, spec=.9),
    frame=mat('frame', (60, 62, 76), .3, coat=.4), black=mat('black', (40, 40, 50), .35),
    glass=gmat('glass', (210, 236, 255), .14), sky=gmat('skyglass', (190, 230, 255), .1),
    rail=gmat('railglass', (200, 235, 250), .22),
    wood=mat('wood', (190, 128, 78), .5, coat=.3), woodL=mat('woodL', (236, 190, 130), .45, coat=.35), woodD=mat('woodD', (116, 72, 44), .5, coat=.3),
    marble=mat('marble', (250, 248, 244), .15, coat=.7), water=mat('water', (60, 180, 240), .05, coat=.9, spec=.8),
    foam=mat('foam', (235, 248, 255), .3, emit=.3), pot=mat('pot', (232, 118, 76), .45, coat=.3), potW=mat('potW', (250, 245, 236), .4, coat=.3),
    soil=mat('soil', (92, 60, 40), .9), trunk=mat('trunk', (176, 128, 80), .8), trunkD=mat('trunkD', (140, 98, 62), .8),
    leaf=mat('leaf', (60, 176, 80), .45, coat=.2), leafD=mat('leafD', (34, 134, 66), .45, coat=.2), leafY=mat('leafY', (150, 210, 70), .45, coat=.2),
    flowerP=mat('flowerP', (255, 90, 150), .5), flowerY=mat('flowerY', (255, 210, 50), .5), flowerW=mat('flowerW', (255, 255, 255), .5),
    lamp=mat('lamp', (255, 240, 200), .4, emit=3.0),
    s0=mat('s0', (255, 79, 147), .35, coat=.4), s1=mat('s1', (61, 139, 253), .35, coat=.4), s2=mat('s2', (46, 196, 182), .35, coat=.4),
    s3=mat('s3', (199, 125, 255), .35, coat=.4), s4=mat('s4', (255, 111, 97), .35, coat=.4), s5=mat('s5', (240, 160, 42), .35, coat=.4),
    s6=mat('s6', (58, 167, 109), .35, coat=.4),
    p0=mat('p0', (255, 214, 226), .7), p1=mat('p1', (214, 232, 255), .7), p2=mat('p2', (210, 246, 238), .7), p3=mat('p3', (236, 222, 255), .7),
    p4=mat('p4', (255, 226, 214), .7), p5=mat('p5', (255, 238, 204), .7), p6=mat('p6', (220, 244, 220), .7),
    fabric1=mat('fabric1', (255, 120, 160), .8, sheen=.6), fabric2=mat('fabric2', (80, 150, 240), .8, sheen=.6), fabric3=mat('fabric3', (255, 200, 60), .8, sheen=.6),
    fabric4=mat('fabric4', (40, 40, 56), .8, sheen=.6), fabric5=mat('fabric5', (60, 200, 170), .8, sheen=.6),
    red=mat('red', (236, 56, 70), .3, coat=.5),
)
SC = [M['s%d' % i] for i in range(7)]
PC = [M['p%d' % i] for i in range(7)]
FAB = [M['fabric1'], M['fabric2'], M['fabric3'], M['fabric5'], M['fabric4']]
SHOPS = ['Too Many Dresses', 'Shoes Shoes Shoes', 'Another Bag', 'Oud Mood', 'Sparkle', 'Just Looking', 'Size 38?', 'Karak & Co', 'Glow Up',
         'Tiny Expensive Things', 'Heels on Wheels', 'Abaya Avenue', 'Scarves, Mostly', 'Returns (Closed)']
UP = 5.4   # the mezzanine floor
TOP = 10.0  # where the vault starts
ROOF = []   # objects that cast no shadow in the game (roof, glass)

# ---------------- the floor: polished terrazzo tiles with a teal and gold inlay ----------------
T = 3.0
for a in range(int(2 * AW / T) + 1):
    for b in range(int(AL / T) + 1):
        x0, z0 = -AW + a * T, b * T
        x1, z1 = min(AW, x0 + T), min(AL, z0 + T)
        if x1 <= x0 or z1 <= z0:
            continue
        if z0 < L and (x1 <= -W or x0 >= W):
            continue
        box('tile', max(x0, -AW) + .01, z0 + .01, x1 - .01, z1 - .01, -.05, 0, M['tileA'] if (a + b) % 2 else M['tileB'], 0)
for s in (-1, 1):  # border strips along the shopfronts
    box('inlay', s * (W - .9) - .12, .5, s * (W - .9) + .12, L - .5, 0, .006, M['inlay'], 0)
for zc in (16, 44, 72):  # a teal ring under the planters and the fountain
    V, F = extrude2d([(cos(t) * 1.3, sin(t) * 1.3) for t in [i / 32 * 2 * pi for i in range(32)]], .006)
    mk('inlay_ring', xf(V, (0, .004, zc), pitch=pi / 2), F, M['inlay'])
    V, F = extrude2d([(cos(t) * 1.15, sin(t) * 1.15) for t in [i / 32 * 2 * pi for i in range(32)]], .006)
    mk('inlay_in', xf(V, (0, .006, zc), pitch=pi / 2), F, M['tileA'])
    V, F = extrude2d([(cos(t) * (1.9 if zc == 44 else 1.4), sin(t) * (1.9 if zc == 44 else 1.4)) for t in [i / 40 * 2 * pi for i in range(40)]], .006)
    mk('inlay_ring2', xf(V, (0, .002, zc), pitch=pi / 2), F, M['inlayG'])
for zc in (9, 23, 37, 51, 65, 79):  # gold diamonds in between
    V, F = extrude2d([(.9, 0), (0, .5), (-.9, 0), (0, -.5)], .006)
    mk('inlay_dia', xf(V, (0, .006, zc), pitch=pi / 2, yaw=pi / 2), F, M['inlayG'])
# a star in the atrium floor
V, F = extrude2d([((1.0 if k % 2 == 0 else .42) * 4 * cos(k / 16 * 2 * pi), (1.0 if k % 2 == 0 else .42) * 4 * sin(k / 16 * 2 * pi)) for k in range(16)], .006)
mk('atrium_star', xf(V, (0, .006, 97), pitch=pi / 2), F, M['inlayG'])
V, F = extrude2d([(cos(t) * 5, sin(t) * 5) for t in [i / 48 * 2 * pi for i in range(48)]], .005)
mk('atrium_ring', xf(V, (0, .003, 97), pitch=pi / 2), F, M['inlay'])


# ---------------- shopfronts ----------------
def dress_form(x, z, m, long=False, yaw=0.0):
    put_lathe('df_stand', [(0, 0), (.18, 0), (.18, .03), (.03, .05), (.02, .7), (0, .7)], M['gold'], (x, 0, z), 14)
    if long:  # an abaya: a long flowing gown with wide sleeves
        prof = [(0, .02), (.32, .02), (.3, .3), (.24, .8), (.18, 1.15), (.15, 1.35), (.2, 1.5), (.17, 1.62), (.07, 1.68), (.06, 1.74), (0, 1.74)]
    else:  # a party dress: fitted bodice, flared skirt
        prof = [(0, .55), (.36, .55), (.34, .62), (.24, .9), (.14, 1.12), (.15, 1.3), (.18, 1.45), (.15, 1.58), (.06, 1.64), (.05, 1.72), (0, 1.72)]
    put_lathe('dress', prof, m, (x, 0, z), 22, yaw=yaw)
    ball('df_neck', x, 1.78, z, .06, M['cream'], seg=8)


def handbag(x, y, z, m, s=1.0, yaw=0.0):
    V, F = cushion(.34 * s, .26 * s, .13 * s, pinch=.15, round_=.25, n=4)
    mk('bag', xf(V, (x, y + .13 * s, z), yaw=yaw), F, m)
    put_tube('bag_h', [xf([(.1 * s * cos(t), .26 * s + .13 * s * sin(t), 0)], (x, y, z), yaw=yaw)[0] for t in [i / 10 * pi for i in range(11)]], .012 * s, M['gold'], 5, False)
    put_lathe('bag_clasp', [(0, 0), (.02 * s, 0), (0, .01 * s)], M['gold'], xf([(0, .2 * s, .066 * s)], (x, y, z), yaw=yaw)[0], 8, pitch=pi / 2, yaw=yaw)


def heel(x, y, z, m, yaw=0.0):
    """a high-heeled shoe: a curved sole, a pointed toe cap, a heel spike"""
    V, F = extrude2d([(-.12, .1), (-.1, .1), (-.06, .05), (.0, .02), (.12, 0), (.14, .015), (.12, .03), (.02, .045), (-.06, .08), (-.1, .13), (-.13, .13)], .07)
    mk('shoe', xf(V, (x, y, z), yaw=yaw), F, m)
    put_tube('shoe_heel', [xf([(-.115, .1, 0)], (x, y, z), yaw=yaw)[0], xf([(-.12, 0, 0)], (x, y, z), yaw=yaw)[0]], .012, M['gold'], 6)


def bottle(x, y, z, m, s=1.0):
    put_lathe('bottle', [(0, 0), (.06 * s, 0), (.07 * s, .03 * s), (.07 * s, .12 * s), (.03 * s, .16 * s), (.02 * s, .19 * s), (0, .19 * s)], m, (x, y, z), 12)
    put_lathe('bottle_cap', [(0, 0), (.03 * s, 0), (.04 * s, .03 * s), (.02 * s, .06 * s), (0, .07 * s)], M['gold'], (x, y + .19 * s, z), 10)


def shop(i):
    s = -1 if i < 7 else 1
    k = i % 7
    zc = 6 + k * 12
    z0, z1 = zc - 5.5, zc + 5.5
    xw = s * W
    bg = SC[(k + (3 if s > 0 else 0)) % 7]
    pc = PC[(k + (3 if s > 0 else 0)) % 7]
    name = SHOPS[i]
    yaw = -s * pi / 2  # faces the concourse
    D = 3.2  # depth of the little shop behind the glass
    # the shop box: floor, back wall, side walls, ceiling (seen through the glass)
    box('shop_floor', min(xw, xw + s * D), z0, max(xw, xw + s * D), z1, -.04, .005, M['woodL'] if k % 2 else M['tileB'], 0)
    box('shop_back', min(xw + s * D, xw + s * (D + .2)), z0, max(xw + s * D, xw + s * (D + .2)), z1, 0, UP, pc, 0)
    for zz in (z0 - .2, z1):
        box('shop_side', min(xw, xw + s * D), zz, max(xw, xw + s * D), zz + .2, 0, UP, pc, 0)
    box('shop_ceil', min(xw, xw + s * D), z0, max(xw, xw + s * D), z1, 4.4, 4.5, M['white'], 0)
    for zz in (zc - 3, zc, zc + 3):
        put_lathe('shop_light', [(0, 0), (.18, 0), (0, .001)], M['lamp'], (xw + s * D / 2, 4.39, zz), 14, pitch=pi)
    # pilasters between shops, with gold caps
    for zz in (z0 - .25, z1 + .25):
        box('pilaster', xw - .35, zz - .25, xw + .35, zz + .25, 0, UP, M['white'], .06)
        box('pil_cap', xw - .42, zz - .32, xw + .42, zz + .32, 4.8, 5.0, M['gold'], .04)
        box('pil_base', xw - .42, zz - .32, xw + .42, zz + .32, 0, .25, M['cream'], .04)
    # glass front: two panes either side of an open door, dark frames
    if name == 'Returns (Closed)':
        for k2 in range(18):  # a roller shutter, ribbed, pulled down
            y = .1 + k2 * .21
            put_tube('shutter', [(xw - s * .02, y, z0 + .1), (xw - s * .02, y, z1 - .1)], .1, M['steel'], 6)
        box('shutter_box', xw - .25, z0, xw + .1, z1, 3.85, 4.0, M['frame'], .03)
    else:
        for a, b in ((z0 + .1, zc - 1.2), (zc + 1.2, z1 - .1)):
            box('shop_glass', xw - .02, a, xw + .02, b, .2, 3.6, M['glass'], 0)
            box('glass_kick', xw - .06, a, xw + .06, b, 0, .22, M['frame'], .02, 1)
        for zz in (z0 + .1, zc - 1.2, zc + 1.2, z1 - .1):
            box('mullion', xw - .07, zz - .05, xw + .07, zz + .05, 0, 3.7, M['frame'], .02, 1)
        box('transom', xw - .07, z0 + .1, xw + .07, z1 - .1, 3.6, 3.75, M['frame'], .02, 1)
    box('fascia_wall', xw - .1, z0, xw + .1, z1, 3.75, UP, M['white'], 0)
    # the sign box: rounded, the shop colour, with the name in white letters and a little light strip under it
    box('sign', xw - s * .35, zc - 4.2, xw - s * .05, zc + 4.2, 3.95, 4.85, bg, .12, 3)
    n = len(name)
    text(name, xw - s * .37, 4.4, zc, min(.56, 7.2 / max(6, n) * 1.05), M['white'], yaw=yaw, depth=.03, name='sign_txt')
    box('sign_glow', xw - s * .33, zc - 3.9, xw - s * .27, zc + 3.9, 3.88, 3.92, M['lamp'], 0)
    # stock, by theme
    bx = xw + s * 1.6
    if name in ('Too Many Dresses', 'Abaya Avenue'):
        for q, dz in enumerate((-3.6, -2.4, 2.4, 3.6)):
            dress_form(xw + s * (1.0 + (q % 2) * .8), zc + dz, M['fabric4'] if name == 'Abaya Avenue' else FAB[q % 4], long=name == 'Abaya Avenue')
    elif name in ('Shoes Shoes Shoes', 'Size 38?', 'Heels on Wheels'):
        for zz in (zc - 3.6, zc + 3.6):
            for y in (.5, 1.1, 1.7, 2.3):
                box('shelf', xw + s * (D - .6), zz - 1.2, xw + s * (D - .02), zz + 1.2, y - .04, y, M['white'], .02, 1)
                for q in range(3):
                    heel(xw + s * (D - .3), y, zz - .7 + q * .7, FAB[(q + int(y * 3)) % 5], yaw=-pi / 2 * s + pi / 2)
        put_lathe('pouf', [(0, 0), (.45, 0), (.5, .1), (.48, .38), (.4, .44), (0, .44)], bg, (bx, 0, zc), 22)
        heel(bx - .1, .44, zc, M['red'])
    elif name in ('Another Bag', 'Just Looking'):
        for zz in (zc - 3.6, zc + 3.6):
            for y in (.7, 1.5, 2.3):
                box('shelf', xw + s * (D - .6), zz - 1.3, xw + s * (D - .02), zz + 1.3, y - .04, y, M['woodL'], .02, 1)
                for q in range(3):
                    handbag(xw + s * (D - .3), y, zz - .8 + q * .8, FAB[(q + int(y * 2)) % 5], .9, yaw=pi / 2)
        put_lathe('table', [(0, 0), (.3, 0), (.1, .05), (.08, .8), (.6, .82), (.62, .9), (0, .9)], M['white'], (bx, 0, zc + 2.4), 22)
        handbag(bx, .9, zc + 2.4, M['fabric1'], 1.1)
    elif name in ('Oud Mood', 'Glow Up', 'Tiny Expensive Things', 'Sparkle'):
        for zz in (zc - 3.3, zc + 3.3):
            box('counter', xw + s * 1.0, zz - .9, xw + s * 2.2, zz + .9, 0, .95, M['white'] if name != 'Oud Mood' else M['woodD'], .04)
            box('counter_top', xw + s * .95, zz - .95, xw + s * 2.25, zz + .95, .95, 1.0, M['gold'] if name != 'Glow Up' else M['marble'], .02)
            for q in range(4):
                zq = zz - .6 + q * .4
                if name == 'Oud Mood':
                    bottle(xw + s * 1.6, 1.0, zq, FAB[q % 4], 1.4)
                elif name == 'Glow Up':  # lipsticks and a round mirror
                    put_lathe('lipstick', [(0, 0), (.035, 0), (.035, .1), (.025, .11), (.025, .16), (0, .19)], [M['gold'], M['red']][q % 2], (xw + s * 1.6, 1.0, zq), 10)
                else:  # little treasures under glass domes
                    put_lathe('dome_base', [(0, 0), (.13, 0), (.13, .04), (0, .04)], M['woodD'], (xw + s * 1.6, 1.0, zq), 16)
                    put_lathe('dome', [(.12, 0)] + [(.12 * cos(t), .12 + .12 * sin(t)) for t in [j / 6 * pi / 2 for j in range(1, 7)]], M['glass'], (xw + s * 1.6, 1.04, zq), 16)
                    put_tube('ring', [(xw + s * 1.6 + .04 * cos(t), 1.1 + .04 * sin(t), zq) for t in [j / 12 * 2 * pi for j in range(13)]], .01, M['gold'], 5, False)
        if name == 'Glow Up':
            put_lathe('mirror', [(0, 0), (.6, 0), (.65, .04), (0, .05)], M['gold'], (xw + s * (D - .05), 2.2, zc), 28, roll=s * pi / 2)
            put_lathe('mirror_g', [(0, 0), (.56, 0), (0, .001)], M['glass'], (xw + s * (D - .1), 2.2, zc), 28, roll=s * pi / 2)
        if name == 'Oud Mood':  # a mabkhara incense burner on a stand
            put_lathe('mabkhara', [(0, 0), (.15, 0), (.12, .05), (.08, .25), (.18, .3), (.2, .45), (.12, .48), (0, .48)], M['gold'], (bx, 0, zc), 8)
    elif name == 'Karak & Co':
        box('cafe_counter', xw + s * (D - 1.0), z0 + .6, xw + s * (D - .3), z1 - .6, 0, 1.05, M['wood'], .04)
        box('cafe_top', xw + s * (D - 1.05), z0 + .55, xw + s * (D - .25), z1 - .55, 1.05, 1.12, M['marble'], .02)
        for q in range(6):
            zq = z0 + 1.4 + q * 1.5
            put_lathe('karak', [(0, 0), (.04, 0), (.055, .12), (.05, .12), (0, .01)], M['cream'], (xw + s * (D - .65), 1.12, zq), 12)
            put_lathe('karak_sleeve', [(.045, .03), (.052, .03), (.055, .08), (.048, .08)], bg, (xw + s * (D - .65), 1.12, zq), 12)
        box('menu', xw + s * (D - .02), zc - 1.5, xw + s * D, zc + 1.5, 2.0, 3.4, M['black'], .03)
        text('KARAK 2', xw + s * (D - .04), 3.0, zc, .32, M['white'], yaw=yaw, name='menu_txt')
        text('SAMOSA 4', xw + s * (D - .04), 2.5, zc, .32, M['white'], yaw=yaw, name='menu_txt')
        for zz in (zc - 2.5, zc + 2.5):
            put_lathe('cafe_table', [(0, 0), (.25, 0), (.06, .05), (.05, .72), (.4, .74), (.42, .78), (0, .78)], M['woodL'], (bx - s * .4, 0, zz), 20)
    elif name == 'Scarves, Mostly':
        put_tube('scarf_rail', [(xw + s * 1.8, 2.4, z0 + .8), (xw + s * 1.8, 2.4, z1 - .8)], .03, M['gold'], 8)
        for q in range(14):
            zq = z0 + 1.0 + q * .66
            put_tube('scarf', [(xw + s * 1.8, 2.4, zq), (xw + s * (1.8 + .05 * sin(q)), 1.7, zq + .04), (xw + s * 1.8, 1.0 + .2 * (q % 3), zq)], .07, FAB[q % 5], 8)
    # every open shop: a back-wall shelf unit with neat stacks of boxes and folded things, and a round rug
    if name != 'Returns (Closed)' and name != 'Karak & Co':
        xb = xw + s * (D - .02)
        for zz in (zc - .9, zc + .9):
            box('bshelf_side', xb - s * .45, zz - .9, xb, zz - .86, .1, 2.9, M['woodL'], .01, 1)
        for y in (.9, 1.6, 2.3):
            box('bshelf', min(xb, xb - s * .45), zc - 1.75, max(xb, xb - s * .45), zc + 1.75, y - .04, y, M['woodL'], .01, 1)
            for q in range(5):
                zq = zc - 1.4 + q * .7
                hq = .18 + .12 * ((q + int(y * 5)) % 3)
                put_cushion('folded', FAB[(q + int(y * 3) + i) % 5], (xb - s * .22, y + hq / 2, zq), .32, hq, .5, pinch=.08, round_=.2, n=2)
        put_lathe('shop_rug', [(0, 0), (1.1, 0), (1.1, .012), (0, .012)], SC[(k + 2 + (3 if s > 0 else 0)) % 7], (xw + s * 1.5, 0, zc), 28)
        put_lathe('shop_rug_in', [(0, 0), (.8, 0), (.8, .016), (0, .016)], M['cream'], (xw + s * 1.5, 0, zc), 28)
        for zz in (zc - 1.8, zc + 1.8):  # little pendant lamps in each shop
            put_tube('shop_cord', [(xw + s * 1.6, 4.4, zz), (xw + s * 1.6, 3.5, zz)], .01, M['black'], 4)
            put_lathe('shop_pend', [(0, 0), (.03, 0), (.12, -.08), (.16, -.2), (.15, -.21), (.02, -.04)], M['gold'], (xw + s * 1.6, 3.5, zz), 10)
            ball('shop_bulb', xw + s * 1.6, 3.33, zz, .05, M['lamp'], seg=8)
    return


for i in range(14):
    shop(i)
# walls above the shops and the atrium walls
for s in (-1, 1):
    box('wall_up', s * W - .2, 0, s * W + .2, L, UP + 3.6, TOP + .4, M['cream'], 0)
    box('atrium_wall', s * AW - .2 + s * .2, L, s * AW + .2 + s * .2, AL, 0, TOP + .4, M['cream'], 0)
    box('atrium_return', min(s * W, s * AW), L - .4, max(s * W, s * AW), L, 0, TOP + .4, M['cream'], 0)
box('front_wall', -W - .2, -.4, W + .2, 0, 0, TOP + .4, M['cream'], 0)
box('back_wall', -AW - .4, AL, AW + .4, AL + .4, 0, TOP + .4, M['cream'], 0)
# the entrance behind her start: big glass doors with a gold frame and a "welcome" mat
for x0, x1 in ((-4.5, -2.6), (-2.5, -.6), (.6, 2.5), (2.6, 4.5)):
    box('door_glass', x0, -.06, x1, .02, .1, 3.2, M['glass'], 0)
    box('door_frame', x0, -.08, x1, .04, 3.2, 3.3, M['gold'], .02, 1)
    put_tube('door_bar', [((x0 + x1) / 2 - .3, 1.2, .04), ((x0 + x1) / 2 + .3, 1.2, .04)], .025, M['gold'], 6)
box('entrance_mat', -4.5, .1, 4.5, 2.2, 0, .015, M['inlay'], .01, 1)
text('WELCOME', 0, .018, 1.15, .7, M['inlayG'], yaw=0, name='mat_txt', flat=True)
text('YAS MALL', 0, 4.4, .05, .9, M['inlayG'], yaw=0, depth=.06, name='mall_txt')

# ---------------- the mezzanine: a walkway on each side with glass balustrades, upper shops ----------------
MW = 2.4
for s in (-1, 1):
    x0, x1 = sorted((s * W, s * (W - MW)))
    box('mezz', x0, 0, x1, L, UP - .3, UP, M['white'], .05)
    box('mezz_edge', s * (W - MW) - .08, 0, s * (W - MW) + .08, L, UP - .45, UP + .05, M['gold'], .03, 2)
    box('mezz_glass', s * (W - MW) - .03 + s * .1, 0, s * (W - MW) + .03 + s * .1, L, UP, UP + 1.0, M['rail'], 0)
    put_tube('mezz_rail', [(s * (W - MW + .1), UP + 1.05, 0), (s * (W - MW + .1), UP + 1.05, L)], .045, M['steel'], 10)
    for k in range(15):
        zz = 3 + k * 6
        put_lathe('mezz_spot', [(0, 0), (.15, 0), (0, .001)], M['lamp'], (s * (W - MW / 2), UP - .31, zz), 12, pitch=pi)
    # the upper shopfronts: glass, a colour band, little signs
    for k in range(7):
        zc = 6 + k * 12
        box('up_glass', s * W - .02, zc - 5.2, s * W + .02, zc + 5.2, UP + .1, UP + 3.0, M['glass'], 0)
        box('up_back', s * (W + 1.5) - .1, zc - 5.5, s * (W + 1.5) + .1, zc + 5.5, UP, TOP, PC[(k + 2) % 7], 0)
        box('up_band', s * W - .2, zc - 5.5, s * W + .2, zc + 5.5, UP + 3.0, UP + 3.6, SC[(k + 5) % 7], .05)
        for zz in (zc - 5.6, zc + 5.6):
            box('up_pilaster', s * W - .3, zz - .2, s * W + .3, zz + .2, UP, TOP, M['white'], .05)
# atrium mezzanine: along both sides and the back
for s in (-1, 1):
    x0, x1 = sorted((s * AW, s * (AW - MW)))
    box('amezz', x0, L, x1, AL, UP - .3, UP, M['white'], .05)
    box('amezz_glass', s * (AW - MW) - .03 + s * .1, L, s * (AW - MW) + .03 + s * .1, 100.5 if True else AL, UP, UP + 1.0, M['rail'], 0)
    put_tube('amezz_rail', [(s * (AW - MW + .1), UP + 1.05, L), (s * (AW - MW + .1), UP + 1.05, 100.5)], .045, M['steel'], 10)
box('bmezz', -AW, AL - MW, AW, AL, UP - .3, UP, M['white'], .05)
box('bmezz_glass', -AW + MW, AL - MW - .13, AW - MW, AL - MW - .07, UP, UP + 1.0, M['rail'], 0)
put_tube('bmezz_rail', [(-AW + MW, UP + 1.05, AL - MW - .1), (AW - MW, UP + 1.05, AL - MW - .1)], .045, M['steel'], 10)

# ---------------- the roof: a glass barrel vault over the concourse, a dome over the atrium ----------------
RISE = 3.2
for k in range(15):
    z = k * 6
    pts = [(W * cos(t), TOP + RISE * sin(t), z) for t in [j / 16 * pi for j in range(17)]]
    ROOF.append(put_tube('vault_rib', pts, .12, M['white'], 8, False))
for s in (-1, 1):
    ROOF.append(box('vault_beam', s * W - .25, 0, s * W + .25, L, TOP - .2, TOP + .2, M['white'], .05))
V, F = [], []
nz = 14
for j in range(17):
    t = j / 16 * pi
    for q in range(nz + 1):
        V.append((W * cos(t), TOP + RISE * sin(t), q * L / nz))
for j in range(16):
    for q in range(nz):
        a = j * (nz + 1) + q
        F.append((a, a + 1, a + nz + 2, a + nz + 1))
ROOF.append(mk('vault_glass', V, F, M['sky'], fix=False))
for k in range(13):
    a = k / 12 * 2 * pi
    pts = [(9.5 * cos(t) * cos(a), TOP + 5.5 * sin(t), 98 + 9.5 * cos(t) * sin(a)) for t in [j / 10 * pi / 2 * .88 for j in range(11)]]
    ROOF.append(put_tube('dome_rib', pts, .14, M['white'], 8, False))
ROOF.append(put_lathe('dome_glass', [(9.5 * cos(t), 5.5 * sin(t)) for t in [j / 10 * pi / 2 * .88 for j in range(11)]], M['sky'], (0, TOP, 98), 24))
ROOF.append(put_lathe('dome_ring', [(9.2, -.3), (10.2, -.3), (10.2, .3), (9.2, .3)], M['gold'], (0, TOP, 98), 32))
ROOF.append(put_lathe('oculus', [(1.8, 0), (2.3, 0), (2.3, .35), (1.8, .35)], M['gold'], (0, TOP + 5.5 * sin(pi / 2 * .88) - .1, 98), 20))
# the atrium ceiling round the dome: a ring plus four bands
ROOF.append(put_lathe('atrium_ceil', [(9.5, 0), (13.45, 0), (13.45, .3), (9.5, .3)], M['white'], (0, TOP, 98), 40))
for x0, z0, x1, z1 in ((-AW, L, AW, 88.5), (-AW, 107.5, AW, AL), (-AW, 88.5, -9.5, 107.5), (9.5, 88.5, AW, 107.5)):
    ROOF.append(box('atrium_ceil', x0, z0, x1, z1, TOP, TOP + .3, M['white'], 0))
# the ends of the vault: glass over the entrance, a wall towards the atrium
for zz, m in ((0, M['sky']), (L, M['cream'])):
    V, F = extrude2d([(W * cos(t), RISE * sin(t)) for t in [j / 16 * pi for j in range(17)]], .1)
    ROOF.append(mk('vault_end', xf(V, (0, TOP, zz)), F, m))
# chandelier-ish hanging lights in the vault
for k in range(6):
    z = 9 + k * 14
    put_tube('pend_cord', [(0, TOP + RISE, z), (0, 7.4, z)], .02, M['black'], 5)
    put_lathe('pend', [(0, 0), (.05, 0), (.2, -.1), (.55, -.35), (.7, -.6), (.68, -.62), (.3, -.25), (0, -.15)], M['gold'], (0, 7.4, z), 20)
    ball('pend_bulb', 0, 6.95, z, .22, M['lamp'], seg=12)


# ---------------- palms in big planters ----------------
def frond(base, yaw, L_, lift, droop, nleaf=12, lw=.12, ll=.66, m='leaf'):
    """a real palm frond: an arching rachis with paired drooping leaflets that shorten towards the tip"""
    d = (sin(yaw), 0, cos(yaw))
    path = []
    for i in range(nleaf + 2):
        u = i / (nleaf + 1)
        path.append((base[0] + d[0] * u * L_, base[1] + lift * u * L_ - droop * (u * L_) ** 2, base[2] + d[2] * u * L_))
    put_tube('rachis', path, [.03 * (1 - .7 * i / (nleaf + 1)) for i in range(nleaf + 2)], M['trunkD'], 4, False)
    for i in range(1, nleaf + 1):
        u = i / (nleaf + 1)
        p = path[i]
        ln = ll * (1 - .55 * u) * (.75 + .25 * sin(pi * u))
        tang = Vector(path[i + 1]) - Vector(path[i - 1])
        slope = math.atan2(tang.y, math.hypot(tang.x, tang.z))
        for side in (-1, 1):
            put_leaf('leaflet', M[m if (i + side) % 3 else 'leafD'], p, yaw + side * (pi / 2 - .5), .55 - slope * .3, ln, lw, curl=.5, fold=.3, n=4, mw=1)


def palm(x, z, h, s=1.0, y0=0.0):
    pts = [(x + .15 * sin(i * .5), y0 + h * i / 10, z + .1 * sin(i * .7)) for i in range(11)]
    rad = [(.24 - .08 * i / 10) * s * (1 + .12 * (i % 2)) for i in range(11)]
    put_tube('palm_trunk', pts, rad, M['trunk'], 10)
    for i in range(10):  # the ringed bark: a soft collar per segment
        put_lathe('palm_ring', [(rad[i] * .95, -.04), (rad[i] * 1.08, 0), (rad[i] * 1.1, .04), (rad[i] * .95, .07)], M['trunkD'], (pts[i][0], pts[i][1] + h / 10 * .8, pts[i][2]), 10)
    top = pts[-1]
    for k in range(3):
        a = k * 2.1
        put_lathe('coconut', [(.1 * sin(t) * s, -.1 * cos(t) * s * 1.1) for t in [j / 8 * pi for j in range(9)]], M['trunkD'], (top[0] + cos(a) * .15, top[1] - .15, top[2] + sin(a) * .15), 10)
    for k in range(13):
        yaw = k / 13 * 2 * pi + .2 * sin(k)
        frond(top, yaw, (2.0 + .3 * (k % 3)) * s, .65 - (k % 3) * .3, .2 / s, m='leaf' if k % 2 else 'leafY')


def planter(x, z, r=1.1, h=.75):
    put_lathe('planter', [(0, 0), (r * .85, 0), (r * .9, .05), (r, h * .85), (r * 1.08, h * .88), (r * 1.1, h), (r * .95, h), (r * .93, h * .92), (0, h * .92)], M['potW'], (x, 0, z), 32)
    put_lathe('planter_band', [(r * .96, h * .4), (r * 1.01, h * .4), (r * 1.03, h * .55), (r * .98, h * .55)], M['inlay'], (x, 0, z), 32)
    put_lathe('planter_soil', [(0, 0), (r * .93, 0), (r * .9, .02), (0, .04)], M['soil'], (x, h * .88, z), 32)
    for k in range(18):  # a ring of little flowers round the palm
        a = k / 18 * 2 * pi
        fx, fz = x + cos(a) * r * .7, z + sin(a) * r * .7
        for p in range(5):
            put_leaf('petal', M[['flowerP', 'flowerY', 'flowerW'][k % 3]], (fx, h * .92 + .08, fz), p * 1.2566, .2, .07, .05, curl=-.1, fold=.2, n=3, mw=1, heart=True)
        put_leaf('fl_leaf', M['leaf'], (fx, h * .92, fz), a, .5, .12, .05, curl=.2, n=3, mw=1)


for z in (16, 72):
    planter(0, z, .82, .75)
    palm(0, z, 4.2, .9, .7)
for (x, z) in ((-8, 92), (8, 92), (-8, 106), (8, 106)):
    planter(x, z, .7, .7)
    palm(x, z, 3.4, .8, .65)

# ---------------- the fountain (in place of the middle planter): a round pool, two tiers, falling water ----------------
FZ = 44
put_lathe('ft_pool', [(0, 0), (2.2, 0), (2.25, .05), (2.25, .5), (2.35, .55), (2.35, .62), (1.95, .62), (1.95, .3), (0, .3)], M['marble'], (0, 0, FZ), 48)
put_lathe('ft_water', [(0, 0), (1.95, 0), (0, .001)], M['water'], (0, .42, FZ), 48)
put_lathe('ft_col', [(0, 0), (.35, 0), (.25, .2), (.18, .6), (.22, 1.3), (.15, 1.5), (0, 1.5)], M['marble'], (0, .3, FZ), 24)
put_lathe('ft_bowl1', [(0, 0), (.2, 0), (.6, .1), (1.0, .25), (1.1, .35), (1.05, .38), (.9, .3), (0, .26)], M['marble'], (0, 1.5, FZ), 36)
put_lathe('ft_water1', [(0, 0), (.95, 0), (0, .001)], M['water'], (0, 1.79, FZ), 30)
put_lathe('ft_col2', [(0, 0), (.15, 0), (.1, .3), (.12, .6), (0, .6)], M['marble'], (0, 1.8, FZ), 16)
put_lathe('ft_bowl2', [(0, 0), (.1, 0), (.35, .08), (.55, .2), (.6, .27), (.55, .29), (.45, .22), (0, .2)], M['marble'], (0, 2.35, FZ), 30)
put_lathe('ft_jet', [(0, 0), (.08, 0), (.05, .3), (.02, .55), (0, .6)], M['foam'], (0, 2.55, FZ), 12)
for (r, y0, y1, rr, n) in ((1.08, 1.86, .45, 1.32, 20), (.6, 2.62, 1.82, .78, 12)):  # water spilling from each bowl in little streams
    for k in range(n):
        a = k / n * 2 * pi
        pts = [(cos(a) * (r + (rr - r) * t ** .5), y0 + (y1 - y0) * t ** 1.6, FZ + sin(a) * (r + (rr - r) * t ** .5)) for t in [j / 5 for j in range(6)]]
        put_tube('ft_fall', pts, .03, M['foam'], 5, False)
for k in range(8):  # little jets round the pool rim, arcing in
    a = k / 8 * 2 * pi
    pts = [(cos(a) * (1.9 - .9 * t), .62 + 1.1 * sin(pi * t * .9), FZ + sin(a) * (1.9 - .9 * t)) for t in [j / 8 for j in range(9)]]
    put_tube('ft_arc', pts, .035, M['foam'], 6, False)

# ---------------- kiosk carts (bags wait on their roofs, so the top is flat at 2.25) ----------------
def kiosk(z, c, cname):
    box('k_body', -1.1, z - .6, 1.1, z + .6, .25, 1.0, c, .08)
    box('k_top', -1.2, z - .7, 1.2, z + .7, 1.0, 1.08, M['woodL'], .03)
    for sx in (-1, 1):
        put_lathe('k_wheel', [(0, -.06), (.26, -.06), (.28, -.03), (.28, .03), (.26, .06), (0, .06)], M['frame'], (sx * .8, .28, z + .66), 16, pitch=pi / 2)
        put_lathe('k_hub', [(0, -.07), (.06, -.07), (.06, .07), (0, .07)], M['gold'], (sx * .8, .28, z + .66), 10, pitch=pi / 2)
        for sz in (-1, 1):
            put_tube('k_post', [(sx * 1.05, 1.08, z + sz * .55), (sx * 1.05, 2.1, z + sz * .55)], .035, M['gold'], 8)
    box('k_roof', -1.25, z - .75, 1.25, z + .75, 2.1, 2.25, M['white'], .05)
    for k in range(10):  # a striped scalloped valance all round
        for sz in (-1, 1):
            x0 = -1.25 + k * .25
            put_lathe('k_scallop', [(0, 0), (.125, 0), (.12, -.05), (.08, -.1), (0, -.12)], c if k % 2 else M['white'], (x0 + .125, 2.12, z + sz * .76), 12, s=(1, 1, .3))
    text(cname, 0, 1.55, z + .61, .2, M['white'], depth=.01, name='k_txt')
    text(cname, 0, 1.55, z - .61, .2, M['white'], yaw=pi, depth=.01, name='k_txt')
    for q in range(5):
        put_lathe('k_cup', [(0, 0), (.04, 0), (.055, .12), (.05, .12), (0, .01)], M['cream'], (-.8 + q * .4, 1.08, z), 12)


kiosk(30, M['s5'], 'Sweet Spot')
kiosk(58, M['s2'], 'Karak to Go')

# ---------------- the atrium: columns, escalators, the till ----------------
for (x, z) in ((-6, 90), (6, 90), (-6, 104), (6, 104)):
    put_lathe('col_base', [(0, 0), (.95, 0), (.95, .2), (.8, .3), (.75, .4), (0, .4)], M['cream'], (x, 0, z), 28)
    put_lathe('col', [(0, 0), (.68, 0), (.66, 2.5), (.68, 5.0), (0, 5.0)], M['white'], (x, .4, z), 28)
    for k in range(3):
        put_lathe('col_ring', [(.66, 0), (.72, 0), (.72, .1), (.66, .1)], M['gold'], (x, 1.2 + k * 1.6, z), 28)
    put_lathe('col_cap', [(0, 0), (.7, 0), (1.0, .5), (1.1, .7), (1.1, .8), (0, .8)], M['gold'], (x, 5.4, z), 28)
    put_lathe('col_up', [(0, 0), (.6, 0), (.6, TOP - 6.2), (0, TOP - 6.2)], M['white'], (x, 6.2, z), 24)


def escalator(xc, zt, zb):
    """steps rising from the floor at zb to the mezzanine at zt (y = UP), glass sides, black handrails"""
    w = .9
    n = 24
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        za, zb_ = zb + (zt - zb) * t0, zb + (zt - zb) * t1
        y = UP * t1
        box('esc_step', xc - w, min(za, zb_), xc + w, max(za, zb_), y - .12, y, M['steel'], 0)
    for sx in (-1, 1):
        x = xc + sx * (w + .08)
        V = [(x - .06, 0, zb + .6), (x + .06, 0, zb + .6), (x + .06, UP, zt), (x - .06, UP, zt),
             (x - .06, 1.0, zb + .6), (x + .06, 1.0, zb + .6), (x + .06, UP + 1.0, zt), (x - .06, UP + 1.0, zt)]
        F = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        mk('esc_glass', V, F, M['rail'], smooth=False)
        put_tube('esc_hand', [(x, 1.0, zb - .2), (x, 1.05, zb + .6), (x, UP + 1.05, zt), (x, UP + 1.0, zt - .6)], .05, M['black'], 8, False)
        box('esc_skirt', x - .08, min(zb, zt), x + .08, max(zb, zt), 0, .25, M['steel'], .02)
    V = [(xc - w - .15, 0, zb + .2), (xc + w + .15, 0, zb + .2), (xc + w + .15, UP - .2, zt), (xc - w - .15, UP - .2, zt)]
    mk('esc_under', V, [(0, 1, 2, 3)], M['white'], smooth=False, fix=False)
    box('esc_plate', xc - w, zb - .3, xc + w, zb + .2, 0, .03, M['inlayG'], .01, 1)


escalator(-11.4, 89.0, 100.5)
escalator(11.4, 89.0, 100.5)
# the till: a long counter, a register, a card machine, bags, and the PAY HERE sign
box('till_body', -2.5, 108.95, 2.5, 110.05, 0, 1.0, M['s0'], .06)
box('till_top', -2.6, 108.85, 2.6, 110.15, 1.0, 1.1, M['marble'], .03)
for k in range(5):
    box('till_panel', -2.3 + k * .95, 108.9, -1.55 + k * .95, 108.95, .15, .85, M['white'], .03)
box('reg_base', .1, 109.3, .7, 109.8, 1.1, 1.25, M['frame'], .03)
box('reg_screen', .15, 109.55, .65, 109.6, 1.3, 1.65, M['black'], .02)
put_tube('reg_arm', [(.4, 1.25, 109.6), (.4, 1.35, 109.62)], .03, M['frame'], 6)
box('card_reader', -.5, 109.2, -.3, 109.45, 1.1, 1.13, M['frame'], .01)
box('card_screen', -.48, 109.25, -.32, 109.35, 1.13, 1.135, M['s2'], 0)
for q in range(3):
    handbag(-1.8 + q * .45, 1.1, 109.6, [M['fabric1'], M['fabric2'], M['fabric3']][q], .9)
box('pay_sign', -1.9, AL - .12, 1.9, AL - .02, 3.4, 4.6, M['s0'], .08)
text('PAY HERE', 0, 4.0, AL - .14, .55, M['white'], yaw=pi, depth=.03, name='pay_txt')
box('pay_glow', -1.7, AL - .2, 1.7, AL - .14, 3.3, 3.36, M['lamp'], 0)
# benches by the columns (plump cushions on wood)
for (x, z) in ((-8.5, 97), (8.5, 97)):
    box('bench', x - .5, z - 1.4, x + .5, z + 1.4, .35, .45, M['woodL'], .04)
    for sz in (-1, 1):
        box('bench_leg', x - .4, z + sz * 1.2 - .08, x + .4, z + sz * 1.2 + .08, 0, .35, M['frame'], .02)
    put_cushion('bench_pad', M['fabric5'], (x, .5, z), .9, .1, 2.6, pinch=.2, round_=.4)

# ---------------- light and render ----------------
ld = bpy.data.lights.new('ym_sun', 'SUN')
ld.energy = 4.0
ld.color = (1, .93, .8)
sun = bpy.data.objects.new('ym_sun', ld)
col.objects.link(sun)
sun.rotation_euler = ((G(.3, -1, .4) - G(0, 0, 0)).normalized()).to_track_quat('-Z', 'Y').to_euler()
for z in (10, 30, 50, 70, 98):
    lp = bpy.data.lights.new('ym_fill', 'AREA')
    lp.energy = 1800
    lp.size = 10
    lp.color = (1, .95, .88)
    lo = bpy.data.objects.new('ym_fill', lp)
    col.objects.link(lo)
    lo.location = G(0, 8.5, z)
w = bpy.data.worlds.get('ym_world') or bpy.data.worlds.new('ym_world')
sc.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
bgn.inputs[0].default_value = lin((140, 196, 255))
bgn.inputs[1].default_value = .7
sc.render.engine = 'BLENDER_EEVEE'
for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('gtao_distance', 1.0),
                  ('use_fast_gi', True), ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('taa_render_samples', 24)):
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
for o in ROOF:
    o['roof'] = 1
meshes = [o for o in col.objects if o.type == 'MESH']


def join_by_material(objs, key):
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
            nrm += [tuple(n.vector) for n in me.corner_normals]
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
    # roof pieces keep their own objects ('ym_roof_<material>') so the game can turn their shadows off
    joined = join_by_material(meshes, lambda o: ('ym_roof_' if o.get('roof') else '') + o.data.materials[0].name)
    bpy.ops.object.select_all(action='DESELECT')
    for o in joined:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True,
                              export_apply=True, export_yup=True, export_animations=False, export_lights=False)
    result = {'export': EXPORT, 'bytes': os.path.getsize(EXPORT), 'objects': len(joined),
              'tris': sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in joined)}
else:
    cam_d = bpy.data.cameras.new('ym_cam')
    cam_d.lens = globals().get('LENS', 22)
    cam = bpy.data.objects.new('ym_cam', cam_d)
    col.objects.link(cam)
    sc.camera = cam

    def shot(name, loc, target):
        cam.location = G(*loc)
        cam.rotation_euler = (G(*target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, name)
        bpy.ops.render.render(write_still=True)
    shots = globals().get('SHOTS', 'ab')
    for key, nm, loc, tgt in (('a', 1, (2, 3.2, 4), (-1, 2.0, 40)), ('b', 2, (-4, 2.4, 36), (6, 1.6, 48)),
                              ('c', 3, (0, 3.5, 78), (0, 2.5, 108)), ('d', 4, (5, 2.0, 22), (9, 2.0, 18)), ('e', 5, (0, 9, 60), (0, 0, 90))):
        if key in shots:
            shot('mall_fn_%d.png' % nm, loc, tgt)
    result = {'ok': True, 'objects': len(meshes), 'faces': sum(len(o.data.polygons) for o in meshes)}
