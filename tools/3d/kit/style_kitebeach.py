# Style test: Kite Beach in a bright, chunky cartoon style (Blender 5.x, EEVEE).
# Builds its own scene "style_kitebeach" (nothing else in the file is touched) and renders previews to kit/preview/.
# Look: soft two-tone cel shading with a rim light, ink outlines (inverted hull), chunky rounded shapes, a sunset gradient sky.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

random.seed(7)
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
OUT = os.path.join(KIT, 'preview')
os.makedirs(OUT, exist_ok=True)

sc = bpy.data.scenes.get('style_kitebeach')
if sc:
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    sc = bpy.data.scenes.new('style_kitebeach')
bpy.context.window.scene = sc
col = sc.collection

# ---------------- materials: soft cel shading + rim ----------------
def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)

def toon(name, rgb, shade=.62, rim=.35, emit=0.0):
    m = bpy.data.materials.get('st_' + name) or bpy.data.materials.new('st_' + name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    out = N('ShaderNodeOutputMaterial')
    dif = N('ShaderNodeBsdfDiffuse')
    s2r = N('ShaderNodeShaderToRGB')
    ramp = N('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'EASE'
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = .18, (shade, shade, shade * 1.05, 1)
    e[1].position, e[1].color = .42, (1, 1, 1, 1)
    base = N('ShaderNodeRGB')
    base.outputs[0].default_value = lin(rgb)
    mul = N('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    lw = N('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35
    rr = N('ShaderNodeValToRGB'); rr.color_ramp.interpolation = 'CONSTANT'
    rr.color_ramp.elements[0].color = (0, 0, 0, 1); rr.color_ramp.elements[1].position = .72; rr.color_ramp.elements[1].color = (rim, rim, rim * .9, 1)
    add = N('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'ADD'; add.inputs['Factor'].default_value = 1
    em = N('ShaderNodeEmission')
    L = nt.links.new
    L(dif.outputs[0], s2r.inputs[0]); L(s2r.outputs[0], ramp.inputs[0])
    L(ramp.outputs[0], mul.inputs[6]); L(base.outputs[0], mul.inputs[7])
    L(lw.outputs['Facing'], rr.inputs[0])
    L(mul.outputs[2], add.inputs[6]); L(rr.outputs[0], add.inputs[7])
    L(add.outputs[2], em.inputs[0]); em.inputs[1].default_value = 1 + emit
    L(em.outputs[0], out.inputs[0])
    m.diffuse_color = lin(rgb)
    return m

def flat(name, rgb, strength=1.0, alpha=1.0):
    m = bpy.data.materials.get('st_' + name) or bpy.data.materials.new('st_' + name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = lin(rgb); em.inputs[1].default_value = strength
    if alpha < 1:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = 'BLENDED'
    else:
        nt.links.new(em.outputs[0], out.inputs[0])
    return m

INK = bpy.data.materials.get('st_ink') or bpy.data.materials.new('st_ink')
INK.use_nodes = True
INK.node_tree.nodes.clear()
_o = INK.node_tree.nodes.new('ShaderNodeOutputMaterial'); _e = INK.node_tree.nodes.new('ShaderNodeEmission')
_e.inputs[0].default_value = lin((40, 30, 48)); INK.node_tree.links.new(_e.outputs[0], _o.inputs[0])
INK.use_backface_culling = True

C = {k: toon(k, v) for k, v in {
    'sand': (255, 222, 160), 'sandD': (240, 196, 130), 'trunk': (176, 118, 72), 'trunkD': (140, 88, 54), 'leaf': (90, 205, 95), 'leafD': (50, 160, 80),
    'red': (255, 84, 96), 'white': (255, 250, 244), 'yellow': (255, 206, 64), 'blue': (70, 170, 255), 'teal': (40, 210, 200), 'pink': (255, 128, 190),
    'purple': (160, 110, 255), 'wood': (200, 140, 86), 'glass': (150, 220, 255), 'tower': (245, 245, 255), 'rock': (150, 140, 160), 'orange': (255, 150, 60),
    'cloud': (255, 255, 255),
}.items()}
SEA = toon('sea', (34, 150, 235), shade=.8, rim=.15)
SHALLOW = flat('shallow', (110, 235, 230), 1.0, .85)
FOAM = flat('foam', (255, 255, 255), 1.2)

# ---------------- mesh helpers ----------------
def link_obj(name, me, mat=None):
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    if mat:
        me.materials.append(mat)
    return o

def bm_obj(name, bm, mat=None, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    return link_obj(name, me, mat)

def sphere(name, loc, r, mat, sc=(1, 1, 1), seg=24):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    o = bm_obj(name, bm, mat); o.location = loc; o.scale = sc; return o

def box(name, loc, size, mat, bevel=.08, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    o = bm_obj(name, bm, mat, smooth=False); o.location = loc; o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'NONE'
        o.modifiers.new('wn', 'WEIGHTED_NORMAL') if hasattr(bpy.types, 'WeightedNormalModifier') else None
        for p in o.data.polygons:
            p.use_smooth = True
    return o

def cyl(name, loc, r, h, mat, r2=None, seg=24, rot=(0, 0, 0), bevel=.0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = bm_obj(name, bm, mat); o.location = loc; o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    return o

def ink(o, th=.035):
    """inverted-hull outline"""
    if o.type != 'MESH':
        return
    if INK.name not in [m.name for m in o.data.materials if m]:
        o.data.materials.append(INK)
    s = o.modifiers.new('ink', 'SOLIDIFY'); s.thickness = th; s.offset = 1; s.use_flip_normals = True; s.use_rim = False
    s.material_offset = len(o.data.materials) - 1

def blob(name, balls, mat, res=.12, thr=.6):
    mb = bpy.data.metaballs.new(name + '_mb'); mb.resolution = res; mb.render_resolution = res; mb.threshold = thr
    for b in balls:
        e = mb.elements.new(); e.co = Vector(b[:3]); e.radius = b[3]
    mo = bpy.data.objects.new(name + '_tmp', mb); col.objects.link(mo); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(mo.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(mo, do_unlink=True); bpy.data.metaballs.remove(mb)
    for p in me.polygons:
        p.use_smooth = True
    return link_obj(name, me, mat)

# ---------------- ground: soft dunes of sand, the sea, foam ----------------
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=80, y_segments=50, size=1)
for v in bm.verts:
    x, y = v.co.x * 90, v.co.y * 45 - 18
    v.co.x, v.co.y = x, y
    shore = max(0, min(1, (y - 6) / 9))
    v.co.z = globals().get('DUNE', 1.0) * (math.sin(x * .18) * .35 + math.sin(x * .07 + y * .3) * .45 + math.cos(y * .25) * .25) * (1 - shore) * .9 - shore * 1.0 + .3
sand = bm_obj('sand', bm, C['sand'])
sea = cyl('sea', (0, 150, -.55), 220, .1, SEA, seg=64)
shal = cyl('shallow', (0, 22, -.45), 1, .02, SHALLOW, seg=48); shal.scale = (95, 9, 1)
for i in range(3):
    bm = bmesh.new()
    pts = [Vector((x, 13.2 + i * 2.6 + math.sin(x * .35 + i) * .45, -.38 + i * .02)) for x in [j * .8 - 70 for j in range(176)]]
    for a, b in zip(pts, pts[1:]):
        w = .35 - i * .08
        v1 = bm.verts.new(a + Vector((0, -w, 0))); v2 = bm.verts.new(b + Vector((0, -w, 0))); v3 = bm.verts.new(b + Vector((0, w, 0))); v4 = bm.verts.new(a + Vector((0, w, 0)))
        bm.faces.new((v1, v2, v3, v4))
    bm_obj('foam%d' % i, bm, FOAM)

# ---------------- shape helpers (Blender coordinates, z up) ----------------
def lathe_n(name, prof, pos, mat, seg=24, rot=(0, 0, 0), scale=(1, 1, 1)):
    """a turned shape: profile [(radius, height)...] spun round the local z axis"""
    bm = bmesh.new()
    rings = []
    for r, h in prof:
        rings.append([bm.verts.new((r * math.cos(k / seg * 2 * math.pi), r * math.sin(k / seg * 2 * math.pi), h)) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            try:
                bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = bm_obj(name, bm, mat)
    o.location = pos; o.rotation_euler = rot; o.scale = scale
    return o


def tube_n(name, path, radii, mat, seg=8):
    bm = bmesh.new()
    P = [Vector(p) for p in path]
    n = len(P)
    rings = []
    for i in range(n):
        t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        ref = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))
        nx = t.cross(ref).normalized(); ny = t.cross(nx).normalized()
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        rings.append([bm.verts.new(P[i] + (nx * math.cos(k / seg * 2 * math.pi) + ny * math.sin(k / seg * 2 * math.pi)) * r) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return bm_obj(name, bm, mat)


def leaf_into(bm, p, d, side, ln, lw, fold=.35):
    """a slim leaflet from p along d (unit), widest in the middle, folded along its midrib"""
    d = Vector(d).normalized()
    up = Vector((0, 0, 1))
    s = d.cross(up)
    if s.length < 1e-4:
        s = Vector((1, 0, 0))
    s.normalize()
    rows = []
    for j in range(4):
        u = j / 3
        w = lw * math.sin(math.pi * min(1, u * 1.05)) * .5 + .002
        c = p + d * ln * u
        lift = up * w * fold
        rows.append((bm.verts.new(c - s * w + lift), bm.verts.new(c), bm.verts.new(c + s * w + lift)))
    for r0, r1 in zip(rows, rows[1:]):
        bm.faces.new((r0[0], r1[0], r1[1], r0[1])); bm.faces.new((r0[1], r1[1], r1[2], r0[2]))


# ---------------- palms: ringed trunks and real drooping fronds with leaflets ----------------
def palm(x, y, s=1.0, lean=.25, turn=0.0):
    g = bpy.data.objects.new('palm', None); col.objects.link(g); g.location = (x, y, 0); g.rotation_euler = (0, 0, turn); g.scale = (s, s, s)
    path = [Vector((math.sin(t * 1.6) * lean * 3.2, 0, t * 6.4)) for t in [i / 12 for i in range(13)]]
    rad = [(.36 - .12 * i / 12) * (1.08 if i % 2 else 1.0) for i in range(13)]
    tr = tube_n('trunk', path, rad, C['trunk'], 12); tr.parent = g
    for i in range(1, 12):  # bark collars
        ring = lathe_n('trunkring', [(rad[i] * .98, -.05), (rad[i] * 1.12, 0), (rad[i] * 1.06, .1), (rad[i] * .9, .12)], path[i], C['trunkD'], 12)
        ring.parent = g
    top = path[-1] + Vector((0, 0, .25))
    lathe_n('crown', [(0, -.2), (.34, -.2), (.4, 0), (.3, .25), (0, .32)], top - Vector((0, 0, .1)), C['trunkD'], 12).parent = g
    for k in range(4):
        a = k / 4 * 2 * math.pi + .4
        lathe_n('coco', [(.2 * math.sin(t), -.22 * math.cos(t)) for t in [j / 8 * math.pi for j in range(9)]], top + Vector((math.cos(a) * .3, math.sin(a) * .3, -.3)), C['trunkD'], 10).parent = g
    bl, br = bmesh.new(), bmesh.new()
    rach = []
    for k in range(12):
        a = k / 12 * 2 * math.pi + random.uniform(-.12, .12)
        L = 3.1 + random.uniform(-.3, .5)
        lift = .75 if k % 3 == 0 else .35  # some fronds stand up, most arch over and droop
        droop = .32 + random.uniform(0, .1)
        dirv = Vector((math.cos(a), math.sin(a), 0))
        pts = []
        n = 15
        for i in range(n + 1):
            u = i / n
            pts.append(top + dirv * u * L + Vector((0, 0, lift * u * L - droop * (u * L) ** 2)))
        rach.append(pts)
        for i in range(1, n):
            u = i / n
            tang = (pts[i + 1] - pts[i - 1]).normalized()
            side = tang.cross(Vector((0, 0, 1))).normalized()
            ln = (1.15 - .75 * u) * (.7 + .3 * math.sin(math.pi * min(1, u * 1.6)))
            for sd in (-1, 1):
                d = (side * sd * .8 + tang * .45 + Vector((0, 0, -.55))).normalized()  # leaflets hang down in a V
                leaf_into(bl if (i + sd) % 3 else br, pts[i], d, sd, ln, .16)
    for pts in rach:
        o = tube_n('rachis', pts, [.05 * (1 - .8 * i / 15) + .008 for i in range(16)], C['leafD'], 5); o.parent = g
    for bm_, m in ((bl, C['leaf']), (br, C['leafD'])):
        o = bm_obj('leaf', bm_, m)
        o.parent = g
    return g


for (x, y, s, l, t) in [(-15, -6, 1.15, .3, .3), (-9, -9, .95, -.25, 1.2), (12, -7, 1.2, .35, 2.4), (18, -10, .9, -.3, -.4), (-24, -3, 1.0, .25, .9), (26, -4, 1.1, .3, 2.0), (4, -13, .85, -.2, .2)]:
    palm(x, y, s, l, t)

# ---------------- lifeguard tower: braced legs, a cabin with windows, a pitched roof, a ramp, a flag and a life ring ----------------
TX, TY = -6, 3
tw = []
for sx in (-1, 1):
    for sy in (-1, 1):
        tw.append(tube_n('leg', [(TX + sx * 1.0, TY + sy * 1.0, 0), (TX + sx * .8, TY + sy * .8, 2.6)], .1, C['white'], 10))
    tw.append(tube_n('brace', [(TX + sx * .97, TY - .97, .3), (TX + sx * .83, TY + .83, 2.3)], .05, C['white'], 6))
    tw.append(tube_n('brace', [(TX - .97, TY + sx * .97, .3), (TX + .83, TY + sx * .83, 2.3)], .05, C['white'], 6))
tw.append(box('deck', (TX, TY, 2.7), (2.3, 2.3, .22), C['wood'], .06))
for sx in (-1, 1):
    tw.append(tube_n('railing', [(TX + sx * 1.1, TY - 1.1, 2.8), (TX + sx * 1.1, TY - 1.1, 3.4)], .04, C['white'], 6))
tw.append(tube_n('railing', [(TX - 1.1, TY - 1.1, 3.4), (TX + 1.1, TY - 1.1, 3.4)], .04, C['white'], 6))
tw.append(box('hut', (TX, TY + .25, 3.55), (1.8, 1.4, 1.5), C['red'], .1))
for wx in (-.45, .45):
    tw.append(box('win', (TX + wx, TY - .47, 3.75), (.6, .04, .55), C['glass'], .03))
    tw.append(box('winframe', (TX + wx, TY - .46, 3.75), (.7, .03, .65), C['white'], .03))
tw.append(box('stripe', (TX, TY - .46, 3.08), (1.82, .04, .22), C['white'], .03))
# a pitched roof with eaves
bm = bmesh.new()
pts = [(-1.25, -1.05, 0), (1.25, -1.05, 0), (1.25, 1.35, 0), (-1.25, 1.35, 0), (0, -1.05, .7), (0, 1.35, .7)]
vs = [bm.verts.new(p) for p in pts]
for f in ((0, 1, 4), (3, 5, 2), (0, 4, 5, 3), (1, 2, 5, 4), (0, 3, 2, 1)):
    bm.faces.new([vs[i] for i in f])
rf = bm_obj('roof', bm, C['yellow'], smooth=False); rf.location = (TX, TY, 4.3)
b_ = rf.modifiers.new('bev', 'BEVEL'); b_.width = .05; b_.segments = 2
tw.append(rf)
tw.append(box('ramp', (TX, TY + 2.4, 1.35), (.9, 3.0, .1), C['wood'], .03, rot=(math.radians(-42), 0, 0)))
for k in range(8):
    tw.append(box('rung', (TX, TY + 1.4 + k * .27, .35 + k * .3 + .05), (.9, .08, .05), C['trunkD'], .02))
tw.append(tube_n('flagpole', [(TX + .9, TY + .9, 4.2), (TX + .9, TY + .9, 6.0)], .03, C['white'], 6))
bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((0, 0, 0), (.8, .05, -.15), (0, 0, -.5))]; bm.faces.new(vs)
fl = bm_obj('flag', bm, C['red']); fl.location = (TX + .92, TY + .9, 5.95); fl.modifiers.new('sol', 'SOLIDIFY').thickness = .02
lathe_n('lifering', [(.22 + .07 * math.cos(t), .07 * math.sin(t)) for t in [j / 10 * 2 * math.pi for j in range(11)]], (TX + .6, TY - .5, 3.5), C['orange'], 20, rot=(math.pi / 2, 0, 0))
for k in range(4):
    a = k / 4 * 2 * math.pi + math.pi / 4
    box('ringband', (TX + .6 + math.cos(a) * .22, TY - .52, 3.5 + math.sin(a) * .22), (.08, .12, .16), C['white'], .02, rot=(0, -a, 0))


# ---------------- umbrellas: scalloped canopies with ribs and a finial ----------------
def umbrella(x, y, cols, tilt=.15):
    pole = tube_n('pole', [(x, y - math.sin(tilt) * .1, 0), (x, y + math.sin(tilt) * 2.6, 2.6)], .05, C['white'], 8)
    cy = y + math.sin(tilt) * 2.6
    for i in range(8):
        a0, a1 = i / 8 * 2 * math.pi, (i + 1) / 8 * 2 * math.pi
        bm = bmesh.new()
        tip = bm.verts.new((0, 0, .8))
        rows = []
        for ring, (rr, zz) in enumerate(((.8, .55), (1.5, .25), (2.1, -.05))):
            rows.append([bm.verts.new((math.cos(a0 + (a1 - a0) * k / 4) * rr, math.sin(a0 + (a1 - a0) * k / 4) * rr, zz + (.1 * math.sin(k / 4 * math.pi) if ring == 2 else 0))) for k in range(5)])
        for a, b in zip(rows[0], rows[0][1:]):
            bm.faces.new((tip, a, b))
        for r0, r1 in zip(rows, rows[1:]):
            for k in range(4):
                bm.faces.new((r0[k], r1[k], r1[k + 1], r0[k + 1]))
        o = bm_obj('canopy', bm, C[cols[i % 2]])
        o.location = (x, cy, 2.55); o.rotation_euler = (tilt, 0, 0)
        o.modifiers.new('sol', 'SOLIDIFY').thickness = .04
    lathe_n('finial', [(0, 0), (.08, 0), (.1, .08), (0, .2)], (x, cy + math.sin(tilt) * .8, 3.3), C['white'], 10, rot=(tilt, 0, 0))


umbrella(3, 1, ('red', 'white')); umbrella(9, -1.5, ('blue', 'yellow'), -.1); umbrella(-13, 1.5, ('pink', 'white'), .1); umbrella(20, 0, ('teal', 'white'))


# ---------------- towels: soft, a little rumpled, with stripes and a fringe ----------------
def towel(x, y, cols, r):
    nx, ny = 6, 12
    W_, L_ = 1.2, 2.3
    for band in range(ny):
        bm = bmesh.new()
        rows = []
        for j in (band, band + 1):
            v = j / ny
            rows.append([bm.verts.new(((i / nx - .5) * W_, (v - .5) * L_, .34 + .025 * math.sin(i * 1.7 + j * 1.1) * math.sin(v * math.pi))) for i in range(nx + 1)])
        for i in range(nx):
            bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
        c = cols[0] if band in (1, 2, 9, 10) else cols[1] if band in (0, 11) else cols[2]
        o = bm_obj('towel', bm, C[c]); o.location = (x, y, 0); o.rotation_euler = (0, 0, r)
        o.modifiers.new('sol', 'SOLIDIFY').thickness = .03
    for e in (-1, 1):
        for i in range(9):
            px = (i / 8 - .5) * W_ * .95
            p0 = Vector((px, e * L_ / 2, .345)); p1 = Vector((px + .02, e * (L_ / 2 + .12), .33))
            R_ = Matrix.Rotation(r, 3, 'Z')
            tube_n('fringe', [Vector((x, y, 0)) + R_ @ p0, Vector((x, y, 0)) + R_ @ p1], .012, C[cols[1]], 4)


towel(3.8, 2.6, ('white', 'yellow', 'yellow'), .3); towel(9.5, .2, ('white', 'pink', 'pink'), -.2)
towel(-12, 3, ('yellow', 'teal', 'teal'), .15); towel(20.5, 1.8, ('white', 'purple', 'purple'), 0)
# flip-flops on two of the towels
for (x, y, r, c) in ((3.6, 3.5, .5, 'pink'), (9.3, 1.1, -.4, 'blue')):
    for side in (-1, 1):
        bm = bmesh.new()
        ring = [bm.verts.new((.065 * math.sin(t) * (1 + .25 * math.cos(t)), .14 * math.cos(t), 0)) for t in [j / 16 * 2 * math.pi for j in range(16)]]
        bm.faces.new(ring)
        o = bm_obj('flipflop', bm, C[c]); o.location = (x + side * .12, y, .37); o.rotation_euler = (0, 0, r)
        o.modifiers.new('sol', 'SOLIDIFY').thickness = .025


# ---------------- beach balls (coloured gores), a surfboard with a fin, a cooler ----------------
def beach_ball(x, y, r=.42):
    cols = ('red', 'white', 'blue', 'yellow', 'white', 'teal')
    for g_ in range(6):
        bm = bmesh.new()
        rows = []
        for i in range(9):
            t = i / 8 * math.pi
            rows.append([bm.verts.new((r * math.sin(t) * math.cos(g_ / 6 * 2 * math.pi + k / 4 * 2 * math.pi / 6), r * math.sin(t) * math.sin(g_ / 6 * 2 * math.pi + k / 4 * 2 * math.pi / 6), -r * math.cos(t))) for k in range(5)])
        for a, b in zip(rows, rows[1:]):
            for k in range(4):
                try:
                    bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
                except ValueError:
                    pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        o = bm_obj('ball', bm, C[cols[g_]]); o.location = (x, y, .3 + r); o.rotation_euler = (.4, .3, 0)
    lathe_n('ballcap', [(0, 0), (.09, 0), (.09, .02), (0, .03)], (x, y, .3 + r), C['white'], 12, rot=(.4, .3, 0), scale=(1, 1, 1))


beach_ball(6, 4); beach_ball(-3.2, 2.2, .34); beach_ball(16.5, -3, .38)
bm = bmesh.new()
outline = [(.42 * math.copysign(abs(math.sin(t)) ** .7, math.sin(t)), 1.35 * math.cos(t)) for t in [j / 32 * 2 * math.pi for j in range(32)]]
top_ = [bm.verts.new((px, py, .04)) for px, py in outline]; bot = [bm.verts.new((px * .95, py * .97, -.04)) for px, py in outline]
bm.faces.new(top_); bm.faces.new(bot[::-1])
for k in range(32):
    bm.faces.new((top_[k], bot[k], bot[(k + 1) % 32], top_[(k + 1) % 32]))
sb = bm_obj('surf', bm, C['orange']); sb.location = (-2.5, 5.5, .62); sb.rotation_euler = (math.radians(70), 0, math.radians(-20))
b_ = sb.modifiers.new('bev', 'BEVEL'); b_.width = .03; b_.segments = 2
bm = bmesh.new(); ring = [bm.verts.new((0, py, px)) for px, py in ((0, -1.05), (.22, -1.15), (0, -.8))]; bm.faces.new(ring)
fin = bm_obj('surfS', bm, C['white']); fin.parent = sb; fin.modifiers.new('sol', 'SOLIDIFY').thickness = .03
st = box('surfS', (0, 0, .045), (.06, 2.4, .01), C['white'], 0); st.parent = sb
box('cooler', (5.2, 3.3, .55), (.75, .5, .5), C['blue'], .08); box('coolerlid', (5.2, 3.3, .83), (.8, .55, .1), C['white'], .05)
tube_n('coolerh', [(4.95, 3.3, .88), (4.95, 3.3, .98), (5.45, 3.3, .98), (5.45, 3.3, .88)], .025, C['white'], 6)

# ---------------- a proper sandcastle: a keep, four crenellated towers, walls, a gate, a moat, flags, a bucket and spade ----------------
CX, CY = 12.5, 4.5


def crenel(cx, cy, z, r, n, mat):
    for k in range(n):
        a = k / n * 2 * math.pi
        box('merlon', (cx + math.cos(a) * r, cy + math.sin(a) * r, z), (.13, .13, .14), mat, .025, rot=(0, 0, a))


lathe_n('keep', [(0, 0), (.62, 0), (.58, .8), (.52, 1.05), (0, 1.05)], (CX, CY, .25), C['sandD'], 20)
crenel(CX, CY, 1.36, .48, 10, C['sandD'])
lathe_n('keep_top', [(0, 0), (.32, 0), (.28, .45), (0, .5)], (CX, CY, 1.3), C['sandD'], 16)
lathe_n('keep_cone', [(0, 0), (.3, 0), (0, .45)], (CX, CY, 1.8), C['sand'], 16)
for k in range(4):
    a = k / 4 * 2 * math.pi + .4
    tx, ty = CX + math.cos(a) * 1.15, CY + math.sin(a) * 1.15
    lathe_n('tower', [(0, 0), (.34, 0), (.3, .65), (.33, .7), (0, .7)], (tx, ty, .25), C['sandD'], 14)
    crenel(tx, ty, 1.0, .27, 6, C['sandD'])
    b2 = (k + 1) % 4
    a2 = b2 / 4 * 2 * math.pi + .4
    mx, my = (tx + CX + math.cos(a2) * 1.15) / 2, (ty + CY + math.sin(a2) * 1.15) / 2
    ang = math.atan2(CY + math.sin(a2) * 1.15 - ty, CX + math.cos(a2) * 1.15 - tx)
    box('cwall', (mx, my, .5), (1.4, .2, .45), C['sandD'], .04, rot=(0, 0, ang))
lathe_n('gate', [(.22 * math.cos(t), .3 + .2 * math.sin(t)) for t in [j / 8 * math.pi for j in range(9)]], (CX - .02, CY - .95, .25), C['trunkD'], 6, rot=(math.pi / 2, 0, 0), scale=(1, .4, 1))
lathe_n('moat', [(1.6, 0), (1.95, 0), (1.95, .02), (1.6, .02)], (CX, CY, .27), SEA, 40)
tube_n('flagp', [(CX, CY, 2.2), (CX, CY, 2.9)], .015, C['white'], 6)
bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((0, 0, 0), (.35, 0, -.1), (0, 0, -.22))]; bm.faces.new(vs)
o = bm_obj('flag', bm, C['red']); o.location = (CX, CY, 2.88); o.modifiers.new('sol', 'SOLIDIFY').thickness = .02
lathe_n('bucket', [(0, 0), (.16, 0), (.2, .32), (.21, .34), (.19, .34), (.18, .05), (0, .05)], (CX + 2.3, CY - .6, .28), C['yellow'], 18)
tube_n('bucket_h', [(CX + 2.3 + .2 * math.cos(t), CY - .6, .62 + .12 * math.sin(t)) for t in [j / 8 * math.pi for j in range(9)]], .012, C['blue'], 5)
tube_n('spade', [(CX + 2.0, CY + .2, .3), (CX + 1.6, CY + .5, .75)], .025, C['blue'], 6)
box('spade_b', (CX + 2.1, CY + .12, .32), (.22, .05, .28), C['blue'], .03, rot=(0, .9, .6))
# shells and starfish scattered on the sand
for (x, y, r) in ((1.5, 4.8, 0), (-7.5, 6.5, 1), (10.5, 7.5, 2), (-16, 7, .5), (18, 6.5, 1.4), (4, 8.5, .8)):
    bm = bmesh.new()
    ring = [bm.verts.new(((.16 if k % 2 == 0 else .07) * math.cos(k / 10 * 2 * math.pi), (.16 if k % 2 == 0 else .07) * math.sin(k / 10 * 2 * math.pi), 0)) for k in range(10)]
    bm.faces.new(ring)
    o = bm_obj('starfish', bm, C['orange']); o.location = (x, y, .33); o.rotation_euler = (0, 0, r)
    b_ = o.modifiers.new('sol', 'SOLIDIFY'); b_.thickness = .04
    lathe_n('shell', [(0, 0), (.08, 0), (.06, .04), (0, .06)], (x + .5, y - .3, .31), C['pink'], 8, scale=(1, .8, 1))
# two sun loungers under the umbrellas
for (x, y, r) in ((1.5, -.6, .2), (10.8, -3.0, -.3)):
    R_ = Matrix.Rotation(r, 3, 'Z')
    for (lx, ly) in ((-.3, -.9), (.3, -.9), (-.3, .8), (.3, .8)):
        p = Vector((x, y, 0)) + R_ @ Vector((lx, ly, 0))
        tube_n('lounger_leg', [p, p + Vector((0, 0, .32))], .025, C['white'], 6)
    box('lounger', (x, y, .38), (.75, 1.9, .08), C['white'], .04, rot=(0, 0, r))
    bk = box('lounger_back', (x, y, .5), (.75, .7, .08), C['white'], .04, rot=(math.radians(50), 0, r))
    bk.location = Vector((x, y, .62)) + R_ @ Vector((0, 1.05, 0))
    pad = box('lounger_pad', (x, y, .44), (.66, 1.8, .06), C['teal'], .03, rot=(0, 0, r))

# ---------------- the skyline across the water: the sail hotel and a few chunky towers ----------------
def sail_hotel(x, y, s):
    g = bpy.data.objects.new('sailhotel', None); col.objects.link(g); g.location = (x, y, 0); g.scale = (s, s, s); g.rotation_euler = (0, 0, .6)
    bm = bmesh.new(); N, H = 18, 30
    rows = []
    for i in range(N + 1):
        t = i / N
        r = math.sin(t * math.pi * .93) * 9 * (1 - t * .25)
        rows.append([bm.verts.new((r * a / 6, math.sin(a / 6 * math.pi) * r * .22, t * H)) for a in range(7)])
    for i in range(N):
        for j in range(6):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    sl = bm_obj('sail', bm, C['tower']); sl.modifiers.new('sol', 'SOLIDIFY').thickness = .5; sl.parent = g; ink(sl, .12)
    sp = cyl('spine', (0, 0, H / 2 + 1), .6, H + 2, C['tower'], seg=10); sp.parent = g; ink(sp, .1)
    m = cyl('mast', (0, 0, H + 5), .25, 6, C['white'], r2=.05, seg=8); m.parent = g
    bm = bmesh.new(); rows = []
    for i in range(N + 1):
        t = i / N
        r = math.sin(t * math.pi * .93) * 9 * (1 - t * .25) * .95
        rows.append([bm.verts.new((r * a / 6, -1.2 - math.sin(a / 6 * math.pi) * r * .08, t * H * .97)) for a in range(7)])
    for i in range(N):
        for j in range(6):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    gl = bm_obj('glassface', bm, C['glass']); gl.modifiers.new('sol', 'SOLIDIFY').thickness = .3; gl.parent = g
    hp = cyl('helipad', (-3.5, .5, H * .82), 2.2, .3, C['white'], seg=24); hp.parent = g; ink(hp, .08)
    isl = blob('island', [(0, 0, 0, 6), (5, 2, 0, 5)], C['sandD'], .5); isl.location = (0, 0, -3.5); isl.parent = g
sail_hotel(-70, 120, 1.5)
for (x, y, w, h, c) in [(40, 150, 8, 40, 'glass'), (52, 160, 7, 55, 'blue'), (64, 150, 9, 34, 'glass'), (78, 165, 6, 48, 'purple'), (90, 152, 10, 30, 'glass')]:
    t = box('tower', (x, y, h / 2 - 1), (w, w, h), C[c], .6); ink(t, .15)
    cap = box('cap', (x, y, h), (w * .7, w * .7, 2), C['white'], .4); ink(cap, .1)
    for k in range(int(h // 5)):
        st = box('win', (x, y - w / 2 - .05, 3 + k * 5), (w * .8, .1, 1.2), C['white' if c != 'glass' else 'blue'], .1)

# ---------------- clouds and kites ----------------
for (x, y, z, s) in [(-40, 90, 34, 5), (10, 110, 40, 6), (55, 95, 30, 4), (-5, 70, 24, 3.2), (35, 70, 26, 3.5)]:
    c = blob('cloud', [(0, 0, 0, s), (s * 1.2, 0, -s * .2, s * .8), (-s * 1.2, 0, -s * .25, s * .75), (s * .5, 0, s * .45, s * .7), (-s * .4, 0, s * .4, s * .65)], C['cloud'], s * .12)
    c.location = (x, y, z); ink(c, s * .03)

def kite(x, y, z, c1, c2, roll=0.0):
    g = bpy.data.objects.new('kite', None); col.objects.link(g); g.location = (x, y, z); g.rotation_euler = (math.radians(-15), roll, 0)
    for (pts, c) in [([(0, 0, 1.2), (-1, 0, 0), (0, 0, 0)], c1), ([(0, 0, 1.2), (0, 0, 0), (1, 0, 0)], c2), ([(-1, 0, 0), (0, 0, -1.9), (0, 0, 0)], c2), ([(0, 0, 0), (0, 0, -1.9), (1, 0, 0)], c1)]:
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in pts]; bm.faces.new(vs)
        o = bm_obj('kp', bm, C[c], smooth=False); o.modifiers.new('sol', 'SOLIDIFY').thickness = .06; o.parent = g; ink(o, .03)
    for i in range(6):
        b = box('bow', (math.sin(i * .9) * .3, 0, -2.3 - i * .55), (.45, .05, .2), C[c1 if i % 2 else c2], .05); b.parent = g
    bm = bmesh.new(); a = bm.verts.new((0, 0, -1.9)); b2 = bm.verts.new((0, -z * .3, -z + .5)); bm.edges.new((a, b2))
    s = bm_obj('string', bm); sk = s.modifiers.new('sk', 'SKIN'); s.parent = g
    for v in s.data.skin_vertices[0].data:
        v.radius = (.025, .025)
    s.data.materials.append(C['white'])
if not globals().get('NO_KITES'):
    for (x, y, z, a, b, r) in [(-6, 16, 11, 'red', 'yellow', .2), (5, 22, 14, 'blue', 'pink', -.15), (15, 14, 9, 'purple', 'teal', .25), (-18, 20, 12, 'orange', 'white', -.1)]:
        kite(x, y, z, a, b, r)

# ---------------- Tiger (from the anniversary kit) on the sand ----------------
kit = bpy.data.scenes.get('anniv_kit')
if kit and 'tiger' in kit.objects and not globals().get('NO_TIGER'):
    def take(o):
        cp = o.copy()
        col.objects.link(cp)
        for ch in o.children:
            c2 = take(ch); c2.parent = cp
        return cp
    tg = take(kit.objects['tiger'])
    tg.location = (1.2, -1.5, .12); tg.rotation_euler = (0, 0, math.radians(200)); tg.scale = (1.5, 1.5, 1.5)
    for o in [tg] + list(tg.children_recursive):
        if o.type == 'MESH':
            o.data = o.data.copy()
            mats = [m for m in o.data.materials]
            for i, m in enumerate(mats):
                if m and m.name.startswith('tg_'):
                    rgb = tuple(int(255 * (c ** (1 / 2.2))) for c in m.diffuse_color[:3])
                    o.data.materials[i] = toon('tg_' + m.name, rgb, shade=.7, rim=.4)
            ink(o, .012)

# ---------------- every remaining mesh gets an outline (sand, sea get none) ----------------
for o in col.objects:
    if o.type == 'MESH' and not any(m.type == 'SOLIDIFY' and m.name == 'ink' for m in o.modifiers) and o.name not in ('sand', 'sea', 'shallow') and not o.name.startswith(('foam', 'towelS', 'string', 'surfS', 'ballS')):
        ink(o, .03)

# ---------------- light, sky, camera, render ----------------
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); col.objects.link(sun)
sun.data.energy = 3.0; sun.data.angle = math.radians(6); sun.rotation_euler = (math.radians(58), 0, math.radians(-150))
w = sc.world or bpy.data.worlds.new('style_sky'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); rmp = nt.nodes.new('ShaderNodeValToRGB'); bg = nt.nodes.new('ShaderNodeBackground'); wo = nt.nodes.new('ShaderNodeOutputWorld')
els = rmp.color_ramp.elements
els[0].position, els[0].color = 0.0, lin((255, 190, 150))
els[1].position, els[1].color = .45, lin((70, 150, 255))
mid = els.new(.12); mid.color = lin((255, 170, 200))
mid2 = els.new(.25); mid2.color = lin((150, 185, 255))
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], rmp.inputs[0]); nt.links.new(rmp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], wo.inputs[0])
bg.inputs[1].default_value = 1.0
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = .1
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, 100
try:
    sc.eevee.use_shadows = True
except Exception:
    pass
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam
cam.data.lens = 30

def shot(name, loc, target):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)

if not globals().get('NO_RENDER'):
    shot('style_beach_1.png', (3.5, -9.5, 2.6), (1.0, 10, 3.2))
    shot('style_beach_2.png', (-22, -14, 9), (2, 14, 2))
result = {'objects': len(col.objects)}
