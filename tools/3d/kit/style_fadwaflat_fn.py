# Fadwa's flat (fadwa_flat_in, the Jewel Heist in tools/3d/v18/heist_v18.js), style B ("Cartoon" in the game):
# a cosy Edinburgh tenement flat at night. A long hall (x -2..2, z 0..24) with the green front door, coats, a tartan
# runner (with gaps where the mission's creaky boards are drawn), a radiator and six pictures; then her room
# (x -7..7, z 24..38): a sleigh bed with Fadwa fast asleep (in her hijab), a wardrobe, a dresser, a fireplace, a bookshelf,
# a sash window with shutters looking out at the castle, a cat bed and a foam puzzle play mat round the mission's six
# light-up squares. The mission's own things (the squares, Grandma's safe, Mr Whiskers napping, the Zzz, the wires,
# the creaky boards, the hoover) stay the game's; their places and the collision solids are unchanged.
# Builds its own scene "style_fadwaflat". Run as is -> preview renders in kit/preview/; EXPORT=<path.glb> -> joins meshes by
# material and exports. Written in GAME coordinates (G(): Blender (x, -z, y)). Helpers copied from style_mamahouse_fn.py.
import bpy, bmesh, math, os, random
from math import sin, cos, pi
from mathutils import Vector, Matrix

random.seed(11)
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
OUT = os.path.join(KIT, 'preview')
os.makedirs(OUT, exist_ok=True)
SCN = 'style_fadwaflat'
sc = bpy.data.scenes.get(SCN)
if sc:
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    sc = bpy.data.scenes.new(SCN)
bpy.context.window.scene = sc
col = sc.collection


def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)


MATS = {}


def mat(name, rgb, rough=.5, coat=0.0, sheen=0.0, emit=0.0, spec=.45):
    key = 'ff_' + name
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


CW, CL, RW, RL, WH = 2, 24, 7, 38, 7.0   # HST.CW, CL, RW, RL and the wall height (tall: the camera never rises over)
NIGHT = globals().get('NIGHT', 1)
M = dict(
    plankA=mat('plankA', (204, 150, 100), .5, coat=.35), plankB=mat('plankB', (190, 136, 90), .5, coat=.35),
    plankC=mat('plankC', (214, 162, 110), .5, coat=.35),
    hallW=mat('hallW', (150, 196, 170), .8), hallD=mat('hallD', (60, 120, 110), .5, coat=.2),     # sage wallpaper, teal dado
    roomW=mat('roomW', (236, 196, 220), .8), roomD=mat('roomD', (150, 110, 170), .5, coat=.2),    # soft pink, plum dado
    upper=mat('upper', (250, 240, 226), .85), skirt=mat('skirt', (252, 248, 240), .4, coat=.2),
    white=mat('white', (252, 250, 246), .35, coat=.2), door=mat('door', (30, 120, 80), .3, coat=.6),
    wood=mat('wood', (168, 108, 62), .5, coat=.3), woodD=mat('woodD', (110, 68, 42), .5, coat=.3), woodL=mat('woodL', (236, 180, 112), .45, coat=.35),
    gold=mat('gold', (240, 190, 70), .25, spec=.9), black=mat('black', (40, 40, 50), .4), iron=mat('iron', (50, 54, 64), .4, coat=.3),
    tartR=mat('tartR', (200, 40, 50), .9, sheen=.5), tartG=mat('tartG', (30, 90, 60), .9, sheen=.5), tartB=mat('tartB', (30, 40, 90), .9, sheen=.5),
    tartY=mat('tartY', (250, 210, 80), .9, sheen=.5),
    coir=mat('coir', (196, 150, 90), .95), duvet=mat('duvet', (180, 150, 230), .85, sheen=.7), duvetS=mat('duvetS', (255, 220, 120), .85, sheen=.7),
    sheet=mat('sheet', (255, 250, 242), .85, sheen=.6), pillow=mat('pillow', (255, 246, 236), .85, sheen=.6),
    skin=mat('skin', (176, 120, 90), .55, sheen=.3), hijab=mat('hijab', (236, 120, 150), .8, sheen=.6), hijabD=mat('hijabD', (200, 90, 130), .8, sheen=.6),
    lash=mat('lash', (50, 30, 30), .5),
    night=mat('night', (40, 56, 120), .3, emit=1.4), moon=mat('moon', (255, 246, 200), .3, emit=4.0), star=mat('star', (255, 255, 240), .3, emit=6.0),
    rockN=mat('rockN', (40, 40, 64), .8, emit=.25), castN=mat('castN', (66, 64, 92), .8, emit=.35), winN=mat('winN', (255, 200, 110), .3, emit=6.0),
    glass=mat('glass', (150, 200, 240), .05, coat=1.0),
    canvas=mat('canvas', (255, 250, 236), .7), skyP=mat('skyP', (150, 210, 255), .6), hill=mat('hill', (110, 200, 90), .6),
    red=mat('red', (240, 60, 70), .3, coat=.5), pink=mat('pink', (255, 150, 180), .6, sheen=.4), blue=mat('blue', (60, 120, 230), .4),
    yellow=mat('yellow', (255, 206, 60), .4), catG=mat('catG', (150, 156, 170), .7), orange=mat('orange', (255, 140, 40), .45),
    leaf=mat('leaf', (64, 176, 84), .45, coat=.2), leafD=mat('leafD', (36, 132, 66), .45, coat=.2), stem=mat('stem', (110, 150, 60), .5),
    pot=mat('pot', (232, 110, 70), .5, coat=.2), potB=mat('potB', (250, 245, 236), .4, coat=.3), soil=mat('soil', (92, 60, 40), .9),
    lamp=mat('lamp', (255, 226, 160), .4, emit=4.0), shade=mat('shade', (255, 214, 140), .5, sheen=.3),
    bookR=mat('bookR', (236, 70, 90), .5), bookB=mat('bookB', (70, 140, 236), .5), bookY=mat('bookY', (255, 200, 60), .5),
    bookG=mat('bookG', (90, 200, 120), .5), bookV=mat('bookV', (170, 110, 230), .5),
    foamA=mat('foamA', (255, 170, 200), .7), foamB=mat('foamB', (140, 210, 250), .7), foamC=mat('foamC', (255, 220, 120), .7), foamD=mat('foamD', (160, 230, 170), .7),
    catbed=mat('catbed', (255, 140, 180), .85, sheen=.6), catbedI=mat('catbedI', (255, 236, 240), .9, sheen=.7),
    coatA=mat('coatA', (200, 80, 60), .8, sheen=.4), coatB=mat('coatB', (60, 80, 140), .8, sheen=.4), coatC=mat('coatC', (230, 200, 140), .8, sheen=.4),
    brick=mat('brick', (60, 40, 40), .8), fire=mat('fire', (255, 140, 40), .4, emit=5.0), fireY=mat('fireY', (255, 220, 90), .4, emit=6.0),
    tile=mat('tile', (60, 140, 170), .3, coat=.5), fairy=mat('fairy', (255, 230, 150), .3, emit=5.0),
    mirror=mat('mirror', (200, 220, 240), .03, coat=1.0, spec=1.0),
)
BOOKS = [M['bookR'], M['bookB'], M['bookY'], M['bookG'], M['bookV']]
for k in ('hallW', 'roomW', 'upper', 'hallD', 'roomD', 'skirt'):
    M[k].use_backface_culling = True   # walls only show from inside: a camera outside a wall sees through it


