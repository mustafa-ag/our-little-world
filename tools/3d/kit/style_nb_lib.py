# Shared helpers for the "neighbourhoods" Cartoon (style B) places: Silicon Oasis, Damac Lagoons, Yas Acres, Noya Plaza.
# exec()'d by tools/3d/kit/style_<place>_fn.py (it passes its globals). Everything is written in GAME coordinates
# (x right, y up, z) and turned into Blender's (x, -z, y) only when the meshes are made, so a GLB exported y-up goes into
# the game at the origin, unrotated.
# Geometry is not made as thousands of objects: every helper appends vertices/faces to one bucket per material (ACC),
# and finish() turns each bucket into a single mesh (few draw calls on her phone). Shading: all faces smooth, then
# edges sharper than 35 degrees are split, so rounded bevels read soft and big corners stay crisp.
import bpy, bmesh, math, os, json, random
from math import sin, cos, pi, atan2, hypot, sqrt
from mathutils import Vector, Matrix

KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
PREV = os.path.join(KIT, 'preview')
os.makedirs(PREV, exist_ok=True)


def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)


def G(x, y, z):
    return (x, -z, y)


# ---------------- scene ----------------
def nb_scene(name):
    sc = bpy.data.scenes.get(name)
    if sc:
        for o in list(sc.collection.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        sc = bpy.data.scenes.new(name)
    bpy.context.window.scene = sc
    return sc


# ---------------- materials ----------------
MATS = {}


def mat(name, rgb, rough=.55, coat=0.0, sheen=0.0, emit=0.0, spec=.45, metal=0.0, alpha=1.0):
    key = 'nb_' + name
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
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = c
    m.roughness = rough
    MATS[name] = m
    return name


# ---------------- buckets ----------------
ACC = {}
FR = [0.0, 0.0, 0.0]  # current frame: (ox, oz, rot) applied to everything added


def set_frame(ox=0.0, oz=0.0, rot=0.0):
    FR[0], FR[1], FR[2] = ox, oz, rot


def tw(o, lx, lz):
    """the game's toWorld(o, lx, lz)"""
    c, s = cos(o['rot']), sin(o['rot'])
    return (o['x'] + lx * c + lz * s, o['z'] - lx * s + lz * c)


def _fr(V):
    ox, oz, r = FR
    if ox == 0 and oz == 0 and r == 0:
        return V
    c, s = cos(r), sin(r)
    return [(ox + x * c + z * s, y, oz - x * s + z * c) for x, y, z in V]


def add(m, V, F, flat=False):
    a = ACC.setdefault(m, {'V': [], 'F': [], 'flat': []})
    n = len(a['V'])
    a['V'].extend(_fr(V))
    a['F'].extend(tuple(i + n for i in f) for f in F)
    a['flat'].extend([flat] * len(F))


def xf(V, pos=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
    """scale, roll (about z), pitch (about x), yaw (about y), then move (game coords)"""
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


def newell(P):
    nx = ny = nz = 0.0
    for i in range(len(P)):
        x0, y0, z0 = P[i]
        x1, y1, z1 = P[(i + 1) % len(P)]
        nx += (y0 - y1) * (z0 + z1)
        ny += (z0 - z1) * (x0 + x1)
        nz += (x0 - x1) * (y0 + y1)
    return nx, ny, nz


def face(m, P, want=None, flat=True):
    """one polygon (game coords); if want (a direction) is given the winding is made to face it"""
    if want is not None:
        n = newell(P)
        if n[0] * want[0] + n[1] * want[1] + n[2] * want[2] < 0:
            P = P[::-1]
    add(m, list(P), [tuple(range(len(P)))], flat)


# ---------------- primitives (local shapes in game coords) ----------------
_CACHE = {}


def _bm_out(bm):
    bm.normal_update()
    V = [(v.co.x, v.co.y, v.co.z) for v in bm.verts]
    F = [tuple(v.index for v in f.verts) for f in bm.faces]
    return V, F


def rbox_local(sx, sy, sz, bev=.05, seg=2):
    key = ('b', round(sx, 3), round(sy, 3), round(sz, 3), round(bev, 3), seg)
    if key in _CACHE:
        return _CACHE[key]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    bev = min(bev, sx / 2.05, sy / 2.05, sz / 2.05)
    if bev > .002 and seg > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bev, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    bm.verts.index_update()
    r = _bm_out(bm)
    bm.free()
    _CACHE[key] = r
    return r


def rbox(m, cx, cy, cz, sx, sy, sz, yaw=0.0, bev=.05, seg=2, pitch=0.0, roll=0.0):
    """rounded box centred at (cx,cy,cz), sizes along local x,y,z, turned by yaw"""
    V, F = rbox_local(sx, sy, sz, bev, seg)
    add(m, xf(V, (cx, cy, cz), yaw, pitch, roll), F)


def box(m, cx, cy, cz, sx, sy, sz, yaw=0.0):
    rbox(m, cx, cy, cz, sx, sy, sz, yaw, 0, 0)


def lathe_local(prof, seg=16):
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


def lathe(m, prof, pos, seg=16, yaw=0.0, s=1.0, pitch=0.0, roll=0.0):
    V, F = lathe_local(prof, seg)
    add(m, xf(V, pos, yaw, pitch, roll, s), F)


def ball(m, x, y, z, r, s=(1, 1, 1), seg=10, yaw=0.0):
    prof = [(r * sin(a), -r * cos(a)) for a in [i / (seg // 2 + 1) * pi for i in range(seg // 2 + 2)]]
    V, F = lathe_local(prof, seg)
    add(m, xf(V, (x, y, z), yaw, 0, 0, s), F)


def tube(m, path, radii, seg=8, cap=True):
    V, F = [], []
    n = len(path)
    P = [Vector(p) for p in path]
    up = Vector((0, 1, 0))
    prev = None
    for i in range(n):
        t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        if prev is None:
            ref = up if abs(t.dot(up)) < .9 else Vector((1, 0, 0))
            nx = t.cross(ref).normalized()
        else:
            nx = (prev - t * prev.dot(t)).normalized()
        prev = nx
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
    add(m, V, F)


BLOBMIN = [0]


def blob(m, x, y, z, r, s=(1, 1, 1), sub=1, seed=0, wob=.12):
    """a lumpy rounded ball (bushes, tree canopies); BLOBMIN[0] raises the subdivision for hero pieces"""
    sub = max(sub, BLOBMIN[0])
    key = ('ico', sub)
    if key not in _CACHE:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
        bm.verts.index_update()
        _CACHE[key] = _bm_out(bm)
        bm.free()
    V0, F = _CACHE[key]
    rr = random.Random(seed)
    ph = [rr.random() * 6.28 for _ in range(3)]
    V = []
    for vx, vy, vz in V0:
        k = 1 + wob * (sin(vx * 3.1 + ph[0]) * sin(vy * 2.7 + ph[1]) + .6 * sin(vz * 3.7 + ph[2]))
        V.append((x + vx * r * s[0] * k, y + vy * r * s[1] * k, z + vz * r * s[2] * k))
    add(m, V, F)


def leaf_local(L, Wd, curl=.35, fold=.25, n=7, mw=2, serr=0.0, droop=0.0):
    """a leaf along +z: pointed tip, folded on the midrib, curling down; serr>0 gives a feathered (frond) edge"""
    V, F = [], []
    for i in range(n + 1):
        u = i / n
        hw = Wd / 2 * (sin(pi * min(1, u * 1.0) ** .9) ** .7)
        if serr:
            hw *= 1 - serr * (i % 2)
        for j in range(-mw, mw + 1):
            v = j / mw
            x = v * hw
            y = fold * abs(v) * hw - curl * L * u * u - droop * abs(v) * hw * u
            V.append((x, y, u * L))
    cols = 2 * mw + 1
    for i in range(n):
        for j in range(cols - 1):
            a = i * cols + j
            F.append((a, a + cols, a + cols + 1, a + 1))
    return V, F


def leafm(m, pos, yaw, lift, L, Wd, roll=0.0, **kw):
    V, F = leaf_local(L, Wd, **kw)
    add(m, xf(V, pos, yaw=yaw, pitch=-lift, roll=roll), F)


def text_mesh(m, s, size, pos, yaw=0.0, extrude=.06, font=None, align='CENTER'):
    """3D letters standing up, facing local +z (then turned by yaw)"""
    cu = bpy.data.curves.new('nbt', 'FONT')
    cu.body = s
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = 0
    cu.resolution_u = 3
    cu.align_x = align
    cu.align_y = 'CENTER'
    try:
        cu.font = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf', check_existing=True)
    except Exception:
        pass
    o = bpy.data.objects.new('nbt', cu)
    bpy.context.scene.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).to_mesh()
    V = [(v.co.x, v.co.y, v.co.z) for v in me.vertices]
    F = [tuple(p.vertices) for p in me.polygons]
    o.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.curves.remove(cu)
    add(m, xf(V, pos, yaw), F)


# ---------------- 2D polygon helpers (game xz) ----------------
def area2(r):
    a = 0
    for i in range(len(r)):
        x0, z0 = r[i]
        x1, z1 = r[(i + 1) % len(r)]
        a += x0 * z1 - x1 * z0
    return a


def ccw(r):
    """orient so the outward normal of edge a->b is (dz, -dx)/L (the game's convention for area>0)"""
    r = [tuple(p) for p in r]
    if len(r) > 2 and r[0] == r[-1]:
        r = r[:-1]
    return r if area2(r) > 0 else r[::-1]


def centroid(r):
    return (sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))


def edges(r):
    out = []
    for i in range(len(r)):
        a, b = r[i], r[(i + 1) % len(r)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = hypot(dx, dz)
        if L < 1e-6:
            continue
        out.append((a, b, L, (dx / L, dz / L), (dz / L, -dx / L)))
    return out


def offset(r, d):
    """miter offset of a ccw ring, d>0 outward"""
    n = len(r)
    out = []
    for i in range(n):
        p0, p1, p2 = r[i - 1], r[i], r[(i + 1) % n]
        d1 = (p1[0] - p0[0], p1[1] - p0[1])
        d2 = (p2[0] - p1[0], p2[1] - p1[1])
        L1, L2 = hypot(*d1) or 1, hypot(*d2) or 1
        n1 = (d1[1] / L1, -d1[0] / L1)
        n2 = (d2[1] / L2, -d2[0] / L2)
        bx, bz = n1[0] + n2[0], n1[1] + n2[1]
        bl = hypot(bx, bz)
        if bl < 1e-6:
            out.append((p1[0] + n1[0] * d, p1[1] + n1[1] * d))
            continue
        bx, bz = bx / bl, bz / bl
        cosh = bx * n1[0] + bz * n1[1]
        k = d / max(cosh, .35)
        out.append((p1[0] + bx * k, p1[1] + bz * k))
    return out


def fillet(r, rad, seg=3):
    """round every corner of a ccw ring (convex and concave) with an arc of up to rad"""
    n = len(r)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector((*r[i - 1], 0)), Vector((*r[i], 0)), Vector((*r[(i + 1) % n], 0))
        a, b = (p0 - p1), (p2 - p1)
        La, Lb = a.length, b.length
        if La < 1e-6 or Lb < 1e-6:
            continue
        a.normalize(); b.normalize()
        ang = math.acos(max(-1, min(1, a.dot(b))))
        if ang > pi * .97 or seg <= 0:
            out.append(tuple(p1[:2]))
            continue
        t = min(rad / max(math.tan(ang / 2), 1e-3), La * .45, Lb * .45)
        A = p1 + a * t
        B = p1 + b * t
        rr = t * math.tan(ang / 2)
        bis = (a + b).normalized()
        C = p1 + bis * (rr / max(sin(ang / 2), 1e-3))
        a0 = atan2(A.y - C.y, A.x - C.x)
        a1 = atan2(B.y - C.y, B.x - C.x)
        da = a1 - a0
        while da > pi:
            da -= 2 * pi
        while da < -pi:
            da += 2 * pi
        for k in range(seg + 1):
            aa = a0 + da * k / seg
            out.append((C.x + cos(aa) * rr, C.y + sin(aa) * rr))
    return out


def tri_poly(r):
    """triangulate a simple polygon (ear clipping via mathutils)"""
    from mathutils.geometry import tessellate_polygon
    return tessellate_polygon([[Vector((p[0], p[1], 0)) for p in r]])


def cap(m, r, y, up=True, holes=()):
    """flat polygon at height y (optionally with holes)"""
    from mathutils.geometry import tessellate_polygon
    rings = [r] + list(holes)
    pts = [p for rr in rings for p in rr]
    T = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in rr] for rr in rings])
    V = [(p[0], y, p[1]) for p in pts]
    F = []
    for t in T:
        P = [V[i] for i in t]
        n = newell(P)
        F.append(tuple(t) if (n[1] > 0) == up else tuple(t[::-1]))
    add(m, V, F, True)


def walls(m, r, y0, y1, outward=True):
    """vertical band along a ccw ring from y0 to y1"""
    V, F = [], []
    n = len(r)
    for i in range(n):
        x, z = r[i]
        V.append((x, y0, z))
        V.append((x, y1, z))
    for i in range(n):
        j = (i + 1) % n
        a, b, c, d = 2 * i, 2 * j, 2 * j + 1, 2 * i + 1
        F.append((a, b, c, d) if outward else (d, c, b, a))
    # winding check on the first quad
    P = [V[k] for k in F[0]]
    nn = newell(P)
    (ax, az), (bx, bz) = r[0], r[1 % n]
    want = (bz - az, 0, -(bx - ax))
    if (nn[0] * want[0] + nn[2] * want[2] > 0) != outward:
        F = [f[::-1] for f in F]
    add(m, V, F)


def bridge(m, r0, y0, r1, y1, outward=True):
    """a band between two rings of the same length (for chamfers, eaves, sloped edges)"""
    V, F = [], []
    n = len(r0)
    for i in range(n):
        V.append((r0[i][0], y0, r0[i][1]))
        V.append((r1[i][0], y1, r1[i][1]))
    for i in range(n):
        j = (i + 1) % n
        F.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    P = [V[k] for k in F[0]]
    nn = newell(P)
    (ax, az), (bx, bz) = r0[0], r0[1 % n]
    want = (bz - az, 0, -(bx - ax))
    if (nn[0] * want[0] + nn[2] * want[2] > 0) != outward:
        F = [f[::-1] for f in F]
    add(m, V, F)


def prism(m, r, y0, y1, top=True, chamfer=0.0, bottom=False, mtop=None):
    """footprint extrusion; chamfer softens the top edge"""
    if chamfer > 0:
        walls(m, r, y0, y1 - chamfer)
        ri = offset(r, -chamfer)
        bridge(m, r, y1 - chamfer, ri, y1)
        if top:
            cap(mtop or m, ri, y1)
    else:
        walls(m, r, y0, y1)
        if top:
            cap(mtop or m, r, y1)
    if bottom:
        cap(m, r, y0, up=False)


def slab(m, r, y0, y1, ch=.06):
    """a slab with softened top and bottom edges"""
    ri = offset(r, -ch)
    bridge(m, ri, y0, r, y0 + ch)
    walls(m, r, y0 + ch, y1 - ch)
    bridge(m, r, y1 - ch, ri, y1)
    cap(m, ri, y1)
    cap(m, ri, y0, up=False)


# ---------------- finishing: buckets -> meshes ----------------
def finish(col, prefix='nb', sharp_deg=50):
    objs = []
    for mname, a in ACC.items():
        if not a['F']:
            continue
        me = bpy.data.meshes.new(prefix + '_' + mname)
        me.from_pydata([G(*v) for v in a['V']], [], a['F'])
        me.validate(clean_customdata=False)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        try:
            me.set_sharp_from_angle(angle=math.radians(sharp_deg))
        except Exception:
            pass
        me.materials.append(bpy.data.materials['nb_' + mname])
        o = bpy.data.objects.new(prefix + '_' + mname, me)
        col.objects.link(o)
        objs.append(o)
    ACC.clear()
    return objs


NODES = {}


def node(name, prefix):
    """everything added since the last finish()/node() becomes one named node (an Empty holding a mesh per material)"""
    sc = bpy.context.window.scene
    objs = finish(sc.collection, prefix)
    e = bpy.data.objects.new(name, None)
    sc.collection.objects.link(e)
    for o in objs:
        o.parent = e
    NODES[name] = (e, objs)
    return e


def export_nodes(path):
    import logging
    sc = bpy.context.window.scene
    for o in sc.collection.all_objects:
        o.select_set(False)
    for e, objs in NODES.values():
        e.select_set(True)
        for o in objs:
            o.select_set(True)
    logging.disable(logging.INFO)
    try:
        bpy.ops.export_scene.gltf(filepath=path, **EXPORT_KW)
    finally:
        logging.disable(logging.NOTSET)
    return os.path.getsize(path)


def tris_of(objs):
    return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs if o.type == 'MESH')


