# Cartoon ("style B") people kit for Our Little World: chunky, toy-like bodies on Juju's Mixamo skeleton.
# Same part names and colour-slot convention as build_people.py (ppl_<part>_<lod>, uv.x = slot/16, uv.y = roughness),
# so the game bakes one skinned mesh per look exactly as before; people_v20.js swaps this kit in when Look = Cartoon.
# Extra parts: glasses, scarf, wrap (shoulder shawl), sole (white shoe soles), cuffs, belt, hijab (wrapped shayla), cap.
# Run inside Blender (shared session): builds only in scene "style_people", never saves, never resets the file.
#   EXPORT=<path to kit_people_fn.glb>  -> build all parts (2 LODs), weight, export
#   LINEUP=<png path>                   -> build, then pose a line-up of looks and render it
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Quaternion, Matrix
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
sys.path.insert(0, KIT)
import importlib, kitlib
importlib.reload(kitlib)
from kitlib import Buf, buf_object, lathe_y, lathe_x, raw_object, evaluated, kill, mesh_data, decimate, sstep, lerp, srgb, B2G, G2B

SCN = 'style_people'
sc = bpy.data.scenes.get(SCN) or bpy.data.scenes.new(SCN)
if bpy.context.window: bpy.context.window.scene = sc
kitlib.link = lambda o: (sc.collection.objects.link(o), o)[1]
PHASE = globals().get('PHASE', 'fmxw')   # f: women's bodies, m: men's, x: hair and extras, w: weights + export / line-up
def clear(pred):
    for o in list(sc.objects):
        if not pred(o): continue
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        try:
            if d is not None and d.users == 0:
                (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.armatures).remove(d)
        except Exception:
            pass
if PHASE == 'fmxw': clear(lambda o: True)
else: clear(lambda o: (o.get('job') or '#') in PHASE or o.get('fig') or (o.type == 'MESH' and not o.name.startswith('ppl_') and o.name != 'pp_ground'))

SLOT = dict(skin=0, top=1, sleeve=2, bottom=3, leg=4, shoe=5, hair=6, coat=7, fixed=8, accent=9, lip=10, sole=11, scarf=12, frame=13, wrap=14, cover=15)
J = {}
def P(n): return Vector(J['mixamorig:' + n])
CX = .0033

