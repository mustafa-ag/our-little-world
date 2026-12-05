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


def pyramid(sx, sy, h, loc, m):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=1, radius2=0, depth=1)
    for v in bm.verts:
        x, y, z = v.co; c, s = math.cos(math.pi / 4), math.sin(math.pi / 4)
        v.co = Vector(((x * c - y * s) * sx / 1.4142, (x * s + y * c) * sy / 1.4142, (z + 0.5) * h))
    o = obj(bm, m); o.location = loc; return o
def prism(w, d, h, loc, m):  # gable roof, ridge along Y
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(-w/2, -d/2, 0), (w/2, -d/2, 0), (0, -d/2, h), (-w/2, d/2, 0), (w/2, d/2, 0), (0, d/2, h)]]
    for f in [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)]: bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj(bm, m); o.location = loc; return o

wall = mat('TH_Wall', '#ffffff', 0.85); trim = mat('TH_Trim', '#f4f1ea', 0.7); roof = mat('TH_Roof', '#b4553a', 0.7)
shut = mat('TH_Shutter', '#3f7f8f', 0.6); door = mat('TH_Door', '#7a4a2a', 0.6); win = mat('TH_Win', '#26313b', 0.15, 0.3, emit='#ffcf8a', es=1.0)
iron = mat('TH_Iron', '#2b2b2b', 0.4, 0.6); stone = mat('TH_Stone', '#d8c7a8', 0.8)
W, D = 8.0, 11.0
def window(o, x, z, y=-D/2, w=1.2, h=1.5, shutters=True):
    o.append(box((w, 0.12, h), (x, y - 0.02, z), win))
    o.append(box((w + 0.3, 0.2, 0.12), (x, y - 0.1, z - h/2 - 0.06), trim))
    o.append(box((w + 0.2, 0.16, 0.1), (x, y - 0.08, z + h/2 + 0.05), trim))
    if shutters:
        for sx in (-1, 1): o.append(box((w/2, 0.06, h), (x + sx * (w * 0.75 + 0.02), y - 0.06, z), shut))
def door_arch(o, x, y=-D/2, w=1.3, h=2.3, m=door):
    o.append(box((w, 0.14, h), (x, y - 0.02, h/2), m)); o.append(cyl(w/2, 0.14, (x, y - 0.02, h), m, 16, rot=(math.pi/2, 0, 0)))
    o.append(box((w + 0.4, 0.22, 0.18), (x, y - 0.08, 0.09), stone))
def balcony(o, x, z, w=2.4):
    o.append(box((w, 1.0, 0.18), (x, -D/2 - 0.5, z), trim))
    o.append(box((w, 0.05, 0.05), (x, -D/2 - 0.98, z + 1.0), iron))
    for k in range(int(w / 0.15) + 1): o.append(box((0.03, 0.03, 0.9), (x - w/2 + k * 0.15, -D/2 - 0.98, z + 0.55), iron))
    for sx in (-1, 1): o.append(box((0.05, 1.0, 0.05), (x + sx * w/2, -D/2 - 0.5, z + 1.0), iron))
