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


stone = mat('DT_Stone', '#d6bf9b', 0.75)
stone2 = mat('DT_StoneDark', '#b89f7c', 0.8)
marble = mat('DT_Marble', '#e9e1d4', 0.25)
gold = mat('DT_Gold', '#c9a45c', 0.28, 0.9)
steel = mat('DT_Steel', '#b9bec4', 0.3, 0.9)
dark = mat('DT_Dark', '#24262b', 0.45, 0.5)
glass = mat('DT_Glass', '#2b3640', 0.05, 0.6)
inter = mat('DT_Interior', '#f0d2a6', 0.3, emit='#ffd9a8', es=2.5)
sign = mat('DT_Sign', '#f6e3b5', 0.25, 0.6, emit='#ffe2a8', es=6)
bulb = mat('DT_Bulb', '#fff4dd', 0.3, emit='#ffd9a0', es=12)
wood = mat('DT_Wood', '#8a5a36', 0.6)
cream = mat('DT_Cream', '#f1e9dc', 0.7)
teal = mat('DT_Teal', '#1f5f5b', 0.75)
case = mat('DT_Case', '#f3dcb8', 0.2, emit='#ffdcae', es=2.0)
board = mat('DT_Board', '#1b1c1e', 0.85)
chalk = mat('DT_Chalk', '#f2efe6', 0.6, emit='#ffffff', es=0.4)

# ---------- Dubai Mall waterfront entrance (front faces -Y, wall at y=0) ----------
e = []
PW, PH = 5.0, 22.0
for sx in (-1, 1):
    x = sx * 11.5
    e.append(box((PW, 6.5, PH), (x, -3.25, PH / 2), stone, 0.08))
    for k in range(6):                                           # stone courses
        e.append(box((PW + 0.12, 6.6, 0.18), (x, -3.25, 2 + k * 3.4), stone2))
    e.append(box((PW + 0.4, 6.9, 0.6), (x, -3.25, 0.3), stone2, 0.05))  # plinth
    e.append(box((PW + 0.6, 7.1, 0.5), (x, -3.25, PH + 0.25), stone2, 0.05))
e.append(box((18.0, 6.0, 3.6), (0, -3.0, 18.5 + 1.8), stone, 0.08))   # lintel
e.append(box((18.2, 0.3, 0.25), (0, -6.05, 18.7), gold))
e.append(box((18.2, 0.3, 0.25), (0, -6.05, 21.9), gold))
e.append(text('THE DUBAI MALL', 1.35, (0, -6.12, 20.3), sign, 0.12))
# glazing with steel grid
e.append(box((18.0, 0.12, 18.5), (0, -1.0, 9.25), glass))
e.append(box((17.6, 0.5, 18.0), (0, 0.6, 9.2), inter))               # warm atrium behind
for k in range(11):
    e.append(box((0.16, 0.35, 18.5), (-9 + k * 1.8, -1.12, 9.25), steel))
for k in range(1, 9):
    e.append(box((18.0, 0.3, 0.12), (0, -1.12, k * 2.15), steel))
# revolving doors
for x in (-5.4, 0, 5.4):
    e.append(cyl(1.7, 3.2, (x, -2.2, 1.6), glass, 32))
    e.append(cyl(1.8, 0.35, (x, -2.2, 3.35), gold, 32))
    e.append(cyl(1.8, 0.08, (x, -2.2, 0.04), gold, 32))
    for a in range(4):
        e.append(box((3.3, 0.05, 2.9), (x, -2.2, 1.55), glass, rot=(0, 0, a * math.pi / 4)))
# glass canopy on steel beams with tension rods
CZ = 7.2
e.append(box((22.0, 9.0, 0.12), (0, -6.0, CZ), glass))
for k in range(6):
    x = -10 + k * 4
    e.append(box((0.22, 9.4, 0.5), (x, -6.0, CZ - 0.3), steel))
e.append(box((22.4, 0.35, 0.7), (0, -10.5, CZ - 0.2), steel))
e.append(box((22.4, 0.36, 0.06), (0, -10.7, CZ - 0.5), bulb))          # light strip
for x in (-10, 10):
    tx = -11.5 if x < 0 else 11.5
    a = Vector((x, -10.4, CZ)); b = Vector((tx * 0.78, -6.4, 15.0)); d = b - a
    rod = cyl(0.05, d.length, tuple((a + b) / 2), steel, 8)
    rod.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); e.append(rod)
# forecourt: marble with gold inlay
e.append(box((30.0, 16.0, 0.06), (0, -8.0, 0.03), marble))
for k in range(5):
    e.append(box((30.0, 0.08, 0.02), (0, -1.5 - k * 3.4, 0.065), gold))
merge(e, 'dt_entrance')

