# Cartoon ("style B") Juju for Our Little World, matched to her.glb: long dark wavy hair in big soft locks with a middle
# part, fair skin, her white long-sleeved top with a soft scoop neck, the long dark teal A-line skirt, dark brown ankle
# boots; a cute face (big eyes with lashes and highlights, soft brows, small nose, red lips in a smile, rosy cheeks).
# Skinned to HER rig (mixamorig: names, her.glb rest = bind pose), so every clip, pose and cutscene keeps working.
# Shared Blender: scene "style_juju" only; never saves or resets.  PHASE='b' body+clothes, 'h' hair+face, 'w' weights +
# EXPORT=<juju_fn.glb> (Draco) and/or SHOT=<dir> (portraits).
import bpy, math, os, sys, random
from mathutils import Vector, Quaternion, Matrix
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
sys.path.insert(0, KIT)
import importlib, style_hero_lib as H
importlib.reload(H)
from style_hero_lib import ellipsoid, capsule, chain, loft, torus, join, solid, cut_hem, finish, orient, Buf, lathe_y, sstep, lerp, FIX
PHASE = globals().get('PHASE', 'bhw')
sc = H.scene('style_juju')
H.clear(sc, lambda o: (o.get('job') or '#') in PHASE or o.get('fig') or PHASE == 'bhw')
arm = sc.objects.get('juju_rig')
PRE = 'mixamorig:'
if arm is None: arm, J = H.load_rig(sc, os.path.join(os.path.dirname(KIT), 'her.glb'), 'juju_rig', PRE)
else: J = H.joints_of(arm, PRE)
def P(n): return J[n].copy()
CX = .0033
SKIN = '#f8cdb0'; HAIR = '#2b1c15'; HAIR2 = '#3b271d'; TOP = '#f7f5f0'; SKIRT = '#2f4f50'; BOOT = '#4a2c21'; LIP = '#c94a57'
def mk(name, e_or_vf, tris, col, rough=.5, wf='', hem=None, job='b'):
    if isinstance(e_or_vf, tuple): v, f = e_or_vf
    else: v, f = finish(e_or_vf, tris)
    if hem: v, f = cut_hem(v, f, *hem)
    o = H.part(sc, name, v, f, col, FIX, rough); o['job'] = job; o['wf'] = wf; return o
def mkb(name, B, wf='', job='b', sharp=60.):
    o = H.part_buf(name, B, sharp); o['job'] = job; o['wf'] = wf; return o

