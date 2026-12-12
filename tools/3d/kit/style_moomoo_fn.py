# Cartoon ("style B") Moomoo for Our Little World, matched to his Avaturn avatar (models/avaturn_moomoo_idle.glb):
# olive skin, chunky black curls, a neat goatee, a friendly face; his light-blue patterned shirt (collar, placket, buttons,
# chest pocket, sleeves rolled to the forearm), black belt, dark jeans with turn-ups, navy skate sneakers with white soles
# and side stripes, and the promise ring on his left ring finger.
# Skinned to HIS Avaturn rig (52 joints, Mixamo names without a prefix, T-pose rest = bind pose) so the retargeted clips,
# poses and cutscenes keep working. Scene "style_moomoo" only.  PHASE='b' body, 'h' head+face+hair, 'w' weights +
# EXPORT=<moomoo_fn.glb> (Draco) and/or SHOT=<dir>.
import bpy, math, os, sys, random
from mathutils import Vector, Quaternion, Matrix
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
sys.path.insert(0, KIT)
import importlib, style_hero_lib as H
importlib.reload(H)
from style_hero_lib import ellipsoid, capsule, chain, loft, torus, join, solid, cut_hem, finish, orient, Buf, lathe_y, sstep, lerp, FIX
PHASE = globals().get('PHASE', 'bhw')
sc = H.scene('style_moomoo')
H.clear(sc, lambda o: (o.get('job') or '#') in PHASE or o.get('fig') or PHASE == 'bhw')
arm = sc.objects.get('moomoo_rig'); PRE = ''
if arm is None: arm, J = H.load_rig(sc, os.path.join(KIT, 'heroes', 'avaturn_moomoo_idle.glb'), 'moomoo_rig', PRE)
else: J = H.joints_of(arm, PRE)
def P(n): return J[n].copy()
SKIN = '#c99470'; HAIR = '#16110e'; BEARD = '#1d1612'; SHIRT = '#a6d6f0'; JEANS = '#2f4c7c'; SHOE = '#1f2d58'; WHITE = '#f4f2ec'
def mk(name, e_or_vf, tris, col, rough=.5, wf='', hem=None, job='b', dy=0.):
    if isinstance(e_or_vf, tuple): v, f = e_or_vf
    else: v, f = H.finish(e_or_vf, tris)
    if hem: v, f = cut_hem(v, f, *hem)
    if dy: v = [(p[0], p[1] + dy, p[2]) for p in v]
    o = H.part(sc, name, v, f, col, FIX, rough); o['job'] = job; o['wf'] = wf; return o
def mkb(name, B, wf='', job='b', sharp=60.):
    o = H.part_buf(name, B, sharp); o['job'] = job; o['wf'] = wf; return o
SIDES = (('Left', 1), ('Right', -1))
HC = Vector((0, 1.745, .005)); HR = (.106, .116, .104); DY = -.035  # head and hair sit lower: a short, sturdy neck
SH = [(.9, .172, .118, .122, .01), (1.0, .17, .118, .12, .01), (1.1, .166, .12, .114, .012), (1.2, .174, .126, .114, .012), (1.3, .186, .126, .114, .0),
      (1.4, .196, .12, .11, -.012), (1.47, .192, .104, .1, -.022), (1.52, .13, .075, .078, -.035), (1.56, .08, .065, .065, -.04)]
