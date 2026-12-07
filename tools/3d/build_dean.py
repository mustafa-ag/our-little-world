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


def pyramid(sx, sy, hh, loc, m):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=1, radius2=0, depth=1)
    for v in bm.verts:
        x, y, z = v.co; c, s = math.cos(math.pi/4), math.sin(math.pi/4)
        v.co = Vector(((x*c - y*s) * sx / 1.4142, (x*s + y*c) * sy / 1.4142, (z + 0.5) * hh))
    o = obj(bm, m); o.location = loc; return o
red = mat('DN_Red', '#a8573f', 0.85); red2 = mat('DN_Red2', '#874331', 0.85); slate = mat('DN_Slate', '#3c4448', 0.55, 0.2)
dial = mat('DN_Dial', '#f2ead6', 0.4, emit='#ffe6b0', es=0.8); black = mat('DN_Black', '#151515', 0.4, 0.4); gold = mat('DN_Gold', '#c9a45c', 0.3, 0.9)
stone = mat('DN_Stone', '#9b8f7f', 0.9); stone2 = mat('DN_Stone2', '#7d7366', 0.9); wood = mat('DN_Wood', '#5a3a24', 0.6); iron = mat('DN_Iron', '#1d1f21', 0.4, 0.6)
shade = mat('DN_Shade', '#2a2420', 0.9); glass = mat('DN_Win', '#2a3036', 0.15, 0.3, emit='#ffcf8a', es=0.6); white = mat('DN_White', '#f4f2ec', 0.5)
# ---- Well Court clock tower (4.6 m square, 23 m) ----
o = []; T = 4.6
o.append(box((T, T, 17), (0, 0, 8.5), red)); o.append(box((T + 0.4, T + 0.4, 0.6), (0, 0, 0.3), red2))
for z in (5.5, 11): o.append(box((T + 0.2, T + 0.2, 0.3), (0, 0, z), red2))
for a in range(4):
    c, s = math.cos(a*math.pi/2), math.sin(a*math.pi/2); yy = -T/2 - 0.05
    P = lambda x, z, d=0: Vector((x*c - (yy - d)*s, x*s + (yy - d)*c, z))
    for z in (3, 8.2): w_ = box((0.9, 0.12, 1.6), (0, 0, 0), glass); w_.location = P(0, z); w_.rotation_euler = (0, 0, a*math.pi/2); o.append(w_)
    fr = box((3.4, 0.3, 3.4), (0, 0, 0), red2); fr.location = P(0, 14.2, 0.1); fr.rotation_euler = (0, 0, a*math.pi/2); o.append(fr)
    d = cyl(1.35, 0.2, (0, 0, 0), dial, 36, rot=(math.pi/2, 0, 0)); d.location = P(0, 14.2, 0.28); d.rotation_euler = (math.pi/2, 0, a*math.pi/2); o.append(d)
    rg = cyl(1.45, 0.15, (0, 0, 0), black, 36); rg.location = P(0, 14.2, 0.22); rg.rotation_euler = (math.pi/2, 0, a*math.pi/2); o.append(rg)
    for ln, ang in ((0.9, 0.5), (1.2, -2.0)):
        hd = box((0.08, 0.06, ln), (0, 0, 0), black); hd.location = P(math.sin(ang) * ln/2, 14.2 + math.cos(ang) * ln/2, 0.42); hd.rotation_euler = (0, ang * (1 if a % 2 == 0 else 1), a*math.pi/2); o.append(hd)
    # belfry openings
    for x in (-0.9, 0.9): b_ = box((0.7, 0.2, 1.8), (0, 0, 0), shade); b_.location = P(x, 18.4); b_.rotation_euler = (0, 0, a*math.pi/2); o.append(b_)
o.append(box((T + 0.3, T + 0.3, 3.2), (0, 0, 18.6), red)); o.append(box((T + 0.7, T + 0.7, 0.35), (0, 0, 20.3), red2))
o.append(pyramid(T + 0.9, T + 0.9, 5.5, (0, 0, 20.45), slate)); o.append(cyl(0.06, 2.4, (0, 0, 27.0), gold, 8)); o.append(sphere(0.18, (0, 0, 26.2), gold, (10, 8)))
merge(o, 'dn_clock')
# ---- crow-stepped gable (8 m wide, apex 4.6 m, 0.5 m thick): scale X to the building's width ----
o = []; GW, GH, N = 8.0, 4.6, 6
for k in range(N):
    w_ = GW - k * GW / N; z0 = k * GH / N
    o.append(box((w_, 0.5, GH / N), (0, 0, z0 + GH / N / 2), red))
    o.append(box((w_ + 0.12, 0.62, 0.12), (0, 0, z0 + GH / N), red2))
