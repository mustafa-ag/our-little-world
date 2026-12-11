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
# a chibi, long-haired grey cat who stands on two legs: big round fluffy head, big shiny eyes, pink cheeks,
# a fluffy chest ruff and a plume of a tail. ~0.95 m tall. Parts: tg_body, tg_head, tg_arm_l/r, tg_leg_l/r, tg_tail1..3
from mathutils import Quaternion
M['fur'] = mat('tg_fur', (150, 155, 166), .9)
M['furD'] = mat('tg_furD', (104, 109, 122), .9)
M['light'] = mat('tg_light', (226, 229, 236), .9)
M['blush'] = mat('tg_blush', (255, 150, 170), .9)
M['eye'] = mat('tg_eye', (24, 26, 34), .15)
M['iris'] = mat('tg_iris', (120, 170, 120), .2)
M['nose'] = mat('tg_nose', (240, 140, 160), .5)

def fluff(cx, cy, cz, rx, ry, rz, n, tr, el=1.9, seed=1, zmin=-9, skip=None, inset=.78, keep=None):
    """metaball tufts spread over an ellipsoid, each stretched outwards: a fluffy, long-haired silhouette"""
    out = []
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        y = 1 - (i + .5) / n * 2
        r = math.sqrt(max(0, 1 - y * y))
        th = ga * i + seed
        nx, ny, nz = math.cos(th) * r, math.sin(th) * r, y
        if nz < zmin or (skip and skip(nx, ny, nz)) or (keep and not keep(nx, ny, nz)):
            continue
        p = (cx + nx * rx * inset, cy + ny * ry * inset, cz + nz * rz * inset)
        q = Vector((1, 0, 0)).rotation_difference(Vector((nx, ny, nz)))
        out.append((p, tr, (el, 1, 1), q))
    return out

