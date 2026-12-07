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


def prism(w, d, hh, loc, m):  # gable roof, ridge along Y
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(-w/2, -d/2, 0), (w/2, -d/2, 0), (0, -d/2, hh), (-w/2, d/2, 0), (w/2, d/2, 0), (0, d/2, hh)]]
    for f in [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)]: bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj(bm, m); o.location = loc; return o
def tri_face(pts, m):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in pts]; bm.faces.new(vs); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj(bm, m)
plaster = mat('FW_Plaster', '#ffffff', 0.85); timber = mat('FW_Timber', '#5a2e22', 0.7); sand = mat('FW_Sand', '#b9785f', 0.8)
sand2 = mat('FW_SandLight', '#d6a38a', 0.8); slate = mat('FW_Slate', '#353b42', 0.55, 0.2); win = mat('FW_Win', '#232a30', 0.15, 0.3, emit='#ffcf8a', es=1.0)
door = mat('FW_Door', '#4a2f1f', 0.6); gold = mat('FW_Gold', '#c9a45c', 0.3, 0.9); green = mat('FW_Fir', '#1f4a2c', 0.85); bulb = mat('FW_Bulb', '#fff2d0', 0.3, emit='#ffcf80', es=8)
red = mat('FW_Red', '#9e2a22', 0.6); snow = mat('FW_Snow', '#f4f6f8', 0.9); wood = mat('FW_Wood', '#8a5a36', 0.7); stone = mat('FW_Stone', '#8b8780', 0.85)
W, D = 8.0, 10.0
# ---------- half-timbered house (Fachwerk), front faces -Y, gable to the front ----------
o = []
o.append(box((W, D, 3.4), (0, 0, 1.7), sand))
o.append(box((1.3, 0.12, 2.5), (-2.3, -D/2 - 0.03, 1.25), door)); o.append(cyl(0.65, 0.12, (-2.3, -D/2 - 0.03, 2.5), door, 14, rot=(math.pi/2, 0, 0)))
o.append(box((3.6, 0.1, 1.9), (1.4, -D/2 - 0.03, 1.55), win)); o.append(box((3.9, 0.25, 0.18), (1.4, -D/2 - 0.08, 0.55), sand2))
ys = [-D/2 - 0.4, -D/2 - 0.8]
for f, (z0, yf) in enumerate([(3.4, ys[0]), (6.2, ys[1])]):
    depth = D - 2 * (yf + D/2) * -1
    o.append(box((W + 0.3, D + 2 * (-(yf + D/2)), 2.8), (0, 0, z0 + 1.4), plaster))
    o.append(box((W + 0.4, D + 2 * (-(yf + D/2)) + 0.1, 0.22), (0, 0, z0 + 0.1), timber))
    o.append(box((W + 0.4, 0.18, 0.18), (0, yf - 0.02, z0 + 2.72), timber))
    for k in range(9): o.append(box((0.18, 0.12, 2.8), (-W/2 - 0.1 + k * (W + 0.2) / 8, yf - 0.04, z0 + 1.4), timber))
    for x in (-2.6, 0, 2.6):
        o.append(box((1.1, 0.08, 1.3), (x, yf - 0.03, z0 + 1.6), win))
        for sgn in (-1, 1):
            br = box((0.14, 0.1, 1.25), (x + sgn * 0.6, yf - 0.06, z0 + 0.5), timber); br.rotation_euler = (0, sgn * 0.75, 0); o.append(br)
# front gable (timber-framed triangle) and steep slate roof, ridge front-to-back
GZ, GH, yf = 9.0, 6.5, ys[1]
o.append(tri_face([(-W/2 - 0.15, yf - 0.04, GZ), (W/2 + 0.15, yf - 0.04, GZ), (0, yf - 0.04, GZ + GH)], plaster))
o.append(tri_face([(-W/2 - 0.15, D/2, GZ), (W/2 + 0.15, D/2, GZ), (0, D/2, GZ + GH)], plaster))
o.append(box((0.18, 0.12, GH), (0, yf - 0.05, GZ + GH/2), timber)); o.append(box((W * 0.66, 0.12, 0.18), (0, yf - 0.05, GZ + 2.2), timber)); o.append(box((W * 0.33, 0.12, 0.18), (0, yf - 0.05, GZ + 4.4), timber))
for sgn in (-1, 1):
    rf = box((W/2 * 1.24, 0.14, 0.2), (sgn * W/4, yf - 0.06, GZ + GH/2), timber); rf.rotation_euler = (0, sgn * math.atan2(GH, W/2), 0); o.append(rf)
