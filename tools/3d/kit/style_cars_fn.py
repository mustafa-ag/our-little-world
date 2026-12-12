# Cartoon ("style B") cars for Our Little World: chunky, bubbly toy cars with round eyes for headlights, fat tyres and
# shiny hubcaps. Same object names, wheel positions and radii as kit_cars.glb (build_cars.py), so the game's car code
# (parked instancing, traffic pool, Juju's car, LODs, night lights) works unchanged; people_v20.js swaps the geometry
# in when Look = Cartoon. Paint stays white (KitPaint): the game colours each car per instance.
# Detail colours carry the kit's PBR + glow data (uv0 = rough/metal, uv1 = glow strength / kind: 0 headlight,
# 1 tail light, 3 front plate, 4 rear plate (tinted yellow in the UK)).
# Shared Blender: builds only in scene "style_cars"; never saves, never resets the file.
#   EXPORT=<kit_cars_fn.glb> -> export;  SHOT=<png> -> render a line-up.  ONLY=['sedan'] limits the build.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
sys.path.insert(0, KIT)
import importlib, kitlib
importlib.reload(kitlib)
from kitlib import Buf, buf_object, lathe_x, lathe_y, raw_object, evaluated, kill, mesh_data, decimate, bvh_of, lerp, sstep, srgb, G2B, B2G

SCN = 'style_cars'
sc = bpy.data.scenes.get(SCN) or bpy.data.scenes.new(SCN)
if bpy.context.window: bpy.context.window.scene = sc
for o in list(sc.objects):
    d = o.data; bpy.data.objects.remove(o, do_unlink=True)
    try:
        if d is not None and d.users == 0 and isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
    except Exception: pass
def link(o): sc.collection.objects.link(o); return o
kitlib.link = link  # make kitlib build into this scene even without a window

# colour + PBR tuples: (colour, rough, metal, glow, kind)
GLASS = ('#1b2b44', .06, .1, 0., 0.); TYRE = ('#1c1d21', .78, 0., 0., 0.); DARK = ('#24262b', .7, 0., 0., 0.)
CAP = ('#eef1f6', .22, .55, 0., 0.); CAPD = ('#9aa3ae', .3, .7, 0., 0.); BUMP = ('#dfe3e8', .3, .55, 0., 0.)
HEAD = ('#fff6dc', .08, .1, 1., 0.); TAIL = ('#ff3b3b', .15, .05, 1., 1.); RING = ('#e9edf2', .18, .85, 0., 0.)
PLATEF = ('#f6f6f2', .5, 0., 0., 3.); PLATER = ('#f6f6f2', .5, 0., 0., 4.); ORANGE = ('#ffab2e', .25, .05, .35, 1.)

# per type: the original wheel positions / radius / size, plus the toy body's proportions
SPECS = {
 'sedan': dict(W=1.84, L=4.86, R=.335, wx=.795, zf=1.45, zr=-1.37, clear=.2, belt=.98, roof=1.47, cab=((-1.25, .72), (-.85, .25)), hood=.06, tw=.78),
 'suv':   dict(W=1.98, L=5.0, R=.40, wx=.865, zf=1.52, zr=-1.38, clear=.3, belt=1.2, roof=1.9, cab=((-2.38, .78), (-2.3, .12)), hood=.04, tw=.86, rails=1),
 'hatch': dict(W=1.79, L=4.2, R=.32, wx=.77, zf=1.26, zr=-1.36, clear=.2, belt=.99, roof=1.48, cab=((-1.98, .62), (-1.86, -.02)), hood=.06, tw=.8),
 'coupe': dict(W=1.9, L=4.5, R=.345, wx=.825, zf=1.33, zr=-1.27, clear=.17, belt=.9, roof=1.29, cab=((-1.05, .55), (-.75, .0)), hood=.05, tw=.74, spoiler=1),
}

def superq(n=4., seg=32, rings=16):
    """unit rounded box (superellipsoid), as (verts, quads)"""
    def sp(c, e): return math.copysign(abs(c) ** e, c)
    e = 2. / n; v = []; f = []
    for j in range(rings + 1):
        b = -math.pi / 2 + math.pi * j / rings
        for i in range(seg):
            a = math.tau * i / seg
            v.append((sp(math.cos(b), e) * sp(math.cos(a), e), sp(math.sin(b), e), sp(math.cos(b), e) * sp(math.sin(a), e)))
    for j in range(rings):
        for i in range(seg):
            a = j * seg + i; b = j * seg + (i + 1) % seg; f.append((a, a + seg, b + seg, b))
    return v, f

