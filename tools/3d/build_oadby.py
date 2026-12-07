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


def hip(sx, sy, hh, loc, m, ridge=0.0):
    bm = bmesh.new(); r = ridge / 2
    vs = [bm.verts.new(p) for p in [(-sx/2, -sy/2, 0), (sx/2, -sy/2, 0), (sx/2, sy/2, 0), (-sx/2, sy/2, 0), (-r, 0, hh), (r, 0, hh)]]
    for f in [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)]: bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj(bm, m); o.location = loc; return o
def gableX(w, d, hh, loc, m):  # ridge along X (gable ends left/right)
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0), (-w/2, 0, hh), (w/2, 0, hh)]]
    for f in [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)]: bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj(bm, m); o.location = loc; return o
def gableY(w, d, hh, loc, m):  # ridge along Y (gable faces front)
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(-w/2, -d/2, 0), (w/2, -d/2, 0), (0, -d/2, hh), (-w/2, d/2, 0), (w/2, d/2, 0), (0, d/2, hh)]]
    for f in [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)]: bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj(bm, m); o.location = loc; return o
brick = mat('OD_Brick', '#ffffff', 0.85); brick2 = mat('OD_BrickDark', '#6e3a2c', 0.85); render = mat('OD_Render', '#ffffff', 0.9)
tile = mat('OD_Tile', '#6a3f31', 0.75); white = mat('OD_White', '#f6f4ee', 0.45); glass = mat('OD_Glass', '#1e2a34', 0.05, 0.6, emit='#ffd8a0', es=0.6)
door = mat('OD_Door', '#ffffff', 0.45); curtain = mat('OD_Curtain', '#e9dcc4', 0.9, emit='#ffcf90', es=0.4)
hedge = mat('OD_Hedge', '#3f6a32', 0.9); lawn = mat('OD_Lawn', '#6f9a4a', 0.95); path = mat('OD_Path', '#b9ae9c', 0.85); lead = mat('OD_Lead', '#4a4f55', 0.5, 0.3)
timber = mat('OD_Timber', '#2a211b', 0.7); pot = mat('OD_Pot', '#a8583c', 0.8)
def window(o, x, y, z, w, hgt, bars=True):
    o.append(box((w, 0.06, hgt), (x, y + 0.02, z), glass))
    for sx in (-1, 1): o.append(box((w * 0.2, 0.03, hgt * 0.92), (x + sx * w * 0.38, y - 0.015, z), curtain))
    t = 0.07
    for zz in (z - hgt/2, z + hgt/2): o.append(box((w + 0.08, 0.1, t), (x, y - 0.03, zz), white))
    for xx in (x - w/2, x + w/2): o.append(box((t, 0.1, hgt), (xx, y - 0.03, z), white))
    if bars:
        o.append(box((0.04, 0.08, hgt), (x, y - 0.04, z), white)); o.append(box((w, 0.08, 0.04), (x, y - 0.04, z + hgt * 0.2), white))
    o.append(box((w + 0.25, 0.18, 0.08), (x, y - 0.08, z - hgt/2 - 0.05), white))
def bay(o, bx, yf, kind, wall):
    if kind == 'square':
        o.append(box((2.5, 0.75, 2.6), (bx, yf - 0.375, 1.3), wall)); window(o, bx, yf - 0.76, 1.55, 2.0, 1.4)
        o.append(box((2.8, 1.0, 0.16), (bx, yf - 0.45, 2.7), lead)); return
    o.append(box((2.7, 0.9, 5.0 if kind != 'low' else 2.6), (bx, yf - 0.45, 2.5 if kind != 'low' else 1.3), wall))
    for z in ((1.5, 4.0) if kind != 'low' else (1.5,)):
        window(o, bx, yf - 0.92, z, 2.0, 1.4)
        for k in (-0.78, 0.78): o.append(box((0.14, 0.62, 1.4), (bx + k * 1.43, yf - 0.62, z), glass))
    if kind == 'gable':
        o.append(gableY(3.0, 1.6, 2.0, (bx, yf - 0.4, 5.5), tile)); o.append(box((1.9, 0.06, 0.8), (bx, yf - 1.18, 6.0), render))
        for k in (-0.6, 0, 0.6): o.append(box((0.1, 0.08, 0.8), (bx + k, yf - 1.2, 6.0), timber))
    elif kind == 'low':
        o.append(box((3.0, 1.2, 0.16), (bx, yf - 0.5, 2.68), lead))
    else:
        o.append(box((3.0, 1.2, 0.18), (bx, yf - 0.5, 5.15), lead))
