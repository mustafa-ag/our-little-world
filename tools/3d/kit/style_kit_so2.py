# LOOK TEST: one street of Silicon Oasis (dubai_oasis: SO2 tower + forecourt, the Saddle cafe, Binghatti Diamonds)
# rebuilt from the Quaternius Downtown City MegaKit modular pieces and Stylized Nature MegaKit plants (both CC0), with
# the kits' own textures (resized by kit_so2_tex.py into kit/kit_so2_tex/) and a few Gulf recolours.
# Builds its own scene "kit_so2". Fitted on the game's own footprints/heights (nb_dump/dubai_oasis.json), in GAME
# coordinates (x, y up, z), turned into Blender's (x, -z, y) only when meshes are made: the GLB goes in at the origin.
# Globals: EXPORT=<path.glb> exports; SHOTS='abc' renders previews into kit/preview/ (kit_so2_<k>.png); NIGHT=1.
# The kit glTFs are read directly (numpy; no importer, no 2k images loaded); every material bucket becomes one mesh.
import bpy, bmesh, os, json, math, random, struct
import numpy as np
from math import sin, cos, pi, hypot, atan2

KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
QD = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/assets/quaternius')
DT = QD + '/downtowncitymegakit/Exports/glTF (Godot)'
NA = QD + '/stylizednaturemegakit/glTF'
TEX = KIT + '/kit_so2_tex'
PREV = KIT + '/preview'
os.makedirs(PREV, exist_ok=True)
random.seed(7)