def body_shapes(S):
    W, L = S['W'], S['L']; hw = W / 2 * .97; pr = []
    # lower body: rounded slab with a soft nose and tail
    v, f = superq(4.2, 40, 20); lo = []
    y0, y1 = S['clear'] + .06, S['belt'] + .05
    for x, y, z in v:
        t = (y + 1) / 2; yy = lerp(y0, y1, t)
        zz = z * L / 2 * (1 - .06 * (1 - t))
        xx = x * hw * (1 - .05 * t)
        lo.append((xx, yy + S['hood'] * max(0., z) * 0, zz))
    pr.append((lo, f))
    # cabin: a bubble that tapers to the roof (tumblehome) and leans back at the windscreen
    v, f = superq(3.6, 36, 18); cb = []
    (zb0, zb1), (zt0, zt1) = S['cab']
    for x, y, z in v:
        t = (y + 1) / 2; yy = lerp(S['belt'] - .1, S['roof'], t)
        z0 = lerp(zb0, zt0, t ** 1.4); z1 = lerp(zb1, zt1, t ** 1.1)
        cb.append((x * lerp(hw * .985, hw * S['tw'], t), yy, lerp(z0, z1, (z + 1) / 2)))
    pr.append((cb, f))
    # chubby wheel fenders
    for zw in (S['zf'], S['zr']):
        for s in (-1, 1):
            v, f = superq(2.4, 20, 10)
            pr.append(([(s * (S['wx'] + .02) + x * .2, S['R'] + .2 + y * .27, zw + z * (S['R'] * 1.45)) for x, y, z in v], f))
    return pr, cb

def join(prims):
    v = []; f = []
    for pv, pf in prims:
        o = len(v); v += pv; f += [tuple(i + o for i in ff) for ff in pf]
    return v, f

def cyl_x(c, r, w, seg=28):
    v, f = lathe_x([(.0005, -w / 2), (r, -w / 2), (r, w / 2), (.0005, w / 2)], seg)
    return [(p[0] + c[0], p[1] + c[1], p[2] + c[2]) for p in v], f

