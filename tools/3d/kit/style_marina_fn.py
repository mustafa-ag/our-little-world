# Dubai Marina and JBR (dubai_marina), style B ("Cartoon" in the game): the Marina and JBR towers (glass in three colours,
# white slab bands, corner fins, crowns with masts and beacons), JBR's podiums along The Walk with shops and striped
# awnings, Dubai Marina Mall with its sign, the Marina Walk along the water (cream and terracotta bands, glass rails,
# lamps, benches), motor yachts and little boats moored along the quays, the JBR beach with parasols and loungers,
# lawns with bushes and flowers. Plain colours only. Night: the same Lit materials as Downtown.
# Builds its own scene "style_marina". Same helpers as style_downtown_fn.py (copied, so each place stands alone).
#   Run as is -> previews in kit/preview/marina_fn_<day|night>_<shot>.png (SHOTS='abc', NIGHT=1).
#   EXPORT=<glb> -> one mesh per material + proto_* (rail, bench, lamp, bush, bushf, yacht, boat), Draco-compressed.
# Data: kit/marina_fn_data.json = city.json ground + the game's collision footprints (blds) dumped from the game.
import bpy, bmesh, math, os, random, json
from math import sin, cos, pi, atan2, hypot
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

random.seed(20)
import time as _time
_T0 = _time.time()
TIMES = {}


class StageStop(Exception):
    pass


def stage(name):
    """progress marker; with STOP=<name> in the globals the build stops here (for testing in pieces)"""
    TIMES[name] = round(_time.time() - _T0, 2)
    if globals().get('STOP') == name:
        raise StageStop(name)


KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
OUT = os.path.join(KIT, 'preview')
os.makedirs(OUT, exist_ok=True)
D = json.load(open(os.path.join(KIT, 'marina_fn_data.json')))
NIGHT = bool(globals().get('NIGHT', 0))
EXPORT = globals().get('EXPORT')
SCN = 'style_marina'
sc = bpy.data.scenes.get(SCN)
if sc:
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    sc = bpy.data.scenes.new(SCN)
try:
    bpy.context.window.scene = sc
except Exception:
    pass
col = sc.collection
for me in [m for m in bpy.data.meshes if (m.name.startswith('dtfn_') or m.name.startswith('proto_')) and m.users == 0]:
    bpy.data.meshes.remove(me)


def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)


# ---------------- materials (prefix dtfn_; names ending in Lit glow at night) ----------------
MATS = {}
GLOW = {}  # name -> (rgb, strength) used for the night preview; the game sets these itself


def mat(name, rgb, rough=.5, coat=0.0, emit=0.0, spec=.45, metal=0.0, glow=None):
    key = 'dtfn_' + name
    if key in MATS:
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
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if emit:  # always glowing (beacons, signs)
        b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = emit
    if glow and NIGHT:
        b.inputs['Emission Color'].default_value = lin(glow[0])
        b.inputs['Emission Strength'].default_value = glow[1]
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = c
    MATS[key] = m
    return key


WARM = ((255, 196, 120), 3.0)
P = dict(
    pave=mat('pave', (232, 206, 170), .8), paveB=mat('paveB', (226, 168, 136), .8), paveC=mat('paveC', (255, 244, 226), .7),
    quay=mat('quay', (214, 190, 156), .85), asphalt=mat('asphalt', (92, 100, 122), .9), dash=mat('dash', (255, 255, 250), .6),
    curb=mat('curb', (236, 236, 240), .6), grass=mat('grass', (104, 200, 80), .85), grassD=mat('grassD', (80, 176, 70), .85),
    pool=mat('pool', (60, 200, 240), .08, coat=.6), white=mat('white', (252, 252, 250), .35, coat=.2),
    cream=mat('cream', (255, 240, 214), .7), sand=mat('sand', (240, 206, 150), .75), sandD=mat('sandD', (214, 172, 116), .75),
    peach=mat('peach', (255, 200, 160), .7), rose=mat('rose', (250, 176, 170), .7), mintW=mat('mintW', (190, 236, 214), .7),
    roof=mat('roof', (238, 226, 206), .8), roofD=mat('roofD', (180, 178, 186), .7),
    glassA=mat('glassA', (70, 150, 235), .15, spec=.5), glassALit=mat('glassALit', (70, 150, 235), .15, spec=.5, glow=WARM),
    glassB=mat('glassB', (40, 186, 196), .15, spec=.5), glassBLit=mat('glassBLit', (40, 186, 196), .15, spec=.5, glow=WARM),
    glassC=mat('glassC', (96, 118, 232), .15, spec=.5), glassCLit=mat('glassCLit', (96, 118, 232), .15, spec=.5, glow=WARM),
    win=mat('win', (60, 110, 170), .1, coat=.5, spec=.7), winLit=mat('winLit', (60, 110, 170), .1, coat=.5, spec=.7, glow=WARM),
    shop=mat('shop', (120, 190, 230), .1, coat=.4, spec=.7), shopLit=mat('shopLit', (120, 190, 230), .1, coat=.4, glow=((255, 220, 160), 2.2)),
    trim=mat('trim', (255, 250, 240), .45, coat=.2), gold=mat('gold', (240, 190, 70), .25, spec=.9, metal=.6),
    steel=mat('steel', (200, 210, 222), .25, metal=.5), dark=mat('dark', (50, 56, 70), .5),
    burj=mat('burj', (88, 132, 190), .22, spec=.5, metal=.2), burjLit=mat('burjLit', (88, 132, 190), .22, spec=.5, metal=.2, glow=((255, 214, 160), 2.4)),
    burjS=mat('burjS', (240, 244, 250), .3, coat=.2), burjLed=mat('burjLed', (236, 244, 255), .2, coat=.3, glow=((200, 225, 255), 6.0)),
    beacon=mat('beacon', (255, 40, 30), .3, emit=4.0),
    mall=mat('mall', (250, 228, 190), .7), mallD=mat('mallD', (232, 196, 146), .7), mallLed=mat('mallLed', (255, 226, 160), .3, glow=((255, 210, 130), 5.0)),
    sign=mat('sign', (255, 226, 150), .25, metal=.4, glow=((255, 220, 150), 6.0)),
    awnR=mat('awnR', (240, 80, 90), .7), awnB=mat('awnB', (50, 150, 230), .7), awnY=mat('awnY', (255, 196, 50), .7), awnG=mat('awnG', (40, 180, 150), .7),
    wood=mat('wood', (176, 112, 64), .55, coat=.3), woodD=mat('woodD', (128, 80, 46), .55, coat=.3),
    leaf=mat('leaf', (60, 178, 76), .5, coat=.2), leafD=mat('leafD', (36, 140, 66), .5, coat=.2), leafY=mat('leafY', (140, 210, 70), .5, coat=.2),
    trunk=mat('trunk', (170, 120, 76), .8), trunkD=mat('trunkD', (138, 94, 58), .8), date=mat('date', (230, 140, 40), .4, coat=.3),
    flowerP=mat('flowerP', (255, 110, 170), .5), flowerY=mat('flowerY', (255, 214, 60), .5), flowerW=mat('flowerW', (255, 250, 250), .5),
    flowerR=mat('flowerR', (240, 60, 70), .5), soil=mat('soil', (110, 74, 48), .9),
    lampGlow=mat('lampGlow', (255, 246, 220), .3, glow=((255, 220, 160), 8.0)), lantern=mat('lantern', (255, 200, 110), .3, glow=((255, 190, 90), 6.0)),
    railGlass=mat('railGlass', (170, 230, 240), .05, coat=.5), terra=mat('terra', (226, 120, 80), .6, coat=.2),
    navy=mat('navy', (40, 70, 140), .5), red=mat('red', (230, 60, 60), .4, coat=.3), canvas=mat('canvas', (255, 248, 236), .7),
)
GLASS = [('glassA', 'glassALit'), ('glassB', 'glassBLit'), ('glassC', 'glassCLit')]


def G(x, y, z):
    return Vector((x, -z, y))


# ---------------- geometry accumulator: one mesh per material in the end ----------------
ACC = {}


def add(m, V, F):
    a = ACC.setdefault(m, [[], []])
    o = len(a[0])
    a[0].extend(V)
    a[1].extend([tuple(i + o for i in f) for f in F])


