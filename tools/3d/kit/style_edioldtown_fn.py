# Edinburgh Old Town (edinburgh_oldtown), style B ("Cartoon" in the game).
# Builds its own scene "style_edioldtown" (nothing else in the file is touched). Everything is written in GAME coordinates
# (x right, y up, z south); G() turns them into Blender's (x, -z, y), which the y-up glTF export turns back, so the game
# adds the model at the origin, unrotated.
# Input: style_edioldtown_data.json next to this script: the place exactly as the game builds it (city_edioldtown.json
# after prepareEdi: footprints, heights, the castle plateau, the esplanade ramp, the trees and lamps the game places).
# Every building keeps its footprint and height, so collision (blds), groundAt and the missions stay exactly as they are.
# Run as is -> preview renders in kit/preview/ (SHOTS='abcd', NIGHT=1 for night). EXPORT=<path.glb> -> joins meshes by
# material and exports. Trees, lamps and bushes are exported once each as "proto_*" nodes; the game instances them
# (tools/3d/v20/edinburgh_v20.js) at the positions in EO_TREES / EO_LAMPS.
# Without Blender: `python3 style_edioldtown_fn.py <out.glb>` builds the same geometry in plain Python and writes the GLB
# itself (one mesh per material, same names), so the place can be rebuilt even when Blender is busy.
import math, os, sys, json, random
from math import sin, cos, pi, atan2, hypot, sqrt
try:
    import bpy
    from mathutils import Vector, Matrix
    from mathutils.geometry import tessellate_polygon
    HAVE_BPY = True
except ImportError:
    HAVE_BPY = False

    class Vector:
        __slots__ = ('v',)

        def __init__(s, v=(0, 0, 0)):
            s.v = tuple(float(a) for a in v)

        def __len__(s):
            return len(s.v)

        def __iter__(s):
            return iter(s.v)

        def __getitem__(s, i):
            return s.v[i]
        x = property(lambda s: s.v[0])
        y = property(lambda s: s.v[1])
        z = property(lambda s: s.v[2] if len(s.v) > 2 else 0.0)

        def __add__(s, o):
            return Vector([a + b for a, b in zip(s.v, o)])
        __radd__ = __add__

        def __sub__(s, o):
            return Vector([a - b for a, b in zip(s.v, o)])

        def __neg__(s):
            return Vector([-a for a in s.v])

        def __mul__(s, k):
            return Vector([a * k for a in s.v])
        __rmul__ = __mul__

        def __truediv__(s, k):
            return Vector([a / k for a in s.v])

        def dot(s, o):
            return sum(a * b for a, b in zip(s.v, o))

        def cross(s, o):
            a, b = s.v, tuple(o)
            return Vector((a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]))

        @property
        def length(s):
            return math.sqrt(sum(a * a for a in s.v))

        def normalized(s):
            l = s.length or 1
            return Vector([a / l for a in s.v])

        def normalize(s):
            l = s.length or 1
            s.v = tuple(a / l for a in s.v)

    def _earcut(P):
        """ear clipping of a simple polygon given as a list of (x, y, index)"""
        def ar(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if sum(P[i][0] * P[i - 1][1] - P[i - 1][0] * P[i][1] for i in range(len(P))) > 0:
            P = P[::-1]   # counter-clockwise, so ears have ar() > 0
        out = []
        V = list(P)
        guard = 0
        while len(V) > 3 and guard < 10 * len(P) + 100:
            guard += 1
            n = len(V)
            ear = False
            for i in range(n):
                a, b, c = V[i - 1], V[i], V[(i + 1) % n]
                if ar(a, b, c) <= 1e-12:
                    continue
                ok = True
                for q in V:
                    if q is a or q is b or q is c or (q[0] == a[0] and q[1] == a[1]) or (q[0] == b[0] and q[1] == b[1]) or (q[0] == c[0] and q[1] == c[1]):
                        continue
                    if ar(a, b, q) >= 0 and ar(b, c, q) >= 0 and ar(c, a, q) >= 0:
                        ok = False
                        break
                if ok:
                    out.append((a[2], b[2], c[2]))
                    del V[i]
                    ear = True
                    break
            if not ear:  # degenerate leftovers: clip anyway
                out.append((V[-1][2], V[0][2], V[1][2]))
                del V[0]
        if len(V) == 3:
            out.append((V[0][2], V[1][2], V[2][2]))
        return out

    def tessellate_polygon(loops):
        pts = []
        rings = []
        for L in loops:
            r = []
            for p in L:
                r.append((p[0], p[1], len(pts)))
                pts.append(p)
            rings.append(r)
        outer = rings[0]
        sa = lambda r: sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))
        if sa(outer) < 0:
            outer = outer[::-1]
        holes = [h if sa(h) < 0 else h[::-1] for h in rings[1:] if len(h) > 2]
        holes.sort(key=lambda h: -max(q[0] for q in h))
        poly = list(outer)

        def seg_x(a, b, c, d):
            def o(p, q, r):
                return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
            return (o(a, b, c) * o(a, b, d) < 0) and (o(c, d, a) * o(c, d, b) < 0)
        for h in holes:
            j = max(range(len(h)), key=lambda k: h[k][0])
            M = h[j]
            best = None
            for i, q in enumerate(poly):
                d = (q[0] - M[0]) ** 2 + (q[1] - M[1]) ** 2
                if best is not None and d >= best[0]:
                    continue
                bad = False
                for k in range(len(poly)):
                    a, b = poly[k - 1], poly[k]
                    if a is q or b is q:
                        continue
                    if seg_x(M, q, a, b):
                        bad = True
                        break
                if not bad:
                    for k in range(len(h)):
                        a, b = h[k - 1], h[k]
                        if a is M or b is M:
                            continue
                        if seg_x(M, q, a, b):
                            bad = True
                            break
                if not bad:
                    best = (d, i)
            if best is None:
                continue
            i = best[1]
            poly = poly[:i + 1] + h[j:] + h[:j + 1] + poly[i:]
        return _earcut(poly)

random.seed(7)
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit') if HAVE_BPY else os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(KIT, 'preview')
if HAVE_BPY:
    os.makedirs(OUT, exist_ok=True)
# which place: oldtown (default), dean (Dean Village) or uni (Heriot-Watt); the thin wrappers style_edidean_fn.py and
# style_ediuni_fn.py set it (EO_PLACE in the environment, or PLACE in the globals when run inside Blender)
PLACE = globals().get('PLACE') or os.environ.get('EO_PLACE') or 'oldtown'
OLD = PLACE == 'oldtown'
D = json.load(open(os.path.join(KIT, 'style_edi%s_data.json' % PLACE)))
SCN = 'style_edioldtown'
if HAVE_BPY:
    sc = bpy.data.scenes.get(SCN)
    if sc:
        for o in list(sc.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        sc = bpy.data.scenes.new(SCN)
    bpy.context.window.scene = sc
    col = sc.collection
NIGHT = bool(globals().get('NIGHT'))
LITE = globals().get('LITE', 0)  # 1: skip far details (fast previews)


def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)


MATS = {}
MPAR = {}


def mat(name, rgb, rough=.6, coat=0.0, sheen=0.0, emit=0.0, spec=.4, metal=0.0):
    key = 'eo_' + name
    if key in MATS:
        return MATS[key]
    MPAR[key] = dict(rgb=rgb, rough=rough, coat=coat, sheen=sheen, emit=emit, metal=metal)
    if not HAVE_BPY:
        MATS[key] = key
        return key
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
    b.inputs['Metallic'].default_value = metal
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


# ---------------- palette: warm sandstone and grey stone, slate, painted doors and shopfronts ----------------
FAC = dict(  # facade stones and harls
    sandA=(242, 206, 148), sandB=(234, 190, 128), sandC=(248, 222, 170), sandR=(222, 150, 112),
    greyA=(214, 204, 186), greyB=(196, 184, 168), ochre=(252, 206, 108), cream=(253, 240, 208),
    pink=(252, 180, 168), sage=(196, 224, 166), blueg=(172, 210, 232), lav=(214, 192, 236), mint=(176, 230, 204),
    castle=(222, 206, 178), castleB=(204, 188, 162),
    white=(246, 244, 238), hwGrey=(214, 218, 222), hwBrick=(204, 110, 84))
for k, v in FAC.items():
    mat('f_' + k, v, .85)
mat('plinth', (160, 146, 130), .85)
mat('trim', (246, 236, 214), .55, coat=.15)        # cornices, string courses, sills, window surrounds
mat('frame', (252, 250, 244), .35, coat=.3)        # painted sash frames
mat('glass', (92, 146, 200), .06, coat=.8, spec=.7)  # dark sky-blue glass (by day the same as glassL)
mat('glassL', (92, 146, 200), .06, coat=.8, spec=.7)  # the windows that light up at night (the game sets the glow)
mat('slate', (86, 98, 118), .55, coat=.2)
mat('slateD', (70, 80, 98), .55, coat=.2)
mat('lead', (128, 134, 142), .45)
mat('pot', (206, 110, 72), .55, coat=.2)
mat('roofR', (190, 96, 70), .55, coat=.2)          # a few pantiled roofs (Grassmarket)
DOORS = ['doorG', 'doorR', 'doorB', 'doorK', 'doorY']
mat('doorG', (30, 112, 72), .3, coat=.6)
mat('doorR', (178, 34, 46), .3, coat=.6)
mat('doorB', (36, 70, 140), .3, coat=.6)
mat('doorK', (34, 36, 44), .3, coat=.6)
mat('doorY', (238, 180, 40), .3, coat=.6)
SHOPS = ['shopG', 'shopR', 'shopB', 'shopP', 'shopT', 'shopK']
mat('shopG', (24, 92, 64), .35, coat=.5)
mat('shopR', (150, 30, 44), .35, coat=.5)
mat('shopB', (30, 56, 112), .35, coat=.5)
mat('shopP', (110, 56, 120), .35, coat=.5)
mat('shopT', (30, 130, 130), .35, coat=.5)
mat('shopK', (40, 42, 50), .35, coat=.5)
mat('gold', (240, 190, 70), .25, spec=.9, metal=.6)
mat('iron', (40, 44, 52), .4, coat=.3)
mat('pave', (240, 226, 200), 1.0)
mat('white', (246, 244, 238), .4, coat=.2)
mat('setts', (214, 204, 192), 1.0)
mat('kerb', (226, 220, 206), .9)
mat('grass', (92, 190, 80), .8, sheen=.3)
mat('grassD', (70, 160, 66), .8, sheen=.3)
mat('path', (236, 214, 166), 1.0)
mat('basalt', (110, 100, 96), .8)
mat('basaltL', (146, 134, 122), .8)
mat('court', (214, 204, 184), 1.0)
mat('rockV', (255, 255, 255), .85)
mat('rockF', (255, 255, 255), .9)    # the crags: faceted, coloured per face
mat('crA', (168, 150, 132), .9)
mat('crB', (140, 124, 112), .9)
mat('crC', (190, 176, 156), .9)
mat('moss', (118, 178, 84), .85, sheen=.3)   # the castle rock: white, coloured per vertex (grass melting into stone)
mat('water', (110, 190, 240), .04, coat=1.0, spec=.8)
mat('teal', (40, 140, 128), .35, coat=.4, metal=.3)
mat('flagB', (20, 90, 200), .6, sheen=.3)
mat('white', (250, 250, 250), .5)
mat('bark', (120, 84, 56), .8)
mat('leaf', (70, 176, 76), .6, sheen=.4)
mat('leafB', (104, 198, 84), .6, sheen=.4)
mat('leafD', (46, 140, 70), .6, sheen=.4)
mat('lampG', (255, 236, 170), .3, emit=1.5 if NIGHT else 0.0)
FLOW = ['flR', 'flY', 'flP', 'flW', 'flV']
mat('flR', (236, 50, 70), .5, sheen=.3)
mat('flY', (255, 206, 50), .5, sheen=.3)
mat('flP', (255, 120, 170), .5, sheen=.3)
mat('flW', (255, 250, 240), .5, sheen=.3)
mat('flV', (150, 100, 230), .5, sheen=.3)
mat('soil', (110, 74, 50), .9)


def G(x, y, z):
    return Vector((x, -z, y))


# ---------------- geometry buckets: one mesh per material (few draw calls) ----------------
class Geo:
    def __init__(s):
        s.V, s.F, s.S = [], [], []
        s.C = None   # optional vertex colours (linear rgb), the castle rock only


GEO = {}
PROTO = {}  # name -> {mat: Geo}
CUR = [GEO]


def put(mk, V, F, smooth=False):
    g = CUR[0].setdefault(mk, Geo())
    o = len(g.V)
    g.V.extend(V)
    g.F.extend([tuple(i + o for i in f) for f in F])
    g.S.extend([smooth] * len(F))


def V3(p):
    return Vector(p) if not isinstance(p, Vector) else p


def face_out(pts, n):
    """order pts (list of Vector) so the face normal points along n"""
    a, b, c = pts[0], pts[1], pts[2]
    if (b - a).cross(c - a).dot(n) < 0:
        return pts[::-1]
    return pts


def quad(mk, a, b, c, d, n=None, smooth=False):
    P = [V3(a), V3(b), V3(c), V3(d)]
    if n is not None:
        P = face_out(P, V3(n))
    put(mk, [tuple(p) for p in P], [(0, 1, 2, 3)], smooth)


def obox(mk, c, U, Up, N, hu, hv, hn, smooth=False):
    """an oriented box: centre c, unit axes U (along), Up, N (out), half sizes"""
    c, U, Up, N = V3(c), V3(U), V3(Up), V3(N)
    V = []
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                V.append(tuple(c + U * hu * i + Up * hv * j + N * hn * k))
    # index = (i+1)/2*4 + (j+1)/2*2 + (k+1)/2
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    # make every face point outwards
    cen = c
    out = []
    for f in F:
        P = [Vector(V[i]) for i in f]
        m = sum(P, Vector()) / 4
        if (P[1] - P[0]).cross(P[2] - P[0]).dot(m - cen) < 0:
            f = f[::-1]
        out.append(f)
    put(mk, V, out, smooth)


def abox(mk, x0, y0, z0, x1, y1, z1):
    obox(mk, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (1, 0, 0), (0, 1, 0), (0, 0, 1),
         abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2)


