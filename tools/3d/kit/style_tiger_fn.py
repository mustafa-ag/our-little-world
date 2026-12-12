# Cartoon ("style B") Tiger, Juju's grey long-haired cat, for the anniversary: a chunky, cute, fluffy chibi cat standing on
# two legs. Same parts and pivots as the "tiger" in anniv_kit.glb (tg_body, tg_head > tg_headmesh, tg_arm_l/r > tg_arm_*m,
# tg_leg_l/r > tg_leg_*m, tg_tail1 > tg_tailm1 + tg_tail2 > ...), so the game's own Tiger animation code drives it.
# Soft, smoothed tufts (cheek fluff, chest ruff, ear tufts, a plume of a tail) instead of the old lumpy metaballs.
# The thin ink outline (the only one in style B) is added in the game (heroes_v20.js).
# Authored in GAME coordinates (y up, face +z). Scene "style_tiger" only.  EXPORT=<tiger_fn.glb>, SHOT=<dir>.
import bpy, math, os, sys
from mathutils import Vector, Quaternion, Matrix
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
sys.path.insert(0, KIT)
import importlib, style_hero_lib as H
importlib.reload(H)
from style_hero_lib import ellipsoid, capsule, chain, torus, join, solid, finish, orient, Buf, lerp, sstep, FIX, G2B
sc = H.scene('style_tiger'); H.clear(sc)
FUR = '#9aa0ab'; FURD = '#6f7583'; LIGHT = '#e6e8ee'; PINK = '#f29bb0'; EYE = '#1b1d26'; IRIS = '#7fb27a'

def tufts(c, r, n, L, w, pred=None, out=1., seed=0., droop=0.):
    """soft pointed tufts spread over an ellipsoid (c, r), each an ellipsoid leaning outwards (and a little downwards)"""
    pr = []; ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        y = 1 - (i + .5) / n * 2; rr = math.sqrt(max(0, 1 - y * y)); th = ga * i + seed
        d = Vector((math.cos(th) * rr, y, math.sin(th) * rr))
        if pred and not pred(d): continue
        p = Vector(c) + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * .9
        dd = (d + Vector((0, -droop, 0))).normalized()
        q = Vector((0, 1, 0)).rotation_difference(dd)
        pr.append(ellipsoid(p + dd * L * .45 * out, (w, L, w * .8), 8, 6, q=q))
    return pr
def painted(v, f, fn):
    B = Buf()
    for ff in f:
        m = sum((Vector(v[i]) for i in ff), Vector()) / len(ff); col = fn(m); B.add([v[i] for i in ff], [tuple(range(len(ff)))], col, FIX, .85)
    return B

parts = {}  # name -> (pivot game pos, Buf)
# ---- body: a soft pear, a fluffy chest ruff, a pale belly
pr = [ellipsoid((0, .3, 0), (.2, .23, .18), 20, 14), ellipsoid((0, .2, 0), (.2, .15, .17), 20, 12)]
for row, (y, n, w) in enumerate(((.47, 5, .16), (.4, 4, .13), (.33, 3, .09))):
    for k in range(n):
        x = (k - (n - 1) / 2) / max(1, n - 1) * w * 2; z = .15 - row * .01 - abs(x) * .4
        d = Vector((x * 1.2, -1, .35)).normalized()
        pr.append(ellipsoid(Vector((x, y, z)) + d * .04, (.045, .085, .035), 10, 8, q=Vector((0, 1, 0)).rotation_difference(d)))
v, f = finish(solid(pr, .008, 8, floor=False), 3000)
parts['tg_body'] = ((0, 0, 0), painted(v, f, lambda m: LIGHT if (m.z > .1 and m.y < .44 and abs(m.x) < .13) else FURD if (m.z < -.12 and m.y > .3 and math.sin(m.y * 34) > .6) else FUR))
# ---- head (pivot at the neck): big round skull, cheek fluff, ears with pink insides and light tufts
HZ = .66
pr = [ellipsoid((0, HZ, 0), (.315, .265, .26), 28, 18), ellipsoid((-.15, HZ - .07, .1), (.13, .12, .12), 14, 10), ellipsoid((.15, HZ - .07, .1), (.13, .12, .12), 14, 10)]
for k in range(7):  # nape ruff: long tufts pointing down the back of the neck
    a = math.pi * (.75 + .5 * k / 6); x = math.sin(a) * .24; z = math.cos(a) * .2
    d = Vector((math.sin(a) * .5, -1, math.cos(a) * .6)).normalized()
    pr.append(ellipsoid(Vector((x, HZ - .12, z)) + d * .05, (.06, .11, .045), 10, 8, q=Vector((0, 1, 0)).rotation_difference(d)))
