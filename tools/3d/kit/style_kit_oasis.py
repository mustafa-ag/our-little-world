# Silicon Oasis (dubai_oasis) built from CC0 modular kits: Quaternius Downtown City MegaKit (towers, shopfronts, cornices,
# bollards, AC units), Medieval Village MegaKit (villa windows, shutters, doors, round roof tiles, plaster, wood, stone
# trim) and Stylized Nature MegaKit (trees, bushes, flowers, grass), plus our own geometry (hip roofs, balconies,
# awnings, kerbs, palms, the café terrace, the bus shelter, the SO2 forecourt and canopy).
#
# PHONE-FIRST: the GLB holds
#   - proto_<name>__<mat>: one mesh per (module, material), in the module's own frame. The game draws them with
#     InstancedMesh at the places listed in the 'kit_inst' node's extras (packed binary, base64; see pack_inst()).
#     A material name 'role_<r>' is resolved per instance by the building's scheme (SCHEMES: wall / trim / accent ...).
#   - bake_<mat>: everything drawn once (ground, roofs, the far-LOD wall shells, SO2 forecourt, café, shelter...).
#   - LOD: every building is a group (bounding box in the extras). Near the camera its modules are instanced; further
#     away only its baked shell is drawn: a prism 0.3 m inside the module wall, mapped with the far facade atlas
#     (kt_far.jpg, rendered here from the same modules, FARTEX=1) or, for villas, the villa atlas (kt_villa.jpg) whose
#     painted windows sit exactly behind the 3D ones.
#   - materials carry custom props (extras) tex / nrm / tint / rough / metal / emit / clip: the game builds them from
#     the SHARED texture set public/3d/models/tex/kit/ (kit_tex.py). The GLB itself has no images.
# Everything is in GAME coordinates (x, y up, z); turned into Blender's (x, -z, y) only when meshes are made.
# Globals: EXPORT=<path.glb>; FARTEX=1 renders kit_tex/kt_far.jpg + kt_villa.jpg; SHOTS='abc' Blender previews.
import bpy, bmesh, os, json, math, random, struct, base64
import numpy as np
from math import sin, cos, pi, hypot, atan2