def xf(V, pos=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
    """scale, roll (about z), pitch (about x), yaw (about y, three.js sense), then move"""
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


def lathe(prof, seg=16, cap=True):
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


def put_lathe(m, prof, pos, seg=16, **kw):
    V, F = lathe(prof, seg)
    add(m, xf(V, pos, **kw), F)


def tube(path, radii, seg=8, cap=True):
    V, F = [], []
    n = len(path)
    Pp = [Vector(p) for p in path]
    up = Vector((0, 1, 0))
    for i in range(n):
        t = (Pp[min(n - 1, i + 1)] - Pp[max(0, i - 1)]).normalized()
        ref = up if abs(t.dot(up)) < .9 else Vector((1, 0, 0))
        nx = t.cross(ref).normalized()
        ny = t.cross(nx).normalized()
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        for k in range(seg):
            a = k / seg * 2 * pi
            V.append(tuple(Pp[i] + (nx * cos(a) + ny * sin(a)) * r))
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F.append((a, b, b + seg, a + seg))
    if cap:
        F.append(tuple(range(seg))[::-1])
        F.append(tuple(range((n - 1) * seg, n * seg)))
    return V, F


def put_tube(m, path, radii, seg=8, cap=True):
    V, F = tube(path, radii, seg, cap)
    add(m, V, F)


def extrude2d(pts, depth, back=True):
    """flat shape in local xy with thickness along z (front face at +z)"""
    n = len(pts)
    V = [(x, y, -depth / 2) for x, y in pts] + [(x, y, depth / 2) for x, y in pts]
    F = [tuple(range(n, 2 * n))]
    if back:
        F.append(tuple(range(n))[::-1])
    for i in range(n):
        j = (i + 1) % n
        F.append((i, j, j + n, i + n))
    return V, F


def leaf(L, Wd, curl=.35, fold=.25, n=8, mw=2, notch=0.0):
    """a leaf/frond lying along +z: pointed tip, folded along the midrib, drooping towards the tip;
    notch>0 makes a serrated edge (palm leaflets) by pulling every other station in"""
    V, F = [], []
    for i in range(n + 1):
        u = i / n
        hw = Wd / 2 * (sin(pi * min(1, u * 1.08)) ** .7)
        if notch and i % 2 == 1:
            hw *= (1 - notch)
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


def bm_take(bm):
    V = [tuple(v.co) for v in bm.verts]
    idx = {v: i for i, v in enumerate(bm.verts)}
    F = [tuple(idx[v] for v in f.verts) for f in bm.faces]
    bm.free()
    return V, F


def rbox(m, cx, cy, cz, sx, sy, sz, yaw=0.0, bev=0.0, seg=2, base=False, drop=()):
    """box centred at (cx,cy,cz) (or standing on cy if base) with size sx,sy,sz in its own frame, turned by yaw; bev
    rounds its edges. drop: faces to leave out ('-y','+y','-z',...) for hidden sides"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bev > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev, sx / 2.1, sy / 2.1, sz / 2.1), segments=seg, profile=.5, affect='EDGES')
    if drop:
        kill = []
        for f in bm.faces:
            n = f.normal
            for d in drop:
                ax = 'xyz'.index(d[1])
                if (n[ax] > .99 and d[0] == '+') or (n[ax] < -.99 and d[0] == '-'):
                    kill.append(f)
        bmesh.ops.delete(bm, geom=list(set(kill)), context='FACES')
    V, F = bm_take(bm)
    add(m, xf(V, (cx, cy + (sy / 2 if base else 0), cz), yaw), F)


def ball(m, x, y, z, r, s=(1, 1, 1), seg=10, rings=6):
    prof = [(r * sin(a), -r * cos(a)) for a in [i / rings * pi for i in range(rings + 1)]]
    V, F = lathe(prof, seg)
    add(m, xf(V, (x, y, z), s=s), F)


def blob(m, x, y, z, r, s=(1, 1, 1), sub=1):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    V, F = bm_take(bm)
    add(m, xf(V, (x, y, z), s=s), F)


# ---------------- 2D polygon helpers (game x,z) ----------------
def area(r):
    return sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r))) / 2


def ccw(r):
    """make the ring positive-area (then the outward normal of edge a->b is (dz,-dx))"""
    return r if area(r) > 0 else r[::-1]


def simplify(r, tol):
    if len(r) < 5:
        return r

    def dp(pts):
        if len(pts) < 3:
            return pts
        a, b = pts[0], pts[-1]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = hypot(dx, dz) or 1e-9
        dm, im = -1, 0
        for i in range(1, len(pts) - 1):
            d = abs((pts[i][0] - a[0]) * dz - (pts[i][1] - a[1]) * dx) / L
            if d > dm:
                dm, im = d, i
        if dm > tol:
            return dp(pts[:im + 1])[:-1] + dp(pts[im:])
        return [a, b]
    # split the closed ring at its two farthest points
    i0 = 0
    i1 = max(range(len(r)), key=lambda i: hypot(r[i][0] - r[0][0], r[i][1] - r[0][1]))
    A = dp(r[i0:i1 + 1])
    B = dp(r[i1:] + [r[0]])
    out = A[:-1] + B[:-1]
    return out if len(out) >= 3 else r


def offset(r, d):
    """offset a ccw ring outward by d (miter, clamped)"""
    n = len(r)
    out = []
    for i in range(n):
        p0, p1, p2 = r[i - 1], r[i], r[(i + 1) % n]
        e1 = (p1[0] - p0[0], p1[1] - p0[1])
        e2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1, l2 = hypot(*e1) or 1e-9, hypot(*e2) or 1e-9
        n1 = (e1[1] / l1, -e1[0] / l1)
        n2 = (e2[1] / l2, -e2[0] / l2)
        bx, bz = n1[0] + n2[0], n1[1] + n2[1]
        bl = hypot(bx, bz)
        if bl < 1e-6:
            bx, bz, k = n1[0], n1[1], 1
        else:
            bx, bz = bx / bl, bz / bl
            k = 1 / max(.35, bx * n1[0] + bz * n1[1])
        out.append((p1[0] + bx * d * k, p1[1] + bz * d * k))
    return out


def inpoly(x, z, r):
    c = False
    j = len(r) - 1
    for i in range(len(r)):
        xi, zi = r[i]
        xj, zj = r[j]
        if (zi > z) != (zj > z) and x < (xj - xi) * (z - zi) / (zj - zi + 1e-12) + xi:
            c = not c
        j = i
    return c


def bbox(r):
    xs = [p[0] for p in r]
    zs = [p[1] for p in r]
    return (min(xs), min(zs), max(xs), max(zs))


class PolySet:
    def __init__(s, polys):  # polys: list of [outer, holes...]
        s.P = [(p, bbox(p[0])) for p in polys]

    def has(s, x, z):
        for p, b in s.P:
            if b[0] <= x <= b[2] and b[1] <= z <= b[3]:
                k = sum(1 for ring in p if inpoly(x, z, ring))
                if k % 2 == 1:
                    return True
        return False


LAND = PolySet(D['land'])
ROADS = PolySet(D['roads'])
BLDS = PolySet([[b['r']] for b in D['L']] + [[b['r']] for b in D['M']])


def ok_spot(x, z, clear=1.5):
    if not LAND.has(x, z) or ROADS.has(x, z):
        return False
    for dx, dz in ((0, 0), (clear, 0), (-clear, 0), (0, clear), (0, -clear)):
        if BLDS.has(x + dx, z + dz):
            return False
    return True


def flat(polys, y, m, walls=0.0, wm=None):
    """flat polygons with holes at height y (top faces up); walls>0 adds a skirt down to y-walls"""
    for p in polys:
        rings = [[(a, b) for a, b in ring] for ring in p]
        rings = [r[:-1] if len(r) > 3 and r[0] == r[-1] else r for r in rings]
        tris = tessellate_polygon([[Vector((a, b, 0)) for a, b in r] for r in rings])
        flatV = [pt for r in rings for pt in r]
        V = [(a, y, b) for a, b in flatV]
        F = []
        for t in tris:
            a, b, c = (flatV[i] for i in t)
            cy_ = (b[1] - a[1]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[1] - a[1])
            F.append(tuple(t) if cy_ > 0 else tuple(t[::-1]))
        add(m, V, F)
        if walls > 0:
            for ri, r in enumerate(rings):
                outer = area(r) > 0
                if ri > 0:
                    outer = not outer
                WV, WF = [], []
                for i in range(len(r)):
                    a, b = r[i], r[(i + 1) % len(r)]
                    k = len(WV)
                    WV += [(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y - walls, b[1]), (a[0], y - walls, a[1])]
                    WF.append((k, k + 1, k + 2, k + 3) if outer else (k + 3, k + 2, k + 1, k))
                add(wm or m, WV, WF)


def walls(r, y0, y1, m, mfun=None):
    """vertical walls of a ccw ring; mfun(i, edge_len) can pick a material per edge"""
    V, F = [], []
    for i in range(len(r)):
        a, b = r[i], r[(i + 1) % len(r)]
        mm = mfun(i, hypot(b[0] - a[0], b[1] - a[1])) if mfun else m
        add(mm, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], [(3, 2, 1, 0)])


def cap(r, y, m, down=False):
    flatV = list(r)
    tris = tessellate_polygon([[Vector((a, b, 0)) for a, b in r]])
    F = []
    for t in tris:
        a, b, c = (flatV[i] for i in t)
        cy_ = (b[1] - a[1]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[1] - a[1])
        up = cy_ > 0
        F.append(tuple(t) if up != down else tuple(t[::-1]))
    add(m, [(a, y, b) for a, b in flatV], F)


def prism(r, y0, y1, m, top=None, bottom=False):
    walls(r, y0, y1, m)
    if top:
        cap(r, y1, top)
    if bottom:
        cap(r, y0, m, down=True)


def ledge(r, y, h, out, m):
    """a lip all round a ccw ring: offset outward by out, h tall, with top and bottom"""
    o = offset(r, out)
    walls(o, y, y + h, m)
    for i in range(len(r)):
        j = (i + 1) % len(r)
        add(m, [(r[i][0], y + h, r[i][1]), (r[j][0], y + h, r[j][1]), (o[j][0], y + h, o[j][1]), (o[i][0], y + h, o[i][1])], [(0, 1, 2, 3)])
        add(m, [(r[i][0], y, r[i][1]), (r[j][0], y, r[j][1]), (o[j][0], y, o[j][1]), (o[i][0], y, o[i][1])], [(3, 2, 1, 0)])


def along(r, step, margin=1.0, min_len=0.0):
    """points along each edge of a ccw ring: (x, z, yaw facing out, edge index)"""
    out = []
    for i in range(len(r)):
        a, b = r[i], r[(i + 1) % len(r)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = hypot(dx, dz)
        if L < max(min_len, 2 * margin):
            continue
        n = max(1, int((L - 2 * margin) / step))
        yaw = atan2(dz / L, -dx / L)  # local +z faces out (normal (dz,-dx))
        for k in range(n):
            t = (margin + (k + .5) * (L - 2 * margin) / n) / L
            out.append((a[0] + dx * t, a[1] + dz * t, yaw, i, L))
    return out


def tw(o, lx, lz):
    """the game's toWorld(o,lx,lz)"""
    c, s = cos(o['rot']), sin(o['rot'])
    return (o['x'] + lx * c + lz * s, o['z'] - lx * s + lz * c)


SP = D['sp']
C = D.get('c', [0, 0])



# =====================================================================================================================
# BUILDING PARTS
# =====================================================================================================================
def parapet(r, y, hh, m, t=.35):
    o = offset(r, .12)
    i = offset(r, .12 - t)
    walls(o, y, y + hh, m)
    walls(i[::-1], y, y + hh, m)
    for k in range(len(r)):
        j = (k + 1) % len(r)
        add(m, [(o[k][0], y + hh, o[k][1]), (o[j][0], y + hh, o[j][1]), (i[j][0], y + hh, i[j][1]), (i[k][0], y + hh, i[k][1])], [(3, 2, 1, 0)])


def arch_pts(w, hh, n=5):
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, hh)]
    for k in range(1, n):
        a = k / n * pi
        pts.append((w / 2 * cos(a), hh + w / 2 * sin(a) * 1.1))
    pts.append((-w / 2, hh))
    return pts