if 'b' in PHASE:
    # shirt: body, shoulders, sleeves rolled up to the forearm, collar band and two collar points
    pr = [loft(SH, 30)]
    for S, s in SIDES:
        a, e, h = P(S + 'Arm'), P(S + 'ForeArm'), P(S + 'Hand'); cuff = e.lerp(h, .3)
        pr += [ellipsoid(a + Vector((-s * .01, .0, 0)), (.08, .075, .075)), capsule(a, e, .066, .056), capsule(e, cuff, .056, .054), torus(cuff, .055, .014, 20, 8, tuple(h - e))]
    pr += [torus((0, 1.545, -.036), .072, .014, 26, 6, (0, 1, .25))]
    for s in (-1, 1): pr.append(ellipsoid((s * .045, 1.53, .045), (.05, .012, .035), q=Quaternion((0, 0, 1), s * .5) @ Quaternion((1, 0, 0), -.9)))
    shirt = solid(pr, .0055, 2, floor=False)
    mk('mm_shirt', shirt, 3000, SHIRT, .62, hem=(.88,))
    # forearms and hands with five fingers; the promise ring on his left ring finger
    pr = [capsule((0, 1.46, -.04), (0, 1.64, -.02), .062, .058)]  # neck
    for S, s in SIDES:
        e, h = P(S + 'ForeArm'), P(S + 'Hand'); pr.append(capsule(e.lerp(h, .25), h, .047, .04))
    mk('mm_arms', solid(pr, .006, 2, floor=False), 700, SKIN, .55)
    B = Buf()
    for S, s in SIDES:
        h, m1 = P(S + 'Hand'), P(S + 'HandMiddle1'); ax = (m1 - h).normalized(); q = Vector((0, 1, 0)).rotation_difference(ax)
        v, f = ellipsoid(h + ax * .05, (.022, .052, .042), 14, 9, q=q); B.add(v, f, SKIN, FIX, .55)
        for fn in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'):
            ks = [k for k in (S + 'Hand' + fn + str(i) for i in (1, 2, 3, 4)) if k in J]
            if len(ks) < 2: continue
            pts = [P(k) for k in ks]; tip = pts[-1] + (pts[-1] - pts[-2]).normalized() * .022; pts.append(tip)
            if fn == 'Thumb': pts[0] = h.lerp(pts[0], .5)
            r = .0125 if fn != 'Pinky' else .0105
            v, f = chain(pts, r, r * .92, 8); B.add(v, f, SKIN, FIX, .55)
            if S == 'Left' and fn == 'Ring':
                a_, b_ = pts[0], pts[1]; c = a_.lerp(b_, .55); v, f = torus(c, r + .004, .0035, 16, 6, tuple(b_ - a_)); B.add(v, f, '#e8ecf2', FIX, .15)
    mkb('mm_hands', B, 'hands')
    # belt with a silver buckle
    B = Buf(); v, f = torus((0, .93, .012), .17, .016, 32, 6, sx=1., sz=.72); B.add(v, f, '#141414', FIX, .45)
    v, f = H.kitlib.box(0, .93, .135, .06, .045, .014); B.add(v, f, '#c9ced6', FIX, .2)
    mkb('mm_belt', B)
    # jeans with turn-ups
    pr = [loft([(.8, .15, .11, .115, .012), (.88, .165, .117, .12, .012), (.96, .168, .118, .12, .012)], 28)]
    for S, s in SIDES:
        u, k, f = P(S + 'UpLeg'), P(S + 'Leg'), P(S + 'Foot')
        pr += [capsule(u + Vector((0, -.02, 0)), k, .09, .072), capsule(k, Vector((f.x, .14, f.z)), .072, .066), torus((f.x, .15, f.z), .066, .014, 20, 6)]
    mk('mm_jeans', solid(pr, .006, 2), 2200, JEANS, .72)
    # skate sneakers: navy upper, white sole, a white side stripe, laces
    pr = []; B = Buf()
    for S, s in SIDES:
        f, t = P(S + 'Foot'), P(S + 'ToeBase'); d = Vector((0, 0, 1)); x = f.x
        pr += [ellipsoid((x, .075, f.z - .035), (.05, .055, .065)), ellipsoid((x, .065, f.z + .06), (.054, .05, .09)), ellipsoid((x, .055, t.z + .03), (.052, .04, .065)),
               capsule((x, .07, f.z - .02), (x, .16, f.z - .015), .052, .048)]
        v, f_ = capsule((x, .024, f.z - .09), (x, .024, t.z + .085), .058, .058, 18, sx=1., sz=1.)
        v = [(p[0], .024 + (p[1] - .024) * .45, p[2]) for p in v]; B.add(v, f_, WHITE, FIX, .55)
        pts = [Vector((x + s * .055, .045, f.z - .06)), Vector((x + s * .058, .085, f.z + .0)), Vector((x + s * .056, .06, f.z + .07)), Vector((x + s * .05, .045, t.z + .05))]
        v, f_ = chain(pts, .009, .007, 6); B.add(v, f_, WHITE, FIX, .5)
        for k in range(4):
            z = f.z + .02 + k * .028; v, f_ = chain([Vector((x - .022, .115 - k * .012, z)), Vector((x + .022, .115 - k * .012, z))], .0045, .0045, 5); B.add(v, f_, WHITE, FIX, .6)
    mk('mm_shoes', solid(pr, .005, 2), 1000, SHOE, .5)
    mkb('mm_soles', B)
    # shirt details: placket and buttons, a chest pocket, and the pattern (little white diamonds and dark red dots)
    from kitlib import bvh_of
    sv, sf, _ = H.mesh_data(sc.objects['mm_shirt']); bvh = bvh_of(sv, sf); B = Buf(); random.seed(9)
    def onshirt(x, y, z0=.4, d=(0, 0, -1)):
        loc, nor, i, dd = bvh.ray_cast(Vector((x, y, z0)), Vector(d), 1.)
        return (Vector(loc), Vector(nor)) if loc is not None else (None, None)
    def chip(c, n, w, h, col, rough, depth=.003, seg=8, tilt=0.):
        q = Vector((0, 0, 1)).rotation_difference(n) @ Quaternion((0, 0, 1), tilt); v = []; f = []
        for j in range(3):
            r = math.cos(j / 2 * math.pi / 2); z = math.sin(j / 2 * math.pi / 2) * depth
            for i in range(seg): a = math.tau * i / seg; v.append(tuple(c + q @ Vector((w * max(r, .001) * math.cos(a), h * max(r, .001) * math.sin(a), z))))
        for j in range(2):
            for i in range(seg): a = j * seg + i; b = j * seg + (i + 1) % seg; f.append((a, b, b + seg, a + seg))
        B.add(v, orient(v, f, c - n * .03), col, FIX, rough)
    for y in [1.47 - k * .085 for k in range(6)]:
        c, n = onshirt(0, y)
        if c is not None: chip(c + n * .004, n, .0085, .0085, '#5a3a2a', .3, .004, 10)
    c, n = onshirt(0, 1.2)
    if c is not None:
        pts = [onshirt(0, y)[0] for y in [1.5 - k * .05 for k in range(12)]]; pts = [p + onshirt(0, p.y)[1] * .002 for p in pts if p is not None]
        v, f = chain(pts, .012, .012, 6, side=(1, 0, 0), wide=1.4, thin=.35); B.add(v, f, '#b6dff4', FIX, .6)
    c, n = onshirt(.085, 1.38)
    if c is not None: chip(c + n * .002, n, .045, .05, '#9fcfe8', .6, .006, 16, 0.)
    for k in range(170):
        x = random.uniform(-.2, .2); y = random.uniform(.92, 1.5); side = random.random()
        for z0, d in ((.4, (0, 0, -1)), (-.4, (0, 0, 1))):
            c, n = onshirt(x, y, z0, d)
            if c is None or (abs(x) < .02 and z0 > 0) or (z0 < 0 and k % 3 == 0): continue
            if k % 3 == 0: chip(c + n * .0015, n, .0045, .0045, '#7a2e35', .5, .0015, 5)
            else: chip(c + n * .0015, n, .008, .005, WHITE, .5, .0012, 4, math.pi / 4)
    mkb('mm_shirtdetail', B)