def wall(x0, z0, x1, z1, inner, colw, cold, nm='wall'):
    """a wall face from (x0,z0) to (x1,z1); inner = the inward normal (nx, nz). Dado, picture rail, cornice, skirting."""
    nx, nz = inner
    def slab(y0, y1, m, d, bev=0.0, seg=1):
        if nx:
            box(nm, x0, z0, x0 + nx * d, z1, y0, y1, m, bev, seg)
        else:
            box(nm, x0, z0, x1, z0 + nz * d, y0, y1, m, bev, seg)
    # the plain wall (a single inward-facing plane each, so it hides from outside)
    for y0, y1, m in ((0, 1.05, cold), (1.05, 3.1, colw), (3.1, WH, M['upper'])):
        if nx:
            V = [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)]
        else:
            V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
        a, b, c = Vector(V[0]), Vector(V[1]), Vector(V[2])
        F = [(0, 1, 2, 3)] if (b - a).cross(c - a).dot(Vector((nx, 0, nz))) > 0 else [(3, 2, 1, 0)]
        mk(nm, V, F, m, smooth=False, fix=False)
    slab(0, .22, M['skirt'], .04, .015, 1)
    slab(1.0, 1.08, M['skirt'], .05, .02, 1)
    slab(3.05, 3.12, M['skirt'], .04, .015, 1)
    slab(WH - .45, WH - .3, M['skirt'], .06, .02, 1)
    slab(WH - .3, WH - .12, M['skirt'], .12, .03, 2)
    slab(WH - .12, WH, M['skirt'], .2, .03, 2)


# ---------------- floors: oak boards ----------------
pl = [M['plankA'], M['plankB'], M['plankC']]
def boards(x0, x1, z0, z1, bw=.3):
    j = 0
    x = x0
    while x < x1 - .01:
        x2 = min(x1, x + bw)
        z = z0 - random.uniform(0, 2.5)
        while z < z1:
            z2 = min(z1, z + random.choice((2.4, 3.2, 4.0)))
            zz0 = max(z, z0)
            if z2 - zz0 > .05:
                box('fl', x + .006, zz0 + .006, x2 - .006, z2 - .006, -.06, 0, pl[(j + int(z)) % 3], .01, 1)
            z = z2
            j += 1
        x = x2


boards(-CW, CW, 0, CL)
boards(-RW, RW, CL, RL)
box('fl_under', -RW - 1, -1, RW + 1, RL + 1, -.4, -.06, M['woodD'], 0)

# ---------------- walls ----------------
wall(-CW, 0, -CW, CL, (1, 0), M['hallW'], M['hallD'])
wall(CW, 0, CW, CL, (-1, 0), M['hallW'], M['hallD'])
wall(-CW, 0, CW, 0, (0, 1), M['hallW'], M['hallD'])
wall(-RW, CL, -CW, CL, (0, 1), M['roomW'], M['roomD'])
wall(CW, CL, RW, CL, (0, 1), M['roomW'], M['roomD'])
wall(-RW, CL, -RW, RL, (1, 0), M['roomW'], M['roomD'])
wall(RW, CL, RW, RL, (-1, 0), M['roomW'], M['roomD'])
wall(-RW, RL, RW, RL, (0, -1), M['roomW'], M['roomD'])
# the doorway from the hall into her room: a painted architrave
for s in (-1, 1):
    box('arch', s * CW - .12, CL - .1, s * CW + .12, CL + .12, 0, 3.0, M['white'], .03, 2)
box('arch', -CW - .12, CL - .1, CW + .12, CL + .12, 2.9, 3.15, M['white'], .03, 2)