def porch(o, dx, yf, kind):
    o.append(box((1.0, 0.12, 2.2), (dx, yf - 0.03, 1.1), door)); window(o, dx, yf - 0.06, 2.45, 0.8, 0.3, bars=False)
    if kind == 'flat': o.append(box((1.6, 1.0, 0.12), (dx, yf - 0.5, 2.85), white))
    elif kind == 'gable':
        o.append(gableY(1.8, 1.3, 0.8, (dx, yf - 0.65, 2.7), tile))
        for s in (-1, 1): o.append(box((0.12, 0.12, 2.7), (dx + s * 0.8, yf - 1.2, 1.35), white))
    else:
        o.append(box((1.7, 1.4, 2.6), (dx, yf - 0.7, 1.3), render)); o.append(box((1.05, 0.05, 2.1), (dx, yf - 1.41, 1.05), door)); o.append(box((1.9, 1.6, 0.15), (dx, yf - 0.7, 2.66), lead))
def garden(o, x0, x1, yf, pathx, openfront=False, hedgeOn=True):
    w = x1 - x0; cx = (x0 + x1) / 2
    o.append(box((w, 5.0, 0.05), (cx, yf - 2.5, 0.025), lawn)); o.append(box((1.1, 5.0, 0.07), (pathx, yf - 2.5, 0.035), path))
    gl, gr = pathx - 0.6, pathx + 0.6
    for a, b in ((x0, gl), (gr, x1)):
        if b - a < 0.2: continue
        if openfront:
            for k in range(int((b - a) / 0.16) + 1): o.append(box((0.07, 0.04, 0.85), (a + k * 0.16, yf - 5.0, 0.42), white))
            o.append(box((b - a, 0.05, 0.06), (a + (b - a)/2, yf - 5.0, 0.72), white)); o.append(box((b - a, 0.05, 0.06), (a + (b - a)/2, yf - 5.0, 0.3), white))
        else:
            o.append(box((b - a, 0.3, 0.75), (a + (b - a)/2, yf - 5.0, 0.375), brick2)); o.append(box((b - a + 0.05, 0.36, 0.08), (a + (b - a)/2, yf - 5.0, 0.79), brick))
            if hedgeOn: o.append(box((b - a - 0.2, 0.8, 1.05), (a + (b - a)/2, yf - 4.4, 0.52), hedge))
    if openfront:
        g = box((1.1, 0.05, 0.85), (pathx + 0.55 + 0.02, yf - 5.0 + 0.55, 0.42), white); g.rotation_euler = (0, 0, math.radians(80)); o.append(g)
    else:
        for xx in (gl, gr): o.append(box((0.35, 0.35, 1.0), (xx, yf - 5.0, 0.5), brick2))
UW, D, EAV = 6.7, 9.0, 5.6
def semi(name, wall_upper, bays, porches, openleft=False):
    o = []
    o.append(box((UW * 2, D, EAV), (0, 0, EAV/2), render if wall_upper == 'render' else brick))
    if wall_upper == 'render': o.append(box((UW * 2 + 0.02, D + 0.02, 2.6), (0, 0, 1.3), brick))
    if wall_upper == 'tile': o.append(box((UW * 2 + 0.04, D + 0.04, 2.4), (0, 0, EAV - 1.3), mat('OD_Hung', '#8a4636', 0.8)))
    o.append(box((UW * 2 + 0.1, D + 0.1, 0.3), (0, 0, 0.15), brick2)); o.append(box((UW * 2 + 0.5, D + 0.5, 0.12), (0, 0, EAV + 0.05), white))
    o.append(hip(UW * 2 + 0.6, D + 0.6, 3.6, (0, 0, EAV + 0.1), tile, ridge=UW * 2 - D + 1))
    o.append(box((0.9, 2.2, 1.6), (0, 0.6, EAV + 3.2), brick)); o.append(box((1.0, 2.3, 0.14), (0, 0.6, EAV + 4.05), brick2))
    for k in (-0.5, 0.0, 0.5): o.append(cyl(0.12, 0.45, (0, 0.6 + k * 1.2, EAV + 4.3), pot, 8))
    yf = -D/2
    for sx, bk, pk in ((-1, bays[0], porches[0]), (1, bays[1], porches[1])):
        bx, dx = sx * (UW - 1.75), sx * 1.25
        bay(o, bx, yf, bk, render if wall_upper == 'render' and bk != 'square' else brick); porch(o, dx, yf, pk)
        window(o, dx, yf - 0.02, 4.0, 1.1, 1.2)
        if bk == 'square': window(o, bx, yf - 0.02, 4.0, 1.9, 1.3)
        x0, x1 = (-UW, 0) if sx < 0 else (0, UW)
        garden(o, x0, x1, yf, dx, openfront=(openleft and sx < 0))
        o.append(box((0.3, 5.0, 0.75), (sx * UW, yf - 2.5, 0.375), brick2))
        for z in (1.5, 4.0): window(o, sx * 3.2, D/2 + 0.05, z, 1.3, 1.2)
    merge(o, name)
