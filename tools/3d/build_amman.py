import bpy, bmesh, math, os, sys
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
col = bpy.context.scene.collection

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
MATS = {}
def mat(name, hexcol, rough=0.7, metal=0.0, emit=None, es=1.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*lin(hexcol), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*lin(emit), 1); b.inputs['Emission Strength'].default_value = es
    MATS[name] = m; return m
def obj(bm, m, name='o'):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def box(size, loc, m, bevel=0.0, segs=2, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = obj(bm, m); o.location = loc; o.rotation_euler = rot
    if bevel: md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = segs; md.limit_method = 'NONE'
    return o
def cyl(r, d, loc, m, seg=16, rot=(0, 0, 0), r2=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d)
    o = obj(bm, m); o.location = loc; o.rotation_euler = rot
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def sphere(r, loc, m, seg=(12, 8)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=r)
    o = obj(bm, m); o.location = loc; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def text(s, size, loc, m, extrude=0.08, rot=(math.pi / 2, 0, 0), align='CENTER'):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'CENTER'
    o = bpy.data.objects.new('t', cu); col.objects.link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m); return o
def merge(objs, name):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mlist = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); remap = []
        for s in me.materials:
            if s not in mlist: mlist.append(s)
            remap.append(mlist.index(s))
        for p in me.polygons: p.material_index = remap[p.material_index] if remap else 0
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    for o in objs: bpy.data.objects.remove(o)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free()
    for m in mlist: out.materials.append(m)
    ob = bpy.data.objects.new(name, out); col.objects.link(ob); return ob


lime = mat('AM_Lime', '#e6d6b8', 0.8); lime2 = mat('AM_LimeDark', '#c9b48f', 0.85); marble = mat('AM_Marble', '#efe6d4', 0.55)
dark = mat('AM_Shade', '#3a3128', 0.9); dome = mat('AM_Dome', '#b9a487', 0.75); steel = mat('AM_Steel', '#c8ccd0', 0.35, 0.8)
tankw = mat('AM_TankW', '#f1f1ee', 0.5); tankb = mat('AM_TankB', '#2a2a2a', 0.5); dish = mat('AM_Dish', '#e9e9e6', 0.4, 0.2)
def column(o, x, y, z0, hgt, r=0.75, flutes=True, cap=True, m=lime):
    o.append(cyl(r * 1.25, 0.5, (x, y, z0 + 0.25), m, 20)); o.append(box((r * 2.7, r * 2.7, 0.35), (x, y, z0 + 0.12), m))
    seg = 5; dh = (hgt - 2.2) / seg
    for k in range(seg): o.append(cyl(r * (1 - 0.012 * k), dh - 0.03, (x, y, z0 + 0.5 + dh * (k + 0.5)), m, 20))
    if flutes:
        for a in range(16):
            t = a / 16 * 2 * math.pi; o.append(box((0.08, 0.08, hgt - 2.4), (x + math.cos(t) * r * 0.98, y + math.sin(t) * r * 0.98, z0 + 0.5 + (hgt - 2.4) / 2), lime2))
    if cap:
        o.append(cyl(r * 1.05, 0.6, (x, y, z0 + hgt - 1.4), m, 20, r2=r * 1.5)); o.append(cyl(r * 1.55, 0.6, (x, y, z0 + hgt - 0.8), m, 16, r2=r * 1.25))
        for a in range(8):
            t = a / 8 * 2 * math.pi; o.append(sphere(0.32, (x + math.cos(t) * r * 1.3, y + math.sin(t) * r * 1.3, z0 + hgt - 1.0), m, (6, 5)))
        o.append(box((r * 3.2, r * 3.2, 0.4), (x, y, z0 + hgt - 0.2), m))
