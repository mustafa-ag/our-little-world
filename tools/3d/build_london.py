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


def pyramid(sx, sy, hh, loc, m, rot45=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=1, radius2=0, depth=1)
    for v in bm.verts:
        x, y, z = v.co; c, s = (math.cos(math.pi/4), math.sin(math.pi/4)) if rot45 else (1, 0)
        v.co = Vector(((x*c - y*s) * sx / 1.4142, (x*s + y*c) * sy / 1.4142, (z + 0.5) * hh))
    o = obj(bm, m); o.location = loc; return o
stone = mat('LN_Stone', '#cdb88c', 0.75); stone2 = mat('LN_StoneDark', '#a99268', 0.8); gold = mat('LN_Gold', '#c9a45c', 0.3, 0.9)
slate = mat('LN_Slate', '#2f3a40', 0.5, 0.3); dial = mat('LN_Dial', '#f3ecd8', 0.4, emit='#ffe6b0', es=1.0); black = mat('LN_Black', '#151515', 0.4, 0.4)
shade = mat('LN_Shade', '#3a332a', 0.9); red = mat('LN_Red', '#c4161c', 0.35, 0.1); glassd = mat('LN_GlassDark', '#1d2328', 0.1, 0.3)
white = mat('LN_White', '#f2f2ee', 0.5); lampm = mat('LN_Lamp', '#fff3d6', 0.3, emit='#ffd9a0', es=6); green = mat('LN_Green', '#2f4a3a', 0.5, 0.4)
tyre = mat('LN_Tyre', '#1a1a1a', 0.8); yel = mat('LN_Taxi', '#f2c230', 0.4, emit='#ffcf40', es=2)
def ribs(o, w, z0, z1, y, n, m=stone2, depth=0.35):
    for k in range(n): o.append(box((0.28, depth, z1 - z0), (-w/2 + (k + 0.5) * w / n, y, (z0 + z1) / 2), m))
def faces4(fn):
    for a in range(4): fn(a)
# ---------- Elizabeth Tower (Big Ben), 96 m ----------
o = []; W = 12.0
o.append(box((W, W, 56), (0, 0, 28), stone)); o.append(box((W + 0.8, W + 0.8, 1.2), (0, 0, 0.6), stone2))
for z in range(6, 56, 6): o.append(box((W + 0.3, W + 0.3, 0.35), (0, 0, z), stone2))
for a in range(4):
    for k in range(9):
        x = -W/2 + (k + 0.5) * W / 9; r = box((0.25, 0.3, 54), (x, -W/2 - 0.12, 29), stone2); r.rotation_euler = (0, 0, a * math.pi / 2)
        r.location = Vector((x * math.cos(a*math.pi/2) - (-W/2 - 0.12) * math.sin(a*math.pi/2), x * math.sin(a*math.pi/2) + (-W/2 - 0.12) * math.cos(a*math.pi/2), 29)); o.append(r)
    for k in range(4):
        x = -4.5 + k * 3; wd = box((1.1, 0.2, 2.6), (0, 0, 0), shade)
        for z in (14, 26, 38, 48):
            ww = wd.copy(); ww.data = wd.data; col.objects.link(ww); c, s = math.cos(a*math.pi/2), math.sin(a*math.pi/2); yy = -W/2 - 0.05
            ww.location = Vector((x*c - yy*s, x*s + yy*c, z)); ww.rotation_euler = (0, 0, a*math.pi/2); o.append(ww)
        bpy.data.objects.remove(wd)
