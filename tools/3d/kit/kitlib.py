# Shared helpers for the Our Little World model kit (run inside Blender, headless).
# All authoring is in GAME coords: x right, y up, z forward. Converted to Blender (x,-z,y) only at mesh creation.
import bpy, bmesh, math, sys, json, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def G2B(p): return (p[0], -p[2], p[1])
def B2G(p): return (p[0], p[2], -p[1])
def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, t): return a + (b - a) * t
def sstep(a, b, x):
    t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def srgb(h):
    if not isinstance(h, str): return tuple(h)
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

def pchip(xs, ys):
    n = len(xs); d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]; m = [0.] * n
    m[0] = d[0]; m[n - 1] = d[n - 2]
    for i in range(1, n - 1): m[i] = 0. if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i])
    def f(x):
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = 0
        while x > xs[i + 1]: i += 1
        h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h; t2 = t * t; t3 = t2 * t
        return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1]
    return f

class Buf:
    """Triangle/quad soup with per-face colour + pbr (rough, metal, emis, kind) + smooth flag. Game coords."""
    def __init__(s): s.v = []; s.f = []; s.a = []
    def add(s, verts, faces, col, rough=.6, metal=0., emis=0., kind=0., smooth=True):
        o = len(s.v); s.v += [tuple(v) for v in verts]; c = srgb(col)
        for f in faces:
            s.f.append(tuple(i + o for i in f)); s.a.append((c[0], c[1], c[2], rough, metal, emis, kind, smooth))
        return s
    def merge(s, b, fn=None):
        o = len(s.v); s.v += [tuple(fn(v)) if fn else v for v in b.v]
        s.f += [tuple(i + o for i in f) for f in b.f]; s.a += b.a; return s
    def flipped(s):
        b = Buf(); b.v = list(s.v); b.f = [tuple(reversed(f)) for f in s.f]; b.a = list(s.a); return b
    def tris(s): return sum(len(f) - 2 for f in s.f)

def link(o):
    bpy.context.scene.collection.objects.link(o); return o

def buf_object(name, buf, sharp=42., mat=None, attrs=True):
    used = sorted({i for f in buf.f for i in f}); remap = {i: k for k, i in enumerate(used)}
    me = bpy.data.meshes.new(name); me.from_pydata([G2B(buf.v[i]) for i in used], [], [tuple(remap[i] for i in f) for f in buf.f]); me.update()
    if attrs:
        col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); uv0 = me.uv_layers.new(name='pbr0'); uv1 = me.uv_layers.new(name='pbr1')
        for p in me.polygons:
            a = buf.a[p.index]; p.use_smooth = bool(a[7])
            for li in p.loop_indices:
                col.data[li].color = (a[0], a[1], a[2], 1.); uv0.data[li].uv = (a[3], 1. - a[4]); uv1.data[li].uv = (a[5], 1. - a[6])
        me.color_attributes.active_color = col
        try: me.color_attributes.render_color_index = 0
        except Exception: pass
    else:
        for p in me.polygons: p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    lim = math.radians(sharp)
    for e in bm.edges:
        if len(e.link_faces) == 2:
            try:
                if e.calc_face_angle(0.) > lim: e.smooth = False
            except Exception: pass
    bm.to_mesh(me); bm.free(); me.validate(); me.update()
    if mat: me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))