o.append(box((0.9, 0.7, 1.4), (0, 0, GH + 0.7), red2)); o.append(cyl(0.18, 0.5, (0, 0, GH + 1.6), mat('DN_Pot', '#9c5a3c', 0.8), 10))
merge(o, 'dn_crowstep')
# ---- old stone arch footbridge (span along X 16 m, deck 3.4 m) ----
o = []; S, BW = 16.0, 3.4
bm = bmesh.new(); prof = []
for i in range(25):
    x = -S/2 + S * i / 24; arch = 2.2 * math.sqrt(max(0.0, 1 - (x / (S/2 - 1.5)) ** 2)) if abs(x) < S/2 - 1.5 else 0
    prof.append((x, -0.6 + arch))
top = [(x, 3.0 - 0.25 * (x / (S/2)) ** 2) for x, _ in prof]
for sgn in (-1, 1):
    pass
vs_f = [bm.verts.new((x, -BW/2, z)) for x, z in prof] + [bm.verts.new((x, -BW/2, z)) for x, z in reversed(top)]
vs_b = [bm.verts.new((x, BW/2, z)) for x, z in prof] + [bm.verts.new((x, BW/2, z)) for x, z in reversed(top)]
bm.faces.new(vs_f); bm.faces.new(list(reversed(vs_b)))
n = len(vs_f)
for i in range(n): bm.faces.new([vs_f[i], vs_f[(i + 1) % n], vs_b[(i + 1) % n], vs_b[i]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o.append(obj(bm, stone))
for sy in (-1, 1):
    for i in range(24):
        x = -S/2 + S * (i + 0.5) / 24; z = 3.0 - 0.25 * (x / (S/2)) ** 2
        o.append(box((S / 24 + 0.02, 0.4, 0.9), (x, sy * (BW/2 - 0.2), z + 0.45), stone2))
merge(o, 'dn_bridge')
# ---- stone forestair up to 18 Well Court (rises along +Y to 3.4 m) ----
o = []
for k in range(14): o.append(box((1.3, 0.34, 0.24 * (k + 1)), (0, k * 0.34, 0.12 * (k + 1)), stone))
o.append(box((1.8, 1.6, 3.36), (0, 14 * 0.34 + 0.6, 1.68), stone))
for k in range(15): o.append(box((0.04, 0.04, 0.95), (0.68, k * 0.34, 0.24 * k + 0.6), iron))
rail = cyl(0.03, 5.83, (0.68, 2.38, 2.63), iron, 6); rail.rotation_euler = (-math.atan2(4.76, 3.36), 0, 0); o.append(rail)
o.append(box((1.2, 0.14, 2.3), (0, 14 * 0.34 + 1.42, 3.36 + 1.15), mat('DN_Door', '#2e4a3a', 0.5)))
o.append(box((0.5, 0.05, 0.25), (0.35, 14 * 0.34 + 1.33, 3.36 + 1.9), white)); o.append(text('18', 0.18, (0.35, 14 * 0.34 + 1.3, 3.36 + 1.9), black, 0.01))
merge(o, 'dn_stair')
# ---- carved millstone ----
o = [cyl(0.75, 0.32, (0, 0, 0.75), stone2, 28, rot=(math.pi/2, 0, 0)), cyl(0.16, 0.36, (0, 0, 0.75), shade, 12, rot=(math.pi/2, 0, 0))]
for k in range(8):
    a = k * math.pi / 4; r_ = box((0.5, 0.36, 0.06), (0, 0, 0), stone); r_.location = Vector((math.cos(a) * 0.45, 0, 0.75 + math.sin(a) * 0.45)); r_.rotation_euler = (0, -a, 0); o.append(r_)
merge(o, 'dn_mill')
# ---- Heriot-Watt entrance sign ----
o = [box((9.0, 0.8, 1.3), (0, 0, 0.65), mat('HW_Stone', '#cfc8bb', 0.8)), box((9.3, 1.0, 0.15), (0, 0, 1.37), mat('HW_Cap', '#8a8478', 0.7))]
o.append(text('HERIOT-WATT UNIVERSITY', 0.45, (0, -0.42, 0.75), mat('HW_Letter', '#1f3b5a', 0.4, 0.6), 0.04))
merge(o, 'hw_sign')
# ---- swan ----
sw = mat('HW_Swan', '#f7f6f2', 0.7); bk = mat('HW_Beak', '#e07a1f', 0.6)
o = []; b_ = sphere(0.5, (0, 0, 0.25), sw, (14, 10)); b_.scale = (0.75, 1.3, 0.55); o.append(b_)
t_ = sphere(0.3, (0, 0.55, 0.45), sw, (10, 8)); t_.scale = (0.7, 1.0, 0.8); o.append(t_)
for k in range(6):
    t = k / 5; o.append(sphere(0.09 - 0.01 * t, (0, -0.35 - 0.12 * math.sin(t * 2.5), 0.45 + 0.7 * t), sw, (8, 6)))
o.append(sphere(0.12, (0, -0.42, 1.2), sw, (10, 8))); o.append(cyl(0.035, 0.22, (0, -0.55, 1.18), bk, 8, rot=(math.pi/2, 0, 0)))
merge(o, 'hw_swan')

# ---- half-timbered gable dormer (front faces -Y; 3.2 m wide, sits on the eaves) ----
ren = mat('DN_Render', '#efe6d4', 0.85); tim = mat('DN_Timber', '#2b211b', 0.7)
o = []; GW2, GH2 = 3.2, 3.0
bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(-GW2/2, 0, 0), (GW2/2, 0, 0), (0, 0, GH2)]]; bm.faces.new(vs); g = obj(bm, ren); o.append(g)
o.append(box((GW2, 2.2, 1.0), (0, 1.1, -0.5), ren))
for x in (-1.2, 0, 1.2): o.append(box((0.14, 0.08, 0.95 if x else 1.0), (x, -0.05, -0.5), tim))
o.append(box((GW2, 0.08, 0.14), (0, -0.05, 0.0), tim)); o.append(box((GW2, 0.08, 0.14), (0, -0.05, -0.98), tim))
for sx in (-1, 1):
    r_ = box((0.16, 0.1, math.hypot(GW2/2, GH2) + 0.1), (sx * GW2/4, -0.06, GH2/2), tim); r_.rotation_euler = (0, -sx * math.atan2(GW2/2, GH2), 0); o.append(r_)
    k_ = box((0.12, 0.08, 1.4), (sx * 0.55, -0.05, 0.75), tim); k_.rotation_euler = (0, sx * 0.6, 0); o.append(k_)