o.append(box((0.9, 0.08, 1.1), (0, yf - 0.04, GZ + 1.1), win)); o.append(box((0.6, 0.08, 0.7), (0, yf - 0.04, GZ + 3.4), win))
o.append(prism(W + 1.0, D + 1.5, GH + 0.35, (0, 0, GZ - 0.05), slate))
merge(o, 'fachwerk')
# ---------- stone stepped-gable house (like the Römer), front faces -Y ----------
o = []
o.append(box((W, D, 9.0), (0, 0, 4.5), sand2)); o.append(box((W + 0.2, D + 0.2, 0.5), (0, 0, 0.25), sand))
for z in (3.2, 6.2): o.append(box((W + 0.15, D + 0.15, 0.2), (0, 0, z), sand))
o.append(box((1.6, 0.14, 2.6), (0, -D/2 - 0.03, 1.3), door)); o.append(cyl(0.8, 0.14, (0, -D/2 - 0.03, 2.6), door, 16, rot=(math.pi/2, 0, 0)))
for x in (-2.7, 2.7): o.append(box((1.3, 0.1, 1.9), (x, -D/2 - 0.03, 1.6), win))
for z in (4.6, 7.6):
    for x in (-2.6, -0.9, 0.9, 2.6):
        o.append(box((0.9, 0.1, 1.9), (x, -D/2 - 0.03, z), win)); o.append(box((1.1, 0.2, 0.12), (x, -D/2 - 0.08, z - 1.0), sand))
o.append(box((W - 1.0, 1.0, 0.2), (0, -D/2 - 0.5, 3.5), sand)); o.append(box((W - 1.0, 0.05, 0.9), (0, -D/2 - 0.98, 4.0), mat('FW_Iron', '#222222', 0.4, 0.5)))
steps = 5
for k in range(steps):
    sw = W * (1 - k / steps); o.append(box((sw, 0.5, 1.3), (0, -D/2 + 0.25, 9.0 + 0.65 + k * 1.3), sand2)); o.append(box((sw + 0.2, 0.6, 0.15), (0, -D/2 + 0.25, 9.0 + 1.3 + k * 1.3), sand))
o.append(box((1.0, 0.1, 1.4), (0, -D/2 - 0.03, 10.6), win)); o.append(box((0.7, 0.1, 0.9), (0, -D/2 - 0.03, 12.6), win))
o.append(prism(W - 0.2, D - 0.6, 6.4, (0, 0.3, 9.0), slate))
merge(o, 'stepgable')
# ---------- Christmas market stall (front faces -Y) ----------
o = []
o.append(box((3.2, 2.4, 2.3), (0, 0.15, 1.15), wood)); o.append(box((3.0, 0.1, 1.2), (0, -1.06, 1.6), mat('FW_Glow', '#f3d7a8', 0.5, emit='#ffcc88', es=2.2)))
o.append(box((3.3, 0.7, 0.9), (0, -1.3, 0.45), wood)); o.append(box((3.4, 0.8, 0.08), (0, -1.3, 0.93), red))
for k in range(6): o.append(sphere(0.12, (-1.2 + k * 0.48, -1.35, 1.05), mat('FW_Goods', '#d9a441', 0.6), (8, 6)))
o.append(prism(3.9, 3.4, 1.4, (0, -0.1, 2.3), red)); o.append(prism(3.95, 3.45, 1.42, (0, -0.1, 2.32), snow)) if False else None
r2 = prism(3.95, 3.45, 0.25, (0, -0.1, 3.5), snow); o.append(r2)
for k in range(9): o.append(sphere(0.06, (-1.9 + k * 0.475, -1.78, 2.28 + 0.12 * math.sin(k * 1.3)), bulb, (6, 5)))
for sx in (-1, 1): o.append(box((0.14, 0.14, 2.3), (sx * 1.6, -1.6, 1.15), wood))
for k in range(12): o.append(sphere(0.13, (-1.8 + k * 0.33, -1.72, 2.4), green, (6, 5)))
merge(o, 'stall')
# ---------- Christmas tree ----------
o = [cyl(0.4, 2.0, (0, 0, 1.0), wood, 10)]
for k in range(6):
    z = 2.0 + k * 2.6; r = 4.8 * (1 - k / 6.6); o.append(cyl(r, 3.6, (0, 0, z + 1.8), green, 14, r2=0.15))
