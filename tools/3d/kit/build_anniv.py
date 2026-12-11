# Builds the anniversary kit for Our Little World 3D (run inside Blender 5.x):
#   tiger  - Juju's cat Tiger (black/grey tabby), separate parts the game animates by name
#   haar   - Sir Haar, the grumpy Edinburgh rain cloud (boss), with frown/smile/brows parts
#   kite, umbrella, sail - Kite Beach props
# Everything is built in its own scene ("anniv_kit") so the open file is not touched, then exported to anniv_kit.glb.
# Blender is Z-up and the cat faces -Y; glTF export turns that into Y-up, facing +Z (the game's forward).
import bpy, bmesh, math, os
from mathutils import Vector

OUT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/anniv_kit.glb')

sc = bpy.data.scenes.get('anniv_kit')
if sc:
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    sc = bpy.data.scenes.new('anniv_kit')
win = bpy.context.window
win.scene = sc
col = sc.collection

def mat(name, rgb, rough=.7, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    c = (*[((v / 255) ** 2.2) for v in rgb], 1)
    b.inputs['Base Color'].default_value = c
    b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = c
    return m

M = {
    'fur': mat('tg_fur', (86, 88, 96)), 'stripe': mat('tg_stripe', (28, 28, 32)), 'light': mat('tg_light', (168, 170, 178)),
    'pink': mat('tg_pink', (240, 150, 170)), 'eye': mat('tg_eye', (190, 230, 90), emit=.4), 'pupil': mat('tg_pupil', (10, 10, 12)),
    'white': mat('tg_white', (250, 250, 250)), 'cloud': mat('hr_cloud', (214, 220, 232)), 'cloudD': mat('hr_dark', (130, 140, 160)),
    'gold': mat('hr_gold', (255, 200, 60), .4), 'red': mat('k_red', (255, 79, 94)), 'yel': mat('k_yel', (255, 211, 107)),
    'blue': mat('k_blue', (95, 190, 255)), 'wood': mat('k_wood', (150, 105, 60)), 'glass': mat('k_glass', (215, 235, 245), .2),
    'steel': mat('k_steel', (235, 238, 242), .3),
}

def link(o):
    if o.name not in col.objects:
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    col.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
    return e

def mesh_from_bm(name, bm, material=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    if material:
        me.materials.append(material)
    return o

def smooth(o, sub=1):
    for p in o.data.polygons:
        p.use_smooth = True
    if sub:
        m = o.modifiers.new('sub', 'SUBSURF')
        m.levels = sub
        m.render_levels = sub

def apply_mods(o):
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier=m.name)

def blobs(name, balls, res=.05, material=None):
    """metaball cluster -> mesh. balls: (x,y,z,r) or (x,y,z,r,(sx,sy,sz))"""
    mb = bpy.data.metaballs.new(name + '_mb')
    mb.resolution = res
    mb.render_resolution = res
    for b in balls:
        e = mb.elements.new()
        e.co = Vector(b[:3])
        e.radius = b[3]
        if len(b) > 4:
            e.type = 'ELLIPSOID'
            e.size_x, e.size_y, e.size_z = b[4]
    mo = bpy.data.objects.new(name + '_mbo', mb)
    col.objects.link(mo)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mo.evaluated_get(dg))
    bpy.data.objects.remove(mo, do_unlink=True)
    bpy.data.metaballs.remove(mb)
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    if material:
        me.materials.append(material)
    return o

def prim(kind, name, loc, scale=(1, 1, 1), rot=(0, 0, 0), material=None, **kw):
    bm = bmesh.new()
    if kind == 'sphere':
        bmesh.ops.create_uvsphere(bm, u_segments=kw.get('u', 16), v_segments=kw.get('v', 10), radius=1)
    elif kind == 'cone':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=kw.get('seg', 12), radius1=1, radius2=kw.get('r2', 0), depth=2)
    elif kind == 'cyl':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=kw.get('seg', 12), radius1=1, radius2=1, depth=2)
    elif kind == 'cube':
        bmesh.ops.create_cube(bm, size=2)
    elif kind == 'torus':
        R, r, a = kw.get('R', 1), kw.get('r', .2), kw.get('arc', 2 * math.pi)
        seg, rs = 20, 8
        rings = []
        for i in range(seg + 1):
            t = i / seg * a
            ring = []
            for j in range(rs):
                u = j / rs * 2 * math.pi
                ring.append(bm.verts.new(((R + r * math.cos(u)) * math.cos(t), (R + r * math.cos(u)) * math.sin(t), r * math.sin(u))))
            rings.append(ring)
        for i in range(seg):
            for j in range(rs):
                bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % rs], rings[i][(j + 1) % rs]))
    o = mesh_from_bm(name, bm, material)
    o.location, o.scale, o.rotation_euler = loc, scale, rot
    for p in o.data.polygons:
        p.use_smooth = kind in ('sphere', 'torus')
    return o

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    with bpy.context.temp_override(selected_editable_objects=objs, active_object=objs[0], object=objs[0]):
        bpy.ops.object.join()
    objs[0].name = name
    objs[0].data.name = name
    return objs[0]