# ---------------- body and clothes ----------------
HC = Vector((CX, 1.545, .012)); HR = (.096, .104, .094); DY = -.04  # the face sits a little lower, on a short neck
if 'b' in PHASE:
    # head: round skull, soft full cheeks, a small chin, a button nose, little ears (mostly under the hair)
    pr = [ellipsoid(HC, HR, 28, 18), ellipsoid((CX, 1.497, .036), (.08, .066, .074), 24, 14), ellipsoid((CX, 1.457, .05), (.034, .026, .03), 12, 8),
          ellipsoid((CX, 1.517, .104), (.013, .013, .012), 12, 8), capsule((CX, 1.33, -.022), (CX, 1.455, -.002), .056, .052, 16)]
    for s in (-1, 1): pr.append(ellipsoid((CX + s * .095, 1.535, .0), (.014, .026, .02), 10, 8))
    mk('jj_head', solid(pr, .0042, 2, floor=False), 2200, SKIN, .72, 'headneck')
    # the skin of the neckline and upper chest, under the scoop of the top
    mk('jj_chest', solid([loft([(1.2, .13, .1, .095, -.02), (1.29, .145, .105, .095, -.025), (1.345, .13, .085, .09, -.022), (1.385, .07, .05, .055, -.02)], 24)], .006, 2, floor=False), 500, SKIN, .55)
    # white long-sleeved top: fitted, a soft scoop at the front, cuffs at the wrists
    T = [(.98, .128, .088, .096), (1.03, .132, .092, .098), (1.1, .128, .096, .094), (1.18, .136, .112, .096), (1.25, .148, .118, .1), (1.31, .156, .104, .1), (1.35, .145, .084, .09), (1.385, .08, .058, .064)]
    pr = [loft([(y, rx + .012, f + .012, b + .012, -.014) for y, rx, f, b in T], 28)]
    for S, s in (('Left', 1), ('Right', -1)):
        a, e, h = P(S + 'Arm'), P(S + 'ForeArm'), P(S + 'Hand')
        pr += [ellipsoid(a + Vector((-s * .006, -.004, 0)), (.064, .06, .062)), capsule(a, e, .052, .044), capsule(e, e.lerp(h, .9), .044, .038),
               torus(e.lerp(h, .88), .041, .01, 18, 6, tuple(h - e))]
    scoop = lambda p: p.z > .01 and abs(p.x - CX) < .066  # a higher, smaller scoop so the neck reads short
    mk('jj_top', solid(pr, .005, 2, floor=False), 2600, TOP, .62, hem=(1.352, scoop, False))
    # the long A-line skirt: waistband, soft folds that open towards the hem
    rings = [(.1, .33, .27, .29, -.01), (.14, .33, .27, .29, -.01), (.4, .29, .23, .25, -.01), (.7, .232, .18, .19, -.012), (.9, .19, .142, .152, -.014), (.98, .166, .118, .128, -.014), (1.04, .148, .104, .112, -.014)]
    wave = lambda j, a: 1. + (.075 * (1 - j / 5) * math.sin(a * 9)) if j < 5 else 1.
    pr = [loft(rings, 36, CX, wave), torus((CX, 1.035, -.014), .152, .016, 30, 6, sx=1., sz=.74)]
    mk('jj_skirt', solid(pr, .006, 2), 2200, SKIRT, .7, hem=(.1,))
    # lower legs under the skirt and dark brown ankle boots with a little block heel
    pr = []
    for S in ('Left', 'Right'):
        k, f = P(S + 'Leg'), P(S + 'Foot'); pr.append(capsule(k, Vector((f.x, .2, f.z)), .052, .04))
    mk('jj_legs', solid(pr, .006, 2), 400, SKIN, .55)
    pr = []
    for S in ('Left', 'Right'):
        f, te = P(S + 'Foot'), P(S + 'Toe_End'); d = Vector((te.x - f.x, 0, te.z - f.z)); L = d.length; d.normalize(); x = f.x
        at = lambda t, y: Vector((x, y, f.z)) + d * (t * L)
        pr += [capsule(Vector((x, .06, f.z - .01)), Vector((x, .22, f.z - .006)), .05, .046), ellipsoid(at(.45, .05), (.048, .045, .1)), ellipsoid(at(1.0, .042), (.045, .036, .06)),
               ellipsoid(at(-.25, .03), (.042, .032, .042))]
    mk('jj_boots', solid(pr, .005, 2), 900, BOOT, .45)
    pr = []
    for S in ('Left', 'Right'):
        f, te = P(S + 'Foot'), P(S + 'Toe_End'); d = Vector((te.x - f.x, 0, te.z - f.z)); L = d.length; d.normalize(); x = f.x
        pr += [capsule(Vector((x, .012, f.z)) + d * (-.32 * L), Vector((x, .012, f.z)) + d * (1.15 * L), .05, .05)]
    mk('jj_soles', solid(pr, .005, 1, floor=False), 200, '#2a1a14', .6)
    # hands: a soft palm and five chunky fingers that follow her finger joints
    B = Buf()
    for S in ('Left', 'Right'):
        h, m1 = P(S + 'Hand'), P(S + 'HandMiddle1'); ax = (m1 - h).normalized()
        q = Vector((0, 1, 0)).rotation_difference(ax)
        v, f = ellipsoid(h + ax * .042, (.017, .045, .036), 14, 9, q=q); B.add(v, f, SKIN, FIX, .55)
        v, f = capsule(P(S + 'ForeArm').lerp(h, .8), h + ax * .01, .032, .03, 12); B.add(v, f, SKIN, FIX, .55)
        for fn in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'):
            ks = [k for k in (S + 'Hand' + fn + str(i) for i in (1, 2, 3, 4)) if k in J]
            if len(ks) < 2: continue
            pts = [P(k) for k in ks]
            if fn == 'Thumb': pts[0] = h.lerp(pts[0], .55)
            else:  # relaxed: each joint bends a little towards the palm
                side = (P(S + 'HandIndex1') - P(S + 'HandPinky1')).normalized(); fwd = (m1 - h).normalized(); palm = side.cross(fwd).normalized()
                if palm.x * (1 if S == 'Left' else -1) > 0: palm = -palm
                pts = [p + palm * (.0 if i == 0 else .006 * i * i) for i, p in enumerate(pts)]
            r = .0105 if fn != 'Pinky' else .009
            v, f = chain(pts, r, r * .9, 8); B.add(v, f, SKIN, FIX, .55)
    mkb('jj_hands', B, 'hands')