def win_rect(x, y, z, yaw, w, hh, lit=False, sill=True, shutter=None):
    """a window on a wall: a white frame, the glass a little proud of it, a sill underneath (local +z = out of the wall)"""
    V, F = extrude2d([(-w / 2 - .15, -hh / 2 - .15), (w / 2 + .15, -hh / 2 - .15), (w / 2 + .15, hh / 2 + .15), (-w / 2 - .15, hh / 2 + .15)], .16, back=False)
    add(P['trim'], xf(V, (x, y, z), yaw), F)
    add(P['winLit'] if lit else P['win'], xf([(-w / 2, -hh / 2, .09), (w / 2, -hh / 2, .09), (w / 2, hh / 2, .09), (-w / 2, hh / 2, .09)], (x, y, z), yaw), [(0, 1, 2, 3)])
    if sill:
        V, F = extrude2d([(-w / 2 - .25, -hh / 2 - .3), (w / 2 + .25, -hh / 2 - .3), (w / 2 + .25, -hh / 2 - .15), (-w / 2 - .25, -hh / 2 - .15)], .5, back=False)
        add(P['trim'], xf(V, (x, y, z), yaw), F[:1] + F[3:4])
    if shutter:
        for sx in (-1, 1):
            V, F = extrude2d([(-.22, -hh / 2), (.22, -hh / 2), (.22, hh / 2), (-.22, hh / 2)], .1, back=False)
            add(shutter, xf(V, (x + cos(yaw) * sx * (w / 2 + .42), y, z - sin(yaw) * sx * (w / 2 + .42)), yaw), F)


def win_arch(x, y, z, yaw, w, hh, lit=False, frame=None):
    frame = frame or P['trim']
    V, F = extrude2d(arch_pts(w + .36, hh, 3), .14, back=False)
    add(frame, xf(V, (x, y - .18, z), yaw), F)
    pts = arch_pts(w, hh - .05, 3)
    add(P['winLit'] if lit else P['win'], xf([(a, b, .08) for a, b in pts], (x, y, z), yaw), [tuple(range(len(pts)))])
    V, F = extrude2d([(-w / 2 - .3, -.32), (w / 2 + .3, -.32), (w / 2 + .3, -.16), (-w / 2 - .3, -.16)], .5, back=False)
    add(frame, xf(V, (x, y, z), yaw), F[:1] + F[3:4])


def awning(x, z, yaw, w, y, m, depth=1.3):
    """a curved shop awning (quarter round in section) with a scalloped valance"""
    n = 5
    prof = [(sin(k / n * pi / 2) * depth, y + cos(k / n * pi / 2) * .9 - .9) for k in range(n + 1)]  # (out, height)
    V, F = [], []
    for side in (-1, 1):
        for o, hy in prof:
            V.append((side * w / 2, hy, o))
    for k in range(n):
        F.append((k, k + 1, n + 1 + k + 1, n + 1 + k))
    add(m, xf(V, (x, 0, z), yaw), F)
    # valance: little scallops along the front edge
    nsc = max(2, int(w / .6))
    V2, F2 = [], []
    for k in range(nsc):
        x0, x1 = -w / 2 + k * w / nsc, -w / 2 + (k + 1) * w / nsc
        o = len(V2)
        V2 += [(x0, 0, depth), (x1, 0, depth), ((x0 + x1) / 2, -.24, depth)]
        F2.append((o, o + 2, o + 1))
    add(m, xf(V2, (x, y - .9, z), yaw), F2)


def roof_kit(r, y, rnd, big=False):
    """AC units and a water tank on a flat roof"""
    xs = [p[0] for p in r]
    zs = [p[1] for p in r]
    cx, cz = sum(xs) / len(xs), sum(zs) / len(zs)
    n = rnd.randint(1, 3) if not big else rnd.randint(3, 6)
    for k in range(n):
        x, z = cx + rnd.uniform(-1, 1) * (max(xs) - min(xs)) * .25, cz + rnd.uniform(-1, 1) * (max(zs) - min(zs)) * .25
        if not inpoly(x, z, r):
            continue
        if rnd.random() < .5:
            rbox(P['roofD'], x, y, z, 2.2, 1.2, 1.6, rnd.uniform(0, pi), .12, 1, base=True, drop=('-y',))
            put_lathe(P['dark'], [(0, 0), (.45, 0), (.45, .08), (0, .08)], (x, y + 1.2, z), 10)
        else:
            put_lathe(P['white'], [(.95, 0), (.95, 1.6), (.8, 1.8), (.3, 1.95), (0, 1.97)], (x, y, z), 8)
            for a in range(4):
                put_tube(P['steel'], [(x + cos(a * pi / 2) * .8, y, z + sin(a * pi / 2) * .8), (x + cos(a * pi / 2) * .8, y + .4, z + sin(a * pi / 2) * .8)], .06, 4)


def crenels(r, y, m, step=2.3):
    """stepped Arabic merlons along a parapet"""
    for x, z, yaw, i, L in along(r, step, .5):
        pts = [(-.45, 0), (.45, 0), (.45, .45), (.22, .45), (.22, .85), (-.22, .85), (-.22, .45), (-.45, .45)]
        V, F = extrude2d(pts, .32, back=True)
        F = F[:2] + [f for f in F[2:] if not (V[f[0]][1] == 0 and V[f[1]][1] == 0)]
        add(m, xf(V, (x, y, z), yaw), F)