semi('semi_a', 'brick', ('canted', 'canted'), ('flat', 'flat'))
semi('semi_b', 'render', ('canted', 'canted'), ('flat', 'gable'))
semi('semi_c', 'brick', ('gable', 'gable'), ('gable', 'gable'))
semi('semi_d', 'tile', ('square', 'square'), ('arch', 'arch'))
semi('semi_e', 'render', ('gable', 'gable'), ('arch', 'flat'))
semi('chloe_house', 'render', ('canted', 'canted'), ('gable', 'flat'), openleft=True)
# ---------- detached house with garage ----------
o = []; W2 = 9.0
o.append(box((W2, D, EAV), (0, 0, EAV/2), brick)); o.append(box((W2 + 0.1, D + 0.1, 0.3), (0, 0, 0.15), brick2)); o.append(box((W2 + 0.5, D + 0.5, 0.12), (0, 0, EAV + 0.05), white))
o.append(hip(W2 + 0.6, D + 0.6, 3.4, (0, 0, EAV + 0.1), tile, ridge=0.6))
o.append(box((0.9, 1.0, 1.8), (W2/2 - 1.2, 1.5, EAV + 2.8), brick))
bay(o, -2.6, -D/2, 'canted', brick); porch(o, 1.2, -D/2, 'gable'); window(o, 1.2, -D/2 - 0.02, 4.0, 1.2, 1.2); window(o, 3.4, -D/2 - 0.02, 1.6, 1.3, 1.3); window(o, 3.4, -D/2 - 0.02, 4.0, 1.3, 1.2)
o.append(box((3.2, 6.0, 2.8), (W2/2 + 1.6, 1.0, 1.4), brick)); o.append(box((2.6, 0.08, 2.2), (W2/2 + 1.6, -2.02, 1.1), door)); o.append(box((3.4, 6.2, 0.14), (W2/2 + 1.6, 1.0, 2.85), lead))
o.append(box((3.0, 5.4, 0.06), (W2/2 + 1.6, -D/2 - 2.4, 0.03), path))
garden(o, -W2/2, W2/2 - 0.2, -D/2, 1.2)
for z in (1.5, 4.0): window(o, -1.5, D/2 + 0.05, z, 1.5, 1.2)
merge(o, 'det')
# ---------- terrace of four ----------
o = []; TW = 5.2; N = 4; L = TW * N
o.append(box((L, 8.5, 5.4), (0, 0, 2.7), brick)); o.append(box((L + 0.1, 8.6, 0.3), (0, 0, 0.15), brick2))
o.append(gableX(L + 0.3, 9.0, 3.0, (0, 0, 5.4), tile))
for k in range(N + 1): o.append(box((0.6, 1.0, 1.4), (-L/2 + k * TW, 0, 8.2), brick)) if k % 2 == 0 else None
for k in range(N):
    x = -L/2 + TW * (k + 0.5); sx = -1 if k % 2 == 0 else 1
    bay(o, x + sx * 1.0, -4.25, 'low', brick); porch(o, x - sx * 1.5, -4.25, 'flat' if k % 2 else 'arch')
    window(o, x + sx * 1.0, -4.27, 4.0, 1.6, 1.2); window(o, x - sx * 1.5, -4.27, 4.0, 0.9, 1.1)
    garden(o, -L/2 + TW * k, -L/2 + TW * (k + 1), -4.25, x - sx * 1.5, hedgeOn=(k % 2 == 0))
    for z in (1.5, 4.0): window(o, x, 4.3, z, 1.2, 1.1)
