# Abu Dhabi places, style B ("Cartoon" in the game): the shared helpers and the street-prop kit.
# exec()'d by every style_abudhabi_<place>_fn.py with LIB_ONLY=1 for the helpers (no scene, no build).
# Run on its own -> builds scene "style_abudhabi_kit" with the cartoon street props the game swaps in for its own street
# furniture (palm, bench, bin, lamp, planter, round planter, shrub, bollard). With EXPORT=<path.glb> it joins each prop's
# meshes by material and exports one GLB: nodes kit_<name> (origin at the prop's foot, game metres, +z = the side a bench
# faces), each with one child mesh per material. tools/3d/v20/abudhabi_v20.js instances them at the game's own matrices.
# Without EXPORT it renders kit/preview/abudhabi_kit.png.
# Coordinates: GAME coordinates (x right, y up, z towards the viewer); G() turns them into Blender's (x, -z, y).
import bpy, bmesh, math, os, random
from math import sin, cos, pi
from mathutils import Vector, Matrix, geometry as mgeo

KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
OUT = os.path.join(KIT, 'preview')
os.makedirs(OUT, exist_ok=True)


def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)


MATS = {}


def mat(name, rgb, rough=.5, coat=0.0, sheen=0.0, emit=0.0, spec=.45, metal=0.0):
    key = 'ad_' + name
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


def G(x, y, z):
    return Vector((x, -z, y))


class Ctx:
    col = None
    bucket = None  # {(prefix, material name): {'V','F','S','m'}}: pieces are gathered here and become one mesh per material
    prefix = ''


def _emit(V, F, m, smooth):
    key = (Ctx.prefix, m.name)
    b = Ctx.bucket.setdefault(key, {'V': [], 'F': [], 'S': [], 'm': m})
    o = len(b['V'])
    b['V'].extend(V)
    b['F'].extend(tuple(i + o for i in f) for f in F)
    b['S'].extend([smooth] * len(F))
    return None


def flush(parent_of=None):
    """turn the gathered pieces into one mesh object per (prefix, material); returns the objects"""
    out = []
    for (pre, mn), b in Ctx.bucket.items():
        if not b['F']:
            continue
        me = bpy.data.meshes.new(pre + mn)
        me.from_pydata(b['V'], [], b['F'])
        me.polygons.foreach_set('use_smooth', b['S'])
        me.materials.append(b['m'])
        o = bpy.data.objects.new((pre + '_' if pre else '') + mn[3:], me)
        Ctx.col.objects.link(o)
        if parent_of and pre in parent_of:
            o.parent = parent_of[pre]
        o['prefix'] = pre
        out.append(o)
    Ctx.bucket = {}
    return out


def link(name, me, m):
    o = bpy.data.objects.new(name, me)
    Ctx.col.objects.link(o)
    me.materials.append(m)
    return o


def mk(name, verts, faces, m, smooth=True, fix=True):
    bm = bmesh.new()
    vs = [bm.verts.new(G(*v)) for v in verts]
    for f in faces:
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    if fix:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    V = [tuple(v.co) for v in bm.verts]
    F = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    if Ctx.bucket is not None:
        return _emit(V, F, m, smooth)
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    for p in me.polygons:
        p.use_smooth = smooth
    return link(name, me, m)


def mk_raw(name, verts, faces, m, smooth=False):
    """no clean-up (faces are double sided in the game anyway)"""
    if Ctx.bucket is not None:
        return _emit([tuple(G(*v)) for v in verts], faces, m, smooth)
    me = bpy.data.meshes.new(name)
    me.from_pydata([G(*v) for v in verts], [], faces)
    for p in me.polygons:
        p.use_smooth = smooth
    return link(name, me, m)


def soft(o, w=.05, seg=2):
    if o is None or w <= 0:
        return o
    md = o.modifiers.new('bevel', 'BEVEL')
    md.width = w
    md.segments = seg
    md.limit_method = 'ANGLE'
    md.harden_normals = True
    for p in o.data.polygons:
        p.use_smooth = True
    return o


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


def cube_vf(sx, sy, sz):
    V = [(x * sx / 2, y * sy / 2, z * sz / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return V, F


def rbox(name, m, pos, size, yaw=0.0, bev=.04, seg=2, pitch=0.0, roll=0.0):
    """a rounded box centred at pos (game coords), size (sx,sy,sz), turned by yaw (bevelled with bmesh, no modifier)"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bev = min(bev, min(size) / 2.2)
    if bev > .004:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bev, segments=seg, affect='EDGES', profile=.5)
    bm.verts.index_update()
    V = [tuple(v.co) for v in bm.verts]
    F = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return mk(name, xf(V, pos, yaw, pitch, roll), F, m, smooth=False, fix=False)


def lathe(prof, seg=24, close_top=False, close_bot=False):
    V, F = [], []
    for r, y in prof:
        for k in range(seg):
            a = k / seg * 2 * pi
            V.append((r * cos(a), y, r * sin(a)))
    for i in range(len(prof) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F.append((a, a + seg, b + seg, b))
    if close_bot:
        F.append(tuple(range(seg)))
    if close_top:
        n = len(prof) - 1
        F.append(tuple(range(n * seg, (n + 1) * seg))[::-1])
    return V, F


def put_lathe(name, prof, m, pos, seg=24, **kw):
    V, F = lathe(prof, seg)
    return mk(name, xf(V, pos, **kw), F, m)


def tube(path, radii, seg=10, cap=True):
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


def put_tube(name, path, radii, m, seg=10, cap=True):
    V, F = tube(path, radii, seg, cap)
    return mk(name, V, F, m)


def extrude2d(pts, depth):
    n = len(pts)
    V = [(x, y, -depth / 2) for x, y in pts] + [(x, y, depth / 2) for x, y in pts]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        F.append((i, j, j + n, i + n))
    return V, F


def ball(name, x, y, z, r, m, s=(1, 1, 1), seg=14):
    prof = [(r * sin(a), -r * cos(a)) for a in [i / seg * pi for i in range(seg + 1)]]
    V, F = lathe(prof, seg)
    return mk(name, xf(V, (x, y, z), s=s), F, m)


def lumpy(name, m, pos, r, s=(1, 1, 1), seed=0, amp=.18, sub=2):
    """a lumpy blob (bush clump, rock): an icosphere with its points pushed in and out"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    rr = random.Random(seed)
    ph = [rr.uniform(0, 6.28) for _ in range(6)]
    V = []
    for v in bm.verts:
        x, y, z = v.co
        k = 1 + amp * (sin(3 * x + ph[0]) * cos(2.6 * y + ph[1]) + .6 * sin(4.1 * z + ph[2]) * sin(3.3 * x + ph[3]))
        V.append((x * k * r * s[0], y * k * r * s[1], z * k * r * s[2]))
    F = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    V = [(x + pos[0], y + pos[1], z + pos[2]) for x, y, z in V]
    return mk(name, V, F, m)


def leaf(L, Wd, curl=.35, fold=.25, n=8, mw=3):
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


def frond(L, Wd, n=16, rise=.42, droop=.75, fold=.35):
    """a palm frond along +z: an arched spine, a blade of leaflets with a saw-tooth outline, V-folded, drooping at the tip"""
    V, F = [], []
    for i in range(n + 1):
        u = i / n
        z = L * u
        y = L * (rise * u - droop * u * u)
        hw = Wd / 2 * (sin(pi * min(1, u * 1.08)) ** .6) * (1.0 if i % 2 else .45) * (1 if u > .06 else .2)
        tip = .1 * L / n if i % 2 else 0  # leaflet tips lean forward
        V += [(-hw, y + fold * hw - .35 * hw, z + tip), (0, y + .02, z), (hw, y + fold * hw - .35 * hw, z + tip)]
    for i in range(n):
        a = i * 3
        F += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    return V, F


def frond2(L, nl=11, lw=.11, ll=1.0, rise=.42, droop=.8):
    """a palm frond along +z: a thin arched spine with nl narrow leaflets on each side, angled forward and hanging down"""
    sp = lambda u: Vector((0, L * (rise * u - droop * u * u), L * u))
    V, F = [], []
    path = [tuple(sp(i / 6)) for i in range(7)]
    tv, tf = tube(path, [.045, .04, .035, .03, .025, .02, .01], 4, False)
    F += [tuple(i + len(V) for i in f) for f in tf]
    V += tv
    for side in (-1, 1):
        for k in range(nl):
            u = .1 + .88 * (k + .5) / nl
            p0 = sp(u)
            t = (sp(min(1, u + .02)) - sp(max(0, u - .02))).normalized()
            out = Vector((side, 0, 0))
            d = (out * .78 + t * .55 + Vector((0, -.18 - .35 * u, 0))).normalized()
            Lk = ll * (sin(pi * (.12 + .8 * u)) ** .7) * (.75 + .25 * ((k * 7 + (side > 0)) % 3) / 2)
            w = Vector((0, 1, 0)).cross(d).normalized()
            base = len(V)
            segs = 3
            for i in range(segs + 1):
                q = i / segs
                c = p0 + d * Lk * q + Vector((0, -.28 * Lk * q * q, 0))
                hw = lw * (sin(pi * min(1, q * .9 + .1)) ** .6) * (1 - q * .55)
                fold = Vector((0, .25 * hw, 0))
                V += [tuple(c - w * hw + fold), tuple(c), tuple(c + w * hw + fold)]
            for i in range(segs):
                a = base + i * 3
                F += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    return V, F


def flat_poly(name, rings, y, m):
    """flat polygon (with holes) at height y from game-xz rings"""
    rr = []
    for r in rings:
        q = []
        for p in r:
            if not q or abs(q[-1][0] - p[0]) + abs(q[-1][1] - p[1]) > 1e-3:
                q.append(p)
        if len(q) > 2 and abs(q[0][0] - q[-1][0]) + abs(q[0][1] - q[-1][1]) < 1e-3:
            q.pop()
        if len(q) >= 3:
            rr.append(q)
    if not rr:
        return None
    pl = [[Vector((p[0], p[1], 0)) for p in r] for r in rr]
    tris = mgeo.tessellate_polygon(pl)
    flatpts = [p for r in rr for p in r]
    V = [(p[0], y, p[1]) for p in flatpts]
    F = []
    for a, b, c in tris:
        pa, pb, pc = flatpts[a], flatpts[b], flatpts[c]
        cr = (pb[0] - pa[0]) * (pc[1] - pa[1]) - (pb[1] - pa[1]) * (pc[0] - pa[0])
        # game xz: a face seen from +y is counter-clockwise when the cross (in x,z) is negative
        F.append((a, b, c) if cr < 0 else (a, c, b))
    return mk_raw(name, V, F, m)


def ribbon(pts, w, y, closed=False):
    """a flat strip of width w centred on a polyline (game xz), mitred joints"""
    P = [Vector((p[0], p[1])) for p in pts]
    if closed:
        P = P + [P[0]]
    n = len(P)
    if n < 2:
        return [], []
    V, F = [], []
    for i in range(n):
        if i == 0:
            d = (P[1] - P[0]).normalized()
            nrm = Vector((-d.y, d.x))
        elif i == n - 1:
            d = (P[-1] - P[-2]).normalized()
            nrm = Vector((-d.y, d.x))
        else:
            d1 = (P[i] - P[i - 1]).normalized()
            d2 = (P[i + 1] - P[i]).normalized()
            n1, n2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x))
            nm = (n1 + n2)
            nrm = nm.normalized() / max(.5, nm.normalized().dot(n1)) if nm.length > 1e-6 else n1
        a = P[i] + nrm * w / 2
        b = P[i] - nrm * w / 2
        V += [(a.x, y, a.y), (b.x, y, b.y)]
    for i in range(n - 1):
        k = i * 2
        F.append((k, k + 1, k + 3, k + 2))
    return V, F