def wind_tower(x, z, y, m, yaw=0.0, hh=6.5):
    """a barjeel: a square tower with tall slots on each face and a crowned top"""
    rbox(m, x, y, z, 3, hh, 3, yaw, .1, 1, base=True, drop=('-y',))
    for f in range(4):
        a = yaw + f * pi / 2
        for k in (-.8, 0, .8):
            ox, oz = cos(a) * k + sin(a) * 1.52, -sin(a) * k + cos(a) * 1.52
            V, F = extrude2d(arch_pts(.38, 2.6, 3), .06, back=False)
            add(P['woodD'], xf(V, (x + ox, y + hh - 3.6, z + oz), a), F)
    rbox(P['trim'], x, y + hh, z, 3.5, .35, 3.5, yaw, .08, 1, base=True)
    crenels([(x - 1.6, z - 1.6), (x + 1.6, z - 1.6), (x + 1.6, z + 1.6), (x - 1.6, z + 1.6)], y + hh + .35, m, 1.1)


def dome(x, z, y, rr, m, finial=True):
    prof = [(rr * cos(a), y + rr * .95 * sin(a)) for a in [i / 8 * pi / 2 for i in range(9)]]
    prof = [(rr * 1.02, y - .4)] + prof
    put_lathe(m, prof, (x, 0, z), 14)
    put_lathe(P['trim'], [(rr * 1.12, y - .45), (rr * 1.12, y - .1), (rr * 1.02, y)], (x, 0, z), 14)
    if finial:
        put_lathe(P['gold'], [(0, 0), (.16, 0), (.2, .25), (.08, .5), (.14, .7), (0, 1.1)], (x, y + rr * .95, z), 8)



def tower(b, rnd, lod=False):
    r, h = b['r'], b['h']
    gm, gl = GLASS[rnd.randrange(3)]
    band = rnd.choice(['white', 'trim', 'steel'])
    stone = rnd.choice(['sand', 'peach', 'cream', 'rose']) if rnd.random() < .35 else None
    base = 6.0
    walls(r, 0, base, None, lambda i, L: P['shopLit'] if rnd.random() < .6 else P['shop'])
    ledge(r, base, .7, .6, P[band])
    top = h - 9 if h > 40 else h - 3
    y = base + .7
    while y < top - .5:
        y1 = min(y + (14.4 if lod else 7.2), top)
        if stone:   # stone-clad tower: a ribbon of glass in each band between warm stone spandrels
            walls(r, y, y + 1.4, P[stone])
            walls(offset(r, -.05), y + 1.4, max(y + 1.5, y1 - 1.2), None, lambda i, L: P[gl] if rnd.random() < .28 else P[gm])
            walls(r, max(y + 1.5, y1 - 1.2), y1, P[stone])
        else:
            walls(r, y, y1, None, lambda i, L: P[gl] if rnd.random() < .28 else P[gm])
        if y1 < top - .1:
            ledge(r, y1 - .45, .45, .32, P[band])
        y = y1
    # corner fins: white strips at the sharp corners, base to crown
    for k in range(len(r)):
        p0, p1, p2 = r[k - 1], r[k], r[(k + 1) % len(r)]
        a1 = atan2(p1[1] - p0[1], p1[0] - p0[0])
        a2 = atan2(p2[1] - p1[1], p2[0] - p1[0])
        turn = abs((a2 - a1 + pi) % (2 * pi) - pi)
        if turn > .6 and not lod:
            rbox(P[band], p1[0], base + .7, p1[1], .9, top - base - .7, .9, -(a1 + a2) / 2, 0, base=True, drop=('-y', '+y'))
    # crown
    ledge(r, top, .8, .5, P[band])
    style = rnd.randrange(3)
    inner = offset(r, -2.0) if b['a'] > 300 else r
    if style == 0 and inner is not r:   # stepped glass crown with a mast
        walls(inner, top + .8, h, None, lambda i, L: P[gm])
        cap(r, top + .8, P['roof'])
        ledge(inner, h, .9, .5, P[band])
        cap(inner, h + .9, P['roof'])
        put_tube(P['steel'], [(b['c'][0], h, b['c'][1]), (b['c'][0], h + 14, b['c'][1])], [.5, .12], 6)
        ball(P['beacon'], b['c'][0], h + 14.3, b['c'][1], .45)
    elif style == 1:                    # glass top with a white frame
        walls(r, top + .8, h, None, lambda i, L: P[gm])
        ledge(r, h - .3, 1.2, .9, P[band])
        cap(r, h + .9, P['roof'])
        roof_kit(r, h + .9, rnd)
        ball(P['beacon'], b['c'][0], h + 2.2, b['c'][1], .4)
    else:                               # open crown: posts round the top
        walls(r, top + .8, h - 4, None, lambda i, L: P[gm])
        cap(r, h - 4, P['roof'])
        for x, z, yaw, i, L in along(r, 3.2, .3):
            rbox(P[band], x, h - 4, z, .5, 4, .5, yaw, .1, 1, base=True, drop=('-y',))
        ledge(r, h, .9, .4, P[band])
        o = offset(r, .4)
        cap(o, h + .9, P[band])
        ball(P['beacon'], b['c'][0], h + 1.4, b['c'][1], .4)


def midrise(b, rnd, wallm, windows=True):
    r, h = b['r'], b['h']
    shopH = 4.6 if h > 9 else 0
    if shopH:
        walls(r, 0, shopH, None, lambda i, L: P['shopLit'] if rnd.random() < .65 else P['shop'])
        ledge(r, shopH, .45, .35, P['trim'])
        for x, z, yaw, i, L in along(r, 7.0, 1.2, 6):
            if rnd.random() < .55 and hypot(x - SP[0], z - SP[1]) < 300:
                awning(x, z, yaw, 4.2, shopH - .25, P[rnd.choice(['awnR', 'awnB', 'awnY', 'awnG'])])
    walls(r, shopH + .45 if shopH else 0, h, P[wallm])
    fl = 3.4
    y = shopH + .45 + .6
    edges = along(r, 4.2, 1.0, 3.5)
    while y + 2 < h - 1.0:
        if windows:
            for x, z, yaw, i, L in edges:
                win_rect(x + sin(yaw) * .01, y + .95, z + cos(yaw) * .01, yaw, 1.4, 1.6, lit=rnd.random() < .3)
                STATS['windows'] += 1
        else:
            if int((y - shopH) / fl) % 2 == 0:
                walls(offset(r, .03), y + .15, min(y + 1.8 + fl, h - 1.0), None, lambda i, L: P['winLit'] if rnd.random() < .3 else P['win'])
                ledge(r, y, .16, .22, P['trim'])
        y += fl
    if windows:
        parapet(r, h, .9, P['trim'])
    else:
        ledge(r, h, .7, .2, P['trim'])
    cap(r, h, P['roof'])
    roof_kit(r, h, rnd, b['a'] > 2500)


def arabic(b, rnd, wallm='sand', windows=True):
    r, h = b['r'], b['h']
    walls(r, 0, h, P[wallm])
    ledge(r, 0, .5, .15, P['sandD'])           # plinth
    edges = along(r, 4.8, 1.2, 4.0)
    y = 1.4
    fl = 4.0
    first = True
    while y + 2.2 < h - 1.0:
        for x, z, yaw, i, L in edges:
            if first and rnd.random() < .35:     # ground floor: arched wooden doors with a lantern
                V, F = extrude2d(arch_pts(1.6, 2.2), .2, back=False)
                add(P['woodD'], xf(V, (x + sin(yaw) * .02, 0, z + cos(yaw) * .02), yaw), F)
                V, F = extrude2d(arch_pts(2.1, 2.2), .12, back=False)
                add(P['trim'], xf(V, (x, -.1, z), yaw), F)
                if windows:
                    put_lathe(P['lantern'], [(0, 0), (.14, .05), (.18, .25), (.12, .45), (0, .55)], (x + sin(yaw) * .5 + cos(yaw) * 1.4, 2.6, z + cos(yaw) * .5 - sin(yaw) * 1.4), 6)
            elif windows:
                win_arch(x + sin(yaw) * .01, y, z + cos(yaw) * .01, yaw, 1.1, 1.3, lit=rnd.random() < .35)
                STATS['windows'] += 1
            else:  # far away: just the arched glass, no frame
                pts = arch_pts(1.2, 1.3, 3)
                add(P['winLit'] if rnd.random() < .35 else P['win'], xf([(a, b, .03) for a, b in pts], (x, y, z), yaw), [tuple(range(len(pts)))])
        if windows:
            ledge(r, y + 3.0, .14, .12, P['sandD'])
        y += fl
        first = False
    cap(r, h, P['roof'])
    if windows:
        crenels(r, h, P[wallm])
    else:
        parapet(r, h, .8, P[wallm])
    if b['a'] > 350:
        xs = [p[0] for p in r]
        zs = [p[1] for p in r]
        for t in range(1 if b['a'] < 3000 else 3):
            x = rnd.uniform(min(xs), max(xs))
            z = rnd.uniform(min(zs), max(zs))
            ok = all(inpoly(x + dx, z + dz, r) for dx in (-2.2, 2.2) for dz in (-2.2, 2.2))
            if ok:
                wind_tower(x, z, h, P[wallm])