# ---------------- the hall ----------------
# the green front door (z = 0) with panels, brass knob, letterbox and a fanlight
box('door', -.56, .0, .56, .08, 0, 2.2, M['door'], .03, 2)
for y0, y1 in ((.2, .95), (1.15, 2.0)):
    for x0 in (-.44, .06):
        box('door', x0, .07, x0 + .38, .11, y0, y1, M['door'], .02, 2)
box('dframe', -.72, 0, -.56, .14, 0, 2.36, M['white'], .03, 2)
box('dframe', .56, 0, .72, .14, 0, 2.36, M['white'], .03, 2)
box('dframe', -.72, 0, .72, .14, 2.2, 2.36, M['white'], .03, 2)
put_lathe('knob', [(0, 0), (.03, 0), (.025, .04), (.05, .07), (.045, .1), (0, .1)], M['gold'], (.4, 1.05, .08), 14, pitch=-pi / 2)
box('letterbox', -.16, .08, .16, .11, 1.0, 1.06, M['gold'], .01, 1)
fan = [(0, 0)] + [(.56 * cos(a), .4 * sin(a)) for a in [k / 12 * pi for k in range(13)]]
V, F = extrude2d(fan, .04)
mk('fanlight', xf(V, (0, 2.36, .05)), F, M['glass'])
put_tube('fan_f', [(.56 * cos(a), 2.36 + .4 * sin(a), .07) for a in [k / 12 * pi for k in range(13)]], .04, M['white'], 6)
for k in range(1, 6):
    a = k / 6 * pi
    put_tube('fan_b', [(0, 2.37, .08), (.5 * cos(a), 2.37 + .36 * sin(a), .08)], .015, M['white'], 4)
# the coir door mat with a heart
box('mat', -.55, .42, .55, 1.0, 0, .03, M['coir'], .02, 2)
V, F = extrude2d(heart_pts(.16), .01)
mk('mat_heart', xf(V, (0, .035, .71), pitch=-pi / 2), F, M['red'])
# coat hooks with coats, a shoe rack with shoes (left wall, by the door)
box('hookrail', -CW, .9, -CW + .06, 2.6, 1.72, 1.86, M['wood'], .02, 2)
for k, (z, cm) in enumerate(((1.25, 'coatA'), (1.75, 'coatB'), (2.25, 'coatC'))):
    put_tube('hook', [(-CW + .05, 1.8, z), (-CW + .16, 1.76, z), (-CW + .2, 1.84, z)], .018, M['gold'], 5)
    put_cushion('coat', M[cm], (-CW + .2, 1.25, z), .26, 1.1, .42, pinch=.2, round_=.5)
    ball('coat_sh', -CW + .2, 1.74, z, .13, M[cm], (1, .6, 1.4), 10)
box('rack', -CW + .02, 1.0, -CW + .34, 2.2, 0, .06, M['woodL'], .015, 1)
box('rack', -CW + .02, 1.0, -CW + .34, 2.2, .32, .38, M['woodL'], .015, 1)
for z in (1.02, 2.18):
    box('rack', -CW + .02, z - .02, -CW + .34, z + .02, 0, .38, M['woodL'], .01, 1)
for k, (z, m) in enumerate(((1.25, 'red'), (1.6, 'blue'), (1.95, 'yellow'))):
    for d in (-.06, .06):
        put_cushion('shoe', M[m], (-CW + .18, .44 if k == 1 else .1, z + d), .28, .1, .1, yaw=pi / 2, pinch=.3, round_=.6)
# a column radiator (right wall)
for k in range(14):
    put_tube('rad', [(CW - .12, .18, 9.0 + k * .09), (CW - .12, .85, 9.0 + k * .09)], .035, M['white'], 8)
for y in (.2, .83):
    put_tube('rad_b', [(CW - .12, y, 8.95), (CW - .12, y, 10.25)], .03, M['white'], 6)
for z in (9.0, 10.2):
    put_lathe('rad_ft', [(0, 0), (.04, 0), (.035, .18), (0, .18)], M['white'], (CW - .12, 0, z), 8)
# wall sconces with tulip shades
for z in (6.5, 15.5, 21.0):
    for s in (-1, 1):
        x = s * (CW - .04)
        box('sconce', x - .03, z - .07, x + .03, z + .07, 2.45, 2.65, M['gold'], .01, 1)
        put_tube('sconce_arm', [(x, 2.55, z), (x - s * .18, 2.6, z), (x - s * .22, 2.72, z)], .015, M['gold'], 5)
        put_lathe('sconce_sh', [(.02, 0), (.06, .02), (.12, .14), (.13, .2), (.11, .2)], M['shade'], (x - s * .22, 2.66, z), 14)
        ball('sconce_b', x - s * .22, 2.78, z, .05, M['lamp'], seg=8)