# ---------------- face (rides on the head) and hair ----------------
def onhead(bvh, x, y, push=0.):
    y = y + DY
    loc, nor, i, d = bvh.ray_cast(Vector((x, y, .5)), Vector((0, 0, -1)), 1.)
    if loc is None: return Vector((x, y, .1)), Vector((0, 0, 1))
    return Vector(loc) + Vector(nor) * push, Vector(nor)
def dome(B, bvh, x, y, rw, rh, depth, col, rough, push=0., seg=16, tilt=0.):
    c, n = onhead(bvh, x, y, push); q = Vector((0, 0, 1)).rotation_difference(n) @ Quaternion((0, 0, 1), tilt)
    v = []; f = []; R_ = 5
    for j in range(R_ + 1):
        t = j / R_; r = math.cos(t * math.pi / 2); z = math.sin(t * math.pi / 2) * depth
        for i in range(seg):
            a = math.tau * i / seg; v.append(tuple(c + q @ Vector((rw * max(r, .001) * math.cos(a), rh * max(r, .001) * math.sin(a), z - depth * .4))))
    for j in range(R_):
        for i in range(seg): a = j * seg + i; b = j * seg + (i + 1) % seg; f.append((a, b, b + seg, a + seg))
    f.append(tuple(reversed(range(seg)))); B.add(v, orient(v, f, c - n * .05), col, FIX, rough)
def arc(B, bvh, x0, x1, y0, ym, th, col, rough, n=10, push=.002, th1=None):
    pts = []
    for i in range(n + 1):
        t = i / n; x = lerp(x0, x1, t); y = y0 + (ym - y0) * (1 - (2 * t - 1) ** 2); pts.append(onhead(bvh, x, y, push)[0])
    v, f = chain(pts, th, th1 if th1 is not None else th, 6); B.add(v, f, col, FIX, rough)