def put_ribbon(name, pts, w, y, m, closed=False):
    V, F = ribbon(pts, w, y, closed)
    if not F:
        return None
    # faces must look up (+y): flip the ones that don't
    F2 = []
    for f in F:
        a, b, c = V[f[0]], V[f[1]], V[f[2]]
        cr = (b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0])
        F2.append(f if cr < 0 else f[::-1])
    return mk_raw(name, V, F2, m)


def in_ring(x, z, ring):
    c = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, zi = ring[i]
        xj, zj = ring[j]
        if ((zi > z) != (zj > z)) and (x < (xj - xi) * (z - zi) / ((zj - zi) or 1e-9) + xi):
            c = not c
        j = i
    return c


def in_poly(x, z, poly):
    if not in_ring(x, z, poly[0]):
        return False
    return not any(in_ring(x, z, r) for r in poly[1:])


def ring_area(r):
    a = 0
    for i in range(len(r)):
        x1, z1 = r[i]
        x2, z2 = r[(i + 1) % len(r)]
        a += x1 * z2 - x2 * z1
    return a / 2


def light_setup(sc, sun_rot=(0, 52, 35), energy=3.6, exposure=-.45, world=(120, 180, 255), wstr=1.1, vt='Standard', look='Medium High Contrast'):
    col = sc.collection
    ld = bpy.data.lights.get('ad_sun_' + sc.name) or bpy.data.lights.new('ad_sun_' + sc.name, 'SUN')
    ld.energy = energy
    ld.color = (1, .92, .8)
    ld.angle = math.radians(3)
    o = bpy.data.objects.new('ad_sun', ld)
    col.objects.link(o)
    o.rotation_euler = tuple(math.radians(a) for a in sun_rot)
    w = bpy.data.worlds.get('ad_world_' + sc.name) or bpy.data.worlds.new('ad_world_' + sc.name)
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = lin(world)
    bg.inputs[1].default_value = wstr
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.render.engine = 'BLENDER_EEVEE'
    for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('gtao_distance', 1.5),
                      ('use_fast_gi', True), ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('taa_render_samples', 32)):
        try:
            setattr(sc.eevee, attr, val)
        except Exception:
            pass
    try:
        sc.view_settings.view_transform = vt
        sc.view_settings.look = look
    except Exception:
        sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = exposure
    sc.render.use_compositing = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, 100