# clock stage
o.append(box((W + 1.6, W + 1.6, 12), (0, 0, 62), stone))
for a in range(4):
    c, s = math.cos(a*math.pi/2), math.sin(a*math.pi/2); yy = -(W + 1.6)/2 - 0.05
    pos = lambda x, z, d=0: Vector((x*c - (yy - d)*s, x*s + (yy - d)*c, z))
    fr = box((10.4, 0.4, 10.4), (0, 0, 0), gold); fr.location = pos(0, 62.3, 0.1); fr.rotation_euler = (0, 0, a*math.pi/2); o.append(fr)
    dl = cyl(3.5, 0.3, (0, 0, 0), dial, 48, rot=(math.pi/2, 0, 0)); dl.location = pos(0, 62.3, 0.3); dl.rotation_euler = (math.pi/2, 0, a*math.pi/2); o.append(dl)
    rg = cyl(3.62, 0.25, (0, 0, 0), black, 48, rot=(math.pi/2, 0, 0)); rg.location = pos(0, 62.3, 0.22); rg.rotation_euler = (math.pi/2, 0, a*math.pi/2); o.append(rg)
    for hh, ln, ang in ((0.22, 2.2, 0.6), (0.14, 3.0, -1.9)):
        hd = box((hh, 0.12, ln), (0, 0, 0), black); hd.rotation_euler = (0, ang, a*math.pi/2)
        hd.location = pos(math.sin(ang) * ln / 2 * -1 * 0 + 0, 62.3, 0.52); o.append(hd)
    for k in range(12):
        t = k / 12 * 2 * math.pi; tk = box((0.16, 0.1, 0.5), (0, 0, 0), black); tk.location = pos(math.sin(t) * 3.05, 62.3 + math.cos(t) * 3.05, 0.5); tk.rotation_euler = (0, -t, a*math.pi/2); o.append(tk)
    for x in (-5.6, 5.6): pn = box((0.9, 0.9, 13), (0, 0, 0), stone2); pn.location = pos(x, 62.5, -0.2); o.append(pn)
# belfry with arcade
o.append(box((W + 0.6, W + 0.6, 8), (0, 0, 72), shade)); o.append(box((W + 1.8, W + 1.8, 0.8), (0, 0, 68.4), gold))
for a in range(4):
    c, s = math.cos(a*math.pi/2), math.sin(a*math.pi/2); yy = -(W + 0.6)/2 - 0.1
    for k in range(6):
        x = -5.5 + k * 2.2; cl = box((0.4, 0.4, 7.5), (0, 0, 0), stone); cl.location = Vector((x*c - yy*s, x*s + yy*c, 72)); o.append(cl)
o.append(box((W + 1.4, W + 1.4, 1.0), (0, 0, 76.4), stone2))
o.append(pyramid(W + 1.2, W + 1.2, 14, (0, 0, 76.9), slate, rot45=True))
for sx in (-1, 1):
    for sy in (-1, 1):
        o.append(cyl(0.6, 6, (sx * (W/2 + 0.2), sy * (W/2 + 0.2), 80), stone, 8)); o.append(cyl(0.65, 3.5, (sx * (W/2 + 0.2), sy * (W/2 + 0.2), 84.7), gold, 8, r2=0.02))
o.append(box((3.2, 3.2, 4), (0, 0, 90), gold)); o.append(cyl(1.6, 4.5, (0, 0, 94.2), slate, 8, r2=0.1)); o.append(cyl(0.12, 3, (0, 0, 97.5), gold, 8))
merge(o, 'bigben')
# ---------- Victoria Tower, 98 m ----------
o = []; V = 22.0
o.append(box((V, V, 86), (0, 0, 43), stone)); o.append(box((V + 0.8, V + 0.8, 1.2), (0, 0, 0.6), stone2))
for z in range(8, 86, 8): o.append(box((V + 0.4, V + 0.4, 0.4), (0, 0, z), stone2))
for sx in (-1, 1):
    for sy in (-1, 1):
        o.append(cyl(2.4, 92, (sx * V/2, sy * V/2, 46), stone, 8)); o.append(cyl(2.5, 7, (sx * V/2, sy * V/2, 95.5), stone2, 8, r2=0.05))
for a in range(4):
    c, s = math.cos(a*math.pi/2), math.sin(a*math.pi/2); yy = -V/2 - 0.05
    for k in range(5):
        x = -7 + k * 3.5
        for z in (20, 36, 52, 68):
            wn = box((1.4, 0.2, 9), (0, 0, 0), shade); wn.location = Vector((x*c - yy*s, x*s + yy*c, z)); wn.rotation_euler = (0, 0, a*math.pi/2); o.append(wn)
