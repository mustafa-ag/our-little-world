# Shared helpers for the europe agent's Cartoon ("style B") places: Westminster, West End, Amman, Frankfurt, Oadby.
# exec()'d by each tools/3d/kit/style_<place>_fn.py (with SCN set) before it builds. Everything is in GAME coordinates
# (x right, y up, z south); G() turns them into Blender's (x, -z, y) and the y-up glTF export turns them back, so the GLB
# goes into the game at the origin, unrotated (same as Mama's house, tools/3d/kit/style_mamahouse_fn.py, whose shape
# helpers lathe/tube/cushion/leaf/extrude2d are repeated here).
# Repeated small parts (windows, doors, chimneys, pinnacles, balusters, lamps) are linked duplicates under an empty
# ("I_<name>") and are exported with EXT_mesh_gpu_instancing: one draw call and one copy of the mesh each.
import bpy, bmesh, math, os, random, json
from math import sin, cos, pi, atan2, hypot
from mathutils import Vector, Matrix

KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
OUT = os.path.join(KIT, 'preview')
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes.get(SCN)
if sc:
    _old = [o for o in sc.objects]
    _me = {o.data for o in _old if o.type == 'MESH' and o.data and o.data.users <= 1}
    bpy.data.batch_remove(_old)
    bpy.data.batch_remove([m for m in _me if m.users == 0])
else:
    sc = bpy.data.scenes.new(SCN)
bpy.context.window.scene = sc
col = sc.collection
PFX = SCN.replace('style_', '')[:6] + '_'   # material / mesh name prefix, unique per place


def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)


MATS = {}


def mat(name, rgb, rough=.5, coat=0.0, sheen=0.0, emit=0.0, spec=.45, metal=0.0, alpha=1.0, vcol=False):
    key = PFX + name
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
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
    if emit:
        b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = emit
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    if vcol:
        vc = nt.nodes.new('ShaderNodeVertexColor')
        vc.layer_name = 'Col'
        nt.links.new(vc.outputs[0], b.inputs['Base Color'])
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
    if m is not None:
        me.materials.append(m)
    return o