merge(o, 'terr')
# ---------- garden clutter ----------
bins = [mat('OD_BinG', '#2f5a34', 0.6), mat('OD_BinK', '#222222', 0.6), mat('OD_BinB', '#2c4a8e', 0.6)]
o = []
for k, m in enumerate(bins): o.append(box((0.58, 0.72, 1.0), (k * 0.66, 0, 0.5), m)); o.append(box((0.6, 0.76, 0.06), (k * 0.66, 0.02, 1.02), m))
merge(o, 'bins')
o = [cyl(0.33, 0.04, (-0.5, 0, 0.35), lead, 16, rot=(0, math.pi/2, 0)), cyl(0.33, 0.04, (0.5, 0, 0.35), lead, 16, rot=(0, math.pi/2, 0))]
for a, b in (((-0.5, 0.35), (0, 0.75)), ((0, 0.75), (0.5, 0.35)), ((-0.5, 0.35), (0.05, 0.35)), ((0.05, 0.35), (0, 0.75))):
    d = Vector((b[0] - a[0], 0, b[1] - a[1])); c = cyl(0.025, d.length, ((a[0] + b[0])/2, 0, (a[1] + b[1])/2), mat('OD_Bike', '#b8202a', 0.4, 0.5), 6); c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.append(c)
o.append(box((0.2, 0.08, 0.04), (-0.05, 0, 0.82), lead)); o.append(box((0.4, 0.04, 0.04), (0.45, 0, 0.92), lead))
merge(o, 'bike')
fl = [mat('OD_Fl1', '#e85a7a', 0.7), mat('OD_Fl2', '#f2d24a', 0.7), mat('OD_Fl3', '#b07ae0', 0.7), mat('OD_Fl4', '#ffffff', 0.7)]
o = [box((3.0, 0.9, 0.12), (0, 0, 0.06), mat('OD_Soil', '#4a3524', 0.95))]
for k in range(14): o.append(sphere(0.22, (-1.35 + k * 0.21, 0.18 * math.sin(k * 2.1), 0.25), hedge, (6, 5))); o.append(sphere(0.09, (-1.35 + k * 0.21, 0.18 * math.sin(k * 2.1) - 0.12, 0.42), fl[k % 4], (6, 5)))
merge(o, 'bed')
merge([box((3.0, 5.0, 0.06), (0, 0, 0.04), path)], 'drive')
# ---------- tea set, spire (as before) ----------
iron = mat('OD_Iron', '#f0eee8', 0.4, 0.4); china = mat('OD_China', '#fbfaf6', 0.25); blue = mat('OD_ChinaBlue', '#3f6fb2', 0.3)
cake = mat('OD_Cake', '#f2c6d2', 0.6); sponge = mat('OD_Sponge', '#e9c98f', 0.7); rose = mat('OD_Rose', '#d8406a', 0.7); rose2 = mat('OD_Rose2', '#f2a6b8', 0.7)
lamp = mat('OD_Lamp', '#fff1d6', 0.3, emit='#ffcf8a', es=6)
o = []
o.append(cyl(0.55, 0.04, (0, 0, 0.74), iron, 24)); o.append(cyl(0.05, 0.72, (0, 0, 0.37), iron, 8)); o.append(cyl(0.3, 0.03, (0, 0, 0.02), iron, 16))
o.append(cyl(0.53, 0.01, (0, 0, 0.765), mat('OD_Cloth', '#f6e6ea', 0.8), 24))
o.append(sphere(0.12, (0.05, 0.05, 0.88), china, (14, 10))); o.append(cyl(0.05, 0.05, (0.05, 0.05, 1.0), blue, 10))
sp = cyl(0.025, 0.16, (0.19, 0.05, 0.9), china, 8); sp.rotation_euler = (0, math.radians(55), 0); o.append(sp)
o.append(cyl(0.11, 0.02, (0.05, 0.05, 0.79), blue, 16))
for a in (2.2, 3.9):
    x, y = 0.32 * math.cos(a), 0.32 * math.sin(a)
    o.append(cyl(0.075, 0.012, (x, y, 0.775), china, 16)); o.append(cyl(0.04, 0.06, (x, y, 0.81), china, 12, r2=0.045)); o.append(cyl(0.041, 0.005, (x, y, 0.838), mat('OD_Tea', '#7a4a22', 0.2), 12))
o.append(cyl(0.015, 0.36, (-0.22, -0.18, 0.95), mat('OD_Gold', '#c9a45c', 0.3, 0.9), 8))
for z, r in ((0.8, 0.16), (0.93, 0.12), (1.05, 0.09)):
    o.append(cyl(r, 0.01, (-0.22, -0.18, z), china, 16)); o.append(cyl(r * 0.5, 0.04, (-0.22, -0.18, z + 0.03), cake if z > 0.9 else sponge, 10))