def build_body(S):
    pr, cab = body_shapes(S)
    v, f = join(pr); o = raw_object('cf_tmp', v, f)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .022; m.adaptivity = 0.
    s = o.modifiers.new('s', 'SMOOTH'); s.factor = .7; s.iterations = 9
    e = evaluated(o, 'cf_body'); kill(o)
    # wheel arches
    cut = []
    for zw in (S['zf'], S['zr']):
        cut.append(cyl_x((0, S['R'], zw), S['R'] + .07, S['W'] + .4))
    cv, cf = join(cut); co = raw_object('cf_cut', cv, cf)
    b = e.modifiers.new('b', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = co; b.solver = 'EXACT'
    e2 = evaluated(e, 'cf_body2'); kill(e, co)
    return e2, cab

def project(bvh, p, n, off):
    """snap point p to the body surface along -n, then lift off it"""
    p = Vector(p); n = Vector(n).normalized()
    loc, nor, i, d = bvh.ray_cast(p + n * .25, -n, .6)
    if loc is None: return None, None
    nor = Vector(nor)
    if nor.dot(n) < 0: nor = -nor
    return loc + nor * off, nor

def dome(B, c, n, rw, rh, depth, mat, seg=16, rings=4, up=None):
    """a little rounded cap sitting on the surface at c facing n (lamps, eyes, badges)"""
    n = Vector(n).normalized(); q = Vector((0, 0, 1)).rotation_difference(n)
    if up is not None:
        # keep the cap's y axis upright
        yv = q @ Vector((0, 1, 0)); upv = (Vector(up) - n * n.dot(Vector(up))).normalized()
        ang = yv.angle(upv) if yv.length > 0 and upv.length > 0 else 0
        if yv.cross(upv).dot(n) < 0: ang = -ang
        q = Quaternion(n, ang) @ q
    v = []; f = []
    for j in range(rings + 1):
        t = j / rings; r = math.cos(t * math.pi / 2); z = math.sin(t * math.pi / 2) * depth
        for i in range(seg):
            a = math.tau * i / seg; v.append(tuple(Vector(c) + q @ Vector((rw * max(r, .001) * math.cos(a), rh * max(r, .001) * math.sin(a), z - depth * .35))))
    for j in range(rings):
        for i in range(seg):
            a = j * seg + i; b = j * seg + (i + 1) % seg; f.append((a, b, b + seg, a + seg))
    f.append(tuple(reversed(range(seg))))
    B.add(v, orient_out(v, f), *mat)

def orient_out(v, f):
    """flip the faces of a closed, roughly convex part so the majority point away from its centre"""
    c = sum((Vector(p) for p in v), Vector()) / len(v); vote = 0
    for ff in f:
        if len(ff) < 3: continue
        a, b, d = Vector(v[ff[0]]), Vector(v[ff[1]]), Vector(v[ff[2]])
        n = (b - a).cross(d - a); m = sum((Vector(v[i]) for i in ff), Vector()) / len(ff)
        vote += 1 if n.dot(m - c) > 0 else -1
    return f if vote >= 0 else [tuple(reversed(ff)) for ff in f]

def capsule(a, b, r, seg=10):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length; prof = []
    for i in range(5):
        t = -math.pi / 2 + math.pi / 2 * i / 4; prof.append((max(.0004, r * math.cos(t)), r * math.sin(t)))
    for i in range(5):
        t = math.pi / 2 * i / 4; prof.append((max(.0004, r * math.cos(t)), L + r * math.sin(t)))
    v, f = lathe_y(prof, seg, cap_top=True, cap_bot=True); q = Vector((0, 1, 0)).rotation_difference(d.normalized())
    return [tuple(a + q @ Vector(p)) for p in v], f

def glass(B, S, cab_v, bvh, lod):
    """window panels: patches of the cabin bubble lifted onto the body, with pillars left in paint"""
    (zb0, zb1), (zt0, zt1) = S['cab']; y0 = S['belt'] + .1; y1 = S['roof'] - .2
    zmid = (zb0 + zb1) / 2; n = 14 if lod == 0 else 7
    hw = S['W'] / 2 * .97
    def zrange(y):
        t = (y - (S['belt'] - .1)) / (S['roof'] - S['belt'] + .1); return lerp(zb0, zt0, t ** 1.4), lerp(zb1, zt1, t ** 1.1)
    def hwid(y):
        t = (y - (S['belt'] - .1)) / (S['roof'] - S['belt'] + .1); return lerp(hw * .95, hw * S['tw'], t)
    rows = lambda fn: [[fn(i / n, j / 5) for i in range(n + 1)] for j in range(6)]
    def emit(grid, d):
        P = [[project(bvh, p, d, .008)[0] for p in r] for r in grid]
        nj, ni = len(P) - 1, len(P[0]) - 1
        for j in range(len(P) - 1):
            for i in range(len(P[j]) - 1):
                u, w = (i + .5) / ni * 2 - 1, (j + .5) / nj * 2 - 1
                if u ** 4 + w ** 6 > 1.05: continue  # rounded corners
                q = [P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]]
                if any(x is None for x in q): continue
                nrm = (q[2] - q[0]).cross(q[3] - q[1])
                B.add([tuple(x) for x in q], [(0, 1, 2, 3) if nrm.dot(Vector(d)) > 0 else (3, 2, 1, 0)], *GLASS)
    # side windows (front and rear, split by the B pillar), both sides
    for s in (-1, 1):
        def side(u, w, a, b):
            y = lerp(y0, y1 - .03, w); z0, z1 = zrange(y); z0 += .16; z1 -= .2
            za, zb_ = lerp(z0, z1, a), lerp(z0, z1, b); return (s * hwid(y), y, lerp(za, zb_, u))
        emit(rows(lambda u, w: side(u, w, 0., .47)), (s, 0, 0))
        emit(rows(lambda u, w: side(u, w, .53, 1.)), (s, 0, 0))
    # windscreen and rear window
    for zs in (1, -1):
        def scr(u, w):
            y = lerp(y0 + .02, y1, w); z0, z1 = zrange(y); x = lerp(-1, 1, u) * (hwid(y) - .1)
            return (x, y, (z1 + .3) if zs > 0 else (z0 - .3))
        emit(rows(scr), (0, .35, zs))