# ---------- Temple of Hercules: podium, three standing columns, a fallen drum or two, and the giant hand ----------
o = []
o.append(box((30, 44, 3.0), (0, 0, 1.5), lime2, 0.1)); o.append(box((31, 45, 0.5), (0, 0, 0.25), lime))
for k in range(6): o.append(box((12, 1.0, 0.35), (0, -22.5 - 0.5 - k * 0.5, 0.18 + k * 0.5 * 0 + (5 - k) * 0.5 * 0), lime))
for k in range(6): o.append(box((12, 0.6, 3.0 - k * 0.5), (0, -22.3 - 0.6 * (k + 1), (3.0 - k * 0.5) / 2), lime))
for x in (-9, -3, 3):
    column(o, x, -19, 3.0, 13.0)
o.append(box((13.5, 2.4, 1.4), (-3, -19, 3.0 + 13.0 + 0.7), lime)); o.append(box((13.8, 2.6, 0.4), (-3, -19, 3.0 + 13.0 + 1.6), lime2))
for x in (9,):
    o.append(cyl(0.9, 0.6, (x, -19, 3.3), lime, 20)); o.append(cyl(0.88, 1.8, (x, -19, 4.5), lime, 20))
for (x, y, a) in ((10, -9, 0.4), (-11, 6, 1.3), (6, 12, 2.2)):
    d = cyl(0.85, 2.0, (x, y, 3.9), lime, 20, rot=(math.pi / 2, 0, a)); o.append(d)
o.append(box((2.4, 1.6, 1.2), (12, -3, 3.6), lime2)); o.append(box((3.2, 1.2, 0.9), (-6, 15, 3.45), lime2))
# the Hand of Hercules: three giant fingers and a piece of the wrist, on the podium
hx, hy = 7, 2
o.append(box((2.4, 2.2, 1.4), (hx, hy, 3.7), marble, 0.35))
for k, (ln, ox) in enumerate(((3.2, -0.75), (3.6, 0.0), (3.0, 0.75))):
    o.append(cyl(0.38, ln, (hx + ox, hy + 1.1 + ln / 2, 3.65), marble, 14, rot=(math.pi / 2, 0, 0)))
    o.append(cyl(0.4, 0.2, (hx + ox, hy + 1.1 + ln * 0.5, 3.65), marble, 14, rot=(math.pi / 2, 0, 0)))
o.append(sphere(0.7, (hx - 1.0, hy + 0.2, 4.1), marble, (10, 8)))
o.append(box((4.0, 2.3, 1.6), (hx + 1.0, hy - 3.2, 3.8), marble, 0.4))
merge(o, 'am_temple')
# ---------- Umayyad Palace gateway: cross-shaped, hollow, pointed arches cut through, blind niches, stone courses, ribbed dome ----------
def prism(pts, depth, loc, rotz, m):
    bm = bmesh.new(); f = [bm.verts.new((x, -depth / 2, z)) for x, z in pts]; b2 = [bm.verts.new((x, depth / 2, z)) for x, z in pts]
    bm.faces.new(f[::-1]); bm.faces.new(b2)
    n = len(pts)
    for i in range(n): bm.faces.new([f[i], f[(i + 1) % n], b2[(i + 1) % n], b2[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj(bm, m); o.location = loc; o.rotation_euler = (0, 0, rotz); return o
def arch_pts(w, h, n=10):
    r = w * 0.85; cx = r - w / 2; spring = h - math.sqrt(max(r * r - cx * cx, 0)) if False else h - w * 0.62
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, spring)]
    apex = spring + math.sqrt(r * r - (r - w / 2 - w / 2 + w / 2) ** 2) if False else None
    # right arc: centre at (-cx, spring), radius r, from angle 0 up to apex x=0
    import math as M
    a1 = M.acos(cx / r)
    for k in range(1, n + 1):
        t = a1 * k / n; pts.append((-cx + r * M.cos(t), spring + r * M.sin(t)))
    for k in range(n - 1, -1, -1):
        t = a1 * k / n; pts.append((cx - r * M.cos(t), spring + r * M.sin(t)))
    return pts
def boolean(target, cutter, op='DIFFERENCE'):
    md = target.modifiers.new('b', 'BOOLEAN'); md.operation = op; md.object = cutter; md.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier=md.name); bpy.data.objects.remove(cutter)