pr.append(ellipsoid((0, HZ + .27, .05), (.035, .06, .03), 8, 6, q=Quaternion((1, 0, 0), .5)))  # a little crown tuft
for s in (-1, 1):  # long cheek fluff sweeping out and down
    for k in range(3):
        a = -.25 - k * .25; d = Vector((s * math.cos(a), math.sin(a), .25)).normalized()
        pr.append(ellipsoid(Vector((s * .27, HZ - .08 - k * .02, .02)) + d * .05, (.045, .085 - k * .01, .035), 10, 7, q=Vector((0, 1, 0)).rotation_difference(d)))
    ear = Vector((s * .18, HZ + .225, -.02)); q = Quaternion((0, 0, 1), -s * .4)
    pr.append(ellipsoid(ear, (.082, .09, .058), 12, 10, q=q)); pr.append(ellipsoid(ear + q @ Vector((0, .085, 0)), (.02, .03, .017), 8, 6, q=q))
v, f = finish(solid(pr, .008, 9, floor=False), 4200)
def headcol(m):
    if m.z > .12 and m.y < HZ - .02 and abs(m.x) < .17: return LIGHT       # muzzle and chin
    if m.y > HZ + .12 and abs(m.x) < .1 and m.z > .1 and math.sin(m.x * 70) > .5: return FURD  # forehead stripes
    return FUR
HB = painted(v, f, headcol)
from kitlib import bvh_of
bvh = bvh_of(v, f)
def onface(x, y, push=0.):
    loc, nor, i, d = bvh.ray_cast(Vector((x, y, 1.)), Vector((0, 0, -1)), 2.)
    if loc is None: return Vector((x, y, .25)), Vector((0, 0, 1))
    return Vector(loc) + Vector(nor) * push, Vector(nor)
def dome(c, n, rw, rh, depth, col, rough=.3, seg=16):
    q = Vector((0, 0, 1)).rotation_difference(n); vv = []; ff = []; R_ = 5
    for j in range(R_ + 1):
        t = j / R_; r = math.cos(t * math.pi / 2); z = math.sin(t * math.pi / 2) * depth
        for i in range(seg): a = math.tau * i / seg; vv.append(tuple(c + q @ Vector((rw * max(r, .001) * math.cos(a), rh * max(r, .001) * math.sin(a), z - depth * .4))))
    for j in range(R_):
        for i in range(seg): a = j * seg + i; b = j * seg + (i + 1) % seg; ff.append((a, b, b + seg, a + seg))
    ff.append(tuple(reversed(range(seg)))); HB.add(vv, orient(vv, ff, c - n * .05), col, FIX, rough)
for s in (-1, 1):
    c, n = onface(s * .11, HZ - .02); dome(c, n, .075, .09, .03, EYE, .12, 24)                 # big shiny eyes
    dome(c + n * .011, n, .057, .069, .028, IRIS, .3, 24); dome(c + n * .0135, n, .051, .063, .028, EYE, .12, 24)  # thin green iris ring
    c3, _ = onface(s * .11 - .024, HZ + .028, .036); dome(c3, n, .022, .025, .006, '#ffffff', .3, 18)  # one clean highlight
    c4, _ = onface(s * .11 + .028, HZ + .004, .036); dome(c4, n, .009, .009, .004, '#ffffff', .3, 12)  # small sparkle, clear of the glint
    c5, n5 = onface(s * .19, HZ - .1, .002); dome(c5, n5, .05, .028, .004, PINK, .7)             # blush
    ear = Vector((s * .18, HZ + .225, -.02)); q = Quaternion((0, 0, 1), -s * .4)
    vv, ff = ellipsoid(ear + q @ Vector((0, -.008, .037)), (.042, .065, .016), 12, 8, q=q); HB.add(vv, ff, PINK, FIX, .7)
    for k in range(3):                                                                           # whiskers
        a = Vector((s * .2, HZ - .1 + k * .025, .17)); b = a + Vector((s * .17, (k - 1) * .035, -.02))
        vv, ff = chain([a, a.lerp(b, .5) + Vector((0, .006, 0)), b], .004, .002, 5); HB.add(vv, ff, '#ffffff', FIX, .4)
c, n = onface(0, HZ - .085, .004); dome(c, n, .03, .02, .018, PINK, .4)                         # nose
for s in (-1, 1):                                                                               # a little "w" mouth
    pts = [onface(0, HZ - .1, .004)[0], onface(s * .012, HZ - .118, .004)[0], onface(s * .028, HZ - .108, .004)[0]]
    vv, ff = chain(pts, .0045, .004, 6); HB.add(vv, ff, EYE, FIX, .4)