def lights(B, S, bvh, lod):
    hw = S['W'] / 2; seg = 18 if lod == 0 else 10; F = S['L'] / 2
    yl = S['belt'] - .16
    for s in (-1, 1):
        # big round headlight "eyes" with a chrome rim
        c, n = project(bvh, (s * hw * .56, yl, F), (0, 0, 1), .004)
        if c is not None:
            if lod < 2: dome(B, c - n * .006, n, .15, .15, .035, RING, seg)
            dome(B, c + n * .006, n, .12, .12, .05, HEAD, seg)
        c, n = project(bvh, (s * hw * .82, yl - .14, F), (0, 0, 1), .004)
        # rear lamps: rounded red pills
        c, n = project(bvh, (s * hw * .6, S['belt'] - .12, -F), (0, 0, -1), .004)
        if c is not None: dome(B, c, n, .14, .07, .03, TAIL, seg, 3, up=(0, 1, 0))
    # grille: a dark smiling slot under the eyes
    c, n = project(bvh, (0, yl - .2, F), (0, 0, 1), .002)
    if c is not None: dome(B, c, n, .34, .065, .02, DARK, 20 if lod == 0 else 10, 3, up=(0, 1, 0))

def bumpers(B, S, bvh, lod):
    hw = S['W'] / 2; F = S['L'] / 2; y = S['clear'] + .2; seg = 10 if lod == 0 else 6
    for zs in (1, -1):
        c, n = project(bvh, (0, y, zs * F), (0, 0, zs), -.02)
        if c is None: continue
        pts = []
        for k in range(9):
            x = lerp(-hw * .9, hw * .9, k / 8); p, nn = project(bvh, (x, y, zs * F), (0, 0, zs), .03)
            if p is not None: pts.append(p)
        for a, b in zip(pts, pts[1:]):
            v, f = capsule(a, b, .075, seg); B.add(v, f, *BUMP)
        # number plate on the bumper
        p, nn = project(bvh, (0, y + .1, zs * F), (0, 0, zs), .08)
        if p is not None: dome(B, p, nn, .24, .07, .012, PLATEF if zs > 0 else PLATER, 4, 1, up=(0, 1, 0))

def trims(B, S, bvh, lod):
    hw = S['W'] / 2
    for s in (-1, 1):
        for zz in ((S['cab'][0][1] - .45,) if S.get('spoiler') else (S['cab'][0][1] - .45, (S['cab'][0][0] + S['cab'][0][1]) / 2 - .1)):
            p, n = project(bvh, (s * hw, S['belt'] - .08, zz), (s, 0, 0), .006)
            if p is not None and lod == 0: dome(B, p, n, .07, .022, .016, DARK, 8, 2, up=(0, 1, 0))
        # wheel well liners: dark half-shells inside each arch
        for zw in (S['zf'], S['zr']):
            seg = 14 if lod == 0 else 8; r = S['R'] + .055; w = .3; v = []; fs = []
            for i in range(seg + 1):
                a = -.25 + (math.pi + .5) * i / seg
                for xx in (s * (S['wx'] - w / 2), s * (S['wx'] + w / 2)):
                    v.append((xx, S['R'] + r * math.sin(a), zw + r * math.cos(a)))
            for i in range(seg):
                a = i * 2; fs.append((a, a + 1, a + 3, a + 2) if s > 0 else (a, a + 2, a + 3, a + 1))
            B.add(v, fs, *DARK); B.add(v, [tuple(reversed(x)) for x in fs], *DARK)
    if S.get('rails') and False:
        for s in (-1, 1):
            top, _ = project(bvh, (s * S['W'] / 2 * S['tw'] * .7, S['roof'], (S['cab'][1][0] + S['cab'][1][1]) / 2), (0, 1, 0), .05)
            yy = top.y if top is not None else S['roof']
            a = (s * S['W'] / 2 * S['tw'] * .7, yy, S['cab'][1][0] + .3); b = (a[0], yy, S['cab'][1][1] - .2)
            v, f = capsule(a, b, .03, 8); B.add(v, f, *BUMP)
    if S.get('spoiler'):
        F = S['L'] / 2; p, n = project(bvh, (0, S['belt'] + .05, -F + .25), (0, 1, 0), .0)
        if p is not None:
            for s in (-1, 1):
                v, f = capsule((s * .55, p.y, p.z), (s * .55, p.y + .12, p.z - .05), .03, 8); B.add(v, f, *DARK)
            v, f = capsule((-.75, p.y + .14, p.z - .08), (.75, p.y + .14, p.z - .08), .05, 10); B.add(v, f, *DARK)
    # underside: a dark floor so the body never shows a gap above the road
    v, f = kitlib.box(0, S['clear'] + .1, 0, S['W'] * .55, .06, S['L'] * .7); B.add(v, f, *DARK)