def blobs2(name, balls, res, material):
    """like blobs(), but tufts may carry a rotation: (pos, r, size, quat)"""
    mb = bpy.data.metaballs.new(name + '_mb')
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = .6
    for b in balls:
        e = mb.elements.new()
        if len(b) == 4 and isinstance(b[0], tuple):
            e.co = Vector(b[0]); e.radius = b[1]; e.type = 'ELLIPSOID'; e.size_x, e.size_y, e.size_z = b[2]; e.rotation = b[3]
        else:
            e.co = Vector(b[:3]); e.radius = b[3]
            if len(b) > 4:
                e.type = 'ELLIPSOID'; e.size_x, e.size_y, e.size_z = b[4]
    mo = bpy.data.objects.new(name + '_mbo', mb)
    col.objects.link(mo)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(mo.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(mo, do_unlink=True)
    bpy.data.metaballs.remove(mb)
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(material)
    d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = .6
    apply_mods(o)
    for p in o.data.polygons:
        p.use_smooth = True
    return o

def sm(o, lv=1):
    for p in o.data.polygons:
        p.use_smooth = True
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = lv
    apply_mods(o)
    return o

root = empty('tiger')
HZ = .66   # head centre height
# body: a soft pear with a fluffy ruff on the chest
body = blobs2('tg_body', [(0, 0, .3, .2, (1, .9, 1.15)), (0, 0, .2, .19, (1.05, .95, .8))] +
              fluff(0, 0, .3, .2, .17, .22, 40, .075, 1.35, 2, zmin=-.5, inset=.72) +
              fluff(0, -.08, .4, .15, .1, .11, 26, .06, 1.5, 5, keep=lambda x, y, z: y < -.2, inset=.8), .02, M['fur'])
paint(body, lambda x, y, z: y < -.1 and z > .18, 'light')
paint(body, lambda x, y, z: y > .05 and z > .3 and math.sin(z * 34) > .55, 'furD')
body.parent = root

# head (pivot at the neck)
head = empty('tg_head', (0, 0, .47), root)
hz = HZ - .47
skull = blobs2('tg_skull', [((0, 0, hz), .27, (1.18, 1, .98), Quaternion()), ((-.15, -.1, hz - .07), .13, (1, 1, 1), Quaternion()), ((.15, -.1, hz - .07), .13, (1, 1, 1), Quaternion())] +
               fluff(0, 0, hz, .3, .26, .27, 70, .07, 1.3, 3, skip=lambda x, y, z: y < -.5, inset=.74) +
               fluff(0, -.02, hz - .09, .3, .17, .13, 40, .055, 1.7, 7, keep=lambda x, y, z: abs(x) > .6 and z < .4, inset=.86), .018, M['fur'])
skull.location = head.location
paint(skull, lambda x, y, z: y < -.2 and z < HZ - .02 and abs(x) < .2, 'light')
paint(skull, lambda x, y, z: z > HZ + .16 and abs(x) < .14 and math.sin(x * 70) > .3, 'furD')
parts = [skull]
for s in (-1, 1):
    ear = sm(prim('cone', 'ear', (s * .19, .02, HZ + .27), (.1, .07, .12), (0, math.radians(s * 22), 0), M['fur'], seg=6))
    eari = sm(prim('cone', 'eari', (s * .185, -.02, HZ + .25), (.06, .03, .08), (math.radians(-6), math.radians(s * 22), 0), M['nose'], seg=6))
    tuft = sm(prim('cone', 'eart', (s * .18, -.035, HZ + .21), (.035, .02, .07), (math.radians(-10), math.radians(s * 14), 0), M['light'], seg=5))
    eye = prim('sphere', 'eye', (s * .11, -.235, HZ - .02), (.072, .04, .088), material=M['eye'], u=20, v=14)
    iris = prim('sphere', 'iris', (s * .11, -.262, HZ - .05), (.034, .01, .03), material=M['iris'], u=16, v=10)
    hl = prim('sphere', 'hl', (s * .11 - .025, -.276, HZ + .02), (.024, .01, .026), material=M['white'], u=10, v=8)
    hl2 = prim('sphere', 'hl2', (s * .11 + .02, -.276, HZ - .045), (.011, .006, .011), material=M['white'], u=8, v=6)
    bl = prim('sphere', 'blush', (s * .18, -.205, HZ - .1), (.05, .012, .03), (0, 0, math.radians(s * -25)), M['blush'], u=12, v=8)
    bpy.data.objects.remove(iris, do_unlink=True)
    parts += [ear, eari, tuft, eye, hl, hl2, bl]
    for k in range(3):
        parts.append(prim('cyl', 'wh', (s * .25, -.22, HZ - .1 + k * .025), (.0035, .0035, .1), (0, math.radians(90 + s * (6 - k * 7)), math.radians(s * 18)), M['white'], seg=4))
parts.append(sm(prim('cone', 'nose', (0, -.27, HZ - .085), (.026, .018, .018), (math.radians(180), 0, 0), M['nose'], seg=3)))
for s in (-1, 1):
    parts.append(prim('torus', 'mouth', (s * .022, -.262, HZ - .1), (1, 1, 1), (math.radians(-90), 0, 0), M['eye'], R=.022, r=.005, arc=math.pi))
for o in parts:
    bake(o)
hd = join(parts, 'tg_headmesh')
set_origin(hd, head.location)
hd.parent = head
hd.location = (0, 0, 0)

# short arms (pivot at the shoulder) and stubby legs (pivot at the hip), with round paws
for nm, x, z, ln, r, foot in (('tg_arm_l', -.17, .4, .17, .055, False), ('tg_arm_r', .17, .4, .17, .055, False), ('tg_leg_l', -.09, .17, .13, .07, True), ('tg_leg_r', .09, .17, .13, .07, True)):
    piv = empty(nm, (x, 0, z), root)
    tilt = (1 if x > 0 else -1) * (.35 if not foot else .0)
    lp = blobs2(nm + 'm', [((0, 0, 0), r * 1.1, (1, 1, 1), Quaternion()), ((math.sin(tilt) * ln * .5, 0, -ln * .5), r, (1, 1, 1.2), Quaternion()),
                           ((math.sin(tilt) * ln, -.03 if foot else 0, -ln - (.0 if not foot else .03)), r * (1.15 if foot else 1), (1.05, 1.35 if foot else 1, .8), Quaternion())] +
                fluff(math.sin(tilt) * ln * .45, 0, -ln * .45, r * .9, r * .9, ln * .55, 14, .04, 1.3, 4, inset=.7), .015, M['fur'])
    lp.location = piv.location
    paint(lp, lambda X, Y, Z, z0=z, ln=ln: Z < z0 - ln * .8, 'light')
    set_origin(lp, piv.location)
    lp.parent = piv
    lp.location = (0, 0, 0)

# tail: a big fluffy plume in three links, curling up behind
prev, p = root, Vector((0, .16, .2))
for i in range(3):
    th = math.radians(-70 + i * 30)
    d = Vector((0, -math.sin(th), math.cos(th)))
    piv = empty('tg_tail%d' % (i + 1), tuple(p), prev)
    rr = (.075, .095, .085)[i]
    tm = blobs2('tg_tailm%d' % (i + 1), [(tuple(d * .09), rr, (1, 1, 1.2), Quaternion())] + fluff(*(d * .09), rr, rr, .1, 22, .05, 1.4, i + 2, inset=.75), .015, M['light' if i == 2 else 'fur'])
    if i < 2:
        paint(tm, lambda X, Y, Z: math.sin(Z * 40 + Y * 20) > .6, 'furD')
    tm.parent = piv
    prev, p = piv, d * .18

# ============================ SIR HAAR (boss) ============================
haar = empty('haar', (6, 0, 1.5))
cl = blobs('hr_body', [(0, 0, 0, .9), (-.85, .1, -.15, .7), (.85, .05, -.1, .72), (-.45, .2, .55, .62), (.4, .15, .6, .66), (0, .3, .95, .5),
                       (-1.35, .2, -.35, .45), (1.35, .2, -.3, .48), (0, .1, -.45, .75, (1.6, 1, .6))], .05, M['cloud'])
paint(cl, lambda x, y, z: z < -.5, 'cloudD')
cl.parent = haar
for s in (-1, 1):
    ew = prim('sphere', 'hr_eye', (s * .34, -.82, .22), (.15, .07, .19), material=M['eye'], u=20, v=14)
    h1 = prim('sphere', 'hr_hl', (s * .34 - .05, -.88, .3), (.05, .02, .06), material=M['white'], u=10, v=8)
    h2 = prim('sphere', 'hr_hl2', (s * .34 + .05, -.88, .14), (.025, .012, .025), material=M['white'], u=8, v=6)
    bl = prim('sphere', 'hr_blush', (s * .62, -.7, -.05), (.14, .03, .08), material=M['blush'], u=12, v=8)
    for o in (ew, h1, h2, bl):
        bake(o)
        o.parent = haar
brows = join([prim('cube', 'b', (s * .32, -.84, .55), (.22, .04, .05), (0, math.radians(-s * 24), 0), M['cloudD']) for s in (-1, 1)], 'hr_brows')
brows.parent = haar
fr = prim('torus', 'hr_frown', (0, -.86, -.12), (1, 1, 1), (math.radians(90), 0, 0), M['pupil'], R=.18, r=.035, arc=math.pi)
fr.parent = haar
sm = prim('torus', 'hr_smile', (0, -.86, -.02), (1, 1, 1), (math.radians(90), math.radians(180), 0), M['pupil'], R=.22, r=.035, arc=math.pi)
sm.parent = haar
cr = [prim('cyl', 'c', (0, .1, 1.12), (.32, .32, .1), material=M['gold'], seg=16)]
for i in range(5):
    a = i / 5 * 2 * math.pi
    cr.append(prim('cone', 'c', (math.cos(a) * .27, .1 + math.sin(a) * .27, 1.32), (.08, .08, .12), material=M['gold'], seg=6))
    cr.append(prim('sphere', 'c', (math.cos(a) * .27, .1 + math.sin(a) * .27, 1.46), (.05,) * 3, material=M['red'], u=8, v=6))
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