def camera(sc, lens=28):
    col = sc.collection
    cd = bpy.data.cameras.new('ad_cam')
    cd.lens = lens
    cd.clip_end = 3000
    cam = bpy.data.objects.new('ad_cam', cd)
    col.objects.link(cam)
    sc.camera = cam

    def shot(path, loc, target):
        cam.location = G(*loc)
        cam.rotation_euler = (G(*target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    return shot


def new_scene(name):
    sc = bpy.data.scenes.get(name)
    if sc:
        obs = list(sc.objects)
        data = set(o.data for o in obs if o.data is not None)
        bpy.data.batch_remove(obs)
        bpy.data.batch_remove([d for d in data if d.users == 0])
    else:
        sc = bpy.data.scenes.new(name)
    bpy.context.window.scene = sc
    Ctx.col = sc.collection
    Ctx.bucket = {}
    Ctx.prefix = ''
    return sc


def join_by_material(objs, prefix):
    """apply modifiers, join the given mesh objects per material; returns the joined objects"""
    objs = [o for o in objs if o.type == 'MESH']
    if not objs:
        return []
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.convert(target='MESH')
    groups = {}
    for o in objs:
        groups.setdefault(o.data.materials[0].name, []).append(o)
    out = []
    for k, L in groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in L:
            o.select_set(True)
        bpy.context.view_layer.objects.active = L[0]
        if len(L) > 1:
            bpy.ops.object.join()
        L[0].name = prefix + k[3:]
        out.append(L[0])
    return out


def tris_of(objs):
    return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs if o.type == 'MESH')


# ---------------- palette (bright, saturated, warm) ----------------
def palette():
    return dict(
        trunk=mat('trunk', (214, 158, 100), .75), trunkD=mat('trunkD', (140, 92, 58), .8),
        frond=mat('frond', (96, 206, 70), .5, coat=.15, sheen=.2), frondD=mat('frondD', (46, 168, 66), .5, coat=.15, sheen=.2),
        frondY=mat('frondY', (150, 210, 70), .5, coat=.15), coco=mat('coco', (120, 86, 40), .5, coat=.3),
        wood=mat('wood', (214, 150, 92), .5, coat=.3), woodD=mat('woodD', (160, 102, 60), .5, coat=.3),
        iron=mat('iron', (40, 70, 90), .35, coat=.4, spec=.6), gold=mat('gold', (240, 190, 70), .25, spec=.9, metal=.4),
        teal=mat('teal', (30, 170, 170), .35, coat=.5), white=mat('white', (252, 250, 246), .35, coat=.2),
        cream=mat('cream', (255, 240, 214), .6), terra=mat('terra', (232, 120, 78), .5, coat=.2),
        stone=mat('stone', (246, 226, 196), .6), soil=mat('soil', (110, 72, 46), .9),
        bush=mat('bush', (60, 178, 76), .55, sheen=.3), bushD=mat('bushD', (36, 140, 64), .55, sheen=.3),
        flowerP=mat('flowerP', (255, 96, 160), .5), flowerY=mat('flowerY', (255, 210, 60), .5), flowerW=mat('flowerW', (255, 250, 240), .5),
        lampglow=mat('lampglow', (255, 236, 170), .3, emit=2.5), glassL=mat('glassL', (255, 246, 214), .15, emit=.6),
        steel=mat('steel', (200, 208, 216), .3, spec=.8, metal=.5),
    )


# ---------------- the props (each built at the origin, foot at y=0) ----------------
def prop_palm(M, seed=3, lo=False):
    rr = random.Random(seed)
    objs = []
    H, segs = 7.6, 13
    lean = lambda y: (.75 * (y / H) ** 2, 0)  # bends towards +x
    prof, rows = [], []
    for k in range(segs):
        y0, y1 = H * k / segs, H * (k + 1) / segs
        r = .34 - .13 * k / segs
        for t, f in ((0, .86), (.35, 1.06), (.8, 1.0)):
            prof.append((r * f, y0 + (y1 - y0) * t))
    prof.append((.2, H))
    if lo:
        prof = prof[::3] + [prof[-1]]
    V, F = lathe(prof, 7 if lo else 12)
    V = [(x + lean(y)[0], y, z) for x, y, z in V]
    objs.append(mk('palm_trunk', V, F, M['trunk']))
    # base flare and the dark collars between the bulges
    V, F = lathe([(0, 0), (.55, 0), (.48, .12), (.38, .4), (.33, .7)], 12)
    objs.append(mk('palm_foot', V, F, M['trunkD']))
    for k in range(1, 1 if lo else segs):
        y = H * k / segs
        r = (.34 - .13 * k / segs) * .9
        V, F = lathe([(r * .98, y - .05), (r * 1.08, y), (r * .98, y + .05)], 12)
        objs.append(mk('palm_collar', [(x + lean(y)[0], yy, z) for x, yy, z in V], F, M['trunkD']))
    top = (lean(H)[0], H, 0)
    V, F = lathe([(.18, -.25), (.33, -.05), (.32, .2), (.18, .42), (0, .5)], 12)
    objs.append(mk('palm_boot', xf(V, top), F, M['trunkD']))
    # coconuts under the crown
    for k in range(0 if lo else 5):
        a = k * 1.3 + rr.uniform(0, .4)
        objs.append(ball('palm_coco', top[0] + cos(a) * .3, H - .15 - rr.uniform(0, .18), sin(a) * .3, .17, M['coco'], (1, 1.15, 1), 10))
    # fronds: an upper ring arching out, a lower ring hanging down, a few young ones standing up in the middle
    n = 0
    for ring, cnt, pitch0, L in ((0, 8, .12, 4.4), (1, 6, -.3, 4.0), (2, 3, .95, 2.5)):
        for i in range(cnt):
            a = (i + .5 * ring) / cnt * 2 * pi + rr.uniform(-.15, .15)
            Lr = L * rr.uniform(.9, 1.08)
            if lo:
                V, F = frond(Lr, 1.3 if ring < 2 else .8, 8, rise=.45 if ring < 2 else .7, droop=.8 if ring < 2 else .45)
            else:
                V, F = frond2(Lr, 11 if ring < 2 else 7, .13, 1.25 if ring < 2 else .8, rise=.45 if ring < 2 else .7, droop=.8 if ring < 2 else .45)
            m = [M['frond'], M['frondD'], M['frondY']][2 if ring == 2 else n % 2]
            objs.append(mk('palm_frond', xf(V, (top[0], H + .25, 0), yaw=a, pitch=-(pitch0 + rr.uniform(-.08, .08))), F, m, fix=False))
            n += 1
    return objs


def prop_bench(M):
    """1.8 m park bench: wooden slats, curly cast-iron ends, faces +z (the game's bench faces +z, backrest at -z)"""
    objs = []
    for k in range(4):  # seat slats
        z = -.24 + k * .13
        objs.append(rbox('b_seat', M['wood'], (0, .45, z), (1.8, .055, .11), bev=.025))
    for k in range(3):  # back slats, leaning back
        y = .62 + k * .13
        objs.append(rbox('b_back', M['wood'], (0, y, -.33 - (y - .55) * .18), (1.8, .1, .05), pitch=-.18, bev=.022))
    side = [(-.40, 0), (-.30, 0), (-.22, .40), (.26, .40), (.30, 0), (.40, 0), (.34, .45), (.24, .48), (-.22, .48), (-.30, .55),
            (-.38, 1.0), (-.46, 1.0), (-.36, .5)]
    for sx in (-.78, .78):
        V, F = extrude2d(side, .06)
        V = [(x, y, z) for z, y, x in V]  # profile lies in the z-y plane, thickness along x
        objs.append(mk('b_end', xf(V, (sx, 0, 0)), F, M['iron'], smooth=False))
    objs.append(put_tube('b_rail', [(-.78, .18, 0), (.78, .18, 0)], .025, M['iron'], 8))
    return objs


def prop_bin(M):
    objs = []
    V, F = lathe([(0, 0), (.2, 0), (.24, .05), (.26, .7), (.27, .74), (.25, .76)], 18)
    objs.append(mk('bin_body', V, F, M['teal']))
    V, F = lathe([(.27, .5), (.28, .52), (.28, .6), (.27, .62)], 18)
    objs.append(mk('bin_band', V, F, M['gold']))
    V, F = lathe([(.28, .76), (.29, .8), (.24, .86), (.12, .9), (0, .91)], 18)
    objs.append(mk('bin_lid', V, F, M['teal']))
    objs.append(put_tube('bin_knob', [(0, .9, 0), (0, .97, 0)], .035, M['gold'], 8))
    return objs


def prop_lamp(M):
    """a lantern street lamp, 3.66 m like the game's (the game scales it by 1.25)"""
    objs = []
    V, F = lathe([(0, 0), (.17, 0), (.17, .12), (.12, .2), (.1, .3), (.08, .5), (.065, 2.6), (.09, 2.65), (.09, 2.72), (.06, 2.76)], 14)
    objs.append(mk('l_pole', V, F, M['iron']))
    V, F = lathe([(.1, 2.9), (.13, 2.95), (.13, 3.0)], 14)
    objs.append(mk('l_ring', V, F, M['gold']))
    objs.append(put_tube('l_neck', [(0, 2.74, 0), (0, 3.0, 0)], .05, M['iron'], 8))
    V, F = lathe([(.08, 3.0), (.2, 3.05), (.25, 3.3), (.2, 3.42)], 8)  # glass lantern body (octagonal)
    objs.append(mk('l_glass', V, F, M['lampglow'], smooth=False))
    V, F = lathe([(.24, 3.42), (.29, 3.44), (.22, 3.52), (.08, 3.6), (.03, 3.66), (0, 3.67)], 8)
    objs.append(mk('l_cap', V, F, M['iron'], smooth=False))
    for k in range(8):  # the lantern's ribs
        a = (k + .5) / 8 * 2 * pi
        objs.append(put_tube('l_rib', [(cos(a) * .2, 3.05, sin(a) * .2), (cos(a) * .255, 3.3, sin(a) * .255), (cos(a) * .2, 3.42, sin(a) * .2)], .012, M['iron'], 5))
    objs.append(ball('l_fin', 0, 3.7, 0, .045, M['gold'], seg=8))
    return objs


def prop_planter(M):
    """2.5 x 1.1 m planter box (the shrubs are their own instances in the game)"""
    objs = [rbox('p_box', M['terra'], (0, .24, 0), (2.4, .48, 1.0), bev=.08, seg=3)]
    for (x, z, sx, sz) in ((0, -.5, 2.5, .12), (0, .5, 2.5, .12), (-1.19, 0, .12, 1.0), (1.19, 0, .12, 1.0)):
        objs.append(rbox('p_rim', M['stone'], (x, .5, z), (sx, .08, sz), bev=.03))
    objs.append(flat_poly('p_soil', [[(-1.15, -.45), (1.15, -.45), (1.15, .45), (-1.15, .45)]], .505, M['soil']))
    return objs


def prop_rplanter(M):
    """round planter 2.3 m wide for the plaza palms, with a ring of little flowers"""
    objs = []
    V, F = lathe([(1.0, 0), (1.12, .02), (1.15, .3), (1.18, .38), (1.17, .45), (1.05, .45), (1.02, .38)], 32)
    objs.append(mk('rp_wall', V, F, M['stone']))
    V, F = lathe([(1.02, .38), (0, .4)], 32)
    objs.append(mk('rp_soil', V, F, M['soil']))
    rr = random.Random(5)
    for k in range(9):
        a = k / 9 * 2 * pi
        x, z = cos(a) * .8, sin(a) * .8
        objs.append(lumpy('rp_bush', M['bush'] if k % 2 else M['bushD'], (x, .5, z), .2, (1, .75, 1), seed=k, sub=2, amp=.12))
        c = [M['flowerP'], M['flowerY'], M['flowerW']][k % 3]
        for p in range(5):
            b = p / 5 * 2 * pi
            objs.append(ball('rp_petal', x + cos(b) * .05, .66, z + sin(b) * .05, .045, c, (1, .35, 1), 4))
    return objs


def prop_shrub(M, seed=7):
    """a round flowering shrub: lumpy leaf clumps with little five-petal flowers"""
    rr = random.Random(seed)
    objs = []
    for k in range(5):
        a = k * 2.4
        r = .3 if k else 0
        objs.append(lumpy('sh_clump', M['bush'] if k % 2 else M['bushD'], (cos(a) * r, .36 + (.22 if k == 0 else rr.uniform(0, .1)), sin(a) * r),
                          .44 if k == 0 else .34, (1, .85, 1), seed=seed * 10 + k, amp=.2, sub=2))
    for k in range(9):
        a = rr.uniform(0, 6.28)
        y = rr.uniform(.45, .95)
        rad = .55 * math.sqrt(max(0, 1 - ((y - .5) / .55) ** 2)) + .02
        x, z = cos(a) * rad, sin(a) * rad
        c = [M['flowerP'], M['flowerY'], M['flowerW']][k % 3]
        for p in range(5):
            b = p / 5 * 2 * pi
            objs.append(ball('sh_petal', x + cos(b) * .045, y, z + sin(b) * .045, .04, c, (1, .4, 1), 4))
    return objs


def prop_bollard(M):
    V, F = lathe([(0, 0), (.1, 0), (.1, .1), (.08, .14), (.08, .78), (.1, .82), (.1, .86), (.06, .92), (0, .94)], 14)
    objs = [mk('bo_body', V, F, M['white'])]
    V, F = lathe([(.085, .62), (.09, .64), (.09, .7), (.085, .72)], 14)
    objs.append(mk('bo_band', V, F, M['teal']))
    return objs


PROPS = [('palm', prop_palm), ('palm_lo', lambda M: prop_palm(M, lo=True)), ('bench', prop_bench), ('bin', prop_bin), ('lamp', prop_lamp), ('planter', prop_planter),
         ('rplanter', prop_rplanter), ('shrub', prop_shrub), ('bollard', prop_bollard)]


def build_kit(sc, spread=True):
    """every prop: one root empty kit_<name> with one child mesh per material"""
    M = palette()
    roots = {}
    Ctx.bucket = {}
    rootobj = {}
    for name, fn in PROPS:
        Ctx.prefix = name
        fn(M)
        root = bpy.data.objects.new('kit_' + name, None)
        Ctx.col.objects.link(root)
        rootobj[name] = root
    Ctx.prefix = ''
    objs = flush(rootobj)
    for name, root in rootobj.items():
        roots[name] = (root, [o for o in objs if o.get('prefix') == name])
    return roots



# ======================= generic place builder (ground, coast, toy buildings) =======================
def edges_of(ring):
    n = len(ring)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dz)
        if L > 1e-3:
            yield a, b, dx / L, dz / L, L