def text_mesh(m, s, size, pos, yaw, depth=.12, align='CENTER'):
    cu = bpy.data.curves.new('dtfn_txt', 'FONT')
    cu.body = s
    cu.size = size
    cu.extrude = depth / 2
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.resolution_u = 2
    ob = bpy.data.objects.new('dtfn_txt', cu)
    col.objects.link(ob)
    dg = sc.view_layers[0].depsgraph
    dg.update()
    me = ob.evaluated_get(dg).to_mesh()
    V = [(v.co.x, v.co.y, v.co.z) for v in me.vertices]
    F = [tuple(p.vertices) for p in me.polygons]
    ob.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    add(m, xf(V, pos, yaw), F)


def lamp(x, z, yaw=0.0, double=False):
    put_lathe(P['navy'], [(.24, 0), (.24, .15), (.16, .3), (.12, .9), (.08, 1.0)], (x, 0, z), 6)
    put_tube(P['navy'], [(x, .9, z), (x, 4.0, z)], [.08, .06], 5, False)
    for s in ((1, -1) if double else (1,)):
        ax, az = sin(yaw) * s, cos(yaw) * s
        put_tube(P['navy'], [(x, 3.7, z), (x + ax * .35, 4.15, z + az * .35), (x + ax * .75, 4.2, z + az * .75)], .045, 4, False)
        hx, hz = x + ax * .8, z + az * .8
        put_lathe(P['navy'], [(0, 4.2), (.3, 4.05), (.33, 3.98), (0, 3.98)], (hx, 0, hz), 8)
        put_lathe(P['lampGlow'], [(0, 3.98), (.2, 3.98), (.16, 3.75), (0, 3.7)], (hx, 0, hz), 6)


def bush(x, z, s, rnd, flowering=None):
    m = rnd.choice([P['leaf'], P['leafD'], P['leaf']])
    for k in range(2):
        a = k * 3.1 + rnd.random()
        blob(m, x + cos(a) * .35 * s, .35 * s + k * .08 * s, z + sin(a) * .35 * s, .55 * s, (1, .8, 1), 2)
    if flowering if flowering is not None else rnd.random() < .45:  # flowering
        fm = rnd.choice([P['flowerP'], P['flowerY'], P['flowerW'], P['flowerR']])
        for k in range(5):
            a = rnd.random() * 2 * pi
            ball(fm, x + cos(a) * .5 * s, .75 * s + rnd.random() * .2 * s, z + sin(a) * .5 * s, .09 * s, seg=6, rings=3)


def flower(x, z, m, rnd):
    put_tube(P['leafD'], [(x, 0, z), (x, .32, z)], .015, 3, False)
    pts = []
    for k in range(10):
        a = k / 10 * 2 * pi
        rr = .14 if k % 2 == 0 else .07
        pts.append((cos(a) * rr, sin(a) * rr))
    add(m, xf([(a, b, 0) for a, b in pts], (x, .34, z), pitch=-pi / 2, yaw=rnd.random()), [tuple(range(10))])




# =====================================================================================================================
# GROUND: paving with quay walls (the marina water is the game's), roads with dashes and kerbs, lawns, pools, the beach
# =====================================================================================================================
HF = D['half']
flat(D['land'], 0.0, P['pave'], walls=1.6, wm=P['quay'])
flat(D['roads'], .02, P['asphalt'])
flat(D['grass'], .05, P['grass'], walls=.05, wm=P['curb'])
flat(D['pools'], .06, P['pool'])
for p in D['pools']:
    ledge(ccw(p[0]), 0, .14, .35, P['white'])
sandB = mat('sandB', (250, 222, 160), .9)
flat(D.get('sand', []), .015, sandB)
for rl in D['roadLines']:
    if rl['w'] < 8:
        continue
    pts = rl['p']
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = hypot(dx, dz)
        if L < 1:
            continue
        ux, uz = dx / L, dz / L
        lanes = [0.0] if rl['w'] < 14 else [-rl['w'] / 6, rl['w'] / 6]
        for off in lanes:
            s = 2.0
            while s < L - 2:
                x, z = a[0] + ux * s - uz * off, a[1] + uz * s + ux * off
                add(P['dash'], [(x - uz * .1, .035, z + ux * .1), (x + uz * .1, .035, z - ux * .1),
                                (x + uz * .1 + ux * 3, .035, z - ux * .1 + uz * 3), (x - uz * .1 + ux * 3, .035, z + ux * .1 + uz * 3)], [(0, 1, 2, 3)])
                s += 9
for p in D['roads']:
    for ring in p:
        r = ring
        for i in range(len(r)):
            a, b = r[i], r[(i + 1) % len(r)]
            dx, dz = b[0] - a[0], b[1] - a[1]
            L = hypot(dx, dz)
            if L < .5:
                continue
            mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if abs(mx) > HF - 1 or abs(mz) > HF - 1 or hypot(mx - SP[0], mz - SP[1]) > 260:
                continue
            ux, uz = dx / L, dz / L
            V = [(a[0] - uz * .15, 0, a[1] + ux * .15), (b[0] - uz * .15, 0, b[1] + ux * .15), (b[0] - uz * .15, .1, b[1] + ux * .15), (a[0] - uz * .15, .1, a[1] + ux * .15),
                 (a[0] + uz * .15, 0, a[1] - ux * .15), (b[0] + uz * .15, 0, b[1] - ux * .15), (b[0] + uz * .15, .1, b[1] - ux * .15), (a[0] + uz * .15, .1, a[1] - ux * .15)]
            add(P['curb'], V, [(3, 2, 6, 7), (0, 1, 2, 3), (7, 6, 5, 4)] if hypot(mx - SP[0], mz - SP[1]) < 120 else [(3, 2, 6, 7)])

# the marina's edge: points every 2.4 m along the land's edge where water is on one side (n points at the water)
SHORE = []
for poly in D['land']:
    for ring in poly:
        cur = []
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            dx, dz = b[0] - a[0], b[1] - a[1]
            L = hypot(dx, dz)
            if L < .5:
                continue
            ux, uz = dx / L, dz / L
            s = 1.2
            while s < L:
                x, z = a[0] + ux * s, a[1] + uz * s
                nx, nz = uz, -ux
                if LAND.has(x + nx * 1.5, z + nz * 1.5):
                    nx, nz = -nx, -nz
                ok = (abs(x) < HF - 4 and abs(z) < HF - 4 and not LAND.has(x + nx * 1.5, z + nz * 1.5) and LAND.has(x - nx * 1.5, z - nz * 1.5)
                      and not ROADS.has(x - nx * 1.5, z - nz * 1.5) and not BLDS.has(x - nx * 1.5, z - nz * 1.5))
                if ok:
                    cur.append((x, z, nx, nz, ux, uz))
                elif len(cur) > 1:
                    SHORE.append(cur)
                    cur = []
                else:
                    cur = []
                s += 2.4
        if len(cur) > 1:
            SHORE.append(cur)
INST = {'lamp': [], 'bush': [], 'bushf': [], 'rail': [], 'bench': [], 'yacht': [], 'boat': [], 'refl': []}
for run in SHORE:
    for i in range(len(run) - 1):
        p, q = run[i], run[i + 1]
        if hypot(p[0] - q[0], p[1] - q[1]) > 3.6:
            continue
        for (d0, d1, m, y) in ((0.0, 1.1, P['paveC'], .012), (2.6, 4.6, P['paveB'], .01)):
            V = [(p[0] - p[2] * d0, y, p[1] - p[3] * d0), (q[0] - q[2] * d0, y, q[1] - q[3] * d0),
                 (q[0] - q[2] * d1, y, q[1] - q[3] * d1), (p[0] - p[2] * d1, y, p[1] - p[3] * d1)]
            ax, az = V[1][0] - V[0][0], V[1][2] - V[0][2]
            bx, bz = V[2][0] - V[0][0], V[2][2] - V[0][2]
            add(m, V, [(0, 1, 2, 3) if (az * bx - ax * bz) > 0 else (3, 2, 1, 0)])
    for i, p in enumerate(run):
        x, z, nx, nz, ux, uz = p
        INST['rail'].append((round(x - nx * .4, 2), round(z - nz * .4, 2), round(atan2(-uz, ux), 3), 1))
        if i % 3 == 0:
            INST['refl'].append((round(x, 2), round(z, 2), round(nx, 3), round(nz, 3)))
        if i % 8 == 3 and ok_spot(x - nx * 1.7, z - nz * 1.7, .6):
            INST['lamp'].append((round(x - nx * 1.7, 2), round(z - nz * 1.7, 2), round(atan2(nx, nz), 3), 1))
        if i % 8 == 7 and ok_spot(x - nx * 3.4, z - nz * 3.4, .9):
            INST['bench'].append((round(x - nx * 3.4, 2), round(z - nz * 3.4, 2), round(atan2(-uz, ux), 3), 1))