# ---------- closed primitives (game coords) ----------
def ellipsoid(c, r, seg=16, rings=10, q=None):
    prof = [(max(.0004, math.sin(math.pi * i / rings)), -math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    v, f = lathe_y(prof, seg, cap_top=True, cap_bot=True); out = []
    for p in v:
        w = Vector((p[0] * r[0], p[1] * r[1], p[2] * r[2]))
        if q is not None: w = q @ w
        out.append(tuple(w + Vector(c)))
    return out, f
def capsule(a, b, ra, rb, seg=14, sx=1., sz=1.):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length; n = 4; prof = []
    for i in range(n + 1):
        t = -math.pi / 2 + math.pi / 2 * i / n; prof.append((max(.0004, ra * math.cos(t)), ra * math.sin(t)))
    for i in range(n + 1):
        t = math.pi / 2 * i / n; prof.append((max(.0004, rb * math.cos(t)), L + rb * math.sin(t)))
    v, f = lathe_y(prof, seg, cap_top=True, cap_bot=True); q = Vector((0, 1, 0)).rotation_difference(d.normalized())
    return [tuple(a + q @ Vector((p[0] * sx, p[1], p[2] * sz))) for p in v], f
def loft(rings, seg=24, cx=CX, wave=None):
    """rings: (y, rx, rzF, rzB[, zc]) bottom->top; elliptical sections, closed. wave(i_ring, angle) -> radius factor"""
    v = []; f = []; n = seg
    for j, r in enumerate(rings):
        y, rx, zf, zb = r[:4]; zc = r[4] if len(r) > 4 else -.012
        for i in range(n):
            a = math.tau * i / n; s, c = math.sin(a), math.cos(a); k = wave(j, a) if wave else 1.
            v.append((cx + rx * s * k, y, zc + (zf if c > 0 else zb) * c * k))
    for j in range(len(rings) - 1):
        for i in range(n): a = j * n + i; b = j * n + (i + 1) % n; f.append((a, b, b + n, a + n))
    f.append(tuple((len(rings) - 1) * n + i for i in range(n))); f.append(tuple(reversed(range(n))))
    return v, f
def torus(c, R, r, seg=20, rs=8, axis=(0, 1, 0), sx=1., sz=1.):
    v = []; f = []
    for i in range(seg):
        a = math.tau * i / seg
        for j in range(rs):
            b = math.tau * j / rs; rr = R + r * math.cos(b)
            v.append(Vector((rr * math.sin(a) * sx, r * math.sin(b), rr * math.cos(a) * sz)))
    for i in range(seg):
        for j in range(rs):
            a = i * rs + j; b = ((i + 1) % seg) * rs + j; c2 = ((i + 1) % seg) * rs + (j + 1) % rs; d = i * rs + (j + 1) % rs
            f.append((a, d, c2, b))
    # orient every quad away from the tube's own centre line
    out = []
    for ff in f:
        i = ff[0] // rs; a_ = math.tau * i / seg; ctr = Vector((R * math.sin(a_) * sx, 0, R * math.cos(a_) * sz))
        P_ = [v[k] for k in ff]; nn = (P_[1] - P_[0]).cross(P_[3] - P_[0]); m_ = sum(P_, Vector()) / 4
        out.append(ff if nn.dot(m_ - ctr) > 0 else tuple(reversed(ff)))
    q = Vector((0, 1, 0)).rotation_difference(Vector(axis).normalized())
    return [tuple(Vector(c) + q @ p) for p in v], out
def join(prims):
    v = []; f = []
    for pv, pf in prims:
        o = len(v); v += pv; f += [tuple(i + o for i in ff) for ff in pf]
    return v, f

def solid(prims, voxel=.006, smooth=2, cut=None, floor=True):
    v, f = join(prims); o = raw_object('pp_tmp', v, f)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.adaptivity = 0.
    if smooth:
        s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = smooth
    e = evaluated(o, 'pp_sol'); kill(o)
    if cut:
        cv, cf = join(cut); co = raw_object('pp_cut', cv, cf); cm = co.modifiers.new('r', 'REMESH'); cm.mode = 'VOXEL'; cm.voxel_size = voxel; cm.adaptivity = 0.
        ce = evaluated(co, 'pp_cutE'); kill(co)
        b = e.modifiers.new('b', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = ce; b.solver = 'EXACT'
        e2 = evaluated(e, 'pp_sol2'); kill(e, ce); e = e2
        s = e.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = 1; e2 = evaluated(e, 'pp_sol3'); kill(e); e = e2
    bm = bmesh.new(); bm.from_mesh(e.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    if floor:
        for vv in bm.verts:
            if vv.co.z < .004: vv.co.z = .004
    bm.to_mesh(e.data); bm.free()
    return e

def cut_hem(v, f, y, pred=None):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in v]
    for ff in f:
        try: bm.faces.new([vs[i] for i in ff])
        except ValueError: pass
    bm.verts.ensure_lookup_table()
    if pred is None: geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    else:
        fs = [fa for fa in bm.faces if pred(fa.calc_center_median())]; es = {e for fa in fs for e in fa.edges}; vv = {x for fa in fs for x in fa.verts}
        geom = list(vv) + list(es) + fs
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, y, 0), plane_no=(0, -1, 0), clear_outer=True, clear_inner=False)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update(); out = ([tuple(x.co) for x in bm.verts], [tuple(x.index for x in fa.verts) for fa in bm.faces]); bm.free(); return out

def finish(e, tris):
    e = decimate(e, tris); v, f, _ = mesh_data(e); kill(e); return v, f

# ---------- chunky body measurements (wider and rounder than build_people) ----------
SEX = {
 'f': dict(sh=.06, ua=(.057, .049), fa=(.048, .039), neck=.066, th=(.095, .066), ca=(.064, .046), hand=1.35, shoe=.05,
   torso=[(.88, .165, .112, .118), (.96, .182, .122, .130), (1.03, .165, .112, .116), (1.10, .140, .104, .100), (1.18, .146, .118, .102), (1.24, .156, .124, .106), (1.30, .162, .110, .106), (1.345, .148, .088, .094), (1.375, .078, .060, .064)]),
 'm': dict(sh=.07, ua=(.067, .057), fa=(.056, .045), neck=.074, th=(.094, .07), ca=(.066, .049), hand=1.45, shoe=.056,
   torso=[(.88, .165, .116, .118), (.96, .175, .124, .126), (1.03, .168, .12, .116), (1.10, .164, .12, .11), (1.18, .176, .126, .112), (1.25, .19, .13, .114), (1.31, .196, .118, .112), (1.35, .178, .092, .098), (1.38, .084, .066, .07)]),
}
def grow(rings, g, y0=None, y1=None):
    out = []
    for r in rings:
        if (y0 is not None and r[0] < y0 - 1e-6) or (y1 is not None and r[0] > y1 + 1e-6): continue
        out.append((r[0], r[1] + g, r[2] + g, r[3] + g))
    return out
def ring_at(rings, y):
    for a, b in zip(rings, rings[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0]); return tuple(lerp(a[k], b[k], t) for k in range(4))
    return rings[0] if y < rings[0][0] else rings[-1]
def sides(): return (('Left', 1), ('Right', -1))

# the big toy head: skull + full cheeks, a button nose, rounded ears
HDY = -.05  # the whole head sits a little lower on a short, thick neck
HC = Vector((CX, 1.585, .004)); HR = (.112, .118, .108)
def prims_head(sx):
    B = SEX[sx]; pr = []
    pr.append(capsule((CX, 1.33, -.022), (CX, 1.49, -.004), B['neck'], B['neck'] * .95))
    pr.append(ellipsoid(HC, HR, seg=24, rings=16))
    pr.append(ellipsoid((CX, 1.548, .03), (.098 if sx == 'f' else .104, .078, .085), seg=22, rings=14))  # cheeks and chin
    pr.append(ellipsoid((CX, 1.565, .112), (.017, .015, .015), seg=12, rings=8))  # nose
    for s in (-1, 1): pr.append(ellipsoid((CX + s * .111, 1.575, -.004), (.017, .03, .024), seg=12, rings=8))
    return pr
def prims_hands(sx):
    B = SEX[sx]; k = B['hand']; pr = []
    for S, s in sides():
        fa, h, m1, m4, t3 = P(S + 'ForeArm'), P(S + 'Hand'), P(S + 'HandMiddle1'), P(S + 'HandMiddle4'), P(S + 'HandThumb3')
        ax = (m1 - h).normalized(); side = ax.cross(Vector((0, 0, 1))).normalized(); q = Vector((0, 1, 0)).rotation_difference(ax)
        pr.append(capsule(fa.lerp(h, .72), h, B['fa'][1] + .003, B['fa'][1] * .95))
        c = h + ax * .045 * k
        pr.append(ellipsoid(c, (.021 * k, .042 * k, .036 * k), q=q, seg=14, rings=9))  # palm
        for j, o in enumerate((-1.1, -.37, .37, 1.1)):  # four chunky fingers, slightly curled
            base = c + ax * .03 * k + q @ Vector((0, 0, o * .0165 * k)); L = (.052, .06, .057, .046)[j] * k
            tip = base + ax * L * .8 + Vector((0, 0, .01)) + q @ Vector((-.012 * k, 0, 0))
            pr.append(capsule(base, tip, .0105 * k, .0095 * k, seg=8))
        tb = h + ax * .02 * k + Vector((0, 0, .022 * k))
        pr.append(capsule(tb, t3 + (t3 - h).normalized() * .012 * k, .012 * k, .0105 * k, seg=8))
    return pr
def prims_arms(sx):
    B = SEX[sx]; pr = []
    for S, s in sides():
        a, e, h = P(S + 'Arm'), P(S + 'ForeArm'), P(S + 'Hand')
        pr.append(capsule(a.lerp(e, .2), e, B['ua'][0], B['ua'][1])); pr.append(capsule(e, e.lerp(h, .82), B['fa'][0], B['fa'][1] - .002))
    return pr
def prims_top(sx, sleeve):
    B = SEX[sx]; g = .012; pr = []; hem = .915 if sx == 'f' else .905
    rs = grow(B['torso'], g, y0=.96); r0 = ring_at(B['torso'], hem); h0 = (r0[1] + g + .012, r0[2] + g + .012, r0[3] + g + .012); rs = [(hem - .05,) + h0, (hem,) + h0] + rs
    rs[-1] = (rs[-1][0] + .014, rs[-1][1] - .004, rs[-1][2] - .002, rs[-1][3] - .002)
    pr.append(loft(rs))
    pr.append(torus((CX, 1.372, -.016), .064 if sx == 'f' else .074, .013, axis=(0, 1, .25), sz=.9))  # crew collar
    for S, s in sides():
        a, e, h = P(S + 'Arm'), P(S + 'ForeArm'), P(S + 'Hand')
        pr.append(ellipsoid(a + Vector((-s * .006, -.004, 0)), (B['sh'] + g, B['sh'] + g - .004, B['sh'] + g)))
        if sleeve == 'long':
            pr.append(capsule(a, e, B['ua'][0] + g, B['ua'][1] + g)); pr.append(capsule(e, e.lerp(h, .86), B['fa'][0] + g, B['fa'][1] + g + .004))
            pr.append(torus(e.lerp(h, .84), B['fa'][1] + g + .002, .009, axis=tuple(h - e)))  # cuff roll
        else:
            pr.append(capsule(a, a.lerp(e, .55), B['ua'][0] + g + .004, B['ua'][0] + g + .007))
    return pr
def prims_trousers(sx):
    B = SEX[sx]; g = .008; pr = []; top = 1.06 if sx == 'f' else 1.04
    T = B['torso']; r88 = ring_at(T, .88); r92 = ring_at(T, .925); r96 = ring_at(T, .965); r03 = ring_at(T, 1.03); rt = ring_at(T, top); tk = -.004
    rs = [(.84, (r88[1] + g) * .93, r88[2] + g, r88[3] + g), (.88, r88[1] + g, r88[2] + g, r88[3] + g), (.925, r92[1] + g, r92[2] + g, r92[3] + g),
          (.965, r96[1] + tk, r96[2] + tk, r96[3] + tk), (1.03, r03[1] + tk, r03[2] + tk, r03[3] + tk), (top, rt[1] + tk, rt[2] + tk, rt[3] + tk)]
    pr.append(loft(rs))
    for S, s in sides():
        u, k, f = P(S + 'UpLeg'), P(S + 'Leg'), P(S + 'Foot'); hem = Vector((f.x, .12, f.z + .006))
        pr.append(capsule(u + Vector((0, -.035, -.005)), k, B['th'][0] + g - .006, B['th'][1] + g)); pr.append(capsule(k, hem, B['th'][1] + g, B['th'][1] + g - .006))
        pr.append(torus((f.x, .135, f.z + .006), B['th'][1] + g - .004, .012))  # rolled cuff
    return pr
def prims_skirt(hem):
    r0 = (.245 if hem < .3 else .222, .185 if hem < .3 else .165, .19 if hem < .3 else .17); rs = [(hem - .05,) + r0, (hem,) + r0]
    for r in [(.52, .218, .162, .168), (.80, .2, .142, .148), (.925, .178, .122, .128), (.97, .168, .114, .12), (1.06, .124, .094, .091)]:
        if r[0] > hem + .05: rs.append(r)
    wave = lambda j, a: 1. + (.06 * math.sin(a * 7) if j < 3 else 0.)  # soft folds at the hem
    return [loft(rs, seg=28, wave=wave)]
def prims_legs(sx):
    B = SEX[sx]; pr = []
    for S, s in sides():
        k, f = P(S + 'Leg'), P(S + 'Foot')
        pr.append(capsule(k + Vector((0, .13, 0)), k, B['th'][1] + .004, B['th'][1])); pr.append(capsule(k, Vector((f.x, .11, f.z)), B['ca'][0] * .96, B['ca'][1]))
        pr.append(ellipsoid(k.lerp(f, .3) + Vector((0, 0, -.014)), (B['ca'][0] * .95, .10, B['ca'][0])))
    return pr
def prims_shoes(sx):
    """big round toy sneakers (the white sole is its own part)"""
    B = SEX[sx]; w = B['shoe']; pr = []
    for S, s in sides():
        f, te = P(S + 'Foot'), P(S + 'Toe_End'); x = f.x; d = Vector((te.x - f.x, 0, te.z - f.z)); L = d.length; d.normalize()
        def at(t, y): return Vector((x, y, f.z)) + d * (t * L)
        pr.append(ellipsoid(at(-.2, .07), (w, .06, .065))); pr.append(ellipsoid(at(.45, .062), (w * 1.08, .052, .1))); pr.append(ellipsoid(at(1.05, .058), (w * 1.05, .048, .068)))
        pr.append(capsule(Vector((x, .08, f.z - .01)), Vector((x, .16, f.z - .006)), w * .95, w * .9))
    return pr
def prims_sole(sx):
    B = SEX[sx]; w = B['shoe']; pr = []
    for S, s in sides():
        f, te = P(S + 'Foot'), P(S + 'Toe_End'); x = f.x; d = Vector((te.x - f.x, 0, te.z - f.z)); L = d.length; d.normalize()
        def at(t, y): return Vector((x, y, f.z)) + d * (t * L)
        pr.append(capsule(at(-.32, .026), at(1.22, .026), w * 1.1, w * 1.08, sx=1., sz=1.))
    return pr
def prims_robe(sx):
    B = SEX[sx]; pr = []
    if sx == 'f':  # abaya: flowing, wider at the hem, wide sleeves
        rs = [(.02, .27, .205, .205), (.065, .27, .205, .205), (.4, .235, .175, .175), (.8, .205, .15, .15), (1.0, .19, .136, .132), (1.15, .168, .128, .114), (1.28, .175, .12, .11), (1.345, .158, .094, .098), (1.378, .082, .062, .066)]; sl = (.064, .072, .092)
        wave = lambda j, a: 1. + (.05 * math.sin(a * 6) if j < 3 else 0.)
    else:          # kandura: straight and long
        rs = [(.06, .21, .16, .16), (.11, .21, .16, .16), (.5, .196, .145, .145), (.8, .186, .136, .134), (1.0, .182, .132, .126), (1.18, .186, .132, .114), (1.30, .198, .124, .114), (1.35, .18, .096, .1), (1.385, .088, .07, .074)]; sl = (.07, .062, .056)
        wave = None
    pr.append(loft(rs, seg=28, wave=wave))
    for S, s in sides():
        a, e, h = P(S + 'Arm'), P(S + 'ForeArm'), P(S + 'Hand')
        pr.append(ellipsoid(a + Vector((-s * .004, -.004, 0)), (B['sh'] + .016, B['sh'] + .012, B['sh'] + .016)))
        pr.append(capsule(a, e, sl[0], sl[1])); pr.append(capsule(e, e.lerp(h, .88), sl[1], sl[2]))
    if sx == 'm': pr.append(torus((CX, 1.384, -.012), .078, .012, axis=(0, 1, .25)))  # collar band
    return pr
def prims_coat(sx, hem):
    B = SEX[sx]; g = .022; pr = []; rs = grow(B['torso'], g, y0=1.03)
    rb = ring_at(B['torso'], .96); l0 = (rb[1] + g + .03, rb[2] + g + .035, rb[3] + g + .035); low = [(hem - .05,) + l0, (hem,) + l0]
    if hem < .86: low.append((.92, rb[1] + g + .014, rb[2] + g + .018, rb[3] + g + .018))
    pr.append(loft(low + rs))
    for S, s in sides():
        a, e, h = P(S + 'Arm'), P(S + 'ForeArm'), P(S + 'Hand')
        pr.append(ellipsoid(a + Vector((-s * .006, -.002, 0)), (B['sh'] + g, B['sh'] + g - .004, B['sh'] + g)))
        pr.append(capsule(a, e, B['ua'][0] + g - .003, B['ua'][1] + g - .003)); pr.append(capsule(e, e.lerp(h, .85), B['fa'][0] + g - .004, B['fa'][1] + g + .002))
        pr.append(torus(e.lerp(h, .83), B['fa'][1] + g + .002, .012, axis=tuple(h - e)))
        # lapels: a fat roll from the neck down to the chest on each side
        pr.append(capsule((CX + s * .055, 1.37, .07), (CX + s * .02, 1.2, .135 if sx == 'm' else .14), .018, .012))
    pr.append(capsule((CX, 1.375, -.02), (CX, 1.41, -.016), .074 if sx == 'f' else .084, .068 if sx == 'f' else .078))
    return pr

# ---- hair and head covers ----
def face_cut(w=.085, h=.1, yc=1.545, zc=.14): return [ellipsoid((CX, yc, zc), (w, h, .09), seg=20, rings=14)]
def cap(k, dy=0., dz=0.): return ellipsoid((CX, HC.y + dy, HC.z + dz), (HR[0] * k, HR[1] * k, HR[2] * k), seg=22, rings=14)
def prims_hair(kind, sx='f'):
    pr = []; cut = None
    if kind == 'short':
        pr.append(cap(1.07, .008, -.006))
        for i, (x, y, z, r) in enumerate(((-.05, 1.69, .07, .045), (.0, 1.705, .074, .05), (.05, 1.695, .066, .045), (.075, 1.665, .05, .04), (-.08, 1.66, .045, .036))):
            pr.append(ellipsoid((CX + x, y, z), (r * 1.15, r * .72, r * .95)))  # chunky swept fringe
        pr.append(ellipsoid((CX, 1.585, -.06), (.112, .095, .07)))
        cut = [ellipsoid((CX, 1.53, .13), (.1, .118, .1), seg=20, rings=14), ellipsoid((CX, 1.44, -.02), (.16, .07, .16))]
        for s in (-1, 1): cut.append(ellipsoid((CX + s * .118, 1.565, .0), (.03, .05, .045)))
    elif kind in ('long', 'bun', 'pony'):
        pr.append(cap(1.085, .008, -.006)); pr.append(ellipsoid((CX, 1.57, -.06), (.12, .1, .076)))
        # a big soft side-swept fringe
        pr.append(ellipsoid((CX + .025, 1.682, .075), (.088, .034, .05), q=Quaternion((0, 0, 1), -.28) @ Quaternion((1, 0, 0), .5)))
        pr.append(ellipsoid((CX - .06, 1.67, .07), (.05, .03, .042), q=Quaternion((0, 0, 1), .4)))
        if kind == 'long':
            pr.append(loft([(1.25, .118, .036, .06, -.112), (1.36, .128, .05, .066, -.09), (1.48, .118, .06, .07, -.066), (1.6, .09, .05, .06, -.055)], seg=18))
            for s in (-1, 1):
                pr.append(capsule((CX + s * .1, 1.59, .0), (CX + s * .115, 1.34, .028), .036, .03))
                pr.append(ellipsoid((CX + s * .112, 1.33, .03), (.034, .03, .034)))  # curled-in ends
            for s in (-1, 0, 1): pr.append(ellipsoid((CX + s * .07, 1.255, -.09), (.05, .035, .04)))
        else:
            for s in (-1, 1): pr.append(capsule((CX + s * .104, 1.6, .0), (CX + s * .108, 1.5, -.004), .026, .018))
            if kind == 'bun':
                pr.append(ellipsoid((CX, 1.7, -.075), (.068, .062, .062)))
                pr.append(torus((CX, 1.67, -.068), .05, .012, axis=(0, .7, -.7)))
            else:
                pr.append(ellipsoid((CX, 1.66, -.105), (.034, .034, .03)))
                pr.append(capsule((CX, 1.65, -.125), (CX, 1.5, -.16), .042, .034)); pr.append(capsule((CX, 1.5, -.16), (CX + .01, 1.38, -.14), .034, .016))
        cut = [ellipsoid((CX, 1.53, .136), (.092, .118, .096), seg=20, rings=14)]
    elif kind == 'shayla':  # hijab: wraps the head, frames the face, drapes over shoulders and chest
        pr.append(cap(1.12, .012, -.01))
        pr.append(loft([(1.25, .2, .17, .14, -.01), (1.3, .19, .16, .13, -.01), (1.37, .15, .13, .115, -.01), (1.44, .118, .118, .11, -.006), (1.52, .112, .112, .108, -.002)], seg=28))
        cut = [ellipsoid((CX, 1.548, .145), (.078, .098, .09), seg=20, rings=14)]
    elif kind == 'ghutra':
        pr.append(cap(1.1, .012, -.008)); pr.append(loft([(1.33, .19, .03, .115, -.06), (1.42, .172, .06, .118, -.048), (1.53, .13, .08, .11, -.03), (1.64, .1, .09, .1, -.01)], seg=20))
        cut = [ellipsoid((CX, 1.53, .15), (.088, .125, .1), seg=20, rings=14)]
    elif kind == 'beard':  # short full beard round the jaw
        pr.append(ellipsoid((CX, 1.515, .035), (.1, .07, .088))); pr.append(ellipsoid((CX, 1.488, .07), (.05, .032, .04)))
        cut = [ellipsoid((CX, 1.62, .03), (.25, .07, .25)), ellipsoid((CX, 1.53, -.1), (.25, .25, .1)), ellipsoid((CX, 1.528, .125), (.03, .011, .03))]
    elif kind == 'cap':  # knitted winter hat with a bobble
        pr.append(cap(1.12, .03, -.006)); pr.append(torus((CX, 1.64, .0), .118, .02, axis=(0, 1, .12), sx=.98, sz=.97))
        pr.append(ellipsoid((CX, 1.755, -.01), (.036, .034, .036)))
        cut = [ellipsoid((CX, 1.5, .0), (.3, .13, .3))]
    return pr, cut

# ---------- weights ----------
def manual_weights(o, arm, fn):
    for n in ('Head', 'Neck', 'Spine2', 'Spine1', 'Spine', 'Hips', 'LeftUpLeg'): o.vertex_groups.new(name='mixamorig:' + n)
    for v in o.data.vertices:
        g = B2G(v.co)
        for n, w in fn(g):
            if w > 1e-4: o.vertex_groups['mixamorig:' + n].add([v.index], w, 'REPLACE')
    m = o.modifiers.new('arm', 'ARMATURE'); m.object = arm; o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted()
def w_head(g): return [('Head', 1.)]
def w_drape(g):
    t = sstep(1.47, 1.36, g[1]); t2 = sstep(1.40, 1.30, g[1]); return [('Head', 1 - t), ('Neck', t * (1 - t2)), ('Spine2', t * t2)]
def w_neckwear(g):
    t = sstep(1.42, 1.3, g[1]); return [('Neck', 1 - t), ('Spine2', t)]
def auto_weights(objs, arm):
    for o in sc.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    return [o.name for o in objs if not any(len(v.groups) for v in o.data.vertices)]

# ---------- face: big glossy eyes, brows, smile, blush (proper little shapes riding on the head) ----------
def orient(v, f, c):
    vote = 0
    for ff in f:
        a, b, d = Vector(v[ff[0]]), Vector(v[ff[1]]), Vector(v[ff[2]]); m = sum((Vector(v[i]) for i in ff), Vector()) / len(ff)
        vote += 1 if (b - a).cross(d - a).dot(m - c) > 0 else -1
    return f if vote >= 0 else [tuple(reversed(x)) for x in f]
def face(sx, bvh, lod):
    B = Buf(); FX = SLOT['fixed'] / 16; f = sx == 'f'; seg = 12 if lod == 0 else 7
    def onhead(x, y, push=0.):
        y = y + HDY
        loc, nor, i, d = bvh.ray_cast(Vector((x, y, .4)), Vector((0, 0, -1)), 1.)
        if loc is None: return Vector((x, y, .1)), Vector((0, 0, 1))
        return Vector(loc) + Vector(nor) * push, Vector(nor)
    def dome(x, y, rw, rh, depth, col, rough, slot=None, push=0.):
        c, n = onhead(x, y, push); q = Vector((0, 0, 1)).rotation_difference(n)
        prof = [(rw * math.sin(math.pi / 2 * i / 4), depth * math.cos(math.pi / 2 * i / 4)) for i in range(5)]
        v = []; fs = []
        for j, (r, z) in enumerate(prof):
            for i in range(seg):
                a = math.tau * i / seg; v.append(tuple(c + q @ Vector((r * math.cos(a), r * math.sin(a) * rh / rw, z - depth * .6))))
        for j in range(len(prof) - 1):
            for i in range(seg): a = j * seg + i; b = j * seg + (i + 1) % seg; fs.append((a, b, b + seg, a + seg))
        fs.append(tuple(reversed(range(seg)))); B.add(v, orient(v, fs, c - n * .05), col, (slot if slot is not None else SLOT['fixed']) / 16, rough)
    def arc(x0, x1, y0, ym, th, col, rough, slot=None, n=7, push=.002):
        n = n if lod == 0 else max(3, n // 2)
        pts = []
        for i in range(n + 1):
            t = i / n; x = lerp(x0, x1, t); y = y0 + (ym - y0) * (1 - (2 * t - 1) ** 2); pts.append(onhead(x, y, push)[0])
        # one swept tube with rounded (tapered) ends
        sg = 6 if lod == 0 else 4; v = []; fs = []; m = len(pts)
        for i, pnt in enumerate(pts):
            d = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized(); nz = Vector((0, 0, 1)); sx = d.cross(nz).normalized(); sy = d.cross(sx).normalized()
            r = th * (1. if 0 < i < m - 1 else .55)
            for k in range(sg):
                a_ = math.tau * k / sg; v.append(tuple(pnt + sx * math.cos(a_) * r + sy * math.sin(a_) * r))
        for i in range(m - 1):
            for k in range(sg): a_ = i * sg + k; b_ = i * sg + (k + 1) % sg; fs.append((a_, b_, b_ + sg, a_ + sg))
        fs.append(tuple(range(sg))[::-1]); fs.append(tuple((m - 1) * sg + k for k in range(sg)))
        q0 = [Vector(v[i]) for i in fs[0]]; nn = (q0[1] - q0[0]).cross(q0[3] - q0[0])
        if nn.dot((q0[0] + q0[2]) / 2 - pts[0]) < 0: fs = [tuple(reversed(x)) for x in fs]
        B.add(v, fs, col, (slot if slot is not None else SLOT['fixed']) / 16, rough)
    ey = 1.585; ex = .043
    for s in (-1, 1):
        x = CX + s * ex
        dome(x, ey, .02, .027 if f else .024, .008, '#1d130e', .12)                     # big dark eye
        dome(x + s * -.006 + .002, ey + .01, .0065, .0065, .003, '#ffffff', .1, push=.007)  # catch-light
        dome(x - s * .004 - .002, ey - .011, .0032, .0032, .002, '#ffffff', .1, push=.007)
        arc(x - .02, x + .02, ey + .038, ey + .046, .0042 if f else .0055, '#ffffff', .7, SLOT['hair'])  # brow
        if f: arc(x + s * .014, x + s * .03, ey + .016, ey + .026, .0028, '#1d130e', .5, n=3)         # lash flick
        dome(CX + s * .072, 1.548, .02, .013, .002, '#ffffff', .6, SLOT['lip'], push=.0005)          # rosy cheek
    arc(CX - .026, CX + .026, 1.53, 1.517, .0045, '#6a2a2a', .5, n=8)   # smile
    return B

# ---------- build ----------
def build_all(arm):
    made = []; job = ['x']
    def add(name, e, tris, slot, wfn=None, extra=None, col='#ffffff', hem=None, rough=0., dy=0.):
        for lod in (0, 1):
            src = e.copy(); src.data = e.data.copy(); sc.collection.objects.link(src); v, f = finish(src, tris if lod == 0 else max(60, int(tris * .33)))
            if hem: v, f = cut_hem(v, f, *hem)
            if dy: v = [(p[0], p[1] + dy if p[1] > 1.43 else p[1] + dy * max(0., (p[1] - 1.36) / .07), p[2]) for p in v]
            b = Buf().add(v, f, col, slot / 16, rough)
            o = buf_object('ppl_%s_%d' % (name, lod), b, sharp=62.); o.name = 'ppl_%s_%d' % (name, lod); o['job'] = job[0]; o['wf'] = wfn or ''
            made.append((o, wfn))
            if extra:
                ex = extra(v, f, lod); nm = 'ppl_%s_%d' % (name.replace('head', 'face'), lod); eo = buf_object(nm, ex, sharp=70.); eo.name = nm; eo['job'] = job[0]; eo['wf'] = 'head'; made.append((eo, 'head'))
        kill(e)
    from kitlib import bvh_of
    for sx in [x for x in ('f', 'm') if x in PHASE]:
        job[0] = sx
        head = solid(prims_head(sx), voxel=.005, smooth=2, floor=False)
        add('head_' + sx, head, 1100, SLOT['skin'], dy=HDY, wfn='headneck', extra=lambda v, f, lod, sx=sx: face(sx, bvh_of(v, f), lod))
        add('hands_' + sx, solid(prims_hands(sx), voxel=.0045, smooth=1, floor=False), 520, SLOT['skin'])
        add('arms_' + sx, solid(prims_arms(sx), floor=False), 260, SLOT['skin'])
        hy = .915 if sx == 'f' else .905
        hp = lambda p: ((p.x - CX) / .25) ** 2 + ((p.z + .012) / .21) ** 2 < 1
        add('toplong_' + sx, solid(prims_top(sx, 'long'), floor=False), 900, SLOT['top'], hem=(hy, hp))
        add('topshort_' + sx, solid(prims_top(sx, 'short'), floor=False), 760, SLOT['top'], hem=(hy, hp))
        add('trousers_' + sx, solid(prims_trousers(sx)), 700, SLOT['bottom'])
        add('shoes_' + sx, solid(prims_shoes(sx), voxel=.005), 420, SLOT['shoe'])
        add('sole_' + sx, solid(prims_sole(sx), voxel=.005, floor=False), 160, SLOT['fixed'], col='#f4f1ea', rough=.6)
        add('robe_' + sx, solid(prims_robe(sx), voxel=.007), 1000, SLOT['top'], hem=(.065 if sx == 'f' else .11,))
        add('coat_' + sx, solid(prims_coat(sx, .62), voxel=.007, floor=False), 900, SLOT['coat'], hem=(.62,))
    if 'x' not in PHASE: return
    job[0] = 'x'
    add('blazer_f', solid(prims_coat('f', .87), voxel=.007, floor=False), 760, SLOT['coat'], hem=(.87, lambda p: ((p.x - CX) / .27) ** 2 + ((p.z + .012) / .22) ** 2 < 1))
    add('skirtlong', solid(prims_skirt(.15), voxel=.007), 560, SLOT['bottom'], hem=(.15,))
    add('skirtknee', solid(prims_skirt(.48), voxel=.007), 420, SLOT['bottom'], hem=(.48,))
    add('legs_f', solid(prims_legs('f')), 280, SLOT['leg'])
    for kind, sx, tris, wf in (('long', 'f', 700, 'drape'), ('bun', 'f', 560, 'head'), ('pony', 'f', 600, 'drape'), ('short', 'm', 560, 'head'),
                               ('shayla', 'f', 640, 'drape'), ('ghutra', 'm', 640, 'drape'), ('beard', 'm', 260, 'head'), ('cap', 'f', 420, 'head')):
        pr, cut = prims_hair(kind, sx); add('hair_' + kind, solid(pr, voxel=.005, smooth=2, cut=cut, floor=False), tris, SLOT['hair'], wfn=wf, dy=HDY)
    # scarf (cold places): a fat wrap round the neck with one end hanging down the chest
    scarf = [torus((CX, 1.375, -.012), .09, .038, axis=(0, 1, .2)), capsule((CX + .05, 1.36, .095), (CX + .075, 1.1, .15), .04, .036, sx=1.3, sz=.7),
             capsule((CX + .015, 1.36, .1), (CX + .01, 1.16, .155), .038, .034, sx=1.3, sz=.7)]
    add('scarf', solid(scarf, voxel=.005, floor=False), 420, SLOT['scarf'], wfn='neck')
    # shoulder wrap (Mama's): a soft shawl over both shoulders, knotted at the front
    wrap = [loft([(1.17, .235, .17, .162, -.015), (1.26, .24, .17, .162, -.015), (1.33, .22, .145, .142, -.015), (1.385, .14, .1, .1, -.015)], seg=28),
            ellipsoid((CX, 1.23, .13), (.04, .035, .03)), capsule((CX, 1.22, .13), (CX - .02, 1.08, .15), .03, .018), capsule((CX, 1.22, .13), (CX + .03, 1.1, .15), .028, .016)]
    add('wrap', solid(wrap, voxel=.006, floor=False), 520, SLOT['wrap'], wfn='neck')
    # belt with a buckle (men's trousers)
    for lod in (0, 1):
        b = Buf(); seg = 24 if lod == 0 else 12
        v, f = lathe_y([(.172, -.02), (.178, -.016), (.178, .016), (.172, .02)], seg); b.add([(CX + p[0], 1.0 + p[1], -.012 + p[2] * .76) for p in v], f, '#3a2418', SLOT['fixed'] / 16, .5)
        from kitlib import box as kbox
        v, f = kbox(CX, 1.0, .124, .05, .036, .012); b.add(v, f, '#d9b25a', SLOT['fixed'] / 16, .25)
        o = buf_object('ppl_belt_%d' % lod, b, sharp=40.); o.name = 'ppl_belt_%d' % lod; o['job'] = 'x'; o['wf'] = 'hips'
    # agal: the black double cord on the ghutra
    for lod in (0, 1):
        b = Buf(); seg = 18 if lod == 0 else 10
        for yy in (1.664, 1.682):
            v, f = torus((CX, yy, -.008), .118, .0085, seg=seg, rs=6 if lod == 0 else 4, axis=(0, 1, .18), sz=.95); b.add(v, f, '#111112', SLOT['fixed'] / 16, .55)
        b.v = [(p[0], p[1] + HDY, p[2]) for p in b.v]
        o = buf_object('ppl_agal_%d' % lod, b, sharp=50.); o.name = 'ppl_agal_%d' % lod; o['job'] = 'x'; o['wf'] = 'head'
    # glasses (Mama's): round frames on the big head
    for lod in (0, 1):
        b = Buf(); seg = 16 if lod == 0 else 9
        for s in (-1, 1):
            v, f = torus((CX + s * .045, 1.585, .113), .031, .0042, seg=seg, rs=5, axis=(0, 0, 1)); b.add(v, f, '#ffffff', SLOT['frame'] / 16, .3)
            v, f = capsule((CX + s * .076, 1.592, .102), (CX + s * .112, 1.592, .0), .004, .004, seg=5); b.add(v, f, '#ffffff', SLOT['frame'] / 16, .3)
        v, f = capsule((CX - .014, 1.592, .124), (CX + .014, 1.592, .124), .0035, .0035, seg=5); b.add(v, f, '#ffffff', SLOT['frame'] / 16, .3)
        b.v = [(p[0], p[1] + HDY, p[2]) for p in b.v]
        o = buf_object('ppl_glasses_%d' % lod, b, sharp=60.); o.name = 'ppl_glasses_%d' % lod; o['job'] = 'x'; o['wf'] = 'head'
    # shoulder bag: a rounded satchel with a flap and a strap across the body
    for lod in (0, 1):
        b = Buf(); hip = P('LeftUpLeg'); c = Vector((hip.x + .16, hip.y + .02, .0)); sg = 12 if lod == 0 else 7
        b.add(*ellipsoid(c, (.04, .085, .11), seg=sg, rings=7 if lod == 0 else 5), '#ffffff', SLOT['accent'] / 16, .5)
        b.add(*ellipsoid(c + Vector((.02, .045, 0)), (.03, .05, .105), seg=sg, rings=6 if lod == 0 else 4), '#ffffff', SLOT['accent'] / 16, .45)
        b.add(*ellipsoid(c + Vector((.045, .02, 0)), (.008, .012, .012), seg=6, rings=4), '#d9b25a', SLOT['fixed'] / 16, .25)
        sh = P('RightArm') + Vector((.03, .04, -.01)); pts = [c + Vector((-.01, .08, 0)), Vector((.13, 1.18, .12)), sh, Vector((-.02, 1.2, -.13)), c + Vector((-.01, .08, -.02))]
        for a_, b_ in zip(pts, pts[1:]):
            v, f = capsule(a_, b_, .01, .01, seg=5); b.add(v, f, '#ffffff', SLOT['accent'] / 16, .6)
        o = buf_object('ppl_bag_%d' % lod, b, sharp=50.); o.name = 'ppl_bag_%d' % lod; o['job'] = 'x'; o['wf'] = 'bag'
WFN = {'head': lambda g: [('Head', 1.)], 'drape': w_drape, 'neck': w_neckwear, 'hips': lambda g: [('Hips', 1.)],
       'bag': lambda g: [('Hips', sstep(1.15, .98, g[1])), ('Spine2', 1 - sstep(1.15, .98, g[1]))],
       'headneck': lambda g: w_drape(g) if g[1] < 1.42 else [('Head', 1.)]}
def weights(arm):
    objs = [o for o in sc.objects if o.type == 'MESH' and o.name.startswith('ppl_')]
    for o in objs:
        o.modifiers.clear(); o.vertex_groups.clear(); o.parent = None
    auto = [o for o in objs if not o.get('wf')]
    bad = auto_weights(auto, arm)
    from mathutils.kdtree import KDTree
    for nm in bad:  # bone heat failed: copy weights from the nearest weighted vertex of the other garments
        dst = sc.objects[nm]; src = [o for o in auto if o.name not in bad and o.name.endswith(nm[-2:]) and ('_' + nm.split('_')[-2] in o.name or 'coat' in o.name or 'top' in o.name)]
        pts = []
        for o in src:
            gn = {g.index: g.name for g in o.vertex_groups}
            for v in o.data.vertices: pts.append((o.matrix_world @ v.co, [(gn[g.group], g.weight) for g in v.groups]))
        kd = KDTree(len(pts))
        for i, (c, _) in enumerate(pts): kd.insert(c, i)
        kd.balance()
        for v in dst.data.vertices:
            c, i, d = kd.find(dst.matrix_world @ v.co)
            for gname, w in pts[i][1]:
                vg = dst.vertex_groups.get(gname) or dst.vertex_groups.new(name=gname); vg.add([v.index], w, 'REPLACE')
    bad = [o.name for o in auto if not any(len(v.groups) for v in o.data.vertices)]
    for o in objs:
        if o.get('wf'): manual_weights(o, arm, WFN[o['wf']])
    return objs, bad

def load_rig():
    acts = set(bpy.data.actions); imgs = set(bpy.data.images); mats = set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(KIT), 'her.glb'))
    arm = next(o for o in sc.objects if o.type == 'ARMATURE')
    for o in list(sc.objects):
        if o.type != 'ARMATURE': bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions):
        if a not in acts: bpy.data.actions.remove(a)
    arm.animation_data_clear(); arm.name = 'pp_rig'
    for b in arm.data.bones:
        J[b.name] = tuple(B2G(arm.matrix_world @ b.head_local))
        n = b.name.split(':')[-1]
        if any(k in n for k in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb', '_End', 'headfront')): b.use_deform = False
    return arm

arm = sc.objects.get('pp_rig')
if arm is None: arm = load_rig()
else:
    for b in arm.data.bones: J[b.name] = tuple(B2G(arm.matrix_world @ b.head_local))
build_all(arm)
result = {'phase': PHASE, 'parts': len([o for o in sc.objects if o.name.startswith('ppl_')])}
if 'w' in PHASE:
    objs, bad = weights(arm)
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}
    result['bad_weights'] = bad