def outward(ring):
    """sign so that (dz,-dx)*sign points out of the ring"""
    return 1 if ring_area(ring) > 0 else -1


def offset_ring(ring, d):
    """offset a ring outward by d (mitred, clamped)"""
    sg = outward(ring)
    n = len(ring)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(ring[i - 1]), Vector(ring[i]), Vector(ring[(i + 1) % n])
        d1, d2 = (p1 - p0), (p2 - p1)
        if d1.length < 1e-6 or d2.length < 1e-6:
            out.append(tuple(p1))
            continue
        d1.normalize(); d2.normalize()
        n1 = Vector((d1.y, -d1.x)) * sg
        n2 = Vector((d2.y, -d2.x)) * sg
        nm = n1 + n2
        if nm.length < 1e-6:
            nm = n1
        nm.normalize()
        k = max(.35, nm.dot(n1))
        q = p1 + nm * d / k
        out.append((q.x, q.y))
    return out


def walls(name, ring, y0, y1, m):
    V, F = [], []
    for a, b, dx, dz, L in edges_of(ring):
        k = len(V)
        V += [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
        F.append((k, k + 1, k + 2, k + 3))
    return mk_raw(name, V, F, m) if F else None


def band(name, ring, y0, y1, out_d, m, in_d=.05):
    """a moulding all round a ring: outer walls offset by out_d, with a flat top lip reaching back into the wall"""
    o = offset_ring(ring, out_d)
    i = offset_ring(ring, -in_d)
    objs = [walls(name, o, y0, y1, m)]
    objs.append(flat_poly(name + 't', [o, i[::-1]], y1, m) if False else None)
    V, F = [], []
    n = len(ring)
    for k in range(n):
        a, b = o[k], o[(k + 1) % n]
        c, d = i[(k + 1) % n], i[k]
        q = len(V)
        V += [(a[0], y1, a[1]), (b[0], y1, b[1]), (c[0], y1, c[1]), (d[0], y1, d[1])]
        F.append((q, q + 1, q + 2, q + 3))
        q = len(V)
        V += [(a[0], y0, a[1]), (b[0], y0, b[1]), (c[0], y0, c[1]), (d[0], y0, d[1])]
        F.append((q, q + 1, q + 2, q + 3))
    objs.append(mk_raw(name + 'l', V, F, m))
    return objs


def strip3d(name, pts, w, y0, y1, m, closed=False):
    """a raised strip (kerb, coping) along a polyline"""
    V, F = ribbon(pts, w, y1, closed)
    if not F:
        return None
    n = len(V) // 2
    V2 = list(V) + [(x, y0, z) for x, y, z in V]
    F2 = list(F)
    for i in range(n - 1):
        a, b = i * 2, i * 2 + 2
        F2.append((a, b, b + 2 * n, a + 2 * n))
        F2.append((a + 1, b + 1, b + 1 + 2 * n, a + 1 + 2 * n))
    return mk_raw(name, V2, F2, m)


def hull(pts):
    pts = sorted(set((round(p[0], 3), round(p[1], 3)) for p in pts))
    if len(pts) < 3:
        return pts
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def place_mats():
    P = dict(
        lawn=mat('lawn', (104, 192, 70), .85), lawnD=mat('lawnD', (90, 178, 60), .85), lawnS=mat('lawnS', (116, 200, 78), .85),
        paving=mat('paving', (240, 207, 162), .7), pavingB=mat('pavingB', (232, 182, 140), .7), pavingC=mat('pavingC', (246, 224, 192), .65),
        asphalt=mat('asphalt', (92, 98, 118), .8), kerb=mat('kerb', (240, 236, 228), .6), line=mat('line', (255, 255, 255), .5),
        sand=mat('sand', (243, 207, 140), .9), sandW=mat('sandW', (215, 165, 106), .7, coat=.3), quay=mat('quay', (206, 186, 160), .8),
        rock=mat('rock', (186, 160, 132), .7), rockD=mat('rockD', (156, 134, 116), .75),
        pool=mat('pool', (40, 190, 226), .05, coat=1.0, spec=.8), coping=mat('coping', (236, 228, 214), .5),
        track=mat('track', (52, 120, 210), .7), trackR=mat('trackR', (236, 96, 80), .7),
        glassA=mat('glassA', (120, 196, 240), .08, coat=1.0, spec=.8), glassB=mat('glassB', (96, 170, 226), .08, coat=1.0, spec=.8),
        frame=mat('frame', (255, 252, 246), .35, coat=.3), roof=mat('roof', (200, 214, 226), .7), roofD=mat('roofD', (150, 164, 182), .7),
        door=mat('door', (120, 78, 50), .45, coat=.4), deck=mat('deck', (206, 150, 96), .6, coat=.2), deckD=mat('deckD', (150, 104, 66), .6),
    )
    walls_ = [(255, 214, 170), (255, 238, 196), (176, 228, 214), (255, 196, 176), (198, 224, 255), (252, 248, 240), (255, 206, 128), (240, 200, 232)]
    trims = [(255, 252, 246), (40, 160, 170), (255, 252, 246), (236, 110, 86), (255, 252, 246), (60, 120, 200), (255, 252, 246), (150, 100, 200)]
    awn = [(236, 70, 80), (40, 170, 170), (255, 180, 40), (60, 120, 220), (255, 120, 150), (90, 190, 90)]
    P['walls'] = [mat('wall%d' % i, c, .75) for i, c in enumerate(walls_)]
    P['trims'] = [mat('trim%d' % i, c, .4, coat=.3) for i, c in enumerate(trims)]
    P['awn'] = [mat('awn%d' % i, c, .55, sheen=.3) for i, c in enumerate(awn)]
    return P


def build_ground(city, P, base='lawn', coast=True, rocks=True, skip_roads=False):
    objs = []
    lands = city.get('land', [])
    sands = city.get('sand', [])
    lim = city.get('half', 400) - .5
    for li, poly in enumerate(lands):
        objs.append(flat_poly('g_land', poly, 0, P[base]))
    if base == 'lawn':
        stripes(city, P)
        for ring in poly:
            objs.append(walls('g_side', ring, -1.6, 0, P['quay']))
    # roads, kerbs, sidewalks, centre dashes
    if not skip_roads:
        for poly in city.get('roads', []):
            objs.append(flat_poly('g_road', poly, .045, P['asphalt']))
            for ring in poly:
                objs.append(put_ribbon('g_walk', ring, 7.0, .03, P['paving'], closed=True))
                objs.append(strip3d('g_kerb', ring + [ring[0]], .32, .03, .14, P['kerb']))
        for r in city.get('roadLines', []):
            if r['w'] < 8:
                continue
            pts = r['p']
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                dx, dz = b[0] - a[0], b[1] - a[1]
                L = math.hypot(dx, dz)
                s = 2
                while s < L - 2:
                    t0, t1 = s / L, min(1, (s + 3) / L)
                    objs.append(put_ribbon('g_dash', [(a[0] + dx * t0, a[1] + dz * t0), (a[0] + dx * t1, a[1] + dz * t1)], .16, .05, P['line']))
                    s += 9
    # footpaths
    dry = lands + sands + city.get('grass', [])
    H = city.get('half', 400)
    for fl in city.get('footLines', []):
        run = []
        for x, z in fl + [(1e9, 1e9)]:
            if abs(x) <= H and abs(z) <= H and any(in_poly(x, z, p) for p in dry):
                run.append((x, z))
            else:
                if len(run) >= 2:
                    objs.append(put_ribbon('g_path', run, 3.0, .032, P['pavingB']))
                run = []
    # plazas round the buildings
    for b in city.get('buildings', []):
        hr = hull(b['p'][0])
        if len(hr) >= 3:
            objs.append(flat_poly('g_plaza', [offset_ring(hr, 4.5)], .028, P['paving']))
    for poly in city.get('grass', []):
        objs.append(flat_poly('g_grass', poly, .036, P['lawnD']))
    for poly in sands:
        objs.append(flat_poly('g_sand', poly, .034, P['sand']))
    for poly in city.get('pools', []):
        objs.append(flat_poly('g_pool', poly, .055, P['pool']))
        for ring in poly:
            objs.append(strip3d('g_coping', ring + [ring[0]], .55, .0, .12, P['coping']))
    if coast:
        objs += build_coast(city, P, rocks)
    return [o for o in objs if o]



def stripes(city, P, cell=7.0):
    """mowing stripes over the open lawn: every other 7 m column, broken wherever the cell isn't all lawn"""
    lands, H = city.get('land', []), city.get('half', 400)
    bad = [p for k in ('roads', 'sand', 'pools') for p in city.get(k, [])] + [b['p'] for b in city.get('buildings', [])]
    bbs = []
    for p in bad:
        xs = [q[0] for q in p[0]]; zs = [q[1] for q in p[0]]
        bbs.append((min(xs), min(zs), max(xs), max(zs), p))

    def ok(x, z):
        if not any(in_poly(x, z, p) for p in lands):
            return False
        for x0, z0, x1, z1, p in bbs:
            if x0 - 1 <= x <= x1 + 1 and z0 - 1 <= z <= z1 + 1 and in_poly(x, z, p):
                return False
        return True
    n = int(2 * H / cell)
    for i in range(0, n, 2):
        x0 = -H + i * cell
        run = None
        for j in range(n + 1):
            z0 = -H + j * cell
            good = j < n and all(ok(x, z) for x, z in ((x0 + .5, z0 + .5), (x0 + cell - .5, z0 + .5), (x0 + .5, z0 + cell - .5), (x0 + cell - .5, z0 + cell - .5)))
            if good and run is None:
                run = z0
            if not good and run is not None:
                flat_poly('g_stripe', [[(x0, run), (x0 + cell, run), (x0 + cell, z0), (x0, z0)]], .012, P['lawnS'])
                run = None


def build_coast(city, P, rocks=True, seed=4):
    rr = random.Random(seed)
    objs = []
    lim = city.get('half', 400) - .5
    sands = city.get('sand', [])
    RV, RF = [], []
    for poly in city.get('land', []):
        for ring in poly:
            sg = outward(ring)
            for a, b, dx, dz, L in edges_of(ring):
                if (abs(a[0]) >= lim and abs(b[0]) >= lim) or (abs(a[1]) >= lim and abs(b[1]) >= lim):
                    continue
                nx, nz = dz * sg, -dx * sg
                mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                sandy = any(in_poly(mx - nx * 2.5, mz - nz * 2.5, sp) for sp in sands)
                if sandy:
                    # the beach runs on down under the water: a sand skirt and a darker wet band
                    k = len(RV)
                    W = 9
                    pts = [(a[0], .034, a[1]), (b[0], .034, b[1]), (b[0] + nx * 1.6, -.55, b[1] + nz * 1.6), (a[0] + nx * 1.6, -.55, a[1] + nz * 1.6)]
                    objs.append(mk_raw('c_wet', pts, [(0, 1, 2, 3)], P['sandW']))
                    pts = [(a[0] + nx * 1.6, -.55, a[1] + nz * 1.6), (b[0] + nx * 1.6, -.55, b[1] + nz * 1.6), (b[0] + nx * W, -1.8, b[1] + nz * W), (a[0] + nx * W, -1.8, a[1] + nz * W)]
                    objs.append(mk_raw('c_skirt', pts, [(0, 1, 2, 3)], P['sand']))
                else:
                    objs.append(strip3d('c_coping', [(a[0] - nx * .3, a[1] - nz * .3), (b[0] - nx * .3, b[1] - nz * .3)], .7, .0, .1, P['coping']))
                    if rocks:
                        s = rr.uniform(0, 1.2)
                        while s < L:
                            t = s / L
                            r = rr.uniform(.45, .8)
                            x, z = a[0] + dx * s + nx * (r * .6 + rr.uniform(0, .4)), a[1] + dz * s + nz * (r * .6 + rr.uniform(0, .4))
                            o = lumpy('c_rock', P['rock'] if rr.random() < .6 else P['rockD'], (x, -.7 + r * .3, z), r, (1.2, .75, 1), seed=rr.randint(0, 999), amp=.15, sub=1)
                            objs.append(o)
                            s += r * 1.7 + rr.uniform(.2, 1.0)
    return objs


def build_buildings(city, P, seed=1, skip=None, far_d=230):
    """toy buildings on the game's own footprints: rounded corners, a plinth, floor bands, framed windows with sills,
    shop fronts with striped awnings on tall ones, a cornice and parapet, roof units"""
    objs = []
    for bi, b in enumerate(city.get('buildings', [])):
        if skip and skip(bi, b):
            continue
        rr = random.Random(seed * 1000 + bi)
        h = max(4, b['h']) + (b.get('y0') or 0)
        rings = b['p']
        ring = rings[0]
        k = rr.randrange(len(P['walls']))
        W, T = P['walls'][k], P['trims'][k]
        A = P['awn'][rr.randrange(len(P['awn']))]
        A2 = P['trims'][0]
        shop = h > 9
        for ri, rg in enumerate(rings):
            objs.append(walls('b_wall', rg, 0, h, W))
        objs.append(flat_poly('b_roof', rings, h, P['roof']))
        objs += band('b_plinth', ring, 0, .6, .12, T)
        objs += band('b_cornice', ring, h - .45, h - .05, .22, T)
        # parapet
        inner = offset_ring(ring, -.35)
        objs.append(walls('b_par', ring, h, h + .65, W))
        objs.append(walls('b_parI', inner, h, h + .65, W))
        objs += band('b_parcap', ring, h + .65, h + .8, .08, T, in_d=.43)
        fh = 3.4
        nf = max(1, int(round(h / fh)))
        fh = h / nf
        for f in range(1, nf):
            objs += band('b_floor', ring, f * fh - .1, f * fh + .08, .07, T)
        sg = outward(ring)
        n = len(ring)
        # rounded corners
        for i in range(n):
            p0, p1, p2 = Vector(ring[i - 1]), Vector(ring[i]), Vector(ring[(i + 1) % n])
            d1, d2 = (p1 - p0), (p2 - p1)
            if d1.length < 2 or d2.length < 2:
                continue
            d1.normalize(); d2.normalize()
            turn = (d1.x * d2.y - d1.y * d2.x) * sg
            if turn < -.3:  # convex corner (seen from outside)
                V, F = lathe([(.32, .6), (.32, h - .45)], 8)
                objs.append(mk('b_corner', xf(V, (p1.x, 0, p1.y)), F, T))
        longest = max(edges_of(ring), key=lambda e: e[4])
        perim = sum(e[4] for e in edges_of(ring))
        sp = city.get('spawn', [0, 0])
        far = math.hypot(sum(q[0] for q in ring) / len(ring) - sp[0], sum(q[1] for q in ring) / len(ring) - sp[1]) > far_d
        if h > 30 or perim * nf / 2.9 > 500 or far:
            # big or tall: ribbon windows, one glazed band per floor all round (a striped toy tower), a glass lobby
            G1 = P['glassA'] if rr.random() < .6 else P['glassB']
            gring = offset_ring(ring, .06)
            for f in range(1 if shop else 0, nf):
                y0 = f * fh
                objs.append(walls('b_band', gring, y0 + fh * .28, y0 + fh * .86, G1 if f % 4 else P['glassB']))
            if shop or h > 30:
                objs.append(walls('b_lobby', offset_ring(ring, .08), .7, min(4.2, fh * .9), P['glassA']))
                objs += band('b_lobcap', ring, min(4.2, fh * .9), min(4.2, fh * .9) + .35, .5, T)
            ok = False
        else:
            ok = True
        for a, bpt, dx, dz, L in (edges_of(ring) if ok else []):
            if L < 2.4:
                continue
            nx, nz = dz * sg, -dx * sg
            yaw = math.atan2(nx, nz)
            nwin = max(1, int((L - .8) / 3.4))
            step = L / nwin
            for f in range(nf):
                y0 = f * fh
                if shop and f == 0:
                    # shop front: a long glazed front with mullions, a striped awning above
                    if L < 4:
                        continue
                    s0, s1 = .9, L - .9
                    cx, cz = a[0] + dx * (s0 + s1) / 2, a[1] + dz * (s0 + s1) / 2
                    objs.append(rbox('b_shopf', P['frame'], (cx + nx * .05, y0 + 1.75, cz + nz * .05), (s1 - s0 + .2, 2.9, .12), yaw, bev=0))
                    objs.append(rbox('b_shopg', P['glassA'] if rr.random() < .7 else P['glassB'], (cx + nx * .1, y0 + 1.75, cz + nz * .1), (s1 - s0 - .1, 2.6, .08), yaw, bev=0))
                    nm = max(1, int((s1 - s0) / 2.2))
                    for m_ in range(1, nm):
                        s = s0 + (s1 - s0) * m_ / nm
                        objs.append(rbox('b_mull', P['frame'], (a[0] + dx * s + nx * .15, y0 + 1.75, a[1] + dz * s + nz * .15), (.12, 2.6, .08), yaw, bev=0))
                    # awning: slanted striped panels and a scalloped valance
                    ns = max(2, int((s1 - s0) / .7))
                    for m_ in range(ns):
                        t0, t1 = s0 + (s1 - s0) * m_ / ns, s0 + (s1 - s0) * (m_ + 1) / ns
                        c = A if m_ % 2 == 0 else A2
                        p = [(a[0] + dx * t0 + nx * .05, 3.75, a[1] + dz * t0 + nz * .05), (a[0] + dx * t1 + nx * .05, 3.75, a[1] + dz * t1 + nz * .05),
                             (a[0] + dx * t1 + nx * 1.15, 3.25, a[1] + dz * t1 + nz * 1.15), (a[0] + dx * t0 + nx * 1.15, 3.25, a[1] + dz * t0 + nz * 1.15)]
                        objs.append(mk_raw('b_awn', p, [(0, 1, 2, 3)], c))
                        tm = (t0 + t1) / 2
                        sc_ = [(a[0] + dx * t0 + nx * 1.15, 3.25, a[1] + dz * t0 + nz * 1.15), (a[0] + dx * t1 + nx * 1.15, 3.25, a[1] + dz * t1 + nz * 1.15),
                               (a[0] + dx * tm + nx * 1.15, 2.95, a[1] + dz * tm + nz * 1.15)]
                        objs.append(mk_raw('b_valance', sc_, [(0, 1, 2)], c))
                    continue
                for w in range(nwin):
                    s = step * (w + .5)
                    if f == 0 and (a, bpt) == (longest[0], longest[1]) and w == nwin // 2:
                        # the door, with a little canopy
                        cx, cz = a[0] + dx * s, a[1] + dz * s
                        objs.append(rbox('b_doorf', P['frame'], (cx + nx * .05, 1.2, cz + nz * .05), (1.6, 2.5, .14), yaw, bev=0))
                        objs.append(rbox('b_door', P['door'], (cx + nx * .1, 1.12, cz + nz * .1), (1.3, 2.25, .1), yaw, bev=.03, seg=1))
                        objs.append(rbox('b_canopy', T, (cx + nx * .55, 2.7, cz + nz * .55), (2.1, .14, 1.1), yaw, bev=.05, seg=1))
                        objs.append(ball('b_knob', cx + nx * .17 + dx * .4, 1.1, cz + nz * .17 + dz * .4, .05, P['frame'], seg=6))
                        continue
                    cx, cz = a[0] + dx * s, a[1] + dz * s
                    wy = y0 + fh * .55
                    ww, wh = min(1.5, step * .6), min(1.7, fh * .5)
                    objs.append(rbox('b_wframe', P['frame'], (cx + nx * .04, wy, cz + nz * .04), (ww + .22, wh + .22, .14), yaw, bev=0))
                    objs.append(rbox('b_wglass', P['glassA'] if rr.random() < .55 else P['glassB'], (cx + nx * .09, wy, cz + nz * .09), (ww, wh, .08), yaw, bev=0))
                    objs.append(rbox('b_sill', T, (cx + nx * .14, wy - wh / 2 - .12, cz + nz * .14), (ww + .4, .12, .3), yaw, bev=0))
        # roof units: air conditioners with a fan grille, a water tank on the big roofs
        area = abs(ring_area(ring))
        cx = sum(p[0] for p in ring) / n
        cz = sum(p[1] for p in ring) / n
        nu = min(6, int(area / 90) + 1)
        placed = 0
        for t in range(40):
            if placed >= nu:
                break
            x, z = cx + rr.uniform(-1, 1) * math.sqrt(area) * .35, cz + rr.uniform(-1, 1) * math.sqrt(area) * .35
            if not in_poly(x, z, rings) or not all(in_poly(x + ox, z + oz, rings) for ox, oz in ((1.2, 1.2), (-1.2, 1.2), (1.2, -1.2), (-1.2, -1.2))):
                continue
            if placed == 2 and area > 300:
                V, F = lathe([(.8, 0), (.8, 1.3), (.6, 1.5), (0, 1.62)], 10)
                objs.append(mk('b_tank', xf(V, (x, h, z)), F, P['frame']))
            else:
                yaw = rr.uniform(0, 3.14)
                objs.append(rbox('b_ac', P['frame'], (x, h + .4, z), (1.1, .8, .9), yaw, bev=.08, seg=1))
                V, F = lathe([(.36, 0), (.3, .03), (0, .04)], 10)
                objs.append(mk('b_fan', xf(V, (x, h + .8, z)), F, P['roofD']))
            placed += 1
    return [o for o in objs if o]


def kit_instances(roots, items):
    """preview only: copies of kit props (sharing their meshes) at game positions [(name, x, z, yaw, s)]"""
    out = []
    for name, x, z, yaw, s in items:
        root, objs = roots[name]
        e = bpy.data.objects.new('pv_' + name, None)
        Ctx.col.objects.link(e)
        e.location = G(x, 0, z)
        e.rotation_euler = (0, 0, yaw)
        e.scale = (s, s, s)
        for o in objs:
            c = o.copy()
            Ctx.col.objects.link(c)
            c.parent = e
        out.append(e)
    return out


def preview_sea(P):
    m = mat('seaP', (20, 150, 220), .04, coat=1.0, spec=.9)
    return flat_poly('pv_sea', [[(-2000, -2000), (2000, -2000), (2000, 2000), (-2000, 2000)]], -.75, m)


def export_place(objs, path):
    objs = [o for o in objs if o and o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, use_active_scene=True,
                              export_apply=True, export_yup=True, export_animations=False, export_lights=False)
    return {'export': path, 'bytes': os.path.getsize(path), 'meshes': len(objs), 'tris': tris_of(objs)}



# ======================= beach dressing and marina pontoons (shared by the beach places) =======================
# ---------------- beach dressing: umbrellas, loungers, towels, lifeguard towers ----------------
def umbrella(x, z, c1, c2, tilt=0.0, yaw=0.0):
    out = []
    top = (x + sin(yaw) * tilt * 2.2, 2.45, z + cos(yaw) * tilt * 2.2)
    out.append(put_tube('um_pole', [(x, 0, z), top], .04, K['white'], 8))
    seg = 10
    for k in range(seg):  # canopy panels, alternating colours, each a curved wedge with a scalloped hem
        a0, a1 = k / seg * 2 * pi, (k + 1) / seg * 2 * pi
        V, F = [], []
        rows = 3
        for i in range(rows + 1):
            t = i / rows
            r = 1.45 * t
            y = .45 * (1 - t ** 1.6)
            for j in range(4):
                a = a0 + (a1 - a0) * j / 3
                hem = -.1 * sin(pi * j / 3) if i == rows else 0
                V.append((r * cos(a), y + hem, r * sin(a)))
        for i in range(rows):
            for j in range(3):
                q = i * 4 + j
                F.append((q, q + 4, q + 5, q + 1))
        out.append(mk('um_panel', xf(V, top, pitch=tilt, yaw=yaw), F, c1 if k % 2 else c2, fix=False))
    out.append(ball('um_tip', top[0], top[1] + .48, top[2], .07, K['white'], seg=5))
    return out


def lounger(x, z, yaw, c):
    out = [rbox('lo_frame', K['white'], (x, .28, z), (.62, .08, 1.9), yaw, bev=.03, seg=1)]
    for dz in (-.8, .8):
        px, pz = x + sin(yaw) * dz, z + cos(yaw) * dz
        out.append(rbox('lo_leg', K['white'], (px, .14, pz), (.56, .28, .06), yaw, bev=0))
    V, F = cushion(.56, .1, 1.25, pinch=.35, round_=.5, n=3)
    out.append(mk('lo_pad', xf(V, (x + sin(yaw) * .25, .37, z + cos(yaw) * .25), yaw), F, c))
    V, F = cushion(.56, .1, .62, pinch=.35, round_=.5, n=2)
    bx, bz = x - sin(yaw) * .62, z - cos(yaw) * .62
    out.append(mk('lo_back', xf(V, (bx, .55, bz), yaw, pitch=.95), F, c))
    return out


def cushion(w, h, d, pinch=.45, round_=.55, n=8):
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


def towel(x, z, yaw, c1, c2):
    out = []
    for k in range(5):
        dz = -.8 + k * .32 + .16
        out.append(rbox('tw', c1 if k % 2 else c2, (x + sin(yaw) * dz, .045, z + cos(yaw) * dz), (.9, .02, .32), yaw, bev=.005))
    return out


def lifeguard(x, z, yaw):
    out = []
    for dx in (-.7, .7):
        for dz in (-.7, .7):
            px, pz = x + cos(yaw) * dx + sin(yaw) * dz, z - sin(yaw) * dx + cos(yaw) * dz
            out.append(put_tube('lg_leg', [(px, 0, pz), (x + (px - x) * .75, 2.2, z + (pz - z) * .75)], .08, K['white'], 8))
    out.append(rbox('lg_floor', K['woodD'], (x, 2.25, z), (1.6, .14, 1.6), yaw, bev=.04))
    out.append(rbox('lg_cabin', P['awn'][0], (x, 3.05, z), (1.4, 1.4, 1.3), yaw, bev=.12, seg=3))
    out.append(rbox('lg_win', P['glassA'], (x + sin(yaw) * .66, 3.2, z + cos(yaw) * .66), (1.0, .6, .06), yaw, bev=.02))
    V, F = lathe([(1.25, 0), (1.15, .12), (.6, .45), (0, .55)], 4)
    out.append(mk('lg_roof', xf(V, (x, 3.75, z), yaw + pi / 4), F, K['white'], smooth=False))
    out.append(put_tube('lg_flagp', [(x + .5, 4.2, z), (x + .5, 5.4, z)], .03, K['white'], 6))
    out.append(mk_raw('lg_flag', [(x + .5, 5.35, z), (x + 1.3, 5.15, z + .1), (x + .5, 4.95, z)], [(0, 1, 2)], P['awn'][2]))
    for k in range(4):  # ladder rungs at the back
        yy = .3 + k * .5
        bx, bz = x - sin(yaw) * (1.0 - k * .1), z - cos(yaw) * (1.0 - k * .1)
        out.append(rbox('lg_rung', K['wood'], (bx, yy, bz), (.7, .06, .12), yaw, bev=.02))
    return out


def near_path(foot, x, z, d=3.5):
    for fl in foot:
        for i in range(len(fl) - 1):
            a, b = fl[i], fl[i + 1]
            dx, dz = b[0] - a[0], b[1] - a[1]
            L2 = dx * dx + dz * dz or 1e-9
            t = max(0, min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / L2))
            if math.hypot(a[0] + dx * t - x, a[1] + dz * t - z) < d:
                return True
    return False