def wheel(lod, R=.335):
    """fat toy tyre with a domed hubcap; axle along x, outer face +x (the game flips it for the left side)"""
    B = Buf(); seg = (28, 16, 8)[lod]; w = .125
    tyre = [(R * .64, -w), (R * .9, -w - .004), (R * .985, -w * .7), (R, 0), (R * .985, w * .7), (R * .9, w + .004), (R * .66, w + .006)]
    v, f = lathe_x([(p[0], p[1]) for p in tyre], seg); B.add(v, f, *TYRE)
    if lod < 2:  # tread blocks
        for i in range(0 if lod == 0 else 99, 18):
            a = math.tau * i / 18; ca, sa = math.cos(a), math.sin(a)
            for xx in (-.06, .06):
                v, f = kitlib.box(0, 0, 0, .07, .018, .07); q = Quaternion((1, 0, 0), a)
                B.add([tuple(q @ Vector((p[0] + xx, p[1] + R * .99, p[2]))) for p in v], f, *TYRE)
    hub = [(R * .66, w + .006), (R * .62, w + .02), (R * .45, w + .04), (R * .2, w + .052), (.001, w + .055)]
    v, f = lathe_x(hub, seg); B.add(v, f, *CAP)
    v, f = lathe_x([(R * .66, -w - .002), (.001, -w + .02)], seg); B.add(v, f, *DARK); B.add(v, [tuple(reversed(x)) for x in f], *DARK)
    if lod == 0:  # five round bolts and a centre button
        for i in range(5):
            a = math.tau * i / 5 + .3
            v, f = lathe_x([(.0005, 0), (.018, .002), (.014, .012), (.0005, .014)], 8)
            B.add([(p[0] + w + .036, p[1] + math.cos(a) * R * .3, p[2] + math.sin(a) * R * .3) for p in v], f, *CAPD)
        v, f = lathe_x([(.0005, 0), (.045, .003), (.035, .016), (.0005, .02)], 14)
        B.add([(p[0] + w + .048, p[1], p[2]) for p in v], f, *RING)
    s = R / .335
    if s != 1: B.v = [(p[0], p[1] * s, p[2] * s) for p in B.v]
    return B

def build_car(name, S, out, mats):
    body, cab = build_body(S); hv, hf, _ = mesh_data(body); bvh = bvh_of(hv, hf)
    for lod, tri in enumerate((2600, 900, 320)):
        o = body.copy(); o.data = body.data.copy(); link(o); o = decimate(o, tri); v, f, _ = mesh_data(o); kill(o)
        P = Buf().add(v, f, '#ffffff')
        po = buf_object('car_%s_paint_%d' % (name, lod), P, sharp=50., mat=mats[0], attrs=False); po.name = 'car_%s_paint_%d' % (name, lod)
        D = Buf(); glass(D, S, cab, bvh, lod); lights(D, S, bvh, lod); bumpers(D, S, bvh, lod); trims(D, S, bvh, lod)
        if lod == 2:  # far copy carries its own wheels
            for zw in (S['zf'], S['zr']):
                for s in (-1, 1):
                    wb = wheel(2, S['R'])
                    D.v.extend([]); o_ = len(D.v)
                    D.v += [(p[0] * s + s * S['wx'], p[1] + S['R'], p[2] + zw) for p in wb.v]
                    D.f += [tuple(i + o_ for i in (ff if s > 0 else tuple(reversed(ff)))) for ff in wb.f]; D.a += wb.a
        do = buf_object('car_%s_detail_%d' % (name, lod), D, sharp=40., mat=mats[1]); do.name = 'car_%s_detail_%d' % (name, lod)
        if lod == 0:
            po['wheels'] = [S['wx'], S['R'], S['zf'], -S['wx'], S['R'], S['zf'], S['wx'], S['R'], S['zr'], -S['wx'], S['R'], S['zr']]; po['R'] = S['R']
            zr = (S['cab'][1][0] + S['cab'][1][1]) / 2; tp, _ = project(bvh, (0, S['roof'], zr), (0, 1, 0), 0.); ry = tp.y if tp is not None else S['roof']
            po['roof'] = [ry + .01, zr]; po['size'] = [S['W'], ry, S['L']]
        out += [po, do]
    kill(body)