parts['tg_headmesh'] = ((0, .47, 0), HB)
# ---- arms (pivot at the shoulder) and legs (pivot at the hip): soft, with round paws and pink toe beans
for nm, x, y, ln, r, foot in (('tg_arm_l', -.17, .4, .17, .055, False), ('tg_arm_r', .17, .4, .17, .055, False), ('tg_leg_l', -.09, .17, .13, .07, True), ('tg_leg_r', .09, .17, .13, .07, True)):
    tilt = (1 if x > 0 else -1) * (.35 if not foot else 0.)
    end = Vector((x + math.sin(tilt) * ln, y - ln - (.03 if foot else 0), .03 if foot else 0))
    pr = [capsule((x, y, 0), end, r * 1.05, r * .95, 14), ellipsoid(end, (r * 1.08, r * .85, r * (1.4 if foot else 1.05)), 14, 10)]
    v, f = finish(solid(pr, .007, 5, floor=False), 900)
    B = painted(v, f, lambda m, e=end: LIGHT if m.y < e.y + .035 else FUR)
    for k in range(3 if foot else 0):
        px = end.x + (k - 1) * .03; c = Vector((px, end.y - r * .55, end.z + r * .9)); vv, ff = ellipsoid(c, (.016, .01, .014), 8, 6); B.add(vv, ff, PINK, FIX, .6)
    parts[nm + 'm'] = ((x, y, 0), B)
# ---- tail: a big fluffy plume in three links curling up behind
pos = Vector((0, .2, -.16)); piv = [pos.copy()]
for i in range(3):
    th = math.radians(-70 + i * 30); d = Vector((0, math.cos(th), math.sin(th)))  # game coords: back and curling up
    rr = (.075, .095, .085)[i]; c = pos + d * .09
    q = Vector((0, 1, 0)).rotation_difference(d)
    pr = [ellipsoid(c, (rr, .13, rr), 14, 10, q=q)]
    for k in range(5 if i == 2 else 3):  # soft tufts along the plume, sweeping back
        a = math.tau * k / (5 if i == 2 else 3) + i; side = q @ Vector((math.cos(a), 0, math.sin(a)))
        dd = (side * .5 + d).normalized(); pr.append(ellipsoid(c + side * rr * .6 + d * .03, (rr * .55, .09, rr * .45), 10, 7, q=Vector((0, 1, 0)).rotation_difference(dd)))
    v, f = finish(solid(pr, .007, 8, floor=False), 1100)
    B = painted(v, f, lambda m, i=i: LIGHT if i == 2 else FURD if math.sin(m.z * 40 + m.y * 20) > .6 else FUR)
    parts['tg_tailm%d' % (i + 1)] = (tuple(pos), B)
    pos = pos + d * .18; piv.append(pos.copy())

# ---- build the hierarchy with the same names and pivots as anniv_kit's tiger
def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.name = name; e.location = G2B(loc)
    if parent: e.parent = parent
    return e
root = empty('tiger', (0, 0, 0))
mat = bpy.data.materials.get('HeroKit') or bpy.data.materials.new('HeroKit')
pivots = {'tg_head': ((0, .47, 0), root)}
objs = []
def mesh_at(name, pivot_world, B, parent):
    B.v = [(p[0] - pivot_world[0], p[1] - pivot_world[1], p[2] - pivot_world[2]) for p in B.v]
    o = H.part_buf(name, B, 70.); o.data.materials.append(mat); o.parent = parent; o.location = (0, 0, 0); objs.append(o); return o
mesh_at('tg_body', (0, 0, 0), parts['tg_body'][1], root)
hd = empty('tg_head', (0, .47, 0), root); mesh_at('tg_headmesh', (0, .47, 0), parts['tg_headmesh'][1], hd)
for nm in ('tg_arm_l', 'tg_arm_r', 'tg_leg_l', 'tg_leg_r'):
    pw = parts[nm + 'm'][0]; e = empty(nm, pw, root); mesh_at(nm + 'm', pw, parts[nm + 'm'][1], e)
prev = root; prevw = Vector((0, 0, 0))
for i in range(3):
    pw = Vector(parts['tg_tailm%d' % (i + 1)][0]); e = empty('tg_tail%d' % (i + 1), tuple(pw - prevw), prev)
    mesh_at('tg_tailm%d' % (i + 1), tuple(pw), parts['tg_tailm%d' % (i + 1)][1], e); prev = e; prevw = pw
result = {'tris': sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs), 'objs': [o.name for o in objs]}
if globals().get('EXPORT'):
    for o in sc.objects: o.select_set(False)
    for o in sc.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True, export_yup=True, export_vertex_color='ACTIVE',
                              export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_materials='EXPORT', export_extras=False,
                              export_normals=True, export_animations=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                              export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_color_quantization=10)
    result['bytes'] = os.path.getsize(EXPORT)
if globals().get('SHOT'):
    figs = []; bpy.context.view_layer.update()
    for o in objs:
        c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c); c.parent = None; c.matrix_world = o.matrix_world.copy(); c['fig'] = 1; figs.append(c)
    for o in objs: o.hide_render = True
    result['shots'] = H.preview(sc, figs, [('tiger_front.png', (.7, .7, 2.3), (0, .45, 0), 40), ('tiger_face.png', (.15, .7, .9), (0, .62, 0), 55), ('tiger_back.png', (-.9, .8, -1.3), (0, .4, 0), 45)], SHOT)
    H.clear(sc, lambda o: o.get('fig'))
    for o in objs: o.hide_render = False