ROOT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d')
KITD = ROOT + '/kit'
QD = ROOT + '/assets/quaternius'
DT = QD + '/downtowncitymegakit/Exports/glTF (Godot)'
MV = QD + '/medievalvillagemegakit/Medieval Village MegaKit[Standard]/glTF'
NA = QD + '/stylizednaturemegakit/glTF'
TEX = KITD + '/kit_tex'
PREV = KITD + '/preview'
os.makedirs(PREV, exist_ok=True)
random.seed(11)
SCN = 'kit_oasis'
SC = bpy.data.scenes.get(SCN) or bpy.data.scenes.new(SCN)
bpy.context.window.scene = SC
for o in list(SC.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
for me in [m for m in bpy.data.meshes if m.name.startswith('ko_') and m.users == 0]:
    bpy.data.meshes.remove(me)

# ---------------- glTF reader (no importer, no images) ----------------
_CT = {5126: ('f', 4), 5123: ('H', 2), 5125: ('I', 4), 5121: ('B', 1), 5122: ('h', 2)}
_NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def _quat_m(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


LIB = {}


def load(path):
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
            M[:3, :3] = _quat_m(nd.get('rotation', [0, 0, 0, 1])) @ np.diag(nd.get('scale', [1, 1, 1]))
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


K = lambda n: load(os.path.join(DT, n + '.gltf'))
KM = lambda n: load(os.path.join(MV, n + '.gltf'))
NK = lambda n: load(os.path.join(NA, n + '.gltf'))

# ---------------- matrices (game frame: yaw like the game's toWorld / three's rotation.y) ----------------


def T(x=0.0, y=0.0, z=0.0, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
    c, s = cos(yaw), sin(yaw)
    M = np.eye(4)
    M[0, 0], M[0, 2], M[0, 3] = c, s, x
    M[2, 0], M[2, 2], M[2, 3] = -s, c, z
    M[1, 3] = y
    return M @ np.diag([sx, sy, sz, 1.0])


def frame(x, z, rot):
    return T(x, 0, z, rot)


def yaw_of(u):
    """yaw whose local +x runs along u (game xz) and local +z along (-u.z, u.x)"""
    return atan2(-u[1], u[0])

# ---------------- geometry buckets ----------------


class Bucket:
    def __init__(self):
        self.P, self.N, self.UV, self.UV2, self.I, self.n = [], [], [], [], [], 0

    def push(self, P, N, UV, I, uv2=None):
        self.P.append(P)
        self.N.append(N)
        self.UV.append(UV)
        self.UV2.append(uv2 if uv2 is not None else np.zeros((len(P), 2)))
        self.I.append(I + self.n)
        self.n += len(P)

    def tris(self):
        return int(sum(len(i) for i in self.I))


OBJS = []
STATS = {}
BAKE = {}       # material -> Bucket (game coords)
PROTO = {}      # proto name -> {material -> Bucket} (module frame)
INST = {}       # proto name -> list of (x,y,z,yaw,sx,sy,sz,grp,scheme,flag)
GROUPS = []     # [x0,z0,x1,z1,ymax,kind]
PDEF = {}       # proto name -> dict(near=R, far=protoName|None, shadow=bool)


def _xf(parts, M, mapping):
    R = M[:3, :3]
    NR = np.linalg.inv(R).T
    flip = np.linalg.det(R) < 0
    for mn, P, N, UV, I in parts:
        m = mapping.get(mn, mapping.get('*')) if mapping is not None else mn
        if not m:
            continue
        P2 = P @ R.T + M[:3, 3]
        N2 = N @ NR.T
        N2 = N2 / np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-9)
        yield m, P2, N2, UV, (I[:, ::-1] if flip else I)


def mk_obj(name, b, matname, parent):
    P = np.concatenate(b.P)
    N = np.concatenate(b.N)
    UV = np.concatenate(b.UV)
    I = np.concatenate(b.I).astype(np.int64)
    me = bpy.data.meshes.new('ko_' + name)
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
    me.materials.append(get_mat(matname))
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.parent = parent
    OBJS.append(o)
    return o


def bake(parts, M, mapping):
    for m, P, N, UV, I in _xf(parts, M, mapping):
        BAKE.setdefault(m, Bucket()).push(P, N, UV, I)


def proto_add(name, parts, M, mapping):
    d = PROTO.setdefault(name, {})
    for m, P, N, UV, I in _xf(parts, M, mapping):
        d.setdefault(m, Bucket()).push(P, N, UV, I)


def inst(name, M, grp, scheme=0, flag=0):
    R = M[:3, :3]
    sy = R[1, 1]
    cx = R[:, 0]
    cz = R[:, 2]
    sx = np.linalg.norm(cx)
    sz = np.linalg.norm(cz)
    det = np.linalg.det(R)
    if det < 0:
        sx = -sx
        cx = -cx
    yaw = atan2(-cx[2], cx[0])
    INST.setdefault(name, []).append((M[0, 3], M[1, 3], M[2, 3], yaw, sx, sy, sz, grp, scheme, flag))


def group(ring, ymax, kind='b', pad=0.0, y0=0.0, n=(0.0, 0.0)):
    """a LOD group: a 3D box [x0,z0,x1,z1,y0,y1] and, for one facade, its outward normal (nx,nz): the game draws the
    group's modules only when the camera is near the box AND in front of the facade"""
    xs = [p[0] for p in ring]
    zs = [p[1] for p in ring]
    GROUPS.append([min(xs) - pad, min(zs) - pad, max(xs) + pad, max(zs) + pad, y0, ymax, round(n[0], 3), round(n[1], 3)])
    return len(GROUPS) - 1


FG = {}


def fgroup(a, b, n, y0, y1, M=np.eye(4)):
    """the group of one facade (edge a-b, outward n) between heights y0..y1 (in frame M)"""
    pa = M @ np.array([a[0], 0, a[1], 1.0])
    pb = M @ np.array([b[0], 0, b[1], 1.0])
    nn = M[:3, :3] @ np.array([n[0], 0, n[1]])
    k = (round(pa[0], 1), round(pa[2], 1), round(pb[0], 1), round(pb[2], 1), round(y0, 1))
    if k not in FG:
        FG[k] = group([(pa[0], pa[2]), (pb[0], pb[2])], y1, 'f', 1.0, y0, (nn[0], nn[2]))
    return FG[k]


CHUNK = 4  # floors per facade group


CELLS = {}


def cell(x, z, size=40.0):
    k = (int(math.floor(x / size)), int(math.floor(z / size)))
    if k not in CELLS:
        CELLS[k] = group([(k[0] * size, k[1] * size), ((k[0] + 1) * size, (k[1] + 1) * size)], 8, 'c')
    return CELLS[k]

# ---------------- our own geometry (bmesh in game-local coords) ----------------


def _boxuv(P, N, tile):
    a = np.abs(N)
    top = a[:, 1] >= np.maximum(a[:, 0], a[:, 2])
    u = np.where(top, P[:, 0], np.where(a[:, 0] > a[:, 2], P[:, 2], P[:, 0]))
    v = np.where(top, P[:, 2], P[:, 1])
    return np.stack([u / tile, -v / tile], 1)


def bm_parts(bm, mat, tile=2.0, smooth=False, uvfn=None):
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    P, N = [], []
    for f in bm.faces:
        for v in f.verts:
            P.append(v.co[:])
            N.append(v.normal[:] if smooth else f.normal[:])
    bm.free()
    if not P:
        return []
    P = np.array(P)
    N = np.array(N)
    UV = uvfn(P, N) if uvfn else _boxuv(P, N, tile)
    return [(mat, P, N, UV, np.arange(len(P)).reshape(-1, 3))]


def bm_box(sx, sy, sz, bev=0.0, seg=1, x=0, y=0, z=0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bev > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=bev, segments=seg, affect='EDGES', profile=.5)
    bmesh.ops.translate(bm, vec=(x, y, z), verts=bm.verts)
    bm.normal_update()
    return bm


def boxp(mat, x, y, z, sx, sy, sz, bev=0.0, seg=1, tile=2.0):
    """a box as parts (centre x,y,z) - local frame"""
    return bm_parts(bm_box(sx, sy, sz, bev, seg, x, y, z), mat, tile)


def box(mat, x, y, z, sx, sy, sz, M=np.eye(4), bev=0.0, seg=1, tile=2.0, yaw=0.0):
    bake(boxp(mat, 0, 0, 0, sx, sy, sz, bev, seg, tile), M @ T(x, y, z, yaw), None)


def quads_parts(mat, quads, uvs):
    """quads: list of 4 corner (x,y,z); uvs: list of 4 (u,v). Flat normals."""
    P, N, UV, I = [], [], [], []
    for q, uv in zip(quads, uvs):
        a, b, c, d = [np.array(v, float) for v in q]
        n = np.cross(b - a, d - a)
        n = n / (np.linalg.norm(n) or 1)
        k = len(P)
        P += [a, b, c, d]
        N += [n] * 4
        UV += list(uv)
        I += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    if not P:
        return []
    return [(mat, np.array(P), np.array(N), np.array(UV, float), np.array(I))]


def lathe_parts(mat, prof, seg=12, tile=1.0):
    """profile [(r, y)] revolved about y"""
    P, N, UV, I = [], [], [], []
    L = [0.0]
    for i in range(1, len(prof)):
        L.append(L[-1] + hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
    for j in range(seg + 1):
        a = 2 * pi * j / seg
        for i, (r, y) in enumerate(prof):
            P.append((r * cos(a), y, r * sin(a)))
            i0, i1 = max(0, i - 1), min(len(prof) - 1, i + 1)
            dr, dy = prof[i1][0] - prof[i0][0], prof[i1][1] - prof[i0][1]
            nn = np.array([dy * cos(a), -dr, dy * sin(a)])
            N.append(nn / (np.linalg.norm(nn) or 1))
            UV.append((j / seg * 2 * pi * max(.2, r) / tile, L[i] / tile))
    m = len(prof)
    for j in range(seg):
        for i in range(m - 1):
            a0, b0 = j * m + i, (j + 1) * m + i
            I += [(a0, a0 + 1, b0 + 1), (a0, b0 + 1, b0)]
    return [(mat, np.array(P, float), np.array(N, float), np.array(UV, float), np.array(I))]


def text_parts(mat, s, size, depth=.06):
    cu = bpy.data.curves.new('ko_txt', 'FONT')
    cu.body = s
    cu.size = size
    cu.extrude = depth / 2
    cu.resolution_u = 3
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    o = bpy.data.objects.new('ko_txt', cu)
    SC.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    o.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    # Blender (x, y, z) -> game (x, z, -y): text faces +z (game)
    for v in bm.verts:
        x, y, z = v.co
        v.co = (x, y, z)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__('mathutils').Matrix.Rotation(0, 3, 'X'))
    bm.normal_update()
    return bm_parts(bm, mat, 1.0)

# ---------------- materials ----------------


def lin(rgb):
    return tuple((v / 255) ** 2.2 for v in rgb) + (1,)


MAT = {
    # towers (downtown kit)
    'kt_brick': dict(tex='kt_brick', nrm='kt_brick_n', rough=.85),
    'kt_sandbrick': dict(tex='kt_sandbrick', nrm='kt_brick_n', rough=.85),
    'kt_peachbrick': dict(tex='kt_sandbrick', nrm='kt_brick_n', tint=(255, 222, 204), rough=.85),
    'kt_render': dict(tex='kt_plaster', nrm='kt_plaster_n', tint=(255, 246, 232), rough=.8, nstr=.6),
    'kt_stonewall': dict(tex='kt_stone', nrm='kt_trim_n', tint=(246, 232, 210), rough=.75),
    'kt_stone': dict(tex='kt_stone', nrm='kt_trim_n', rough=.7),
    'kt_trim': dict(tex='kt_trim', nrm='kt_trim_n', rough=.7),
    'kt_trimdark': dict(tex='kt_trim', nrm='kt_trim_n', tint=(70, 74, 78), rough=.6),
    'kt_teal': dict(tex='kt_stone', nrm='kt_trim_n', tint=(40, 168, 172), rough=.45),
    'kt_terra': dict(tex='kt_stone', nrm='kt_trim_n', tint=(214, 112, 72), rough=.55),
    'kt_metal': dict(tex='kt_metal', nrm='kt_metal_n', rough=.6, metal=.1),
    'kt_metalw': dict(tex='kt_metal', nrm='kt_metal_n', tint=(255, 250, 240), rough=.55),
    'kt_concrete': dict(tex='kt_concrete', nrm='kt_concrete_n', rough=.85),
    'kt_plaster': dict(tex='kt_plaster', nrm='kt_plaster_n', tint=(250, 244, 234), rough=.7, nstr=.5),
    'kt_orn': dict(tex='kt_orn', nrm='kt_orn_n', rough=.6),
    'kt_glass': dict(rgb=(104, 146, 166), rough=.08, metal=.2, glass=1),
    'kt_soil': dict(rgb=(92, 64, 44), rough=.95),
    'kt_awnT': dict(tex='kt_plaster', tint=(30, 150, 150), rough=.75, nstr=.3),
    'kt_awnR': dict(tex='kt_plaster', tint=(206, 92, 64), rough=.75, nstr=.3),
    'kt_awnC': dict(tex='kt_plaster', tint=(250, 240, 220), rough=.75, nstr=.3),
    'kt_board': dict(rgb=(34, 44, 52), rough=.5),
    'kt_sign': dict(rgb=(255, 246, 226), emit=2.0, rough=.4),
    'kt_lobby': dict(rgb=(255, 214, 160), emit=.8, rough=.3),
    'kt_far': dict(tex='kt_far', rough=.8, nomip=0),
    # villas (medieval kit)
    'kt_vwall0': dict(tex='kt_villa', tint=(255, 250, 240), rough=.8),
    'kt_vwall1': dict(tex='kt_villa', tint=(255, 236, 212), rough=.8),
    'kt_vwall2': dict(tex='kt_villa', tint=(250, 226, 196), rough=.8),
    'kt_vwall3': dict(tex='kt_villa', tint=(255, 244, 222), rough=.8),
    'kt_tiles': dict(tex='kt_tiles', nrm='kt_tiles_n', rough=.6),
    'kt_wood': dict(tex='kt_wood', nrm='kt_wood_n', rough=.7),
    'kt_woodw': dict(tex='kt_woodp', nrm='kt_wood_n', tint=(255, 252, 246), rough=.6),
    'kt_shut0': dict(tex='kt_woodp', nrm='kt_wood_n', tint=(40, 150, 150), rough=.55),
    'kt_shut1': dict(tex='kt_woodp', nrm='kt_wood_n', tint=(196, 96, 62), rough=.55),
    'kt_shut2': dict(tex='kt_woodp', nrm='kt_wood_n', tint=(70, 120, 190), rough=.55),
    'kt_shut3': dict(tex='kt_woodp', nrm='kt_wood_n', tint=(96, 146, 84), rough=.55),
    'kt_rock': dict(tex='kt_rock', nrm='kt_rock_n', rough=.8),
    'kt_vglass': dict(rgb=(120, 160, 178), rough=.08, metal=.2, glass=1),
    # ground
    'kt_paving': dict(tex='kt_paving', nrm='kt_paving_n', rough=.85, nstr=.7),
    'kt_asphalt': dict(tex='kt_asphalt', rough=.92),
    'kt_grass': dict(tex='kt_grass', rough=.95),
    'kt_paint': dict(rgb=(240, 238, 230), rough=.7),
    'kt_paintY': dict(rgb=(240, 190, 60), rough=.7),
    'kt_kerb': dict(tex='kt_stone', nrm='kt_trim_n', tint=(236, 230, 220), rough=.75),
    # plants
    'nk_bark': dict(tex='nk_bark', nrm='nk_bark_n', rough=.9),
    'nk_leaves': dict(tex='nk_leaves', clip=1, rough=.8),
    'nk_bush': dict(tex='nk_bushleaves', clip=1, rough=.8),
    'nk_flowers': dict(tex='nk_flowers', clip=1, rough=.7),
    'nk_grass': dict(tex='nk_grass', clip=1, rough=.9),
    'nk_plants': dict(tex='nk_plants', clip=1, rough=.8),
    'kp_trunk': dict(tex='kp_trunk', rough=.85),
    'kp_frond': dict(tex='kp_frond', clip=1, rough=.7),
    # café / shelter
    'kt_fabricA': dict(tex='kt_plaster', tint=(230, 80, 70), rough=.8, nstr=.3),
    'kt_fabricB': dict(tex='kt_plaster', tint=(252, 246, 236), rough=.8, nstr=.3),
    'kt_bulb': dict(rgb=(255, 226, 170), emit=1.0, rough=.3),
    'kt_glassW': dict(rgb=(110, 150, 166), rough=.08, metal=.2, glass=1),
}
ROLES = ('wall', 'trim', 'accent', 'metal', 'band', 'awn', 'shut', 'vwall')
SCHEMES = [  # tower / block schemes: role -> material
    dict(wall='kt_brick', trim='kt_stone', accent='kt_teal', metal='kt_metalw', band='kt_plaster', awn='kt_awnT'),
    dict(wall='kt_sandbrick', trim='kt_stone', accent='kt_terra', metal='kt_metalw', band='kt_plaster', awn='kt_awnR'),
    dict(wall='kt_peachbrick', trim='kt_stone', accent='kt_teal', metal='kt_metalw', band='kt_plaster', awn='kt_awnT'),
    dict(wall='kt_render', trim='kt_trim', accent='kt_terra', metal='kt_metal', band='kt_stone', awn='kt_awnR'),
    dict(wall='kt_stonewall', trim='kt_trim', accent='kt_teal', metal='kt_metalw', band='kt_stone', awn='kt_awnT'),
]
for k in range(4):  # villa schemes 5..8: shutters
    SCHEMES.append(dict(wall='kt_vwall%d' % k, trim='kt_stone', accent='kt_terra', metal='kt_metal', band='kt_stone',
                        awn='kt_awnR', shut='kt_shut%d' % k, vwall='kt_vwall%d' % k))
for s in SCHEMES:
    s.setdefault('shut', 'kt_shut0')
    s.setdefault('vwall', 'kt_vwall0')


def _img(name):
    p = os.path.join(TEX, name + ('.png' if os.path.exists(os.path.join(TEX, name + '.png')) else '.jpg'))
    if not os.path.exists(p):
        return None
    return bpy.data.images.load(p, check_existing=True)


def bmat(name):
    """Blender material (textured, for the far-atlas renders and previews) with the game's spec as custom props"""
    sp = MAT.get(name) or {}
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bs.outputs[0], out.inputs[0])
    bs.inputs['Roughness'].default_value = sp.get('rough', .7)
    bs.inputs['Metallic'].default_value = sp.get('metal', 0.0)
    im = _img(sp['tex']) if sp.get('tex') else None
    tint = sp.get('tint')
    if im:
        it = nt.nodes.new('ShaderNodeTexImage')
        it.image = im
        col = it.outputs['Color']
        if sp.get('gray'):
            g = nt.nodes.new('ShaderNodeRGBToBW')
            nt.links.new(col, g.inputs[0])
            col = g.outputs[0]
        if tint:
            mx = nt.nodes.new('ShaderNodeMix')
            mx.data_type = 'RGBA'
            mx.blend_type = 'MULTIPLY'
            mx.inputs['Factor'].default_value = 1.0
            nt.links.new(col, mx.inputs[6])
            mx.inputs[7].default_value = lin(tint)
            col = mx.outputs[2]
        nt.links.new(col, bs.inputs['Base Color'])
        if sp.get('clip'):
            mt = nt.nodes.new('ShaderNodeMath')
            mt.operation = 'GREATER_THAN'
            mt.inputs[1].default_value = .5
            nt.links.new(it.outputs['Alpha'], mt.inputs[0])
            nt.links.new(mt.outputs[0], bs.inputs['Alpha'])
    else:
        bs.inputs['Base Color'].default_value = lin(sp.get('rgb', (200, 200, 200)))
    if sp.get('emit'):
        bs.inputs['Emission Color'].default_value = lin(sp.get('rgb', (255, 255, 255)))
        bs.inputs['Emission Strength'].default_value = sp['emit']
    for k in ('tex', 'nrm', 'clip', 'rough', 'metal', 'emit', 'gray', 'glass', 'nstr'):
        if k in sp:
            m[k] = sp[k]
    if tint:
        m['tint'] = '#%02x%02x%02x' % tint
    if 'rgb' in sp:
        m['rgb'] = '#%02x%02x%02x' % sp['rgb']
    return m


def get_mat(name):
    if name.startswith('role_'):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m['role'] = name[5:]
        return m
    if name in _BUILT:
        return bpy.data.materials[name]
    _BUILT.add(name)
    return bmat(name)


_BUILT = set()


# kit material -> ours (towers: by role)
TOWER = {'MI_RedBrick': 'role_wall', 'MI_RedBrick_Pale': 'role_wall', 'MI_Trim': 'role_trim', 'MI_Trim_Dark': 'kt_trimdark',
         'MI_Trim_Green': 'role_accent', 'MI_Trim_MetalConcrete': 'role_metal', 'MI_Glass': 'kt_glass', 'MI_Concrete': 'kt_concrete',
         'MI_Ornaments': 'kt_orn', 'MI_Dirt': 'kt_soil'}
LOBBYMAP = dict(TOWER, MI_Trim_MetalConcrete='kt_trimdark')
NATURE = {'Bark_NormalTree': 'nk_bark', 'Leaves_NormalTree': 'nk_leaves', 'Leaves_TwistedTree': 'nk_bush',
          'Flowers': 'nk_flowers', 'Grass': 'nk_grass', 'Leaves': 'nk_plants', 'Leaves_Pine': 'nk_leaves'}
VILLA = {'MI_WoodTrim': 'kt_woodw', 'MI_WoodTrim_Wear': 'role_shut', 'MI_WindowGlass': 'kt_vglass', 'MI_RockTrim': 'kt_rock',
         'MI_Plaster': 'role_vwall', 'MI_Brick': 'kt_stone', 'MI_MetalOrnaments': 'kt_metal'}

# ---------------- prototypes ----------------
# R: near distance (m) inside which the module is drawn; far: a cheaper proto drawn beyond (up to Rf), else nothing.


def P_kit(name, src, mapping, near=78, far=None, Rf=0, shadow=True, M=np.eye(4)):
    if name in PROTO:
        return name
    proto_add(name, src, M, mapping)
    PDEF[name] = dict(near=near, far=far, Rf=Rf, shadow=shadow)
    return name


def P_parts(name, parts=None, near=78, far=None, Rf=0, shadow=True):
    if name in PROTO:
        return name
    proto_add(name, parts, np.eye(4), None)
    PDEF[name] = dict(near=near, far=far, Rf=Rf, shadow=shadow)
    return name


# tower modules (2 m x 3 m, wall face at local z ~ 0..0.09, outward +z)
P_kit('tw_win', K('Brick_Window_Square_Single'), TOWER)
P_kit('tw_plain', K('Brick_Plain_3'), TOWER)
P_kit('tw_inset', K('Brick_Inset_Window'), TOWER)
PDEF['tw_inset']['lo'] = 'tw_bay'  # phones: the plain bay instead of the deep inset window
P_kit('tw_trimwin', K('Brick_Window_Trim_Single'), TOWER)
P_kit('tw_shop', K('Trim_FirstFloor_Window_001'), TOWER)
P_kit('tw_shopm', K('Metal_FirstFloor_Window'), TOWER)
P_kit('tw_shopwall', K('Trim_FirstFloor_Wall'), TOWER)
P_kit('tw_door', K('DoorFrame_Metal_Single'), TOWER)
P_kit('tw_lobby', K('Metal_FullWindow'), LOBBYMAP)
P_kit('tw_lobbydoor', K('DoorFrame_Metal_Single'), LOBBYMAP)
P_kit('tw_corn', K('Cornice_Trim_Center'), {'MI_Trim': 'role_trim'})
P_kit('tw_cornm', K('Cornice_Metal_Center'), {'MI_Trim_MetalConcrete': 'role_metal'})
P_kit('tw_ac', K('Prop_ACUnit'), {'MI_Ornaments': 'kt_orn'}, near=70)
P_kit('bollard', K('Prop_Bollard'), {'MI_Trim_MetalConcrete': 'kt_trimdark'}, near=55, shadow=False)
P_kit('column', K('Trim_Column_Bottom'), {'MI_Trim': 'kt_stone'})
P_kit('column_t', K('Trim_Column_Top'), {'MI_Trim': 'kt_stone'})
# floor band: a 2 m piece, 0.22 high, 0.25 deep (role band)
P_parts('band', boxp('role_band', 0, .11, .125, 2.04, .22, .25, tile=2.0))
# a whole 4 m tower bay (window + plain wall + the floor band under it) = one instance; with a balcony: tw_bayb
_bay = list(_xf(K('Brick_Window_Square_Single'), T(-1, 0, 0), TOWER)) + list(_xf(K('Brick_Plain_3'), T(1, 0, 0), TOWER)) + \
    boxp('role_band', 0, 0, .125, 4.04, .22, .25, tile=2.0)
P_parts('tw_bay', _bay)
# balcony (4 m bay): slab, solid front parapet in the accent colour, metal top rail, side panels
_b = []
_b += boxp('role_trim', 0, .1, .75, 3.6, .2, 1.5, bev=.03)
_b += boxp('role_accent', 0, .62, 1.44, 3.6, .84, .1, bev=.02)
_b += boxp('role_accent', -1.75, .62, .78, .1, .84, 1.36)
_b += boxp('role_accent', 1.75, .62, .78, .1, .84, 1.36)
_b += boxp('kt_metalw', 0, 1.1, 1.44, 3.66, .06, .14, bev=.02)
P_parts('balc', _b)
P_parts('tw_bayb', _bay + [(m, P + np.array([0, .02, 0]), N, U, I) for m, P, N, U, I in _b])
_c4 = list(_xf(K('Cornice_Trim_Center'), T(-1, 0, 0), {'MI_Trim': 'role_trim'})) + list(_xf(K('Cornice_Trim_Center'), T(1, 0, 0), {'MI_Trim': 'role_trim'}))
P_parts('tw_corn4', _c4)
_m4 = list(_xf(K('Cornice_Metal_Center'), T(-1, 0, 0), {'MI_Trim_MetalConcrete': 'role_metal'})) + list(_xf(K('Cornice_Metal_Center'), T(1, 0, 0), {'MI_Trim_MetalConcrete': 'role_metal'}))
P_parts('tw_cornm4', _m4)
# awning over a 2 m shop bay: sloped striped canvas with a scalloped valance (accent / cream)


def awning_parts(w=2.0, d=1.5, h=.55, n=4):
    out = []
    for j in range(n):
        x0, x1 = -w / 2 + w * j / n, -w / 2 + w * (j + 1) / n
        m = 'role_awn' if j % 2 == 0 else 'kt_awnC'
        q = [(x0, 0, 0), (x1, 0, 0), (x1, -h, d), (x0, -h, d)]
        out += quads_parts(m, [q, q[::-1]], [[(0, 0), (1, 0), (1, 1), (0, 1)]] * 2)
        V = [(x0, -h, d), (x1, -h, d)]
        bm = bmesh.new()
        vs = [bm.verts.new(V[0]), bm.verts.new(V[1])]
        for q2 in range(1, 4):
            t = q2 / 4
            vs.append(bm.verts.new((x1 - (x1 - x0) * t, -h - .22 * sin(pi * t), d)))
        bm.faces.new(vs)
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.02)
        bm.normal_update()
        out += bm_parts(bm, m, 1.0)
    return out


