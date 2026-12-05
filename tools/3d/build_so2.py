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

# ---------- materials ----------
white = mat('SO2_White', '#f2efe9', 0.55)
stone = mat('SO2_Stone', '#cdbb9f', 0.8)
fin = mat('SO2_Fin', '#2e3138', 0.4, 0.5)
glass = mat('SO2_Glass', '#3a5a74', 0.05, 0.8)
rail = mat('SO2_Rail', '#bcd6e6', 0.05, 0.1)
lobby = mat('SO2_Lobby', '#e8c79a', 0.3, emit='#ffd9a8', es=2.5)
led = mat('SO2_LED', '#ffffff', 0.3, emit='#fff1dc', es=6)
sign = mat('SO2_Sign', '#ffffff', 0.3, emit='#ffffff', es=8)
step = mat('SO2_Step', '#d9d2c4', 0.75)
soil = mat('SO2_Planter', '#5b5f66', 0.6, 0.3)

# ---------- SO2: Moomoo's building (front faces -Y; width along X) ----------
W, D = 34.0, 26.0; podH = 7.0; floors = 10; fh = 3.3; H = podH + floors * fh
o = []
o.append(box((W, D, podH), (0, 0, podH / 2), stone, 0.15))
o.append(box((W * 0.62, 1.2, podH - 1.2), (0, -D / 2 - 0.1, (podH - 1.2) / 2 + 0.45), lobby))       # glowing double-height lobby
for i in range(7):                                                                                  # lobby mullions
    o.append(box((0.18, 0.4, podH - 1.2), (-W * 0.31 + i * W * 0.62 / 6, -D / 2 - 0.55, (podH - 1.2) / 2 + 0.45), fin))
o.append(box((W * 0.7, 7.5, 0.35), (0, -D / 2 - 3.6, podH - 1.4), white, 0.08))                     # entrance canopy
o.append(box((W * 0.7, 0.5, 0.9), (0, -D / 2 - 7.3, podH - 1.4), white, 0.08))                       # canopy fascia
for x in (-W * 0.3, W * 0.3):
    o.append(cyl(0.22, podH - 1.6, (x, -D / 2 - 6.6, (podH - 1.6) / 2 + 0.45), fin, 16))
o.append(box((W * 0.66, 0.08, 0.06), (0, -D / 2 - 3.6, podH - 1.6), led))                            # light strip under canopy
# stairs up to the lobby: 3 steps + platform (0.45 m)
o.append(box((W * 0.62, 7.0, 0.45), (0, -D / 2 - 3.5, 0.225), step, 0.02))
for k in range(3):
    o.append(box((W * 0.62 - 1.2, 0.55, 0.15 * (k + 1)), (0, -D / 2 - 7.0 - (3 - k) * 0.55 + 0.275, 0.075 * (k + 1)), step, 0.01))
for x in (-W * 0.36, W * 0.36):                                                                     # planters flanking the stairs
    o.append(box((3.0, 8.5, 0.8), (x, -D / 2 - 4.5, 0.4), soil, 0.06))
# tower: white slabs + glass + fins + glass balustrades
o.append(box((W - 2, D - 2, H - podH), (0, 0, podH + (H - podH) / 2), glass))
for f in range(floors + 1):
    z = podH + f * fh
    o.append(box((W + 0.6, D + 0.6, 0.32), (0, 0, z), white, 0.06))
    if f < floors:
        o.append(box((W * 0.9, 1.4, 0.2), (0, -D / 2 - 0.7, z + 0.1), white, 0.04))                  # front balconies
        o.append(box((W * 0.9, 0.06, 1.0), (0, -D / 2 - 1.38, z + 0.7), rail))
nb = 9
for k in range(nb + 1):
    x = -W / 2 + 1 + k * (W - 2) / nb
    o.append(box((0.35, 0.8, H - podH), (x, -D / 2 + 0.6, podH + (H - podH) / 2), fin))
    o.append(box((0.35, 0.8, H - podH), (x, D / 2 - 0.6, podH + (H - podH) / 2), fin))
for k in range(7):
    y = -D / 2 + 1 + k * (D - 2) / 6
    for sx in (-1, 1):
        o.append(box((0.8, 0.35, H - podH), (sx * (W / 2 - 0.6), y, podH + (H - podH) / 2), fin))
o.append(box((W * 0.6, D * 0.5, 3.2), (0, 2, H + 1.6), white, 0.1))                                  # rooftop crown
o.append(box((W * 0.6 + 0.2, 0.12, 0.12), (0, 2 - D * 0.25 - 0.06, H + 3.0), led))
o.append(text('SO2', 1.6, (0, -D / 2 - 7.58, podH - 1.4), sign, 0.1))                                  # lit letters on the canopy
o.append(text('SO2', 2.4, (0, 2 - D * 0.25 - 0.12, H + 1.6), sign, 0.15))                                      # big letters at the top
merge(o, 'so2')