def beach_dressing(city, P, K, every=16, inland=8.5, guard_every=7):
    """umbrellas with loungers or towels, and lifeguard towers, all along the sandy shore"""
    globals()['P'], globals()['K'] = P, K  # the prop builders above read them
    objs = []
    land = city['land']
    sands = city.get('sand', [])
    lim = city.get('half', 400) - .5
    foot = city.get('footLines', [])
    UMB = [(P['awn'][0], K['white']), (P['awn'][1], K['white']), (P['awn'][2], P['awn'][4]), (P['awn'][3], K['white']), (P['awn'][5], P['awn'][2])]
    LOUNGE = [P['awn'][1], P['awn'][4], P['awn'][2], P['awn'][3]]



    spots, guard_n = [], 0
    for poly in land:
        for ring in poly:
            sg = outward(ring)
            acc = 0
            for a, b, dx, dz, L in edges_of(ring):
                if (abs(a[0]) >= lim and abs(b[0]) >= lim) or (abs(a[1]) >= lim and abs(b[1]) >= lim):
                    continue
                nx, nz = dz * sg, -dx * sg
                s = (every - acc) % every
                while s < L:
                    x, z = a[0] + dx * s - nx * inland, a[1] + dz * s - nz * inland
                    if any(in_poly(x, z, sp) for sp in sands) and any(in_poly(x - nx * 4, z - nz * 4, sp) for sp in sands) and not near_path(foot, x, z):
                        spots.append((x, z, math.atan2(nx, nz)))
                    s += every
                acc = (acc + L) % every
    for i, (x, z, yaw) in enumerate(spots):
        if i % guard_every == 3:
            objs += lifeguard(x - math.sin(yaw) * 3, z - math.cos(yaw) * 3, yaw)
            continue
        c1, c2 = UMB[i % len(UMB)]
        objs += umbrella(x, z, c1, c2, tilt=.12, yaw=yaw + pi)
        sx, sz = cos(yaw), -sin(yaw)
        for side in (-1, 1):
            if (i + side) % 3 == 0:
                objs += towel(x + sx * side * 1.1, z + sz * side * 1.1, yaw, LOUNGE[i % 4], K['white'])
            else:
                objs += lounger(x + sx * side * .9, z + sz * side * .9, yaw + pi, LOUNGE[(i + side) % 4])
    return objs, spots