P_parts('awning', awning_parts())
# villa window (medieval): white wood frame + glass + open shutters (role shut); the plaster comes from the wall shell.
# The kit's wall face is at z=0.09: moved so it sits on our wall face (z=0)
P_kit('v_win', KM('Window_Wide_Flat1'), VILLA, near=55, M=T(0, 0, -.09))
P_kit('v_shut', KM('WindowShutters_Wide_Flat_Open'), VILLA, near=60, M=T(0, 0, -.09))
P_parts('v_wins', near=55, parts=list(_xf(KM('Window_Wide_Flat1'), T(0, 0, -.09), VILLA)) + list(_xf(KM('WindowShutters_Wide_Flat_Open'), T(0, 0, -.09), VILLA)))
P_kit('v_door', KM('Door_1_Flat'), {'MI_WoodTrim': 'role_shut', 'MI_WindowGlass': 'kt_vglass'}, near=55, M=T(-.51, 0, .02))
_df = []
_df += boxp('kt_stone', -.68, 1.15, .06, .22, 2.3, .14)
_df += boxp('kt_stone', .68, 1.15, .06, .22, 2.3, .14)
_df += boxp('kt_stone', 0, 2.38, .08, 1.62, .26, .18, bev=.03)
_df += boxp('kt_stone', 0, .08, .45, 1.8, .16, .9, bev=.03)       # step
_df += boxp('role_shut', 0, 2.75, .55, 2.0, .08, 1.1, bev=.02)      # little canopy
P_parts('v_doorframe', _df, near=55)
# trees / bushes / flowers / grass (nature kit) with sparse far versions (every 3rd leaf card)


def sparse(parts, keep=3, grow=1.25):
    out = []
    for mn, P, N, UV, I in parts:
        if mn not in ('Leaves_NormalTree', 'Leaves_TwistedTree', 'Leaves_Pine'):
            # trunk: keep only big triangles' share (drop every other) -> cheap
            out.append((mn, P, N, UV, I))
            continue
        # connected components of the leaf cards
        par = list(range(len(P)))

        def f(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        for t in I:
            a, b, c = f(t[0]), f(t[1]), f(t[2])
            par[b] = a
            par[c] = a
        comp = np.array([f(i) for i in range(len(P))])
        ids = {c: k for k, c in enumerate(sorted(set(comp.tolist())))}
        keepc = np.array([ids[c] % keep == 0 for c in comp[I[:, 0]]])
        I2 = I[keepc]
        # grow each kept card about its own centre so the canopy stays full
        P2 = P.copy()
        for c in set(comp[I2.ravel()].tolist()):
            sel = comp == c
            ctr = P[sel].mean(0)
            P2[sel] = ctr + (P[sel] - ctr) * grow
        out.append((mn, P2, N, UV, I2))
    return out


SKILLS = ROOT + '/tools/blender-skills/skills'


def skill_decimate(parts, ratio):
    """far-LOD geometry through the blender-skills make_lods tool (Decimate collapse): parts -> temp mesh -> LOD1 -> parts"""
    import sys
    sp = SKILLS + '/blender-game-optimization/scripts'
    if not os.path.isdir(sp):
        return parts
    if sp not in sys.path:
        sys.path.insert(0, sp)
    import make_lods
    out = []
    for mn, P, N, UV, I in parts:
        b = Bucket()
        b.push(P, N, UV, I)
        o = mk_obj('ko_dec_tmp', b, 'kt_plaster', None)
        OBJS.remove(o)
        try:
            make_lods.run(objects=[o.name], mode='collapse', ratios=[ratio])
            lod = bpy.data.objects.get(o.name + '_LOD1')
            me = lod.data
            me.calc_loop_triangles() if hasattr(me, 'calc_loop_triangles') else None
            uvl = me.uv_layers.active.data
            P2, N2, U2, I2 = [], [], [], []
            for t in me.loop_triangles:
                k = len(P2)
                for li in t.loops:
                    v = me.vertices[me.loops[li].vertex_index].co
                    P2.append((v.x, v.z, -v.y))
                    n = me.corner_normals[li].vector if hasattr(me, 'corner_normals') else me.loops[li].normal
                    N2.append((n.x, n.z, -n.y))
                    u = uvl[li].uv
                    U2.append((u.x, 1 - u.y))
                I2.append((k, k + 1, k + 2))
            out.append((mn, np.array(P2, float), np.array(N2, float), np.array(U2, float), np.array(I2)))
            bpy.data.objects.remove(lod, do_unlink=True)
        except Exception as ex:
            STATS['decimate_err'] = str(ex)[:200]
            out.append((mn, P, N, UV, I))
        bpy.data.objects.remove(o, do_unlink=True)
    return out


def tree_far(parts):
    sp = sparse(parts, 6, 1.7)
    bark = [p for p in sp if p[0] == 'Bark_NormalTree']
    rest = [p for p in sp if p[0] != 'Bark_NormalTree']
    return skill_decimate(bark, .2) + rest


for k in ('CommonTree_3', 'CommonTree_4', 'CommonTree_5'):
    nm = 'tree' + k[-1]
    P_kit(nm + 'f', tree_far(NK(k)), NATURE, near=200)
    P_kit(nm, NK(k), NATURE, near=34, far=nm + 'f', Rf=150)
P_kit('bush', NK('Bush_Common'), NATURE, near=55, shadow=False)
P_kit('bushf', NK('Bush_Common_Flowers'), NATURE, near=55, shadow=False)
P_kit('flowers', NK('Flower_3_Group'), NATURE, near=40, shadow=False)
P_kit('flowers4', NK('Flower_4_Group'), NATURE, near=40, shadow=False)
P_kit('grass', NK('Grass_Common_Short'), NATURE, near=35, shadow=False)
P_kit('grassw', NK('Grass_Wispy_Short'), NATURE, near=35, shadow=False)
P_kit('fern', NK('Fern_1'), NATURE, near=40, shadow=False)


# date palm (own): tapered trunk with leaf-base texture, 12 arched fronds (alpha cards), a few dates
def palm_parts(H=7.0, nf=12, segs=6, tseg=7, rings=8):
    out = []
    prof = []
    for i in range(rings + 1):
        t = i / rings
        prof.append((.24 - .07 * t + .03 * (1 - t) ** 6, H * t))
    out += lathe_parts('kp_trunk', prof, seg=tseg, tile=1.0)
    out += lathe_parts('kp_trunk', [(.17, H - .02), (.28, H + .15), (.2, H + .45), (0, H + .55)], seg=tseg, tile=.6)
    P, N, UV, I = [], [], [], []
    for k in range(nf):
        a = k / nf * 2 * pi + (.25 if k % 2 else 0)
        L = 3.4 if k % 2 else 3.0
        lift = .55 if k % 2 else .25
        da = np.array([cos(a), 0, sin(a)])
        side = np.array([-sin(a), 0, cos(a)])
        base = len(P)
        for s in range(segs + 1):
            t = s / segs
            r = L * t
            y = H + .35 + lift * 2.2 * t - (1.9 + lift) * t * t
            c = np.array([0, y, 0]) + da * r
            w = .62 * sin(pi * min(1, t * 1.05 + .08)) + .05
            # fronds fold into a slight V
            for sd in (-1, 1):
                p = c + side * sd * w + np.array([0, .14 * w, 0])
                P.append(p)
                N.append((0, 1, 0))
                UV.append((.5 + .5 * sd, 1 - t))
        for s in range(segs):
            a0 = base + s * 2
            I += [(a0, a0 + 1, a0 + 3), (a0, a0 + 3, a0 + 2)]
    out.append(('kp_frond', np.array(P, float), np.array(N, float), np.array(UV, float), np.array(I)))
    out += [(m, P2 + np.array([0, H - .1, 0]), N2, U2, I2) for (m, P2, N2, U2, I2) in
            bm_parts(bm_box(.5, .4, .5, .1, 1), 'kt_terra', 1.0)][:0]
    return out


P_parts('palmf', palm_parts(nf=8, segs=3, tseg=5, rings=3), near=400)
P_parts('palm', palm_parts(), near=70, far='palmf', Rf=400)

# ---------------- the place ----------------
D = json.load(open(os.path.join(KITD, 'nb_dump', 'dubai_oasis.json')))
C = D['city']
CR = D['crafted']['CR']
CAFE = D['crafted']['cafe']
SP = C['spawn']


def _segd(px, pz, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dz * dz or 1
    t = max(0, min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / L2))
    return hypot(px - a[0] - dx * t, pz - a[1] - dz * t)


def road_dist(x, z):
    d = 1e9
    for rl in C['roadLines']:
        P = rl['p']
        for i in range(len(P) - 1):
            d = min(d, _segd(x, z, P[i], P[i + 1]) - rl['w'] / 2)
    return d


def foot_dist(x, z):
    d = 1e9
    for P in C['footLines']:
        for i in range(len(P) - 1):
            d = min(d, _segd(x, z, P[i], P[i + 1]))
    return d


def in_poly(x, z, r):
    ins = False
    j = len(r) - 1
    for i in range(len(r)):
        a, b = r[i], r[j]
        if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]:
            ins = not ins
        j = i
    return ins