if 'h' in PHASE:
    from kitlib import bvh_of
    head = sc.objects['jj_head']; hv = [H.B2G(v.co) for v in head.data.vertices]; hf = [tuple(p.vertices) for p in head.data.polygons]; bvh = bvh_of(hv, hf)
    B = Buf(); ey = 1.572
    for s in (-1, 1):
        x = CX + s * .038
        dome(B, bvh, x, ey, .021, .024, .006, '#fbf8f4', .25)                          # eye white
        dome(B, bvh, x + s * .002, ey - .001, .0165, .019, .008, '#3b2418', .15, .0015)  # brown iris
        dome(B, bvh, x + s * .002, ey - .001, .0095, .011, .006, '#120a07', .1, .003)    # pupil
        dome(B, bvh, x + .006, ey + .008, .0055, .006, .003, '#ffffff', .05, .007)
        dome(B, bvh, x - .0065, ey - .009, .0028, .0028, .002, '#ffffff', .05, .007)
        arc(B, bvh, x - s * .024, x + s * .025, ey + .012, ey + .027, .0036, '#1a100c', .5, push=.003)          # upper lash line
        for k in range(3):                                                                                     # lash flicks at the outer corner
            bx = x + s * (.017 + k * .0055); c0, n0 = onhead(bvh, bx, ey + .019 - k * .004, .003)
            v, f = chain([c0, c0 + Vector((s * .008, .006 - k * .002, .004))], .0022, .0012, 5); B.add(v, f, '#1a100c', FIX, .5)
        arc(B, bvh, x - s * .02, x + s * .023, ey + .042, ey + .05, .0042, '#3a261b', .7, push=.002, th1=.0026)    # soft brow
        dome(B, bvh, CX + s * .066, 1.536, .018, .011, .0015, '#f6a8ab', .7, .0005)                                 # rosy cheek
    # lips: a small red smile, fuller lower lip
    # a small, soft smile: one gently curved lip line with tapered ends and a hint of the upper lip above its middle
    pts = []
    for i in range(13):
        t = i / 12; x = CX + lerp(-.019, .019, t); y = 1.517 - .0075 * (1 - (2 * t - 1) ** 2) + .002 * (2 * t - 1) ** 4; pts.append(onhead(bvh, x, y, .0028)[0])
    v, f = chain(pts, .0016, .0016, 6, rf=lambda t: .55 + .45 * math.sin(math.pi * t)); B.add(v, f, '#b9485a', FIX, .45)
    pts = [onhead(bvh, CX + lerp(-.007, .007, i / 6), 1.5155 + .0015 * math.sin(math.pi * i / 6), .0024)[0] for i in range(7)]
    v, f = chain(pts, .0014, .0014, 5, rf=lambda t: .4 + .6 * math.sin(math.pi * t)); B.add(v, f, '#e08a92', FIX, .5)
    o = mkb('jj_face', B, 'head', 'h', 70.)
    # ---- hair: a soft curtain round the head that grows fuller towards her waist, with a middle part, then flat wavy
    # locks layered over it (front ones fall in front of her shoulders), every lock ending in a little curl
    def hy(y): return y + DY
    cap = ellipsoid((CX, hy(1.6), -.004), (HR[0] * 1.12, HR[1] * 1.12, HR[2] * 1.14), 28, 18)
    curtain = loft([(1.0, .16, .03, .09, -.085), (1.12, .178, .04, .1, -.08), (1.26, .182, .05, .104, -.07), (1.38, .165, .06, .108, -.05), (hy(1.52), .128, .075, .11, -.025), (hy(1.6), .112, .085, .108, -.008)], 30, CX,
                   wave=lambda j, a: 1. + .06 * math.sin(a * 9 + j * 1.7) * (1 - j / 6))
    cut = [ellipsoid((CX, hy(1.525), .128), (.081, .106, .1), 24, 16), ellipsoid((CX, hy(1.668), .124), (.0035, .045, .06)),
           loft([(1.0, .14, .15, .02, .07), (hy(1.45), .14, .15, .02, .07)], 20, CX)]
    mk('jj_hairmass', solid([cap, curtain], .0055, 7, cut=cut, floor=False), 3200, HAIR, .48, 'drape', job='h')
    B = Buf(); random.seed(4)
    def lock(top, out, L, r0, waves=1.6, amp=.02, col=HAIR, fwd=0., curl=1.):
        out = Vector(out).normalized(); tang = Vector((-out.z, 0, out.x)); pts = []; n = 14
        for i in range(n + 1):
            t = i / n; wv = math.sin(t * math.pi * 2 * waves + random.random() * .3) * amp * (.3 + t)
            pts.append(Vector(top) + out * (.012 + .05 * t) + tang * wv + Vector((0, -L * t, fwd * t)))
        e = pts[-1]; pts += [e + out * .006 * curl + Vector((0, .016 * curl, 0)) - Vector((0, 0, fwd * .02)), e + Vector((0, .028 * curl, 0)) - out * .014 * curl]
        v, f = chain(pts, r0, r0 * .62, 12, rf=lambda t: 1. + .18 * math.sin(t * math.pi)); B.add(v, f, col, FIX, .48)
    for s_ in (-1, 1):
        # a soft side-swept fringe from the part down to the temple
        pts = [Vector((CX + s_ * .006, hy(1.692), .078)), Vector((CX + s_ * .034, hy(1.684), .084)), Vector((CX + s_ * .058, hy(1.664), .08)), Vector((CX + s_ * .079, hy(1.634), .07)),
               Vector((CX + s_ * .093, hy(1.598), .058)), Vector((CX + s_ * .1, hy(1.56), .045)), Vector((CX + s_ * .102, hy(1.525), .036))]
        v, f = chain(pts, .013, .009, 14, rf=lambda t: 1. + .3 * math.sin(t * math.pi)); B.add(v, f, HAIR, FIX, .48)
        # front locks frame the face and fall in front of her shoulders, with a soft wave
        lock((CX + s_ * .112, hy(1.575), .035), (s_, 0, .45), .5, .032, 1.7, .026, fwd=.03)
        lock((CX + s_ * .124, hy(1.54), .01), (s_, 0, .25), .46, .034, 1.5, .028, HAIR2, fwd=.05)
        lock((CX + s_ * .128, hy(1.51), -.02), (s_, 0, .05), .42, .036, 1.6, .026)
    for k in range(12):  # full and wavy down her back
        a = math.pi * (.66 + .68 * k / 11); dx, dz = math.sin(a), math.cos(a)
        lock((CX + dx * .1, hy(1.53) - .03 * random.random(), dz * .1 - .025), (dx, 0, dz), .52 + .08 * random.random(), .04, 1.4 + random.random() * .4, .022, HAIR if k % 2 else HAIR2)
    mkb('jj_locks', B, 'drape', 'h', 70.)