# ---------------- marina pontoons (foot lines out over the water) ----------------
def pontoons(city, P, step=6.0):
    """wooden decks on posts wherever a foot line runs out over the water"""
    objs = []
    land = city['land']
    dry = land + city.get('sand', []) + city.get('grass', [])
    on_land = lambda x, z: any(in_poly(x, z, p) for p in dry)
    H = city.get('half', 400)
    for fl in city.get('footLines', []):
        if len(fl) < 2 or any(abs(x) > H or abs(z) > H for x, z in fl):
            continue
        wet = sum(0 if on_land(x, z) else 1 for x, z in fl)
        if wet < len(fl) * .6:
            continue
        objs.append(put_ribbon('pt_deck', fl, 2.4, -.3, P['deck']))
        for i in range(len(fl) - 1):
            a, b = fl[i], fl[i + 1]
            dx, dz = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dz) or 1
            nx, nz = dz / L, -dx / L
            s = 0
            while s <= L:
                for side in (-1, 1):
                    x, z = a[0] + dx / L * s + nx * 1.15 * side, a[1] + dz / L * s + nz * 1.15 * side
                    V, F = lathe([(.12, -1.6), (.12, .25), (0, .34)], 6)
                    objs.append(mk('pt_post', xf(V, (x, 0, z)), F, P['deckD']))
                s += step
    return objs