# ---------------- light, world, camera ----------------
def nb_light(sc, sun_deg=(52, 0, 35), energy=6.0, night=False):
    col = sc.collection
    ld = bpy.data.lights.new('nb_sun', 'SUN')
    ld.energy = energy if not night else .3
    ld.color = (1, .9, .76) if not night else (.6, .7, 1)
    ld.angle = math.radians(3)
    s = bpy.data.objects.new('nb_sun', ld)
    col.objects.link(s)
    s.rotation_euler = tuple(math.radians(v) for v in sun_deg)
    w = bpy.data.worlds.get('nb_world_' + sc.name) or bpy.data.worlds.new('nb_world_' + sc.name)
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    nt.links.new(bg.outputs[0], out.inputs[0])
    if not night:
        bg.inputs[0].default_value = lin((120, 185, 255))
        bg.inputs[1].default_value = .8
    else:
        bg.inputs[0].default_value = lin((30, 40, 100))
        bg.inputs[1].default_value = .5
    sc.render.engine = 'BLENDER_EEVEE'
    for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('gtao_distance', 1.5),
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
    sc.view_settings.exposure = .3 if not night else .6
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, 100
    sc.render.use_compositing = False
    try:
        sc.render.use_sequencer = False
    except Exception:
        pass
    return s