# six framed pictures (same places as the game's), each a little painting
ART = ['castle', 'heart', 'cat', 'sea', 'saltire', 'flower']
for i in range(6):
    s = 1 if i % 2 else -1
    x = s * (CW - .03)
    z = 3.5 + i * 3.6
    box('pframe', x - .04, z - .37, x + .04, z + .37, 1.3, 2.2, M['gold'] if i % 3 else M['woodD'], .02, 2)
    xc = x - s * .05
    box('pcanvas', xc - .01, z - .3, xc + .01, z + .3, 1.38, 2.12, M['canvas'], 0)
    xa = xc - s * .015
    a = ART[i]
    if a == 'castle':
        box('pa', xa - .005, z - .3, xa + .005, z + .3, 1.75, 2.12, M['skyP'], 0)
        ball('pa', xa, 1.45, z, .32, M['hill'], (.05, .6, 1.0), 12)
        for dz, h in ((-.12, .2), (0, .28), (.12, .22)):
            box('pa', xa - s * .01 - .006, z + dz - .05, xa - s * .01 + .006, z + dz + .05, 1.62, 1.62 + h, M['catG'], 0)
    elif a == 'heart':
        box('pa', xa - .005, z - .3, xa + .005, z + .3, 1.38, 2.12, M['pink'], 0)
        V, F = extrude2d(heart_pts(.2), .02)
        mk('pa', xf(V, (xa - s * .01, 1.76, z), yaw=pi / 2), F, M['red'])
    elif a == 'cat':
        box('pa', xa - .005, z - .3, xa + .005, z + .3, 1.38, 2.12, M['yellow'], 0)
        ball('pa', xa - s * .01, 1.74, z, .17, M['catG'], (.15, .9, 1.0), 12)
        for d in (-1, 1):
            V, F = extrude2d([(-.06, 0), (.06, 0), (0, .12)], .02)
            mk('pa', xf(V, (xa - s * .012, 1.86, z + d * .1), yaw=pi / 2), F, M['catG'])
            ball('pa', xa - s * .03, 1.78, z + d * .06, .025, M['black'], seg=6)
    elif a == 'sea':
        box('pa', xa - .005, z - .3, xa + .005, z + .3, 1.38, 1.7, M['blue'], 0)
        box('pa', xa - .005, z - .3, xa + .005, z + .3, 1.7, 2.12, M['orange'], 0)
        ball('pa', xa - s * .01, 1.72, z + .1, .1, M['yellow'], (.1, 1, 1), 10)
        V, F = extrude2d([(-.08, 0), (.1, 0), (0, .22)], .02)
        mk('pa', xf(V, (xa - s * .015, 1.55, z - .08), yaw=pi / 2), F, M['white'])
    elif a == 'saltire':
        box('pa', xa - .005, z - .3, xa + .005, z + .3, 1.38, 2.12, M['blue'], 0)
        for sg in (-1, 1):
            V, F = extrude2d([(-.3, -.33 * sg - .04), (-.3, -.33 * sg + .04), (.3, .33 * sg + .04), (.3, .33 * sg - .04)], .01)
            mk('pa', xf(V, (xa - s * .012, 1.75, z), yaw=pi / 2), F, M['white'])
    else:
        box('pa', xa - .005, z - .3, xa + .005, z + .3, 1.38, 2.12, M['skyP'], 0)
        put_tube('pa', [(xa - s * .02, 1.42, z), (xa - s * .02, 1.85, z)], .015, M['stem'], 4)
        for k in range(6):
            ang = k / 6 * 2 * pi
            ball('pa', xa - s * .02, 1.9 + .07 * sin(ang), z + .07 * cos(ang), .05, M['pink'], seg=8)
        ball('pa', xa - s * .025, 1.9, z, .04, M['yellow'], seg=8)
# a tartan runner down the hall, in three pieces (the creaky boards at z 4-6.4 and 17.6-19 stay bare, so they show)
for z0, z1 in ((1.2, 3.75), (6.65, 17.35), (19.25, 22.9)):
    box('runner', -.85, z0, .85, z1, 0, .025, M['tartR'], .01, 1)
    for xx in (-.5, .5):
        box('tart', xx - .07, z0 + .02, xx + .07, z1 - .02, .025, .03, M['tartG'], 0)
    box('tart', -.04, z0 + .02, .04, z1 - .02, .025, .031, M['tartY'], 0)
    z = z0 + .4
    while z < z1 - .3:
        box('tart', -.83, z - .08, .83, z + .08, .025, .029, M['tartB'], 0)
        z += 1.0
    for k in range(int((.85 * 2) / .12)):
        xx = -.8 + k * .12
        for zz, sg in ((z0, -1), (z1, 1)):
            put_tube('fringe', [(xx, .01, zz), (xx, .01, zz + sg * .1)], .01, M['tartY'], 4, False)

# ---------------- her room ----------------
# the sleigh bed against the left wall (the game's solid: x -6.9..-3.5, z 35.4..37.9), Fadwa fast asleep in it
bx0, bx1, bz0, bz1 = -6.8, -3.6, 35.5, 37.7
box('bed', bx0, bz0, bx1, bz1, .18, .42, M['wood'], .06, 3)
for x in (bx0 + .1, bx1 - .1):
    for z in (bz0 + .1, bz1 - .1):
        put_lathe('bed_leg', [(0, 0), (.06, 0), (.07, .05), (.05, .18), (0, .18)], M['woodD'], (x, 0, z), 10)
# headboard (curved sleigh scroll) and a low footboard
prof = [(0, .3), (.0, 1.25), (.06, 1.38), (.18, 1.42), (.26, 1.34)]
for zz in (bz0, bz1 - .1):
    pass