def in_polys(x, z, rings):
    """even-odd over all rings (outer ring + holes)"""
    k = 0
    for r in rings:
        if in_poly(x, z, r):
            k += 1
    return k % 2 == 1


RBB = [(min(q[0] for q in p[0]), min(q[1] for q in p[0]), max(q[0] for q in p[0]), max(q[1] for q in p[0])) for p in C['roads']]


def in_road(x, z):
    return any(bb[0] <= x <= bb[2] and bb[1] <= z <= bb[3] and in_polys(x, z, p) for bb, p in zip(RBB, C['roads']))


SOLIDS = [s[1] for s in D['solids']]
SBB = [(min(p[0] for p in r), min(p[1] for p in r), max(p[0] for p in r), max(p[1] for p in r)) for r in SOLIDS]


def in_solid(x, z, pad=0.0):
    for (x0, z0, x1, z1), r in zip(SBB, SOLIDS):
        if x0 - pad < x < x1 + pad and z0 - pad < z < z1 + pad:
            if in_poly(x, z, r):
                return True
            if pad > 0 and min(_segd(x, z, r[i - 1], r[i]) for i in range(len(r))) < pad:
                return True
    return False


def tw(o, lx, lz):
    return (o['x'] + lx * cos(o['rot']) + lz * sin(o['rot']), o['z'] - lx * sin(o['rot']) + lz * cos(o['rot']))


def area2(r):
    return sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r)))


def edges_out(ring):
    cx = sum(p[0] for p in ring) / len(ring)
    cz = sum(p[1] for p in ring) / len(ring)
    ccw = area2(ring) > 0
    out = []
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = hypot(dx, dz)
        if L < 1e-3:
            continue
        u = (dx / L, dz / L)
        n = (-u[1], u[0])
        if (ccw and True) or True:
            # outward test against the polygon itself (works for concave rings)
            mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if in_poly(mx + n[0] * .2, mz + n[1] * .2, ring):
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


def hsh(*a):
    h = 0
    for v in a:
        h = (h * 1000003 + int(v * 7919)) & 0xffffffff
    return ((h * 2654435761) & 0xffffffff) / 4294967296.0


def front_edge(E):
    best, bi = 1e9, 0
    for i, (a, b, L, u, n) in enumerate(E):
        if L < 3:
            continue
        d = road_dist((a[0] + b[0]) / 2 + n[0] * 3, (a[1] + b[1]) / 2 + n[1] * 3)
        if d < best:
            best, bi = d, i
    return bi

# ---------- far shells: a prism split into bay x floor quads, mapped into an atlas cell ----------
# kt_far.jpg: 4 x 4 cells; cell (col,row): row 0..4 = scheme 0..4, col 0 = floor bay (4 m x 3 m), col 1 = shop bay
# (scheme 0..4 in rows 0..3 + col 2 row 0..? see FARCELL); every cell holds one bay, 1 px gutter inset.
FARCELL = {}
for s in range(5):
    FARCELL[(s, 'floor')] = (s % 4 * 1, 0) if False else None
_cells = [(s, k) for s in range(5) for k in ('floor', 'shop')]
for i, key in enumerate(_cells):
    FARCELL[key] = (i % 4, i // 4)


def cell_uv(key, fu0, fu1, fv0, fv1):
    c, r = FARCELL[key]
    g = 2.0 / 1024
    u0 = c / 4 + g + (1 / 4 - 2 * g) * fu0
    u1 = c / 4 + g + (1 / 4 - 2 * g) * fu1
    # glTF v runs down from the image top: the cell spans r/4 .. (r+1)/4; the wall's bottom (fv=0) is the cell's bottom
    v0 = (r + 1) / 4 - g - (1 / 4 - 2 * g) * fv0
    v1 = (r + 1) / 4 - g - (1 / 4 - 2 * g) * fv1
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def far_shell(E, rows, inset=.3, mat='kt_far', M=np.eye(4)):
    """rows: [(y0, y1, key|None, nbays per edge fn)] - each edge split into its bays (as the modules are)"""
    quads, uvs = [], []
    for a, b, L, u, n, nb in E:
        ax, az = a[0] - n[0] * inset, a[1] - n[1] * inset
        for (y0, y1, key) in rows:
            for k in range(nb):
                s0, s1 = L * k / nb, L * (k + 1) / nb
                p0 = (ax + u[0] * s0, y0, az + u[1] * s0)
                p1 = (ax + u[0] * s1, y0, az + u[1] * s1)
                q = [p0, p1, (p1[0], y1, p1[2]), (p0[0], y1, p0[2])]
                quads.append(q)
                uvs.append(cell_uv(key, 0, 1, 0, 1) if key else [(.001, .001)] * 4)
    bake(quads_parts(mat, quads, uvs), M, None)


def roof_cap(ring, y, mat='kt_concrete', M=np.eye(4)):
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for x, z in ring]
    try:
        f = bm.faces.new(vs)
    except Exception:
        bm.free()
        return
    bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    bm.normal_update()
    for f in bm.faces:
        if f.normal.y < 0:
            f.normal_flip()
    bm.normal_update()
    bake(bm_parts(bm, mat, 4.0), M, None)


def parapet(ring, y, h, t, mat, M=np.eye(4)):
    for a, b, L, u, n in edges_out(ring):
        cx = (a[0] + b[0]) / 2 - n[0] * t / 2
        cz = (a[1] + b[1]) / 2 - n[1] * t / 2
        bake(boxp(mat, 0, 0, 0, L + t, h, t, tile=2.0), M @ T(cx, y + h / 2, cz, yaw_of(u)), None)


STATS = {}


def stat(k):
    t = sum(b.tris() for b in BAKE.values())
    STATS[k + '_bake'] = t - STATS.get('_lastb', 0)
    STATS['_lastb'] = t
    n = sum(len(v) for v in INST.values())
    STATS[k + '_inst'] = n - STATS.get('_lasti', 0)
    STATS['_lasti'] = n


# ============ 1. towers and blocks ============
def tower(ring, H, scheme, gid, M=np.eye(4), seed=0, balconies=False, shopfront=True, podium=4.2, lobby_edge=None):
    E = edges_out(ring)
    fe = front_edge(E)
    top = H - .7
    nf = max(1, int(round((top - podium) / 3.2)))
    fh = (top - podium) / nf
    far_edges = []
    for ei, (a, b, L, u, n) in enumerate(E):
        gP = fgroup(a, b, n, 0, podium + .5, M)
        gF = lambda f: fgroup(a, b, n, podium + (f // CHUNK) * CHUNK * fh, podium + min(nf, (f // CHUNK + 1) * CHUNK) * fh + 1.2, M)
        if L < 3.2:  # short (rounded-corner) edges: plain walls / plain shop wall
            inst('tw_shopwall', wallM(a, u, n, L / 2, 0, L / 2 * 1.03, podium / 3), gP, scheme)
            for f in range(nf):
                inst('tw_plain', wallM(a, u, n, L / 2, podium + f * fh, L / 2 * 1.03, fh / 3), gF(f), scheme)
            far_edges.append((a, b, L, u, n, 1))
            continue
        nb = max(1, int(round(L / 4.0)))
        sx = L / (nb * 4.0)
        far_edges.append((a, b, L, u, n, nb))
        isf = ei == fe
        for k in range(nb):
            s0 = k * 4 * sx
            mid = k == nb // 2
            # ground floor
            if isf and shopfront:
                for j in range(2):
                    inst('tw_door' if (mid and j == 0) else 'tw_shop', wallM(a, u, n, s0 + (j + .5) * 2 * sx, 0, sx, podium / 3), gP, scheme)
                    if not (mid and j == 0):
                        inst('awning', wallM(a, u, n, s0 + (j + .5) * 2 * sx, podium - .55, sx, 1, 1), gP, scheme)
            else:
                for j in range(2):
                    nm = 'tw_door' if (mid and j == 0) else ('tw_shopm' if (k + j) % 2 else 'tw_shopwall')
                    inst(nm, wallM(a, u, n, s0 + (j + .5) * 2 * sx, 0, sx, podium / 3), gP, scheme)
            # floors: one 4 m bay per floor (window, plain wall, the band under it; some with a balcony)
            for f in range(nf):
                y = podium + f * fh
                lit = 1 if hsh(f, k, ei, seed) < .32 else 0
                bal = balconies and L > 11 and (k % 2 == (f % 2 if seed % 2 else 0))
                inst('tw_bayb' if bal else 'tw_bay', wallM(a, u, n, s0 + 2 * sx, y, sx, fh / 3), gF(f), scheme, lit)
            inst('tw_cornm4', wallM(a, u, n, s0 + 2 * sx, podium - .45, sx * 1.02, .8), gP, scheme)
            inst('tw_corn4', wallM(a, u, n, s0 + 2 * sx, top, sx * 1.02, 1.0), gF(nf - 1), scheme)
    # far shell (always drawn; 0.3 m behind the module wall face) + roof
    far_shell(far_edges, [(0, podium, (scheme, 'shop'))] + [(podium + f * fh, podium + (f + 1) * fh, (scheme, 'floor')) for f in range(nf)] +
              [(top, H, None)], M=M)
    roof_cap(ring, H - .05, M=M)
    parapet(ring, H - .05, .5, .25, SCHEMES[scheme]['trim'], M=M)
    # rooftop AC units
    rnd = random.Random(seed)
    xs = [p[0] for p in ring]
    zs = [p[1] for p in ring]
    cx, cz = sum(xs) / len(xs), sum(zs) / len(zs)
    for k in range(min(8, int(abs(area2(ring)) / 2 / 120))):
        x = cx + rnd.uniform(-.3, .3) * (max(xs) - min(xs))
        z = cz + rnd.uniform(-.3, .3) * (max(zs) - min(zs))
        if in_poly(x, z, ring):
            inst('tw_ac', M @ T(x, H - .05, z, rnd.choice((0, pi / 2)), 1.6, 1.6, 1.6), gid, scheme)


def corner_fins(ring, y0, y1, mat, M=np.eye(4), w=.9):
    E = edges_out(ring)
    for i, (a, b, L, u, n) in enumerate(E):
        p = (a[0] - n[0] * .1, a[1] - n[1] * .1)
        bake(boxp(mat, 0, 0, 0, w, y1 - y0, w, bev=.08, tile=2.0), M @ T(p[0], (y0 + y1) / 2, p[1], yaw_of(u)), None)


VILLAS = []
for bi, b in enumerate(C['buildings']):
    r = [tuple(p) for p in b['p'][0]]
    if len(r) < 3:
        continue
    A = abs(area2(r)) / 2
    isv = b['h'] <= 11 and A < 400
    if isv:
        VILLAS.append((bi, r, b['h']))
        continue
    H = b['h']
    gid = group(r, H)
    if b['n'] == 'Binghatti Diamonds':
        sch = 1
    else:
        sch = [0, 1, 3, 4, 0, 3, 1][bi % 7]
    if H <= 12:  # low blocks (the co-op, the two big low halls): two floors, shopfronts all round
        tower(r, H, sch, gid, seed=bi, podium=4.2, balconies=False)
    else:
        tower(r, H, sch, gid, seed=bi, balconies=(bi % 3 != 0) and b['n'] != 'Binghatti Diamonds')
        if bi % 4 == 1:
            corner_fins(r, 4.2, H - .7, SCHEMES[sch]['accent'])
stat('towers')

# ============ 2. villas: render walls (villa atlas), 3D windows + shutters + door, hip tile roofs, garden walls ============
VW = 3.0   # villa floor height
VF = 2     # floors


def hip_roof(rect_c, W, Dd, yaw, y0, pitch=.5, over=.55, M=np.eye(4)):
    """rectangle centred at rect_c (game x,z), local x along W, z along Dd; tile faces + ridge/hip caps + fascia"""
    Fr = T(rect_c[0], y0, rect_c[1], yaw)
    w, d = W / 2 + over, Dd / 2 + over
    h = min(w, d) * pitch
    if w >= d:
        r0, r1 = (-(w - d), h, 0), ((w - d), h, 0)
    else:
        r0, r1 = (0, h, -(d - w)), (0, h, (d - w))
    c = [(-w, 0, -d), (w, 0, -d), (w, 0, d), (-w, 0, d)]
    faces = []
    if w >= d:
        faces = [[c[3], c[2], r1, r0], [c[1], c[0], r0, r1], [c[0], c[3], r0], [c[2], c[1], r1]]
    else:
        faces = [[c[2], c[1], r1, r0], [c[0], c[3], r0, r1], [c[3], c[2], r0], [c[1], c[0], r1]]
    P, N, UV, I = [], [], [], []
    for f in faces:
        A = np.array(f[0], float)
        B = np.array(f[1], float)
        e = (B - A) / np.linalg.norm(B - A)
        nn = np.cross(np.array(f[1], float) - A, np.array(f[-1], float) - A)
        nn = nn / np.linalg.norm(nn)
        if nn[1] < 0:
            nn = -nn
        up = np.cross(nn, e)
        k = len(P)
        for v in f:
            v = np.array(v, float)
            P.append(v)
            N.append(nn)
            UV.append((np.dot(v - A, e) / 1.9, -np.dot(v - A, up) / 1.9))
        if len(f) == 4:
            I += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        else:
            I += [(k, k + 1, k + 2)]
    I = np.array(I)
    # make every face wind counter-clockwise seen from its normal
    P = np.array(P)
    N = np.array(N)
    for t in range(len(I)):
        a, b, cc = P[I[t]]
        if np.dot(np.cross(b - a, cc - a), N[I[t][0]]) < 0:
            I[t] = I[t][::-1]
    bake([('kt_tiles', P, N, np.array(UV), I)], M @ Fr, None)
    # ridge + hip caps (half-round tiles: a thin rounded bar)
    caps = [(r0, r1)] + [(cc, r0 if (i in (0, 3)) else r1) for i, cc in enumerate(c)]
    if w >= d:
        caps = [(r0, r1), (c[0], r0), (c[3], r0), (c[1], r1), (c[2], r1)]
    else:
        caps = [(r0, r1), (c[0], r0), (c[1], r0), (c[2], r1), (c[3], r1)]
    for a, b in caps:
        a = np.array(a, float)
        b = np.array(b, float)
        L = np.linalg.norm(b - a)
        if L < .05:
            continue
        mid = (a + b) / 2
        dv = (b - a) / L
        yaw2 = atan2(-dv[2], dv[0])
        pit = math.asin(max(-1, min(1, dv[1])))
        Mc = Fr @ T(mid[0], mid[1] + .06, mid[2], yaw2) @ _rotz(pit)
        bake(bm_parts(_capbar(L), 'kt_tiles', 1.0), M @ Mc, None)
    # fascia + soffit band (white painted wood) round the eaves
    for (a, b) in ((c[0], c[1]), (c[1], c[2]), (c[2], c[3]), (c[3], c[0])):
        a = np.array(a, float)
        b = np.array(b, float)
        L = np.linalg.norm(b - a)
        mid = (a + b) / 2
        dv = (b - a) / L
        bake(boxp('kt_woodw', 0, 0, 0, L + .1, .22, .08, tile=1.5), M @ Fr @ T(mid[0], -.08, mid[2], atan2(-dv[2], dv[0])), None)
    bake(quads_parts('kt_woodw', [[(c[0][0], -.18, c[0][2]), (c[3][0], -.18, c[3][2]), (c[2][0], -.18, c[2][2]), (c[1][0], -.18, c[1][2])]],
                     [[(0, 0), (0, 1), (1, 1), (1, 0)]]), M @ Fr, None)


def _rotz(a):
    M = np.eye(4)
    M[0, 0], M[0, 1], M[1, 0], M[1, 1] = cos(a), -sin(a), sin(a), cos(a)
    return M


def _capbar(L):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=4, radius1=.13, radius2=.13, depth=L)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__('mathutils').Matrix.Rotation(pi / 2, 3, 'Y'))
    bm.normal_update()
    return bm