# yachts moored along the quays near the arrival point, side-on to the quay, where there is water all round them
yr = random.Random(4)
for run in SHORE:
    for i in range(0, len(run), 9):
        x, z, nx, nz, ux, uz = run[i]
        if hypot(x - SP[0], z - SP[1]) > 330:
            continue
        cx, cz = x + nx * 6.5, z + nz * 6.5
        if any(LAND.has(cx + ux * u + nx * v, cz + uz * u + nz * v) for u in (-9, 0, 9) for v in (-3, 0, 3, 6)):
            continue
        if any(hypot(cx - q[0], cz - q[1]) < 16 for q in INST['yacht'] + INST['boat']):
            continue
        k = 'yacht' if yr.random() < .6 else 'boat'
        INST[k].append((round(cx, 2), round(cz, 2), round(atan2(ux, uz) + (pi if yr.random() < .5 else 0), 3), round(yr.uniform(.9, 1.15), 2)))
stage('ground')

# =====================================================================================================================
# BUILDINGS: the Marina and JBR towers (glass, white slab bands, crowns), JBR's podiums along The Walk with shops and
# awnings, Dubai Marina Mall with its sign facing the water
# =====================================================================================================================
WALLS = ['cream', 'peach', 'sand', 'rose', 'mintW', 'white']
STATS = {'windows': 0}
LB = []
for b in D['L']:
    r0 = b['r']
    cx, cz = sum(p[0] for p in r0) / len(r0), sum(p[1] for p in r0) / len(r0)
    far = hypot(cx - SP[0], cz - SP[1]) > 280
    LB.append(dict(r=ccw(simplify(r0, 1.6 if far else .6)), h=b['h'], c=(cx, cz), a=abs(area(r0)), raw=r0, far=far))
MMALL = next((b for b in LB if inpoly(34, 396, b['raw']) and b['h'] < 40), None)
for b in LB:
    if b is MMALL:
        continue
    rnd = random.Random(int(b['c'][0] * 7 + b['c'][1] * 13))
    near = hypot(b['c'][0] - SP[0], b['c'][1] - SP[1]) < 200
    if b['h'] >= 60:
        tower(b, rnd, lod=b['far'])
    else:
        midrise(b, rnd, rnd.choice(WALLS), windows=near and b['a'] < 9000 and b['h'] < 40)
if MMALL:
    mr = MMALL['r']
    mrnd = random.Random(25)
    walls(mr, 0, 6, None, lambda i, L: P['shopLit'] if mrnd.random() < .7 else P['shop'])
    ledge(mr, 6, .8, .5, P['trim'])
    walls(mr, 6.8, 12, P['cream'])
    walls(mr, 12, 19, None, lambda i, L: P['glassBLit'] if mrnd.random() < .3 else P['glassB'])
    ledge(mr, 11.8, .3, .2, P['trim'])
    walls(mr, 19, MMALL['h'], P['cream'])
    ledge(mr, 19, .3, .2, P['trim'])
    ledge(mr, MMALL['h'] - .8, .5, .15, P['mallLed'])
    ledge(mr, MMALL['h'] - .4, .8, .7, P['sandD'])
    cap(mr, MMALL['h'], P['roof'])
    for x, z, yaw, i, L in along(mr, 12, 2.0, 7):
        rbox(P['sandD'], x, 0, z, 1.6, MMALL['h'] - .6, 1.2, yaw, .2, 1, base=True, drop=('-y',))
    # the sign on the wall nearest the arrival point
    best = None
    for x, z, yaw, i, L in along(mr, 30, 4, 30):
        d = hypot(x - SP[0], z - SP[1])
        if not best or d < best[0]:
            best = (d, x, z, yaw)
    if best:
        _, x, z, yaw = best
        rbox(P['sandD'], x + sin(yaw) * .7, 20, z + cos(yaw) * .7, 22, 3.2, 1.4, yaw, .3, 2, base=True)
        text_mesh(P['sign'], 'DUBAI MARINA MALL', 1.3, (x + sin(yaw) * 1.45, 21.6, z + cos(yaw) * 1.45), yaw, .2)
        x2, z2 = x + sin(yaw) * .3, z + cos(yaw) * .3
        pts = arch_pts(14, 9, 8)
        add(P['glassBLit'], xf([(a, b, 0) for a, b in pts], (x2, 0, z2), yaw), [tuple(range(len(pts)))])
    roof_kit(mr, MMALL['h'], mrnd, True)
stage('buildings')

# =====================================================================================================================
# THE BEACH (JBR): parasols and sun loungers in rows on the sand
# =====================================================================================================================
br = random.Random(8)
umbs = 0
for p in D.get('sand', []):
    r = ccw(p[0])
    b = bbox(r)
    for t in range(900):
        if umbs > 70:
            break
        x, z = br.uniform(b[0], b[2]), br.uniform(b[1], b[3])
        if not inpoly(x, z, r) or abs(x) > HF - 3 or abs(z) > HF - 3:
            continue
        if not all(inpoly(x + dx, z + dz, r) for dx in (-4, 4) for dz in (-4, 4)):
            continue
        umbs += 1
        cm = [P['awnR'], P['awnB'], P['awnY'], P['awnG']][umbs % 4]
        put_tube(P['white'], [(x, 0, z), (x, 2.5, z)], .05, 5)
        put_lathe(cm, [(0, 2.75), (1.4, 2.25), (1.32, 2.15), (0, 2.5)], (x, 0, z), 10)
        ball(P['white'], x, 2.78, z, .08, seg=6, rings=3)
        for sv in (-1, 1):
            a_ = br.uniform(0, .4)
            lx, lz = x + sv * 1.1, z + .8
            rbox(P['white'], lx, .25, lz, .7, .1, 1.7, a_, .04, 1, base=True)
            rbox(P['awnB'] if sv > 0 else P['awnY'], lx, .36, lz + .2, .62, .06, 1.2, a_, .03, 1, base=True)
            for e in (-.7, .7):
                for f in (-.25, .25):
                    put_tube(P['white'], [(lx + f, 0, lz + e), (lx + f, .26, lz + e)], .03, 4, False)
stage('beach')

grnd = random.Random(5)
for p in D['grass']:
    r = ccw(p[0])
    for x, z, yaw, i, L in along(r, 6, 1.5, 3):
        ix, iz = x - sin(yaw) * 1.4, z - cos(yaw) * 1.4
        if not inpoly(ix, iz, r):
            continue
        if grnd.random() < .45:
            INST['bushf' if grnd.random() < .4 else 'bush'].append((round(ix, 2), round(iz, 2), round(grnd.random() * 6.28, 2), round(grnd.uniform(.8, 1.3), 2)))
        elif grnd.random() < .4:
            fm = grnd.choice([P['flowerP'], P['flowerY'], P['flowerW'], P['flowerR']])
            for k in range(4):
                flower(ix + grnd.uniform(-1, 1), iz + grnd.uniform(-1, 1), fm, grnd)
NB = len(INST['bush']) + len(INST['bushf'])
LAMPS = INST['lamp']
stage('green')

MAIN = ACC
PROTOS = {}


def proto(name):
    global ACC
    ACC = {}
    PROTOS[name] = ACC


# a date palm: a ringed, slightly leaning trunk, a crown of drooping feathery fronds with serrated leaflets (gaps
# between them, so it reads as a star of fronds from above, not an umbrella), a few young fronds and date clusters
proto('lamp')
lamp(0, 0, 0)
proto('bush')
bush(0, 0, 1, random.Random(1), False)
proto('bushf')
bush(0, 0, 1, random.Random(2), True)
# (the palms themselves are the shared cartoon palms of tools/3d/v20/people_v20.js; this one is kept for the previews)
proto('palm')
prnd = random.Random(3)
path = [(0.0, 0.0, 0.0)]
for k in range(1, 13):
    t = k / 12
    path.append((.55 * t * t, 7.6 * t, .1 * t))
rad = [(.36 if k % 2 == 0 else .29) * (1 - .25 * k / 12) for k in range(13)]
rad[0] = .5
put_tube(P['trunk'], path, rad, 6, False)
TOP = path[-1]
put_lathe(P['trunkD'], [(.24, -.3), (.42, 0), (.34, .3), (0, .45)], TOP, 7)
NF = 9
for f in range(NF):
    a = f / NF * 2 * pi + prnd.uniform(-.15, .15)
    lift = prnd.uniform(.25, .6)
    L = prnd.uniform(3.6, 4.3)
    V, F = leaf(L, 1.3, curl=.42, fold=.34, n=10, mw=1, notch=.6)
    add(P['leaf'] if f % 2 else P['leafD'], xf(V, (TOP[0], TOP[1] + .25, TOP[2]), yaw=a, pitch=-lift), F)