box('headb', bx0 - .12, bz0 - .05, bx0 + .02, bz1 + .05, .3, 1.25, M['wood'], .05, 3)
put_tube('headb_roll', [(bx0 - .05, 1.28, bz0 - .07), (bx0 - .05, 1.28, bz1 + .07)], .11, M['wood'], 14)
box('footb', bx1 - .1, bz0 - .05, bx1 + .04, bz1 + .05, .3, .72, M['wood'], .04, 3)
put_tube('footb_roll', [(bx1 + .02, .74, bz0 - .07), (bx1 + .02, .74, bz1 + .07)], .07, M['wood'], 12)
put_cushion('mattress', M['sheet'], ((bx0 + bx1) / 2, .55, (bz0 + bz1) / 2), 3.0, .26, 2.0, pinch=.15, round_=.35)
# pillows, and her: head on the pillow, hijab, closed eyes and a little smile
put_cushion('pillow', M['pillow'], (-6.28, .78, 36.6), .55, .2, .95, pinch=.5, round_=.55)
put_cushion('pillow2', M['duvetS'], (-6.45, .86, 37.25), .42, .2, .5, roll=.5, pinch=.5, round_=.55)
ball('hijab', -6.26, .92, 36.6, .2, M['hijab'], (1.05, .95, 1.1), 18)
put_cushion('hijab_drape', M['hijab'], (-6.0, .8, 36.6), .4, .14, .52, pinch=.4, round_=.6)
ball('face', -6.16, .97, 36.6, .15, M['skin'], (1, .9, .98), 18)
for d in (-1, 1):
    put_tube('eye', [(-6.1 + .02 * k - .02, 1.1 - .012 * (1 - abs(k - 1)), 36.6 + d * .055 + (k - 1) * .02) for k in range(3)], .008, M['lash'], 4, False)
    ball('cheek', -6.08, 1.06, 36.6 + d * .085, .025, M['pink'], (1, .4, 1), 8)
put_tube('smile', [(-6.03, 1.07, 36.6 - .035), (-6.01, 1.065, 36.6), (-6.03, 1.07, 36.6 + .035)], .007, M['lash'], 4, False)
# the duvet with her shape under it, folded back at the top
put_cushion('body', M['duvet'], (-4.9, .78, 36.6), 1.9, .3, .62, pinch=.3, round_=.7)
put_cushion('duvet', M['duvet'], (-4.75, .7, 36.6), 2.25, .18, 2.15, pinch=.15, round_=.45)
put_cushion('duvet_fold', M['sheet'], (-5.78, .82, 36.6), .34, .12, 2.1, pinch=.2, round_=.5)
for k in range(5):
    ball('dot', -5.2 + k * .35, .84, 36.0 + (k % 2) * 1.1, .07, M['duvetS'], (1, .3, 1), 8)
# bedside table with a turned lamp and a glass of water
box('bst', -6.9, 34.55, -6.25, 35.25, .0, .62, M['woodL'], .04, 3)
box('bst_d', -6.26, 34.62, -6.22, 35.18, .3, .5, M['woodL'], .01, 1)
ball('bst_k', -6.21, .4, 34.9, .025, M['gold'], seg=8)
put_lathe('lamp_base', [(0, 0), (.1, 0), (.11, .02), (.06, .08), (.09, .22), (.04, .34), (.02, .4), (0, .4)], M['potB'], (-6.6, .62, 34.9), 18)
put_lathe('lamp_sh', [(.08, 0), (.2, -.02), (.24, -.26), (.22, -.27), (.07, -.02)], M['shade'], (-6.6, 1.2, 34.9), 22)
ball('lamp_bulb', -6.6, 1.05, 34.9, .06, M['lamp'], seg=10)
put_lathe('glass', [(0, 0), (.035, 0), (.04, .12), (.036, .12), (.03, .01), (0, .01)], M['glass'], (-6.4, .62, 35.15), 12)
# the wardrobe (the game's solid: x -6.85..-4.35, z 24..25.1): two doors, a cornice, turned feet
wx0, wx1, wz0, wz1 = -6.8, -4.4, 24.05, 24.95
box('ward', wx0, wz0, wx1, wz1, .14, 2.6, M['woodL'], .04, 3)
box('ward_c', wx0 - .06, wz0 - .02, wx1 + .06, wz1 + .06, 2.6, 2.72, M['wood'], .03, 2)
box('ward_b', wx0 - .03, wz0, wx1 + .03, wz1 + .03, .1, .2, M['wood'], .03, 2)
for x0, x1 in ((wx0 + .08, (wx0 + wx1) / 2 - .02), ((wx0 + wx1) / 2 + .02, wx1 - .08)):
    box('ward_door', x0, wz1, x1, wz1 + .04, .3, 2.48, M['woodL'], .02, 2)
    box('ward_pan', x0 + .12, wz1 + .03, x1 - .12, wz1 + .06, .5, 1.3, M['woodL'], .02, 2)
    box('ward_pan', x0 + .12, wz1 + .03, x1 - .12, wz1 + .06, 1.45, 2.3, M['woodL'], .02, 2)
for s in (-1, 1):
    ball('ward_k', (wx0 + wx1) / 2 + s * .12, 1.35, wz1 + .07, .04, M['gold'], seg=10)
for x in (wx0 + .1, wx1 - .1):
    for z in (wz0 + .1, wz1 - .1):
        put_lathe('ward_ft', [(0, 0), (.06, 0), (.07, .05), (.05, .1), (0, .1)], M['wood'], (x, 0, z), 10)
for k, c in enumerate(('pink', 'blue', 'yellow')):  # hat boxes on top
    put_lathe('hatbox', [(0, 0), (.22 - k * .03, 0), (.22 - k * .03, .18), (0, .18)], M[c], (-6.2 + k * .55, 2.72, 24.5), 18)
# a dresser with a round mirror (by the doorway, right side)
box('dresser', 2.7, 24.05, 4.5, 24.6, .1, .95, M['white'], .04, 3)
for y0 in (.2, .55):
    box('dr_dr', 2.78, 24.6, 4.42, 24.64, y0, y0 + .3, M['white'], .02, 2)
    for x in (3.2, 4.0):
        ball('dr_k', x, y0 + .15, 24.66, .03, M['gold'], seg=8)