o.append(box((V + 1.2, V + 1.2, 2.5), (0, 0, 87.2), stone2))
for a in range(4):
    for k in range(9):
        x = -V/2 + 1.2 + k * (V - 2.4) / 8; c, s = math.cos(a*math.pi/2), math.sin(a*math.pi/2); yy = -V/2 - 0.3
        p = cyl(0.35, 3.5, (0, 0, 0), stone, 6, r2=0.05); p.location = Vector((x*c - yy*s, x*s + yy*c, 90.2)); o.append(p)
o.append(cyl(0.15, 12, (0, 0, 94), black, 8))
merge(o, 'victoria')
# ---------- gothic pinnacle (for palace rooflines) ----------
merge([cyl(0.38, 1.6, (0, 0, 0.8), stone, 6), cyl(0.42, 2.4, (0, 0, 2.8), stone2, 6, r2=0.03)], 'pinnacle')
# ---------- red phone box ----------
o = [box((1.0, 1.0, 2.35), (0, 0, 1.175), red), box((1.12, 1.12, 0.16), (0, 0, 0.08), red), box((1.06, 1.06, 0.18), (0, 0, 2.44), red)]
o.append(cyl(0.6, 0.25, (0, 0, 2.62), red, 16, rot=(0, 0, 0)))
for a in range(4):
    c, s = math.cos(a*math.pi/2), math.sin(a*math.pi/2)
    gw = box((0.72, 0.06, 1.55), (0, 0, 0), glassd); gw.location = Vector((0.52*s*0, 0, 1.2)); gw.location = Vector((-(-0.51)*s, (-0.51)*c, 1.2)); gw.rotation_euler = (0, 0, a*math.pi/2); o.append(gw)
    for zz in (0.75, 1.0, 1.25, 1.5, 1.75):
        bar = box((0.74, 0.08, 0.04), (0, 0, 0), red); bar.location = Vector((0.53*s, -0.53*c, zz)); bar.rotation_euler = (0, 0, a*math.pi/2); o.append(bar)
    sg = box((0.7, 0.05, 0.16), (0, 0, 0), white); sg.location = Vector((0.535*s, -0.535*c, 2.22)); sg.rotation_euler = (0, 0, a*math.pi/2); o.append(sg)
merge(o, 'phonebox')
# ---------- red double-decker bus (front faces -Y) ----------
o = []; BL, BW = 11.2, 2.55
o.append(box((BW, BL, 2.0), (0, 0, 1.45), red, 0.1)); o.append(box((BW, BL - 0.2, 1.9), (0, 0.1, 3.35), red, 0.12))
o.append(box((BW + 0.02, BL - 1.4, 0.9), (0, 0.5, 1.75), glassd)); o.append(box((BW + 0.02, BL - 0.6, 0.95), (0, 0.2, 3.55), glassd))
o.append(box((BW - 0.3, 0.05, 1.0), (0, -BL/2 - 0.01, 1.8), glassd)); o.append(box((BW - 0.3, 0.05, 1.0), (0, -BL/2 + 0.1, 3.6), glassd))
o.append(box((BW - 0.6, 0.06, 0.28), (0, -BL/2 - 0.03, 4.25), mat('LN_Dest', '#1c1c1c', 0.3, emit='#ffb020', es=2.5)))
o.append(box((BW + 0.04, BL + 0.04, 0.12), (0, 0, 2.5), mat('LN_Band', '#e8e2d2', 0.6)))
for y in (-BL/2 + 2.0, BL/2 - 2.2):
    for x in (-BW/2, BW/2): o.append(cyl(0.5, 0.36, (x, y, 0.5), tyre, 20, rot=(0, math.pi/2, 0)))