mats = [bpy.data.materials.get('KitPaint') or bpy.data.materials.new('KitPaint'), bpy.data.materials.get('KitDetail') or bpy.data.materials.new('KitDetail')]
objs = []
for name in globals().get('ONLY') or list(SPECS):
    build_car(name, SPECS[name], objs, mats)
for lod in range(3):
    o = buf_object('wheel_%d' % lod, wheel(lod), sharp=35., mat=mats[1]); o.name = 'wheel_%d' % lod; objs.append(o)
result = {'objs': len(objs), 'tris': {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}}

if globals().get('EXPORT'):
    for o in sc.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True, export_apply=False, export_yup=True,
                              export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True,
                              export_materials='EXPORT', export_extras=True, export_normals=True, export_tangents=False, export_animations=False)
    result['export'] = EXPORT; result['bytes'] = os.path.getsize(EXPORT)

if globals().get('SHOT'):
    # preview: four cars in candy colours, wheels placed like the game does
    pm = {}
    def vmat(name, col=None, rough=.3, coat=.8):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
        if col: b.inputs['Base Color'].default_value = srgb(col) + (1,)
        else:
            a = nt.nodes.get('cf_attr') or nt.nodes.new('ShaderNodeVertexColor'); a.name = 'cf_attr'; a.layer_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
            e = nt.nodes.get('cf_em') or nt.nodes.new('ShaderNodeUVMap'); e.name = 'cf_em'
        b.inputs['Roughness'].default_value = rough
        try: b.inputs['Coat Weight'].default_value = coat
        except Exception: pass
        return m
    dm = vmat('cf_detail', None, .35, .3); ROT = globals().get('ROT', .55)
    cols = ['#ff5a5f', '#3ec1d3', '#ffb400', '#7b61ff', '#4caf50']
    for o in [o for o in objs]: o.hide_render = True
    for i, name in enumerate(globals().get('ONLY') or list(SPECS)):
        S = SPECS[name]; x = (i - 1.5) * 2.8
        for part, m in (('paint', vmat('cf_paint_%d' % i, cols[i], .25, 1.)), ('detail', dm)):
            src = sc.objects['car_%s_%s_0' % (name, part)]; o = src.copy(); o.data = src.data.copy(); link(o); o.hide_render = False
            o.data.materials.clear(); o.data.materials.append(m); o.matrix_world = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(ROT, 4, 'Z')
        for k in range(4):
            wx, wy, wz = [S['wx'], S['R'], S['zf'], -S['wx'], S['R'], S['zf'], S['wx'], S['R'], S['zr'], -S['wx'], S['R'], S['zr']][k * 3:k * 3 + 3]
            src = sc.objects['wheel_0']; o = src.copy(); o.data = src.data.copy(); link(o); o.hide_render = False; o.data.materials.clear(); o.data.materials.append(dm)
            o.matrix_world = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(ROT, 4, 'Z') @ Matrix.Translation(G2B((wx, wy, wz))) @ Matrix.Rotation(math.pi if wx < 0 else 0, 4, 'Z') @ Matrix.Scale(S['R'] / .335, 4)
    gm = bpy.data.materials.get('cf_ground') or bpy.data.materials.new('cf_ground'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5, .52, .55, 1)
    me = bpy.data.meshes.new('cf_ground'); me.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); me.materials.append(gm); link(bpy.data.objects.new('cf_ground', me))
    ld = bpy.data.lights.get('cf_sun') or bpy.data.lights.new('cf_sun', 'SUN'); ld.energy = 4.5; ld.color = (1, .93, .82); ld.angle = math.radians(8)
    s_ = bpy.data.objects.new('cf_sun', ld); link(s_); s_.rotation_euler = (math.radians(50), 0, math.radians(30))
    cd = bpy.data.cameras.get('cf_cam') or bpy.data.cameras.new('cf_cam'); cam = bpy.data.objects.new('cf_cam', cd); link(cam); sc.camera = cam; cd.lens = 45
    cam.location = Vector((2.5, -11, 4.2)); cam.rotation_euler = (Vector((0, 0, .7)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.get('pp_world') or bpy.data.worlds.new('pp_world'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .66, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.1
    sc.render.engine = 'BLENDER_EEVEE'
    for a, v in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('taa_render_samples', 48), ('use_fast_gi', True)):
        try: setattr(sc.eevee, a, v)
        except Exception: pass
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = 1800, 800; sc.render.use_compositing = False; sc.render.filepath = SHOT
    bpy.ops.render.render(write_still=True, scene=sc.name)
    result['shot'] = SHOT
