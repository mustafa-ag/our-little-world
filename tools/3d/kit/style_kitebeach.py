# Style test: Kite Beach in a bright, chunky, Fortnite-like cartoon style (Blender 5.x, EEVEE).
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

# ---------------- chunky palms ----------------
def palm(x, y, s=1.0, lean=.25, turn=0.0):
    g = bpy.data.objects.new('palm', None); col.objects.link(g); g.location = (x, y, 0); g.rotation_euler = (0, 0, turn); g.scale = (s, s, s)
    p, n = Vector((0, 0, 0)), 7
    for i in range(n):
        t = i / n
        q = Vector((math.sin(t * 1.6) * lean * 3.2, 0, t * 6.4))
        seg = cyl('trunk', (0, 0, 0), .42 - t * .14, 1.0, C['trunk' if i % 2 else 'trunkD'], r2=.36 - t * .14, seg=10, bevel=.06)
        d = (q - p)
        seg.location = p + d * .5 + Vector((0, 0, .45))
        seg.rotation_euler = (0, math.atan2(d.x, d.z), 0)
        seg.parent = g; ink(seg, .03); p = q
    top = p + Vector((0, 0, .9))
    co = sphere('coco', top + Vector((.2, .25, -.35)), .3, C['trunkD']); co.parent = g
    for k in range(13):
        a = k / 13 * 2 * math.pi + random.uniform(-.12, .12)
        bm = bmesh.new()
        L, W = 3.0 + random.uniform(-.3, .5), .42
        prev = None
        rows = []
        for j in range(9):
            u = j / 8
            dist = u * L
            drop = (u ** 1.6) * 2.4 - u * .7
            c = top + Vector((math.cos(a) * dist, math.sin(a) * dist, -drop))
            w = W * math.sin(min(1, u * 1.1) * math.pi) * (1.25 if j % 2 else .8) + .03
            side = Vector((-math.sin(a), math.cos(a), 0)) * w
            fold = Vector((0, 0, w * .35))
            rows.append((bm.verts.new(c - side + fold), bm.verts.new(c), bm.verts.new(c + side + fold)))
        for r0, r1 in zip(rows, rows[1:]):
            bm.faces.new((r0[0], r1[0], r1[1], r0[1])); bm.faces.new((r0[1], r1[1], r1[2], r0[2]))
        lf = bm_obj('leaf', bm, C['leaf' if k % 2 else 'leafD'])
        lf.modifiers.new('sol', 'SOLIDIFY').thickness = .08
        lf.parent = g; ink(lf, .03)
    return g

for (x, y, s, l, t) in [(-15, -6, 1.15, .3, .3), (-9, -9, .95, -.25, 1.2), (12, -7, 1.2, .35, 2.4), (18, -10, .9, -.3, -.4), (-24, -3, 1.0, .25, .9), (26, -4, 1.1, .3, 2.0), (4, -13, .85, -.2, .2)]:
    palm(x, y, s, l, t)

# ---------------- lifeguard tower, umbrellas, towels, ball, surfboard, sandcastle ----------------
tw = []
for sx in (-1, 1):
    for sy in (-1, 1):
        tw.append(cyl('leg', (-6 + sx * .8, 3 + sy * .8, 1.3), .12, 2.6, C['white'], seg=10, rot=(sy * .1, -sx * .1, 0)))
tw.append(box('deck', (-6, 3, 2.7), (2.2, 2.2, .3), C['yellow'], .1))
tw.append(box('hut', (-6, 3, 3.6), (1.8, 1.8, 1.5), C['red'], .14))
tw.append(box('win', (-6, 2.08, 3.7), (1.3, .05, .7), C['glass'], .05))
tw.append(box('roof', (-6, 3, 4.55), (2.4, 2.4, .35), C['white'], .12))
tw.append(box('stripe', (-6, 2.1, 3.15), (1.82, .06, .3), C['white'], .04))
tw.append(box('ramp', (-6, 5.1, 1.35), (.9, 2.8, .12), C['wood'], .04, rot=(math.radians(-42), 0, 0)))
for o in tw:
    ink(o)

def umbrella(x, y, cols, tilt=.15):
    pole = cyl('pole', (x, y, 1.35), .06, 2.7, C['white'], seg=8, rot=(tilt, 0, 0)); ink(pole, .02)
    for i in range(8):
        a0, a1 = i / 8 * 2 * math.pi, (i + 1) / 8 * 2 * math.pi
        bm = bmesh.new()
        tip = bm.verts.new((0, 0, .75))
        rim = [bm.verts.new((math.cos(a0 + (a1 - a0) * k / 4) * 2.1, math.sin(a0 + (a1 - a0) * k / 4) * 2.1, -.05 + .12 * math.sin(k / 4 * math.pi))) for k in range(5)]
        for a, b in zip(rim, rim[1:]):
            bm.faces.new((tip, a, b))
        o = bm_obj('canopy', bm, C[cols[i % 2]])
        o.location = (x, y + math.sin(tilt) * 2.6, 2.55); o.rotation_euler = (tilt, 0, 0)
        o.modifiers.new('sol', 'SOLIDIFY').thickness = .06; ink(o, .025)

umbrella(3, 1, ('red', 'white')); umbrella(9, -1.5, ('blue', 'yellow'), -.1); umbrella(-13, 1.5, ('pink', 'white'), .1); umbrella(20, 0, ('teal', 'white'))
for (x, y, c, r) in [(3.8, 2.6, 'yellow', .3), (9.5, .2, 'pink', -.2), (-12, 3, 'teal', .15), (20.5, 1.8, 'purple', 0)]:
    t = box('towel', (x, y, .32), (1.3, 2.4, .06), C[c], .03, rot=(0, 0, r)); ink(t, .02)
    s2 = box('towelS', (x, y, .36), (1.32, .35, .02), C['white'], .01, rot=(0, 0, r))
bb = [sphere('ball', (6, 4, .75), .55, C['white'])]
for i, c in enumerate(('red', 'blue', 'yellow')):
    seg_ = sphere('ballS', (6, 4, .75), .56, C[c], sc=(.35, 1, 1)); seg_.rotation_euler = (0, 0, i * math.pi / 3); bb.append(seg_)
for o in bb:
    ink(o, .03)
sb = sphere('surf', (-2.5, 5.5, .55), 1, C['orange'], sc=(.42, 1.35, .07)); sb.rotation_euler = (math.radians(70), 0, math.radians(-20)); ink(sb, .025)
sbs = sphere('surfS', (-2.5, 5.5, .55), 1.01, C['white'], sc=(.1, 1.36, .072)); sbs.rotation_euler = sb.rotation_euler
castle = [cyl('ct', (12.5, 4.5, .55), .6, 1.0, C['sandD'], r2=.5, seg=16)]
for k in range(4):
    a = k / 4 * 2 * math.pi + .4
    castle.append(cyl('ctt', (12.5 + math.cos(a) * 1.1, 4.5 + math.sin(a) * 1.1, .45), .3, .8, C['sandD'], r2=.26, seg=12))
castle.append(cyl('flagp', (12.5, 4.5, 1.4), .02, .8, C['white'], seg=6))
castle.append(box('flag', (12.7, 4.5, 1.65), (.35, .02, .22), C['red'], .02))
for o in castle:
    ink(o, .025)
for (x, y, s) in [(-20, 6, 1.2), (24, 5, .9), (-30, 9, 1.6)]:
    r = blob('rock', [(0, 0, 0, s), (s * .6, .3, -.1, s * .7), (-s * .5, -.2, -.1, s * .6)], C['rock'], .15); r.location = (x, y, -.2); ink(r, .04)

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