def onhead(bvh, x, y, push=0.):
    y = y + DY
    loc, nor, i, d = bvh.ray_cast(Vector((x, y, .6)), Vector((0, 0, -1)), 1.)
    if loc is None: return Vector((x, y, .1)), Vector((0, 0, 1))
    return Vector(loc) + Vector(nor) * push, Vector(nor)
def dome(B, bvh, x, y, rw, rh, depth, col, rough, push=0., seg=16):
    c, n = onhead(bvh, x, y, push); q = Vector((0, 0, 1)).rotation_difference(n); v = []; f = []; R_ = 4
    for j in range(R_ + 1):
        t = j / R_; r = math.cos(t * math.pi / 2); z = math.sin(t * math.pi / 2) * depth
        for i in range(seg): a = math.tau * i / seg; v.append(tuple(c + q @ Vector((rw * max(r, .001) * math.cos(a), rh * max(r, .001) * math.sin(a), z - depth * .4))))
    for j in range(R_):
        for i in range(seg): a = j * seg + i; b = j * seg + (i + 1) % seg; f.append((a, b, b + seg, a + seg))
    f.append(tuple(reversed(range(seg)))); B.add(v, orient(v, f, c - n * .05), col, FIX, rough)
def arc(B, bvh, x0, x1, y0, ym, th, col, rough, n=10, push=.002, th1=None):
    pts = []
    for i in range(n + 1):
        t = i / n; x = lerp(x0, x1, t); y = y0 + (ym - y0) * (1 - (2 * t - 1) ** 2); pts.append(onhead(bvh, x, y, push)[0])
    v, f = chain(pts, th, th1 if th1 is not None else th, 6); B.add(v, f, col, FIX, rough)