def ybox(mk, x, y0, z, hx, hy, hz, yaw):
    """box standing on y0, turned by yaw about y (yaw 0: hx along x)"""
    U = Vector((cos(yaw), 0, -sin(yaw)))
    N = Vector((sin(yaw), 0, cos(yaw)))
    obox(mk, (x, y0 + hy, z), U, (0, 1, 0), N, hx, hy, hz)


def xf(V, pos=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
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


def lathe(prof, seg=16):
    V, F = [], []
    for r, y in prof:
        for k in range(seg):
            a = k / seg * 2 * pi
            V.append((r * cos(a), y, -r * sin(a)))
    for i in range(len(prof) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F.append((a, b, b + seg, a + seg))
    return V, F


def put_lathe(mk, prof, pos, seg=16, smooth=True, **kw):
    V, F = lathe(prof, seg)
    put(mk, xf(V, pos, **kw), F, smooth)


def tube(path, radii, seg=8, cap=True):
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
            V.append(tuple(P[i] + (nx * cos(a) + ny * sin(a)) * r))
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F.append((a, a + seg, b + seg, b))
    if cap:
        F.append(tuple(range(seg)))
        F.append(tuple(range((n - 1) * seg, n * seg))[::-1])
    return V, F


def put_tube(mk, path, radii, seg=8, cap=True):
    V, F = tube(path, radii, seg, cap)
    put(mk, V, F, True)


ICO = {}


def ico_base(sub):
    """a unit icosphere: 20 faces, each split in 4 per subdivision (sub=1: 20 faces, as Blender counts)"""
    if sub in ICO:
        return ICO[sub]
    t = (1 + 5 ** .5) / 2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    V = [tuple(c / math.sqrt(sum(q * q for q in v)) for c in v) for v in V]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(sub - 1):
        mid = {}
        V = list(V)

        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                p = [(V[a][i] + V[b][i]) / 2 for i in range(3)]
                l = math.sqrt(sum(q * q for q in p))
                mid[k] = len(V)
                V.append(tuple(q / l for q in p))
            return mid[k]
        F2 = []
        for a, b, c in F:
            ab, bc, ca = m(a, b), m(b, c), m(c, a)
            F2 += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = F2
    ICO[sub] = (V, F)
    return V, F


def ico(r, sub=2, seed=0, bump=0.0):
    B, F = ico_base(sub)
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6) for _ in range(6)]
    V = []
    for x, y, z in B:
        k = 1 + bump * (sin(x * 3 + ph[0]) * sin(y * 2.6 + ph[1]) * .6 + sin(z * 4.1 + ph[2]) * .4)
        V.append((x * r * k, y * r * k, z * r * k))
    # outward winding
    F = [f if Vector(V[f[1]]).__sub__(V[f[0]]).cross(Vector(V[f[2]]) - Vector(V[f[0]])).dot(Vector(V[f[0]])) > 0 else f[::-1] for f in F]
    return V, F


def blob(mk, pos, r, s=(1, 1, 1), sub=2, seed=0, bump=.12):
    V, F = ico(r, sub, seed, bump)
    put(mk, xf(V, pos, s=s), F, True)


# ---------------- 2D helpers (game x,z) ----------------
def area2(r):
    return sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r))) / 2


def in_ring(x, z, r):
    c = False
    j = len(r) - 1
    for i in range(len(r)):
        a, b = r[i], r[j]
        if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
        j = i
    return c


def seg_dist(x, z, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dz * dz or 1
    t = max(0, min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / L2))
    return hypot(x - a[0] - dx * t, z - a[1] - dz * t)


def clean_ring(r):
    out = []
    for p in r:
        if not out or hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > .05:
            out.append((p[0], p[1]))
    if len(out) > 2 and hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < .05:
        out.pop()
    return out


def offset_ring(r, d):
    """move every edge of ring r inwards by d (outwards when d<0); r has positive area2 (outward normal (dz,-dx))"""
    n = len(r)
    out = []
    for i in range(n):
        p0, p1, p2 = r[i - 1], r[i], r[(i + 1) % n]
        e1 = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized()
        e2 = Vector((p2[0] - p1[0], p2[1] - p1[1])).normalized()
        n1 = Vector((-e1.y, e1.x))  # inward
        n2 = Vector((-e2.y, e2.x))
        m = n1 + n2
        if m.length < 1e-4:
            m = n1
        m.normalize()
        k = m.dot(n1)
        L = d / max(k, .35)
        out.append((p1[0] + m.x * L, p1[1] + m.y * L))
    return out


def ring_ok(orig, off, d):
    if len(off) < 3:
        return False
    A0, A1 = area2(orig), area2(off)
    if A1 <= 0 or A1 > A0 * 1.0001:
        return False
    per = sum(hypot(orig[i][0] - orig[i - 1][0], orig[i][1] - orig[i - 1][1]) for i in range(len(orig)))
    exp = A0 - per * d
    if exp <= 0 or abs(A1 - exp) > .25 * A0:
        return False
    return all(in_ring(x, z, orig) for x, z in off)


def tess(rings):
    loops = [[Vector((x, z, 0)) for x, z in r] for r in rings]
    return tessellate_polygon(loops)


def flat_poly(mk, rings, y, up=True):
    """a flat polygon (with holes) at height y"""
    pts = [p for r in rings for p in r]
    tris = tess(rings)
    V = [(x, y, z) for x, z in pts]
    F = []
    for t in tris:
        a, b, c = (Vector(V[i]) for i in t)
        f = tuple(t)
        if ((b - a).cross(c - a).y < 0) == up:
            f = f[::-1]
        F.append(f)
    put(mk, V, F)


def min_rect(r):
    """the smallest rectangle round ring r: (centre, u axis, half long, half short) with u along the long side"""
    best = None
    for i in range(len(r)):
        a, b = r[i - 1], r[i]
        L = hypot(b[0] - a[0], b[1] - a[1])
        if L < .5:
            continue
        ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        us = [p[0] * ux + p[1] * uz for p in r]
        vs = [-p[0] * uz + p[1] * ux for p in r]
        A = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or A < best[0]:
            best = (A, ux, uz, min(us), max(us), min(vs), max(vs))
    A, ux, uz, u0, u1, v0, v1 = best
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    cx, cz = cu * ux - cv * uz, cu * uz + cv * ux
    hu, hv = (u1 - u0) / 2, (v1 - v0) / 2
    if hv > hu:
        ux, uz, hu, hv = -uz, ux, hv, hu
    return (cx, cz), (ux, uz), hu, hv, A


# ---------------- the ground height (ediGround, as in the game) ----------------
PLAT = [tuple(p) for p in D['plateau']] if OLD else [(-1e5, -1e5), (-1e5 + 1, -1e5), (-1e5, -1e5 + 1)]
H = D['H'] if OLD else 0
GATE, MILE = (D['gate'], D['mile']) if OLD else ((1e5, 1e5), (1e5 + 1, 1e5))


def edi_ground(x, z):
    if not OLD:
        return 0.0
    P = PLAT
    inside = in_ring(x, z, P)
    d = min(seg_dist(x, z, P[i], P[(i + 1) % len(P)]) for i in range(len(P)))
    n = sin(x * .19 + z * .07) * .5 + sin(z * .23 - x * .11) * .3 + sin((x + z) * .47) * .2
    R = 20 + n * 6
    h = H if inside else (H * (1 - d / R) ** .55 if d < R else 0)
    g, m = GATE, MILE
    dx, dz = m[0] - g[0], m[1] - g[1]
    L = hypot(dx, dz) or 1
    t = ((x - g[0]) * dx + (z - g[1]) * dz) / (L * L)
    off = abs(((x - g[0]) * dz - (z - g[1]) * dx) / L)
    if -.1 < t < 1 and off < 26:
        r = H * (1 - max(0, t)) * (1 if off < 14 else max(0, 1 - (off - 14) / 12))
        h = max(h, r)
    return h


def on_ramp(x, z):
    g, m = GATE, MILE
    dx, dz = m[0] - g[0], m[1] - g[1]
    L = hypot(dx, dz) or 1
    t = ((x - g[0]) * dx + (z - g[1]) * dz) / (L * L)
    off = abs(((x - g[0]) * dz - (z - g[1]) * dx) / L)
    return -.1 < t < 1 and off < 13


# ---------------- the place's data ----------------
BLD = []
for i, b in enumerate(D['buildings']):
    rings = [clean_ring(r) for r in b['p']]
    rings = [r for r in rings if len(r) >= 3]
    if not rings:
        continue
    if area2(rings[0]) < 0:
        rings[0] = rings[0][::-1]
    for k in range(1, len(rings)):
        if area2(rings[k]) > 0:
            rings[k] = rings[k][::-1]
    xs = [p[0] for p in rings[0]]
    zs = [p[1] for p in rings[0]]
    BLD.append(dict(i=i, rings=rings, h=b['h'], y0=b['y0'], n=b['n'], inC=b['inC'], ring=b.get('ring', 0), bb=(min(xs), min(zs), max(xs), max(zs)),
                    c=(sum(xs) / len(xs), sum(zs) / len(zs))))