# ======================= the end of every place script: export, or preview renders =======================
def finish(sc, key, PV=(), views=None, sun=(0, 48, 150)):
    meshes = flush()
    if globals().get('EXPORT'):
        return export_place(meshes, EXPORT)
    if globals().get('FINISH_HOOK'):
        FINISH_HOOK()
    roots = build_kit(sc)
    for name, (root, os_) in roots.items():
        root.location = G(0, -500, 0)
    kit_instances(roots, PV)
    preview_sea(place_mats())
    flush()
    light_setup(sc, sun_rot=sun, energy=4.6, world=(160, 205, 255), wstr=.75)
    shot = camera(sc, 30)
    shots = globals().get('SHOTS', 'abcd')
    for k in shots:
        if views and k in views:
            shot(os.path.join(OUT, '%s_fn_%s.png' % (key, k)), *views[k])
    return {'ok': True, 'meshes': len(meshes), 'tris': tris_of(meshes)}


def dome_strip(pts3, w, m):
    """a strip lying on a curved surface: pts3 are (x, y, z) points, the strip is w wide sideways in plan"""
    V, F = [], []
    n = len(pts3)
    for i in range(n):
        a, b = pts3[max(0, i - 1)], pts3[min(n - 1, i + 1)]
        dx, dz = b[0] - a[0], b[2] - a[2]
        L = math.hypot(dx, dz) or 1
        sx, sz = -dz / L * w / 2, dx / L * w / 2
        x, y, z = pts3[i]
        V += [(x + sx, y, z + sz), (x - sx, y, z - sz)]
    for i in range(n - 1):
        k = i * 2
        F.append((k, k + 1, k + 3, k + 2))
    return mk_raw('dome_strip', V, F, m, smooth=True) if F else None