def nb_shot(sc, name, loc, target, lens=28, clip=2000):
    cam = sc.objects.get('nb_cam')
    if not cam:
        cd = bpy.data.cameras.new('nb_cam')
        cam = bpy.data.objects.new('nb_cam', cd)
        sc.collection.objects.link(cam)
    cam.data.lens = lens
    cam.data.clip_end = clip
    sc.camera = cam
    cam.location = Vector(G(*loc))
    cam.rotation_euler = (Vector(G(*target)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(PREV, name)
    bpy.ops.render.render(write_still=True, scene=sc.name)
    return sc.render.filepath


def nb_export(sc, path, objs):
    """export only the given (already joined-by-material) mesh objects of this scene"""
    for o in sc.collection.all_objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    import logging
    logging.disable(logging.INFO)
    try:
        bpy.ops.export_scene.gltf(filepath=path, **EXPORT_KW)
    finally:
        logging.disable(logging.NOTSET)
    return os.path.getsize(path)


# Draco-compressed (the game hook gives the shared GLTFLoader a DRACOLoader before these load)
EXPORT_KW = dict(export_format='GLB', use_selection=True, use_active_scene=True, export_apply=True, export_yup=True,
                 export_animations=False, export_lights=False, export_cameras=False,
                 export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                 export_draco_position_quantization=14, export_draco_normal_quantization=8)