if 'h' in PHASE:
    pr = [ellipsoid(HC, HR, 28, 18), ellipsoid((0, 1.69, .03), (.092, .074, .086), 24, 14), ellipsoid((0, 1.645, .05), (.04, .03, .036), 12, 8),
          ellipsoid((0, 1.722, .107), (.018, .019, .017), 12, 8)]
    for s in (-1, 1): pr.append(ellipsoid((s * .104, 1.735, -.005), (.017, .03, .023), 10, 8))
    mk('mm_head', solid(pr, .0042, 2, floor=False), 2200, SKIN, .55, 'head', job='h', dy=DY)
    from kitlib import bvh_of
    head = sc.objects['mm_head']; hv = [H.B2G(v.co) for v in head.data.vertices]; hf = [tuple(p.vertices) for p in head.data.polygons]; bvh = bvh_of(hv, hf)
    B = Buf(); ey = 1.745
    for s in (-1, 1):
        x = s * .04
        dome(B, bvh, x, ey, .019, .021, .006, '#fbf8f4', .25)
        dome(B, bvh, x + s * .002, ey - .001, .0145, .016, .008, '#2c1a10', .15, .0015)
        dome(B, bvh, x + s * .002, ey - .001, .0085, .0095, .006, '#0f0806', .1, .003)
        dome(B, bvh, x - s * .004 + .003, ey + .007, .005, .0052, .003, '#ffffff', .05, .007)
        dome(B, bvh, x + s * .005, ey - .008, .0025, .0025, .002, '#ffffff', .05, .007)
        arc(B, bvh, x - s * .022, x + s * .022, ey + .006, ey + .02, .0042, '#1a110c', .5, push=.0035)   # upper lid line
        arc(B, bvh, x - s * .024, x + s * .022, ey + .036, ey + .043, .0068, HAIR, .7, push=.002, th1=.0045)  # thick brows
        dome(B, bvh, s * .07, 1.705, .017, .01, .0015, '#d98a7a', .6, .0006)
    # smile, then a neat filled goatee: a soft moustache over the lip, a chin patch under it, joined at the corners
    arc(B, bvh, -.022, .022, 1.682, 1.673, .0045, '#7a3a30', .4, n=10, push=.003)
    # the beard is the head's own surface, finely cut out along the goatee's outline and lifted off the skin a little
    import bmesh
    bm = bmesh.new(); bm.from_mesh(head.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update(); bm.normal_update()
    my = 1.677 + DY
    def beard(x, y, z):
        if z < .03: return False
        ax = abs(x)
        must = ax < .036 - .01 * max(0., (ax - .02) / .016) and my + .011 < y < my + .03 - .006 * (ax / .036) ** 2
        side = .024 < ax < .037 and my - .03 < y < my + .02
        chin = ax < .031 - .25 * max(0., my - .05 - y) and my - .068 < y < my - .013
        return must or side or chin
    vs = []; fs = []; idx = {}
    for fa in bm.faces:
        c = fa.calc_center_median(); g = H.B2G(c)
        if not beard(*g): continue
        ids = []
        for v_ in fa.verts:
            if v_.index not in idx:
                gp = Vector(H.B2G(v_.co)); gn = Vector(H.B2G(v_.normal)); idx[v_.index] = len(vs); vs.append(tuple(gp + gn * .0045))
            ids.append(idx[v_.index])
        fs.append(tuple(ids))
    bm.verts.index_update(); bm.free()
    B.add(vs, fs, BEARD, FIX, .85)
    mkb('mm_face', B, 'head', 'h', 70.)
    # chunky black curls: a cap, a fuller top, then a crown of curl balls (shorter at the sides)
    random.seed(12); pr = [ellipsoid((0, 1.765, -.012), (HR[0] * 1.07, HR[1] * 1.04, HR[2] * 1.08), 26, 16)]
    for k in range(70):
        u = random.random(); v_ = random.random(); th = math.acos(1 - u * .95); ph = math.tau * v_
        d = Vector((math.sin(th) * math.sin(ph), math.cos(th), math.sin(th) * math.cos(ph)))
        if d.y < .25 and d.z > -.2: continue          # keep the forehead, temples and ears clear
        if d.y < .05: continue
        r = .03 + .012 * random.random() + (.012 if d.z > .3 and d.y > .5 else 0)
        c = Vector((0, 1.755, -.01)) + Vector((d.x * HR[0] * 1.08, d.y * HR[1] * 1.08, d.z * HR[2] * 1.1)) + d * .012
        pr.append(ellipsoid(c, (r, r * .85, r), 10, 7))
    cut = [ellipsoid((0, 1.69, .12), (.09, .1, .1), 24, 16), ellipsoid((0, 1.6, -.02), (.2, .06, .2))]
    for s in (-1, 1): cut.append(ellipsoid((s * .108, 1.725, .0), (.03, .045, .045)))
    mk('mm_hair', solid(pr, .0045, 1, cut=cut, floor=False), 3200, HAIR, .55, 'head', job='h', dy=DY)

WF = {'head': lambda g: [('Head', 1.)] if g[1] > 1.62 else [('Head', sstep(1.55, 1.62, g[1])), ('Neck', 1 - sstep(1.55, 1.62, g[1]))]}
def w_hands(g):
    """hands ride on the hand bone; the wrist blends into the forearm"""
    S = 'Left' if g[0] > 0 else 'Right'; e, h = P(S + 'ForeArm'), P(S + 'Hand'); ax = h - e; t = (Vector(g) - e).dot(ax) / ax.length_squared
    k = sstep(.72, .98, t); return [(S + 'Hand', k), (S + 'ForeArm', 1 - k)]
WF['hands'] = w_hands
result = {'phase': PHASE, 'parts': sorted(o.name for o in sc.objects if o.name.startswith('mm_'))}
if 'w' in PHASE:
    objs = [o for o in sc.objects if o.type == 'MESH' and o.name.startswith('mm_') and not o.get('fig')]
    for o in objs: o.modifiers.clear(); o.vertex_groups.clear(); o.parent = None
    auto = [o for o in objs if not o.get('wf')]; result['bad'] = H.auto_weights(sc, auto, arm)
    for o in objs:
        if o.get('wf'): H.manual_weights(o, arm, WF[o['wf']], PRE)
    result['tris'] = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}; result['total'] = sum(result['tris'].values())
    if globals().get('SHOT'):
        figs = []
        for o in objs:
            c = o.copy(); c.data = o.data.copy(); c.modifiers.clear(); c.parent = None; c.matrix_world = Matrix.Identity(4); sc.collection.objects.link(c); c['fig'] = 1; figs.append(c)
        for o in objs: o.hide_render = True
        result['shots'] = H.preview(sc, figs, [('moomoo_full.png', (1.2, 1.2, 4.4), (0, .95, 0), 40), ('moomoo_face.png', (.25, 1.75, .8), (0, 1.7, 0), 55),
                                                ('moomoo_back.png', (-1.0, 1.4, -2.8), (0, 1.1, 0), 45)], SHOT)
        H.clear(sc, lambda o: o.get('fig'))
        for o in objs: o.hide_render = False
    if globals().get('EXPORT'):
        j, tris, size = H.export_hero(sc, objs, arm, EXPORT, 'moomoo_fn')
        result.update(export=EXPORT, tris=tris, bytes=size)