for f in range(3):  # young fronds standing up in the middle
    a = f / 3 * 2 * pi + .4
    V, F = leaf(2.2, .8, curl=.15, fold=.35, n=6, mw=1, notch=.5)
    add(P['leafY'], xf(V, (TOP[0], TOP[1] + .35, TOP[2]), yaw=a, pitch=-1.15), F)
for f in range(3):  # date clusters
    a = f * 2.1 + .7
    ball(P['date'], TOP[0] + cos(a) * .45, TOP[1] - .45, TOP[2] + sin(a) * .45, .26, (1, 1.3, 1), 5, 3)

# the lakeside railing, 2.4 m along local x: rounded posts, a glass panel and a wooden handrail
proto('rail')
rbox(P['white'], -1.2, 0, 0, .14, 1.08, .14, 0, .05, 2, base=True)
put_lathe(P['gold'], [(0, 0), (.1, 0), (.1, .05), (0, .07)], (-1.2, 1.08, 0), 8)
rbox(P['railGlass'], 0, .14, 0, 2.26, .84, .04, 0, 0, base=True)
put_tube(P['wood'], [(-1.24, 1.02, 0), (1.24, 1.02, 0)], .06, 7, True)
rbox(P['steel'], 0, .1, 0, 2.3, .05, .07, 0, 0, base=True)

proto('bench')
for q in range(4):
    zz = -.24 + q * .16
    rbox(P['wood'] if q % 2 else P['woodD'], 0, .42 + .015 * (1 - abs(q - 1.5) / 1.5), zz, 1.96, .06, .13, 0, .025, 1, base=True)
for q in range(3):
    rbox(P['wood'], 0, .62 + q * .14, .33 + q * .02, 1.96, .1, .05, 0, .02, 1, base=True)
for sx in (-.8, .8):
    put_tube(P['navy'], [(sx, 0, -.25), (sx, .42, -.22), (sx, .42, .25), (sx, 0, .28)], .045, 5, False)
    put_tube(P['navy'], [(sx, .42, .25), (sx, .95, .37)], .04, 5, False)
ACC = MAIN


def hull(Lh, B, deck, keel, sheer, m_hull, m_stripe, m_deck, WL=-.75, n=12):
    """a lofted boat hull along local z (bow at +z): V-bottomed sections, flared topsides, a rising bow"""
    secs = []
    for k in range(n + 1):
        u = k / n                                   # 0 stern .. 1 bow
        z = -Lh / 2 + u * Lh
        w = B / 2 * (1 - max(0, (u - .55) / .45) ** 1.8) if u < 1 else 0.02
        w = max(.02, w * (0.92 if u < .05 else 1))
        top = WL + deck + sheer * max(0, u - .6) ** 2 / .16
        bot = WL - keel * (1 - .5 * max(0, u - .7) / .3)
        secs.append([(-w, top, z), (-w * .96, WL + .25, z), (-w * .55, WL - keel * .55, z), (0, bot, z),
                     (w * .55, WL - keel * .55, z), (w * .96, WL + .25, z), (w, top, z)])
    m_ = 7
    V = [p for s in secs for p in s]
    F = []
    for k in range(n):
        for j in range(m_ - 1):
            a = k * m_ + j
            F.append((a, a + 1, a + m_ + 1, a + m_))
    F.append(tuple(range(m_))[::-1])               # transom
    add(m_hull, V, F)
    # the boot stripe just above the waterline, and the deck
    SV, SF = [], []
    for k, s in enumerate(secs):
        for side in (0, 6):
            p = s[side]
            q = s[1 if side == 0 else 5]
            SV += [(q[0] * 1.01, WL + .12, q[2]), (q[0] * 1.01, WL + .38, q[2])]
    for k in range(n):
        for side in (0, 1):
            a = (k * 2 + side) * 2
            b = ((k + 1) * 2 + side) * 2
            SF.append((a, a + 1, b + 1, b))
    add(m_stripe, SV, SF)
    DV = [(s[0][0] * .97, s[0][1] - .02, s[0][2]) for s in secs] + [(s[6][0] * .97, s[6][1] - .02, s[6][2]) for s in secs]
    DF = [(k, k + 1, n + 1 + k + 1, n + 1 + k) for k in range(n)]
    add(m_deck, DV, [f[::-1] for f in DF])
    return secs


# a motor yacht: white hull with a navy boot stripe, teak deck, a two-level white cabin with dark window bands, a
# flybridge with a canopy, chrome rails
proto('yacht')
hull(14, 4.4, 1.5, .9, .9, P['white'], P['navy'], P['wood'])
WLY = -.75 + 1.5
rbox(P['white'], 0, WLY, -.8, 3.4, 1.5, 7.5, 0, .45, 2, base=True)
rbox(P['dark'], 0, WLY + .55, -.6, 3.46, .55, 6.6, 0, .2, 1, base=True)
rbox(P['white'], 0, WLY + 1.5, -1.6, 2.9, 1.1, 4.6, 0, .4, 2, base=True)
rbox(P['dark'], 0, WLY + 1.85, -1.2, 2.95, .4, 3.6, 0, .15, 1, base=True)
for sx in (-1.2, 1.2):
    for zz in (-3.6, -.2):
        put_tube(P['steel'], [(sx, WLY + 2.6, zz), (sx, WLY + 3.6, zz)], .04, 4, False)
rbox(P['canvas'], 0, WLY + 3.6, -1.9, 2.8, .1, 3.8, 0, .05, 1, base=True)
for sv in (-1, 1):
    put_tube(P['steel'], [(sv * 1.9, WLY + .65, -6.5), (sv * 1.9, WLY + .65, 2.5), (sv * .9, WLY + .9, 6.2), (0, WLY + 1.0, 6.9)], .035, 4, False)
put_tube(P['steel'], [(0, WLY + 3.7, -2.5), (0, WLY + 5.2, -2.3)], .05, 4, False)
ball(P['red'], 0, WLY + 5.25, -2.3, .1, seg=6, rings=3)

# a little open motorboat: hull with a red stripe, a console with a windscreen, a cushioned seat, an outboard engine
proto('boat')
hull(7, 2.5, .9, .5, .5, P['white'], P['red'], P['canvas'], n=10)
WLB = -.75 + .9
rbox(P['white'], 0, WLB, .5, 1.0, .9, .9, 0, .2, 2, base=True)
rbox(P['railGlass'], 0, WLB + .9, .9, .95, .45, .06, 0, .02, 1, base=True)
rbox(P['awnB'], 0, WLB, -1.6, 1.8, .45, 1.0, 0, .2, 2, base=True)
rbox(P['dark'], 0, -.75 - .3, -3.65, .5, 1.3, .55, 0, .15, 2, base=True)

ACC = MAIN
stage('protos')

# =====================================================================================================================
# MESHES: one object per material (few draw calls for the phone); the prototypes stay apart as proto_<name>_<material>
# =====================================================================================================================
def build(acc, prefix, at=(0, 0, 0)):
    objs = []
    for m, (V, F) in acc.items():
        if not F:
            continue
        me = bpy.data.meshes.new(prefix + m)
        me.from_pydata([G(*v) for v in V], [], F)
        me.validate(clean_customdata=False)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        try:
            me.set_sharp_from_angle(angle=math.radians(38))
        except Exception:
            pass
        me.materials.append(MATS[m])
        o = bpy.data.objects.new(prefix + m, me)
        o.location = G(*at)
        col.objects.link(o)
        objs.append(o)
    return objs


main = build(ACC, '')
_e = bpy.data.objects.new('dtfn_inst', None)
_e['inst'] = json.dumps(INST)
col.objects.link(_e)
protos = {k: build(v, 'proto_%s_' % k) for k, v in PROTOS.items()}
TRIS = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in main)
PTRIS = {k: sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in v) for k, v in protos.items()}

# ---------------- light: warm sun, sky-blue fill, punchy grade; night: moonlight and glowing windows ----------------
ld = bpy.data.lights.new('dtfn_sun', 'SUN')
ld.energy = 4.8 if not NIGHT else .3
ld.color = (1, .93, .82) if not NIGHT else (.6, .7, 1)
ld.angle = math.radians(3)
sun = bpy.data.objects.new('dtfn_sun', ld)
col.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(-35))
w = bpy.data.worlds.get('dtfn_world') or bpy.data.worlds.new('dtfn_world')
sc.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
wo = nt.nodes.new('ShaderNodeOutputWorld')
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
rmp = nt.nodes.new('ShaderNodeValToRGB')
bgn = nt.nodes.new('ShaderNodeBackground')
nt.links.new(tc.outputs['Window'], sep.inputs[0])
nt.links.new(sep.outputs['Y'], rmp.inputs[0])
nt.links.new(rmp.outputs[0], bgn.inputs[0])
nt.links.new(bgn.outputs[0], wo.inputs[0])
els = rmp.color_ramp.elements
stops = [(0.0, (230, 236, 246)), (.35, (170, 214, 255)), (.75, (90, 165, 250)), (1.0, (60, 130, 235))] if not NIGHT else \
        [(0.0, (90, 70, 120)), (.3, (40, 50, 110)), (.7, (18, 26, 70)), (1.0, (8, 12, 40))]