def obb(r):
    """oriented rectangle of a 4-point ring: centre, W along u, D along n, yaw"""
    E = [(r[i], r[(i + 1) % len(r)]) for i in range(len(r))]
    a, b = max(E, key=lambda e: hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]))
    L = hypot(b[0] - a[0], b[1] - a[1])
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    n = (-u[1], u[0])
    pu = [(p[0] * u[0] + p[1] * u[1]) for p in r]
    pn = [(p[0] * n[0] + p[1] * n[1]) for p in r]
    cu, cn = (min(pu) + max(pu)) / 2, (min(pn) + max(pn)) / 2
    c = (u[0] * cu + n[0] * cn, u[1] * cu + n[1] * cn)
    return c, max(pu) - min(pu), max(pn) - min(pn), yaw_of(u)


VCELL = {'win': 0, 'door': 1}


def villa_uv(kind):
    u0 = .5 * VCELL[kind] + 1 / 1024
    u1 = u0 + .5 - 2 / 1024
    return [(u0, 1), (u1, 1), (u1, 0), (u0, 0)]


GARDEN = []
for vi, (bi, r, Hb) in enumerate(VILLAS):
    sch = 5 + (bi * 7) % 4
    vwall = SCHEMES[sch]['vwall']
    gid = group(r, Hb, 'v', pad=3)
    E = edges_out(r)
    fe = front_edge(E)
    quads, uvs = [], []
    for ei, (a, b, L, u, n) in enumerate(E):
        nb = max(1, int(round(L / 3.0)))
        bw = L / nb
        for f in range(VF):
            y0 = .15 + f * VW
            for k in range(nb):
                s0 = k * bw
                isdoor = (ei == fe and f == 0 and k == nb // 2)
                p0 = (a[0] + u[0] * s0, y0, a[1] + u[1] * s0)
                p1 = (a[0] + u[0] * (s0 + bw), y0, a[1] + u[1] * (s0 + bw))
                quads.append([p0, p1, (p1[0], y0 + VW, p1[2]), (p0[0], y0 + VW, p0[2])])
                uvs.append(villa_uv('door' if isdoor else 'win'))
                sm = s0 + bw / 2
                ws = bw / 3.0  # the atlas window is drawn for a 3 m bay: scale the 3D window with the bay
                gV = fgroup(a, b, n, 0, VF * VW + .5)
                if isdoor:
                    inst('v_door', wallM(a, u, n, sm, y0, 1, 1), gV, sch)
                    inst('v_doorframe', wallM(a, u, n, sm, y0, 1, 1), gV, sch)
                else:
                    inst('v_wins' if hsh(bi, ei, k, f) < .7 else 'v_win', wallM(a, u, n, sm, y0 - .2, ws, 1), gV, sch)
        # plinth and the stone string course between the floors
        bake(boxp('kt_rock', 0, 0, 0, L + .3, .3, .2, tile=1.0), T((a[0] + b[0]) / 2 + n[0] * .05, .15, (a[1] + b[1]) / 2 + n[1] * .05, yaw_of(u)), None)
        bake(boxp('kt_stone', 0, 0, 0, L + .12, .18, .14, tile=2.0), T((a[0] + b[0]) / 2 + n[0] * .04, VW + .15, (a[1] + b[1]) / 2 + n[1] * .04, yaw_of(u)), None)
    bake(quads_parts(vwall, quads, uvs), np.eye(4), None)
    ytop = VF * VW + .15
    if len(r) == 4:
        c, Wr, Dr, yw = obb(r)
        hip_roof(c, Wr, Dr, yw, ytop, pitch=.55)
    else:  # flat roof with a parapet (the few odd footprints)
        roof_cap(r, ytop, 'kt_concrete')
        parapet(r, ytop, .7, .2, vwall)
    GARDEN.append((bi, r, gid, sch, fe, E))
stat('villas')

# garden walls (low rendered walls with a stone coping, a gate gap on the street side), shrubs and a small tree


def seg_clear(p, q, me_ring):
    for t in np.linspace(0, 1, max(2, int(hypot(q[0] - p[0], q[1] - p[1]) / 1.5) + 1)):
        x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        if road_dist(x, z) < 1.2 or foot_dist(x, z) < 1.6 or in_road(x, z):
            return False
        if in_solid(x, z, .8):
            return False
    return True


nwall = 0
for bi, r, gid, sch, fe, E in GARDEN:
    off = 2.2
    vwall = SCHEMES[sch]['vwall']
    for ei, (a, b, L, u, n) in enumerate(E):
        p = (a[0] + n[0] * off - u[0] * off, a[1] + n[1] * off - u[1] * off)
        q = (b[0] + n[0] * off + u[0] * off, b[1] + n[1] * off + u[1] * off)
        LL = hypot(q[0] - p[0], q[1] - p[1])
        segs = [(0, LL)]
        if ei == fe:  # gate gap in the middle
            segs = [(0, LL / 2 - 1.6), (LL / 2 + 1.6, LL)]
        for s0, s1 in segs:
            if s1 - s0 < 1:
                continue
            P0 = (p[0] + u[0] * s0, p[1] + u[1] * s0)
            P1 = (p[0] + u[0] * s1, p[1] + u[1] * s1)
            if not seg_clear(P0, P1, r):
                continue
            mx, mz = (P0[0] + P1[0]) / 2, (P0[1] + P1[1]) / 2
            bake(boxp('kt_render', 0, 0, 0, s1 - s0, .95, .22, tile=2.0), T(mx, .475, mz, yaw_of(u)), None)
            bake(boxp('kt_stone', 0, 0, 0, s1 - s0 + .08, .08, .32, tile=2.0), T(mx, .99, mz, yaw_of(u)), None)
            nwall += 1
            if ei == fe:
                end = P1 if s0 == 0 else P0
                bake(boxp('kt_stone', 0, 0, 0, .45, 1.35, .45, bev=.04, tile=1.0), T(end[0], .675, end[1], yaw_of(u)), None)
    # garden planting: two flowering bushes flanking the door, a tree in a back corner
    a, b, L, u, n = E[fe]
    for sd in (-1, 1):
        x = (a[0] + b[0]) / 2 + u[0] * sd * 2.1 + n[0] * 1.0
        z = (a[1] + b[1]) / 2 + u[1] * sd * 2.1 + n[1] * 1.0
        if not in_solid(x, z) and road_dist(x, z) > 1 and foot_dist(x, z) > 1.2:
            inst('bushf' if sd > 0 else 'bush', T(x, 0, z, hsh(x, z) * 6, .55, .5, .55), gid, sch)
    ab = E[(fe + 2) % len(E)]
    a, b, L, u, n = ab
    x, z = a[0] + n[0] * 1.6 + u[0] * 1.4, a[1] + n[1] * 1.6 + u[1] * 1.4
    if not in_solid(x, z, .3) and road_dist(x, z) > 2 and foot_dist(x, z) > 2 and hsh(bi, 3) < .6:
        kind = ['tree3', 'tree4', 'tree5'][bi % 3]
        inst(kind, T(x, 0, z, hsh(z, x) * 6, .62, .62, .62), cell(x, z))
STATS['garden_walls'] = nwall
stat('gardens')

# ============ 3. SO2 tower, forecourt, canopy (game solids: tower 34 x 26 x 40, planters, columns; groundAt forecourt) ============
SO2W, SO2D = 34.0, 26.0
W2, D2 = SO2W / 2, SO2D / 2
MS = frame(CR['x'], CR['z'], CR['rot'])
ring = [(-W2, -D2), (W2, -D2), (W2, D2), (-W2, D2)]
wring = [tuple(MS[[0, 2]][:, [0, 2]] @ np.array(p) + MS[[0, 2], 3]) for p in ring]
G_SO2 = group(wring, 47, 'b', pad=12)
SO2S = 2
E = edges_out(ring)
front = [e for e in E if e[4][1] > .9][0]
far_edges = []
for ei, e in enumerate(E):
    a, b, L, u, n = e
    isf = e is front
    nb2 = int(round(L / 2))
    s2 = L / (nb2 * 2)
    far_edges.append((a, b, L, u, n, nb2 // 2))
    for k in range(nb2):
        s = (k + .5) * 2 * s2
        mid = (k + .5) / nb2 - .5
        if isf and abs(mid) * L < 10.6:
            nm = 'tw_lobbydoor' if k in (nb2 // 2 - 1, nb2 // 2) else 'tw_lobby'
        elif not isf and k == nb2 // 2:
            nm = 'tw_door'
        else:
            nm = 'tw_shop'
        gP = fgroup(a, b, n, 0, 7.5, MS)
        inst(nm, wallM(a, u, n, s, 0, s2, 3.5 / 3, M=MS), gP, SO2S, 1 if nm.startswith('tw_lobby') else 0)
        inst('tw_trimwin' if isf else ('tw_win' if k % 2 == 0 else 'tw_plain'), wallM(a, u, n, s, 3.5, s2, 3.5 / 3, M=MS), gP, SO2S, int(hsh(k, ei, 7) < .35))
        inst('band', wallM(a, u, n, s, 3.5, s2, 1.6, M=MS), gP, SO2S)
        inst('tw_cornm', wallM(a, u, n, s, 6.6, s2 * 1.02, .8, M=MS), gP, SO2S)
        inst('tw_corn', wallM(a, u, n, s, 40.0, s2 * 1.02, 1.0, M=MS), fgroup(a, b, n, 31, 41.5, MS), SO2S)
        for f in range(11):
            y = 7 + f * 3
            if f > 0 and isf:
                inst('band', wallM(a, u, n, s, y - .11, s2, 1, M=MS), fgroup(a, b, n, 7 + (f // 4) * 12, 7 + (f // 4 + 1) * 12 + 1, MS), SO2S)
    nb4 = int(round(L / 4))
    s4 = L / (nb4 * 4)
    for k in range(nb4):
        for f in range(11):
            y = 7 + f * 3
            lit = int(hsh(f, k, ei) < .35)
            gS = fgroup(a, b, n, 7 + (f // 4) * 12, 7 + (f // 4 + 1) * 12 + 1, MS)
            if isf:
                inst('tw_inset', wallM(a, u, n, (k + .5) * 4 * s4, y, s4, 1, M=MS), gS, SO2S, lit)
                if f % 2 == 1 and 0 < k < nb4 - 1:
                    inst('balc', wallM(a, u, n, (k + .5) * 4 * s4, y + .02, s4, 1, 1, M=MS), gS, SO2S)
            else:
                inst('tw_bay', wallM(a, u, n, (k * 4 + 2) * s4, y, s4, 1, M=MS), gS, SO2S, lit)
far_shell([(a, b, L, u, n, int(round(L / 4))) for a, b, L, u, n in E],
          [(0, 7, (SO2S, 'shop'))] + [(7 + f * 3, 10 + f * 3, (SO2S, 'floor')) for f in range(11)] + [(40, 41, None)], M=MS)
box('kt_lobby', 0, 2.2, D2 - .35, 21.0, 3.6, .1, M=MS)
for sx in (-1, 1):
    for sz in (-1, 1):
        box('kt_teal', sx * (W2 - .3), 7 + 16.6, sz * (D2 - .3), 1.1, 33.4, 1.1, M=MS, bev=.12, seg=2)
roof_cap([(-W2, -D2), (W2, -D2), (W2, D2), (-W2, D2)], 40.6, M=MS)
cr = [(-10.5, -3.5), (10.5, -3.5), (10.5, 6.5), (-10.5, 6.5)]
for a, b, L, u, n in edges_out(cr):
    nb2 = int(round(L / 2))
    s2 = L / (nb2 * 2)
    for k in range(nb2):
        inst('tw_shopm' if n[1] > .9 else 'tw_shopwall', wallM(a, u, n, (k + .5) * 2 * s2, 40.6, s2, 3.4 / 3, M=MS), G_SO2, 4)
        inst('tw_cornm', wallM(a, u, n, (k + .5) * 2 * s2, 44.0, s2 * 1.02, .8, M=MS), G_SO2, 4)
far_shell([(a, b, L, u, n, 1) for a, b, L, u, n in edges_out(cr)], [(40.6, 44.8, (4, 'shop'))], M=MS)
roof_cap(cr, 44.8, M=MS)
for k in range(6):
    inst('tw_ac', MS @ T(-13 + k * 5.2, 40.6, -8 + (k % 2) * 3, 0, 1.6, 1.6, 1.6), G_SO2, 0)
box('kt_board', 0, 46.0, 5.0, 13.0, 2.6, .3, M=MS, bev=.08)
bake(text_parts('kt_sign', 'SO2', 2.2), MS @ T(0, 45.9, 5.2), None)
stat('so2_tower')
# forecourt (groundAt: .45 for local z D2..D2+7, ramp to 0 by D2+8.65)
XW = SO2W * .31


def prism_parts(mat, ring2, y0, y1, tile=2.0, top=True):
    bm = bmesh.new()
    vb = [bm.verts.new((x, y0, z)) for x, z in ring2]
    vt = [bm.verts.new((x, y1, z)) for x, z in ring2]
    n = len(ring2)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    if top:
        bm.faces.new(vt)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    return bm_parts(bm, mat, tile)


bake(prism_parts('kt_paving', [(-XW, D2), (XW, D2), (XW, D2 + 7), (-XW, D2 + 7)], 0, .45, 2.6), MS, None)
bm = bmesh.new()
V = [bm.verts.new(p) for p in ((-XW, .45, D2 + 7), (XW, .45, D2 + 7), (XW, 0.0, D2 + 8.65), (-XW, 0.0, D2 + 8.65),
                                (-XW, 0.0, D2 + 7), (XW, 0.0, D2 + 7))]
bm.faces.new((V[0], V[3], V[2], V[1]))
bm.faces.new((V[0], V[4], V[3]))
bm.faces.new((V[1], V[2], V[5]))
bm.normal_update()
for f in bm.faces:
    if f.normal.y < -.01 or (abs(f.normal.y) < .01 and False):
        f.normal_flip()
bm.normal_update()
bake(bm_parts(bm, 'kt_paving', 2.6), MS, None)
for k in range(1, 4):
    box('kt_stone', 0, .45 * (1 - k / 4) + .02, D2 + 7 + 1.65 * k / 4, 2 * XW, .05, .14, M=MS)
box('kt_stone', 0, .47, D2 + 7, 2 * XW + .2, .06, .25, M=MS)
for sx in (-1, 1):
    px = sx * 12.24
    box('kt_stone', px, .4, D2 + 4.5, 3.0, .8, 8.5, M=MS, bev=.08, seg=2)
    box('kt_soil', px, .79, D2 + 4.5, 2.6, .04, 8.1, M=MS)
    inst('tree3', MS @ T(px, .78, D2 + 2.4, sx * .7, .7, .7, .7), G_SO2)
    inst('tree5', MS @ T(px, .78, D2 + 6.6, sx * 2.1, .65, .65, .65), G_SO2)
    for k in range(5):
        inst('bushf' if k % 2 else 'bush', MS @ T(px + (k % 2 - .5) * .6, .7, D2 + 1.0 + k * 1.6, k * 1.3, .6, .55, .6), G_SO2)
    for k in range(3):
        inst('flowers', MS @ T(px + sx * (-.9 if k % 2 else .9), .78, D2 + .9 + k * 2.7, k, .35, .3, .35), G_SO2)
    inst('column', MS @ T(sx * 10.2, .45, D2 + 6.6, 0, .75, .82, .75), G_SO2)
    inst('column_t', MS @ T(sx * 10.2, .45 + 2.46, D2 + 6.6, 0, .75, .82, .75), G_SO2)
box('kt_plaster', 0, 5.55, D2 + 3.8, 23.8, .45, 7.6, M=MS, bev=.1)
box('kt_teal', 0, 6.05, D2 + 7.55, 23.6, .9, .35, M=MS, bev=.08)
for sx in (-1, 1):
    box('kt_teal', sx * 11.8, 6.05, D2 + 3.8, .35, .9, 7.6, M=MS, bev=.08)
bake(text_parts('kt_sign', 'SO2', 1.0), MS @ T(0, 5.95, D2 + 7.76), None)
for k in range(7):
    inst('bollard', MS @ T(-9 + k * 3, 0, D2 + 9.4, 0, 1.2, 1.0, 1.2), G_SO2)
stat('so2_forecourt')

# ============ 4. Saddle café (game solid +-6.2 x +-4.2, h 4.4) with its terrace ============
MC = frame(CAFE['x'], CAFE['z'], CAFE['rot'])
cw, cd = 12.0, 8.0
cring = [(-cw / 2, -cd / 2), (cw / 2, -cd / 2), (cw / 2, cd / 2), (-cw / 2, cd / 2)]
G_CAFE = group([tuple(MC[[0, 2]][:, [0, 2]] @ np.array(p) + MC[[0, 2], 3]) for p in [(-7, -5), (7, -5), (7, 12), (-7, 12)]], 6)
bake(prism_parts('kt_stone', [(x * 1.03, z * 1.05) for x, z in cring], 0, .3, 2.0), MC, None)
CS = 0
for ei, (a, b, L, u, n) in enumerate(edges_out(cring)):
    isf = n[1] > .9
    nb2 = int(round(L / 2))
    s2 = L / (nb2 * 2)
    for k in range(nb2):
        s = (k + .5) * 2 * s2
        if isf:
            nm = 'tw_door' if k == nb2 // 2 else 'tw_shop'
        else:
            nm = 'tw_win' if k % 2 else 'tw_plain'
        inst(nm, wallM(a, u, n, s, .3, s2, 3.3 / 3, M=MC), G_CAFE, CS, 1)
        inst('tw_corn', wallM(a, u, n, s, 3.6, s2 * 1.02, .8, M=MC), G_CAFE, CS)
far_shell([(a, b, L, u, n, int(round(L / 4))) for a, b, L, u, n in edges_out(cring)], [(.3, 3.6, (CS, 'shop')), (3.6, 4.4, None)], M=MC)
for x, z in cring:
    inst('column', MC @ T(x, .3, z, 0, .7, .75, .7), G_CAFE)
    inst('column_t', MC @ T(x, .3 + 2.25, z, 0, .7, .75, .7), G_CAFE)
roof_cap([(x * .99, z * .99) for x, z in cring], 4.35, M=MC)
parapet(cring, 4.35, .3, .2, 'kt_stone', M=MC)
# striped awning
ch = 3.9
for j in range(12):
    x0 = -cw / 2 - .2 + (cw + .4) * j / 12
    x1 = -cw / 2 - .2 + (cw + .4) * (j + 1) / 12
    m = 'kt_awnT' if j % 2 == 0 else 'kt_awnC'
    q = [(x0, ch - .1, cd / 2 + .3), (x1, ch - .1, cd / 2 + .3), (x1, ch - .8, cd / 2 + 2.6), (x0, ch - .8, cd / 2 + 2.6)]
    bake(quads_parts(m, [q, q[::-1]], [[(0, 0), (1, 0), (1, 1), (0, 1)]] * 2), MC, None)
    bm = bmesh.new()
    vs = [bm.verts.new((x0, ch - .8, cd / 2 + 2.6)), bm.verts.new((x1, ch - .8, cd / 2 + 2.6))]
    for q2 in range(1, 4):
        t = q2 / 4
        vs.append(bm.verts.new((x1 - (x1 - x0) * t, ch - .8 - .3 * sin(pi * t), cd / 2 + 2.6)))
    bm.faces.new(vs)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.03)
    bm.normal_update()
    bake(bm_parts(bm, m, 1.0), MC, None)
box('kt_board', 0, 4.95, cd / 2 + .15, 4.8, 1.0, .16, M=MC, bev=.05)
bake(text_parts('kt_sign', 'Saddle', .62), MC @ T(0, 4.95, cd / 2 + .25), None)
# terrace: timber deck, 4 tables with striped parasols and chairs, planters, string lights (tables at z 6.4/9.6, x +-2.6)
for k in range(14):
    z = cd / 2 + .3 + k * .5
    box('kt_wood', 0, .03, z + .24, 10.6, .06, .46, M=MC, tile=1.5)


def parasol_parts(h=2.5, R=1.5, n=10):
    out = lathe_parts('kt_metal', [(.04, 0), (.04, h + .4), (0, h + .45)], seg=6)
    PA, PB = [], []
    for k in range(n):
        a0, a1 = k / n * 2 * pi, (k + 1) / n * 2 * pi
        am = (a0 + a1) / 2
        q = [(0, h + .45, 0), (cos(a0) * R, h - .05, sin(a0) * R), (cos(am) * R * 1.02, h - .02, sin(am) * R * 1.02), (cos(a1) * R, h - .05, sin(a1) * R)]
        (PA if k % 2 else PB).append(q)
    out += quads_parts('kt_fabricA', [q[::-1] for q in PA] + PA, [[(0, 0), (1, 0), (1, 1), (0, 1)]] * (2 * len(PA)))
    out += quads_parts('kt_fabricB', [q[::-1] for q in PB] + PB, [[(0, 0), (1, 0), (1, 1), (0, 1)]] * (2 * len(PB)))
    return out


def table_parts():
    out = lathe_parts('kt_metal', [(0, 0), (.3, 0), (.32, .04), (.06, .1), (.05, .7), (0, .7)], seg=10)
    out += lathe_parts('kt_stone', [(0, .7), (.55, .7), (.58, .74), (.55, .78), (0, .78)], seg=16)
    for k in range(3):
        a = k / 3 * 2 * pi + .4
        cx, cz = cos(a) * .85, sin(a) * .85
        yw = atan2(-cos(a), -sin(a)) + pi
        Mc = T(cx, 0, cz, yw)
        parts = boxp('kt_wood', 0, .46, 0, .46, .06, .44, tile=1.0) + boxp('kt_wood', 0, .76, -.2, .44, .5, .05, tile=1.0)
        for lx in (-.19, .19):
            for lz in (-.18, .18):
                parts += boxp('kt_metal', lx, .22, lz, .04, .44, .04)
        out += [(m, P @ Mc[:3, :3].T + Mc[:3, 3], N @ Mc[:3, :3].T, U, I) for m, P, N, U, I in parts]
    return out


P_parts('parasol', parasol_parts(), near=90)
P_parts('ctable', table_parts(), near=60)
for lx, lz in ((-2.6, 6.4), (2.6, 6.4), (-2.6, 9.6), (2.6, 9.6)):
    inst('ctable', MC @ T(lx, 0, lz, lx * .2), G_CAFE)
    inst('parasol', MC @ T(lx, 0, lz, lx), G_CAFE)
for lx, lz in ((-5.4, 11), (5.4, 11), (-5.4, 4.8), (5.4, 4.8)):
    box('kt_terra', lx, .35, lz, .9, .7, .9, M=MC, bev=.06)
    inst('bushf', MC @ T(lx, .68, lz, lx, .5, .45, .5), G_CAFE)
for sx in (-1, 1):
    bake(lathe_parts('kt_metal', [(.06, 0), (.06, 3.4), (0, 3.45)], seg=6), MC @ T(sx * 5.2, 0, 11.6), None)
for k in range(15):
    t = k / 14
    for (yy, zz, sag) in ((3.3, 11.6, .6), (3.6, cd / 2 + .4, .5)):
        bake(lathe_parts('kt_bulb', [(0, -.08), (.07, -.04), (.07, .04), (0, .08)], seg=6), MC @ T(-5.2 + 10.4 * t, yy - sag * sin(pi * t), zz), None)
stat('cafe')

# ============ 5. bus shelter ============
for k in D['kids']:
    if k['n'] == 'shelter':
        x, y, z, ry = k['p']
        MSh = frame(x, z, ry)
        for sx in (-1, 1):
            box('kt_metalw', sx * 1.95, 1.3, 0, .12, 2.6, 1.4, M=MSh, bev=.03)
        box('kt_teal', 0, 2.68, 0, 4.5, .18, 2.0, M=MSh, bev=.06, seg=2)
        box('kt_glassW', 0, 1.4, .72, 3.8, 2.1, .05, M=MSh)
        box('kt_metalw', 0, 2.48, .72, 3.9, .1, .1, M=MSh)
        box('kt_wood', 0, .5, .4, 3.2, .08, .45, M=MSh, bev=.02)
        for sx in (-1.3, 1.3):
            box('kt_trimdark', sx, .25, .4, .08, .5, .3, M=MSh)
        box('kt_board', 1.3, 1.45, .66, 1.1, 1.6, .06, M=MSh, bev=.02)
        box('kt_sign', 1.3, 1.45, .62, .95, 1.4, .04, M=MSh)
        bake(lathe_parts('kt_metal', [(.05, 0), (.05, 3.1), (0, 3.12)], seg=6), MSh @ T(-2.6, 0, -.2), None)
        bake(lathe_parts('kt_teal', [(0, -.03), (.38, -.03), (.38, .03), (0, .03)], seg=16), MSh @ T(-2.6, 3.3, -.2) @ np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]), None)
stat('shelter')

# ============ 6. ground: paving (land), asphalt (road polygons), grass, bevelled kerbs, markings ============
HF = C['half']


def tess(ring2):
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    tris = tessellate_polygon([[Vector((x, z, 0)) for x, z in ring2]])
    return tris


def tess_multi(rings):
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    return tessellate_polygon([[Vector((x, z, 0)) for x, z in r] for r in rings])


def flat(mat, polys, y, tile):
    """polys: list of polygons, each a list of rings (outer + holes)"""
    P, N, UV, I = [], [], [], []
    for rings in polys:
        rings = [r for r in rings if len(r) >= 3]
        if not rings:
            continue
        k = len(P)
        for ring2 in rings:
            for x, z in ring2:
                P.append((x, y, z))
                N.append((0, 1, 0))
                UV.append((x / tile, -z / tile))
        for t in tess_multi(rings):
            a, b, c = [k + i for i in t]
            # wind so the face points up (+y)
            pa, pb, pc = np.array(P[a]), np.array(P[b]), np.array(P[c])
            if np.cross(pb - pa, pc - pa)[1] < 0:
                I.append((a, c, b))
            else:
                I.append((a, b, c))
    if P:
        bake([(mat, np.array(P, float), np.array(N, float), np.array(UV, float), np.array(I))], np.eye(4), None)


# paving over all the land (the game's land is one square), cut into 4 tiles for culling
flat('kt_paving', [[[(-HF, -HF), (0, -HF), (0, 0), (-HF, 0)]], [[(0, -HF), (HF, -HF), (HF, 0), (0, 0)]],
                   [[(-HF, 0), (0, 0), (0, HF), (-HF, HF)]], [[(0, 0), (HF, 0), (HF, HF), (0, HF)]]], 0.0, 4.6)
flat('kt_asphalt', C['roads'], .02, 7.0)
flat('kt_grass', C['grass'], .035, 5.0)
# kerbs: a bevelled stone kerb along every road outline (pavement side), not along the map border
KP = [(0, .0), (0, .1), (.03, .15), (.25, .16), (.3, .14), (.3, .0)]   # profile: (out from road edge, y)
kq, kuv = [], []
for p in C['roads']:
    for rr in p:
      for i in range(len(rr)):
          a, b = rr[i], rr[(i + 1) % len(rr)]
          if (abs(a[0]) > HF - .5 and abs(b[0]) > HF - .5) or (abs(a[1]) > HF - .5 and abs(b[1]) > HF - .5):
              continue
          dx, dz = b[0] - a[0], b[1] - a[1]
          L = hypot(dx, dz)
          if L < .05:
              continue
          ux, uz = dx / L, dz / L
          nx, nz = (uz, -ux)  # outward from the road polygon
          mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
          if in_polys(mx + nx * .2, mz + nz * .2, p):
              nx, nz = -nx, -nz
          for j in range(len(KP) - 1):
              (o0, y0), (o1, y1) = KP[j], KP[j + 1]
              A0 = (a[0] + nx * o0, y0 + .02, a[1] + nz * o0)
              B0 = (b[0] + nx * o0, y0 + .02, b[1] + nz * o0)
              A1 = (a[0] + nx * o1, y1 + .02, a[1] + nz * o1)
              B1 = (b[0] + nx * o1, y1 + .02, b[1] + nz * o1)
              q = [A0, B0, B1, A1]
              # make it face away from the stone's inside (up / towards the road)
              nrm = np.cross(np.array(B0) - np.array(A0), np.array(A1) - np.array(A0))
              want = np.array([-nx * (y1 - y0), (o1 - o0) + 1e-3, -nz * (y1 - y0)])
              if np.dot(nrm, want) < 0:
                  q = [A0, A1, B1, B0]
              kq.append(q)
              v0, v1 = .72 + j * .04, .72 + (j + 1) * .04
              kuv.append([(0, v0), (L / 2, v0), (L / 2, v1), (0, v1)] if q[1] == B0 else [(0, v0), (0, v1), (L / 2, v1), (L / 2, v0)])
bake(quads_parts('kt_kerb', kq, kuv), np.eye(4), None)
STATS['kerb_quads'] = len(kq)
# markings: dashed centre lines (roads >= 8 m), solid edge lines (>= 10 m), zebra crossings at junctions
mq, muv = [], []


def stripe(ax, az, bx, bz, w, y=.035):
    y += (len(mq) % 3) * .0012  # overlapping stripes (crossing road lines) never share a plane
    dx, dz = bx - ax, bz - az
    L = hypot(dx, dz) or 1
    nx, nz = -dz / L * w / 2, dx / L * w / 2
    mq.append([(ax - nx, y, az - nz), (ax + nx, y, az + nz), (bx + nx, y, bz + nz), (bx - nx, y, bz - nz)])
    muv.append([(0, 0), (1, 0), (1, 1), (0, 1)])


deg = {}
key = lambda p: (round(p[0]), round(p[1]))
for r in C['roadLines']:
    for i, p in enumerate(r['p']):
        e = deg.setdefault(key(p), [0, 0])
        e[0] += 1 if i in (0, len(r['p']) - 1) else 2
        e[1] = max(e[1], r['w'])
for r in C['roadLines']:
    P = r['p']
    if r['w'] < 8:
        continue
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = hypot(dx, dz)
        if L < 1:
            continue
        ux, uz = dx / L, dz / L
        s = 2.0
        while s < L - 2:
            if in_road(a[0] + ux * s, a[1] + uz * s):
                stripe(a[0] + ux * s, a[1] + uz * s, a[0] + ux * min(L - 1, s + 3), a[1] + uz * min(L - 1, s + 3), .15)
            s += 9
        if r['w'] >= 10:
            for sd in (-1, 1):
                o = r['w'] / 2 - .55
                ox, oz = -uz * o * sd, ux * o * sd
                if in_road(a[0] + ox + dx / 2, a[1] + oz + dz / 2):
                    stripe(a[0] + ox, a[1] + oz, b[0] + ox, b[1] + oz, .13, .033)
done = []
for r in C['roadLines']:
    if r['w'] < 6:
        continue
    for end in (0, 1):
        pts = r['p'][::-1] if end else r['p']
        e = deg.get(key(pts[0]))
        if not e or e[0] < 3:
            continue
        a, b = pts[0], pts[1]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = hypot(dx, dz)
        Dd = e[1] / 2 + 2.6
        if L < Dd + 3:
            continue
        ux, uz = dx / L, dz / L
        cx, cz = a[0] + ux * Dd, a[1] + uz * Dd
        if any(hypot(q[0] - cx, q[1] - cz) < 5 for q in done) or not in_road(cx, cz):
            continue
        done.append((cx, cz))
        nx, nz = uz, -ux
        s = -r['w'] / 2 + .8
        while s <= r['w'] / 2 - .6:
            x, z = cx + nx * s, cz + nz * s
            if in_road(x, z):
                stripe(x - ux * 1.6, z - uz * 1.6, x + ux * 1.6, z + uz * 1.6, .5, .036)
            s += 1.05
bake(quads_parts('kt_paint', mq, muv), np.eye(4), None)
STATS['marking_quads'] = len(mq)
stat('ground')

# ============ 7. street trees and greenery (nature kit) ============
TREES = []


def tree_ok(x, z, pad=1.0):
    if abs(x) > HF - 3 or abs(z) > HF - 3:
        return False
    if in_road(x, z) or road_dist(x, z) < 1.8 or foot_dist(x, z) < 1.8 or in_solid(x, z, pad):
        return False
    for g in C['water'] + C['pools']:
        if in_poly(x, z, g[0]):
            return False
    return all(hypot(x - tx, z - tz) > 6.5 for tx, tz in TREES)


# along the towers (3.5 m out from the walls) and in the parks
for bi, b in enumerate(C['buildings']):
    r = b['p'][0]
    if b['h'] <= 11 and abs(area2(r)) / 2 < 400:
        continue
    for a, bb, L, u, n in edges_out([tuple(p) for p in r]):
        k = 4.5
        while k < L - 3:
            x, z = a[0] + u[0] * k + n[0] * 4.0, a[1] + u[1] * k + n[1] * 4.0
            if tree_ok(x, z, 1.5):
                TREES.append((x, z))
            k += 11
for g in C['grass']:
    rr = g[0]
    xs = [p[0] for p in rr]
    zs = [p[1] for p in rr]
    rnd = random.Random(len(rr))
    for t in range(int(abs(area2(rr)) / 2 / 150)):
        x, z = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(zs), max(zs))
        if in_poly(x, z, rr) and tree_ok(x, z, 2):
            TREES.append((x, z))
for i, (x, z) in enumerate(TREES):
    s = .7 + .2 * hsh(x, z)
    kind = ['tree3', 'tree4', 'tree5'][int(hsh(z, x, 2) * 3)]
    g = cell(x, z)
    inst(kind, T(x, 0, z, hsh(z, x) * 6, s, s, s), g)
    for q in range(3):
        a = q * 2.1 + hsh(x, q)
        inst('grassw' if q % 2 else 'grass', T(x + cos(a) * 1.0, 0, z + sin(a) * 1.0, a, .8, .7, .8), g)
    if hsh(x, z, 5) < .5:
        inst('bush', T(x + 1.3, 0, z - .8, x, .55, .5, .55), g)
STATS['trees'] = len(TREES)
stat('greenery')

# ---------------- meshes ----------------
root = bpy.data.objects.new('kit_oasis', None)
SC.collection.objects.link(root)


CH = 2 * HF / 4


def chunked(b):
    """split a bucket's triangles into a 3 x 3 grid by triangle centre"""
    P = np.concatenate(b.P)
    N = np.concatenate(b.N)
    UV = np.concatenate(b.UV)
    I = np.concatenate(b.I)
    c = P[I].mean(1)
    gx = np.clip(((c[:, 0] + HF) // CH).astype(int), 0, 3)
    gz = np.clip(((c[:, 2] + HF) // CH).astype(int), 0, 3)
    out = []
    for k in range(16):
        sel = I[(gx + 4 * gz) == k]
        if not len(sel):
            continue
        u, inv = np.unique(sel.ravel(), return_inverse=True)
        nb = Bucket()
        nb.push(P[u], N[u], UV[u], inv.reshape(-1, 3))
        out.append((k, nb))
    return out


for m, b in BAKE.items():
    if b.tris() > 3000:
        for k, nb in chunked(b):
            mk_obj('bake_%s__c%d' % (m, k), nb, m, root)
    else:
        mk_obj('bake_' + m, b, m, root)
used = set(INST.keys()) | {'palm', 'palmf'}  # palms: placed by the game at its own palm spots
for pn in list(PDEF):
    if PDEF[pn]['far'] and pn in used:
        used.add(PDEF[pn]['far'])
for pn, parts in PROTO.items():
    if pn not in used:
        continue
    for m, b in parts.items():
        mk_obj('proto_%s__%s' % (pn, m), b, m, root)

# instance table: per proto, records sorted by group; packed: float32 x,y,z + int16 yaw*1e4, sx*1e3, sy*1e3, sz*1e3,
# group, scheme, flag  ->  base64
QX, QY = 420.0, 120.0
PK = {}
for pn, L in INST.items():
    L = sorted(L, key=lambda r: r[7])
    # x,z: (v+QX)/(2QX)*65535 (1 cm), y: v/QY*65535; yaw*1e4, sx,sy,sz*1e3, group, scheme, flag (int16)
    q = np.array([(round((r[0] + QX) / (2 * QX) * 65535), round(max(0, r[1] + 5) / QY * 65535), round((r[2] + QX) / (2 * QX) * 65535)) for r in L], np.uint16)
    s = np.array([(round(r[3] * 1e4), round(r[4] * 1e3), round(r[5] * 1e3), round(r[6] * 1e3), r[7], r[8], r[9]) for r in L], np.int16)
    PK[pn] = {'n': len(L), 'q': base64.b64encode(q.tobytes()).decode(), 's': base64.b64encode(s.tobytes()).decode()}
info = {'v': 2, 'qx': QX, 'qy': QY, 'groups': [[round(v, 2) if isinstance(v, float) else v for v in g] for g in GROUPS],
        'protos': {k: v for k, v in PDEF.items() if k in used}, 'inst': PK, 'schemes': SCHEMES,
        'mats': {k: {kk: ('#%02x%02x%02x' % vv if kk in ('tint', 'rgb') else vv) for kk, vv in v.items()} for k, v in MAT.items()}}
ie = bpy.data.objects.new('kit_inst', None)
SC.collection.objects.link(ie)
ie.parent = root
ie['kitinst'] = json.dumps(info, separators=(',', ':'))
STATS.pop('_lastb', None)
STATS.pop('_lasti', None)
bake_tris = sum(b.tris() for b in BAKE.values())
inst_tris = 0
for pn, L in INST.items():
    inst_tris += len(L) * sum(b.tris() for b in PROTO[pn].values())
result = {'bake_tris': bake_tris, 'inst_n': sum(len(v) for v in INST.values()), 'inst_tris_all_near': inst_tris,
          'protos': len(used), 'groups': len(GROUPS), 'bake_mats': len(BAKE), 'stats': STATS,
          'inst_json_kb': len(ie['kitinst']) // 1024,
          'per_proto': {k: [len(v), sum(b.tris() for b in PROTO[k].values())] for k, v in INST.items()}}

def estimate(cx, cz, k=1.0, br=None):
    t = bake_tris
    for pn, L in INST.items():
        t0 = t
        d = PDEF[pn]
        tp = sum(b.tris() for b in PROTO[pn].values())
        tf = sum(b.tris() for b in PROTO[d['far']].values()) if d['far'] else 0
        for r in L:
            g = GROUPS[r[7]]
            dx = max(g[0] - cx, 0, cx - g[2])
            dz = max(g[1] - cz, 0, cz - g[3])
            dy = max(g[4] - 3, 0, 3 - g[5])
            dd = (dx * dx + dy * dy + dz * dz) ** .5
            if (g[6] or g[7]) and g[6] * (cx - (g[0] + g[2]) / 2) + g[7] * (cz - (g[1] + g[3]) / 2) < -2:
                continue
            if dd < d['near'] * k:
                t += tp
            elif d['far'] and dd < d['Rf'] * k:
                t += tf
        if br is not None and t - t0 > 3000:
            br[pn] = t - t0
    return t


sx_, sz_ = tw(CR, 0, SO2D / 2 + 22 + 6)
result['est_start_desktop'] = estimate(sx_, sz_, 1.0)
BR = {}
result['est_start_phone'] = estimate(sx_, sz_, .75, BR)
result['est_br'] = BR
result['bake_br'] = {m: b.tris() for m, b in BAKE.items() if b.tris() > 2000}
result['est_villas'] = estimate(-150, -150, .75)
if globals().get('EXPORT'):
    for o in SC.collection.all_objects:
        o.select_set(False)
    root.select_set(True)
    ie.select_set(True)
    for o in OBJS:
        o.select_set(True)
    import logging
    logging.disable(logging.INFO)
    try:
        bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True,
                                  export_apply=True, export_yup=True, export_animations=False, export_lights=False,
                                  export_cameras=False, export_image_format='NONE', export_extras=True,
                                  export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                                  export_draco_position_quantization=16, export_draco_normal_quantization=10,
                                  export_draco_texcoord_quantization=12)
    finally:
        logging.disable(logging.NOTSET)
    result['export'] = EXPORT
    result['bytes'] = os.path.getsize(EXPORT)

# ---------------- FARTEX: render the far-LOD facade atlas (kt_far.jpg) and the villa atlas (kt_villa.jpg) ----------------
if globals().get('FARTEX'):
    FS = bpy.data.scenes.get('kit_oasis_far') or bpy.data.scenes.new('kit_oasis_far')
    bpy.context.window.scene = FS
    for o in list(FS.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)

    def put_proto(pn, M, scheme, override=None):
        for m, b in PROTO[pn].items():
            mm = SCHEMES[scheme][m[5:]] if m.startswith('role_') else m
            if override and mm in override:
                mm = override[mm]
            bb = Bucket()
            for P, N, UV, I in zip(b.P, b.N, b.UV, b.I):
                P2 = P @ M[:3, :3].T + M[:3, 3]
                N2 = N @ np.linalg.inv(M[:3, :3])
                N2 = N2 / np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-9)
                bb.push(P2, N2, UV, I - (I.min() if len(I) else 0) if False else I - 0)
            # indices in b.I are already offset for the whole bucket: rebuild compactly
            Pc = np.concatenate(b.P) @ M[:3, :3].T + M[:3, 3]
            Nc = np.concatenate(b.N) @ np.linalg.inv(M[:3, :3])
            bb = Bucket()
            bb.push(Pc, Nc / np.maximum(np.linalg.norm(Nc, axis=1, keepdims=True), 1e-9), np.concatenate(b.UV), np.concatenate(b.I))
            o = mk_obj('far_%s_%s' % (pn, mm), bb, mm, None)
            FS.collection.objects.link(o) if o.name not in FS.collection.objects else None
            SC.collection.objects.unlink(o)

    def wallq(mat, w, h, z=-.2):
        bb = Bucket()
        for m, P, N, UV, I in boxp(mat, w / 2, h / 2, z - .2, w, h, .4, tile=2.0):
            bb.push(P, N, UV, I)
        o = mk_obj('far_wall', bb, mat, None)
        FS.collection.objects.link(o)
        SC.collection.objects.unlink(o)

    def render(w, h, res):
        cam = bpy.data.objects.get('ko_farcam')
        if not cam:
            cam = bpy.data.objects.new('ko_farcam', bpy.data.cameras.new('ko_farcam'))
        if cam.name not in FS.collection.objects:
            FS.collection.objects.link(cam)
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = max(w, h)
        cam.location = (w / 2, -20, h / 2)
        cam.rotation_euler = (pi / 2, 0, 0)
        cam.data.clip_end = 100
        FS.camera = cam
        FS.render.resolution_x = res if w >= h else int(res * w / h)
        FS.render.resolution_y = res if h >= w else int(res * h / w)
        FS.render.resolution_percentage = 100
        FS.render.engine = 'BLENDER_EEVEE'
        FS.render.film_transparent = False
        FS.render.use_compositing = False
        try:
            FS.render.use_sequencer = False
        except Exception:
            pass
        FS.view_settings.view_transform = 'Standard'
        FS.view_settings.look = 'None'
        FS.view_settings.exposure = 0
        wd = bpy.data.worlds.get('ko_farworld') or bpy.data.worlds.new('ko_farworld')
        wd.use_nodes = True
        bg = wd.node_tree.nodes.get('Background')
        bg.inputs[0].default_value = (1, 1, 1, 1)
        bg.inputs[1].default_value = 1.0
        FS.world = wd
        sun = bpy.data.objects.get('ko_farsun')
        if not sun:
            sun = bpy.data.objects.new('ko_farsun', bpy.data.lights.new('ko_farsun', 'SUN'))
        if sun.name not in FS.collection.objects:
            FS.collection.objects.link(sun)
        sun.data.energy = 1.2
        sun.rotation_euler = (math.radians(55), 0, math.radians(-20))
        for attr, val in (('use_gtao', True), ('gtao_distance', .4), ('taa_render_samples', 16), ('use_shadows', True)):
            try:
                setattr(FS.eevee, attr, val)
            except Exception:
                pass
        p = os.path.join(PREV, 'ko_far_tmp.png')
        FS.render.filepath = p
        FS.render.image_settings.file_format = 'PNG'
        FS.render.image_settings.color_mode = 'RGBA'
        bpy.ops.render.render(write_still=True, scene=FS.name)
        im = bpy.data.images.load(p, check_existing=False)
        a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)
        bpy.data.images.remove(im)
        return a  # bottom-up rows

    def resize(a, W, H):
        h, w = a.shape[:2]
        ys = np.clip((np.arange(H) + .5) * h / H - .5, 0, h - 1)
        xs = np.clip((np.arange(W) + .5) * w / W - .5, 0, w - 1)
        y0 = np.floor(ys).astype(int)
        x0 = np.floor(xs).astype(int)
        y1 = np.minimum(y0 + 1, h - 1)
        x1 = np.minimum(x0 + 1, w - 1)
        fy = (ys - y0)[:, None, None]
        fx = (xs - x0)[None, :, None]
        return (a[y0][:, x0] * (1 - fy) * (1 - fx) + a[y0][:, x1] * (1 - fy) * fx + a[y1][:, x0] * fy * (1 - fx) + a[y1][:, x1] * fy * fx)

    def clear():
        for o in list(FS.collection.all_objects):
            if o.name.startswith('far_'):
                bpy.data.objects.remove(o, do_unlink=True)

    def save_img(arr, name, W, H):
        im = bpy.data.images.new(name, W, H, alpha=False)
        im.pixels.foreach_set(arr.ravel().astype(np.float32))
        im.filepath_raw = os.path.join(TEX, name + '.jpg')
        im.file_format = 'JPEG'
        FS.render.image_settings.file_format = 'JPEG'
        FS.render.image_settings.color_mode = 'RGB'
        FS.render.image_settings.quality = 84
        im.save_render(os.path.join(TEX, name + '.jpg'), scene=FS)
        bpy.data.images.remove(im)

    ATL = np.ones((1024, 1024, 4), np.float32)
    for (s, kind), (c, r) in FARCELL.items():
        if (s, kind) not in _cells:
            continue
        clear()
        if kind == 'floor':
            put_proto('tw_win', T(1, 0, 0), s)
            put_proto('tw_plain', T(3, 0, 0), s)
            for k in range(2):
                put_proto('band', T(1 + 2 * k, -.11, 0), s)
            a = render(4, 3, 256)
        else:
            put_proto('tw_shop', T(1, 0, 0, 0, 1, 1.4, 1), s)
            put_proto('tw_shopm', T(3, 0, 0, 0, 1, 1.4, 1), s)
            put_proto('tw_cornm', T(1, 3.75, 0, 0, 1.02, .8, 1), s)
            put_proto('tw_cornm', T(3, 3.75, 0, 0, 1.02, .8, 1), s)
            a = render(4, 4.2, 256)
        cellimg = resize(a, 256, 256)
        y0 = 1024 - (r + 1) * 256   # image rows are bottom-up
        ATL[y0:y0 + 256, c * 256:(c + 1) * 256] = cellimg
    save_img(ATL, 'kt_far', 1024, 1024)
    VAT = np.ones((512, 1024, 4), np.float32)
    clear()
    wallq('kt_plaster', 3, 3, -.32)  # behind the glass (the shell in the game is the wall face itself)
    put_proto('v_win', T(1.5, -.2, 0), 5, {'kt_shut0': 'kt_woodw'})
    put_proto('tw_plain', T(1.5, -5, -5), 0)  # keeps the scene non-empty below the frame
    VAT[:, 0:512] = resize(render(3, 3, 512), 512, 512)
    clear()
    wallq('kt_plaster', 3, 3)
    put_proto('v_door', T(1.5, 0, 0), 5, {'kt_shut0': 'kt_wood'})
    put_proto('v_doorframe', T(1.5, 0, 0), 5, {'kt_shut0': 'kt_woodw'})
    VAT[:, 512:1024] = resize(render(3, 3, 512), 512, 512)
    save_img(VAT, 'kt_villa', 1024, 512)
    clear()
    bpy.context.window.scene = SC
    result['fartex'] = [os.path.join(TEX, 'kt_far.jpg'), os.path.join(TEX, 'kt_villa.jpg')]
