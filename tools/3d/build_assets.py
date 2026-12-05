import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection
random.seed(11)

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

MATS = {}
def mat(name, hexcol, rough=0.7, metal=0.0, emit=None, es=1.0, alpha=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        b = nt.nodes.new('ShaderNodeBsdfPrincipled')
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None) or nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs['Base Color'].default_value = (*lin(hexcol), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(emit), 1)
        b.inputs['Emission Strength'].default_value = es
    if alpha is not None:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    MATS[name] = m
    return m

def obj_from_bm(bm, name, m, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o

def box(size, loc, m, bevel=0.0, rot=(0, 0, 0), segs=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = obj_from_bm(bm, 'box', m)
    o.location = loc; o.rotation_euler = rot
    if bevel > 0:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = segs; md.limit_method = 'NONE'
    return o

def sphere(r, loc, m, scale=(1, 1, 1), sub=2, rot=(0, 0, 0), smooth=True, seg=(24, 16)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=r)
    for v in bm.verts: v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    o = obj_from_bm(bm, 'sph', m, smooth); o.location = loc; o.rotation_euler = rot; return o

def ico(r, loc, m, sub=1, scale=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        n = 1 + random.uniform(-0.12, 0.12)
        v.co = Vector((v.co.x * scale[0] * n, v.co.y * scale[1] * n, v.co.z * scale[2] * n))
    o = obj_from_bm(bm, 'ico', m); o.location = loc; return o

def cyl(r1, r2, depth, loc, m, seg=16, rot=(0, 0, 0), smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    o = obj_from_bm(bm, 'cyl', m, smooth); o.location = loc; o.rotation_euler = rot; return o

def torus(R, r, loc, m, rot=(0, 0, 0), scale=(1, 1, 1)):
    bm = bmesh.new(); segs, rs = 32, 10
    verts = []
    for i in range(segs):
        a = 2 * math.pi * i / segs; ring = []
        for j in range(rs):
            b = 2 * math.pi * j / rs
            x = (R + r * math.cos(b)) * math.cos(a); y = (R + r * math.cos(b)) * math.sin(a); z = r * math.sin(b)
            ring.append(bm.verts.new((x * scale[0], y * scale[1], z * scale[2])))
        verts.append(ring)
    for i in range(segs):
        for j in range(rs):
            bm.faces.new((verts[i][j], verts[(i + 1) % segs][j], verts[(i + 1) % segs][(j + 1) % rs], verts[i][(j + 1) % rs]))
    o = obj_from_bm(bm, 'tor', m, True); o.location = loc; o.rotation_euler = rot; return o

def subsurf(o, lv=2):
    md = o.modifiers.new('s', 'SUBSURF'); md.levels = lv; md.render_levels = lv; return o

def merge(objs, name, pivot=(0, 0, 0)):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new(); mlist = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        remap = []
        for s in me.materials:
            if s not in mlist: mlist.append(s)
            remap.append(mlist.index(s))
        for p in me.polygons: p.material_index = remap[p.material_index] if remap else 0
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    for o in objs: bpy.data.objects.remove(o)
    bmesh.ops.translate(bm, verts=bm.verts, vec=-Vector(pivot))
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free()
    for m in mlist: out.materials.append(m)
    ob = bpy.data.objects.new(name, out); col.objects.link(ob); ob.location = pivot
    return ob

# ---------- Materials ----------
skin = mat('Skin', '#f3c9a8', 0.6)
hairm = mat('Hair', '#2b1814', 0.45)
hood = mat('Hoodie', '#ff8fb8', 0.85)
hood2 = mat('HoodieTrim', '#ffd1e3', 0.85)
jeans = mat('Jeans', '#7fa6e0', 0.9)
shoe = mat('Shoe', '#fbfbfb', 0.5)
sole = mat('Sole', '#ff5c93', 0.5)
eye = mat('Eye', '#2a1410', 0.15)
eyew = mat('EyeShine', '#ffffff', 0.2, emit='#ffffff', es=2.0)
blush = mat('Blush', '#ff9db6', 0.8)
mouth = mat('Mouth', '#b8475d', 0.6)
bow = mat('Bow', '#ff4f93', 0.5)

# ---------- HER (faces -Y, Z up) ----------
parts = []
# legs (pivot at hip)
for side, nm in ((-1, 'her_legL'), (1, 'her_legR')):
    x = 0.13 * side
    a = subsurf(cyl(0.12, 0.105, 0.48, (x, 0, 0.42), jeans, 12))
    c = subsurf(cyl(0.125, 0.125, 0.06, (x, 0, 0.2), jeans, 12), 1)
    s = box((0.2, 0.32, 0.14), (x, -0.05, 0.09), shoe, 0.06, segs=3)
    so = box((0.21, 0.33, 0.05), (x, -0.05, 0.025), sole, 0.02, segs=2)
    parts.append(merge([a, c, s, so], nm, (x, 0, 0.64)))
# body
body = [
    subsurf(sphere(0.36, (0, 0, 0.98), hood, (1.0, 0.8, 1.05))),
    subsurf(cyl(0.25, 0.26, 0.2, (0, 0, 0.66), jeans, 16)),
    subsurf(torus(0.2, 0.08, (0, 0.06, 1.3), hood2, (0.35, 0, 0), (1.15, 1.0, 1.0))),
    box((0.3, 0.06, 0.15), (0, -0.28, 0.86), hood2, 0.03, segs=2),
    cyl(0.012, 0.012, 0.22, (-0.07, -0.3, 1.13), shoe, 6),
    cyl(0.012, 0.012, 0.22, (0.07, -0.3, 1.13), shoe, 6),
    subsurf(cyl(0.11, 0.1, 0.16, (0, 0, 1.3), skin, 12)),
]
parts.append(merge(body, 'her_body', (0, 0, 0)))
# arms (pivot at shoulder)
for side, nm in ((-1, 'her_armL'), (1, 'her_armR')):
    x = 0.36 * side
    sl = subsurf(cyl(0.115, 0.1, 0.42, (x + 0.04 * side, 0, 0.98), hood, 12, rot=(0, -0.12 * side, 0)))
    cf = subsurf(cyl(0.105, 0.105, 0.06, (x + 0.065 * side, 0, 0.75), hood2, 12), 1)
    hd = sphere(0.085, (x + 0.07 * side, 0, 0.67), skin, (1, 0.9, 1.1))
    parts.append(merge([sl, cf, hd], nm, (x, 0, 1.17)))
# head (pivot at neck)
hz = 1.72
head = [subsurf(sphere(0.43, (0, 0, hz), skin, (1.0, 0.95, 0.94)), 1)]
# hair shell with face cut out
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=0.465)
cut = [v for v in bm.verts if v.co.y < -0.08 and v.co.z < 0.12]
bmesh.ops.delete(bm, geom=cut, context='VERTS')
for v in bm.verts: v.co = Vector((v.co.x * 1.02, v.co.y * 1.0, v.co.z * 0.98))
hs = obj_from_bm(bm, 'hairshell', hairm, True); hs.location = (0, 0.015, hz + 0.04)
sd = hs.modifiers.new('t', 'SOLIDIFY'); sd.thickness = 0.03
head.append(subsurf(hs, 1))
for i, x in enumerate((-0.27, -0.13, 0.0, 0.13, 0.27)):
    head.append(subsurf(sphere(0.12, (x, -0.33 + abs(x) * 0.25, hz + 0.2 - abs(x) * 0.2), hairm, (1.1, 0.55, 0.9), rot=(0.4, 0, -x * 1.2)), 1))
head.append(subsurf(sphere(0.3, (0, 0.2, hz - 0.3), hairm, (1.25, 0.6, 1.5)), 1))
for side in (-1, 1):
    head.append(subsurf(sphere(0.1, (0.36 * side, -0.12, hz - 0.28), hairm, (0.7, 0.8, 2.2), rot=(0.15, 0, 0)), 1))
# bow
for side in (-1, 1):
    head.append(subsurf(sphere(0.1, (0.3 + 0.09 * side, 0.1, hz + 0.33), bow, (1.0, 0.45, 0.7), rot=(0, 0.5 * side, 0.3)), 1))
head.append(sphere(0.05, (0.3, 0.08, hz + 0.33), bow))
# face
for side in (-1, 1):
    x = 0.15 * side
    head.append(sphere(0.07, (x, -0.385, hz - 0.03), eye, (0.95, 0.4, 1.35), rot=(-0.25, 0, 0)))
    head.append(sphere(0.022, (x + 0.025, -0.415, hz + 0.02), eyew, seg=(10, 8)))
    head.append(sphere(0.012, (x - 0.02, -0.418, hz - 0.05), eyew, seg=(8, 6)))
    head.append(sphere(0.055, (0.25 * side, -0.31, hz - 0.13), blush, (1.2, 0.3, 0.65)))
    head.append(box((0.08, 0.02, 0.018), (x, -0.375, hz + 0.1), hairm, 0.008, rot=(0, 0.15 * side, 0)))
head.append(subsurf(box((0.07, 0.03, 0.03), (0, -0.37, hz - 0.17), mouth, 0), 2))
parts.append(merge(head, 'her_head', (0, 0, 1.3)))
herroot = bpy.data.objects.new('her', None); col.objects.link(herroot)
for p in parts:
    loc = p.location.copy(); p.parent = herroot; p.location = loc

# ---------- CITY MATERIALS ----------
plaster = [mat('PlasterSand', '#f1dcc0', 0.85), mat('PlasterPeach', '#f6c7a8', 0.85), mat('PlasterWhite', '#f7f3ec', 0.8),
           mat('PlasterMint', '#bfe3d6', 0.85), mat('PlasterLilac', '#d9cdf1', 0.85), mat('PlasterTerra', '#e7a58c', 0.85)]
trim = mat('Trim', '#ffffff', 0.6)
darktrim = mat('DarkTrim', '#33364d', 0.5, 0.3)
glass = mat('Glass', '#4f7fb8', 0.08, 0.7)
glassT = mat('GlassTower', '#6fa2d6', 0.05, 0.85)
lit = mat('WindowLit', '#ffd38a', 0.4, emit='#ffc46b', es=2.2)
shopg = mat('ShopGlass', '#ffe2b0', 0.2, emit='#ffcf8a', es=1.4)
awn = [mat('AwningPink', '#ff5c93', 0.7), mat('AwningTeal', '#1fb5a5', 0.7), mat('AwningYellow', '#ffc23f', 0.7)]
metal = mat('Metal', '#c9ced8', 0.35, 0.8)
rail = mat('Rail', '#e9f3ff', 0.1, 0.2)

def building(name, w, d, floors, kind, pm, aw):
    fh = 3.2; gh = 4.0; H = gh + floors * fh
    objs = [box((w, d, H), (0, 0, H / 2), glassT if kind == 'tower' else pm, 0.08 if kind != 'tower' else 0.02)]
    # ground shop band
    objs.append(box((w + 0.1, d + 0.1, 0.35), (0, 0, gh), trim, 0.05))
    for fy, ry in ((-d / 2, 0), (d / 2, math.pi)):
        sgn = -1 if fy < 0 else 1
        objs.append(box((w * 0.8, 0.12, 2.8), (0, fy, 1.6), shopg))
        for k in range(5):
            objs.append(box((0.18, 0.2, 2.9), (-w * 0.4 + k * w * 0.2, fy + 0.02 * sgn, 1.6), darktrim, 0.02))
        a = box((w * 0.82, 1.6, 0.12), (0, fy + 0.8 * sgn, 3.4), aw, 0.04, rot=(0.25 * -sgn, 0, 0))
        objs.append(a)
    if kind == 'tower':
        # vertical fins + floor bands + random lit panels
        for i in range(floors + 1):
            objs.append(box((w + 0.25, d + 0.25, 0.18), (0, 0, gh + i * fh), trim, 0.03))
        nf = int(w / 2.2)
        for side in range(4):
            L = w if side < 2 else d
            n = int(L / 2.4)
            for k in range(n + 1):
                t = -L / 2 + k * L / n
                if side == 0: p = (t, -d / 2 - 0.12, (gh + H) / 2)
                elif side == 1: p = (t, d / 2 + 0.12, (gh + H) / 2)
                elif side == 2: p = (-w / 2 - 0.12, t, (gh + H) / 2)
                else: p = (w / 2 + 0.12, t, (gh + H) / 2)
                objs.append(box((0.2, 0.2, H - gh) if side < 2 else (0.2, 0.2, H - gh), p, trim))
                if k < n:
                    for f in range(floors):
                        if random.random() < 0.28:
                            z = gh + f * fh + fh / 2
                            c = t + L / n / 2
                            if side == 0: q = (c, -d / 2 - 0.02, z); s = (L / n - 0.3, 0.06, fh - 0.5)
                            elif side == 1: q = (c, d / 2 + 0.02, z); s = (L / n - 0.3, 0.06, fh - 0.5)
                            elif side == 2: q = (-w / 2 - 0.02, c, z); s = (0.06, L / n - 0.3, fh - 0.5)
                            else: q = (w / 2 + 0.02, c, z); s = (0.06, L / n - 0.3, fh - 0.5)
                            objs.append(box(s, q, lit))
        objs.append(box((w * 0.6, d * 0.6, 2.5), (0, 0, H + 1.25), trim, 0.1))
        objs.append(cyl(0.12, 0.05, 9, (0, 0, H + 7), metal, 8))
        objs.append(sphere(0.35, (0, 0, H + 11.6), mat('Beacon', '#ff3355', 0.3, emit='#ff3355', es=6), seg=(10, 8)))
    else:
        # punched windows with frames, balconies on residential
        for f in range(floors):
            z = gh + f * fh + fh * 0.52
            if kind == 'banded':
                objs.append(box((w + 0.22, d + 0.22, 0.22), (0, 0, gh + (f + 1) * fh - 0.1), trim, 0.04))
            for side in range(4):
                L = w if side < 2 else d
                n = max(2, int(L / 3.2))
                for k in range(n):
                    t = -L / 2 + (k + 0.5) * L / n
                    out = 0.06
                    if side == 0: p, s, fr = (t, -d / 2, z), (1.5, 0.12, 1.9), (1.8, 0.1, 2.2)
                    elif side == 1: p, s, fr = (t, d / 2, z), (1.5, 0.12, 1.9), (1.8, 0.1, 2.2)
                    elif side == 2: p, s, fr = (-w / 2, t, z), (0.12, 1.5, 1.9), (0.1, 1.8, 2.2)
                    else: p, s, fr = (w / 2, t, z), (0.12, 1.5, 1.9), (0.1, 1.8, 2.2)
                    objs.append(box(fr, p, trim, 0.03))
                    pp = list(p)
                    if side == 0: pp[1] -= out
                    elif side == 1: pp[1] += out
                    elif side == 2: pp[0] -= out
                    else: pp[0] += out
                    objs.append(box(s, pp, lit if random.random() < 0.33 else glass))
                    if kind == 'balcony' and side < 2 and k % 2 == 0:
                        sg = -1 if side == 0 else 1
                        objs.append(box((2.4, 1.2, 0.18), (t, sg * (d / 2 + 0.6), z - 1.1), trim, 0.04))
                        objs.append(box((2.4, 0.06, 0.9), (t, sg * (d / 2 + 1.17), z - 0.55), rail))
                        objs.append(box((2.45, 0.1, 0.08), (t, sg * (d / 2 + 1.17), z - 0.08), metal))
        # parapet + roof stuff
        for (sx, sy, px, py) in ((w + 0.3, 0.35, 0, -d / 2), (w + 0.3, 0.35, 0, d / 2), (0.35, d, -w / 2, 0), (0.35, d, w / 2, 0)):
            objs.append(box((sx, sy, 0.9), (px, py, H + 0.45), trim, 0.05))
        for k in range(random.randint(2, 4)):
            objs.append(box((1.4, 1.0, 0.9), (random.uniform(-w / 3, w / 3), random.uniform(-d / 3, d / 3), H + 0.45), metal, 0.06))
        objs.append(cyl(0.8, 0.8, 1.6, (w / 4, d / 4, H + 0.8), shoe, 16))
    o = merge(objs, name)
    return o, H

btypes = [('bld_res_a', 14, 12, 6, 'balcony'), ('bld_res_b', 12, 12, 9, 'balcony'), ('bld_band_a', 16, 12, 4, 'banded'),
          ('bld_band_b', 12, 10, 5, 'banded'), ('bld_tower_a', 14, 14, 16, 'tower'), ('bld_tower_b', 12, 16, 24, 'tower'),
          ('bld_band_c', 14, 14, 7, 'banded'), ('bld_res_c', 10, 12, 4, 'balcony')]
meta = {}
for i, (n, w, d, f, k) in enumerate(btypes):
    o, H = building(n, w, d, f, k, plaster[i % len(plaster)], awn[i % 3])
    meta[n] = (w, d, H)

# ---------- PALM ----------
trunkm = mat('Trunk', '#a8784f', 0.9); frond = mat('Frond', '#47b35e', 0.6); frond2 = mat('Frond2', '#2f8f4a', 0.6)
def palm():
    objs = []; h = 7.5; segs = 9
    for k in range(segs):
        t = k / segs; x = math.sin(t * 1.3) * 0.9
        objs.append(cyl(0.34 - t * 0.12, 0.3 - t * 0.12, h / segs * 1.05, (x, 0, h * t + h / segs / 2), trunkm, 10, smooth=False))
        objs.append(torus(0.3 - t * 0.12, 0.06, (x, 0, h * t + 0.05), trunkm))
    top = Vector((math.sin(1.3) * 0.9, 0, h))
    for i in range(9):
        a = i / 9 * 2 * math.pi + random.uniform(-0.2, 0.2); L = 3.6 + random.uniform(-0.4, 0.4)
        bm = bmesh.new(); n = 10; left = []; right = []; spine = []
        for j in range(n + 1):
            s = j / n; r = s * L; z = 0.9 * s - 2.1 * s * s
            wdt = 0.55 * math.sin(math.pi * min(1, s * 1.1)) + 0.05
            c = Vector((math.cos(a) * r, math.sin(a) * r, z)); px = Vector((-math.sin(a), math.cos(a), 0))
            spine.append(bm.verts.new(c + Vector((0, 0, 0.08))))
            left.append(bm.verts.new(c + px * wdt)); right.append(bm.verts.new(c - px * wdt))
        for j in range(n):
            bm.faces.new((spine[j], spine[j + 1], left[j + 1], left[j]))
            bm.faces.new((spine[j], right[j], right[j + 1], spine[j + 1]))
        o = obj_from_bm(bm, 'frond', frond if i % 2 else frond2); o.location = top
        sd = o.modifiers.new('t', 'SOLIDIFY'); sd.thickness = 0.03
        objs.append(o)
    for i in range(4):
        objs.append(sphere(0.18, top + Vector((math.cos(i * 1.6) * 0.25, math.sin(i * 1.6) * 0.25, -0.25)), mat('Coconut', '#6b4a2b', 0.7), seg=(10, 8)))
    return merge(objs, 'palm')
palm()

# ---------- LAMP ----------
lampm = mat('LampPost', '#3a3f5c', 0.4, 0.6); bulb = mat('LampBulb', '#fff1cf', 0.3, emit='#ffdca0', es=8)
lamp = [cyl(0.12, 0.09, 6, (0, 0, 3), lampm, 12), cyl(0.2, 0.2, 0.4, (0, 0, 0.2), lampm, 12),
        box((1.4, 0.12, 0.12), (0.65, 0, 5.95), lampm, 0.03), box((0.6, 0.35, 0.18), (1.3, 0, 5.85), lampm, 0.06),
        box((0.45, 0.25, 0.05), (1.3, 0, 5.74), bulb)]
merge(lamp, 'lamp')

# ---------- CAR ----------
paint = mat('CarPaint', '#ff4f93', 0.25, 0.4); cglass = mat('CarGlass', '#1d2342', 0.05, 0.6)
tire = mat('Tire', '#1a1a22', 0.85); rim = mat('Rim', '#e6e9f0', 0.3, 0.9)
head_l = mat('Headlight', '#fffbe8', 0.2, emit='#fff4d0', es=6); tail_l = mat('Taillight', '#ff2244', 0.3, emit='#ff2244', es=5)
car = [box((2.0, 4.3, 0.8), (0, 0, 0.75), paint, 0.3, segs=4), box((1.7, 2.2, 0.7), (0, 0.25, 1.4), cglass, 0.25, segs=4),
       box((1.76, 2.0, 0.1), (0, 0.25, 1.74), paint, 0.05, segs=2)]
for x, y in ((-0.95, -1.35), (0.95, -1.35), (-0.95, 1.4), (0.95, 1.4)):
    car.append(cyl(0.42, 0.42, 0.32, (x, y, 0.42), tire, 20, rot=(0, math.pi / 2, 0)))
    car.append(cyl(0.24, 0.24, 0.34, (x, y, 0.42), rim, 12, rot=(0, math.pi / 2, 0)))
for x in (-0.65, 0.65):
    car.append(box((0.45, 0.1, 0.18), (x, -2.12, 0.85), head_l, 0.04))
    car.append(box((0.45, 0.1, 0.14), (x, 2.12, 0.9), tail_l, 0.04))
merge(car, 'car')

# ---------- STREET PROPS ----------
wood = mat('Wood', '#c98b5a', 0.8); bush = mat('Bush', '#4fbf6a', 0.75); bush2 = mat('Bush2', '#3aa457', 0.75)
pot = mat('Planter', '#f4e8d8', 0.8); flower = mat('Flower', '#ff6fa5', 0.6)
p = [box((1.8, 1.8, 0.7), (0, 0, 0.35), pot, 0.08)]
for i in range(5): p.append(ico(random.uniform(0.45, 0.65), (random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), 0.9 + random.uniform(0, 0.3)), bush if i % 2 else bush2))
for i in range(6): p.append(ico(0.09, (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), 1.3 + random.uniform(0, 0.2)), flower, 0))
merge(p, 'planter')
b = [box((2.0, 0.5, 0.1), (0, 0, 0.5), wood, 0.03), box((2.0, 0.1, 0.5), (0, 0.25, 0.8), wood, 0.03)]
for x in (-0.8, 0.8): b.append(box((0.08, 0.5, 0.5), (x, 0, 0.25), lampm, 0.02))
merge(b, 'bench')

# ---------- CAFE ----------
cw = mat('CafeWall', '#fff3e4', 0.8); cr = mat('CafeRoof', '#ff7aa8', 0.6); sign = mat('CafeSign', '#ff4f93', 0.4, emit='#ff6fa5', es=3)
c = [box((12, 9, 5.5), (0, 0, 2.75), cw, 0.1), box((12.6, 9.6, 0.4), (0, 0, 5.7), cr, 0.1),
     box((9, 0.12, 3.0), (0, -4.5, 1.7), shopg), box((5, 0.3, 1.0), (0, -4.65, 4.6), sign, 0.08)]
for k in range(7):
    c.append(box((1.72, 2.4, 0.1), (-5.15 + k * 1.72, -5.6, 3.6), awn[0] if k % 2 else trim, 0.02, rot=(0.3, 0, 0)))
for ti, (x, y) in enumerate(((-3.2, -8.2), (0, -8.6), (3.2, -8.2))):
    c.append(cyl(0.5, 0.5, 0.06, (x, y, 0.9), trim, 16)); c.append(cyl(0.05, 0.05, 0.9, (x, y, 0.45), lampm, 8))
    c.append(cyl(0.05, 0.05, 2.4, (x, y, 1.2), lampm, 8)); c.append(cyl(1.4, 0.05, 0.6, (x, y, 2.5), awn[ti % 3], 16, smooth=False))
    for a in (0, math.pi):
        c.append(box((0.45, 0.45, 0.45), (x + math.cos(a) * 0.9, y, 0.45), wood, 0.08))
merge(c, 'cafe')

# ---------- LANDMARK ----------
lm = mat('Landmark', '#e8eef9', 0.15, 0.7)
L = []
z = 0
for k in range(7):
    hgt = 34 - k * 2; r = 9 - k * 1.15
    L.append(cyl(r, r * 0.92, hgt, (0, 0, z + hgt / 2), lm, 6, smooth=False)); z += hgt
L.append(cyl(0.9, 0.05, 45, (0, 0, z + 22), lm, 8)); merge(L, 'landmark')

# ---------- EXPORT ----------
for o in bpy.data.objects: o.select_set(True)
os.makedirs(OUT, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'world.glb'), export_format='GLB', use_selection=False, export_apply=True, export_yup=True)
import json
json.dump({k: v for k, v in meta.items()}, open(os.path.join(OUT, 'meta.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'world_source.blend'))
print('DONE', os.path.getsize(os.path.join(OUT, 'world.glb')))