for x in (-0.9, 0.9): o.append(box((0.3, 0.05, 0.18), (x, -BL/2 - 0.03, 0.85), lampm))
merge(o, 'bus')
# ---------- black cab (front faces -Y) ----------
o = []; CL, CW = 4.6, 1.85
o.append(box((CW, CL, 0.85), (0, 0, 0.75), black, 0.12)); o.append(box((CW - 0.15, CL - 1.7, 0.75), (0, 0.25, 1.5), black, 0.12))
o.append(box((CW - 0.1, CL - 1.8, 0.55), (0, 0.25, 1.5), glassd)); o.append(box((0.7, 0.25, 0.18), (0, -0.3, 1.97), yel))
for y in (-CL/2 + 0.8, CL/2 - 0.8):
    for x in (-CW/2, CW/2): o.append(cyl(0.34, 0.24, (x, y, 0.34), tyre, 16, rot=(0, math.pi/2, 0)))
for x in (-0.6, 0.6): o.append(cyl(0.12, 0.05, (x, -CL/2 - 0.01, 0.85), lampm, 12, rot=(math.pi/2, 0, 0)))
merge(o, 'cab')
# ---------- Victorian street lamp ----------
o = [cyl(0.16, 0.5, (0, 0, 0.25), green, 8), cyl(0.07, 3.6, (0, 0, 2.2), green, 8), box((0.5, 0.5, 0.65), (0, 0, 4.35), lampm), cyl(0.38, 0.3, (0, 0, 4.82), green, 4, r2=0.05), box((0.6, 0.06, 0.06), (0, 0, 3.7), green)]
merge(o, 'vlamp')
# ---------- Soho Square gardener's hut (mock-Tudor) ----------
o = []; tim = mat('LN_Timber', '#2a211b', 0.7); ren = mat('LN_Render', '#efe8da', 0.85); tile = mat('LN_Tile', '#5b3a2c', 0.8)
o.append(box((4.2, 4.2, 3.2), (0, 0, 1.6), ren))
for a in range(4):
    c, s = math.cos(a*math.pi/2), math.sin(a*math.pi/2)
    for x in (-2.0, -0.7, 0.7, 2.0):
        t = box((0.16, 0.1, 3.2), (0, 0, 0), tim); t.location = Vector((x*c + 2.12*s, x*s - 2.12*c, 1.6)); t.rotation_euler = (0, 0, a*math.pi/2); o.append(t)
    for z in (0.2, 1.6, 3.1):
        t = box((4.3, 0.1, 0.16), (0, 0, 0), tim); t.location = Vector((2.12*s, -2.12*c, z)); t.rotation_euler = (0, 0, a*math.pi/2); o.append(t)
o.append(pyramid(5.2, 5.2, 3.6, (0, 0, 3.2), tile, rot45=True)); o.append(cyl(0.3, 2.0, (1.0, 1.0, 6.0), mat('LN_Brick', '#8a4a32', 0.8), 8))
o.append(box((1.0, 0.12, 2.1), (0, -2.15, 1.05), tim))
merge(o, 'hut')

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'london_set.glb'), export_format='GLB', export_apply=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1100; sc.render.resolution_y = 700
w = bpy.data.worlds.new('w'); sc.world = w; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.7, 0.72, 0.78, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); col.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam
bpy.data.objects['victoria'].location.x = 40
for n, x in (('phonebox', -14), ('bus', -24), ('cab', -18), ('vlamp', -11), ('hut', 18), ('pinnacle', 12)): bpy.data.objects[n].location = (x, -18, 0)
cam.location = (8, -120, 40); d = Vector((8, 0, 40)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 40
sc.render.filepath = os.path.join(OUT, 'prev_london.png'); bpy.ops.render.render(write_still=True)
cam.location = (-12, -40, 4); d = Vector((-14, -18, 2)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 35
sc.render.filepath = os.path.join(OUT, 'prev_london2.png'); bpy.ops.render.render(write_still=True)
cam.location = (0, -30, 62); d = Vector((0, 0, 62)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 50
sc.render.filepath = os.path.join(OUT, 'prev_clock.png'); bpy.ops.render.render(write_still=True)
print('DONE', os.path.getsize(os.path.join(OUT, 'london_set.glb')))