o.append(box((0.8, 0.1, 0.9), (0, -0.07, -0.5), mat('DN_Win2', '#2a3036', 0.15, 0.3, emit='#ffcf8a', es=0.6)))
for sx in (-1, 1):
    rf = box((math.hypot(GW2/2, GH2) + 0.4, 2.8, 0.14), (sx * GW2/4, 1.2, GH2/2 + 0.05), mat('DN_RoofRed', '#7c4231', 0.8)); rf.rotation_euler = (0, sx * math.atan2(GH2, GW2/2), 0); o.append(rf)
merge(o, 'dn_dormer')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'dean_set.glb'), export_format='GLB', export_apply=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1000; sc.render.resolution_y = 650
w = bpy.data.worlds.new('w'); sc.world = w; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.7, 0.72, 0.76, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); col.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam
for n, loc in (('dn_crowstep', (8, 0, 0)), ('dn_bridge', (0, -14, 0)), ('dn_stair', (-7, -3, 0)), ('dn_mill', (-4, -8, 0)), ('hw_sign', (14, -10, 0)), ('hw_swan', (4, -9, 0)), ('dn_dormer', (-12, -6, 2))): bpy.data.objects[n].location = loc
cam.location = (12, -42, 12); d = Vector((2, -6, 7)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 30
sc.render.filepath = os.path.join(OUT, 'prev_dean.png'); bpy.ops.render.render(write_still=True)
print('DONE', os.path.getsize(os.path.join(OUT, 'dean_set.glb')))