# ---------- Lakeside coffee kiosk (front faces -Y) ----------
k = []
KW, KD = 5.2, 3.4
k.append(box((KW + 0.8, KD + 0.8, 0.12), (0, 0, 0.06), marble))
k.append(box((KW, 0.7, 1.05), (0, -KD / 2 + 0.35, 0.525), wood, 0.03))          # front counter
for i in range(9): k.append(box((0.06, 0.08, 0.9), (-KW / 2 + 0.3 + i * (KW - 0.6) / 8, -KD / 2 - 0.02, 0.55), gold))
k.append(box((KW + 0.15, 0.85, 0.06), (0, -KD / 2 + 0.38, 1.08), gold))          # brass top
for sx in (-1, 1): k.append(box((0.7, KD, 1.05), (sx * (KW / 2 - 0.35), 0, 0.525), wood, 0.03))
k.append(box((KW, 0.25, 3.0), (0, KD / 2 - 0.12, 1.5), wood))                    # back wall
for j in range(3):
    k.append(box((KW - 0.8, 0.35, 0.05), (0, KD / 2 - 0.4, 1.55 + j * 0.45), cream))
    for i in range(8): k.append(cyl(0.05, 0.12, (-1.8 + i * 0.5, KD / 2 - 0.4, 1.64 + j * 0.45), cream, 10))
k.append(box((1.6, 0.6, 0.55), (1.2, KD / 2 - 0.6, 1.35), steel, 0.04))          # espresso machine
k.append(box((1.5, 0.02, 0.35), (1.2, KD / 2 - 0.92, 1.4), dark))
k.append(box((1.3, 0.6, 0.45), (-1.4, -KD / 2 + 0.35, 1.33), case))             # pastry case
k.append(box((1.34, 0.64, 0.03), (-1.4, -KD / 2 + 0.35, 1.57), glass))
for x in (0.35, 0.62):                                                           # two cups waiting
    k.append(cyl(0.045, 0.12, (x, -KD / 2 + 0.3, 1.17), cream, 14, r2=0.055))
    k.append(cyl(0.057, 0.015, (x, -KD / 2 + 0.3, 1.235), dark, 14))
for sx in (-1, 1):
    for sy in (-1, 1): k.append(cyl(0.06, 2.9, (sx * (KW / 2 + 0.2), sy * (KD / 2 + 0.2), 1.45), gold, 10))
for i in range(10):                                                              # striped awning roof
    w = (KW + 1.4) / 10
    k.append(box((w, KD + 1.6, 0.1), (-(KW + 1.4) / 2 + w * (i + 0.5), -0.1, 3.0), cream if i % 2 else teal))
for i in range(10):
    w = (KW + 1.4) / 10
    k.append(box((w, 0.05, 0.45), (-(KW + 1.4) / 2 + w * (i + 0.5), -KD / 2 - 0.92, 2.78), cream if i % 2 else teal))
for i in range(5):
    x = -2 + i
    k.append(cyl(0.01, 0.6, (x, -0.4, 2.65), dark, 6)); k.append(sphere(0.09, (x, -0.4, 2.3), bulb, (10, 8)))
k.append(box((2.2, 0.08, 0.42), (-0.6, KD / 2 - 0.55, 2.73), board))
k.append(text('COFFEE', 0.32, (-0.6, KD / 2 - 0.6, 2.8), chalk, 0.01))
k.append(text('flat white - karak - latte', 0.12, (-0.6, KD / 2 - 0.6, 2.6), chalk, 0.005))
k.append(box((3.4, 0.1, 0.5), (0, -KD / 2 - 0.98, 3.35), dark, 0.02))
k.append(text('Lakeside Coffee', 0.3, (0, -KD / 2 - 1.04, 3.35), sign, 0.02))
for x in (-1.6, 0.0, 1.6):                                                       # bar stools
    k.append(cyl(0.22, 0.06, (x, -KD / 2 - 0.55, 0.78), wood, 18))
    k.append(cyl(0.035, 0.75, (x, -KD / 2 - 0.55, 0.38), gold, 8))
    k.append(cyl(0.2, 0.03, (x, -KD / 2 - 0.55, 0.02), gold, 18))
merge(k, 'dt_kiosk')

# ---------- lakeside railing segment (2.4 m along X) ----------
r = []
r.append(box((0.1, 0.1, 1.05), (-1.2, 0, 0.525), steel, 0.01))
r.append(box((2.3, 0.03, 0.85), (0, 0, 0.55), glass))
r.append(cyl(0.045, 2.4, (0, 0, 1.08), steel, 10, rot=(0, math.pi / 2, 0)))
r.append(box((2.4, 0.16, 0.08), (0, 0, 0.04), stone2))
merge(r, 'dt_rail')

# ---------- bench ----------
b = []
for sx in (-1, 1): b.append(box((0.35, 0.6, 0.42), (sx * 0.8, 0, 0.21), stone, 0.03))
for i in range(4): b.append(box((2.1, 0.12, 0.05), (0, -0.21 + i * 0.14, 0.45), wood, 0.01))
merge(b, 'dt_bench')

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'dt_set.glb'), export_format='GLB', export_apply=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1000; sc.render.resolution_y = 700
w = bpy.data.worlds.new('w'); sc.world = w; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.75, 0.62, 0.58, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); col.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (math.radians(60), 0, math.radians(-40))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam
def shot(names, loc, at, fn, lens=35):
    for ob in bpy.data.objects:
        if ob.type == 'MESH': ob.hide_render = ob.name not in names
    cam.location = loc; d = Vector(at) - Vector(loc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, fn); bpy.ops.render.render(write_still=True)
shot(['dt_entrance'], (16, -42, 8), (0, -4, 10), 'prev_dt_entrance.png')
shot(['dt_kiosk'], (4, -9, 2.4), (0, 0, 1.4), 'prev_dt_kiosk.png', 30)
print('DONE', os.path.getsize(os.path.join(OUT, 'dt_set.glb')))