C, AW, AD, HC, HA, T = 12.0, 8.0, 6.5, 12.5, 9.0, 1.3
body = box((C, C, HC), (0, 0, HC / 2), lime)
for a in range(4):
    c, s2 = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2); d = C / 2 + AD / 2
    arm = box((AW, AD + 0.2, HA), (-s2 * d, c * d * 0 + (-d if a == 0 else d if a == 2 else 0), HA / 2), lime)
    arm.location = Vector((d * s2, -d * c, HA / 2)); arm.rotation_euler = (0, 0, a * math.pi / 2)
    boolean(body, arm, 'UNION')
# hollow interior
inner = box((C - 2 * T, C - 2 * T, HC - 1.2), (0, 0, (HC - 1.2) / 2 - 0.01), lime); boolean(body, inner)
for a in range(4):
    c, s2 = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2); d = C / 2 + AD / 2 - T / 2
    ia = box((AW - 2 * T, AD - T + 0.4, HA - 1.0), (0, 0, 0), lime); ia.location = Vector((d * s2 - s2 * 0.3, -d * c + c * 0.3, (HA - 1.0) / 2 - 0.01)); ia.rotation_euler = (0, 0, a * math.pi / 2); boolean(body, ia)
# great pointed arches through each arm, smaller arches into the core, blind niches on every face
for a in range(4):
    c, s2 = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
    far = C / 2 + AD
    cut = prism(arch_pts(3.8, 6.6), 3.2, (far * s2, -far * c, 0.01), a * math.pi / 2, lime); boolean(body, cut)
    cut = prism(arch_pts(3.0, 5.4), 3.4, ((C / 2) * s2, -(C / 2) * c, 0.01), a * math.pi / 2, lime); boolean(body, cut)
    for k in (-1, 1):  # niches beside the great arch
        x = k * 2.85; px, py = x * c - (-far) * s2, x * s2 + (-far) * c
        for z0, wv, hv in ((0.9, 1.0, 2.6), (4.4, 0.9, 2.2)):
            nc = prism(arch_pts(wv, hv), 0.7, (px, py, z0), a * math.pi / 2, lime); boolean(body, nc)
    for k in (-2, -1, 0, 1, 2):  # a row of niches high on the core above the arms
        x = k * 2.2; px, py = x * c - (-C / 2) * s2, x * s2 + (-C / 2) * c
        nc = prism(arch_pts(1.0, 2.0), 0.7, (px, py, HA + 0.9), a * math.pi / 2, lime); boolean(body, nc)
    for k in (-1, 1):  # side walls of each arm
        for j in (-1, 1):
            yy = -(C / 2 + AD / 2) + j * 1.6; xx = k * AW / 2
            px, py = xx * c - yy * s2, xx * s2 + yy * c
            nc = prism(arch_pts(0.9, 2.4), 0.7, (px, py, 1.6), a * math.pi / 2 + math.pi / 2, lime); boolean(body, nc)
o = [body]
# stone courses: fine horizontal bands
for z in [0.55 + k * 0.72 for k in range(int(HC / 0.72))]:
    o.append(box((C + 0.06, C + 0.06, 0.05), (0, 0, z), lime2)) if z > HA else None
    if z < HA:
        for a in range(4):
            c, s2 = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2); d = C / 2 + AD / 2
            for side in (-1, 1):
                bnd = box((0.05, AD, 0.05), (0, 0, 0), lime2); xx = side * (AW / 2 + 0.02); yy = -d
                bnd.location = Vector((xx * c - yy * s2, xx * s2 + yy * c, z)); bnd.rotation_euler = (0, 0, a * math.pi / 2); o.append(bnd)
# parapets, drum and ribbed dome over the core
o.append(box((C + 0.5, C + 0.5, 0.5), (0, 0, HC + 0.25), lime2))
for a in range(4):
    c, s2 = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2); d = C / 2 + AD / 2
    cp = box((AW + 0.4, AD + 0.4, 0.45), (0, 0, 0), lime2); cp.location = Vector((d * s2, -d * c, HA + 0.22)); cp.rotation_euler = (0, 0, a * math.pi / 2); o.append(cp)