for a in (0.4, 3.5):
    cx, cy = 0.9 * math.cos(a), 0.9 * math.sin(a)
    o.append(cyl(0.24, 0.04, (cx, cy, 0.45), iron, 16))
    bk = box((0.42, 0.04, 0.5), (cx + 0.22 * math.cos(a), cy + 0.22 * math.sin(a), 0.72), iron); bk.rotation_euler = (0, 0, a + math.pi/2); o.append(bk)
    for k in range(4): o.append(cyl(0.015, 0.45, (cx + 0.17 * math.cos(k * 1.57), cy + 0.17 * math.sin(k * 1.57), 0.22), iron, 6))
for x in (-2.0, 2.0): o.append(cyl(0.04, 2.4, (x, 1.0, 1.2), mat('OD_Post', '#6a4a32', 0.7), 8)); o.append(sphere(0.07, (x, 1.0, 2.42), lamp, (8, 6)))
cols = [mat('OD_F1', '#e85a7a', 0.7), mat('OD_F2', '#f2d24a', 0.7), mat('OD_F3', '#5ab0e0', 0.7), mat('OD_F4', '#7ccf7a', 0.7)]
for k in range(10):
    t = k / 9; x = -1.9 + 3.8 * t; z = 2.3 - 0.3 * math.sin(math.pi * t)
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(x - 0.14, 1.0, z), (x + 0.14, 1.0, z), (x, 1.0, z - 0.3)]]; bm.faces.new(vs); o.append(obj(bm, cols[k % 4]))
    if k % 2 == 0: o.append(sphere(0.04, (x + 0.19, 1.02, z + 0.02), lamp, (6, 5)))
for k in range(5):
    x = -1.6 + k * 0.8; o.append(sphere(0.3, (x, 1.5, 0.35), hedge, (8, 6)))
    for j in range(3): o.append(sphere(0.08, (x + 0.18 * math.cos(j * 2 + k), 1.3, 0.45 + 0.1 * j), rose if (j + k) % 2 else rose2, (6, 5)))
merge(o, 'tea')
st = mat('OD_Stone', '#b9aa8c', 0.85); st2 = mat('OD_StoneDark', '#9a8b70', 0.85)
o = [box((6.5, 6.5, 17), (0, 0, 8.5), st)]
for z in (5.5, 11.0, 16.6): o.append(box((6.8, 6.8, 0.35), (0, 0, z), st2))
for a in range(4):
    c, s = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
    for z, hh in ((8, 2.4), (14, 1.8)):
        w = box((0.8, 0.2, hh), (0, 0, 0), mat('OD_Louvre', '#2c2a26', 0.9)); w.location = Vector((3.3 * s, -3.3 * c, z)); w.rotation_euler = (0, 0, a * math.pi / 2); o.append(w)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=3.4, radius2=0.05, depth=24)
for v in bm.verts: v.co.z += 12 + 17
o.append(obj(bm, st))
for sx in (-1, 1):
    for sy in (-1, 1): o.append(cyl(0.35, 2.4, (sx * 3.0, sy * 3.0, 18.2), st2, 6, r2=0.05))
o.append(cyl(0.05, 1.6, (0, 0, 41.8), mat('OD_Vane', '#c9a45c', 0.3, 0.9), 6))
merge(o, 'spire')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'oadby_set.glb'), export_format='GLB', export_apply=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1200; sc.render.resolution_y = 650
w = bpy.data.worlds.new('w'); sc.world = w; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.7, 0.74, 0.8, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); col.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam
for n, x in (('semi_a', -32), ('semi_b', -16), ('semi_d', 0), ('chloe_house', 16), ('det', 31), ('terr', 52)): bpy.data.objects[n].location.x = x
bpy.data.objects['tea'].location = (16 - 3.3, -7.2, 0)
cam.location = (10, -70, 12); d = Vector((10, 0, 4)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 28
sc.render.filepath = os.path.join(OUT, 'prev_oadby.png'); bpy.ops.render.render(write_still=True)
cam.location = (14, -22, 3.5); d = Vector((14.5, -5, 2.2)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 30
sc.render.filepath = os.path.join(OUT, 'prev_tea.png'); bpy.ops.render.render(write_still=True)
print('DONE', os.path.getsize(os.path.join(OUT, 'oadby_set.glb')))