# ---- th_a: two storeys, hip roof, balcony ----
o = []
o.append(box((W, D, 7.0), (0, 0, 3.5), wall)); o.append(box((W + 0.1, D + 0.1, 0.5), (0, 0, 0.25), stone))
o.append(box((W + 0.5, D + 0.5, 0.25), (0, 0, 7.1), trim)); o.append(pyramid(W + 0.9, D + 0.9, 2.6, (0, 0, 7.2), roof))
door_arch(o, 1.8); window(o, -1.8, 1.7); window(o, -1.8, 4.9, w=1.0, h=1.9, shutters=False); window(o, 1.8, 4.9)
balcony(o, -1.8, 3.85); o.append(box((0.5, 0.3, 0.12), (1.8, -D/2 - 0.2, 2.95), iron))
for sx in (-1, 1): window(o, sx * (W/2) , 4.9, y=0, w=1.0, h=1.4, shutters=False) if False else None
merge(o, 'th_a')
# ---- th_b: three storeys, flat roof, pergola terrace ----
o = []
o.append(box((W, D, 9.8), (0, 0, 4.9), wall)); o.append(box((W + 0.1, D + 0.1, 0.5), (0, 0, 0.25), stone))
o.append(box((W + 0.4, D + 0.4, 0.3), (0, 0, 9.9), trim))
for sx in (-1, 1): o.append(box((0.25, D + 0.4, 0.9), (sx * (W/2 + 0.08), 0, 10.4), trim))
o.append(box((W + 0.4, 0.25, 0.9), (0, D/2 + 0.08, 10.4), trim)); o.append(box((W + 0.4, 0.25, 0.45), (0, -D/2 - 0.08, 10.2), trim)); o.append(box((W + 0.4, 0.05, 0.05), (0, -D/2 - 0.08, 10.9), iron))
for k in range(28): o.append(box((0.03, 0.03, 0.5), (-W/2 + 0.1 + k * (W - 0.2) / 27, -D/2 - 0.08, 10.65), iron))
door_arch(o, -2.0, m=door); window(o, 1.8, 1.7)
for z in (4.6, 7.6): window(o, -1.8, z); window(o, 1.8, z)
balcony(o, 1.8, 6.55, 2.2)
for x in (-3.5, 3.5):
    for y in (-5, -1): o.append(box((0.18, 0.18, 2.6), (x, y, 11.3), wood if False else door))
for k in range(9): o.append(box((0.08, 4.4, 0.16), (-3.5 + k * 7/8, -3, 12.6), door))
o.append(prism(W * 0.55, D * 0.42, 1.6, (1.2, 2.8, 10.05), roof))
merge(o, 'th_b')
# ---- th_c: gable front, arched loggia ----
o = []
o.append(box((W, D, 6.8), (0, 0, 3.4), wall)); o.append(box((W + 0.1, D + 0.1, 0.5), (0, 0, 0.25), stone))
o.append(box((W + 0.3, D + 0.3, 0.2), (0, 0, 6.85), trim))
r = prism(W + 0.9, D + 0.9, 3.0, (0, 0, 6.9), roof); r.rotation_euler = (0, 0, 0); o.append(r)
o.append(box((W - 1.2, 0.5, 2.9), (0, -D/2 + 0.2, 1.45), mat('TH_Shade', '#5a4a3c', 0.9)))
for k in range(3):
    x = -2.3 + k * 2.3
    o.append(box((0.45, 0.4, 2.0), (x - 1.15, -D/2 - 0.1, 1.0), trim)) if k == 0 else None
for x in (-3.45, -1.15, 1.15, 3.45): o.append(box((0.45, 0.45, 2.1), (x, -D/2 - 0.12, 1.05), trim))
for x in (-2.3, 0, 2.3): o.append(box((1.85, 0.45, 0.7), (x, -D/2 - 0.12, 2.75), trim))
window(o, -1.8, 4.7); window(o, 1.8, 4.7); o.append(box((1.0, 0.12, 1.0), (0, -D/2 - 0.03, 7.9), win))
merge(o, 'th_c')
# ---- Mama's townhouse with front garden (front faces -Y; house front at y=-6, garden wall at y=-10.6) ----
mw = mat('MAMA_Wall', '#f6e6cf', 0.85); blue = mat('MAMA_Blue', '#2d6fa6', 0.5); pink = mat('MAMA_Bloom', '#e0418f', 0.7)
leaf = mat('MAMA_Leaf', '#3c7a3a', 0.8); lemon = mat('MAMA_Lemon', '#f2d33a', 0.6); pot = mat('MAMA_Pot', '#b5653d', 0.8)
lamp = mat('MAMA_Lamp', '#fff1d6', 0.3, emit='#ffcf8a', es=6); tile = mat('MAMA_Tile', '#ffffff', 0.4, emit='#ffffff', es=0.3)
grass = mat('MAMA_Grass', '#6f9a4a', 0.95)
MW, MD = 11.0, 12.0
o = []
o.append(box((MW, MD, 7.2), (0, 0, 3.6), mw)); o.append(box((MW + 0.1, MD + 0.1, 0.5), (0, 0, 0.25), stone))
o.append(box((MW + 0.5, MD + 0.5, 0.25), (0, 0, 7.3), trim)); o.append(pyramid(MW + 0.9, MD + 0.9, 2.8, (0, 0, 7.4), roof))
o.append(box((4.2, 4.2, 3.2), (MW/2 - 2.1, MD/2 - 2.1, 9.0), mw)); o.append(pyramid(4.8, 4.8, 1.8, (MW/2 - 2.1, MD/2 - 2.1, 10.6), roof))
def mwin(x, z, w=1.3, h=1.6):
    o.append(box((w, 0.12, h), (x, -MD/2 - 0.02, z), win)); o.append(box((w + 0.3, 0.2, 0.12), (x, -MD/2 - 0.1, z - h/2 - 0.06), trim))
    for sx in (-1, 1): o.append(box((w/2, 0.06, h), (x + sx * (w * 0.75 + 0.02), -MD/2 - 0.06, z), blue))