if not globals().get('LIB_ONLY'):
    sc = new_scene('style_abudhabi_kit')
    roots = build_kit(sc)
    if globals().get('EXPORT'):
        allsel = []
        info = {}
        for name, (root, objs) in roots.items():
            info[name] = tris_of(objs)
            allsel += [root] + objs
        bpy.ops.object.select_all(action='DESELECT')
        for o in allsel:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True,
                                  export_apply=True, export_yup=True, export_animations=False, export_lights=False)
        result = {'export': EXPORT, 'bytes': os.path.getsize(EXPORT), 'tris': info}
    else:
        # lay the props out in a row on a sand-coloured floor and render them
        lay = {'palm': (-6, -1), 'palm_lo': (-12, -3), 'bench': (-2.5, 1), 'bin': (-1, 1.5), 'lamp': (0, 0), 'planter': (2, 1.5), 'rplanter': (5, -1),
               'shrub': (2, -1), 'bollard': (-1, 2.6)}
        for name, (root, objs) in roots.items():
            x, z = lay[name]
            root.location = G(x, 0, z)
        flat_poly('floor', [[(-30, -30), (30, -30), (30, 30), (-30, 30)]], 0, mat('floorP', (250, 226, 190), .8))
        flush()
        light_setup(sc)
        shot = camera(sc, 32)
        shot(os.path.join(OUT, 'abudhabi_kit.png'), (0, 3.2, 10.5), (-.5, 2.2, 0))
        shot(os.path.join(OUT, 'abudhabi_kit_palm.png'), (-1.5, 4.5, 9), (-5.6, 6.2, -1))
        result = {'ok': True, 'tris': {n: tris_of(o) for n, (r, o) in roots.items()}}