import random; random.seed(3)
for k in range(110):
    z = 2.3 + random.random() * 15; r = 4.8 * (1 - (z - 2) / 17.2) * 0.98; a = random.random() * 6.283
    o.append(sphere(0.13, (math.cos(a) * r, math.sin(a) * r, z), bulb if k % 3 else mat('FW_BulbRed', '#ff4a3a', 0.3, emit='#ff3a2a', es=6), (6, 5)))
st = cyl(0.7, 0.25, (0, 0, 18.4), mat('FW_Star', '#ffe08a', 0.3, 0.6, emit='#ffd060', es=8), 5, rot=(math.pi/2, 0, 0)); o.append(st)
merge(o, 'xtree')
# ---------- Justitia fountain ----------
o = [cyl(3.6, 0.9, (0, 0, 0.45), sand, 8), cyl(3.3, 0.1, (0, 0, 0.86), mat('FW_Water', '#3d6670', 0.05, 0.2), 8)]
o += [cyl(0.5, 3.6, (0, 0, 2.6), sand2, 8), cyl(0.9, 0.4, (0, 0, 4.5), sand, 8), cyl(0.34, 1.4, (0, 0, 5.4), gold, 10), sphere(0.24, (0, 0, 6.3), gold, (10, 8))]
o += [box((1.2, 0.05, 0.05), (0, 0, 6.0), gold), cyl(0.18, 0.04, (-0.6, 0, 5.8), gold, 10), cyl(0.18, 0.04, (0.6, 0, 5.8), gold, 10), box((0.05, 0.05, 1.6), (0.45, -0.1, 5.6), gold)]
for k in range(4): o.append(cyl(0.18, 1.1, (math.cos(k * math.pi/2) * 0.9, math.sin(k * math.pi/2) * 0.9, 1.9), gold, 8))
merge(o, 'justitia')
# ---------- Frankfurt Cathedral tower (red sandstone, ~95 m) ----------
o = []; dm = mat('FW_Dom', '#a4574a', 0.85); dm2 = mat('FW_DomDark', '#7f4036', 0.85)
o.append(box((15, 15, 44), (0, 0, 22), dm))
for sx in (-1, 1):
    for sy in (-1, 1): o.append(box((2.4, 2.4, 46), (sx * 7.4, sy * 7.4, 23), dm2))
for a in range(4):
    c, s = math.cos(a * math.pi/2), math.sin(a * math.pi/2)
    for z in (16, 32):
        wnd = box((3.0, 0.3, 10), (0, 0, 0), win); wnd.location = Vector((7.55 * s, -7.55 * c, z)); wnd.rotation_euler = (0, 0, a * math.pi/2); o.append(wnd)
o.append(box((16.4, 16.4, 1.2), (0, 0, 44.6), dm2))
o.append(cyl(7.6, 30, (0, 0, 60), dm, 8)); o.append(cyl(8.0, 1.0, (0, 0, 75.5), dm2, 8))
for k in range(8):
    a = k / 8 * 6.283 + 0.39; wnd = box((2.0, 0.3, 14), (0, 0, 0), win); wnd.location = Vector((math.cos(a) * 7.5, math.sin(a) * 7.5, 60)); wnd.rotation_euler = (0, 0, a + math.pi/2); o.append(wnd)
    pn = cyl(0.5, 7, (math.cos(a - 0.39) * 7.9, math.sin(a - 0.39) * 7.9, 79), dm2, 6, r2=0.05); o.append(pn)
o.append(sphere(7.0, (0, 0, 76), dm, (16, 10))); o.append(cyl(2.0, 5, (0, 0, 84.5), dm2, 8)); o.append(cyl(1.6, 8, (0, 0, 91), dm, 8, r2=0.1)); o.append(sphere(0.4, (0, 0, 95.3), gold, (8, 6)))
merge(o, 'dom')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'fra_set.glb'), export_format='GLB', export_apply=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1100; sc.render.resolution_y = 700
w = bpy.data.worlds.new('w'); sc.world = w; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.7, 0.72, 0.78, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); col.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam
for n, x in (('fachwerk', -10), ('stepgable', 0), ('stall', 8), ('xtree', 16), ('justitia', 24), ('dom', 50)): bpy.data.objects[n].location.x = x
cam.location = (8, -42, 9); d = Vector((8, 0, 7)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 30
sc.render.filepath = os.path.join(OUT, 'prev_fra.png'); bpy.ops.render.render(write_still=True)
cam.location = (50, -110, 50); d = Vector((50, 0, 50)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 40
sc.render.filepath = os.path.join(OUT, 'prev_dom.png'); bpy.ops.render.render(write_still=True)
print('DONE', os.path.getsize(os.path.join(OUT, 'fra_set.glb')))