put_lathe('mirror_f', [(0, 0), (.5, 0), (.5, .06), (0, .06)], M['gold'], (3.6, 1.7, 24.08), 32, pitch=pi / 2)
put_lathe('mirror', [(0, 0), (.44, 0), (.44, .065), (0, .065)], M['mirror'], (3.6, 1.7, 24.08), 32, pitch=pi / 2)
put_lathe('perfume', [(0, 0), (.06, 0), (.07, .08), (.04, .12), (.02, .15), (.03, .2), (0, .2)], M['pink'], (3.0, .95, 24.35), 12)
put_lathe('vase', [(0, 0), (.06, 0), (.09, .1), (.05, .22), (.07, .26), (0, .25)], M['blue'], (4.2, .95, 24.33), 14)
for k in range(4):
    a = k * 1.6
    tip = (4.2 + cos(a) * .08, 1.38 + (k % 2) * .06, 24.33 + sin(a) * .06)
    put_tube('stem', [(4.2, 1.15, 24.33), tip], .007, M['stem'], 4, False)
    for p in range(5):
        b = p / 5 * 2 * pi
        ball('petal', tip[0] + cos(b) * .03, tip[1], tip[2] + sin(b) * .03, .026, M['pink' if k % 2 else 'yellow'], (1, .4, 1), 8)
# the sash window in the back wall (game: centre x -1, y 2.4, 2.6 x 1.9): the night outside, the castle on its rock
wxc, wyc, ww, wh = -1.0, 2.4, 2.6, 1.9
zb = RL + .02
box('win_sky', wxc - ww / 2, zb + .6, wxc + ww / 2, zb + .62, wyc - wh / 2, wyc + wh / 2, M['night'], 0)
ball('moon', wxc + .75, wyc + .5, zb + .55, .2, M['moon'], (1, 1, .2), 16)
random.seed(4)
for k in range(18):
    ball('star', wxc - 1.2 + random.random() * 2.4, wyc + random.random() * .9, zb + .58, .018, M['star'], seg=6)
ball('rockv', wxc - .3, wyc - 1.1, zb + .5, .95, M['rockN'], (1.0, .9, .2), 16)
for dx, w, h in ((-.75, .3, .35), (-.42, .24, .5), (-.15, .32, .3), (.12, .2, .42)):
    box('castv', wxc + dx - w / 2, zb + .44, wxc + dx + w / 2, zb + .46, wyc - .55, wyc - .55 + h, M['castN'], 0)
    for k in range(int(w / .1)):
        box('winv', wxc + dx - w / 2 + .05 + k * .1, zb + .43, wxc + dx - w / 2 + .09 + k * .1, zb + .44, wyc - .5 + h * .5, wyc - .45 + h * .5, M['winN'], 0)
box('win_glass', wxc - ww / 2, zb - .03, wxc + ww / 2, zb - .02, wyc - wh / 2, wyc + wh / 2, M['glass'], 0)
f = .1
for a, b, c, d in ((wxc - ww / 2 - f, wxc - ww / 2, wyc - wh / 2 - f, wyc + wh / 2 + f), (wxc + ww / 2, wxc + ww / 2 + f, wyc - wh / 2 - f, wyc + wh / 2 + f),
                   (wxc - ww / 2, wxc + ww / 2, wyc - wh / 2 - f, wyc - wh / 2), (wxc - ww / 2, wxc + ww / 2, wyc + wh / 2, wyc + wh / 2 + f),
                   (wxc - .04, wxc + .04, wyc - wh / 2, wyc + wh / 2), (wxc - ww / 2, wxc + ww / 2, wyc - .05, wyc + .05),
                   (wxc - ww / 4 - .02, wxc - ww / 4 + .02, wyc - wh / 2, wyc + wh / 2), (wxc + ww / 4 - .02, wxc + ww / 4 + .02, wyc - wh / 2, wyc + wh / 2)):
    box('win_f', a, RL - .14, b, RL, c, d, M['white'], .02, 2)
box('win_sill', wxc - ww / 2 - .25, RL - .36, wxc + ww / 2 + .25, RL, wyc - wh / 2 - .2, wyc - wh / 2 - .08, M['white'], .03, 2)
# folding Edinburgh shutters at both sides of the window, and fairy lights round the frame
for s in (-1, 1):
    for k in range(2):
        x0 = wxc + s * (ww / 2 + .12 + k * .32)
        box('shutter', min(x0, x0 + s * .3), RL - .12 - k * .05, max(x0, x0 + s * .3), RL - .06 - k * .05, wyc - wh / 2 - .05, wyc + wh / 2 + .05, M['white'], .02, 2)
        for y0 in (wyc - wh / 2 + .1, wyc + .1):
            box('shutter_p', min(x0, x0 + s * .3) + .05, RL - .14 - k * .05, max(x0, x0 + s * .3) - .05, RL - .11 - k * .05, y0, y0 + .7, M['white'], .015, 2)
pts = []
for k in range(41):
    t = k / 40
    pts.append((wxc - ww / 2 - .2 + t * (ww + .4), wyc + wh / 2 + .2 - .12 * sin(t * pi * 4) ** 2, RL - .16))
put_tube('fairy_w', pts, .006, M['black'], 4, False)
for k in range(0, 41, 3):
    ball('fairy', pts[k][0], pts[k][1] - .04, pts[k][2], .035, M['fairy'], seg=8)
# a snake plant and a big leafy plant by the window
def pot(name, x, y, z, r, h, m, seg=18):
    put_lathe(name, [(0, 0), (r * .72, 0), (r * .78, .04 * h / .3), (r * .95, h * .8), (r * 1.08, h * .82), (r * 1.1, h), (r * .92, h), (r * .9, h * .9), (0, h * .9)],
              m, (x, y, z), seg)
    put_lathe(name + '_soil', [(0, 0), (r * .9, 0), (r * .85, .015), (0, .03)], M['soil'], (x, y + h * .86, z), seg)