CELL = 20.0
GRID = {}
for k, b in enumerate(BLD):
    x0, z0, x1, z1 = b['bb']
    for gx in range(int(x0 // CELL), int(x1 // CELL) + 1):
        for gz in range(int(z0 // CELL), int(z1 // CELL) + 1):
            GRID.setdefault((gx, gz), []).append(k)


def bld_at(x, z, skip=-1):
    for k in GRID.get((int(x // CELL), int(z // CELL)), []):
        if k == skip:
            continue
        b = BLD[k]
        q = b['bb']
        if q[0] <= x <= q[2] and q[1] <= z <= q[3] and in_ring(x, z, b['rings'][0]):
            return k
    return -1


ROADS = [[clean_ring(r) for r in p] for p in D['roads']]
ROADBB = []
for p in ROADS:
    xs = [q[0] for q in p[0]]
    zs = [q[1] for q in p[0]]
    ROADBB.append((min(xs), min(zs), max(xs), max(zs)))


def in_road(x, z):
    for p, q in zip(ROADS, ROADBB):
        if q[0] <= x <= q[2] and q[1] <= z <= q[3] and in_ring(x, z, p[0]) and not any(in_ring(x, z, h) for h in p[1:]):
            return True
    return False


RL = D['roadLines']


FLB = []
for f in D['footLines']:
    xs = [p[0] for p in f]
    zs = [p[1] for p in f]
    FLB.append((f, (min(xs) - 8, min(zs) - 8, max(xs) + 8, max(zs) + 8)))


def near_foot(x, z, d=6):
    for f, q in FLB:
        if q[0] <= x <= q[2] and q[1] <= z <= q[3]:
            for i in range(len(f) - 1):
                if seg_dist(x, z, f[i], f[i + 1]) < d:
                    return True
    return False


def near_street(x, z, extra=6):
    if near_foot(x, z, 4.5):
        return True
    for r in RL:
        w = r['w']
        P = r['p']
        for i in range(len(P) - 1):
            if seg_dist(x, z, P[i], P[i + 1]) < w / 2 + extra:
                return True
    return in_road(x, z)


SPAWN = D['spawn']
if PLACE == 'dean':   # the spawn by the river, Well Court, the old bridge, Bell's Brae
    FOC = [SPAWN, D['court'], (65, -30), (45, -9)]
    FOC2 = [SPAWN, D['court'], (65, -30)]
    FOC1 = [SPAWN, D['court'], (65, -30), (-60, 20), (150, -60)]
elif PLACE == 'uni':  # the campus heart and the loch
    FOC = [SPAWN, (225, -69), (60, -200)]
    FOC2 = [SPAWN, (225, -69)]
    FOC1 = [SPAWN, (225, -69), (60, -200), (100, -100)]
else:
    FOC = [SPAWN, GATE, MILE, (290, -30), (100, 200)]
    FOC2 = [SPAWN, MILE, (290, -30), GATE]  # close-up detail (the gardens, the castle gate, the Royal Mile)
    FOC1 = [SPAWN, MILE, (100, 200), (-60, -40)]


def focus_d(x, z):
    return min(hypot(x - p[0], z - p[1]) for p in FOC)


def detail(x, z):
    if min(hypot(x - p[0], z - p[1]) for p in FOC2) < (50 if PLACE == 'dean' else 70):
        return 2
    if min(hypot(x - p[0], z - p[1]) for p in FOC1) < (95 if PLACE == 'dean' else 105):
        return 1
    return 0


def zone(b):
    x, z = b['c']
    if PLACE == 'dean':
        return 'WELL' if b.get('ring') else 'DEAN'
    if PLACE == 'uni':
        return 'HW'
    if b['inC']:
        return 'castle'
    if 140 < x < 400 and -120 < z < 75:
        return 'OT'   # the Royal Mile / Lawnmarket
    if -80 < x < 270 and 120 < z < 290:
        return 'OT'   # Grassmarket, West Bow, Victoria Street
    if z < -230:
        return 'NT'   # Princes Street / Rose Street, the Georgian New Town
    return 'VIC'


ZFAC = dict(OT=['sandA', 'sandB', 'greyA', 'ochre', 'cream', 'pink', 'sage', 'blueg', 'sandC', 'lav', 'mint', 'ochre', 'pink'],
            NT=['sandA', 'sandB', 'sandC', 'sandA', 'greyA'],
            VIC=['sandA', 'sandB', 'greyA', 'greyB', 'sandR', 'sandC'],
            castle=['castle', 'castleB'],
            DEAN=['sandA', 'sandC', 'cream', 'ochre', 'greyA', 'sandB', 'pink', 'sage', 'cream'],
            WELL=['sandR'],
            HW=['white', 'hwGrey', 'hwBrick', 'sandC', 'white', 'hwGrey'])
EXTRA = {'lanterns': [], 'slope_trees': [], 'lamps2': []}
STATS = dict(win=0, shop=0, door=0, gable=0, mansard=0, flat=0, stack=0)


# ---------------- windows, doors, shopfronts ----------------
UP = Vector((0, 1, 0))


def fbox(mk, c, U, Up, N, hu, hv, hn):
    """a box seen only from the front: front face and four sides (no back), for parts stuck on a wall"""
    c, U, Up, N = V3(c), V3(U), V3(Up), V3(N)
    f = c + N * hn
    b = c - N * hn
    P = [f - U * hu - Up * hv, f + U * hu - Up * hv, f + U * hu + Up * hv, f - U * hu + Up * hv,
         b - U * hu - Up * hv, b + U * hu - Up * hv, b + U * hu + Up * hv, b - U * hu + Up * hv]
    quad(mk, P[0], P[1], P[2], P[3], N)
    quad(mk, P[4], P[5], P[1], P[0], -Up)
    quad(mk, P[3], P[2], P[6], P[7], Up)
    quad(mk, P[4], P[0], P[3], P[7], -U)
    quad(mk, P[1], P[5], P[6], P[2], U)


def frame_ring(mk, p, U, N, w, h, t, d, n0=0.0):
    """a picture-frame ring round a w x h opening (bottom centre p): front face, inner reveal and outer edge"""
    V = []
    for (ww, hh, nn) in ((w / 2 + t, h + t, n0 + d), (w / 2, h, n0 + d), (w / 2, h, n0), (w / 2 + t, h + t, n0)):
        yb = -t if ww > w / 2 else 0
        for (su, sv) in ((-1, yb), (1, yb), (1, hh), (-1, hh)):
            V.append(tuple(p + U * (su * ww) + UP * sv + N * nn))
    F = []
    for ra, rb in (((0, 1),) if d == 0 else ((0, 1), (1, 2), (3, 0))):
        for k in range(4):
            a, b = ra * 4 + k, ra * 4 + (k + 1) % 4
            c, dd = rb * 4 + (k + 1) % 4, rb * 4 + k
            F.append((a, b, c, dd))
    out = []
    cen = p + UP * (h / 2) + N * (n0 + d / 2)
    for f in F:
        P = [Vector(V[i]) for i in f]
        nrm = (P[1] - P[0]).cross(P[2] - P[0])
        m = sum(P, Vector()) / 4
        # front faces look along N, reveal faces look inwards, outer edges look outwards
        want = N if abs((m - cen).dot(N)) > d * .4 and f[0] < 4 else (m - cen)
        if f[0] >= 4 or f[0] < 4 and False:
            want = cen - m if f[0] in range(4, 8) else (m - cen)
        if nrm.dot(want) < 0:
            f = f[::-1]
        out.append(f)
    put(mk, V, out)


def window(lv, a, U, N, u, y, w, h, gm, box=False):
    """a sash window on the wall through point a (edge start), at distance u along U, sill at height y"""
    STATS['win'] += 1
    STATS['w%d' % lv] = STATS.get('w%d' % lv, 0) + 1
    p = Vector(a) + U * u + UP * y
    if lv == 0:
        if box:   # (on far street fronts 'box' asks for the painted surround)
            quad('trim', p - U * (w / 2 + .18) + UP * -.2 + N * .03, p + U * (w / 2 + .18) + UP * -.2 + N * .03,
                 p + U * (w / 2 + .18) + UP * (h + .18) + N * .03, p - U * (w / 2 + .18) + UP * (h + .18) + N * .03, N)
        quad(gm, p - U * w / 2 + N * .06, p + U * w / 2 + N * .06, p + U * w / 2 + UP * h + N * .06, p - U * w / 2 + UP * h + N * .06, N)
        return
    if lv == 1:
        quad('frame', p - U * (w / 2 + .14) + UP * -.12 + N * .03, p + U * (w / 2 + .14) + UP * -.12 + N * .03,
             p + U * (w / 2 + .14) + UP * (h + .14) + N * .03, p - U * (w / 2 + .14) + UP * (h + .14) + N * .03, N)
        quad(gm, p - U * w / 2 + N * .03, p + U * w / 2 + N * .03, p + U * w / 2 + UP * h + N * .03, p - U * w / 2 + UP * h + N * .03, N)
        s0 = p + UP * -.18 + N * .12
        quad('trim', s0 - U * (w / 2 + .2) - UP * .07, s0 + U * (w / 2 + .2) - UP * .07, s0 + U * (w / 2 + .2) + UP * .07,
             s0 - U * (w / 2 + .2) + UP * .07, N)
        return
    # full: stone surround, painted frame ring, recessed glass, sash bar and astragal, a proper sill
    quad('trim', p - U * (w / 2 + .3) + UP * -.24 + N * .015, p + U * (w / 2 + .3) + UP * -.24 + N * .015,
         p + U * (w / 2 + .3) + UP * (h + .34) + N * .015, p - U * (w / 2 + .3) + UP * (h + .34) + N * .015, N)
    frame_ring('frame', p, U, N, w, h, .1, 0, .06)
    quad(gm, p - U * w / 2 + N * .03, p + U * w / 2 + N * .03, p + U * w / 2 + UP * h + N * .03, p - U * w / 2 + UP * h + N * .03, N)
    for (cc, hu, hv) in ((p + UP * (h * .52) + N * .06, w / 2, .04), (p + UP * (h * .52) + N * .055, .025, h / 2)):
        quad('frame', cc - U * hu - UP * hv, cc + U * hu - UP * hv, cc + U * hu + UP * hv, cc - U * hu + UP * hv, N)
    fbox('trim', p + UP * -.24 + N * .16, U, UP, N, w / 2 + .32, .08, .15)
    if box:  # a painted window box full of flowers
        bm = random.choice(['doorG', 'doorR', 'doorB'])
        fbox(bm, p + UP * -.02 + N * .4, U, UP, N, w / 2 - .02, .13, .15)
        for k in range(3):
            uu = -w / 2 + .16 + k * (w - .32) / 2
            q = p + U * uu + UP * (.16 + (k % 2) * .05) + N * (.4 + (k % 3 - 1) * .05)
            blob('leafD', tuple(q + UP * -.02), .12, (1.2, .8, 1.2), 1, k, .1)
            fl = FLOW[(k + int(u * 7)) % len(FLOW)]
            blob(fl, tuple(q + UP * .09), .08, (1, .7, 1), 1, k + 3, .0)


def door(lv, a, U, N, u, dm, fan=True):
    STATS['door'] += 1
    p = Vector(a) + U * u
    w, h = 1.15, 2.45
    obox('trim', p + UP * (h / 2 + .25) + N * .05, U, UP, N, w / 2 + .3, h / 2 + .45, .05)
    obox(dm, p + UP * (h / 2) + N * .1, U, UP, N, w / 2, h / 2, .05)
    if lv >= 2:  # raised panels and a brass knob
        for yy in (.75, 1.75):
            obox(dm, p + UP * yy + N * .17, U, UP, N, w / 2 - .18, .32, .03)
        blob('gold', tuple(p + U * (w / 2 - .2) + UP * 1.15 + N * .2), .05, sub=1, bump=0)
    if fan:  # a half-round fanlight
        c = p + UP * (h + .06) + N * .1
        V = [tuple(c)]
        n = 8
        for k in range(n + 1):
            ang = pi * k / n
            V.append(tuple(c + U * (cos(ang) * w / 2) + UP * (sin(ang) * w / 2 * .8)))
        F = [face_tri(V, 0, k, k + 1, N) for k in range(1, n + 1)]
        put('glassL', V, F)
    obox('kerb', p + UP * .08 + N * .45, U, UP, N, w / 2 + .35, .08, .45)


def face_tri(V, i, j, k, n):
    a, b, c = Vector(V[i]), Vector(V[j]), Vector(V[k])
    return (i, j, k) if (b - a).cross(c - a).dot(n) >= 0 else (i, k, j)


def lantern(a, U, N, u):
    """a black iron wall lantern on a curly bracket, glowing at night"""
    STATS['lantern'] = STATS.get('lantern', 0) + 1
    p = Vector(a) + U * u + UP * 3.7
    put_tube('iron', [tuple(p + N * .02), tuple(p + N * .3 + UP * .12), tuple(p + N * .55 + UP * .05)], .03, 4, False)
    q = p + N * .55
    EXTRA['lanterns'].append([round(q.x, 2), round(q.y - .16, 2), round(q.z, 2)])
    put_lathe('iron', [(0, 0), (.13, 0), (.2, .05), (0, .12)], tuple(q + UP * .02), 4, False)
    put_lathe('lampG', [(.08, 0), (.14, .3), (.12, .32), (0, .32)], tuple(q - UP * .32), 4, False)
    put_lathe('iron', [(0, 0), (.09, 0), (.05, -.08), (0, -.1)], tuple(q - UP * .32), 4, False)
    # a hanging basket of flowers on the bracket
    bq = p + N * .28 - UP * .55
    put_tube('iron', [tuple(p + N * .28 + UP * .08), tuple(bq + UP * .2)], .012, 3, False)
    blob('leafD', tuple(bq), .26, (1, .75, 1), 1, int(u * 13), .2)
    for k in range(3):
        ang = k * 2.1 + u
        blob(FLOW[(k + int(u)) % len(FLOW)], tuple(bq + Vector((cos(ang) * .2, .1 - (k % 2) * .18, sin(ang) * .2))), .09, (1, .8, 1), 1, k, 0)


def shopfront(lv, a, U, N, L, sm):
    """a painted shopfront along the whole ground floor of an edge (length L)"""
    STATS['shop'] += 1
    p0 = Vector(a)
    m = .35
    # fascia board with a gold edge, pilasters at both ends
    obox(sm, p0 + U * (L / 2) + UP * 3.55 + N * .2, U, UP, N, L / 2 - m, .42, .2)
    obox('gold', p0 + U * (L / 2) + UP * 3.1 + N * .38, U, UP, N, L / 2 - m, .04, .04)
    if lv >= 2:
        obox('trim', p0 + U * (L / 2) + UP * 3.55 + N * .41, U, UP, N, min(L / 2 - m - .5, 2.2), .22, .02)
    for s in (m, L - m):
        obox(sm, p0 + U * s + UP * 1.75 + N * .14, U, UP, N, .2, 1.75, .14)
    # stall riser and the big display windows, with a door
    obox(sm, p0 + U * (L / 2) + UP * .3 + N * .1, U, UP, N, L / 2 - m - .2, .3, .1)
    dw = 1.1
    du = L / 2 if L < 7 else L * .3
    segs = [(m + .2, du - dw / 2 - .1), (du + dw / 2 + .1, L - m - .2)]
    for s0, s1 in segs:
        if s1 - s0 < .4:
            continue
        quad('glassL', p0 + U * s0 + UP * .62 + N * .08, p0 + U * s1 + UP * .62 + N * .08, p0 + U * s1 + UP * 2.95 + N * .08,
             p0 + U * s0 + UP * 2.95 + N * .08, N)
        if lv >= 2:  # glazing bars
            nb = max(1, int((s1 - s0) / 1.3))
            for k in range(1, nb):
                uu = s0 + (s1 - s0) * k / nb
                obox(sm, p0 + U * uu + UP * 1.78 + N * .1, U, UP, N, .04, 1.16, .04)
            obox(sm, p0 + U * ((s0 + s1) / 2) + UP * 2.45 + N * .1, U, UP, N, (s1 - s0) / 2, .04, .04)
    obox(sm, p0 + U * du + UP * 1.3 + N * .07, U, UP, N, dw / 2, 1.3, .05)
    quad('glassL', p0 + U * (du - .35) + UP * 1.5 + N * .125, p0 + U * (du + .35) + UP * 1.5 + N * .125,
         p0 + U * (du + .35) + UP * 2.4 + N * .125, p0 + U * (du - .35) + UP * 2.4 + N * .125, N)


# ---------------- roofs and chimneys ----------------
def pots(lv, c, U, N, n, top):
    if lv < 2:
        return
    seg = 6
    for k in range(n):
        q = Vector(c) + U * ((k - (n - 1) / 2) * .42)
        put_lathe('pot', [(.15, 0), (.12, .44), (.16, .54), (.1, .6)] if lv >= 2 else
                  [(.15, 0), (.12, .45), (.1, .55)], (q.x, top, q.z), seg)


def stack(lv, c, U, N, y0, y1, n=3):
    """a chimney stack: stone block, a capping course, a row of terracotta pots"""
    STATS['stack'] += 1
    c = Vector(c)
    w = max(1.0, n * .42 + .25)
    obox(BCUR['fac'], c + UP * ((y0 + y1) / 2), U, UP, N, w / 2, (y1 - y0) / 2, .45)
    if lv >= 1:
        obox('trim', c + UP * (y1 + .09), U, UP, N, w / 2 + .1, .09, .55)
    pots(lv, c, U, N, min(n, 3), y1 + .18)


def gable_roof(b, lv, rect, h, crow, roofm='slate'):
    STATS['gable'] += 1
    (cx, cz), (ux, uz), hu, hv, _ = rect
    U = Vector((ux, 0, uz))
    Vv = Vector((-uz, 0, ux))
    C = Vector((cx, h, cz))
    hr = min(hv * .95, 7.0)
    o = .35
    sl = hypot(hv + o, hr + o * hr / hv)
    ou = 0 if crow else .3
    fac = BCUR['fac']
    for s in (-1, 1):
        # the roof slab: from the eave (overhanging) up to the ridge, a little thick so it has a real edge
        e = C + Vv * (s * (hv + o)) + UP * (-o * hr / hv)
        r = C + UP * hr
        mid = (e + r) / 2
        dn = (e - r).normalized()
        nrm = dn.cross(U)
        if nrm.y < 0:
            nrm = -nrm
        obox(roofm, mid + nrm * -.11, U, nrm, dn, hu + ou, .11, sl / 2)
        # the gable end walls (triangles)
        ge = C + U * (s * hu)
        V = [tuple(ge + Vv * -hv), tuple(ge + Vv * hv), tuple(ge + UP * hr)]
        put(fac, V, [face_tri(V, 0, 1, 2, U * s)])
    put_tube('lead', [tuple(C + UP * (hr + .05) + U * -(hu + ou)), tuple(C + UP * (hr + .05) + U * (hu + ou))], .13, 4, False)
    nst = 4 if hv > 4 else 3
    for s in (-1, 1):
        ge = C + U * (s * (hu - .28))
        if crow and lv >= 1:  # crow-stepped gables, the Old Town way
            n = 4 if lv >= 2 else 3
            for side in (-1, 1):
                for k in range(n):
                    vo, vi = hv * (1 - k / n) + .1, hv * (1 - (k + 1) / n)
                    yb = hr * (1 - vo / hv) - .4
                    yt = hr * (1 - vi / hv) + .5
                    obox(fac, ge + Vv * (side * (vo + vi) / 2) + UP * ((yb + yt) / 2), Vv, UP, U, (vo - vi) / 2, (yt - yb) / 2, .3)
                    if lv >= 2:
                        fbox('trim', ge + Vv * (side * (vo + vi) / 2) + UP * (yt + .06), Vv, UP, UP, (vo - vi) / 2 + .05, .36, .06)
        stack(lv, ge + U * (-s * .2) - UP * h, Vv, U, h + hr - 1.2, h + hr + 1.5, nst)


def mansard_roof(b, lv, ring, h, street_edges, flatonly=False):
    """parapet with a coping, then a slate mansard (or a flat lead roof when the footprint is too thin)"""
    fac = BCUR['fac']
    r1 = offset_ring(ring, .35)
    if not ring_ok(ring, r1, .35):
        STATS['flat'] += 1
        flat_poly('lead', [ring], h + .02)
        return None
    n = len(ring)
    for i in range(n):
        a, c = ring[i], ring[(i + 1) % n]
        a1, c1 = r1[i], r1[(i + 1) % n]
        Nout = Vector((c[1] - a[1], 0, -(c[0] - a[0]))).normalized()
        if lv >= 1:
            quad(fac, (a1[0], h, a1[1]), (c1[0], h, c1[1]), (c1[0], h + .9, c1[1]), (a1[0], h + .9, a1[1]), -Nout)
        if lv == 0:
            quad('trim', (a[0], h + .9, a[1]), (c[0], h + .9, c[1]), (c1[0], h + .9, c1[1]), (a1[0], h + .9, a1[1]), UP)
            continue
        quad('trim', (a[0] + Nout.x * .08, h + .9, a[1] + Nout.z * .08), (c[0] + Nout.x * .08, h + .9, c[1] + Nout.z * .08),
             (c[0] + Nout.x * .08, h + 1.05, c[1] + Nout.z * .08), (a[0] + Nout.x * .08, h + 1.05, a[1] + Nout.z * .08), Nout)
        quad('trim', (a1[0], h + 1.05, a1[1]), (c1[0], h + 1.05, c1[1]), (c[0] + Nout.x * .08, h + 1.05, c[1] + Nout.z * .08),
             (a[0] + Nout.x * .08, h + 1.05, a[1] + Nout.z * .08), UP)
    d2 = 2.0
    r2 = None
    if not flatonly:
        for d2 in (2.0, 1.4, .95):
            t = offset_ring(ring, d2)
            if ring_ok(ring, t, d2):
                r2 = t
                break
    if r2 is None:
        STATS['flat'] += 1
        flat_poly('lead', [r1], h + .05)
        return None
    STATS['mansard'] += 1
    rise = 2.4 * (d2 - .35) / 1.65
    for i in range(n):
        a1, c1 = r1[i], r1[(i + 1) % n]
        a2, c2 = r2[i], r2[(i + 1) % n]
        Nout = Vector((c1[1] - a1[1], .9, -(c1[0] - a1[0])))
        quad('slate', (a1[0], h, a1[1]), (c1[0], h, c1[1]), (c2[0], h + rise, c2[1]), (a2[0], h + rise, a2[1]), Nout)
    flat_poly('slateD', [r2], h + rise)
    return r1, r2, rise


def dormer(a, U, N, u, h, gm):
    p = Vector(a) + U * u
    c = p - N * 1.55 + UP * (h + 1.15)
    obox('trim', c, U, UP, N, .72, .85, .7)
    q = p - N * .84 + UP * (h + .55)
    quad('frame', q - U * .52 + UP * -.06 + N * .01, q + U * .52 + UP * -.06 + N * .01, q + U * .52 + UP * 1.12 + N * .01,
         q - U * .52 + UP * 1.12 + N * .01, N)
    quad(gm, q - U * .4 + N * .02, q + U * .4 + N * .02, q + U * .4 + UP * 1.0 + N * .02, q - U * .4 + UP * 1.0 + N * .02, N)
    top = c + UP * .85
    for s in (-1, 1):
        e = top + U * (s * .9) + UP * -.05
        r = top + UP * .6
        mid = (e + r) / 2
        dn = (e - r).normalized()
        nrm = dn.cross(N)
        if nrm.y < 0:
            nrm = -nrm
        obox('slate', mid + nrm * -.06, N, nrm, dn, .85, .06, (e - r).length / 2)
    V = [tuple(top + U * -.72 + N * .7), tuple(top + U * .72 + N * .7), tuple(top + UP * .55 + N * .7)]
    put('trim', V, [face_tri(V, 0, 1, 2, N)])


def cornice(ring, y, out=.3, th=.45, mk='trim'):
    r0 = offset_ring(ring, -out)
    n = len(ring)
    for i in range(n):
        a, c = ring[i], ring[(i + 1) % n]
        a0, c0 = r0[i], r0[(i + 1) % n]
        Nout = Vector((c[1] - a[1], 0, -(c[0] - a[0])))
        quad(mk, (a0[0], y - th, a0[1]), (c0[0], y - th, c0[1]), (c0[0], y, c0[1]), (a0[0], y, a0[1]), Nout)
        quad(mk, (a[0], y, a[1]), (c[0], y, c[1]), (c0[0], y, c0[1]), (a0[0], y, a0[1]), UP)


def merlons(ring, y, mk):
    """battlements along a ring: a parapet with merlons every 2 m"""
    n = len(ring)
    for i in range(n):
        a, c = ring[i], ring[(i + 1) % n]
        L = hypot(c[0] - a[0], c[1] - a[1])
        if L < .5:
            continue
        U = Vector((c[0] - a[0], 0, c[1] - a[1])) / L
        N = Vector((U.z, 0, -U.x))
        A = Vector((a[0], y, a[1]))
        obox(mk, A + U * (L / 2) + UP * .45 - N * .25, U, UP, N, L / 2, .45, .3)
        k = int(L / 2.0)
        for j in range(k):
            uu = (j + .5) * L / k
            obox(mk, A + U * uu + UP * 1.2 - N * .25, U, UP, N, .5, .35, .32)


# ---------------- the buildings ----------------
BCUR = {'fac': 'f_sandA'}
HUB = D.get('hub', (0, 0))


def hw_building(k, b, lv, fac, rnd):
    """Heriot-Watt: a modern campus block: ribbon windows with mullions, coloured accent panels, a glass entrance with a
    canopy, a flat roof behind a parapet with plant boxes"""
    h = b['h']
    rings = b['rings']
    ring = rings[0]
    fh = 3.8
    accent = rnd.choice(['shopT', 'doorY', 'shopB', 'doorR', 'shopG'])
    entrance = False
    for ri, r in enumerate(rings):
        n = len(r)
        for i in range(n):
            a, c = r[i], r[(i + 1) % n]
            L = hypot(c[0] - a[0], c[1] - a[1])
            if L < .05:
                continue
            U = Vector((c[0] - a[0], 0, c[1] - a[1])) / L
            N = Vector((U.z, 0, -U.x))
            mx, mz = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
            quad('plinth', (a[0], -.6, a[1]), (c[0], -.6, c[1]), (c[0], .5, c[1]), (a[0], .5, a[1]), N)
            quad(fac, (a[0], .5, a[1]), (c[0], .5, c[1]), (c[0], h + .9, c[1]), (a[0], h + .9, a[1]), N)
            if bld_at(mx + N.x * .9, mz + N.z * .9, k) >= 0 or L < 3:
                continue
            A = Vector((a[0], 0, a[1]))
            nrow = int((h - 1.0) / fh)
            for row in range(nrow):
                ys = 1.0 + row * fh
                P0 = A + UP * ys + N * .04
                gm = 'glassL' if (row + k + i) % 3 == 0 else 'glass'
                quad(gm, P0 + U * .6, P0 + U * (L - .6), P0 + U * (L - .6) + UP * 2.1, P0 + U * .6 + UP * 2.1, N)
                if lv >= 1:
                    quad('trim', P0 + U * .45 + UP * -.18 + N * .03, P0 + U * (L - .45) + UP * -.18 + N * .03, P0 + U * (L - .45) + N * .03, P0 + U * .45 + N * .03, N)
                    nm = int((L - 1.2) / 1.6)
                    for j in range(1, nm):
                        uu = .6 + j * (L - 1.2) / nm
                        quad('iron', P0 + U * (uu - .05) + N * .02, P0 + U * (uu + .05) + N * .02, P0 + U * (uu + .05) + UP * 2.1 + N * .02, P0 + U * (uu - .05) + UP * 2.1 + N * .02, N)
            if lv >= 1 and L > 8 and nrow:
                # a coloured accent panel up one end of the facade
                P0 = A + U * (L - .6) + N * .05
                quad(accent, P0 - U * 1.1 + UP * 1.0, P0 + UP * 1.0, P0 + UP * min(h, 1.0 + nrow * fh - 1.6), P0 - U * 1.1 + UP * min(h, 1.0 + nrow * fh - 1.6), N)
            if not entrance and lv >= 1 and L > 10 and near_street(mx + N.x * 3, mz + N.z * 3, 8):
                entrance = True
                m = A + U * (L / 2)
                quad('glassL', m - U * 2.4 + N * .06, m + U * 2.4 + N * .06, m + U * 2.4 + UP * 3.0 + N * .06, m - U * 2.4 + UP * 3.0 + N * .06, N)
                for sd in (-2.4, -.6, .6, 2.4):
                    quad('iron', m + U * (sd - .06) + N * .08, m + U * (sd + .06) + N * .08, m + U * (sd + .06) + UP * 3.0 + N * .08, m + U * (sd - .06) + UP * 3.0 + N * .08, N)
                obox('white', m + UP * 3.25 + N * 1.3, U, UP, N, 3.2, .14, 1.3)
                for sd in (-1, 1):
                    put_tube('iron', [tuple(m + U * (sd * 2.9) + N * 2.4), tuple(m + U * (sd * 2.9) + N * 2.4 + UP * 3.15)], .07, 6, True)
    STATS['hw'] = STATS.get('hw', 0) + 1
    res = mansard_roof(b, lv, ring, h, [], flatonly=True)
    if lv >= 1:  # plant boxes on the roof
        cx, cz = b['c']
        for j in range(2):
            ybox('f_hwGrey', cx + (j - .5) * 3.0, h, cz + (j % 2) * 1.5, 1.0, .7, .8, rnd.uniform(0, 3))


def building(k):
    b = BLD[k]
    rnd = random.Random(b['i'] * 7919 + 13)
    z = zone(b)
    h, y0 = b['h'], b['y0']
    cx, cz = b['c']
    lv = detail(cx, cz)
    if LITE:
        lv = min(lv, 1)
    fac = 'f_' + rnd.choice(ZFAC[z])
    BCUR['fac'] = fac
    import re as _re
    named_castle = z == 'castle' and bool(_re.search('gatehouse|portcullis|argyle|david|battery|memorial|guides|audio', b['n'], _re.I))
    great_hall = bool(_re.search('great hall', b['n'], _re.I))
    palace = bool(_re.search('royal palace|queen ann|governor|hospital|war museum|barracks|royal scots', b['n'], _re.I))
    if z == 'HW':
        return hw_building(k, b, lv, fac, rnd)
    fh = dict(OT=3.15, NT=3.6, VIC=3.4, castle=3.8, DEAN=3.15, WELL=3.4)[z]
    ww, wh = dict(OT=(.95, 1.55), NT=(1.15, 1.95), VIC=(1.05, 1.75), castle=(1.0, 1.7), DEAN=(.95, 1.5), WELL=(1.0, 1.6))[z]
    sp = dict(OT=2.6, NT=3.1, VIC=2.9, castle=3.3, DEAN=2.6, WELL=2.8)[z]
    if z == 'WELL':
        palace = True
    if great_hall:
        ww, wh, sp, fh = 1.4, 3.2, 3.6, 6.0
    rings = b['rings']
    ring = rings[0]
    rect = min_rect(ring)
    A = area2(ring)
    ratio = A / max(1e-6, rect[4])
    gable = (len(rings) == 1 and ratio > (.8 if z == 'castle' else .88) and rect[3] < (14 if z == 'castle' else 10.5) and rect[3] > 2.2
             and z not in ('NT', 'HW') and not named_castle and h < 30)
    yb = y0 - (1.5 if y0 else .6)
    top = h + y0
    shopz = z in ('OT', 'NT') and h > 8 and lv >= 1 and not y0
    # walls (with a darker plinth), windows on the street sides, a door, shopfronts
    door_done = False
    door_edge = -1
    edges = []
    for ri, r in enumerate(rings):
        n = len(r)
        for i in range(n):
            a, c = r[i], r[(i + 1) % n]
            L = hypot(c[0] - a[0], c[1] - a[1])
            if L < .05:
                continue
            U = Vector((c[0] - a[0], 0, c[1] - a[1])) / L
            N = Vector((U.z, 0, -U.x))
            mx, mz = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
            party = bld_at(mx + N.x * .9, mz + N.z * .9, k) >= 0
            street = (not party) and ri == 0 and near_street(mx + N.x * 2, mz + N.z * 2, 5)
            wall_top = top + (.9 if not gable and not named_castle else 0)
            pl = y0 + (.85 if not shopz else .0)
            if lv == 0:
                pl = yb
            else:
                quad('plinth', (a[0], yb, a[1]), (c[0], yb, c[1]), (c[0], pl, c[1]), (a[0], pl, a[1]), N)
            quad(fac, (a[0], pl, a[1]), (c[0], pl, c[1]), (c[0], wall_top, c[1]), (a[0], wall_top, a[1]), N)
            if party or L < 2.2:
                edges.append((a, c, L, U, N, party, street))
                continue
            if lv == 0 or (not street and lv == 1 and z != 'castle'):
                # far blocks: one painted band of glass per floor (window rhythm by the frame colour piers)
                if L > 3.0:
                    nrow = int((h - 1.6) / fh)
                    for row in range(nrow):
                        ys = y0 + 1.0 + row * fh
                        if ys + wh * .8 > y0 + h - .6:
                            break
                        P0 = Vector((a[0], ys, a[1])) + N * .04
                        quad('glassL' if (row + k) % 3 == 0 else 'glass', P0 + U * .5, P0 + U * (L - .5), P0 + U * (L - .5) + UP * wh * .8, P0 + U * .5 + UP * wh * .8, N)
                    STATS['bands'] = STATS.get('bands', 0) + 1
                edges.append((a, c, L, U, N, party, street))
                continue
            A3 = Vector((a[0], y0, a[1]))
            shop = shopz and street and L > 4.5 and rnd.random() < .85
            if shop:
                shopfront(lv, A3, U, N, L, rnd.choice(SHOPS))
            elif street and not door_done and lv >= 1 and L > 3.5 and not y0:
                door(lv, A3, U, N, L / 2, rnd.choice(DOORS), z != 'castle')
                door_done = True
                door_edge = len(edges)
            if street and lv >= 1 and L > 6 and not y0:
                LS = 34 if PLACE == 'dean' else 20
                for j in range(max(1, int(L / LS))):
                    lantern(A3, U, N, (j + .5) * L / max(1, int(L / LS)) + (1.3 if door_edge == len(edges) else 0))
            ncol = max(1, int((L - .8) / (sp * (1.0 if (lv or street) else 1.35))))
            first = 1 if (shop or not street) else 0
            g0 = 4.3 if shop else 1.0
            nrow = int((h - g0 - .8) / fh) + (1 if not shop else 0)
            for row in range(nrow):
                ys = (g0 + (row - (0 if shop else 0)) * fh) if shop else (1.0 + row * fh)
                if ys + wh > h - .5:
                    break
                for j in range(ncol):
                    uu = (j + .5) * L / ncol
                    if door_edge == len(edges) and row == 0 and abs(uu - L / 2) < 1.3:
                        continue
                    gm = 'glassL' if rnd.random() < .42 else 'glass'
                    wbox = lv >= 2 and z in ('OT', 'DEAN') and row == (1 if not shop else 0) and rnd.random() < .45
                    wl = lv if street else max(1, lv - 1)
                    window(wl, A3, U, N, uu, ys, ww, wh * (1.12 if (z == 'NT' and row == 0) else 1), gm, wbox)
            edges.append((a, c, L, U, N, party, street))
    # string course and cornice
    if lv >= 1 and not gable:
        cornice(ring, top, .3, .45)
    if lv >= 1 and shopz:
        cornice(ring, y0 + 4.05, .12, .22)
    for r in rings[1:]:  # courtyards: just cap the inner walls
        pass
    # roofs
    if named_castle:
        flat_poly('court', rings, top + .02)
        merlons(ring, top, fac)
        return
    if (palace or great_hall) and lv >= 1:
        # round corner turrets with conical slate caps (the palace and the big castle blocks)
        (rcx, rcz), (ux, uz), hu, hv, _ = rect
        for su in (-1, 1):
            for sv in (-1, 1):
                if great_hall:
                    break
                tx = rcx + ux * su * hu - uz * sv * hv
                tz = rcz + uz * su * hu + ux * sv * hv
                if bld_at(tx + (tx - rcx) * .05, tz + (tz - rcz) * .05, k) >= 0:
                    continue
                put_lathe(fac, [(0, 0), (1.5, 0), (1.5, 3.0), (1.75, 3.3), (1.75, 3.6), (0, 3.6)], (tx, top - 2.5, tz), 12, False)
                put_lathe('slate', [(0, 0), (2.0, 0), (1.0, 1.8), (0, 3.6)], (tx, top + 1.1, tz), 12)
                blob('gold', (tx, top + 4.85, tz), .16, sub=1, bump=0)
    if gable:
        gable_roof(b, lv, rect, top, crow=(z in ('OT', 'WELL') or (z == 'castle' and not great_hall) or (z == 'DEAN' and rnd.random() < .55)) or rnd.random() < .25,
                   roofm='roofR' if (z == 'WELL' or (z == 'OT' and rnd.random() < .15) or (z == 'DEAN' and rnd.random() < .4)) else 'slate')
        return
    if len(rings) > 1:
        flat_poly('lead', rings, top + .02)
        return
    res = mansard_roof(b, lv, ring, top, [e for e in edges if e[6]])
    roof_top = top + 1.0
    if res:
        r1, r2, rise = res
        roof_top = top + rise
        if lv >= 2:
            for a, c, L, U, N, party, street in edges:
                if street and L > 3.5:
                    nd = int(L / 3.4)
                    for j in range(nd):
                        dormer((a[0], 0, a[1]), U, N, (j + .5) * L / nd, top, 'glassL' if rnd.random() < .4 else 'glass')
    # chimney stacks on the party walls (or along the longest wall)
    if lv == 0 and z in ('NT', 'VIC') and (b['i'] % 2):
        return   # far New Town / Victorian blocks: every other one without a chimney stack
    pe = sorted([e for e in edges if e[5] and e[2] > 3.5], key=lambda e: -e[2])
    nmax = 3 if lv == 2 else 2 if lv == 1 else 1
    picks = pe[:nmax]
    if not picks:
        e = max(edges, key=lambda e: e[2])
        picks = [e]
    for a, c, L, U, N, party, street in picks:
        m = Vector(((a[0] + c[0]) / 2, 0, (a[1] + c[1]) / 2)) - N * (.5 if party else 2.4)
        stack(lv, m, U, N, top, roof_top + 1.4, 4 if lv == 2 else 3)


# ---------------- ground: paving, setts, kerbs, lawns, garden paths ----------------
def ground():
    for poly in D['land']:
        rings = [clean_ring(r) for r in poly]
        flat_poly('pave', [r for r in rings if len(r) > 2], 0.0)
        for r in rings[1:]:  # the holes (the fountain pond) get paving too
            if len(r) > 2:
                flat_poly('pave', [r], -.005)
    for poly in ROADS:
        flat_poly('setts', [r for r in poly if len(r) > 2], .02)
        for r in poly:
            n = len(r)
            for i in range(n):
                a, c = r[i], r[(i + 1) % n]
                L = hypot(c[0] - a[0], c[1] - a[1])
                if L < .3 or max(abs(a[0]), abs(a[1]), abs(c[0]), abs(c[1])) > 379 or focus_d((a[0] + c[0]) / 2, (a[1] + c[1]) / 2) > 120:
                    continue
                U = Vector((c[0] - a[0], 0, c[1] - a[1])) / L
                N = Vector((U.z, 0, -U.x))
                fbox('kerb', Vector(((a[0] + c[0]) / 2, .02, (a[1] + c[1]) / 2)), U, N, UP, L / 2 + .12, .16, .07)
    GR = []
    for poly in D['grass']:
        rings = [clean_ring(r) for r in poly]
        rings = [r for r in rings if len(r) > 2]
        if not rings:
            continue
        flat_poly('grass', rings, .04)
        xs = [p[0] for p in rings[0]]
        zs = [p[1] for p in rings[0]]
        GR.append((rings, (min(xs), min(zs), max(xs), max(zs))))

    def on_grass(x, z):
        for rings, q in GR:
            if q[0] <= x <= q[2] and q[1] <= z <= q[3] and in_ring(x, z, rings[0]):
                return True
        return False
    # gravel paths where the footpaths cross the lawns (Princes Street Gardens)
    for fl in D['footLines']:
        for i in range(len(fl) - 1):
            a, c = fl[i], fl[i + 1]
            L = hypot(c[0] - a[0], c[1] - a[1])
            if L < .2:
                continue
            mx, mz = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
            if edi_ground(mx, mz) > .05:
                continue
            if not on_grass(mx, mz):
                # cobbled setts down the Old Town's paved streets (the Royal Mile, the Grassmarket)
                if zone({'c': (mx, mz), 'inC': 0}) == 'OT' and not in_road(mx, mz) and bld_at(mx, mz) < 0:
                    U = Vector((c[0] - a[0], 0, c[1] - a[1])) / L
                    N = Vector((U.z, 0, -U.x))
                    A = Vector((a[0], .03, a[1]))
                    C = Vector((c[0], .03, c[1]))
                    quad('setts', A - N * 2.4 - U * .8, C - N * 2.4 + U * .8, C + N * 2.4 + U * .8, A + N * 2.4 - U * .8, UP)
                continue
            U = Vector((c[0] - a[0], 0, c[1] - a[1])) / L
            N = Vector((U.z, 0, -U.x))
            w = 1.3
            A = Vector((a[0], .07, a[1]))
            C = Vector((c[0], .07, c[1]))
            quad('path', A - N * w - U * .6, C - N * w + U * .6, C + N * w + U * .6, A + N * w - U * .6, UP)


# ---------------- the castle rock ----------------
def hs(x, z):
    return sin(x * .21 + z * .13) * cos(z * .17 - x * .07) * .6 + sin(x * .63 - z * .41) * .3 + sin(z * 1.3 + x * .9) * .1


def rock():
    xs = [p[0] for p in PLAT]
    zs = [p[1] for p in PLAT]
    x0, x1 = min(xs) - 34, max(max(xs) + 34, MILE[0] + 8)
    z0, z1 = min(zs) - 34, max(zs) + 34
    st = 2.0
    nx, nz = int((x1 - x0) / st) + 1, int((z1 - z0) / st) + 1
    Hh = {}
    for j in range(nz):
        for i in range(nx):
            x, z = x0 + i * st, z0 + j * st
            h = edi_ground(x, z)
            ins = in_ring(x, z, PLAT)
            if 0 < h < H - .3 and not on_ramp(x, z):
                h += hs(x, z) * min(1.4, h * .08)
            Hh[i, j] = (h, ins)
    # one smooth surface coloured per vertex: lawn at the foot, mossy ledges, grey-brown crags, paler patches
    g = CUR[0].setdefault('rockV', Geo())
    g.C = []
    gf = CUR[0].setdefault('rockF', Geo())
    gf.C = []
    VID = {}
    cg, cg2, cb, cb2 = [Vector(lin(c)[:3]) for c in ((92, 190, 80), (70, 160, 66), (110, 100, 96), (150, 138, 124))]

    def hgt(i, j):
        i = max(0, min(nx - 1, i))
        j = max(0, min(nz - 1, j))
        return Hh[i, j][0]

    def vid(i, j):
        if (i, j) not in VID:
            VID[i, j] = len(g.V)
            x, z, h = x0 + i * st, z0 + j * st, Hh[i, j][0]
            g.V.append((x, h - .06, z))
            dx = (hgt(i + 1, j) - hgt(i - 1, j)) / (2 * st)
            dz = (hgt(i, j + 1) - hgt(i, j - 1)) / (2 * st)
            ny = 1 / sqrt(1 + dx * dx + dz * dz)
            wob = hs(x * .9, z * .9)
            grass = max(0.0, min(1.0, (4.5 + wob * 1.5 - h) / 2.5))           # the lawn climbs the foot of the rock
            grass = max(grass, max(0.0, min(1.0, (ny - .8) / .1)))             # and sits on the flatter ledges
            stone = cb.__mul__(1) + (cb2 - cb) * max(0.0, min(1.0, hs(x * .35, z * .35) * 1.5 + .4))
            green = cg + (cg2 - cg) * max(0.0, min(1.0, .5 + hs(x * .5, z * .5)))
            if on_ramp(x, z):
                c = Vector(lin((190, 182, 166))[:3])
            else:
                c = stone + (green - stone) * grass
            g.C.append(tuple(c))
        return VID[i, j]
    for j in range(nz - 1):
        for i in range(nx - 1):
            c4 = [Hh[i, j], Hh[i + 1, j], Hh[i + 1, j + 1], Hh[i, j + 1]]
            if all(h < .05 for h, _ in c4):
                continue
            if all(ins for _, ins in c4):
                continue
            P = [Vector((x0 + (i + di) * st, Hh[i + di, j + dj][0] - .06, z0 + (j + dj) * st)) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
            nn = (P[2] - P[0]).cross(P[1] - P[3])
            nn = nn.normalized() if nn.length else UP
            if nn.y < 0:
                nn = -nn
            cx, cz = x0 + (i + .5) * st, z0 + (j + .5) * st
            hm = sum(q.y for q in P) / 4
            if nn.y < .62 and not on_ramp(cx, cz) and hm > 2.0:
                # a crag: faceted, each facet its own warm grey or brown (two triangles, two tones), pushed out a little
                hsh = (i * 73856093 ^ j * 19349663) & 1023
                Q = P
                pal = [(168, 150, 132), (146, 128, 114), (190, 174, 152), (156, 140, 126), (130, 116, 108)]
                for tri, t in (((0, 1, 2), 0), ((0, 2, 3), 1)):
                    c0 = lin(pal[(hsh + t * 3 + int(hm)) % 5])[:3]
                    o = len(gf.V)
                    for q in tri:
                        gf.V.append(tuple(Q[q]))
                        gf.C.append(c0)
                    ff = (o, o + 1, o + 2)
                    a, b, c = Vector(gf.V[o]), Vector(gf.V[o + 1]), Vector(gf.V[o + 2])
                    if (b - a).cross(c - a).y < 0:
                        ff = ff[::-1]
                    gf.F.append(ff)
                    gf.S.append(False)
                # now and then a rock shelf sticking out, with moss on top
                if hsh % 9 == 0:
                    Uc = Vector((-nn.z, 0, nn.x)).normalized()
                    Nc = Vector((nn.x, 0, nn.z)).normalized()
                    hu, hv, hn = 1.0 + (hsh % 3) * .5, .5 + (hsh % 4) * .15, .7 + (hsh % 5) * .15
                    c = Vector((cx, hm - hv * .2, cz)) + Nc * (hn * .55)
                    obox(['crA', 'crB', 'crC'][hsh % 3], c, Uc, UP, Nc, hu, hv, hn)
                    obox('moss', c + UP * (hv + .05), Uc, UP, Nc, hu * .92, .07, hn * .9)
                continue
            f = (vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1))
            a, b, c = Vector(g.V[f[0]]), Vector(g.V[f[1]]), Vector(g.V[f[2]])
            if (b - a).cross(c - a).y < 0:
                f = f[::-1]
            g.F.append(f)
            g.S.append(True)
    flat_poly('court', [PLAT], H - .04)
    esplanade()
    # trees on the grassy lower slopes of the rock (out of the way: nobody walks up there)
    rt = random.Random(9)
    tries = 0
    while len(EXTRA['slope_trees']) < 45 and tries < 8000:
        tries += 1
        x, z = rt.uniform(x0, x1), rt.uniform(z0, z1)
        h = edi_ground(x, z)
        if not (2.5 < h < 16) or on_ramp(x, z) or bld_at(x, z) >= 0 or any(hypot(x - t[0], z - t[2]) < 7 for t in EXTRA['slope_trees']):
            continue
        if min(seg_dist(x, z, GATE, MILE), 999) < 30:
            continue
        EXTRA['slope_trees'].append([round(x, 1), round(h - .3, 2), round(z, 1), round(rt.uniform(.85, 1.2), 2)])
    # chunky boulders round the foot of the cliffs
    rnd = random.Random(5)
    n = 0
    tries = 0
    while n < (60 if LITE else 120) and tries < 6000:
        tries += 1
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        h = edi_ground(x, z)
        if not (1.5 < h < 22) or on_ramp(x, z) or in_ring(x, z, PLAT):
            continue
        r = rnd.uniform(1.2, 3.2)
        V, F = ico(r, 1, n, .3)
        put(rnd.choice(['crA', 'crB', 'crC']), xf(V, (x, h - r * .3, z), yaw=rnd.uniform(0, 6), s=(1, rnd.uniform(.55, .9), rnd.uniform(.8, 1.2))), F, False)
        if rnd.random() < .5:
            put('moss', xf(V, (x, h - r * .3 + .12, z), s=(.85, .35, .85)), F, False)
        n += 1


def esplanade():
    """the castle esplanade: low parapets along its edges, lamps"""
    g, m = GATE, MILE
    dx, dz = m[0] - g[0], m[1] - g[1]
    L = hypot(dx, dz)
    U = Vector((dx / L, 0, dz / L))
    N = Vector((U.z, 0, -U.x))
    G0 = Vector((g[0], 0, g[1]))
    for sd in (-1, 1):
        t = 8.0
        while t < L * .78:
            a = G0 + U * t + N * (sd * 14.2)
            b = G0 + U * (t + 3.0) + N * (sd * 14.2)
            ya = edi_ground(a.x - N.x * sd * 1.5, a.z - N.z * sd * 1.5)
            yb = edi_ground(b.x - N.x * sd * 1.5, b.z - N.z * sd * 1.5)
            V = [tuple(a + UP * (ya - .4) + N * .3), tuple(b + UP * (yb - .4) + N * .3), tuple(b + UP * (yb + .9) + N * .3), tuple(a + UP * (ya + .9) + N * .3),
                 tuple(a + UP * (ya - .4) - N * .3), tuple(b + UP * (yb - .4) - N * .3), tuple(b + UP * (yb + .9) - N * .3), tuple(a + UP * (ya + .9) - N * .3)]
            put('f_castle', V, [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (4, 5, 1, 0)])
            V2 = [tuple(a + UP * (ya + .9) + N * .38), tuple(b + UP * (yb + .9) + N * .38), tuple(b + UP * (yb + 1.05) + N * .38), tuple(a + UP * (ya + 1.05) + N * .38),
                  tuple(a + UP * (ya + .9) - N * .38), tuple(b + UP * (yb + .9) - N * .38), tuple(b + UP * (yb + 1.05) - N * .38), tuple(a + UP * (ya + 1.05) - N * .38)]
            put('trim', V2, [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (4, 5, 1, 0)])
            if int(t) % 24 == 8:
                q = G0 + U * (t + 1.5) + N * (sd * 12.8)
                EXTRA['lamps2'].append([round(q.x, 2), round(edi_ground(q.x, q.z), 2), round(q.z, 2)])
            t += 3.0


BUNT = ['flR', 'flY', 'doorB', 'flW', 'leaf', 'flP']


def bunting():
    """strings of little flags across the Old Town's streets, from wall to wall"""
    mat('flagW', (250, 250, 250), .6)
    done = []
    for fl in D['footLines']:
        acc = 0.0
        for i in range(len(fl) - 1):
            a, c = fl[i], fl[i + 1]
            L = hypot(c[0] - a[0], c[1] - a[1])
            if L < .5:
                continue
            ux, uz = (c[0] - a[0]) / L, (c[1] - a[1]) / L
            t = (9 - acc) % 9
            while t < L:
                x, z = a[0] + ux * t, a[1] + uz * t
                t += 9
                if zone({'c': (x, z), 'inC': 0}) != 'OT' or bld_at(x, z) >= 0 or any(hypot(x - p[0], z - p[1]) < 11 for p in done):
                    continue
                ends = []
                for sd in (1, -1):
                    d = .5
                    while d < 9 and bld_at(x + uz * sd * d, z - ux * sd * d) < 0:
                        d += .4
                    ends.append(d if d < 9 else None)
                if None in ends or ends[0] + ends[1] < 4:
                    continue
                done.append((x, z))
                A = Vector((x + uz * (ends[0] - .1), 6.6, z - ux * (ends[0] - .1)))
                B = Vector((x - uz * (ends[1] - .1), 6.6, z + ux * (ends[1] - .1)))
                n = 10
                pts = [A + (B - A) * (k / n) - UP * (.9 * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)]
                put_tube('iron', [tuple(q) for q in pts], .015, 3, False)
                span = (B - A).length
                nf = int(span / .55)
                for k in range(nf):
                    f0 = (k + .1) / nf
                    f1 = (k + .9) / nf
                    q0 = A + (B - A) * f0 - UP * (.9 * 4 * f0 * (1 - f0))
                    q1 = A + (B - A) * f1 - UP * (.9 * 4 * f1 * (1 - f1))
                    tip = (q0 + q1) / 2 - UP * .38
                    put(BUNT[k % len(BUNT)], [tuple(q0), tuple(q1), tuple(tip)], [(0, 1, 2)])
            acc = (acc + L) % 9


# ---------------- castle walls, towers, the gate ----------------
def castle():
    P = PLAT if area2(PLAT) > 0 else PLAT[::-1]
    n = len(P)
    wm = 'f_castle'
    gate_d = 12.5
    for i in range(n):
        a, c = P[i], P[(i + 1) % n]
        L = hypot(c[0] - a[0], c[1] - a[1])
        if L < .5:
            continue
        U = Vector((c[0] - a[0], 0, c[1] - a[1])) / L
        N = Vector((U.z, 0, -U.x))
        A = Vector((a[0], 0, a[1]))
        # split round the gate
        cuts = [(0, L)]
        gu = (GATE[0] - a[0]) * U.x + (GATE[1] - a[1]) * U.z
        gv = abs((GATE[0] - a[0]) * N.x + (GATE[1] - a[1]) * N.z)
        if gv < 14 and -gate_d < gu < L + gate_d:
            cuts = [(0, max(0, gu - gate_d)), (min(L, gu + gate_d), L)]
        for s0, s1 in cuts:
            if s1 - s0 < .5:
                continue
            m = A + U * ((s0 + s1) / 2) - N * .6
            hl = (s1 - s0) / 2 + .8
            obox(wm, m + UP * (H - 5), U, UP, N, hl, 8.2, 1.3)       # the curtain wall, down into the cliff
            obox('trim', m + UP * (H + 3.3) + N * .1, U, UP, N, hl, .15, 1.45)  # a string course under the parapet
            k = max(1, int((s1 - s0) / 2.2))
            for j in range(k):
                uu = s0 + (j + .5) * (s1 - s0) / k
                obox(wm, A + U * uu - N * .6 + UP * (H + 3.75) + N * .95, U, UP, N, .55, .42, .3)
            # cannon-slot windows on long runs
            if s1 - s0 > 10:
                for j in range(int((s1 - s0) / 9)):
                    uu = s0 + (j + .5) * (s1 - s0) / int((s1 - s0) / 9)
                    obox('iron', A + U * uu - N * .6 + UP * (H + 1.2) + N * .72, U, UP, N, .35, .5, .05)
    # round towers with conical slate caps at the sharper corners
    for i in range(n):
        p0, p1, p2 = P[i - 1], P[i], P[(i + 1) % n]
        e1 = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized()
        e2 = Vector((p2[0] - p1[0], p2[1] - p1[1])).normalized()
        turn = abs(atan2(e1.x * e2.y - e1.y * e2.x, e1.dot(e2)))
        if turn < .25 or hypot(p1[0] - GATE[0], p1[1] - GATE[1]) < 16:
            continue
        x, z = p1
        tall = (i % 2 == 0)
        put_lathe(wm, [(0, H - 13), (3.6, H - 13), (3.1, H + 3), (3.1, H + 4.2), (3.7, H + 4.6), (3.7, H + 5.4), (0, H + 5.4)], (x, 0, z), 20, False)
        if tall:
            put_lathe('slate', [(0, 0), (4.0, 0), (2.6, 2.2), (.9, 5.2), (0, 6.6)], (x, H + 5.4, z), 16)
            blob('gold', (x, H + 12.1, z), .22, sub=1, bump=0)
        else:
            for k in range(8):
                ang = k / 8 * 2 * pi
                ybox(wm, x + cos(ang) * 3.4, H + 5.4, z - sin(ang) * 3.4, .55, .4, .35, ang + pi / 2)
    # the gatehouse: two drum towers and a battlemented arch over the way in
    best = None
    for i in range(n):
        a, c = P[i], P[(i + 1) % n]
        d = seg_dist(GATE[0], GATE[1], a, c)
        if best is None or d < best[0]:
            best = (d, a, c)
    _, a, c = best
    L = hypot(c[0] - a[0], c[1] - a[1])
    U = Vector((c[0] - a[0], 0, c[1] - a[1])) / L
    N = Vector((U.z, 0, -U.x))
    gu = (GATE[0] - a[0]) * U.x + (GATE[1] - a[1]) * U.z
    G0 = Vector((a[0], 0, a[1])) + U * gu - N * .6
    for s in (-1, 1):
        t = G0 + U * (s * (gate_d + .5))
        put_lathe(wm, [(0, H - 13), (4.2, H - 13), (3.7, H + 6), (3.7, H + 8.6), (4.3, H + 9.0), (4.3, H + 9.8), (0, H + 9.8)], (t.x, 0, t.z), 22, False)
        for k in range(9):
            ang = k / 9 * 2 * pi
            ybox(wm, t.x + cos(ang) * 4.0, H + 9.8, t.z - sin(ang) * 4.0, .6, .45, .35, ang + pi / 2)
        put_lathe('slate', [(0, 0), (2.4, 0), (1.2, 2.6), (0, 4.6)], (t.x, H + 9.8, t.z), 12)
    # the arch: a stone bridge between the towers with a battlement, and a hanging portcullis
    obox(wm, G0 + UP * (H + 9.3), U, UP, N, gate_d, 1.1, 1.6)
    for k in range(10):
        uu = -gate_d + (k + .5) * 2 * gate_d / 10
        obox(wm, G0 + U * uu + UP * (H + 10.8) + N * 1.25, U, UP, N, .55, .42, .3)
    path = [tuple(G0 + U * (gate_d * cos(t)) + UP * (H + 5.2 + 3.0 * sin(t)) + N * 1.65) for t in [k / 12 * pi for k in range(13)]]
    put_tube('trim', path, .45, 8, True)
    for k in range(9):
        uu = -6 + k * 1.5
        put_tube('iron', [tuple(G0 + U * uu + UP * (H + 8.2) + N * 1.5), tuple(G0 + U * uu + UP * (H + 6.6) + N * 1.5)], .09, 6, True)
    obox('iron', G0 + UP * (H + 7.7) + N * 1.5, U, UP, N, 6.2, .08, .08)
    # a saltire flying over the palace
    fx, fz = 69.7, 64.3
    top = H + 22
    put_tube('white', [(fx, H + 10, fz), (fx, top + 4, fz)], .14, 8, True)
    blob('gold', (fx, top + 4.2, fz), .25, sub=1, bump=0)
    fl = [(fx, top + 3.8, fz), (fx + 5.5, top + 3.4, fz + .6), (fx + 5.5, top + .3, fz + .6), (fx, top + .7, fz)]
    put('flagB', fl, [(0, 1, 2, 3)])
    for (p, q) in (((fx + .3, top + 3.6), (fx + 5.3, top + .5)), ((fx + .3, top + .9), (fx + 5.3, top + 3.2))):
        V = [(p[0], p[1] + .32, fz + .02 + (p[0] - fx) * .11), (q[0], q[1] + .32, fz + .02 + (q[0] - fx) * .11),
             (q[0], q[1] - .32, fz + .02 + (q[0] - fx) * .11), (p[0], p[1] - .32, fz + .02 + (p[0] - fx) * .11)]
        put('white', V, [(0, 1, 2, 3)])


# ---------------- the Ross Fountain (same sizes as the game's, so its animated water veils still fit) ----------------
def scallop_lathe(mk, prof, pos, seg, lobes, amp, rows):
    V, F = lathe(prof, seg)
    V2 = []
    for idx, (x, y, z) in enumerate(V):
        row, k = divmod(idx, seg)
        if row in rows:
            a = k / seg * 2 * pi
            f = 1 + amp * cos(a * lobes)
            x, z = x * f, z * f
            y += amp * 2.2 * max(0, cos(a * lobes))
        V2.append((x, y, z))
    put(mk, xf(V2, pos), F, True)


def figure(pos, yaw, s, seated):
    """a small gilded figure: body, head, arms; a curled fish tail when seated"""
    x, y, z = pos

    def P(u, v, w):
        q = xf([(u * s, v * s, w * s)], (x, y, z), yaw)[0]
        return q
    put_tube('gold', [P(0, .0, 0), P(0, .45, .02), P(0, .9, 0)], [.2 * s, .24 * s, .17 * s], 10)
    blob('gold', P(0, 1.12, 0), .17 * s, sub=2, bump=0)
    blob('gold', P(0, 1.18, -.06), .19 * s, (1, .9, 1), sub=1, bump=.1)  # hair bun
    for sd in (-1, 1):
        put_tube('gold', [P(sd * .2, .85, 0), P(sd * .38, .6, .12), P(sd * .3, .95 if sd > 0 else .45, .3)], .065 * s, 6)
    if seated:
        put_tube('gold', [P(0, 0, 0), P(0, -.2, .35), P(.15, -.25, .75), P(.4, -.05, .95), P(.55, .2, .85)], [.21 * s, .19 * s, .14 * s, .09 * s, .04 * s], 10)
        V = [P(.5, .2, .85), P(.85, .5, .7), P(.75, .05, 1.1)]
        put('gold', V, [(0, 1, 2)])
    else:
        put_tube('gold', [P(0, 0, 0), P(0, -.55, .02), P(0, -1.0, 0)], [.24 * s, .3 * s, .32 * s], 10)


def fountain():
    fx, fz = D['fountain']
    # stone basin with a moulded kerb and glossy water
    put_lathe('kerb', [(6.6, -.05), (7.3, -.05), (7.35, .25), (7.2, .35), (7.25, .7), (7.5, .78), (7.5, .92), (6.7, .92), (6.6, .3), (6.55, -.05)], (fx, 0, fz), 64)
    put_lathe('water', [(0, .62), (6.62, .62)], (fx, 0, fz), 48)
    # pedestal, bowls with scalloped rims, gilded bands
    put_lathe('teal', [(0, 0), (2.6, 0), (2.6, .35), (2.2, .45), (1.9, .9), (1.5, 1.2), (1.25, 2.2), (1.45, 2.5), (1.0, 2.8), (.85, 3.3), (1.1, 3.5), (0, 3.5)], (fx, 0, fz), 32)
    put_tube('gold', [(fx + 1.52 * cos(a), 2.5, fz + 1.52 * sin(a)) for a in [k / 32 * 2 * pi for k in range(33)]], .09, 6, False)
    scallop_lathe('teal', [(.8, 0), (1.6, -.35), (2.8, -.3), (3.5, -.1), (3.68, .1), (3.6, .12), (2.8, -.05), (.8, .05)], (fx, 4.3, fz), 64, 16, .04, (3, 4))
    put_tube('gold', [(fx + 3.68 * cos(a), 4.42, fz + 3.68 * sin(a)) for a in [k / 64 * 2 * pi for k in range(65)]], .1, 6, False)
    put_lathe('teal', [(0, 0), (.75, 0), (.55, .6), (.45, 1.8), (.65, 2.1), (.4, 2.5), (0, 2.5)], (fx, 4.3, fz), 20)
    scallop_lathe('teal', [(.4, 0), (.9, -.25), (1.6, -.15), (1.96, .05), (1.9, .08), (1.4, -.04), (.4, .05)], (fx, 7.1, fz), 48, 12, .05, (3, 4))
    put_tube('gold', [(fx + 1.96 * cos(a), 7.17, fz + 1.96 * sin(a)) for a in [k / 48 * 2 * pi for k in range(49)]], .07, 6, False)
    put_lathe('gold', [(0, 0), (.45, 0), (.3, .4), (.35, .8), (0, .85)], (fx, 7.1, fz), 16)
    figure((fx, 8.95, fz), 0.0, 1.15, False)
    for k in range(4):
        a = k * pi / 2 + pi / 4
        figure((fx + cos(a) * 2.05, 1.2, fz - sin(a) * 2.05), a + pi / 2, .95, True)
    for k in range(8):  # scroll brackets under the lower bowl
        a = k * pi / 4
        c = (fx + cos(a) * 1.25, 3.85, fz - sin(a) * 1.25)
        path = [(c[0] + cos(a) * (.35 * cos(t)), c[1] + .35 * sin(t), c[2] - sin(a) * (.35 * cos(t))) for t in [j / 8 * 1.3 * pi - .4 for j in range(9)]]
        put_tube('gold', path, .08, 6, True)
    # a ring of flower beds round the basin (low, so nothing blocks the way)
    rnd = random.Random(3)
    for k in range(10):
        a0 = k / 10 * 2 * pi + .12
        a1 = a0 + 2 * pi / 10 - .24
        for j in range(5):
            a = a0 + (a1 - a0) * (j + .5) / 5
            for rr in (8.6, 9.3):
                x, z = fx + cos(a) * rr, fz - sin(a) * rr
                blob('leafD', (x, .1, z), .34, (1.2, .55, 1.2), 1, k * 9 + j, .2)
                blob(FLOW[(k + j) % len(FLOW)], (x + rnd.uniform(-.1, .1), .3, z + rnd.uniform(-.1, .1)), .13, (1, .7, 1), 1, j, 0)
        V = []
        F = []
        for j in range(9):
            a = a0 + (a1 - a0) * j / 8
            for rr in (8.2, 9.8):
                V.append((fx + cos(a) * rr, .1, fz - sin(a) * rr))
        for j in range(8):
            F.append((j * 2, j * 2 + 2, j * 2 + 3, j * 2 + 1))
        put('soil', V, [f if True else f for f in F])
        for rr in (8.15, 9.85):
            put_tube('kerb', [(fx + cos(a0 + (a1 - a0) * j / 8) * rr, .1, fz - sin(a0 + (a1 - a0) * j / 8) * rr) for j in range(9)], .1, 5, True)


# ---------------- The Hub: the Tolbooth spire at the top of the Royal Mile ----------------
def hub():
    x, z = HUB
    m = 'f_greyB'
    for k in range(4):
        ang = k * pi / 2
        U = Vector((cos(ang), 0, -sin(ang)))
        N = Vector((sin(ang), 0, cos(ang)))
        c = Vector((x, 0, z)) + N * 4.5
        obox(m, c + UP * 15, U, UP, N, 4.5, 15, .2)
        # tall pointed lancet windows and a clock
        for sd in (-1, 1):
            p = c + U * (sd * 1.6) + N * .22
            quad('trim', p - U * .75 + UP * 17, p + U * .75 + UP * 17, p + U * .75 + UP * 25, p - U * .75 + UP * 25, N)
            quad('glass', p - U * .5 + UP * 17.3 + N * .02, p + U * .5 + UP * 17.3 + N * .02, p + U * .5 + UP * 24.2 + N * .02, p - U * .5 + UP * 24.2 + N * .02, N)
            V = [tuple(p - U * .75 + UP * 25), tuple(p + U * .75 + UP * 25), tuple(p + UP * 26.4)]
            put('trim', V, [face_tri(V, 0, 1, 2, N)])
        put_lathe('trim', [(0, 0), (1.3, 0), (1.3, .15), (0, .15)], tuple(c + UP * 12.5 + N * .2), 24, pitch=pi / 2, yaw=ang)
        put_lathe('gold', [(0, 0), (1.05, 0), (1.05, .05), (0, .05)], tuple(c + UP * 12.5 + N * .36), 24, pitch=pi / 2, yaw=ang)
        for sd in (-1, 1):  # corner buttresses with pinnacles
            q = Vector((x, 0, z)) + N * 4.6 + U * (sd * 4.6)
            obox(m, q + UP * 15.5, U, UP, N, .55, 15.5, .55)
            put_lathe(m, [(0, 0), (.7, 0), (.7, 1.2), (.55, 1.4), (0, 6.5)], tuple(q + UP * 31), 8, False)
            blob('gold', tuple(q + UP * 37.6), .16, sub=1, bump=0)
    obox('trim', Vector((x, 30.3, z)), Vector((1, 0, 0)), UP, Vector((0, 0, 1)), 5.0, .3, 5.0)
    merlons([(x - 4.8, z - 4.8), (x + 4.8, z - 4.8), (x + 4.8, z + 4.8), (x - 4.8, z + 4.8)], 30.6, m)
    put_lathe(m, [(0, 0), (4.0, 0), (3.6, 3), (2.6, 12), (1.6, 22), (.8, 32), (.2, 40), (0, 41)], (x, 31, z), 8, False, yaw=pi / 8)
    for k in range(4):
        yy = 34 + k * 7.5
        rr = 3.55 - (yy - 31) * .085
        put_tube('trim', [(x + rr * cos(a), yy, z + rr * sin(a)) for a in [j / 8 * 2 * pi + pi / 8 for j in range(9)]], .22, 5, False)
    blob('gold', (x, 72.4, z), .45, sub=2, bump=0)


# ---------------- trees, lamps, bushes: one prototype each, instanced by the game ----------------
def proto_tree(name, seed, tall):
    CUR[0] = PROTO.setdefault(name, {})
    rnd = random.Random(seed)
    hgt = 6.5 if tall else 5.0
    put_tube('bark', [(0, -.2, 0), (0, 1.6, 0), (.15, 3.0, .1), (.1, hgt * .62, 0)], [.42, .34, .27, .2], 9)
    for k in range(3):
        a = k * 2.1 + .4
        put_tube('bark', [(0, 2.0 + k * .5, 0), (cos(a) * 1.0, 3.0 + k * .5, sin(a) * 1.0), (cos(a) * 1.8, 3.8 + k * .5, sin(a) * 1.8)], [.17, .12, .07], 6)
    cl = [(0, hgt * .8, 0, 2.1)]
    for k in range(7):
        a = k / 7 * 2 * pi + rnd.uniform(-.3, .3)
        cl.append((cos(a) * 1.75, hgt * .66 + rnd.uniform(-.3, .5), sin(a) * 1.75, rnd.uniform(1.15, 1.45)))
    for k in range(5):
        a = k / 5 * 2 * pi + .6
        cl.append((cos(a) * 1.1, hgt * .95 + rnd.uniform(-.2, .3), sin(a) * 1.1, rnd.uniform(1.0, 1.25)))
    cl.append((0, hgt * 1.1, 0, 1.1))
    for i, (x, y, z, r) in enumerate(cl):
        blob(['leaf', 'leafB', 'leafD'][i % 3] if not tall else ['leafD', 'leaf', 'leafD'][i % 3], (x, y, z), r, (1, .85, 1), 2, seed + i, .22)
    CUR[0] = GEO


def proto_lamp():
    """a Victorian street lamp: fluted column, collar, ladder bar, square lantern with a crown"""
    CUR[0] = PROTO.setdefault('proto_lamp', {})
    put_lathe('iron', [(0, 0), (.3, 0), (.3, .15), (.22, .3), (.2, .7), (.14, .85), (.12, 1.0), (0, 1.0)], (0, 0, 0), 10)
    put_lathe('iron', [(.1, 0), (.09, 2.6), (.13, 2.7), (.13, 2.85), (.08, 2.95), (.08, 3.35), (0, 3.35)], (0, 1.0, 0), 10)
    put_tube('iron', [(-.42, 3.9, 0), (.42, 3.9, 0)], .035, 6, True)
    for s in (-1, 1):
        blob('iron', (s * .44, 3.9, 0), .06, sub=1, bump=0)
    put_lathe('iron', [(0, 0), (.15, 0), (.24, .14), (0, .14)], (0, 4.35, 0), 4, False, yaw=pi / 4)
    put_lathe('lampG', [(.2, 0), (.32, .6), (.3, .62), (0, .62)], (0, 4.49, 0), 4, False, yaw=pi / 4)
    put_lathe('lampG', [(0, 0), (.2, 0)], (0, 4.49, 0), 4, False, yaw=pi / 4)
    put_lathe('iron', [(0, 0), (.42, 0), (.4, .05), (.12, .32), (.06, .42), (0, .42)], (0, 5.1, 0), 4, False, yaw=pi / 4)
    blob('iron', (0, 5.58, 0), .08, sub=1, bump=0)
    CUR[0] = GEO


def proto_bush():
    CUR[0] = PROTO.setdefault('proto_bush', {})
    for i, (x, y, z, r) in enumerate(((0, .7, 0, 1.1), (.8, .5, .3, .8), (-.7, .5, -.3, .85), (.1, .5, -.8, .7))):
        blob(['leafD', 'leaf', 'leafB'][i % 3], (x, y, z), r, (1, .8, 1), 2, 40 + i, .18)
    for k in range(5):
        a = k * 1.3
        blob(['flY', 'flW', 'flP'][k % 3], (cos(a) * .9, .9 + (k % 2) * .3, sin(a) * .9), .12, (1, .7, 1), 1, k, 0)
    CUR[0] = GEO


# ---------------- build everything ----------------
if OLD:
    ground()
    rock()
    castle()
for k in range(len(BLD)):
    building(k)
if OLD:
    fountain()
    hub()
    bunting()
    proto_tree('proto_tree_b', 23, True)   # the trees on the rock's slopes (the street trees are the game's shared cartoon kit)
    proto_lamp()
    proto_bush()
if PLACE == 'dean':
    # greenery along the Water of Leith: flowering bushes on the banks (instanced by the game, no collision)
    proto_bush()
    EXTRA['bushes'] = []
    for poly in D['water']:
        r = clean_ring(poly[0])
        if len(r) < 3:
            continue
        sgn = 1 if area2(r) > 0 else -1
        acc = 0.0
        for i in range(len(r)):
            a, c = r[i - 1], r[i]
            L = hypot(c[0] - a[0], c[1] - a[1])
            t = (7 - acc) % 7
            while t < L:
                x, z = a[0] + (c[0] - a[0]) * t / L, a[1] + (c[1] - a[1]) * t / L
                nx, nz = (c[1] - a[1]) / L * sgn, -(c[0] - a[0]) / L * sgn
                bx, bz = x + nx * 2.2, z + nz * 2.2
                if abs(bx) < 340 and abs(bz) < 340 and bld_at(bx, bz) < 0 and not in_road(bx, bz) and not near_foot(bx, bz, 1.6):
                    EXTRA['bushes'].append([round(bx, 1), round(bz, 1), round(.7 + ((i * 7 + int(t)) % 5) * .1, 2)])
                t += 7
            acc = (acc + L) % 7
TREES = [(t[0], t[2], t[3]) for t in D.get('tree', [])]
LAMPS = [(l[0], l[2]) for l in D.get('lamp', [])]
BUSHES = [(b[0], b[2], b[3]) for b in D.get('bush', [])]


def write_glb(path):
    """plain-Python glTF writer: one node per material (plus the proto_* nodes), y-up game coordinates"""
    import struct
    bin_ = bytearray()
    views, accs, meshes, nodes, mats = [], [], [], [], []
    mindex = {}

    def material(mk):
        key = 'eo_' + mk
        if key in mindex:
            return mindex[key]
        P = MPAR[key]
        c = lin(P['rgb'])
        m = {'name': key, 'doubleSided': True,
             'pbrMetallicRoughness': {'baseColorFactor': [c[0], c[1], c[2], 1], 'metallicFactor': P['metal'], 'roughnessFactor': P['rough']}}
        ext = {}
        if P['emit']:
            m['emissiveFactor'] = [c[0], c[1], c[2]]
            if P['emit'] > 1:
                ext['KHR_materials_emissive_strength'] = {'emissiveStrength': P['emit']}
        if P['coat'] >= .3:
            ext['KHR_materials_clearcoat'] = {'clearcoatFactor': P['coat'], 'clearcoatRoughnessFactor': .08}
        if ext:
            m['extensions'] = ext
        mindex[key] = len(mats)
        mats.append(m)
        return mindex[key]

    def add_view(data, target):
        while len(bin_) % 4:
            bin_.append(0)
        off = len(bin_)
        bin_.extend(data)
        views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(data), 'target': target})
        return len(views) - 1

    def pack(pos, nrm, idx, mk, col=None):
        if not idx:
            return None
        if QZ[0]:  # positions as 16-bit integers on a 1.3 cm grid (the node scales them back: KHR_mesh_quantization)
            qp = [tuple(int(round(c / QS)) for c in p) for p in pos]
            pb = b''.join(struct.pack('<hhhxx', *q) for q in qp)
            mn = [min(q[k] for q in qp) for k in range(3)]
            mx = [max(q[k] for q in qp) for k in range(3)]
            accs.append({'bufferView': add_view(pb, 34962), 'componentType': 5122, 'count': len(pos), 'type': 'VEC3', 'min': mn, 'max': mx})
            views[-1]['byteStride'] = 8
        else:
            pb = struct.pack('<%df' % (len(pos) * 3), *[c for p in pos for c in p])
            mn = [min(p[k] for p in pos) for k in range(3)]
            mx = [max(p[k] for p in pos) for k in range(3)]
            accs.append({'bufferView': add_view(pb, 34962), 'componentType': 5126, 'count': len(pos), 'type': 'VEC3', 'min': mn, 'max': mx})
        at = {'POSITION': len(accs) - 1}
        if nrm is not None:  # normals as normalized bytes (KHR_mesh_quantization)
            nb = b''.join(struct.pack('<bbbx', *[max(-127, min(127, int(round(c * 127)))) for c in n]) for n in nrm)
            accs.append({'bufferView': add_view(nb, 34962), 'componentType': 5120, 'normalized': True, 'count': len(nrm), 'type': 'VEC3'})
            views[-1]['byteStride'] = 4
            at['NORMAL'] = len(accs) - 1
        if col is not None:
            cb_ = b''.join(struct.pack('<BBBB', *[max(0, min(255, int(round(v * 255)))) for v in c], 255) for c in col)
            accs.append({'bufferView': add_view(cb_, 34962), 'componentType': 5121, 'normalized': True, 'count': len(col), 'type': 'VEC4'})
            views[-1]['byteStride'] = 4
            at['COLOR_0'] = len(accs) - 1
        if len(pos) < 65536:
            ib = struct.pack('<%dH' % len(idx), *idx)
            ct = 5123
        else:
            ib = struct.pack('<%dI' % len(idx), *idx)
            ct = 5125
        accs.append({'bufferView': add_view(ib, 34963), 'componentType': ct, 'count': len(idx), 'type': 'SCALAR'})
        return {'attributes': at, 'indices': len(accs) - 1, 'material': material(mk)}

    def prim(g, mk):
        """two primitives per material: flat faces without normals (shared corners; three.js shades them flat) and
        smooth faces with byte normals"""
        out = []
        # flat
        pos, idx, vmap, cols = [], [], {}, []
        for f, sm in zip(g.F, g.S):
            if sm:
                continue
            ids = []
            for i in f:
                v = g.V[i]
                cc = g.C[i] if g.C else None
                key = (round(v[0], 4), round(v[1], 4), round(v[2], 4), cc)
                if key not in vmap:
                    vmap[key] = len(pos)
                    pos.append(v)
                    cols.append(cc)
                ids.append(vmap[key])
            for k in range(1, len(ids) - 1):
                if ids[0] != ids[k] and ids[k] != ids[k + 1] and ids[0] != ids[k + 1]:
                    idx += [ids[0], ids[k], ids[k + 1]]
        # split big ones so each fits 16-bit indices
        if pos:
            if len(pos) < 65536:
                out.append(pack(pos, None, idx, mk, cols if g.C else None))
            else:
                tri = [idx[k:k + 3] for k in range(0, len(idx), 3)]
                while tri:
                    m2, p2, i2, c2 = {}, [], [], []
                    while tri and len(p2) < 65530:
                        t = tri.pop()
                        for i in t:
                            if i not in m2:
                                m2[i] = len(p2)
                                p2.append(pos[i])
                                c2.append(cols[i])
                            i2.append(m2[i])
                    out.append(pack(p2, None, i2, mk, c2 if g.C else None))
        # smooth
        acc_n = {}
        for f, sm in zip(g.F, g.S):
            if not sm:
                continue
            a, b, c = Vector(g.V[f[0]]), Vector(g.V[f[1]]), Vector(g.V[f[2]])
            n = (b - a).cross(c - a)
            if len(f) == 4:
                n = n + (c - a).cross(Vector(g.V[f[3]]) - a)
            for i in f:
                acc_n[i] = acc_n.get(i, Vector((0, 0, 0))) + n
        pos, nrm, idx, vmap = [], [], [], {}
        col = [] if g.C else None
        for f, sm in zip(g.F, g.S):
            if not sm:
                continue
            ids = []
            for i in f:
                if i not in vmap:
                    if len(pos) >= 65530:
                        out.append(pack(pos, nrm, idx, mk, col))
                        pos, nrm, idx, vmap = [], [], [], {}
                        col = [] if g.C else None
                        ids = []
                        break
                    vmap[i] = len(pos)
                    pos.append(g.V[i])
                    if col is not None:
                        col.append(g.C[i])
                    q = acc_n[i]
                    nrm.append(tuple(q.normalized()) if q.length > 1e-12 else (0, 1, 0))
                ids.append(vmap[i])
            if len(ids) != len(f):
                ids = []
                for i in f:
                    vmap[i] = len(pos)
                    pos.append(g.V[i])
                    if col is not None:
                        col.append(g.C[i])
                    q = acc_n[i]
                    nrm.append(tuple(q.normalized()) if q.length > 1e-12 else (0, 1, 0))
                    ids.append(vmap[i])
            for k in range(1, len(ids) - 1):
                idx += [ids[0], ids[k], ids[k + 1]]
        if pos:
            out.append(pack(pos, nrm, idx, mk, col))
        return [o for o in out if o]

    tris = 0
    QS = max(abs(c) for g in GEO.values() for v in g.V for c in v) * 1.001 / 32767
    QZ = [True]
    for mk in sorted(GEO):
        prs = prim(GEO[mk], mk)
        if prs:
            tris += sum(accs[pr['indices']]['count'] // 3 for pr in prs)
            meshes.append({'name': 'eo_' + mk, 'primitives': prs})
            nodes.append({'name': 'eo_' + mk, 'mesh': len(meshes) - 1, 'scale': [QS, QS, QS]})
    QZ[0] = False
    for pn in sorted(PROTO):
        prs = [pr for mk, g in sorted(PROTO[pn].items()) for pr in prim(g, mk)]
        meshes.append({'name': pn, 'primitives': prs})
        nodes.append({'name': pn, 'mesh': len(meshes) - 1})
    while len(bin_) % 4:
        bin_.append(0)
    used = sorted({e for m in mats for e in m.get('extensions', {})} | {'KHR_mesh_quantization'})
    gj = {'asset': {'version': '2.0', 'generator': 'style_edioldtown_fn.py'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}],
          'nodes': nodes, 'meshes': meshes, 'materials': mats, 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(bin_)}]}
    gj['extensionsUsed'] = used
    gj['extensionsRequired'] = ['KHR_mesh_quantization']
    js = json.dumps(gj, separators=(',', ':')).encode()
    while len(js) % 4:
        js += b' '
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bin_), 0x004E4942) + bytes(bin_)
    open(path, 'wb').write(out)
    return {'export': path, 'bytes': len(out), 'tris': tris, 'materials': len(mats), 'stats': STATS}


def crop(cx, cz, R):
    """keep only faces within R of (cx, cz) (the ground stays whole): light preview models for Blender renders"""
    KEEP = [GEO[k] for k in ('pave', 'grass', 'setts', 'path') if k in GEO]
    for g in list(GEO.values()):
        F, S = [], []
        for f, sm in zip(g.F, g.S):
            x = sum(g.V[i][0] for i in f) / len(f)
            z = sum(g.V[i][2] for i in f) / len(f)
            if g in KEEP or hypot(x - cx, z - cz) < R:
                F.append(f)
                S.append(sm)
        g.F, g.S = F, S


if not HAVE_BPY:
    _out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KIT, 'edioldtown_fn.glb')
    if len(sys.argv) > 2 and sys.argv[2] in ('W', 'E'):
        # one half of the place (split at x = 0) for a light Blender Draco pass; the protos go with the east half
        for g in list(GEO.values()):
            keep = [(f, sm) for f, sm in zip(g.F, g.S) if (sum(g.V[i][0] for i in f) / len(f) < 0) == (sys.argv[2] == 'W')]
            g.F, g.S = [f for f, _ in keep], [sm for _, sm in keep]
        if sys.argv[2] == 'W':
            PROTO.clear()
    elif len(sys.argv) > 2:
        crop(*[float(v) for v in sys.argv[2].split(',')])
    print(write_glb(_out))
    if len(sys.argv) <= 2:
        json.dump(EXTRA, open(os.path.join(KIT, 'style_edi%s_extra.json' % PLACE), 'w'), separators=(',', ':'))
    raise SystemExit(0)