o.append(cyl(5.6, 2.6, (0, 0, HC + 1.8), lime, 16))
for k in range(8):
    t = k / 8 * 2 * math.pi; w2 = prism(arch_pts(0.8, 1.6), 0.5, (math.cos(t) * 5.55, math.sin(t) * 5.55, HC + 0.9), t + math.pi / 2, dark); o.append(w2)
dm = sphere(5.7, (0, 0, HC + 3.1), dome, (32, 16)); dm.scale = (1, 1, 0.9); o.append(dm)
for ph in (0.0, 0.42, 0.85):
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, radius=5.72 * math.cos(ph) + 0.05, segments=48)
    tor = obj(bm, lime2); tor.location = (0, 0, HC + 3.1 + 5.7 * 0.9 * math.sin(ph) + 0.02)
    sk = tor.modifiers.new('s', 'SKIN') if False else None
    o.append(cyl(5.72 * math.cos(ph) + 0.07, 0.22, (0, 0, HC + 3.1 + 5.7 * 0.9 * math.sin(ph)), lime2, 48)); bpy.data.objects.remove(tor)
o.append(cyl(0.35, 1.0, (0, 0, HC + 3.1 + 5.2), lime2, 10))
o.append(box((C - 2 * T, C - 2 * T, 0.1), (0, 0, 0.05), lime2))
merge(o, 'am_umayyad')
# ---------- Byzantine church: a line of short columns on a paved floor ----------
o = [box((18, 30, 0.4), (0, 0, 0.2), lime2)]
for y in (-11, -5.5, 0, 5.5, 11):
    for x in (-5, 5): column(o, x, y, 0.4, 4.2 + (abs(hash((x, y))) % 3) * 0.6, r=0.38, flutes=False, cap=(y % 2 == 0))
o.append(box((7, 0.8, 1.6), (0, -15, 1.0), lime))
merge(o, 'am_church')
# ---------- rooftop life: water tank pair and a satellite dish ----------
o = [cyl(0.6, 1.3, (0, 0, 0.85), tankw, 14), cyl(0.62, 0.08, (0, 0, 1.52), tankw, 14), cyl(0.6, 1.3, (1.5, 0.2, 0.85), tankb, 14)]
for x in (-0.4, 0.4, 1.1, 1.9): o.append(box((0.08, 0.08, 0.2), (x, 0.1, 0.1), steel))
o.append(box((2.6, 1.0, 0.1), (0.75, 0.1, 0.2), steel))
merge(o, 'am_tank')
o = [cyl(0.03, 0.9, (0, 0, 0.45), steel, 6)]; d = sphere(0.45, (0, 0, 0.9), dish, (14, 6)); d.scale = (1, 0.35, 1); d.rotation_euler = (math.radians(20), 0, 0); o.append(d)
merge(o, 'am_dish')
# ---------- the citadel flagpole ----------
merge([cyl(0.35, 50, (0, 0, 25), steel, 12, r2=0.18), cyl(1.2, 0.8, (0, 0, 0.4), lime2, 16), sphere(0.4, (0, 0, 50.3), mat('AM_Gold', '#d4b25e', 0.3, 0.9), (10, 8))], 'am_flagpole')

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'amman_set.glb'), export_format='GLB', export_apply=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1100; sc.render.resolution_y = 650
w = bpy.data.worlds.new('w'); sc.world = w; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.8, 0.66, 0.55, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); col.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (math.radians(62), 0, math.radians(-50))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam
bpy.data.objects['am_umayyad'].location.x = 50; bpy.data.objects['am_umayyad'].rotation_euler.z = 0.5; bpy.data.objects['am_church'].location.x = -38
cam.location = (62, -40, 12); d = Vector((50, 0, 9)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 30
sc.render.filepath = os.path.join(OUT, 'prev_amman.png'); bpy.ops.render.render(write_still=True)
cam.location = (12, -6, 7); d = Vector((7, 3, 3.8)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 35
sc.render.filepath = os.path.join(OUT, 'prev_hand.png'); bpy.ops.render.render(write_still=True)
print('DONE', os.path.getsize(os.path.join(OUT, 'amman_set.glb')))