# ---------------- scene ----------------
SC = bpy.data.scenes.get('kit_so2') or bpy.data.scenes.new('kit_so2')
bpy.context.window.scene = SC
for o in list(SC.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
for me in [m for m in bpy.data.meshes if m.name.startswith('ks_') and m.users == 0]:
    bpy.data.meshes.remove(me)

# ---------------- glTF reader ----------------
_CT = {5126: ('f', 4), 5123: ('H', 2), 5125: ('I', 4), 5121: ('B', 1), 5122: ('h', 2)}
_NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def _quat_m(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


LIB = {}


def load(path):
    """-> list of (material name, P(n,3), N(n,3), UV(n,2), I(m,3)) in the file's own (y-up = game) coordinates"""
    if path in LIB:
        return LIB[path]
    g = json.load(open(path))
    d = os.path.dirname(path)
    bufs = [open(os.path.join(d, b['uri']), 'rb').read() for b in g['buffers']]

    def acc(i):
        a = g['accessors'][i]
        bv = g['bufferViews'][a['bufferView']]
        f, sz = _CT[a['componentType']]
        nc = _NC[a['type']]
        off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = bv.get('byteStride', 0) or sz * nc
        raw = bufs[bv['buffer']]
        dt = np.dtype('<' + f)
        if stride == sz * nc:
            arr = np.frombuffer(raw, dtype=dt, count=a['count'] * nc, offset=off).reshape(a['count'], nc)
        else:
            arr = np.ndarray((a['count'], nc), dtype=dt, buffer=raw, offset=off, strides=(stride, sz))
        return np.array(arr, dtype=np.float64 if f == 'f' else np.int64)

    out = []
    for nd in g['nodes']:
        if 'mesh' not in nd:
            continue
        M = np.eye(4)
        if 'matrix' in nd:
            M = np.array(nd['matrix']).reshape(4, 4).T
        else:
            R = _quat_m(nd.get('rotation', [0, 0, 0, 1]))
            S = np.diag(nd.get('scale', [1, 1, 1]))
            M[:3, :3] = R @ S
            M[:3, 3] = nd.get('translation', [0, 0, 0])
        for p in g['meshes'][nd['mesh']]['primitives']:
            P = acc(p['attributes']['POSITION'])
            N = acc(p['attributes']['NORMAL']) if 'NORMAL' in p['attributes'] else np.zeros_like(P)
            UV = acc(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else np.zeros((len(P), 2))
            I = acc(p['indices']).reshape(-1, 3) if 'indices' in p else np.arange(len(P)).reshape(-1, 3)
            P = P @ M[:3, :3].T + M[:3, 3]
            N = N @ np.linalg.inv(M[:3, :3])
            mn = g['materials'][p['material']]['name'] if 'material' in p else '-'
            out.append((mn, P, N, UV, I))
    LIB[path] = out
    return out


def K(name):
    return load(os.path.join(DT, name + '.gltf'))


def NK(name):
    return load(os.path.join(NA, name + '.gltf'))


# ---------------- buckets (one per material) ----------------
BK = {}


def _push(mat, P, N, UV, I):
    b = BK.setdefault(mat, {'P': [], 'N': [], 'UV': [], 'I': [], 'n': 0})
    b['P'].append(P)
    b['N'].append(N)
    b['UV'].append(UV)
    b['I'].append(I + b['n'])
    b['n'] += len(P)


def frame(x=0.0, z=0.0, rot=0.0):
    """the game's toWorld frame: local x -> (cos, -sin), local z -> (sin, cos)"""
    c, s = cos(rot), sin(rot)
    M = np.eye(4)
    M[0, 0], M[0, 2], M[0, 3] = c, s, x
    M[2, 0], M[2, 2], M[2, 3] = -s, c, z
    return M


def T(x=0.0, y=0.0, z=0.0, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
    """translate * rotate about y (game yaw, same sense as frame) * scale"""
    M = frame(x, z, yaw)
    M[1, 3] = y
    return M @ np.diag([sx, sy, sz, 1.0])


def put(parts, M, mapping, tris=None):
    """place a kit model (list from load()) with matrix M; mapping: kit material -> our material (None/missing: dropped)"""
    R = M[:3, :3]
    NR = np.linalg.inv(R).T
    for mn, P, N, UV, I in parts:
        m = mapping.get(mn, mapping.get('*'))
        if not m:
            continue
        P2 = P @ R.T + M[:3, 3]
        N2 = N @ NR.T
        N2 /= np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-9)
        I2 = I if np.linalg.det(R) > 0 else I[:, ::-1]
        _push(m, P2, N2, UV, I2)


def _boxuv(P, N, tile):
    a = np.abs(N)
    u = np.where(a[:, 1] >= np.maximum(a[:, 0], a[:, 2]), P[:, 0], np.where(a[:, 0] > a[:, 2], P[:, 2], P[:, 0]))
    v = np.where(a[:, 1] >= np.maximum(a[:, 0], a[:, 2]), P[:, 2], P[:, 1])
    return np.stack([u / tile, -v / tile], 1)


def put_bm(bm, M, mat, tile=2.0, smooth=False):
    """our own geometry (a bmesh in game-local coords): flat-shaded, box-mapped UVs in world metres / tile"""
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    P, N = [], []
    for f in bm.faces:
        n = f.normal
        for v in f.verts:
            P.append(v.co[:])
            N.append(v.normal[:] if smooth else n[:])
    bm.free()
    if not P:
        return
    P = np.array(P) @ M[:3, :3].T + M[:3, 3]
    N = np.array(N) @ np.linalg.inv(M[:3, :3])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    I = np.arange(len(P)).reshape(-1, 3)
    _push(mat, P, N, _boxuv(P, N, tile), I)


def bm_box(sx, sy, sz, bev=0.0, seg=2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bev > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=bev, segments=seg, affect='EDGES', profile=.5)
    bm.normal_update()
    return bm


def box(mat, x, y, z, sx, sy, sz, M=np.eye(4), bev=0.0, seg=2, tile=2.0, yaw=0.0):
    put_bm(bm_box(sx, sy, sz, bev, seg), M @ T(x, y, z, yaw), mat, tile)


def poly_prism(mat, ring, y0, y1, M=np.eye(4), tile=2.0, top=True, sides=True):
    bm = bmesh.new()
    vb = [bm.verts.new((x, y0, z)) for x, z in ring]
    vt = [bm.verts.new((x, y1, z)) for x, z in ring]
    n = len(ring)
    if sides:
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    if top:
        bm.faces.new(vt)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    put_bm(bm, M, mat, tile)


def text(mat, s, size, M, depth=.06):
    cu = bpy.data.curves.new('ks_txt', 'FONT')
    cu.body = s
    cu.size = size
    cu.extrude = depth / 2
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    o = bpy.data.objects.new('ks_txt', cu)
    SC.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    o.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    bm.normal_update()
    put_bm(bm, M, mat, 1.0)


# ---------------- materials ----------------
def lin(rgb):
    return tuple((v / 255) ** 2.2 for v in rgb) + (1,)


def _img(name):
    p = os.path.join(TEX, name)
    im = bpy.data.images.get(name)
    if im and os.path.abspath(bpy.path.abspath(im.filepath)) == p:
        return im
    im = bpy.data.images.load(p, check_existing=True)
    return im


def kmat(name, base=None, normal=None, tint=None, rgb=(200, 200, 200), rough=.75, metal=0.0, emit=0.0, ecol=None,
         clip=False, nstr=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bs.outputs[0], out.inputs[0])
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if base:
        it = nt.nodes.new('ShaderNodeTexImage')
        it.image = _img(base)
        col = it.outputs['Color']
        if tint:
            mx = nt.nodes.new('ShaderNodeMix')
            mx.data_type = 'RGBA'
            mx.blend_type = 'MULTIPLY'
            mx.inputs['Factor'].default_value = 1.0
            nt.links.new(col, mx.inputs[6])
            mx.inputs[7].default_value = lin(tint)
            col = mx.outputs[2]
        nt.links.new(col, bs.inputs['Base Color'])
        if clip:
            mt = nt.nodes.new('ShaderNodeMath')
            mt.operation = 'GREATER_THAN'
            mt.inputs[1].default_value = .5
            nt.links.new(it.outputs['Alpha'], mt.inputs[0])
            nt.links.new(mt.outputs[0], bs.inputs['Alpha'])
    else:
        bs.inputs['Base Color'].default_value = lin(rgb)
    if normal:
        nm = nt.nodes.new('ShaderNodeTexImage')
        nm.image = _img(normal)
        nm.image.colorspace_settings.name = 'Non-Color'
        nn = nt.nodes.new('ShaderNodeNormalMap')
        nn.inputs['Strength'].default_value = nstr
        nt.links.new(nm.outputs['Color'], nn.inputs['Color'])
        nt.links.new(nn.outputs['Normal'], bs.inputs['Normal'])
    if emit:
        bs.inputs['Emission Color'].default_value = lin(ecol or rgb)
        bs.inputs['Emission Strength'].default_value = emit
    return m


MAT = {
    'kt_brick': dict(base='kt_brick.jpg', normal='kt_brick_n.jpg', rough=.85),
    'kt_sandbrick': dict(base='kt_sandbrick.jpg', normal='kt_brick_n.jpg', rough=.85),
    'kt_peachbrick': dict(base='kt_sandbrick.jpg', normal='kt_brick_n.jpg', tint=(255, 226, 208), rough=.85),
    'kt_stone': dict(base='kt_stone.jpg', normal='kt_trim_n.jpg', rough=.7),
    'kt_trim': dict(base='kt_trim.jpg', normal='kt_trim_n.jpg', rough=.7),
    'kt_teal': dict(base='kt_stone.jpg', normal='kt_trim_n.jpg', tint=(40, 168, 172), rough=.45),
    'kt_trimdark': dict(base='kt_trim.jpg', normal='kt_trim_n.jpg', tint=(70, 74, 78), rough=.6),
    'kt_metal': dict(base='kt_metal.jpg', normal='kt_metal_n.jpg', rough=.6, metal=.1),
    'kt_metalw': dict(base='kt_metal.jpg', normal='kt_metal_n.jpg', tint=(255, 250, 240), rough=.55),
    'kt_concrete': dict(base='kt_concrete.jpg', normal='kt_concrete_n.jpg', rough=.85),
    'kt_plaster': dict(base='kt_plaster.jpg', normal='kt_concrete_n.jpg', rough=.7, nstr=.5),
    'kt_tealp': dict(base='kt_plaster.jpg', normal='kt_concrete_n.jpg', tint=(40, 168, 172), rough=.45, nstr=.5),
    'kt_paving': dict(base='kt_paving.jpg', normal='kt_concrete_n.jpg', rough=.8, nstr=.6),
    'kt_orn': dict(base='kt_orn.jpg', normal='kt_orn_n.jpg', rough=.6),
    'kt_glass': dict(rgb=(110, 152, 170), rough=.08, metal=.15),
    'kt_glassW': dict(rgb=(116, 156, 172), rough=.08, metal=.15),
    'kt_soil': dict(rgb=(92, 64, 44), rough=.95),
    'kt_awnA': dict(rgb=(28, 140, 140), rough=.7),
    'kt_awnB': dict(rgb=(246, 236, 214), rough=.7),
    'kt_board': dict(rgb=(34, 44, 52), rough=.5),
    'kt_sign': dict(rgb=(255, 246, 226), emit=2.0, rough=.4),
    'kt_lobby': dict(rgb=(255, 214, 160), emit=.8, rough=.3),
    'nk_bark': dict(base='nk_bark.jpg', normal='nk_bark_n.jpg', rough=.9),
    'nk_leaves': dict(base='nk_leaves.png', clip=True, rough=.8),
    'nk_bush': dict(base='nk_bushleaves.png', clip=True, rough=.8),
    'nk_flowers': dict(base='nk_flowers.png', clip=True, rough=.7),
    'nk_grass': dict(base='nk_grass.png', clip=True, rough=.9),
    'nk_plants': dict(base='nk_plants.png', clip=True, rough=.8),
}
for k, v in MAT.items():
    kmat(k, **v)

# kit material -> ours, per facade scheme
def scheme(wall, pale=None, trim='kt_stone', dark='kt_trimdark', green='kt_teal', metal='kt_metal', glass='kt_glass'):
    return {'MI_RedBrick': wall, 'MI_RedBrick_Pale': pale or wall, 'MI_Trim': trim, 'MI_Trim_Dark': dark,
            'MI_Trim_Green': green, 'MI_Trim_MetalConcrete': metal, 'MI_Glass': glass, 'MI_Concrete': 'kt_concrete',
            'MI_Ornaments': 'kt_orn', 'MI_Dirt': 'kt_soil'}
# (MI_InteriorWall and MI_FakeInterior are dropped: the walls are closed and the glass is opaque)


def glassify(sch, k):
    s = dict(sch)
    s['MI_Glass'] = 'kt_glassW' if k else 'kt_glass'
    return s


NATURE = {'Bark_NormalTree': 'nk_bark', 'Leaves_NormalTree': 'nk_leaves', 'Leaves_TwistedTree': 'nk_bush',
          'Flowers': 'nk_flowers', 'Grass': 'nk_grass', 'Leaves': 'nk_plants', 'Leaves_Pine': 'nk_leaves'}

# ---------------- facades on a footprint ----------------
def hsh(*a):
    h = 0
    for v in a:
        h = (h * 1000003 + int(v * 7919)) & 0xffffffff
    return ((h * 2654435761) & 0xffffffff) / 4294967296.0


def edges_out(ring):
    """[(a, b, L, u, n)] with n the outward normal and u x up = n (the kit's wall frame)"""
    cx = sum(p[0] for p in ring) / len(ring)
    cz = sum(p[1] for p in ring) / len(ring)
    area = sum(ring[i - 1][0] * ring[i][1] - ring[i][0] * ring[i - 1][1] for i in range(len(ring)))
    out = []
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = hypot(dx, dz)
        if L < 1e-3:
            continue
        u = (dx / L, dz / L)
        n = (-u[1], u[0])
        # u x y = (-uz, 0, ux) must point outward
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if (n[0] * (mx - cx) + n[1] * (mz - cz)) < 0:
            a, b = b, a
            u = (-u[0], -u[1])
            n = (-u[1], u[0])
        out.append((a, b, L, u, n))
    return out


def wallM(a, u, n, s, y, sx, sy, sz=1.0, M=np.eye(4)):
    W = np.eye(4)
    W[:3, 0] = (u[0] * sx, 0, u[1] * sx)
    W[:3, 1] = (0, sy, 0)
    W[:3, 2] = (n[0] * sz, 0, n[1] * sz)
    W[:3, 3] = (a[0] + u[0] * s, y, a[1] + u[1] * s)
    return M @ W


def run(e, y, h, pick, sch, M=np.eye(4), unit=4.0, floor_i=0, ei=0):
    """fill one edge at height y..y+h with bays; pick(k, nbays, L) -> list of (kit name, width 2|4, mapping or None)"""
    a, b, L, u, n = e
    nb = max(1, int(round(L / unit)))
    sx = L / (nb * unit)
    for k in range(nb):
        s0 = k * unit * sx
        x = s0
        for nm, w, mp in pick(k, nb, L):
            put(K(nm), wallM(a, u, n, x + w * sx / 2, y, sx, h / 3.0, 1.0, M), mp or sch)
            x += w * sx


def band(ring, y, h, d, mat, M=np.eye(4), out=.0):
    """a slab band all round (floor line / cornice), box-mapped texture"""
    for a, b, L, u, n in edges_out(ring):
        yaw = atan2(-u[1], u[0])  # local x along u, local z along n
        cx = (a[0] + b[0]) / 2 + n[0] * (d / 2 - out)
        cz = (a[1] + b[1]) / 2 + n[1] * (d / 2 - out)
        box(mat, cx, y + h / 2, cz, L + 2 * d, h, d, M=M, yaw=yaw, tile=2.0)


def cornice(ring, y, kind, sch, M=np.eye(4), sy=1.0):
    """kit cornice pieces (2 m) along every edge"""
    for a, b, L, u, n in edges_out(ring):
        nb = max(1, int(round(L / 2)))
        sx = L / (nb * 2)
        for k in range(nb):
            put(K(kind), wallM(a, u, n, (k + .5) * 2 * sx, y, sx * 1.02, sy, 1.0, M), sch)


def roof(ring, y, M=np.eye(4), ac=0, seed=1):
    poly_prism('kt_concrete', ring, y - .05, y, M=M, tile=4.0, sides=False)
    rnd = random.Random(seed)
    xs = [p[0] for p in ring]
    zs = [p[1] for p in ring]
    for k in range(ac):
        x = rnd.uniform(min(xs) * .6, max(xs) * .6)
        z = rnd.uniform(min(zs) * .6, max(zs) * .6)
        put(K('Prop_ACUnit'), M @ T(x, y, z, rnd.choice((0, pi / 2)), 1.6, 1.6, 1.6), {'MI_Ornaments': 'kt_orn'})


# ---------------- the place ----------------
D = json.load(open(os.path.join(KIT, 'nb_dump', 'dubai_oasis.json')))
C = D['city']
CR = D['crafted']['CR']
CAFE = D['crafted']['cafe']
STATS = {}


def tri_count():
    return int(sum(sum(len(i) for i in b['I']) for b in BK.values()))


def stat(k):
    STATS[k] = tri_count() - sum(STATS.values())


# ===== 1. SO2 tower (game solid: 34 x 26 rect at CR, h 40) =====
SO2W, SO2D = 34.0, 26.0
W2, D2 = SO2W / 2, SO2D / 2
MS = frame(CR['x'], CR['z'], CR['rot'])
ring = [(-W2, -D2), (W2, -D2), (W2, D2), (-W2, D2)]
E = edges_out(ring)
S1 = scheme('kt_peachbrick', pale='kt_peachbrick', trim='kt_stone', green='kt_teal', metal='kt_metalw')
front = [e for e in E if e[4][1] > .9][0]
LOBBY = dict(S1, MI_Trim_MetalConcrete='kt_trimdark')
# ground floor (0..3.5): lobby glass in the middle of the front, teal storefronts elsewhere, a door on each side
for e in E:
    isf = e is front

    def pick(k, nb, L, isf=isf):
        mid = (k + .5) / nb - .5
        if isf and abs(mid) * L < 10.6:
            if k in (nb // 2 - 1, nb // 2):
                return [('DoorFrame_Metal_Single', 2, LOBBY)]
            return [('Metal_FullWindow', 2, LOBBY)]
        if not isf and k == nb // 2:
            return [('DoorFrame_Trim', 2, None)]
        return [('Trim_FirstFloor_Window_001', 2, None)]
    run(e, 0, 3.5, pick, S1, MS, unit=2.0)
# warm lobby glow behind the glass
box('kt_lobby', 0, 2.2, D2 - .35, 21.0, 3.6, .1, M=MS)
band(ring, 3.5, .35, .3, 'kt_plaster', MS)
# second podium floor (3.5..7): framed windows on the front, square windows elsewhere
for ei, e in enumerate(E):
    isf = e is front

    def pick(k, nb, L, isf=isf, ei=ei):
        g = glassify(S1, hsh(1, k, ei) < .35)
        if isf:
            return [('Brick_Window_Trim_Single', 2, g), ('Brick_Plain_3', 2, None)]
        return [('Brick_Window_Square_Single', 2, g), ('Brick_Plain_3', 2, None)]
    run(e, 3.5, 3.5, pick, S1, MS)
cornice(ring, 6.6, 'Cornice_Metal_Center', {'MI_Trim_MetalConcrete': 'kt_metalw'}, MS, sy=.8)
# tower floors 7..40 (11 x 3 m)
for f in range(11):
    y = 7 + f * 3
    for ei, e in enumerate(E):
        isf = e is front

        def pick(k, nb, L, isf=isf, ei=ei, f=f):
            g = glassify(S1, hsh(f, k, ei) < .35)
            if isf:
                return [('Brick_Inset_Window', 4, g)]
            return [('Brick_Window_Square_Single', 2, g), ('Brick_Plain_3', 2, None)]
        run(e, y, 3.0, pick, S1, MS)
    if f > 0:
        band(ring, y - .1, .22, .25, 'kt_plaster', MS)
# teal corner fins (the building's signature) and a stone cornice + parapet on top
for sx in (-1, 1):
    for sz in (-1, 1):
        box('kt_tealp', sx * (W2 - .3), 7 + 16.6, sz * (D2 - .3), 1.1, 33.4, 1.1, M=MS, bev=.12, seg=2)
cornice(ring, 40.0, 'Cornice_Trim_Center', {'MI_Trim': 'kt_stone'}, MS, sy=1.0)
roof([(-W2 + .2, -D2 + .2), (W2 - .2, -D2 + .2), (W2 - .2, D2 - .2), (-W2 + .2, D2 - .2)], 40.6, MS, ac=6, seed=3)
# crown pavilion with the lit SO2 letters
cr = [(-10.5, -3.5), (10.5, -3.5), (10.5, 6.5), (-10.5, 6.5)]
for e in edges_out(cr):
    run(e, 40.6, 3.4, lambda k, nb, L, f=e[4][1] > .9: [('Metal_Window_Half' if f else 'Metal_Plain_3', 2, None)], scheme('kt_stone', metal='kt_metalw'), MS, unit=2.0)
cornice(cr, 44.0, 'Cornice_Metal_Center', {'MI_Trim_MetalConcrete': 'kt_stone'}, MS, sy=.8)
roof(cr, 44.8, MS)
box('kt_board', 0, 46.0, 5.0, 13.0, 2.6, .3, M=MS, bev=.08)
text('kt_sign', 'SO2', 2.2, MS @ T(0, 45.9, 5.2))
stat('so2_tower')

# ===== 2. SO2 forecourt (groundAt: .45 for local z D2..D2+7, ramp to 0 by D2+8.65), planters, columns, canopy =====
XW = SO2W * .31
poly_prism('kt_paving', [(-XW, D2), (XW, D2), (XW, D2 + 7), (-XW, D2 + 7)], 0, .45, MS, tile=3.0)
# ramp
bm = bmesh.new()
V = [bm.verts.new(p) for p in ((-XW, .45, D2 + 7), (XW, .45, D2 + 7), (XW, 0.0, D2 + 8.65), (-XW, 0.0, D2 + 8.65),
                                (-XW, 0.0, D2 + 7), (XW, 0.0, D2 + 7))]
bm.faces.new((V[0], V[3], V[2], V[1]))
bm.faces.new((V[0], V[4], V[3]))
bm.faces.new((V[1], V[2], V[5]))
bm.normal_update()
put_bm(bm, MS, 'kt_paving', 4.0)
for k in range(1, 4):  # stone step nosings
    z = D2 + 7 + 1.65 * k / 4
    box('kt_plaster', 0, .45 * (1 - k / 4) + .02, z, 2 * XW, .05, .14, M=MS)
box('kt_plaster', 0, .47, D2 + 7, 2 * XW + .2, .06, .25, M=MS)
for sx in (-1, 1):
    px = sx * 12.24
    # planter (game solid: x px+-1.5, z D2+.25..D2+8.75, h .8): stone box, soil, a tree, bushes, flowers
    box('kt_plaster', px, .4, D2 + 4.5, 3.0, .8, 8.5, M=MS, bev=.08, seg=2)
    box('kt_soil', px, .79, D2 + 4.5, 2.6, .04, 8.1, M=MS)
    put(NK('CommonTree_3'), MS @ T(px, .78, D2 + 2.4, sx * .7, .75, .75, .75), NATURE)
    put(NK('CommonTree_5'), MS @ T(px, .78, D2 + 6.6, sx * 2.1, .7, .7, .7), NATURE)
    for k in range(5):
        put(NK('Bush_Common_Flowers' if k % 2 else 'Bush_Common'), MS @ T(px + (k % 2 - .5) * .6, .7, D2 + 1.0 + k * 1.6, k * 1.3, .6, .55, .6), NATURE)
    for k in range(0, 6, 2):
        put(NK('Flower_3_Group' if k % 2 else 'Flower_4_Group'), MS @ T(px + sx * (.9 if k % 2 else -.9), .78, D2 + .9 + k * 1.35, k, .35, .3, .35), NATURE)
    # canopy columns (game solid at x +-10.2, z D2+6.35..6.85, h 5)
    put(K('Trim_Column_Bottom'), MS @ T(sx * 10.2, .45, D2 + 6.6, 0, .75, .82, .75), {'MI_Trim': 'kt_stone'})
    put(K('Trim_Column_Top'), MS @ T(sx * 10.2, .45 + 2.46, D2 + 6.6, 0, .75, .82, .75), {'MI_Trim': 'kt_stone'})
# canopy: stone slab, teal fascia with a metal cornice, lit SO2 letters
box('kt_plaster', 0, 5.55, D2 + 3.8, 23.8, .45, 7.6, M=MS, bev=.1)
box('kt_tealp', 0, 6.05, D2 + 7.55, 23.6, .9, .35, M=MS, bev=.08)
for sx in (-1, 1):
    box('kt_tealp', sx * 11.8, 6.05, D2 + 3.8, .35, .9, 7.6, M=MS, bev=.08)
text('kt_sign', 'SO2', 1.0, MS @ T(0, 5.95, D2 + 7.76))
stat('so2_forecourt')

# ===== 3. Saddle cafe (game solid: +-6.2 x +-4.2, h 4.4) =====
MC = frame(CAFE['x'], CAFE['z'], CAFE['rot'])
cw, cd = 12.0, 8.0
cring = [(-cw / 2, -cd / 2), (cw / 2, -cd / 2), (cw / 2, cd / 2), (-cw / 2, cd / 2)]
SC3 = scheme('kt_brick', pale='kt_brick', trim='kt_stone', green='kt_teal', metal='kt_metal')
poly_prism('kt_plaster', [(x * 1.03, z * 1.05) for x, z in cring], 0, .3, MC, tile=3.0)
for ei, e in enumerate(edges_out(cring)):
    isf = e[4][1] > .9

    def pick(k, nb, L, isf=isf):
        if isf:
            return [('DoorFrame_Trim' if k == nb // 2 else 'Trim_FirstFloor_Window_001', 2, None)]
        return [('Brick_Window_Square_Single' if k % 2 else 'Brick_Plain_3', 2, None)]
    run(e, .3, 3.3, pick, SC3, MC, unit=2.0)
for x, z in cring:
    put(K('Trim_Column_Center'), MC @ T(x, .3, z, 0, .7, 1.1, .7), {'MI_Trim': 'kt_stone'})
cornice(cring, 3.6, 'Cornice_Trim_Center', {'MI_Trim': 'kt_stone'}, MC, sy=.8)
roof([(x * .97, z * .95) for x, z in cring], 4.35, MC, ac=1, seed=5)
# striped awning with a scalloped edge (teal / cream canvas)
ch = 3.9
for j in range(12):
    x0 = -cw / 2 - .2 + (cw + .4) * j / 12
    x1 = -cw / 2 - .2 + (cw + .4) * (j + 1) / 12
    m = 'kt_awnA' if j % 2 == 0 else 'kt_awnB'
    bm = bmesh.new()
    V = [bm.verts.new(p) for p in ((x0, ch - .1, cd / 2 + .3), (x1, ch - .1, cd / 2 + .3), (x1, ch - .8, cd / 2 + 2.6), (x0, ch - .8, cd / 2 + 2.6))]
    bm.faces.new(V)
    V2 = [bm.verts.new((x0, ch - .8, cd / 2 + 2.6)), bm.verts.new((x1, ch - .8, cd / 2 + 2.6))]
    for q in range(1, 4):
        t = q / 4
        V2.append(bm.verts.new((x1 - (x1 - x0) * t, ch - .8 - .3 * sin(pi * t), cd / 2 + 2.6)))
    bm.faces.new(V2)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.03)
    bm.normal_update()
    put_bm(bm, MC, m, 1.0)
for sx in (-1, 1):
    put(K('Metal_Column_Small_Center'), MC @ T(sx * (cw / 2 - .1), ch - .85, cd / 2 + 2.55, 0, .6, .25, .6), {'MI_Trim_MetalConcrete': 'kt_trimdark'})
box('kt_board', 0, 4.95, cd / 2 + .15, 4.8, 1.0, .16, M=MC, bev=.05)
text('kt_sign', 'Saddle', .62, MC @ T(0, 4.95, cd / 2 + .25))
# window boxes with flowers under the side windows
for e in edges_out(cring):
    if e[4][1] > .9:
        continue
    a, b, L, u, n = e
    nb = max(1, int(round(L / 2)))
    sx_ = L / (nb * 2)
    for k in range(1, nb, 2):
        s = (k + .5) * 2 * sx_
        x, z = a[0] + u[0] * s + n[0] * .25, a[1] + u[1] * s + n[1] * .25
        yaw = atan2(-u[1], u[0])
        box('kt_trimdark', x, 1.05, z, 1.3, .25, .3, M=MC, yaw=yaw, bev=.03)
        put(NK('Flower_4_Group'), MC @ T(x, 1.15, z, k, .3, .22, .3), NATURE)
stat('cafe')

# ===== 4. Binghatti Diamonds (game footprint #28, h 44.8): white stone, peach brick bays, teal glass =====
BD = C['buildings'][28]
bring = [tuple(p) for p in BD['p'][0]]
H = BD['h']
S4 = scheme('kt_sandbrick', pale='kt_stone', trim='kt_trim', green='kt_teal', metal='kt_metalw')
E4 = edges_out(bring)
nfl = 13
fh = (H - 4.8 - .8) / nfl
for ei, e in enumerate(E4):
    L = e[2]
    if L < 4:  # the rounded corners: plain stone (no bays)
        put(K('Trim_Plain_3'), wallM(e[0], e[3], e[4], L / 2, 0, L / 2 * 1.04, 4.8 / 3), {'MI_Trim': 'kt_stone'})
        for f in range(nfl):
            put(K('Brick_Plain_3'), wallM(e[0], e[3], e[4], L / 2, 4.8 + f * fh, L / 2 * 1.04, fh / 3), S4)
        continue

    def pick(k, nb, L):
        return [('Metal_FirstFloor_Window', 2, None), ('DoorFrame_Metal_Single' if k == nb // 2 else 'Metal_FirstFloor_Window', 2, None)]
    run(e, 0, 4.8, pick, S4, unit=4.0)
    for f in range(nfl):
        def pick(k, nb, L, f=f, ei=ei):
            g = glassify(S4, hsh(f, k, ei, 4) < .3)
            return [('Brick_Window_Square_Single', 2, g), ('Brick_Plain_3', 2, None)]
        run(e, 4.8 + f * fh, fh, pick, S4, unit=4.0)
band(bring, 4.6, .4, .35, 'kt_plaster', np.eye(4))
for f in range(1, nfl):
    band(bring, 4.8 + f * fh - .08, .16, .18, 'kt_plaster', np.eye(4))
cornice(bring, H - .8, 'Cornice_Metal_Center', {'MI_Trim_MetalConcrete': 'kt_metalw'}, np.eye(4), sy=1.0)
cx = sum(p[0] for p in bring) / len(bring)
cz = sum(p[1] for p in bring) / len(bring)
poly_prism('kt_concrete', bring, H + .1, H + .2, tile=4.0, sides=False)
for k in range(6):
    put(K('Prop_ACUnit'), T(cx + (k - 2.5) * 4.0 * cos(.83), H + .2, cz + (k - 2.5) * 4.0 * sin(.83), .83, 1.6, 1.6, 1.6), {'MI_Ornaments': 'kt_orn'})
stat('diamonds')

# ===== 5. street greenery between SO2 and the cafe (nature kit), bollards =====
SP = C['spawn']
def _segd(px, pz, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dz * dz or 1
    t = max(0, min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / L2))
    return hypot(px - a[0] - dx * t, pz - a[1] - dz * t)


def road_clear(x, z):
    """metres from the nearest road edge (negative = on the road); footpaths count as roads too"""
    d = 1e9
    for rl in C['roadLines'] + [{'p': f, 'w': 2.5} for f in C.get('footLines', [])]:
        Pp = rl['p'] if isinstance(rl, dict) else rl
        w = rl.get('w', 2.5) if isinstance(rl, dict) else 2.5
        for i in range(len(Pp) - 1):
            d = min(d, _segd(x, z, Pp[i], Pp[i + 1]) - w / 2)
    return d


def in_bld(x, z, pad=3.0):
    for b in C['buildings']:
        r = b['p'][0]
        xs = [p[0] for p in r]
        zs = [p[1] for p in r]
        if min(xs) - pad < x < max(xs) + pad and min(zs) - pad < z < max(zs) + pad:
            return True
    return False


TREES = []
kinds = ['CommonTree_3', 'CommonTree_5', 'CommonTree_4']
for lz in (18, 24, 30, 36):
    for lx in (-30, -24, -18, 18, 24, 30):
        x, z = (CR['x'] + lx * cos(CR['rot']) + lz * sin(CR['rot']), CR['z'] - lx * sin(CR['rot']) + lz * cos(CR['rot']))
        if road_clear(x, z) < 2.2 or hypot(x - CAFE['x'], z - CAFE['z']) < 12 or in_bld(x, z):
            continue
        if any(hypot(x - tx, z - tz) < 7 for tx, tz in TREES):
            continue
        TREES.append((x, z))
for i, (x, z) in enumerate(TREES[:6]):
    s = .75 + .1 * hsh(x, z)
    put(NK(kinds[i % len(kinds)]), T(x, 0, z, hsh(z, x) * 6, s, s, s), NATURE)
    for q in range(4):
        a = q * pi / 2 + .4
        put(NK('Grass_Wispy_Short' if q % 2 else 'Grass_Common_Short'), T(x + cos(a) * 1.1, 0, z + sin(a) * 1.1, a, .7, .6, .7), NATURE)
STATS['trees_at'] = len(TREES)
for k in range(7):  # bollards along the forecourt front
    lx = -9 + k * 3
    put(K('Prop_Bollard'), MS @ T(lx, 0, D2 + 9.4, 0, 1.2, 1.0, 1.2), {'MI_Trim_MetalConcrete': 'kt_trimdark'})
stat('greenery')

# ---------------- meshes ----------------
root = bpy.data.objects.new('kitso2', None)
SC.collection.objects.link(root)
OBJS = []
for mname, b in BK.items():
    P = np.concatenate(b['P'])
    N = np.concatenate(b['N'])
    UV = np.concatenate(b['UV'])
    I = np.concatenate(b['I']).astype(np.int64)
    me = bpy.data.meshes.new('ks_' + mname)
    VB = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
    me.vertices.add(len(VB))
    me.vertices.foreach_set('co', VB.astype(np.float32).ravel())
    me.loops.add(I.size)
    me.loops.foreach_set('vertex_index', I.ravel().astype(np.int32))
    me.polygons.add(len(I))
    me.polygons.foreach_set('loop_start', (np.arange(len(I)) * 3).astype(np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(I), 3, np.int32))
    uvl = me.uv_layers.new(name='UVMap')
    LU = UV[I.ravel()]
    uvl.data.foreach_set('uv', np.stack([LU[:, 0], 1 - LU[:, 1]], 1).astype(np.float32).ravel())
    me.update(calc_edges=True)
    me.validate(clean_customdata=False)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    LN = N[I.ravel()]
    LNB = np.stack([LN[:, 0], -LN[:, 2], LN[:, 1]], 1)
    try:
        me.normals_split_custom_set([tuple(v) for v in LNB])
    except Exception as ex:
        STATS['normals_err'] = str(ex)
    me.materials.append(bpy.data.materials[mname])
    o = bpy.data.objects.new('ks_' + mname, me)
    SC.collection.objects.link(o)
    o.parent = root
    OBJS.append(o)
TRIS = tri_count()

if globals().get('EXPORT'):
    for o in SC.collection.all_objects:
        o.select_set(False)
    root.select_set(True)
    for o in OBJS:
        o.select_set(True)
    import logging
    logging.disable(logging.INFO)
    try:
        bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True,
                                  export_apply=True, export_yup=True, export_animations=False, export_lights=False,
                                  export_cameras=False, export_image_format='AUTO',
                                  export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                                  export_draco_position_quantization=14, export_draco_normal_quantization=10,
                                  export_draco_texcoord_quantization=12)
    finally:
        logging.disable(logging.NOTSET)
    result = {'export': EXPORT, 'bytes': os.path.getsize(EXPORT), 'tris': TRIS, 'mats': len(OBJS), 'stats': STATS}
else:
    result = {'tris': TRIS, 'mats': len(OBJS), 'stats': STATS}

# ---------------- preview renders (SHOTS='abc'): EEVEE, a warm sun, sky-blue world, game ground stand-in ----------------
def _shot(name, loc, tgt, lens):
    from mathutils import Vector
    cam = SC.objects.get('ks_cam')
    if not cam:
        cam = bpy.data.objects.new('ks_cam', bpy.data.cameras.new('ks_cam'))
        SC.collection.objects.link(cam)
    cam.data.lens = lens
    cam.data.clip_end = 3000
    SC.camera = cam
    G = lambda x, y, z: Vector((x, -z, y))
    cam.location = G(*loc)
    cam.rotation_euler = (G(*tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    SC.render.filepath = os.path.join(PREV, name)
    bpy.ops.render.render(write_still=True, scene=SC.name)
    return SC.render.filepath


if globals().get('SHOTS'):
    night = bool(globals().get('NIGHT'))
    ld = bpy.data.lights.get('ks_sun') or bpy.data.lights.new('ks_sun', 'SUN')
    ld.energy = .25 if night else 6.5
    ld.color = (.6, .7, 1) if night else (1, .92, .8)
    ld.angle = math.radians(2.5)
    sun = bpy.data.objects.new('ks_sun', ld)
    SC.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
    w = bpy.data.worlds.get('ks_world') or bpy.data.worlds.new('ks_world')
    SC.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    sky = nt.nodes.new('ShaderNodeTexGradient')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    bg = nt.nodes.new('ShaderNodeBackground')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = .0
    ramp.color_ramp.elements[0].color = lin((190, 210, 240)) if not night else lin((30, 36, 70))
    ramp.color_ramp.elements[1].position = .45
    ramp.color_ramp.elements[1].color = lin((40, 110, 235)) if not night else lin((6, 10, 30))
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = .8 if not night else .6
    nt.links.new(bg.outputs[0], out.inputs[0])
    # ground stand-in: paving round the buildings and the road (the game draws its own ground)
    gm = kmat('ks_ground', base='kt_concrete.jpg', normal='kt_concrete_n.jpg', tint=(235, 225, 205), rough=.9)
    rm = kmat('ks_road', rgb=(70, 72, 78), rough=.9)
    gme = bpy.data.meshes.new('ks_ground')
    import bmesh as _b
    bm = _b.new()
    _b.ops.create_grid(bm, x_segments=1, y_segments=1, size=160)
    bmesh.ops.translate(bm, vec=(-60, 15, -0.02), verts=bm.verts)
    bm.to_mesh(gme)
    bm.free()
    uvl = gme.uv_layers.new()
    for l in gme.loops:
        v = gme.vertices[l.vertex_index].co
        uvl.data[l.index].uv = (v.x / 3, v.y / 3)
    gme.materials.append(gm)
    go = bpy.data.objects.new('ks_ground', gme)
    SC.collection.objects.link(go)
    for rl in C['roadLines']:
        Pp = rl['p']
        if not any(hypot(p[0] + 60, p[1] + 10) < 140 for p in Pp):
            continue
        bm = _b.new()
        for i in range(len(Pp) - 1):
            (ax, az), (bx, bz) = Pp[i], Pp[i + 1]
            L = hypot(bx - ax, bz - az) or 1
            nx, nz = -(bz - az) / L * rl['w'] / 2, (bx - ax) / L * rl['w'] / 2
            vs = [bm.verts.new((x, -z, .01)) for x, z in ((ax + nx, az + nz), (bx + nx, bz + nz), (bx - nx, bz - nz), (ax - nx, az - nz))]
            bm.faces.new(vs)
        me = bpy.data.meshes.new('ks_roadm')
        bm.to_mesh(me)
        bm.free()
        me.materials.append(rm)
        ro = bpy.data.objects.new('ks_road', me)
        SC.collection.objects.link(ro)
    SC.render.engine = 'BLENDER_EEVEE'
    for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('gtao_distance', 1.5),
                      ('use_fast_gi', True), ('taa_render_samples', 32)):
        try:
            setattr(SC.eevee, attr, val)
        except Exception:
            pass
    try:
        SC.view_settings.view_transform = 'AgX'
        SC.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    SC.view_settings.exposure = .45 if not night else .8
    SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = 1600, 900, int(globals().get('PCT', 100))
    SC.render.use_compositing = False
    try:
        SC.render.use_sequencer = False
    except Exception:
        pass
    if night:
        for k in ('kt_glassW',):
            bs = bpy.data.materials[k].node_tree.nodes.get('Principled BSDF')
            bs.inputs['Emission Color'].default_value = lin((255, 200, 130))
            bs.inputs['Emission Strength'].default_value = 3.0
    tw = lambda o, lx, lz: (o['x'] + lx * cos(o['rot']) + lz * sin(o['rot']), o['z'] - lx * sin(o['rot']) + lz * cos(o['rot']))
    a = tw(CR, -14, 46)
    b = tw(CAFE, -10, 20)
    c = tw(CR, 30, 70)
    d = tw(CR, 8, 24)
    V = {'a': ((a[0], 6, a[1]), (CR['x'], 18, CR['z']), 24),       # SO2 and its forecourt from the street
         'b': ((b[0], 2.2, b[1]), (CAFE['x'], 2.4, CAFE['z']), 26),  # the cafe
         'c': ((c[0], 30, c[1]), ((CR['x'] + CAFE['x']) / 2 - 10, 8, (CR['z'] + CAFE['z']) / 2), 24),  # the street from above
         'd': ((d[0], 1.7, d[1]), (CR['x'] - 2, 6, CR['z']), 20)}   # close: forecourt, planters, lobby
    shots = []
    for k in SHOTS:
        if k in V:
            shots.append(_shot('kit_so2_%s%s.png' % (k, '_n' if night else ''), *V[k]))
    result['shots'] = shots