mwin(-3.2, 1.8); mwin(3.2, 1.8); mwin(-3.2, 5.0); mwin(0, 5.0); mwin(3.2, 5.0)
o.append(box((1.5, 0.14, 2.4), (0, -MD/2 - 0.02, 1.2), blue)); o.append(cyl(0.75, 0.14, (0, -MD/2 - 0.02, 2.4), blue, 16, rot=(math.pi/2, 0, 0)))
o.append(box((2.2, 0.3, 0.2), (0, -MD/2 - 0.1, 0.1), stone)); o.append(box((2.4, 1.2, 0.12), (0, -MD/2 - 0.6, 3.3), trim))
for sx in (-1, 1): o.append(box((0.2, 0.2, 0.45), (sx * 1.2, -MD/2 - 0.2, 2.6), iron)); o.append(sphere(0.13, (sx * 1.2, -MD/2 - 0.22, 2.55), lamp, (10, 8)))
o.append(box((0.9, 0.04, 0.45), (1.55, -MD/2 - 0.06, 1.7), blue)); o.append(text("Mama's", 0.2, (1.55, -MD/2 - 0.09, 1.7), tile, 0.01))
# garden: lawn, path, wall with gate, bougainvillea, lemon tree, bench
GY = -MD/2 - 4.6
o.append(box((MW - 0.4, 4.4, 0.06), (0, -MD/2 - 2.3, 0.03), grass)); o.append(box((1.6, 4.6, 0.08), (0, -MD/2 - 2.3, 0.04), stone))
for sx in (-1, 1):
    o.append(box((MW/2 - 1.0, 0.35, 1.2), (sx * (MW/4 + 0.5), GY, 0.6), mw)); o.append(box((MW/2 - 0.9, 0.45, 0.1), (sx * (MW/4 + 0.5), GY, 1.25), trim))
    o.append(box((0.35, 4.6, 1.2), (sx * MW/2, -MD/2 - 2.3, 0.6), mw))
    o.append(box((0.55, 0.55, 1.6), (sx * 1.0, GY, 0.8), mw)); o.append(sphere(0.16, (sx * 1.0, GY, 1.75), lamp, (10, 8)))
    for k in range(9):
        x = sx * (1.6 + k * 0.48); z = 1.35 + 0.25 * math.sin(k * 1.7)
        o.append(sphere(0.38, (x, GY + 0.05, z), leaf, (8, 6)))
        for j in range(3): o.append(sphere(0.14, (x + 0.2 * math.cos(k * 2 + j * 2.1), GY - 0.25 + 0.1 * j, z + 0.18 * math.sin(k + j * 1.3) + 0.1), pink, (6, 5)))
for k in range(6):  # bougainvillea climbing the facade
    x = -MW/2 + 0.6 + 0.1 * k; z = 1 + k * 1.0
    o.append(sphere(0.45, (x, -MD/2 - 0.25, z), leaf, (8, 6)))
    for j in range(4): o.append(sphere(0.15, (x + 0.3 * math.cos(j * 1.6 + k), -MD/2 - 0.5, z + 0.3 * math.sin(j * 1.6 + k)), pink, (6, 5)))
