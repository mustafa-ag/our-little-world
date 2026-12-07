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


white = mat('BABA_White', '#f3f1ec', 0.6); grey = mat('BABA_Grey', '#3a3d42', 0.4, 0.5); wood = mat('BABA_Wood', '#9a6a40', 0.55)
glass = mat('BABA_Glass', '#26313b', 0.08, 0.4); lit = mat('BABA_Lit', '#f2d8b0', 0.3, emit='#ffd49a', es=1.5)
stone = mat('BABA_Stone', '#cfc3b0', 0.8); lawn = mat('BABA_Lawn', '#6e9b48', 0.95); led = mat('BABA_LED', '#ffffff', 0.3, emit='#fff1dc', es=5)
olive = mat('BABA_Olive', '#7d8f62', 0.8); bark = mat('BABA_Bark', '#5a4634', 0.9); plaque = mat('BABA_Plaque', '#f4e2b8', 0.3, emit='#ffd9a0', es=1.5)
def villa(name, baba):
    o = []
    W, D = 14.0, 12.0
    o.append(box((W, D, 3.8), (0, 0, 1.9), white)); o.append(box((W + 0.2, D + 0.2, 0.3), (0, 0, 3.85), white))
    o.append(box((11.0, 10.0, 3.4), (-1.2, 0.6, 3.8 + 1.7), white)); o.append(box((11.3, 10.3, 0.35), (-1.2, 0.6, 7.3), white))
    o.append(box((W + 0.3, D + 0.3, 0.12), (0, 0, 0.06), stone))
    # ground floor front: big glazing left (warm interior), entrance right
    o.append(box((6.4, 0.1, 3.0), (-3.4, -D/2 - 0.02, 1.6), lit)); o.append(box((6.4, 0.12, 3.0), (-3.4, -D/2 - 0.08, 1.6), glass))
    for k in range(5): o.append(box((0.08, 0.2, 3.0), (-6.6 + k * 1.6, -D/2 - 0.1, 1.6), grey))
    o.append(box((1.5, 0.14, 3.0), (2.6, -D/2 - 0.03, 1.5), wood)); o.append(box((0.06, 0.06, 1.2), (2.05, -D/2 - 0.12, 1.4), grey))
    o.append(box((0.5, 0.1, 3.0), (3.7, -D/2 - 0.03, 1.5), lit))
    o.append(box((4.6, 2.8, 0.25), (3.0, -D/2 - 1.4, 3.3), white)); o.append(box((4.4, 0.05, 0.05), (3.0, -D/2 - 2.78, 3.15), led))
    o.append(box((3.6, 0.1, 2.4), (5.2, -D/2 - 0.02, 1.4), glass))
    # upper floor: glass + timber slats + glass balcony on the ground-floor roof
    o.append(box((5.0, 0.1, 2.6), (-4.2, 0.6 - 5 - 0.02, 5.2), lit)); o.append(box((5.0, 0.12, 2.6), (-4.2, 0.6 - 5 - 0.08, 5.2), glass))
    o.append(box((5.4, 0.2, 3.2), (1.8, 0.6 - 5 - 0.1, 5.4), wood))
    for k in range(22): o.append(box((0.08, 0.14, 3.2), (-0.8 + k * 0.25, 0.6 - 5 - 0.24, 5.4), mat('BABA_Slat', '#b07c4a', 0.5)))
    o.append(box((W - 0.2, 0.04, 1.0), (0, -D/2 + 0.05, 4.5), glass)); o.append(box((W - 0.2, 0.08, 0.06), (0, -D/2 + 0.05, 5.0), grey))
    # back (golf side): sliding glass doors, upper windows, pergola terrace and a small pool
    o.append(box((9.0, 0.1, 2.8), (-1.5, D/2 + 0.02, 1.5), lit)); o.append(box((9.0, 0.12, 2.8), (-1.5, D/2 + 0.08, 1.5), glass))
    for k in range(6): o.append(box((0.08, 0.2, 2.8), (-6.0 + k * 1.8, D/2 + 0.1, 1.5), grey))
    o.append(box((3.2, 0.1, 2.2), (-4.0, 0.6 + 5 + 0.02, 5.3), lit)); o.append(box((3.2, 0.12, 2.2), (-4.0, 0.6 + 5 + 0.08, 5.3), glass))
    o.append(box((4.6, 0.2, 3.0), (1.6, 0.6 + 5 + 0.1, 5.4), wood))
    o.append(box((W, 6.5, 0.12), (0, D/2 + 3.25, 0.06), stone))
    o.append(box((5.0, 3.0, 0.1), (2.8, D/2 + 3.6, 0.08), mat('BABA_Pool', '#2fb6c9', 0.05, 0.1)))
    for x in (-6.6, -2.6): o.append(box((0.18, 0.18, 2.9), (x, D/2 + 3.0, 1.45), grey))
    for k in range(9): o.append(box((0.1, 3.4, 0.14), (-6.8 + k * 0.55, D/2 + 1.6, 2.95), wood))
    # carport on the right
    o.append(box((5.6, 7.0, 0.3), (W/2 + 2.8, -1.5, 3.0), white))
    for y in (-4.6, 1.6): o.append(box((0.25, 0.25, 2.9), (W/2 + 5.3, y, 1.45), grey))
    o.append(box((5.2, 6.6, 0.04), (W/2 + 2.8, -1.5, 2.83), led)) if False else None
    o.append(box((5.4, 7.6, 0.08), (W/2 + 2.8, -2.0, 0.04), stone))
    # front garden, wall and gate
    o.append(box((W, 5.6, 0.06), (0, -D/2 - 3.0, 0.03), lawn)); o.append(box((1.6, 5.8, 0.08), (2.6, -D/2 - 3.0, 0.04), stone))
    GY = -D/2 - 5.9
    o.append(box((9.4, 0.3, 1.3), (-2.6 - 2.7 + 0.2, GY, 0.65), white)); o.append(box((3.0, 0.3, 1.3), (5.6, GY, 0.65), white))
    o.append(box((0.3, 5.9, 1.3), (-W/2, -D/2 - 2.95, 0.65), white))
    for x in (1.65, 3.55): o.append(box((0.4, 0.4, 1.6), (x, GY, 0.8), grey))
    for k in range(8): o.append(box((0.1, 0.06, 1.2), (1.95 + k * 0.2, GY, 0.7), wood))
    if baba: o.append(box((0.9, 0.05, 0.3), (-0.5, GY - 0.17, 1.0), plaque)); o.append(text('Baba', 0.18, (-0.5, GY - 0.2, 1.0), grey, 0.01))
    for x in (-6.4, -3.2): o.append(box((0.12, 0.12, 0.5), (x, GY + 0.3, 0.25), grey)); o.append(box((0.14, 0.14, 0.06), (x, GY + 0.3, 0.52), led))
    # olive tree in the garden
    if baba: o.append(cyl(0.16, 2.0, (-4.5, -D/2 - 3.0, 1.0), bark, 8))
    for k in (range(9) if baba else []):
        a = k * 0.7; o.append(sphere(0.7 + 0.15 * (k % 3), (-4.5 + 1.1 * math.cos(a) * (0.4 + 0.1 * (k % 4)), -D/2 - 3.0 + 1.1 * math.sin(a) * (0.4 + 0.1 * (k % 4)), 2.4 + 0.35 * ((k * 5) % 3)), olive, (8, 6)))
    merge(o, name)
villa('baba_villa', True)
W, D = 14.0, 12.0
villa('villa', False)
W, D = 14.0, 12.0
# golf flag
f = [cyl(0.03, 2.4, (0, 0, 1.2), white, 8), cyl(0.12, 0.02, (0, 0, 0.01), grey, 16)]
bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(0, 0, 2.38), (0.7, 0, 2.18), (0, 0, 1.98)]]; bm.faces.new(vs); f.append(obj(bm, mat('FLAG_Red', '#d8262c', 0.6)))
merge(f, 'flag')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'baba_set.glb'), export_format='GLB', export_apply=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1000; sc.render.resolution_y = 650
w = bpy.data.worlds.new('w'); sc.world = w; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.75, 0.68, 0.62, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); col.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam
bpy.data.objects['flag'].location = (-12, -14, 0)
cam.location = (14, -34, 7); d = Vector((1, -4, 3)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 30
sc.render.filepath = os.path.join(OUT, 'prev_baba.png'); bpy.ops.render.render(write_still=True)
print('DONE', os.path.getsize(os.path.join(OUT, 'baba_set.glb')))