# ---------- Saddle café pavilion (front faces -Y) ----------
blk = mat('Cafe_Black', '#1d1d20', 0.4, 0.6); wood = mat('Cafe_Wood', '#9b6a43', 0.65); deck = mat('Cafe_Deck', '#7a5535', 0.7)
warm = mat('Cafe_Warm', '#f3d3a6', 0.25, emit='#ffcf96', es=3.0); bulb = mat('Cafe_Bulb', '#fff4dd', 0.3, emit='#ffd9a0', es=12)
cream = mat('Cafe_Cream', '#efe6d8', 0.7); awn = mat('Cafe_Awning', '#2c4a3f', 0.8)
c = []
cw, cd, ch = 12.0, 8.0, 4.2
c.append(box((cw, cd, 0.3), (0, 0, 0.15), cream))
c.append(box((cw, 0.3, ch), (0, cd / 2, ch / 2), wood))                                              # back wall
for sx in (-1, 1): c.append(box((0.3, cd, ch), (sx * cw / 2, 0, ch / 2), wood))
c.append(box((cw + 0.6, cd + 0.6, 0.35), (0, 0, ch + 0.1), blk, 0.05))                               # roof
c.append(box((cw - 0.4, 0.1, ch - 0.6), (0, -cd / 2, (ch - 0.6) / 2 + 0.3), warm))                   # glowing glass front
for k in range(5): c.append(box((0.12, 0.2, ch), (-cw / 2 + k * cw / 4, -cd / 2 - 0.05, ch / 2), blk))
for k in range(24): c.append(box((0.08, 0.12, ch - 0.3), (-cw / 2 + 0.4 + k * (cw - 0.8) / 23, cd / 2 - 0.2, ch / 2), wood))
c.append(box((5.0, 1.0, 1.1), (1.5, 1.6, 0.85), wood, 0.03))                                           # counter
c.append(box((5.1, 1.1, 0.06), (1.5, 1.6, 1.43), cream))
c.append(box((0.8, 0.6, 0.6), (2.6, 1.6, 1.76), blk, 0.05))                                            # espresso machine
for k in range(4): c.append(sphere(0.18, (-3 + k * 2, 0, ch - 0.9), bulb)); c.append(cyl(0.01, 0.8, (-3 + k * 2, 0, ch - 0.4), blk, 6))
c.append(box((cw + 1.0, 2.6, 0.12), (0, -cd / 2 - 1.2, ch - 0.4), awn, 0.03, rot=(-0.15, 0, 0)))     # awning
c.append(box((10.0, 7.0, 0.18), (0, -cd / 2 - 3.6, 0.09), deck))                                        # wooden deck
for sx in (-1, 1): c.append(cyl(0.06, 3.4, (sx * 5, -cd / 2 - 7.0, 1.7), blk, 8))                      # string-light posts
for k in range(15):                                                                                     # string lights (two catenaries)
    t = k / 14; x = -5 + 10 * t; z = 3.3 - 0.6 * math.sin(math.pi * t)
    c.append(sphere(0.07, (x, -cd / 2 - 7.0, z), bulb, (8, 6)))
    c.append(sphere(0.07, (x, -cd / 2 - 0.4, z + 0.5), bulb, (8, 6)))
c.append(box((4.2, 0.12, 0.9), (0, -cd / 2 - 2.45, ch - 1.05), blk, 0.03))
c.append(text('Saddle', 0.7, (0, -cd / 2 - 2.53, ch - 1.05), sign, 0.04))
merge(c, 'saddle')

# ---------- bus shelter ----------
s = []
s.append(box((4.0, 1.6, 0.12), (0, 0, 2.5), blk, 0.03)); s.append(box((4.0, 0.06, 2.2), (0, 0.75, 1.3), rail))
for sx in (-1, 1): s.append(box((0.1, 1.5, 2.5), (sx * 1.95, 0, 1.25), blk))
s.append(box((3.0, 0.45, 0.08), (0, 0.4, 0.5), wood)); s.append(box((1.2, 0.06, 1.7), (1.3, 0.72, 1.3), warm))
merge(s, 'shelter')

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'so2_set.glb'), export_format='GLB', export_apply=True)
# preview renders
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1000; sc.render.resolution_y = 700
w = bpy.data.worlds.new('w'); sc.world = w; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.75, 0.62, 0.58, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); col.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (math.radians(60), 0, math.radians(-40))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam
def shot(names, loc, at, fn, lens=35):
    for ob in bpy.data.objects:
        if ob.type == 'MESH': ob.hide_render = ob.name not in names
    cam.location = loc; d = Vector(at) - Vector(loc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, fn); bpy.ops.render.render(write_still=True)
shot(['so2'], (28, -70, 14), (0, -8, 18), 'prev_so2.png')
shot(['saddle'], (9, -20, 4), (0, -4, 1.8), 'prev_saddle.png', 30)
print('DONE', os.path.getsize(os.path.join(OUT, 'so2_set.glb')))