o.append(cyl(0.45, 0.7, (3.6, -MD/2 - 2.0, 0.35), pot, 16, r2=0.35)); o.append(cyl(0.06, 1.0, (3.6, -MD/2 - 2.0, 1.1), door, 8))
o.append(sphere(0.75, (3.6, -MD/2 - 2.0, 1.9), leaf, (10, 8)))
for j in range(7): o.append(sphere(0.08, (3.6 + 0.6 * math.cos(j), -MD/2 - 2.0 + 0.6 * math.sin(j * 1.3), 1.9 + 0.4 * math.sin(j * 2.1)), lemon, (6, 5)))
o.append(box((1.6, 0.5, 0.08), (-3.4, -MD/2 - 1.2, 0.48), door)); o.append(box((1.6, 0.08, 0.5), (-3.4, -MD/2 - 0.98, 0.75), door))
for sx in (-1, 1): o.append(box((0.08, 0.5, 0.45), (-3.4 + sx * 0.7, -MD/2 - 1.2, 0.22), iron))
for x in (-1.4, 1.4): o.append(cyl(0.28, 0.45, (x, -MD/2 - 0.6, 0.22), pot, 12, r2=0.22)); o.append(sphere(0.3, (x, -MD/2 - 0.6, 0.6), pink, (8, 6)))
merge(o, 'mama_house')
# ---- bougainvillea bush ----
o = []
for k in range(7):
    a = k * 0.9; o.append(sphere(0.55, (0.5 * math.cos(a), 0.5 * math.sin(a), 0.6 + 0.25 * (k % 3)), leaf, (8, 6)))
for k in range(22):
    a = k * 2.4; r_ = 0.75 + 0.15 * math.sin(k); o.append(sphere(0.16, (r_ * math.cos(a), r_ * math.sin(a), 0.5 + 0.6 * ((k * 7) % 5) / 5), pink, (6, 5)))
merge(o, 'bush')
# ---- beach umbrella + two loungers ----
canv = mat('BE_Canvas', '#f7f3ea', 0.8); stripe = mat('BE_Stripe', '#2aa5a6', 0.8); frame = mat('BE_Frame', '#f2f2f2', 0.4)
o = [cyl(0.05, 2.6, (0, 0, 1.3), frame, 8)]
for k in range(8):
    seg = cyl(1.6, 0.6, (0, 0, 2.55), canv if k % 2 else stripe, 8, r2=0.05)
    o.append(seg)
    break
o.append(cyl(1.62, 0.12, (0, 0, 2.25), stripe, 8))
for sx in (-1, 1):
    o.append(box((0.7, 1.9, 0.08), (sx * 1.0, 0.3, 0.35), frame)); o.append(box((0.65, 1.3, 0.08), (sx * 1.0, 0.55, 0.43), canv))
    bk = box((0.65, 0.7, 0.08), (sx * 1.0, -0.45, 0.62), canv); bk.rotation_euler = (math.radians(-50), 0, 0); o.append(bk)
    for y in (-0.5, 1.1): o.append(box((0.6, 0.06, 0.3), (sx * 1.0, y, 0.16), frame))
merge(o, 'umbrella')

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'damac_set.glb'), export_format='GLB', export_apply=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1100; sc.render.resolution_y = 650
w = bpy.data.worlds.new('w'); sc.world = w; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.75, 0.68, 0.62, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); col.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam
for n, x in (('th_a', -9), ('th_b', 0), ('th_c', 9)): bpy.data.objects[n].location.x = x
bpy.data.objects['mama_house'].location.x = 24; bpy.data.objects['bush'].location = (16, -12, 0); bpy.data.objects['umbrella'].location = (34, -14, 0)
cam.location = (12, -55, 14); d = Vector((12, 0, 4)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 32
sc.render.filepath = os.path.join(OUT, 'prev_damac.png'); bpy.ops.render.render(write_still=True)
cam.location = (30, -28, 5); d = Vector((24, -8, 2.5)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 30
sc.render.filepath = os.path.join(OUT, 'prev_mama.png'); bpy.ops.render.render(write_still=True)
print('DONE', os.path.getsize(os.path.join(OUT, 'damac_set.glb')))