els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
for pos_, c_ in stops[1:-1]:
    e_ = els.new(pos_)
    e_.color = lin(c_)
bgn.inputs[1].default_value = 1.0 if not NIGHT else .6
sc.render.engine = 'BLENDER_EEVEE'
for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_fast_gi', True), ('taa_render_samples', int(globals().get('SAMPLES', 32)))):
    try:
        setattr(sc.eevee, attr, val)
    except Exception:
        pass
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = .35 if not NIGHT else .5
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = int(globals().get('RES', (1280, 720))[0]), int(globals().get('RES', (1280, 720))[1]), 100
sc.render.use_compositing = False
# the lake: a glossy water plane under the land (the game has its own water; this one is for the previews only)
wm = mat('water', (40, 170, 210), .05, coat=.8)
wme = bpy.data.meshes.new('dtfn_prev_water')
wme.from_pydata([G(-700, -.6, -700), G(700, -.6, -700), G(700, -.6, 700), G(-700, -.6, 700)], [], [(0, 1, 2, 3)])
wme.materials.append(MATS[wm])
wob = bpy.data.objects.new('dtfn_prev_water', wme)
col.objects.link(wob)

def quantize_glb(path):
    """KHR_mesh_quantization (three.js reads it natively): positions as int16 with a per-node offset and uniform scale,
    normals as int8, 16-bit indices where they fit. Roughly halves the file for the phone."""
    import struct
    import numpy as np
    b = open(path, 'rb').read()
    jl = struct.unpack('<I', b[12:16])[0]
    J = json.loads(b[20:20 + jl])
    o = 20 + jl
    bl = struct.unpack('<I', b[o:o + 4])[0]
    BIN = b[o + 8:o + 8 + bl]
    acc, bvs = J['accessors'], J['bufferViews']

    def read(ai):
        a = acc[ai]
        v = bvs[a['bufferView']]
        n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a['componentType']]
        st = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        arr = np.frombuffer(BIN, dtype=dt, count=a['count'] * n, offset=st)
        return arr.reshape(a['count'], n) if n > 1 else arr
    out = bytearray()
    nbv, nacc = [], []

    def put(arr, stride=None, target=None):
        while len(out) % 4:
            out.append(0)
        v = {'buffer': 0, 'byteOffset': len(out), 'byteLength': arr.nbytes}
        if stride:
            v['byteStride'] = stride
        if target:
            v['target'] = target
        out.extend(arr.tobytes())
        nbv.append(v)
        return len(nbv) - 1
    mesh_node = {n['mesh']: n for n in J['nodes'] if 'mesh' in n}
    for mi, m in enumerate(J['meshes']):
        node = mesh_node[mi]
        P_ = np.concatenate([read(p['attributes']['POSITION']) for p in m['primitives']])
        lo, hi = P_.min(0), P_.max(0)
        c = (lo + hi) / 2
        h = float(max((hi - lo).max() / 2, 1e-4))
        node['translation'] = [float(x) for x in c]
        node['scale'] = [h, h, h]
        for p in m['primitives']:
            pos = read(p['attributes']['POSITION'])
            q = np.zeros((len(pos), 4), np.int16)
            q[:, :3] = np.clip(np.round((pos - c) / h * 32767), -32767, 32767)
            nacc.append({'bufferView': put(q, 8, 34962), 'componentType': 5122, 'normalized': True, 'count': len(pos), 'type': 'VEC3',
                         'min': [int(x) for x in q[:, :3].min(0)], 'max': [int(x) for x in q[:, :3].max(0)]})
            p['attributes']['POSITION'] = len(nacc) - 1
            if 'NORMAL' in p['attributes']:
                nr = read(p['attributes']['NORMAL'])
                qn = np.zeros((len(nr), 4), np.int8)
                qn[:, :3] = np.clip(np.round(nr * 127), -127, 127)
                nacc.append({'bufferView': put(qn, 4, 34962), 'componentType': 5120, 'normalized': True, 'count': len(nr), 'type': 'VEC3'})
                p['attributes']['NORMAL'] = len(nacc) - 1
            for k in [k for k in p['attributes'] if k not in ('POSITION', 'NORMAL')]:
                del p['attributes'][k]
            if 'indices' in p:
                ix = read(p['indices']).astype(np.uint32)
                ix = ix.astype(np.uint16) if ix.max() < 65535 else ix
                nacc.append({'bufferView': put(ix, None, 34963), 'componentType': 5123 if ix.dtype == np.uint16 else 5125, 'count': len(ix), 'type': 'SCALAR'})
                p['indices'] = len(nacc) - 1
    while len(out) % 4:
        out.append(0)
    J['accessors'], J['bufferViews'] = nacc, nbv
    J['buffers'] = [{'byteLength': len(out)}]
    J['extensionsUsed'] = sorted(set(J.get('extensionsUsed', []) + ['KHR_mesh_quantization']))
    J['extensionsRequired'] = sorted(set(J.get('extensionsRequired', []) + ['KHR_mesh_quantization']))
    js = json.dumps(J, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    glb = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(out)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(out), 0x004E4942) + bytes(out)
    open(path, 'wb').write(glb)


if EXPORT:
    bpy.data.objects.remove(wob, do_unlink=True)
    VL = sc.view_layers[0]
    allm = main + [o for k, v in protos.items() if k != 'palm' for o in v] + [_e]
    for o in col.objects:
        o.select_set(o in allm, view_layer=VL)
    with bpy.context.temp_override(scene=sc, view_layer=VL):
        bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True,
                                  export_apply=True, export_yup=True, export_animations=False, export_lights=False, export_extras=True,
                                  **(dict(export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                                          export_draco_position_quantization=16, export_draco_normal_quantization=10)
                                     if globals().get('DRACO', True) else {}))
    raw = os.path.getsize(EXPORT)
    if not globals().get('DRACO', True):
        quantize_glb(EXPORT)  # without Draco: KHR_mesh_quantization instead
    result = {'export': EXPORT, 'raw': raw, 'bytes': os.path.getsize(EXPORT), 'objects': len(allm), 'tris': TRIS, 'proto_tris': PTRIS, 'windows': STATS['windows']}
else:
    # preview palms/rails/benches at their real spots (the game does this with instancing)
    for o in [o for v in protos.values() for o in v]:
        o.hide_render = True
    def inst(name, mats):
        for i, M_ in enumerate(mats):
            for o in protos[name]:
                c = bpy.data.objects.new(o.name + '_i', o.data)
                c.matrix_world = M_
                col.objects.link(c)
    pm = []
    for i, (x, z) in enumerate(D['P']):
        if hypot(x - SP[0], z - SP[1]) < 420:
            r_ = random.Random(i)
            pm.append(Matrix.Translation(G(x, 0, z)) @ Matrix.Rotation(r_.random() * 6.28, 4, 'Z') @ Matrix.Scale(r_.uniform(.85, 1.15), 4))
    inst('palm', pm)
    for k in [k for k in INST if k in protos]:
        inst(k, [Matrix.Translation(G(x, 0, z)) @ Matrix.Rotation(yw, 4, 'Z') @ Matrix.Scale(sc_, 4) for x, z, yw, sc_ in INST[k]])
    cam_d = bpy.data.cameras.new('dtfn_cam')
    cam_d.lens = globals().get('LENS', 26)
    cam_d.clip_end = 4000
    cam = bpy.data.objects.new('dtfn_cam', cam_d)
    col.objects.link(cam)
    sc.camera = cam

    def shot(name, loc, target):
        cam.location = G(*loc)
        cam.rotation_euler = (G(*target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, name)
        bpy.ops.render.render(write_still=True, scene=sc.name)

    shots = globals().get('SHOTS', 'a')
    tag = 'night' if NIGHT else 'day'
    for key, loc, tgt in (('a', (SP[0] + 30, 9, SP[1] + 25), (SP[0] - 60, 40, SP[1] + 160)),   # the marina from the walk
                          ('b', (300, 260, 420), (-100, 0, -60)),                              # aerial
                          ('c', (-330, 8, -330), (-480, 3, -470))):                          # the beach
        if key in shots:
            shot('marina_fn_%s_%s.png' % (tag, key), loc, tgt)
    result = {'ok': True, 'objects': len(main), 'tris': TRIS, 'proto_tris': PTRIS, 'windows': STATS['windows'], 'lamps': len(LAMPS), 'bushes': NB}