if 'w' in PHASE and globals().get('EXPORT'):
    for o in sc.objects: o.select_set(False)
    m = bpy.data.materials.get('KitPeople') or bpy.data.materials.new('KitPeople')
    for o in objs:
        if not o.data.materials: o.data.materials.append(m)
        o.select_set(True)
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True, export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                              export_active_vertex_color_when_no_material=True, export_materials='EXPORT', export_extras=True, export_normals=True, export_tangents=False, export_animations=False, export_skins=True)
    result['export'] = EXPORT; result['bytes'] = os.path.getsize(EXPORT); result['tris'] = tris

# ---------- line-up render: a few looks assembled from the parts (same slot colours the game uses) ----------
LOOKS = [
 ('Mama', 'f', dict(skin='#f0c9a4', hair='#e2c987', top='#1f2a44', bottom='#24365e', shoe='#2a2a30', wrap='#3d6fb6', frame='#2a2230', lip='#e88f8f'),
  ['head_f', 'face_f', 'hands_f', 'toplong_f', 'skirtlong', 'shoes_f', 'sole_f', 'hair_bun', 'glasses', 'wrap']),
 ('Baba', 'm', dict(skin='#e9bb92', hair='#1c1814', top='#5cb06d', bottom='#2f3440', shoe='#3a2b22', lip='#d48c80'),
  ['head_m', 'face_m', 'hands_m', 'arms_m', 'topshort_m', 'trousers_m', 'shoes_m', 'sole_m', 'hair_short']),
 ('Fadwa', 'f', dict(skin='#d9a27a', hair='#2a1c14', cover='#b98aa8', top='#e2637a', bottom='#3a2b3a', shoe='#f2f2f2', lip='#d47a7a'),
  ['head_f', 'face_f', 'hands_f', 'toplong_f', 'trousers_f', 'shoes_f', 'sole_f', 'hair_shayla']),
 ('Shan', 'm', dict(skin='#b07a52', hair='#1a120c', top='#e8a33c', bottom='#3b4a66', shoe='#f0f0f0', lip='#b56a5a'),
  ['head_m', 'face_m', 'hands_m', 'toplong_m', 'trousers_m', 'shoes_m', 'sole_m', 'hair_short']),
 ('Nor', 'm', dict(skin='#a87450', hair='#1a120c', top='#3f8fd8', bottom='#c8b89a', shoe='#2a2a2a', lip='#b56a5a'),
  ['head_m', 'face_m', 'hands_m', 'arms_m', 'topshort_m', 'trousers_m', 'shoes_m', 'sole_m', 'hair_short', 'hair_beard']),
 ('Gulf man', 'm', dict(skin='#c99068', hair='#1c130d', cover='#ffffff', top='#f7f5f0', shoe='#6a4a30', lip='#b56a5a'),
  ['head_m', 'face_m', 'hands_m', 'robe_m', 'shoes_m', 'sole_m', 'hair_ghutra', 'agal', 'hair_beard']),
 ('Gulf woman', 'f', dict(skin='#e6b58c', hair='#111111', cover='#17171b', top='#17171b', shoe='#1a1a1a', accent='#c9a26a', lip='#d47a7a'),
  ['head_f', 'face_f', 'hands_f', 'robe_f', 'shoes_f', 'sole_f', 'hair_shayla', 'bag']),
 ('UK woman', 'f', dict(skin='#f2d3b0', hair='#8a5a2a', top='#c9b79a', coat='#b2453c', bottom='#22262e', shoe='#3a2b22', scarf='#f2c14e', lip='#e07a7a'),
  ['head_f', 'face_f', 'hands_f', 'coat_f', 'trousers_f', 'shoes_f', 'sole_f', 'hair_long', 'hair_cap', 'scarf']),
 ('UK man', 'm', dict(skin='#f0cba6', hair='#5a3a22', top='#2f3e52', coat='#2b3f5c', bottom='#3b4252', shoe='#2a2a2a', scarf='#3f8a5a', lip='#d48c80'),
  ['head_m', 'face_m', 'hands_m', 'coat_m', 'trousers_m', 'shoes_m', 'sole_m', 'hair_short', 'scarf']),
 ('Casual', 'f', dict(skin='#f0cba6', hair='#3a2a1a', top='#7fd1c0', bottom='#f28ab2', leg='#f0cba6', shoe='#ffffff', accent='#7a2030', lip='#e07a7a'),
  ['head_f', 'face_f', 'hands_f', 'arms_f', 'topshort_f', 'skirtknee', 'legs_f', 'shoes_f', 'sole_f', 'hair_pony', 'bag']),
]
if 'w' in PHASE and globals().get('LINEUP'):
    import bpy as _b
    INV = {v: k for k, v in SLOT.items()}
    pm = bpy.data.materials.get('pp_vcol') or bpy.data.materials.new('pp_vcol'); pm.use_nodes = True
    nt = pm.node_tree; bs = nt.nodes.get('Principled BSDF')
    at = nt.nodes.get('pp_attr') or nt.nodes.new('ShaderNodeVertexColor'); at.name = 'pp_attr'; at.layer_name = 'Col'
    nt.links.new(at.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .55
    try: bs.inputs['Coat Weight'].default_value = .15
    except Exception: pass
    for o in sc.objects:
        if o.name.startswith('ppl_'): o.hide_render = True
    figs = []
    for i, (nm, sx, pal, parts) in enumerate(LOOKS):
        dx = (i - (len(LOOKS) - 1) / 2) * .75
        for pn in parts:
            src = bpy.data.objects.get('ppl_%s_0' % pn)
            if not src: continue
            o = src.copy(); o.data = src.data.copy(); o.parent = None; o.modifiers.clear(); sc.collection.objects.link(o); o.hide_render = False
            o.matrix_world = Matrix.Translation((dx, 0, 0)); o.data.materials.clear(); o.data.materials.append(pm)
            me = o.data; col = me.color_attributes['Col']; uv = me.uv_layers['pbr0']
            for p in me.polygons:
                for li in p.loop_indices:
                    s = round(uv.data[li].uv[0] * 16); k = INV.get(s)
                    h = pal.get(k) or (pal['shoe'] if k == 'sole' else pal.get('skin') if k == 'leg' else None)
                    if k == 'lip': h = pal.get('lip', '#e08080')
                    if k == 'hair' and pn in ('hair_shayla', 'hair_ghutra'): h = pal.get('cover', h)
                    if h and k != 'fixed': c = srgb(h); col.data[li].color = (c[0], c[1], c[2], 1)
            figs.append(o); o['fig'] = 1
    for n in ('pp_sun', 'pp_cam'):
        o = bpy.data.objects.get(n)
        if o and o.name not in sc.objects: sc.collection.objects.link(o)
    if not bpy.data.objects.get('pp_sun'):
        ld = bpy.data.lights.new('pp_sun', 'SUN'); o = bpy.data.objects.new('pp_sun', ld); sc.collection.objects.link(o)
    sun = bpy.data.objects['pp_sun']; sun.data.energy = 4.2; sun.data.color = (1, .93, .82); sun.data.angle = math.radians(8); sun.rotation_euler = (math.radians(48), 0, math.radians(28))
    if not bpy.data.objects.get('pp_cam'):
        c = bpy.data.cameras.new('pp_cam'); o = bpy.data.objects.new('pp_cam', c); sc.collection.objects.link(o)
    cam = bpy.data.objects['pp_cam']; sc.camera = cam; cam.data.lens = 50
    gm = bpy.data.materials.get('pp_groundm') or bpy.data.materials.new('pp_groundm'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.62, .78, .5, 1)
    me = bpy.data.meshes.new('pp_ground'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); me.materials.append(gm)
    if not sc.objects.get('pp_ground'):
        g = bpy.data.objects.new('pp_ground', me); sc.collection.objects.link(g)
    w = bpy.data.worlds.get('pp_world') or bpy.data.worlds.new('pp_world'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .66, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.1
    sc.render.engine = 'BLENDER_EEVEE'
    for a, v in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('taa_render_samples', 48), ('use_fast_gi', True)):
        try: setattr(sc.eevee, a, v)
        except Exception: pass
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = 1800, 760; sc.render.use_compositing = False
    W = len(LOOKS) * .75; CLX = (globals().get('CLOSE', 1) - (len(LOOKS) - 1) / 2) * .75
    for key, loc, tgt, lens in (('', (0, -W * 1.25, 1.55), (0, 0, .9), 50), ('_close', (CLX, -2.6, 1.6), (CLX, 0, 1.25), 50)):
        cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        sc.render.filepath = LINEUP.replace('.png', key + '.png'); bpy.ops.render.render(write_still=True)
    result['lineup'] = LINEUP