def big_plant(x, z, s=1.0):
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
        put_leaf('pl_leaf', M['leaf' if k % 2 else 'leafD'], tip, math.atan2(cos(a), sin(a)), .35 - layer * .2, (.42 - layer * .05) * s,
                 (.28 - layer * .03) * s, curl=.3, fold=.3, n=7, mw=3, heart=True)


def snake_plant(x, z, s=1.0):
    pot('sp_pot', x, 0, z, .22 * s, .4 * s, M['potB'])
    for k in range(9):
        a = k * 2.399
        L = (.7 + random.random() * .5) * s
        put_leaf('sp_leaf', M['leafD'], (x + cos(a) * .07, .36 * s, z + sin(a) * .07), math.atan2(cos(a), sin(a)),
                 1.35 + random.random() * .12, L, .13 * s, curl=-.05, fold=.15, n=6, mw=2)


big_plant(6.3, 37.2, 1.0)
snake_plant(-2.9, 37.5, .9)
# the bookshelf on the right wall (game: x 6.67..6.97, z 27.9..30.1, 1.6 high), three jars on top
box('shelf', 6.62, 27.9, 6.98, 30.1, 0, 1.6, M['woodL'], .03, 2)
for y in (.05, .55, 1.05):
    box('shelf_in', 6.6, 28.0, 6.62, 30.0, y, y + .45, M['woodD'], 0)
    z = 28.04
    k = 0
    while z < 29.92:
        t = random.choice((.06, .08, .1))
        hh = random.choice((.32, .36, .4))
        tilt = .12 if random.random() < .08 else 0
        box('book', 6.66, z, 6.92, z + t, y, y + hh, BOOKS[(k * 3 + int(y * 7)) % 5], .01, 1)
        z += t + .01
        k += 1
    box('shelf_b', 6.6, 27.95, 6.98, 30.05, y + .45, y + .5, M['woodL'], .01, 1)
for i, c in enumerate(('pink', 'blue', 'yellow')):
    put_lathe('jar', [(0, 0), (.09, 0), (.1, .03), (.1, .24), (.07, .28), (.07, .3), (0, .3)], M['glass'], (6.75, 1.6, 28.3 + i * .7), 16)
    put_lathe('jar_in', [(0, 0), (.08, 0), (.08, .16), (0, .16)], M[c], (6.75, 1.61, 28.3 + i * .7), 12)
    put_lathe('jar_lid', [(0, 0), (.08, 0), (.08, .04), (0, .05)], M['gold'], (6.75, 1.9, 28.3 + i * .7), 12)
# a cast-iron fireplace with a tiled surround and a warm fire (right wall)
fz0, fz1 = 32.6, 34.8
box('mantel', 6.45, fz0 - .15, 7.0, fz1 + .15, 1.25, 1.35, M['white'], .03, 2)
for z in (fz0, fz1 - .3):
    box('fp_leg', 6.65, z, 7.0, z + .3, 0, 1.25, M['white'], .03, 2)
box('fp_tile', 6.92, fz0 + .3, 6.98, fz1 - .3, 0, 1.25, M['tile'], .01, 1)
box('fp_iron', 6.8, fz0 + .55, 6.96, fz1 - .55, .1, .95, M['iron'], .03, 2)
put_lathe('fp_arch', [(0, 0), (.55, 0), (.55, .05), (0, .05)], M['brick'], (6.79, .55, (fz0 + fz1) / 2), 20, pitch=pi / 2, yaw=-pi / 2)
box('hearth', 6.2, fz0 - .1, 7.0, fz1 + .1, 0, .06, M['tile'], .02, 2)
for k in range(5):
    put_cushion('flame', M['fire' if k % 2 else 'fireY'], (6.78, .3, (fz0 + fz1) / 2 - .3 + k * .15), .12, .28 + (k % 3) * .08, .1, pinch=.6, round_=.8)
for k, c in enumerate(('red', 'potB', 'gold')):  # things on the mantel
    put_lathe('m_th', [(0, 0), (.07, 0), (.08, .1), (.05, .2), (0, .22)], M[c], (6.75, 1.35, fz0 + .2 + k * .4), 14)
put_lathe('clock', [(0, 0), (.16, 0), (.16, .08), (0, .08)], M['gold'], (6.75, 1.52, (fz0 + fz1) / 2), 22, pitch=pi / 2, yaw=-pi / 2)
put_lathe('clock_f', [(0, 0), (.13, 0), (.13, .085), (0, .085)], M['white'], (6.75, 1.52, (fz0 + fz1) / 2), 22, pitch=pi / 2, yaw=-pi / 2)
# Mr Whiskers' cat bed (game: centre 5.6, 25.4): a round puffy bed with a cushion and a ball of wool
put_lathe('catbed', [(0, 0), (.5, 0), (.6, .06), (.62, .16), (.56, .24), (.46, .2), (.42, .1), (0, .08)], M['catbed'], (5.6, 0, 25.4), 28)
put_cushion('catbed_c', M['catbedI'], (5.6, .12, 25.4), .78, .1, .78, pinch=.4, round_=.8)
ball('wool', 5.0, .1, 26.0, .1, M['pink'], seg=14)
put_tube('wool_t', [(5.0, .02, 26.1), (4.8, .01, 26.3), (4.6, .01, 26.2)], .01, M['pink'], 4, False)
# the foam puzzle play mat round the six mission squares (game: base 6 x 4.2 at z 30.5): jigsaw tiles in pastel
FOAMS = [M['foamA'], M['foamB'], M['foamC'], M['foamD']]