def raw_object(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata([G2B(v) for v in verts], [], faces); me.update()
    return link(bpy.data.objects.new(name, me))

def evaluated(o, name=None):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    return link(bpy.data.objects.new(name or (o.name + '_e'), me))

def kill(*objs):
    for o in objs:
        me = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0: bpy.data.meshes.remove(me)

def mesh_data(o):
    me = o.data
    return [B2G(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], [p.material_index for p in me.polygons]

def decimate(o, tris):
    me = o.data; cur = sum(len(p.vertices) - 2 for p in me.polygons)
    if cur <= tris: return o
    # two passes keep shapes better when the reduction is extreme (voxel meshes -> game meshes)
    if cur > tris * 12:
        m = o.modifiers.new('d0', 'DECIMATE'); m.ratio = tris * 6 / cur; m.use_collapse_triangulate = True
        r = evaluated(o, o.name); kill(o); o = r; cur = sum(len(p.vertices) - 2 for p in o.data.polygons)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = max(.0005, tris / cur); m.use_collapse_triangulate = True
    r = evaluated(o, o.name); kill(o); return r

def bvh_of(verts, faces): return BVHTree.FromPolygons([Vector(v) for v in verts], [list(f) for f in faces])
def cast(bvh, o, d, off=.006, dist=8.):
    d = Vector(d).normalized(); loc, nor, idx, dd = bvh.ray_cast(Vector(o), d, dist)
    if loc is None: return None
    if nor.dot(d) > 0: nor = -nor
    return tuple(loc + nor * off)

PANEL_DEPTH = [2]
def panel(buf, bvh, rows, d, off, col, rough=.5, metal=0., emis=0., kind=0., rowcols=None, jump=.25, smooth=True, depth=None):
    """rows: list of rows of ray origins (game coords). Projects along d onto bvh and adds the quads that land.
    Quads are split where the surface bulges through the flat quad, so panels hug curved bodies."""
    dv = Vector(d).normalized(); n = 0; depth = PANEL_DEPTH[0] if depth is None else depth
    def hit(o): return cast(bvh, o, d, off)
    def emit(O, H, mat, lvl):
        nonlocal n
        P = [Vector(h) for h in H]; t = [(P[k] - Vector(O[k])).dot(dv) for k in range(4)]
        if max(t) - min(t) > jump: return
        if lvl > 0:
            mids = [tuple((Vector(O[a]) + Vector(O[b])) / 2) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))]; oc = tuple(sum((Vector(o) for o in O), Vector()) / 4)
            hm = [hit(m) for m in mids]; hc = hit(oc)
            if hc is not None and all(h is not None for h in hm):
                dev = abs((Vector(hc) - sum(P, Vector()) / 4).dot(dv))
                for k, (a, b) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))): dev = max(dev, abs((Vector(hm[k]) - (P[a] + P[b]) / 2).dot(dv)))
                if dev > off * .6:
                    emit([O[0], mids[0], oc, mids[3]], [H[0], hm[0], hc, hm[3]], mat, lvl - 1); emit([mids[0], O[1], mids[1], oc], [hm[0], H[1], hm[1], hc], mat, lvl - 1)
                    emit([oc, mids[1], O[2], mids[2]], [hc, hm[1], H[2], hm[2]], mat, lvl - 1); emit([mids[3], oc, mids[2], O[3]], [hm[3], hc, hm[2], H[3]], mat, lvl - 1); return
        nrm = (P[2] - P[0]).cross(P[3] - P[1]); f = (0, 1, 2, 3) if nrm.dot(dv) < 0 else (3, 2, 1, 0)
        buf.add(H, [f], *mat, smooth); n += 1
    hits = [[hit(p) if p is not None else None for p in r] for r in rows]
    for j in range(len(rows) - 1):
        for i in range(len(rows[j]) - 1):
            q = [hits[j][i], hits[j][i + 1], hits[j + 1][i + 1], hits[j + 1][i]]
            if any(h is None for h in q): continue
            c = col if rowcols is None else rowcols[j]
            mat = c if isinstance(c, tuple) and len(c) == 5 else (c, rough, metal, emis, kind)
            emit([rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]], q, mat, depth)
    return n

def box(cx, cy, cz, sx, sy, sz):
    x, y, z = sx / 2, sy / 2, sz / 2
    v = [(cx - x, cy - y, cz - z), (cx + x, cy - y, cz - z), (cx + x, cy + y, cz - z), (cx - x, cy + y, cz - z),
         (cx - x, cy - y, cz + z), (cx + x, cy - y, cz + z), (cx + x, cy + y, cz + z), (cx - x, cy + y, cz + z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f

def lathe_y(profile, seg, cap_top=False, cap_bot=False, a0=0., a1=math.tau, ox=0., oz=0.):
    """profile: [(r, y)] bottom->top, revolved round the Y axis. Outward-facing."""
    full = abs(a1 - a0 - math.tau) < 1e-6; n = seg if full else seg + 1; v = []; f = []
    for (r, y) in profile:
        for i in range(n):
            a = a0 + (a1 - a0) * i / seg; v.append((ox + r * math.sin(a), y, oz + r * math.cos(a)))
    for j in range(len(profile) - 1):
        for i in range(seg):
            a = j * n + i; b = j * n + (i + 1) % n if full else j * n + i + 1
            f.append((a, b, b + n, a + n))
    if cap_top: f.append(tuple((len(profile) - 1) * n + i for i in range(n)))
    if cap_bot: f.append(tuple(reversed([i for i in range(n)])))
    return v, f

def lathe_x(profile, seg, cap_out=False):
    """profile: [(r, x)] revolved round the X axis; ordered so faces point outward (+r)."""
    v = []; f = []; n = seg
    for (r, x) in profile:
        for i in range(n):
            a = math.tau * i / seg; v.append((x, r * math.cos(a), r * math.sin(a)))
    for j in range(len(profile) - 1):
        for i in range(seg):
            a = j * n + i; b = j * n + (i + 1) % n
            f.append((a, b, b + n, a + n))
    if cap_out: f.append(tuple((len(profile) - 1) * n + i for i in range(n)))
    return v, f

def fix_normals(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.update()

def export_glb(path, objs):
    for o in bpy.context.scene.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=False, export_yup=True,
                              export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True,
                              export_materials='EXPORT', export_extras=True, export_normals=True, export_tangents=False, export_animations=False)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def material(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    return m

def quad_facing(buf, q, d, mat):
    P = [Vector(p) for p in q]; n = (P[1] - P[0]).cross(P[3] - P[0])
    buf.add(q, [(0, 1, 2, 3) if n.dot(Vector(d)) > 0 else (3, 2, 1, 0)], *mat)