def make_mesh(name, geos):
    me = bpy.data.meshes.new(name)
    V, F, S, M = [], [], [], []
    mats = []
    for mk, g in geos.items():
        o = len(V)
        mi = len(mats)
        mats.append(MATS['eo_' + mk])
        V.extend(G(*v) for v in g.V)
        F.extend(tuple(i + o for i in f) for f in g.F)
        S.extend(g.S)
        M.extend([mi] * len(g.F))
    me.from_pydata(V, [], F)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('use_smooth', S)
    me.polygons.foreach_set('material_index', M)
    me.update()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


OBJS = []
for mk, g in GEO.items():
    OBJS.append(make_mesh('eo_' + mk, {mk: g}))
PROTOS = {}
for pn, geos in PROTO.items():
    PROTOS[pn] = make_mesh(pn, geos)
TRIS = sum(sum(len(f) - 2 for f in g.F) for g in GEO.values())
PTRIS = {pn: sum(sum(len(f) - 2 for f in g.F) for g in geos.values()) for pn, geos in PROTO.items()}

# ---------------- light: warm sun, sky-blue fill, punchy grade (or a blue night with warm windows) ----------------
ld = bpy.data.lights.new('eo_sun', 'SUN')
ld.energy = .35 if NIGHT else 6.0
ld.color = (.6, .7, 1) if NIGHT else (1, .9, .76)
ld.angle = math.radians(3)
sun = bpy.data.objects.new('eo_sun', ld)
col.objects.link(sun)
sun.rotation_euler = (math.radians(52), 0, math.radians(-35))
w = bpy.data.worlds.get('eo_world') or bpy.data.worlds.new('eo_world')
sc.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
bgn.inputs[0].default_value = lin((30, 44, 90)) if NIGHT else lin((140, 196, 255))
bgn.inputs[1].default_value = .35 if NIGHT else .75
sc.render.engine = 'BLENDER_EEVEE'
for attr, val in (('use_raytracing', False), ('use_shadows', True), ('use_gtao', True), ('gtao_distance', 2.0),
                  ('taa_render_samples', 24), ('use_volumetric_shadows', False)):
    try:
        setattr(sc.eevee, attr, val)
    except Exception:
        pass
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = .4 if NIGHT else .45
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, 100
sc.render.use_compositing = False
if NIGHT:
    MATS['eo_glassL'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = lin((255, 196, 110))
    MATS['eo_glassL'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 4.0

if globals().get('EXPORT'):
    # protos stay at the origin; everything else is already one mesh per material
    bpy.ops.object.select_all(action='DESELECT')
    for o in col.objects:
        o.select_set(o.type == 'MESH')
    bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True,
                              export_apply=True, export_yup=True, export_animations=False, export_lights=False)
    result = {'export': EXPORT, 'bytes': os.path.getsize(EXPORT), 'objects': len(OBJS), 'tris': TRIS, 'protos': PTRIS, 'stats': STATS}
else:
    # preview: linked copies of the prototypes where the game puts them
    for x, z, s in TREES:
        o = bpy.data.objects.new('t', PROTOS['proto_tree_b'].data)
        o.location = G(x, 0, z)
        o.scale = (s, s, s)
        o.rotation_euler = (0, 0, x * 1.7)
        col.objects.link(o)
    for x, z in LAMPS:
        o = bpy.data.objects.new('l', PROTOS['proto_lamp'].data)
        o.location = G(x, 0, z)
        col.objects.link(o)
    for x, z, s in BUSHES:
        o = bpy.data.objects.new('b', PROTOS['proto_bush'].data)
        o.location = G(x, edi_ground(x, z) - .2, z)
        o.scale = (s * 1.3, s * 1.3, s * 1.3)
        col.objects.link(o)
    for pn, ob in PROTOS.items():
        ob.location = G(0, -50, 0)
    cam_d = bpy.data.cameras.new('eo_cam')
    cam_d.lens = globals().get('LENS', 22)
    cam_d.clip_end = 3000
    cam = bpy.data.objects.new('eo_cam', cam_d)
    col.objects.link(cam)
    sc.camera = cam
    if NIGHT:  # warm lamp glow near the cameras
        for x, z in LAMPS + [(D['fountain'][0] + 9, D['fountain'][1]), (D['fountain'][0] - 9, D['fountain'][1])]:
            if min(hypot(x - p[0], z - p[1]) for p in FOC) < 90:
                l = bpy.data.lights.new('eo_pl', 'POINT')
                l.energy = 900
                l.color = (1, .78, .5)
                l.shadow_soft_size = .3
                lo = bpy.data.objects.new('eo_pl', l)
                lo.location = G(x, 4.6, z)
                col.objects.link(lo)

    def shot(name, loc, target):
        cam.location = G(*loc)
        cam.rotation_euler = (G(*target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, name)
        bpy.ops.render.render(write_still=True)

    shots = globals().get('SHOTS', 'a')
    tag = '_night' if NIGHT else ''
    fx, fz = D['fountain']
    VIEWS = dict(
        a=((-196, 6.5, -205), (-10, 38, 20)),          # the gardens: fountain and the castle on its rock
        b=((335, 2.8, -22), (240, 9, -12)),            # up Castlehill to the castle esplanade
        c=((-330, 190, -390), (40, 10, 30)),            # from the air
        d=((90, 6, 235), (30, 40, 40)),                 # Grassmarket under the rock
        e=((fx + 16, 3.2, fz + 14), (fx, 5, fz)),       # the fountain close up
        f=((150, 45, 10), (40, 42, 30)),                # inside the castle
    )
    for k in shots:
        loc, tgt = VIEWS[k]
        shot('edi_fn_%s%s.png' % (k, tag), loc, tgt)
    result = {'ok': True, 'objects': len(OBJS), 'tris': TRIS, 'protos': PTRIS, 'stats': STATS}