# ---------------- weights and export ----------------
WF = {'head': lambda g: [('Head', 1.)],
      'headneck': lambda g: [('Head', 1.)] if g[1] > 1.44 else [('Head', sstep(1.38, 1.44, g[1])), ('Neck', 1 - sstep(1.38, 1.44, g[1]))],
      'drape': lambda g: (lambda t, t2: [('Head', 1 - t), ('Neck', t * (1 - t2) * .6), ('Spine2', t * (1 - t2) * .4 + t * t2 * .6), ('Spine1', t * t2 * .4)])(sstep(1.47, 1.34, g[1]), sstep(1.3, 1.1, g[1]))}
def w_hands(g):
    """hands ride on the hand bone; the wrist blends into the forearm"""
    S = 'Left' if g[0] > 0 else 'Right'; e, h = P(S + 'ForeArm'), P(S + 'Hand'); ax = h - e; t = (Vector(g) - e).dot(ax) / ax.length_squared
    k = sstep(.72, .98, t); return [(S + 'Hand', k), (S + 'ForeArm', 1 - k)]
WF['hands'] = w_hands
result = {'phase': PHASE, 'parts': sorted(o.name for o in sc.objects if o.name.startswith('jj_'))}
if 'w' in PHASE:
    objs = [o for o in sc.objects if o.type == 'MESH' and o.name.startswith('jj_') and not o.get('fig')]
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
        result['shots'] = H.preview(sc, figs, [('juju_full.png', (.9, 1.1, 3.6), (0, .85, 0), 40), ('juju_face.png', (0.02, 1.53, .7), (0, 1.5, 0), 60), ('juju_34.png', (.45, 1.55, .6), (0, 1.48, 0), 55),
                                                ('juju_back.png', (-.8, 1.3, -2.4), (0, 1.0, 0), 45)], SHOT)
        H.clear(sc, lambda o: o.get('fig'))
        for o in objs: o.hide_render = False
    if globals().get('EXPORT'):
        j, tris, size = H.export_hero(sc, objs, arm, EXPORT, 'juju_fn')
        result.update(export=EXPORT, tris=tris, bytes=size)
