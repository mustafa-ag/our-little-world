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
HC = Vector((0, 1.745, .005)); HR = (.106, .116, .104); DY = -.055  # head and hair sit lower: a short, sturdy neck
SH = [(.9, .172, .118, .122, .01), (1.0, .17, .118, .12, .01), (1.1, .166, .12, .114, .012), (1.2, .174, .126, .114, .012), (1.3, .186, .126, .114, .0),
      (1.4, .196, .12, .11, -.012), (1.47, .192, .104, .1, -.022), (1.52, .13, .075, .078, -.035), (1.56, .08, .065, .065, -.04)]
if 'b' in PHASE:
    # shirt: body, shoulders, sleeves rolled up to the forearm, collar band and two collar points
    pr = [loft(SH, 30)]
    for S, s in SIDES:
        a, e, h = P(S + 'Arm'), P(S + 'ForeArm'), P(S + 'Hand'); cuff = e.lerp(h, .3)
        pr += [ellipsoid(a + Vector((-s * .01, .0, 0)), (.08, .075, .075)), capsule(a, e, .066, .056), capsule(e, cuff, .056, .054), torus(cuff, .055, .014, 20, 8, tuple(h - e))]
    pr += [torus((0, 1.555, -.036), .074, .016, 26, 6, (0, 1, .25)), torus((0, 1.585, -.04), .066, .013, 26, 6, (0, 1, .3))]  # a standing collar band
    for s in (-1, 1): pr.append(ellipsoid((s * .048, 1.56, .045), (.05, .012, .038), q=Quaternion((0, 0, 1), s * .5) @ Quaternion((1, 0, 0), -.8)))
    shirt = solid(pr, .0055, 2, floor=False)
    mk('mm_shirt', shirt, 3000, SHIRT, .62, hem=(.88,))
    # forearms and hands with five fingers; the promise ring on his left ring finger
    pr = [capsule((0, 1.46, -.04), (0, 1.62, -.02), .064, .06)]  # neck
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
        for j in range(2):
            r = math.cos(j * math.pi / 2 * .85); z = math.sin(j * math.pi / 2 * .85) * depth
            for i in range(seg): a = math.tau * i / seg; v.append(tuple(c + q @ Vector((w * max(r, .001) * math.cos(a), h * max(r, .001) * math.sin(a), z))))
        for i in range(seg): a = i; b = (i + 1) % seg; f.append((a, b, b + seg, a + seg))
        f.append(tuple(range(seg, 2 * seg)))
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
    # the print: tiny soft-white diamonds on an even staggered grid (a tidy all-over print, no dots)
    for row in range(18):
        y = .95 + row * .032
        for col in range(-7, 8):
            x = col * .03 + (.015 if row % 2 else 0)
            for z0, d in ((.4, (0, 0, -1)), (-.4, (0, 0, 1))):
                if z0 > 0 and abs(x) < .022: continue  # keep the placket clear
                c, n = onshirt(x, y, z0, d)
                if c is None or abs(n.y) > .55: continue
                chip(c + n * .0012, n, .0058, .0058, '#e4f2fb', .55, .001, 4, 0.)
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
    mk('mm_head', solid(pr, .0042, 2, floor=False), 2200, SKIN, .72, 'head', job='h', dy=DY)
    from kitlib import bvh_of
    head = sc.objects['mm_head']; hv = [H.B2G(v.co) for v in head.data.vertices]; hf = [tuple(p.vertices) for p in head.data.polygons]; bvh = bvh_of(hv, hf)
    B = Buf(); ey = 1.745
    for s in (-1, 1):
        x = s * .04
        dome(B, bvh, x, ey, .019, .021, .006, '#fbf8f4', .25)
        dome(B, bvh, x + s * .002, ey - .001, .0145, .016, .008, '#2c1a10', .15, .0015)
        dome(B, bvh, x + s * .002, ey - .001, .0085, .0095, .006, '#0f0806', .1, .003)
        dome(B, bvh, x + .0055, ey + .007, .005, .0052, .003, '#ffffff', .05, .007)
        dome(B, bvh, x - .006, ey - .008, .0025, .0025, .002, '#ffffff', .05, .007)
        arc(B, bvh, x - s * .022, x + s * .022, ey + .006, ey + .02, .0042, '#1a110c', .5, push=.0035)   # upper lid line
        arc(B, bvh, x - s * .024, x + s * .022, ey + .036, ey + .043, .0068, HAIR, .7, push=.002, th1=.0045)  # thick brows
        dome(B, bvh, s * .07, 1.705, .017, .01, .0015, '#d98a7a', .6, .0006)
    # lower face, layered on the skin: a faint stubble shade round the jaw, a short trimmed chin beard with a soft edge,
    # a neat moustache, and a friendly closed smile with lips in a natural tone
    my = 1.677
    def cr(P0, P1, P2, P3, t):
        return tuple(.5 * ((2 * P1[k]) + (-P0[k] + P2[k]) * t + (2 * P0[k] - 5 * P1[k] + 4 * P2[k] - P3[k]) * t * t + (-P0[k] + 3 * P1[k] - 3 * P2[k] + P3[k]) * t ** 3) for k in (0, 1))
    def fill(O, col, rough, lift, scale=1., rings=3, sub=3):
        # a smooth closed outline (Catmull-Rom through O, face coords relative to the mouth) filled towards its centre,
        # laid on the head, lifted a little and given a rim down to the skin
        cx = sum(p[0] for p in O) / len(O); cy = sum(p[1] for p in O) / len(O)
        outer = []
        for i in range(len(O)):
            for t in [k / sub for k in range(sub)]: outer.append(cr(O[i - 1], O[i], O[(i + 1) % len(O)], O[(i + 2) % len(O)], t))
        outer = [(cx + (x - cx) * scale, cy + (y - cy) * scale) for x, y in outer]; N = len(outer); vs = []; fs = []
        def P(x, y, l):
            c, n = onhead(bvh, x, my + y, 0.); vs.append(tuple(c + n * l)); return len(vs) - 1
        ctr = P(cx, cy, lift); grid = []
        for k in range(1, rings + 1):
            grid.append([P(cx + (x - cx) * k / rings, cy + (y - cy) * k / rings, lift) for x, y in outer])
        base = [P(x, y, lift * .15) for x, y in outer]
        for i in range(N):
            j = (i + 1) % N; fs.append((ctr, grid[0][i], grid[0][j]))
            for k in range(rings - 1): fs.append((grid[k][i], grid[k + 1][i], grid[k + 1][j], grid[k][j]))
            fs.append((grid[-1][i], base[i], base[j], grid[-1][j]))
        c0 = Vector(onhead(bvh, cx, my + cy, 0.)[0]); B.add(vs, orient(vs, fs, c0 - Vector((0, 0, .08))), col, FIX, rough)
    # faint stubble shade round the jaw and chin (between skin and beard)
    ST = [(.068, .014), (.067, -.012), (.06, -.032), (.044, -.044), (.022, -.05), (0., -.052), (-.022, -.05), (-.044, -.044), (-.06, -.032), (-.067, -.012), (-.068, .014),
          (-.045, .02), (-.02, .022), (0., .022), (.02, .022), (.045, .02)]
    fill(ST, '#bd8c6b', .85, .0022, rings=5, sub=2)
    # short trimmed chin beard: a U that hugs the chin (dips in the middle at the top, little tufts along the bottom),
    # dark brown with a softer lighter edge, joined to the lip by a narrow soul patch
    GO = [(.022, -.024), (.012, -.028), (0., -.0305), (-.012, -.028), (-.022, -.024), (-.027, -.034), (-.025, -.044), (-.019, -.05), (-.012, -.056), (-.006, -.055),
          (0., -.059), (.006, -.055), (.012, -.056), (.019, -.05), (.025, -.044), (.027, -.034)]
    fill(GO, '#7a5a46', .9, .0032, scale=1.08, rings=4, sub=2)
    fill(GO, '#3a2a20', .9, .0042, rings=4, sub=2)
    fill([(.0045, -.0135), (.0035, -.027), (0., -.029), (-.0035, -.027), (-.0045, -.0135), (0., -.0125)], '#3a2a20', .9, .0042, rings=2, sub=2)
    # neat moustache: two tapered strokes from the middle out, following the upper lip
    for s in (-1, 1):
        pts = [onhead(bvh, s * .031 * t, my + .0125 - .0075 * t * t, .0038)[0] for t in [i / 8 for i in range(9)]]
        v, f = chain(pts, .0056, .0024, 8, wide=1.6, thin=.6, side=(0, 1, 0)); B.add(v, f, '#2e2019', FIX, .88)
    # closed, friendly smile: a soft lip line, a hint of upper lip and a fuller lower lip
    arc(B, bvh, -.021, .021, my + .0045, my - .0015, .0024, '#8a4a40', .45, n=12, push=.0038)
    dome(B, bvh, 0, my + .0028, .0135, .0028, .0022, '#9a5a50', .5, .0026, 20)
    dome(B, bvh, 0, my - .0062, .0125, .0044, .0032, '#a8625a', .45, .0026, 20)
    mkb('mm_face', B, 'head', 'h', 70.)
    # a rounded hair mass covered in many small, tight curls (shorter at the sides and the nape)
    random.seed(12); pr = [ellipsoid((0, 1.772, -.012), (HR[0] * 1.07, HR[1] * 1.06, HR[2] * 1.08), 26, 16)]
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(260):
        yv = 1 - (i + .5) / 260 * 2; rr = math.sqrt(max(0, 1 - yv * yv)); th = ga * i
        d = Vector((math.cos(th) * rr, yv, math.sin(th) * rr))
        if d.y < .1 or (d.y < .35 and d.z > -.1): continue
        c = Vector((0, 1.768, -.012)) + Vector((d.x * HR[0] * 1.1, d.y * HR[1] * 1.08, d.z * HR[2] * 1.1))
        r = .0145 + .004 * random.random(); pr.append(ellipsoid(c, (r, r * .9, r), 8, 6))
    cut = [ellipsoid((0, 1.69, .12), (.09, .1, .1), 24, 16), ellipsoid((0, 1.6, -.02), (.2, .06, .2))]
    for s in (-1, 1): cut.append(ellipsoid((s * .108, 1.725, .0), (.03, .045, .045)))
    mk('mm_hair', solid(pr, .0034, 1, cut=cut, floor=False), 4800, HAIR, .55, 'head', job='h', dy=DY)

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
        result['shots'] = H.preview(sc, figs, [('moomoo_full.png', (1.2, 1.2, 4.4), (0, .95, 0), 40), ('moomoo_face.png', (0.02, 1.69, .75), (0, 1.66, 0), 60), ('moomoo_34.png', (.5, 1.72, .62), (0, 1.64, 0), 55),
                                                ('moomoo_back.png', (-1.0, 1.4, -2.8), (0, 1.1, 0), 45)], SHOT)
        H.clear(sc, lambda o: o.get('fig'))
        for o in objs: o.hide_render = False
    if globals().get('EXPORT'):
        j, tris, size = H.export_hero(sc, objs, arm, EXPORT, 'moomoo_fn')
        result.update(export=EXPORT, tris=tris, bytes=size)