def jig(x0, z0, s, k):
    """one interlocking foam tile: a square with round knobs out on its +x and +z sides"""
    P = []
    for side in range(4):
        for i in range(12):
            t = i / 12
            if side == 0:
                P.append((t * s, 0))
            elif side == 2:
                P.append((s - t * s, s))
            elif side == 3:
                P.append((0, s - t * s))
            else:
                P.append((s, t * s))
            if side in (1, 2) and i == 4:  # a knob in the middle of the side
                for j in range(1, 10):
                    a = pi - j / 10 * pi
                    c = .5 * s
                    if side == 1:
                        P.append((s + .11 * s * sin(pi - a), c + .1 * s * cos(pi - a)))
                    else:
                        P.append((c - .1 * s * cos(pi - a), s + .11 * s * sin(pi - a)))
    V, F = extrude2d(P, .02)
    mk('foam', xf(V, (x0, .012 + (k % 2) * .004, z0), pitch=pi / 2), F, FOAMS[k % 4])


k = 0
for zz in (27.4, 32.6):
    for i in range(8):
        jig(-4.0 + i, zz, 1.0, k)
        k += 1
for i in range(4):
    for xx in (-4.0, 3.0):
        jig(xx, 28.4 + i * 1.05, 1.05, k)
        k += 1
box('mat_under', -3.0, 28.4, 3.0, 32.6, 0, .015, M['white'], .005, 1)
# a round rug by the bed
put_lathe('rug', [(0, 0), (1.15, 0), (1.17, .015), (0, .02)], M['pink'], (-5.4, 0, 33.75), 40)
put_lathe('rug2', [(0, .016), (.8, .016), (.8, .024), (0, .026)], M['catbedI'], (-5.4, 0, 33.75), 40)

# ---------------- preview-only stand-ins for the mission's own things (not exported) ----------------
PREV = []
if not globals().get('EXPORT'):
    tc = [(255, 111, 165), (127, 212, 255), (255, 211, 107), (140, 245, 176), (199, 155, 255), (255, 138, 92)]
    for i in range(6):
        x, z = (i % 3 - 1) * 1.9, 29.55 + (i // 3) * 1.9
        PREV.append(box('pv_tile', x - .85, z - .85, x + .85, z + .85, .02, .07, mat('pv%d' % i, tc[i], .4, emit=.6 if i == 2 else 0), .02, 1))
    PREV.append(box('pv_safe', 3.0, 36.75, 4.2, 37.55, 0, 1.2, mat('pv_safe', (74, 79, 92), .4), .04, 2))
    PREV.append(ball('pv_cat', 3.6, 1.42, 37.1, .32, mat('pv_cat', (240, 152, 58), .7), (1.1, .6, 1.1), 14))

# ---------------- light: a warm lamp-lit night (bedside lamp, sconces, fire, moonlight through the window) ----------------
w = sc.world or bpy.data.worlds.new('ff_world')
sc.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
bgn.inputs[0].default_value = lin((60, 70, 120))
bgn.inputs[1].default_value = .5
for nm, pos, col_, e, r in (('ff_room', (0, 3.4, 31), (1, .82, .6), 900, 1.0), ('ff_hall', (0, 3.0, 12), (1, .84, .62), 700, 1.0),
                            ('ff_bedl', (-6.6, 1.1, 34.9), (1, .7, .4), 120, .1), ('ff_fire', (6.5, .5, 33.7), (1, .5, .2), 150, .2),
                            ('ff_moon', (-1, 2.4, 37.2), (.6, .7, 1), 200, .8), ('ff_hall2', (0, 3.0, 4), (1, .84, .62), 300, 1.0)):
    ld = bpy.data.lights.new(nm, 'POINT')
    ld.energy = e
    ld.color = col_
    ld.shadow_soft_size = r
    lo = bpy.data.objects.new(nm, ld)
    lo.location = G(*pos)
    col.objects.link(lo)
sc.render.engine = 'BLENDER_EEVEE'
for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('gtao_distance', 1.0),
                  ('use_fast_gi', True), ('taa_render_samples', 32)):
    try:
        setattr(sc.eevee, attr, val)
    except Exception:
        pass
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = .5
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, 100
sc.render.use_compositing = False

meshes = [o for o in col.objects if o.type == 'MESH']
if globals().get('EXPORT'):
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.convert(target='MESH')
    groups = {}
    for o in [o for o in col.objects if o.type == 'MESH']:
        groups.setdefault(o.data.materials[0].name, []).append(o)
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
    cam_d = bpy.data.cameras.new('ff_cam')
    cam_d.lens = globals().get('LENS', 22)
    cam = bpy.data.objects.new('ff_cam', cam_d)
    col.objects.link(cam)
    sc.camera = cam

    def shot(name, loc, target):
        cam.location = G(*loc)
        cam.rotation_euler = (G(*target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, name)
        bpy.ops.render.render(write_still=True)

    shots = globals().get('SHOTS', 'ab')
    for key, loc, tgt in (('a', (0, 6.0, 22.5), (-.5, .6, 33.5)),    # into her room from the hall door, as the game camera sees it
                          ('b', (0, 3.4, -1.2), (0, .8, 9)),           # down the hall from the front door
                          ('c', (4.5, 3.2, 27), (-5.5, .8, 36.5)),     # Fadwa asleep, the window
                          ('d', (-3, 3.0, 33), (6.8, 1.0, 31))):       # the fireplace and the bookshelf
        if key in shots:
            shot('fadwaflat_fn_%s.png' % key, loc, tgt)
    result = {'ok': True, 'objects': len(meshes), 'faces': sum(len(o.data.polygons) for o in meshes)}