def set_origin(o, p):
    """move the object's origin to world point p without moving the geometry"""
    p = Vector(p)
    mw = o.matrix_world.copy()
    local = mw.inverted() @ p
    o.data.transform(__import__('mathutils').Matrix.Translation(-local))
    o.matrix_world = mw @ __import__('mathutils').Matrix.Translation(local)

def bake(o):
    """apply scale/rotation into the mesh (keep location)"""
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    with bpy.context.temp_override(selected_editable_objects=[o], active_object=o, object=o):
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

def paint(o, rule, mname):
    """put faces whose world-space centre passes rule(x,y,z) on material mname"""
    me = o.data
    if M[mname].name not in [m.name for m in me.materials if m]:
        me.materials.append(M[mname])
    idx = [m.name for m in me.materials].index(M[mname].name)
    bpy.context.view_layer.update()
    mw = o.matrix_world
    for p in me.polygons:
        c = mw @ p.center
        if rule(c.x, c.y, c.z):
            p.material_index = idx

# ============================ TIGER ============================
root = empty('tiger')
body = blobs('tg_body', [(0, -.22, .52, .3, (1, 1.15, 1)), (0, .05, .5, .29, (1, 1.2, .95)), (0, .3, .52, .28, (1.05, 1, 1)),
                         (0, -.36, .6, .2), (0, .38, .62, .17)], .035, M['fur'])
# stripes across the back and sides, a pale chest and belly
paint(body, lambda x, y, z: z > .46 and math.sin(y * 19 + 0.4) > .55, 'stripe')
paint(body, lambda x, y, z: (z < .36) or (y < -.36 and z < .62 and abs(x) < .17), 'light')
body.parent = root

# head: skull, cheeks, muzzle (pivot at the neck)
head = empty('tg_head', (0, -.5, .78), root)
skull = blobs('tg_skull', [(0, 0, 0, .23, (1.12, .95, .95)), (-.12, -.06, -.07, .12), (.12, -.06, -.07, .12), (0, -.17, -.08, .1, (1.2, .9, .8))], .03, M['fur'])
skull.location = head.location
paint(skull, lambda x, y, z: z > .84 and abs(x) < .1 and math.sin(x * 60) > .2 and y > -.62, 'stripe')
paint(skull, lambda x, y, z: y < -.62 and z < .74, 'light')
skull.location = head.location
parts = [skull]
for s in (-1, 1):
    e = prim('cone', 'ear', (s * .14, -.47, .99), (.085, .06, .11), (math.radians(-8), math.radians(s * 14), 0), M['fur'], seg=4)
    ei = prim('cone', 'eari', (s * .14, -.49, .985), (.05, .02, .075), (math.radians(-8), math.radians(s * 14), 0), M['pink'], seg=4)
    eye = prim('sphere', 'eye', (s * .09, -.69, .81), (.055, .035, .06), material=M['eye'])
    pu = prim('sphere', 'pupil', (s * .09, -.715, .81), (.014, .012, .05), material=M['pupil'])
    hl = prim('sphere', 'hl', (s * .075, -.722, .835), (.012, .008, .012), material=M['white'])
    parts += [e, ei, eye, pu, hl]
    for k in range(3):
        w = prim('cyl', 'wh', (s * .19, -.7, .71 + k * .025), (.004, .004, .13), (0, math.radians(90 + s * (8 - k * 8)), math.radians(s * 12)), M['white'], seg=4)
        parts.append(w)
parts.append(prim('cone', 'nose', (0, -.745, .755), (.03, .02, .022), (math.radians(180), 0, 0), M['pink'], seg=3))
for o in parts:
    bake(o)