def mesh_from(name, verts, faces, smooth=True, fix=True, sharp=40):
    me = bpy.data.meshes.new(name)
    me.from_pydata([G(*v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    if fix:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sharp:
        lim = math.radians(sharp)
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > lim:
                e.smooth = False
    for f in bm.faces:
        f.smooth = smooth
    bm.to_mesh(me)
    bm.free()
    return me


def mk(name, verts, faces, m, smooth=True, fix=True, sharp=40):
    return link(name, mesh_from(name, verts, faces, smooth, fix, sharp), m)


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


def lathe(prof, seg=24, a0=0.0):
    V, F = [], []
    for r, y in prof:
        for k in range(seg):
            a = a0 + k / seg * 2 * pi
            V.append((r * cos(a), y, r * sin(a)))
    for i in range(len(prof) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F.append((a, a + seg, b + seg, b))
    return V, F


def put_lathe(name, prof, m, pos, seg=24, a0=0.0, **kw):
    V, F = lathe(prof, seg, a0)
    return mk(name, xf(V, pos, **kw), F, m)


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
            F.append((a, b, b + seg, a + seg))
    if cap:
        F.append(tuple(range(seg))[::-1])
        F.append(tuple(range((n - 1) * seg, n * seg)))
    return V, F


def put_tube(name, path, radii, m, seg=8, cap=True):
    V, F = tube(path, radii, seg, cap)
    return mk(name, V, F, m)


def ball(name, x, y, z, r, m, s=(1, 1, 1), seg=12):
    prof = [(r * sin(a), -r * cos(a)) for a in [i / seg * pi for i in range(seg + 1)]]
    V, F = lathe(prof, seg)
    return mk(name, xf(V, (x, y, z), s=s), F, m)


def extrude2d(pts, depth):
    n = len(pts)
    V = [(x, y, -depth / 2) for x, y in pts] + [(x, y, depth / 2) for x, y in pts]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        F.append((i, j, j + n, i + n))
    return V, F


def frame2d(outer, inner, depth, z0=0.0):
    """a flat frame between two outlines with the same point count (local xy), thickness along +z from z0"""
    n = len(outer)
    V = [(x, y, z0) for x, y in outer] + [(x, y, z0) for x, y in inner] + [(x, y, z0 + depth) for x, y in outer] + [(x, y, z0 + depth) for x, y in inner]
    F = []
    for i in range(n):
        j = (i + 1) % n
        F.append((2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i))   # front
        F.append((i, j + 0, 2 * n + j, 2 * n + i)[::-1])          # outer side
        F.append((n + i, n + j, 3 * n + j, 3 * n + i))            # inner side
    return V, F


def rbox(sx, sy, sz, bev=0.0, seg=2):
    """a box centred on its base middle (y from 0 to sy), rounded edges; returns V, F in local coords"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(sx, sz, sy), verts=bm.verts)          # blender axes: x, -z, y
    bmesh.ops.translate(bm, vec=(0, 0, sy / 2), verts=bm.verts)
    bev = min(bev, sx / 2.05, sy / 2.05, sz / 2.05)
    if bev > 0.001:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bev, segments=seg, affect='EDGES', profile=.5, clamp_overlap=True)
    V = [(v.co.x, v.co.z, -v.co.y) for v in bm.verts]
    F = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return V, F


def obox(name, pos, sx, sy, sz, m, yaw=0.0, bev=.04, seg=2, pitch=0.0, roll=0.0):
    V, F = rbox(sx, sy, sz, bev, seg)
    return mk(name, xf(V, pos, yaw, pitch, roll), F, m)


def box(name, x0, z0, x1, z1, y0, y1, m, bev=.05, seg=2):
    return obox(name, ((x0 + x1) / 2, y0, (z0 + z1) / 2), abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), m, 0, bev, seg)


def leaf(L, Wd, curl=.35, fold=.25, n=6, mw=2):
    V, F = [], []
    for i in range(n + 1):
        u = i / n
        hw = Wd / 2 * (sin(pi * u) ** .8)
        for j in range(-mw, mw + 1):
            v = j / mw
            V.append((v * hw, fold * abs(v) * hw - curl * L * u * u, u * L))
    cols = 2 * mw + 1
    for i in range(n):
        for j in range(cols - 1):
            a = i * cols + j
            F.append((a, a + 1, a + cols + 1, a + cols))
    return V, F


# ---------------- merged builders (many small parts into one mesh, by material) ----------------
class Acc:
    """collects V/F per material and makes one object per material at the end (fewer objects in Blender)"""
    def __init__(self, name):
        self.name, self.parts = name, {}

    def add(self, m, V, F):
        p = self.parts.setdefault(m.name, [m, [], []])
        o = len(p[1])
        p[1].extend(V)
        p[2].extend(tuple(i + o for i in f) for f in F)

    def done(self, sharp=40, soft=()):
        """soft: material names (without prefix) shaded smooth all over: mouldings read rounder and cost fewer vertices"""
        objs = []
        for k, (m, V, F) in self.parts.items():
            if V:
                objs.append(mk(self.name + '_' + k, V, F, m, sharp=0 if k[len(PFX):] in soft else sharp))
        self.parts = {}
        return objs


# ---------------- instancing ----------------
PROTO = {}   # key -> mesh
PLACE = {}   # key -> list of (pos, yaw, scale)


def proto(key, parts):
    """parts: list of (V, F) in local game coords, all one material (the material is given by the key's entry)"""
    if key in PROTO:
        return PROTO[key]
    V, F = [], []
    for v, f in parts:
        o = len(V)
        V.extend(v)
        F.extend(tuple(i + o for i in ff) for ff in f)
    return V, F


def make_proto(key, m, parts, smooth=True, sharp=40):
    """one mesh object 'P_<key>' at the origin (hidden in renders; exported, then turned into GPU instances by
    tools/3d/kit/glb_instance.py from the list saved next to the GLB)"""
    V, F = [], []
    for v, f in parts:
        o = len(V)
        V.extend(v)
        F.extend(tuple(i + o for i in ff) for ff in f)
    me = mesh_from(PFX + 'p_' + key, V, F, smooth, True, sharp)
    me.materials.append(m)
    ob = bpy.data.objects.new('P_' + key, me)
    col.objects.link(ob)
    ob.hide_render = True
    ob['apart'] = 'P_' + key
    ob['pkey'] = key
    PROTO[key] = ob
    PLACE.setdefault(key, [])
    return ob


def inst(key, pos, yaw=0.0, s=1.0):
    PLACE[key].append((pos, yaw, s))


ALL_INST = {}


def _gn_group(key, ob):
    nm = PFX + 'inst_' + key
    ng = bpy.data.node_groups.get(nm)
    if ng:
        bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new(nm, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    iop = N.new('GeometryNodeInstanceOnPoints')
    oi = N.new('GeometryNodeObjectInfo')
    oi.transform_space = 'ORIGINAL'
    ya = N.new('GeometryNodeInputNamedAttribute')
    ya.data_type = 'FLOAT'
    ya.inputs['Name'].default_value = 'yaw'
    sa = N.new('GeometryNodeInputNamedAttribute')
    sa.data_type = 'FLOAT_VECTOR'
    sa.inputs['Name'].default_value = 'scl'
    cx = N.new('ShaderNodeCombineXYZ')
    er = N.new('FunctionNodeEulerToRotation')
    oi.inputs['Object'].default_value = ob
    L.new(gi.outputs[0], iop.inputs['Points'])
    L.new(oi.outputs['Geometry'], iop.inputs['Instance'])
    L.new(ya.outputs['Attribute'], cx.inputs['Z'])
    L.new(cx.outputs[0], er.inputs[0])
    L.new(er.outputs[0], iop.inputs['Rotation'])
    L.new(sa.outputs['Attribute'], iop.inputs['Scale'])
    L.new(iop.outputs[0], go.inputs[0])
    return ng


def flush_instances():
    """renders: one point cloud per part, instanced by geometry nodes (few objects, fast). export: the lists are kept in
    ALL_INST (game coords) for glb_instance.py"""
    n = 0
    for key, lst in PLACE.items():
        if not lst:
            continue
        ALL_INST.setdefault(key, [])
        for (p, y, s_) in lst:
            sx, sy, sz = (s_, s_, s_) if not isinstance(s_, tuple) else s_
            ALL_INST[key].append([round(p[0], 3), round(p[1], 3), round(p[2], 3), round(y, 4), sx, sy, sz])
        n += len(lst)
        pc = globals().get('PV_C')       # renders: only the parts near the shot (keeps the shared Blender light)
        if pc:
            lst = [e for e in lst if (e[0][0] - pc[0]) ** 2 + (e[0][2] - pc[1]) ** 2 < pc[2] ** 2]
        if globals().get('EXPORT') or not lst:
            lst.clear()
            continue
        me = bpy.data.meshes.new(PFX + 'pts_' + key)
        me.from_pydata([G(*p) for p, y, s_ in lst], [], [])
        ya = me.attributes.new('yaw', 'FLOAT', 'POINT')
        sa = me.attributes.new('scl', 'FLOAT_VECTOR', 'POINT')
        for i, (p, y, s_) in enumerate(lst):
            ya.data[i].value = y
            sx, sy, sz = (s_, s_, s_) if not isinstance(s_, tuple) else s_
            sa.data[i].vector = (sx, sz, sy)
        ob = bpy.data.objects.new('IP_' + key, me)
        col.objects.link(ob)
        ob['preview'] = 1
        md = ob.modifiers.new('inst', 'NODES')
        md.node_group = _gn_group(key, PROTO[key])
        lst.clear()
    return n


# ---------------- polygons (game x,z) ----------------
def area2(r):
    a = 0
    for i in range(len(r)):
        p, q = r[i], r[(i + 1) % len(r)]
        a += p[0] * q[1] - q[0] * p[1]
    return a / 2


def in_ring(x, z, r):
    ins = False
    n = len(r)
    j = n - 1
    for i in range(n):
        xi, zi = r[i]
        xj, zj = r[j]
        if (zi > z) != (zj > z) and x < (xj - xi) * (z - zi) / (zj - zi) + xi:
            ins = not ins
        j = i
    return ins


def in_poly(x, z, poly):
    ins = False
    for r in poly:
        if in_ring(x, z, r):
            ins = not ins
    return ins


def clean_ring(r, tol=.35):
    """drop repeated / very close points and nearly straight corners"""
    out = []
    for p in r:
        if not out or hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > tol:
            out.append(list(p))
    if len(out) > 3 and hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < tol:
        out.pop()
    changed = True
    while changed and len(out) > 3:
        changed = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            ux, uz, vx, vz = b[0] - a[0], b[1] - a[1], c[0] - b[0], c[1] - b[1]
            lu, lv = hypot(ux, uz), hypot(vx, vz)
            if lu < 1e-6 or lv < 1e-6 or abs(ux * vz - uz * vx) / (lu * lv) < .04 and ux * vx + uz * vz > 0:
                out.pop(i)
                changed = True
                break
    return out


def ccw(r):
    """counter-clockwise in the (x, z) plane as drawn with z down = positive area2"""
    return r if area2(r) > 0 else r[::-1]


def offset_ring(r, d, maxm=2.5):
    """move every edge outwards by d (negative: inwards); r must be ccw (area2 > 0). Mitre clamped."""
    n = len(r)
    out = []
    for i in range(n):
        a, b, c = r[i - 1], r[i], r[(i + 1) % n]
        e1 = (b[0] - a[0], b[1] - a[1])
        e2 = (c[0] - b[0], c[1] - b[1])
        l1, l2 = hypot(*e1) or 1, hypot(*e2) or 1
        # outward normal of a ccw ring (area2 > 0 with x right, z down): (dz, -dx)
        n1 = (e1[1] / l1, -e1[0] / l1)
        n2 = (e2[1] / l2, -e2[0] / l2)
        mx, mz = n1[0] + n2[0], n1[1] + n2[1]
        ml = hypot(mx, mz)
        if ml < 1e-6:
            mx, mz, ml = n1[0], n1[1], 1
        mx, mz = mx / ml, mz / ml
        cosh = mx * n1[0] + mz * n1[1]
        k = d / max(cosh, 1 / maxm)
        out.append([b[0] + mx * k, b[1] + mz * k])
    return out


def segs_cross(p1, p2, p3, p4):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2, d3, d4 = o(p3, p4, p1), o(p3, p4, p2), o(p1, p2, p3), o(p1, p2, p4)
    return (d1 > 0) != (d2 > 0) and (d3 > 0) != (d4 > 0)


def simple(r):
    n = len(r)
    if n > 60:
        return True
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]
        for j in range(i + 2, n):
            if (j + 1) % n == i:
                continue
            if segs_cross(a, b, r[j], r[(j + 1) % n]):
                return False
    return True


def inset_ok(r, d):
    """an inset ring that stays simple and keeps its orientation, or None"""
    q = offset_ring(r, -d)
    if area2(q) <= area2(r) * .15 or not simple(q):
        return None
    for (x, z) in q:
        if not in_ring(x, z, r):
            return None
    return q


def obb(r):
    """oriented box along the longest edge: ang, centre, half sizes, fill ratio"""
    best, ang = 0, 0
    for i in range(len(r)):
        a, b = r[i], r[(i + 1) % len(r)]
        L = hypot(b[0] - a[0], b[1] - a[1])
        if L > best:
            best, ang = L, atan2(b[1] - a[1], b[0] - a[0])
    c, s = cos(ang), sin(ang)
    us = [x * c + z * s for x, z in r]
    vs = [-x * s + z * c for x, z in r]
    x0, x1, z0, z1 = min(us), max(us), min(vs), max(vs)
    cu, cv = (x0 + x1) / 2, (z0 + z1) / 2
    W, D = x1 - x0, z1 - z0
    return dict(ang=ang, cx=cu * c - cv * s, cz=cu * s + cv * c, W=W, D=D, fill=abs(area2(r)) / max(W * D, 1e-6))


# ---------------- prisms, walls, roofs ----------------
def prism_vf(r, y0, y1, top=True, bottom=False):
    n = len(r)
    V = [(x, y0, z) for x, z in r] + [(x, y1, z) for x, z in r]
    F = []
    for i in range(n):
        j = (i + 1) % n
        F.append((i, j, n + j, n + i))
    if top:
        F.append(tuple(range(n, 2 * n)))
    if bottom:
        F.append(tuple(range(n))[::-1])
    return V, F


def prism(name, r, y0, y1, m, top=True, acc=None, bev=0.0):
    V, F = prism_vf(r, y0, y1, top)
    if acc is not None:
        acc.add(m, V, F)
        return None
    o = mk(name, V, F, m)
    if bev:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        ed = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > .5 and len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(25)]
        if ed:
            bmesh.ops.bevel(bm, geom=ed, offset=bev, segments=2, affect='EDGES', profile=.5, clamp_overlap=True)
        for f in bm.faces:
            f.smooth = True
        bm.to_mesh(o.data)
        bm.free()
    return o


def band(r, y0, y1, out, m, acc, top=True, mask=None):
    """a projecting band (plinth, string course, cornice) around a ring: outer face, top and underside lips;
    mask[i] False skips edge i (party walls)"""
    q = offset_ring(r, out)
    n = len(r)
    V, F = [], []
    for (x, z) in q:
        V.append((x, y0, z))
    for (x, z) in q:
        V.append((x, y1, z))
    for (x, z) in r:
        V.append((x, y0, z))
    for (x, z) in r:
        V.append((x, y1, z))
    for i in range(n):
        j = (i + 1) % n
        if mask is not None and not mask[i]:
            continue
        F.append((i, j, n + j, n + i))                         # face
        F.append((2 * n + i, 2 * n + j, j, i))                 # underside
        if top:
            F.append((n + i, n + j, 3 * n + j, 3 * n + i))     # top
    acc.add(m, V, F)


def rounded_band(r, y, h, out, m, acc, steps=3, mask=None):
    """a cornice with a rounded (ovolo) front and a flat top: a chunky toy moulding"""
    n = len(r)
    V, F = [], []
    for k in range(steps + 1):
        a = k / steps * pi / 2
        for (x, z) in offset_ring(r, max(out * sin(a), .002)):
            V.append((x, y + h * (1 - cos(a)), z))
    for (x, z) in r:
        V.append((x, y + h, z))
    for k in range(steps + 1):
        for i in range(n):
            if mask is not None and not mask[i]:
                continue
            j = (i + 1) % n
            F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    acc.add(m, V, F)


def hip_roof(o, y, pitch, m, acc, over=.45, fascia=None, fh=.35):
    """a hipped roof over an oriented box o (from obb) at height y"""
    c, s = cos(o['ang']), sin(o['ang'])
    W, D = o['W'] / 2 + over, o['D'] / 2 + over
    ax = W >= D
    H = min(W, D) * pitch
    ridge = abs(W - D)
    P = lambda u, v, h: (o['cx'] + u * c - v * s, y + h, o['cz'] + u * s + v * c)
    A, B, C, Dd = P(-W, -D, 0), P(W, -D, 0), P(W, D, 0), P(-W, D, 0)
    R1, R2 = (P(-ridge, 0, H), P(ridge, 0, H)) if ax else (P(0, -ridge, H), P(0, ridge, H))
    V = [A, B, C, Dd, R1, R2]
    if ax:
        F = [(0, 4, 5, 1), (2, 5, 4, 3), (1, 5, 2), (3, 4, 0)]
    else:
        F = [(1, 4, 5, 2), (3, 5, 4, 0), (0, 4, 1), (2, 5, 3)]
    # underside
    F.append((0, 1, 2, 3)[::-1])
    acc.add(m, V, F)
    if fascia is not None:
        r = [[A[0], A[2]], [B[0], B[2]], [C[0], C[2]], [Dd[0], Dd[2]]]
        if area2(r) < 0:
            r = r[::-1]
        band(r, y - fh, y + .02, .02, fascia, acc)
    return H, ax, ridge


def mansard(r, y, rise, inset, m, top_m, acc, ridge_m=None):
    """a steep roof band all round an arbitrary footprint plus a flat top; falls back to a flat roof"""
    q = inset_ok(r, inset)
    if q is None:
        q = inset_ok(r, inset * .5)
        rise *= .5
    if q is None:
        acc.add(top_m, [(x, y + .02, z) for x, z in r], [tuple(range(len(r)))])
        return None
    n = len(r)
    V = [(x, y, z) for x, z in r] + [(x, y + rise, z) for x, z in q]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    acc.add(m, V, F)
    acc.add(top_m, [(x, y + rise, z) for x, z in q], [tuple(range(n))])
    if ridge_m is not None:
        band(q, y + rise - .05, y + rise + .25, .12, ridge_m, acc)
    return q


def line_spans(r, ang, v):
    """where the line {u along ang, offset v} is inside ring r: list of (u0, u1)"""
    c, s_ = cos(ang), sin(ang)
    us = []
    n = len(r)
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]
        va, vb = -a[0] * s_ + a[1] * c, -b[0] * s_ + b[1] * c
        if (va > v) != (vb > v):
            t = (v - va) / (vb - va)
            ua, ub = a[0] * c + a[1] * s_, b[0] * c + b[1] * s_
            us.append(ua + (ub - ua) * t)
    us.sort()
    return [(us[i], us[i + 1]) for i in range(0, len(us) - 1, 2)]


def ridge_roofs(r, y, m, acc, width=10.0, rise=4.5, gap=.6, minlen=6.0, ridge_m=None, ang=None):
    """rows of gabled roofs over a (big, flat) roof area r: a roofscape instead of one flat lid"""
    o = obb(r)
    ang = o['ang'] if ang is None else ang
    c, s_ = cos(ang), sin(ang)
    vs = [-x * s_ + z * c for x, z in r]
    v = min(vs) + width / 2 + .3
    out = []
    while v < max(vs) - width / 2 * .6:
        spans = None
        for dv in (0, -width * .3, width * .3):
            sp = line_spans(r, ang, v + dv)
            spans = sp if spans is None else [(max(a0, b0), min(a1, b1)) for (a0, a1) in spans for (b0, b1) in sp if min(a1, b1) - max(a0, b0) > 0]
        for u0, u1 in spans:
            u0, u1 = u0 + gap, u1 - gap
            if u1 - u0 < minlen:
                continue
            hw = width / 2
            P = lambda u, vv, h: (u * c - vv * s_, y + h, u * s_ + vv * c)
            V = [P(u0, v - hw, 0), P(u1, v - hw, 0), P(u1, v + hw, 0), P(u0, v + hw, 0), P(u0, v, rise), P(u1, v, rise)]
            F = [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)]
            acc.add(m, V, F)
            out.append((P(u0, v, rise), P(u1, v, rise)))
        v += width
    if ridge_m is not None:
        for a, b in out:
            V, F = tube([a, b], .22, 6, True)
            acc.add(ridge_m, V, F)
    return out


def edges_out(r):
    """walk the edges of a ccw ring: (a, b, length, ux, uz, nx, nz, yaw_facing_out)"""
    n = len(r)
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = hypot(dx, dz)
        if L < .05:
            continue
        ux, uz = dx / L, dz / L
        nx, nz = uz, -ux
        yield a, b, L, ux, uz, nx, nz, atan2(nx, nz)


# ---------------- cartoon greenery kit ----------------
# K_* objects are not placed in the world: the game copies the instance matrices of its own shrubs, hedges and trees
# onto them (europe_v20.js euVeg), so the greenery keeps exactly the same places (and the trees their collision).
def blob_vf(r, seg=10, rings=7, lump=.12, seed=0.0, flat=.85):
    V, F = [], []
    V.append((0, -r * flat, 0))
    for i in range(1, rings):
        t = i / rings * pi
        for k in range(seg):
            a = k / seg * 2 * pi
            n = 1 + lump * (sin(3 * a + seed * 7.1 + i) * cos(2 * t + seed * 3.3) + .5 * sin(5 * a - seed * 2.3 + 2 * i))
            V.append((r * sin(t) * cos(a) * n, -r * cos(t) * n * flat, r * sin(t) * sin(a) * n))
    V.append((0, r * flat * 1.05, 0))
    for k in range(seg):
        F.append((0, 1 + (k + 1) % seg, 1 + k))
    for i in range(rings - 2):
        for k in range(seg):
            a, b = 1 + i * seg + k, 1 + i * seg + (k + 1) % seg
            F.append((a, b, b + seg, a + seg))
    top = len(V) - 1
    base = 1 + (rings - 2) * seg
    for k in range(seg):
        F.append((base + k, base + (k + 1) % seg, top))
    return V, F


def shade_by_height(ob, lo, hi, c0, c1):
    """vertex colours: c0 at the bottom (game y lo) to c1 at the top: a soft toy gradient on foliage"""
    me = ob.data
    ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        t = min(1, max(0, (v.co.z - lo) / max(hi - lo, 1e-3)))
        ca.data[i].color = tuple(c0[j] + (c1[j] - c0[j]) * t for j in range(3)) + (1,)


def kit_part(name, m, parts, lo=None, hi=None, c0=None, c1=None):
    V, F = [], []
    for v, f in parts:
        o = len(V)
        V.extend(v)
        F.extend(tuple(i + o for i in ff) for ff in f)
    ob = mk('K_' + name, V, F, m, sharp=0)
    ob['apart'] = 'K_' + name
    ob.hide_render = True
    if c0:
        shade_by_height(ob, lo, hi, c0, c1)
    return ob


def veg_kit(leaf_rgb=(84, 176, 72), hedge_rgb=(60, 150, 70), bark_rgb=(130, 88, 60), flower_rgb=(255, 120, 170)):
    """a puffy shrub, a flowering shrub, a hedge and a tree (trunk with branches + a canopy of lumpy puffs);
    foliage colour lives in the vertex colours (a darker underside, sunny top)"""
    rnd = random.Random(7)
    leaf = mat('leafV', (255, 255, 255), .55, coat=.15, sheen=.3, vcol=True)
    bark = mat('barkV', (255, 255, 255), .7, vcol=True)
    flower = mat('flowerK', flower_rgb, .5, coat=.2)
    L = [((v / 255) ** 2.2) for v in leaf_rgb]
    Hc = [((v / 255) ** 2.2) for v in hedge_rgb]
    B = [((v / 255) ** 2.2) for v in bark_rgb]
    lo_c, hi_c = tuple(L[i] * (.5, .62, .45)[i] for i in range(3)), tuple(min(1, L[i] * (1.15, 1.12, .95)[i]) for i in range(3))
    leafD = leaf
    P = []
    for k in range(7):
        a = k / 7 * 2 * pi + rnd.random()
        rr = .55 if k else 0
        r = .55 + rnd.random() * .2 if k else .75
        V, F = blob_vf(r, 9, 6, .1, k)
        P.append((xf(V, (rr * cos(a), r * .85 + (.25 if not k else 0), rr * sin(a))), F))
    kit_part('shrub', leaf, P, 0, 1.4, lo_c, hi_c)
    kit_part('shrubF', leaf, P, 0, 1.4, lo_c, hi_c)
    P = []
    for k in range(9):
        a = rnd.random() * 2 * pi
        rr = rnd.random() * .7
        x, z = rr * cos(a), rr * sin(a)
        y = 1.0 + .25 * (1 - rr) + rnd.random() * .1
        for j in range(5):
            b = j / 5 * 2 * pi
            V, F = lathe([(0, 0), (.06, .01), (.07, .025), (0, .035)], 6)
            P.append((xf(V, (x + cos(b) * .07, y, z + sin(b) * .07)), F))
    kit_part('shrubF_fl', flower, P)
    P = []
    V, F = rbox(2.5, 1.0, 1.15, .32, 3)
    P.append((xf(V, (0, -.05, 0)), F))
    for k in range(6):
        V, F = blob_vf(.34 + rnd.random() * .08, 8, 5, .12, k)
        P.append((xf(V, (-1.0 + k * .4, .95, (rnd.random() - .5) * .3)), F))
    kit_part('hedge', leafD, P, 0, 1.3, tuple(Hc[i] * .55 for i in range(3)), tuple(min(1, Hc[i] * 1.15) for i in range(3)))
    # tree: tapered trunk with three branches, root flare, a canopy of puffs
    P = []
    V, F = lathe([(.55, 0), (.38, .25), (.3, .8), (.26, 3.2), (.22, 4.4), (0, 4.6)], 8)
    P.append((V, F))
    for k, (a, l) in enumerate(((0.3, 1.7), (2.4, 1.5), (4.3, 1.6))):
        V, F = tube([(0, 3.0 + k * .4, 0), (cos(a) * l * .5, 3.8 + k * .4, sin(a) * l * .5), (cos(a) * l, 4.5 + k * .3, sin(a) * l)], [.16, .1, .05], 6, True)
        P.append((V, F))
    kit_part('trunk', bark, P, 0, 5, tuple(B[i] * .7 for i in range(3)), tuple(B[i] * 1.05 for i in range(3)))
    P = []
    pts = [(0, 6.4, 0, 2.3), (1.5, 5.6, .6, 1.6), (-1.4, 5.7, .9, 1.55), (.3, 5.5, -1.6, 1.6), (-1.1, 6.9, -.8, 1.5),
           (1.2, 7.0, -.6, 1.45), (.2, 7.9, .4, 1.4), (-.3, 5.0, 1.7, 1.2), (1.9, 6.4, 1.6, 1.1)]
    for k, (x, y, z, r) in enumerate(pts):
        V, F = blob_vf(r, 12, 8, .1, k)
        P.append((xf(V, (x * .95, y, z * .95)), F))
    kit_part('crown', leaf, P, 3.2, 9.2, lo_c, hi_c)


# ---------------- light, render, export ----------------
def setup_world(sun_rot=(0, 52, 30), sun_e=4.5, sky=(150, 200, 255), sky_s=.9, exposure=.15):
    ld = bpy.data.lights.get(PFX + 'sun') or bpy.data.lights.new(PFX + 'sun', 'SUN')
    ld.energy = sun_e
    ld.color = (1, .93, .82)
    ld.angle = math.radians(3)
    sun = bpy.data.objects.new(PFX + 'sun', ld)
    col.objects.link(sun)
    sun.rotation_euler = tuple(math.radians(a) for a in sun_rot)
    w = bpy.data.worlds.get(PFX + 'world') or bpy.data.worlds.new(PFX + 'world')
    sc.world = w
    w.use_nodes = True
    bgn = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    bgn.inputs[0].default_value = lin(sky)
    bgn.inputs[1].default_value = sky_s
    sc.render.engine = 'BLENDER_EEVEE'
    for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('gtao_distance', 2.0),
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
    sc.view_settings.exposure = exposure
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, globals().get('RES', 100)
    sc.render.use_compositing = False
    sc.render.film_transparent = False
    return sun


def shoot(name, loc, target, lens=24, clip=2000):
    cam = sc.objects.get(PFX + 'cam')
    if cam is None:
        cd = bpy.data.cameras.new(PFX + 'cam')
        cam = bpy.data.objects.new(PFX + 'cam', cd)
        col.objects.link(cam)
    cam.data.lens = lens
    cam.data.clip_end = clip
    sc.camera = cam
    cam.location = G(*loc)
    cam.rotation_euler = (G(*target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    return sc.render.filepath


def export_glb(path):
    """join by material (protos 'P_*' and objects marked 'apart' stay whole), drop preview-only things, export, and
    save the instance lists next to the GLB (<path>.inst.json) for glb_instance.py"""
    for o in list(col.objects):
        if o.get('preview') or (o.get('pkey') and not ALL_INST.get(o['pkey'])):
            bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in col.objects if o.type == 'MESH']
    groups = {}
    for o in meshes:
        k = o.get('apart') or o.data.materials[0].name
        groups.setdefault(k, []).append(o)
    for k, objs in groups.items():
        if len(objs) > 1:
            with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, selected_objects=objs):
                bpy.ops.object.join()
        if not objs[0].get('pkey'):
            objs[0].name = k
            objs[0].data.name = k
    kw = {}
    if globals().get('DRACO', True):   # the game's loader has a Draco decoder since v20 (neighbourhoods_v20.js)
        kw = dict(export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                  export_draco_position_quantization=14, export_draco_normal_quantization=10)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_active_scene=True, export_apply=True, export_yup=True,
                              export_animations=False, export_lights=False, export_cameras=False, export_extras=False, **kw)
    json.dump(ALL_INST, open(path + '.inst.json', 'w'))
    tris = inst_tris = 0
    for o in col.objects:
        if o.type != 'MESH':
            continue
        t = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if o.get('pkey'):
            inst_tris += t * len(ALL_INST.get(o['pkey'], []))
        else:
            tris += t
    return {'export': path, 'bytes': os.path.getsize(path), 'groups': len(groups), 'tris': tris, 'inst_tris_drawn': inst_tris,
            'instances': sum(len(v) for v in ALL_INST.values())}