hd = join(parts, 'tg_headmesh')
set_origin(hd, head.location)
hd.parent = head
hd.location = (0, 0, 0)

# legs: pivot at the top, paw at the bottom
for nm, x, y in (('tg_leg_fl', -.15, -.3), ('tg_leg_fr', .15, -.3), ('tg_leg_bl', -.16, .3), ('tg_leg_br', .16, .3)):
    piv = empty(nm, (x, y, .5), root)
    lp = [prim('sphere', 'lt', (0, 0, 0), (.1, .11, .11), material=M['fur']),
          prim('cyl', 'ls', (0, 0, -.2), (.072, .072, .2), material=M['fur'], seg=12),
          prim('sphere', 'lk', (0, 0, -.2), (.078,) * 3, material=M['fur']),
          prim('sphere', 'lp', (0, -.035, -.42), (.085, .11, .055), material=M['light'])]
    for o in lp:
        o.location = Vector(o.location) + piv.location
        bake(o)
    leg = join(lp, nm + 'm')
    for f in leg.data.polygons:
        f.use_smooth = True
    paint(leg, lambda X, Y, Z: Z > .18 and Z < .34 and math.sin(Z * 45) > .55, 'stripe')
    set_origin(leg, piv.location)
    leg.parent = piv
    leg.location = (0, 0, 0)

# tail: three links, each a child of the last, curling up
prev, p = root, Vector((0, .52, .62))
for i in range(3):
    th = math.radians(-60 + i * 22)
    d = Vector((0, -math.sin(th), math.cos(th)))
    piv = empty('tg_tail%d' % (i + 1), tuple(p), prev)
    r = .055 - i * .008
    seg = prim('cyl', 'tg_tailm%d' % (i + 1), (0, 0, 0), (r, r, .1), (th, 0, 0), M['stripe' if i % 2 else 'fur'], seg=10)
    bake(seg)
    seg.location = tuple(d * .1)
    seg.parent = piv
    tip = prim('sphere', 'tg_tipm%d' % (i + 1), tuple(d * .2), (r,) * 3, material=M['stripe' if i >= 1 else 'fur'])
    tip.parent = piv
    prev, p = piv, d * .2

# ============================ SIR HAAR (boss) ============================
haar = empty('haar', (6, 0, 1.5))
cl = blobs('hr_body', [(0, 0, 0, .9), (-.85, .1, -.15, .7), (.85, .05, -.1, .72), (-.45, .2, .55, .62), (.4, .15, .6, .66), (0, .3, .95, .5),
                       (-1.35, .2, -.35, .45), (1.35, .2, -.3, .48), (0, .1, -.45, .75, (1.6, 1, .6))], .09, M['cloud'])
paint(cl, lambda x, y, z: z < -.5, 'cloudD')
cl.parent = haar
for s in (-1, 1):
    ew = prim('sphere', 'hr_eye', (s * .32, -.78, .25), (.2, .08, .24), material=M['white'])
    ep = prim('sphere', 'hr_pupil', (s * .3, -.85, .2), (.08, .04, .1), material=M['pupil'])
    for o in (ew, ep):
        bake(o)
        o.parent = haar
brows = join([prim('cube', 'b', (s * .32, -.84, .55), (.22, .04, .05), (0, math.radians(-s * 24), 0), M['cloudD']) for s in (-1, 1)], 'hr_brows')
brows.parent = haar
fr = prim('torus', 'hr_frown', (0, -.86, -.12), (1, 1, 1), (math.radians(90), 0, 0), M['pupil'], R=.18, r=.035, arc=math.pi)
fr.parent = haar
sm = prim('torus', 'hr_smile', (0, -.86, -.02), (1, 1, 1), (math.radians(90), math.radians(180), 0), M['pupil'], R=.22, r=.035, arc=math.pi)
sm.parent = haar
cr = [prim('cyl', 'c', (0, .1, 1.22), (.32, .32, .1), material=M['gold'], seg=16)]
for i in range(5):
    a = i / 5 * 2 * math.pi
    cr.append(prim('cone', 'c', (math.cos(a) * .27, .1 + math.sin(a) * .27, 1.42), (.08, .08, .12), material=M['gold'], seg=6))
    cr.append(prim('sphere', 'c', (math.cos(a) * .27, .1 + math.sin(a) * .27, 1.56), (.05,) * 3, material=M['red'], u=8, v=6))
for o in cr:
    bake(o)
crown = join(cr, 'hr_crown')
crown.rotation_euler = (0, math.radians(-12), 0)
crown.parent = haar
hail = prim('sphere', 'hr_hail', (0, 0, 0), (.16,) * 3, material=M['white'], u=8, v=6)
hail.location = (4, 0, 0)

# ============================ KITE BEACH PROPS ============================
def tri(name, pts, m):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    bm.faces.new(vs)
    bm.faces.new(list(reversed([bm.verts.new(p) for p in pts])))
    return mesh_from_bm(name, bm, m)

kite = empty('kite', (0, 8, 0))
W, T, B = .55, .6, -1.0
kp = [tri('k1', [(0, 0, T), (-W, 0, 0), (0, 0, 0)], M['red']), tri('k2', [(0, 0, T), (0, 0, 0), (W, 0, 0)], M['yel']),
      tri('k3', [(-W, 0, 0), (0, 0, B), (0, 0, 0)], M['yel']), tri('k4', [(0, 0, 0), (0, 0, B), (W, 0, 0)], M['red']),
      prim('cyl', 'ks1', (0, -.02, (T + B) / 2), (.012, .012, (T - B) / 2), material=M['wood'], seg=5),
      prim('cyl', 'ks2', (0, -.02, 0), (.012, .012, W), (0, math.radians(90), 0), M['wood'], seg=5)]
for i in range(5):
    kp.append(prim('cone', 'kb', (-.07, 0, B - .25 - i * .28), (.07, .02, .06), (0, math.radians(90), 0), M['blue' if i % 2 else 'red'], seg=3))
    kp.append(prim('cone', 'kb', (.07, 0, B - .25 - i * .28), (.07, .02, .06), (0, math.radians(-90), 0), M['blue' if i % 2 else 'red'], seg=3))
for o in kp:
    bake(o)
km = join(kp, 'kite_m')
km.location = (0, 0, 0)
km.parent = kite

umb = empty('umbrella', (3, 8, 0))
up = [prim('cyl', 'pole', (0, 0, 1.1), (.035, .035, 1.1), material=M['steel'], seg=8)]
for i in range(8):
    a0, a1 = i / 8 * 2 * math.pi, (i + 1) / 8 * 2 * math.pi
    up.append(tri('u', [(0, 0, 2.45), (math.cos(a0) * 1.4, math.sin(a0) * 1.4, 1.95), (math.cos(a1) * 1.4, math.sin(a1) * 1.4, 1.95)], M['red' if i % 2 else 'white']))
for o in up:
    bake(o)
um = join(up, 'umbrella_m')
um.location = (0, 0, 0)
um.parent = umb

# the sail-shaped hotel you see from Kite Beach: a white sail on a slim spine, about 60 m tall at scale 1
sail = empty('sail', (-6, 8, 0))
bm = bmesh.new()
H, N = 60, 24
prof = [(math.sin(i / N * math.pi * .92) * 17 * (1 - i / N * .25), i / N * H) for i in range(N + 1)]
for side in (0, 1):
    pass
rows = []
for (r, h) in prof:
    row = []
    for j in range(9):
        a = j / 8
        row.append(bm.verts.new((r * a, (math.sin(a * math.pi) * r * .18), h)))
    rows.append(row)
for i in range(N):
    for j in range(8):
        bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
sm_ = mesh_from_bm('sail_m', bm, M['steel'])
sm_.modifiers.new('solid', 'SOLIDIFY').thickness = .6
apply_mods(sm_)
spine = prim('cyl', 'spine', (0, 0, H / 2 + 2), (.9, .9, H / 2 + 2), material=M['steel'], seg=8)
mast = prim('cone', 'mast', (0, 0, H + 9), (.35, .35, 5), material=M['steel'], seg=6)
glass = prim('cube', 'glass', (6, -1, H * .45), (5.5, .3, H * .4), material=M['glass'])
for o in (spine, mast, glass):
    bake(o)
sl = join([sm_, spine, mast, glass], 'sail_body')
sl.parent = sail

# ============================ EXPORT ============================
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for o in col.objects:
    o.select_set(True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                          export_materials='EXPORT', export_animations=False)
result = {'out': OUT, 'bytes': os.path.getsize(OUT), 'objects': len(col.objects),
          'tris': sum(len(o.data.polygons) for o in col.objects if o.type == 'MESH')}
