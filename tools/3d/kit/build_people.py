# People kit for Our Little World: modular, smooth, skinned to Juju's Mixamo skeleton (same bind pose), 2 LODs.
# Parts (heads, hands, tops, trousers, skirts, robes, coats, shoes, hair...) are separate closed meshes that layer like real clothes.
import sys, os, math, json, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import *
from mathutils import Matrix, Quaternion
OUT = sys.argv[sys.argv.index('--') + 1]
SLOT = dict(skin=0, top=1, sleeve=2, bottom=3, leg=4, shoe=5, hair=6, coat=7, fixed=8, accent=9, lip=10, sole=11)
J = {}
def P(n): return Vector(J['mixamorig:' + n][0])
CX = .0033

# ---------- closed primitives (game coords) ----------
def ellipsoid(c, r, seg=14, rings=9, q=None):
    prof = [(max(.0004, math.sin(math.pi * i / rings)), -math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    v, f = lathe_y(prof, seg, cap_top=True, cap_bot=True); out = []
    for p in v:
        w = Vector((p[0] * r[0], p[1] * r[1], p[2] * r[2]))
        if q is not None: w = q @ w
        out.append(tuple(w + Vector(c)))
    return out, f
def capsule(a, b, ra, rb, seg=12, sx=1., sz=1.):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length; n = 4; prof = []
    for i in range(n + 1):
        t = -math.pi / 2 + math.pi / 2 * i / n; prof.append((max(.0004, ra * math.cos(t)), ra * math.sin(t)))
    for i in range(n + 1):
        t = math.pi / 2 * i / n; prof.append((max(.0004, rb * math.cos(t)), L + rb * math.sin(t)))
    v, f = lathe_y(prof, seg, cap_top=True, cap_bot=True); q = Vector((0, 1, 0)).rotation_difference(d.normalized())
    return [tuple(a + q @ Vector((p[0] * sx, p[1], p[2] * sz))) for p in v], f
def loft(rings, seg=20, cx=CX):
    """rings: (y, rx, rzF, rzB[, zc]) bottom->top; elliptical sections, closed."""
    v = []; f = []; n = seg
    for r in rings:
        y, rx, zf, zb = r[:4]; zc = r[4] if len(r) > 4 else -.012
        for i in range(n):
            a = math.tau * i / n; s, c = math.sin(a), math.cos(a); v.append((cx + rx * s, y, zc + (zf if c > 0 else zb) * c))
    for j in range(len(rings) - 1):
        for i in range(n): a = j * n + i; b = j * n + (i + 1) % n; f.append((a, b, b + n, a + n))
    f.append(tuple((len(rings) - 1) * n + i for i in range(n))); f.append(tuple(reversed(range(n))))
    return v, f
def join(prims):
    v = []; f = []
    for pv, pf in prims:
        o = len(v); v += pv; f += [tuple(i + o for i in ff) for ff in pf]
    return v, f

def solid(prims, tris, voxel=.006, smooth=2, cut=None, floor=True):
    """Union the primitives (voxel remesh), optionally subtract `cut` prims, smooth and decimate. Returns (verts, tri faces)."""
    v, f = join(prims); o = raw_object('tmp', v, f)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.adaptivity = 0.
    if smooth:
        s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = smooth
    e = evaluated(o, 'sol'); kill(o)
    if cut:
        cv, cf = join(cut); co = raw_object('cut', cv, cf); cm = co.modifiers.new('r', 'REMESH'); cm.mode = 'VOXEL'; cm.voxel_size = voxel; cm.adaptivity = 0.
        ce = evaluated(co, 'cutE'); kill(co)
        b = e.modifiers.new('b', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = ce; b.solver = 'EXACT'
        e2 = evaluated(e, 'sol2'); kill(e, ce); e = e2
        s = e.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = 1; e2 = evaluated(e, 'sol3'); kill(e); e = e2
    bm = bmesh.new(); bm.from_mesh(e.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    if floor:
        for vv in bm.verts:
            if vv.co.z < .004: vv.co.z = .004
    bm.to_mesh(e.data); bm.free()
    return e

def cut_hem(v, f, y, pred=None):
    """Slice the mesh off below the horizontal plane y (only where pred(p) holds) and cap it, so garment hems are crisp."""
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

# ---------- body measurements ----------
SEX = {
 'f': dict(sh=.050, ua=(.043, .036), fa=(.035, .0265), neck=.046, th=(.086, .056), ca=(.054, .037), hand=1., hs=1., shoe=.037,
   torso=[(.88, .150, .100, .105), (.96, .168, .110, .118), (1.03, .150, .100, .105), (1.10, .124, .092, .090), (1.18, .130, .104, .092), (1.24, .140, .112, .096), (1.30, .150, .100, .098), (1.345, .140, .082, .088), (1.375, .075, .058, .062)]),
 'm': dict(sh=.060, ua=(.052, .044), fa=(.043, .032), neck=.056, th=(.084, .060), ca=(.058, .040), hand=1.12, hs=1.035, shoe=.044,
   torso=[(.88, .150, .105, .108), (.96, .160, .112, .115), (1.03, .152, .108, .105), (1.10, .146, .106, .098), (1.18, .158, .112, .100), (1.25, .172, .118, .104), (1.31, .180, .108, .102), (1.35, .165, .085, .090), (1.38, .080, .062, .066)]),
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

def prims_head(sx):
    B = SEX[sx]; hs = B['hs']; pr = []
    pr.append(capsule((CX, 1.325, -.022), (CX, 1.475, -.004), B['neck'], B['neck'] * .96))
    pr.append(ellipsoid((CX, 1.577, -.002), (.0745 * hs, .098, .091)))
    pr.append(ellipsoid((CX, 1.518, .020), ((.061 if sx == 'f' else .066) * hs, .076, .072)))
    pr.append(ellipsoid((CX, 1.470, .044), (.030 if sx == 'f' else .036, .023, .028)))
    pr.append(ellipsoid((CX, 1.543, .087), (.012, .024, .018))); pr.append(ellipsoid((CX, 1.531, .097), (.0125, .0105, .011)))
    for s in (-1, 1): pr.append(ellipsoid((CX + s * .0755 * hs, 1.553, -.006), (.010, .029, .017)))
    if sx == 'm': pr.append(ellipsoid((CX, 1.592, .060), (.056, .016, .03)))
    return pr
def prims_hands(sx):
    B = SEX[sx]; k = B['hand']; pr = []
    for S, s in sides():
        fa, h, m3, t3 = P(S + 'ForeArm'), P(S + 'Hand'), P(S + 'HandMiddle3'), P(S + 'HandThumb3')
        pr.append(capsule(fa.lerp(h, .70), h, B['fa'][1] + .002, B['fa'][1] * .98))
        ax = (m3 - h).normalized(); c = h + ax * .058 * k; q = Vector((0, 1, 0)).rotation_difference(ax)
        pr.append(ellipsoid(c, (.016 * k, .066 * k, .037 * k), q=q, seg=12, rings=8))
        pr.append(capsule(h.lerp(t3, .15), t3, .0115 * k, .0095 * k, seg=8))
    return pr
def prims_arms(sx):
    B = SEX[sx]; pr = []
    for S, s in sides():
        a, e, h = P(S + 'Arm'), P(S + 'ForeArm'), P(S + 'Hand')
        pr.append(capsule(a.lerp(e, .2), e, B['ua'][0], B['ua'][1])); pr.append(capsule(e, e.lerp(h, .80), B['fa'][0], B['fa'][1] - .002))
    return pr
def prims_top(sx, sleeve):
    B = SEX[sx]; g = .011; pr = []; hem = .925 if sx == 'f' else .915
    rs = grow(B['torso'], g, y0=.96); r0 = ring_at(B['torso'], hem); h0 = (r0[1] + g + .01, r0[2] + g + .01, r0[3] + g + .01); rs = [(hem - .05,) + h0, (hem,) + h0] + rs
    rs[-1] = (rs[-1][0] + .014, rs[-1][1] - .004, rs[-1][2] - .002, rs[-1][3] - .002)
    pr.append(loft(rs))
    for S, s in sides():
        a, e, h = P(S + 'Arm'), P(S + 'ForeArm'), P(S + 'Hand')
        pr.append(ellipsoid(a + Vector((-s * .006, -.004, 0)), (B['sh'] + g, B['sh'] + g - .004, B['sh'] + g)))
        if sleeve == 'long':
            pr.append(capsule(a, e, B['ua'][0] + g, B['ua'][1] + g)); pr.append(capsule(e, e.lerp(h, .9), B['fa'][0] + g, B['fa'][1] + g + .003))
        else:
            pr.append(capsule(a, a.lerp(e, .52), B['ua'][0] + g + .003, B['ua'][0] + g + .004))
    return pr
def prims_trousers(sx):
    B = SEX[sx]; g = .007; pr = []; top = 1.06 if sx == 'f' else 1.04
    T = B['torso']; r88 = ring_at(T, .88); r92 = ring_at(T, .925); r96 = ring_at(T, .965); r03 = ring_at(T, 1.03); rt = ring_at(T, top); tk = -.004
    rs = [(.84, (r88[1] + g) * .93, r88[2] + g, r88[3] + g), (.88, r88[1] + g, r88[2] + g, r88[3] + g), (.925, r92[1] + g, r92[2] + g, r92[3] + g),
          (.965, r96[1] + tk, r96[2] + tk, r96[3] + tk), (1.03, r03[1] + tk, r03[2] + tk, r03[3] + tk), (top, rt[1] + tk, rt[2] + tk, rt[3] + tk)]
    pr.append(loft(rs))
    for S, s in sides():
        u, k, f = P(S + 'UpLeg'), P(S + 'Leg'), P(S + 'Foot'); hem = Vector((f.x, .105, f.z + .006))
        pr.append(capsule(u + Vector((0, -.035, -.005)), k, B['th'][0] + g - .008, B['th'][1] + g)); pr.append(capsule(k, hem, B['th'][1] + g, (.047 if sx == 'f' else .056)))
    return pr
def prims_skirt(hem):
    r0 = (.225 if hem < .3 else .200, .165 if hem < .3 else .145, .165 if hem < .3 else .150); rs = [(hem - .05,) + r0, (hem,) + r0]
    for r in [(.52, .200, .145, .150), (.80, .187, .130, .135), (.925, .167, .112, .118), (.97, .158, .104, .110), (1.06, .114, .086, .083)]:
        if r[0] > hem + .05: rs.append(r)
    return [loft(rs, seg=24)]
def prims_legs(sx):
    B = SEX[sx]; pr = []
    for S, s in sides():
        k, f = P(S + 'Leg'), P(S + 'Foot')
        pr.append(capsule(k + Vector((0, .13, 0)), k, B['th'][1] + .004, B['th'][1])); pr.append(capsule(k, Vector((f.x, .10, f.z)), B['ca'][0] * .96, B['ca'][1]))
        pr.append(ellipsoid(k.lerp(f, .3) + Vector((0, 0, -.014)), (B['ca'][0] * .95, .10, B['ca'][0])))
    return pr
def prims_shoes(sx):
    B = SEX[sx]; w = B['shoe']; pr = []
    for S, s in sides():
        f, te = P(S + 'Foot'), P(S + 'Toe_End'); x = f.x; d = Vector((te.x - f.x, 0, te.z - f.z)); L = d.length; d.normalize()
        def at(t, y): return Vector((x, y, f.z)) + d * (t * L)
        pr.append(ellipsoid(at(-.12, .046), (w * 1.0, .046, .05))); pr.append(ellipsoid(at(.42, .040), (w * 1.05, .040, .075))); pr.append(ellipsoid(at(.88, .031), (w * 1.02, .031, .05)))
        pr.append(capsule(Vector((x, .08, f.z)), Vector((x, .145, f.z)), w * .98, w * .9))
    return pr
def prims_robe(sx):
    B = SEX[sx]; pr = []
    if sx == 'f':
        rs = [(.02, .245, .18, .18), (.065, .245, .18, .18), (.5, .215, .155, .155), (.8, .195, .14, .14), (1.0, .180, .125, .125), (1.15, .158, .118, .108), (1.28, .165, .110, .104), (1.345, .150, .088, .092), (1.378, .078, .06, .064)]; sl = (.058, .062, .074)
    else:
        rs = [(.05, .195, .145, .145), (.10, .195, .145, .145), (.5, .180, .13, .13), (.8, .172, .122, .122), (1.0, .168, .118, .115), (1.18, .172, .118, .104), (1.30, .185, .112, .106), (1.35, .172, .09, .094), (1.385, .084, .066, .07)]; sl = (.060, .054, .048)
    pr.append(loft(rs, seg=24))
    for S, s in sides():
        a, e, h = P(S + 'Arm'), P(S + 'ForeArm'), P(S + 'Hand')
        pr.append(ellipsoid(a + Vector((-s * .004, -.004, 0)), (B['sh'] + .014, B['sh'] + .01, B['sh'] + .014)))
        pr.append(capsule(a, e, sl[0], sl[1])); pr.append(capsule(e, e.lerp(h, .9), sl[1], sl[2]))
    return pr
def prims_coat(sx, hem):
    B = SEX[sx]; g = .02; pr = []; rs = grow(B['torso'], g, y0=1.03)
    rb = ring_at(B['torso'], .96); l0 = (rb[1] + g + .025, rb[2] + g + .03, rb[3] + g + .03); low = [(hem - .05,) + l0, (hem,) + l0]
    if hem < .86: low.append((.92, rb[1] + g + .012, rb[2] + g + .016, rb[3] + g + .016))
    pr.append(loft(low + rs))
    for S, s in sides():
        a, e, h = P(S + 'Arm'), P(S + 'ForeArm'), P(S + 'Hand')
        pr.append(ellipsoid(a + Vector((-s * .006, -.002, 0)), (B['sh'] + g, B['sh'] + g - .004, B['sh'] + g)))
        pr.append(capsule(a, e, B['ua'][0] + g - .003, B['ua'][1] + g - .003)); pr.append(capsule(e, e.lerp(h, .88), B['fa'][0] + g - .004, B['fa'][1] + g))
    pr.append(capsule((CX, 1.375, -.018), (CX, 1.405, -.014), .068 if sx == 'f' else .078, .062 if sx == 'f' else .072))
    return pr

HC = (CX, 1.577, -.002)   # skull centre
def face_clear(w=.066, h=.098, yc=1.528, zc=.115): return [ellipsoid((CX, yc, zc), (w, h, .085), seg=18, rings=12)]
def prims_hair(kind, sx='f'):
    hs = SEX[sx]['hs']; pr = []; cut = None
    cap = lambda k, dy=0., dz=0.: ellipsoid((CX, 1.581 + dy, -.006 + dz), (.0745 * hs * k, .098 * k, .091 * k), seg=18, rings=12)
    if kind == 'short':
        pr.append(cap(1.075, .004, -.004)); pr.append(ellipsoid((CX, 1.545, -.04), (.079 * hs, .07, .062)))
        cut = [ellipsoid((CX, 1.505, .105), (.074, .112, .098), seg=18, rings=12), ellipsoid((CX, 1.44, -.02), (.12, .055, .14))]
    elif kind in ('long', 'bun', 'pony'):
        pr.append(cap(1.095, .006, -.006)); pr.append(ellipsoid((CX, 1.55, -.045), (.082, .085, .066)))
        pr.append(ellipsoid((CX + .016, 1.648, .052), (.066, .016, .046), q=Quaternion((0, 0, 1), -.22) @ Quaternion((1, 0, 0), .62)))
        if kind == 'long':
            pr.append(loft([(1.24, .092, .03, .052, -.105), (1.36, .105, .045, .058, -.085), (1.48, .092, .05, .06, -.06), (1.58, .07, .04, .05, -.05)], seg=16))
            for s in (-1, 1): pr.append(capsule((CX + s * .074, 1.56, -.004), (CX + s * .088, 1.335, .012), .030, .022))
        else:
            for s in (-1, 1): pr.append(capsule((CX + s * .076, 1.57, -.01), (CX + s * .078, 1.50, -.012), .022, .014))
            if kind == 'bun': pr.append(ellipsoid((CX, 1.612, -.108), (.046, .043, .042)))
            else:
                pr.append(ellipsoid((CX, 1.625, -.098), (.026, .026, .026))); pr.append(capsule((CX, 1.62, -.108), (CX, 1.42, -.132), .03, .013))
        cut = [ellipsoid((CX, 1.512, .112), (.068, .112, .092), seg=18, rings=12)]
    elif kind == 'shayla':
        pr.append(cap(1.14, .004, -.008)); pr.append(capsule((CX, 1.39, -.012), (CX, 1.47, -.006), .078, .074))
        pr.append(ellipsoid((CX, 1.375, .01), (.142, .062, .105))); pr.append(ellipsoid((CX, 1.47, -.03), (.092, .09, .082)))
        cut = [ellipsoid((CX, 1.532, .118), (.0585, .083, .088), seg=18, rings=12)]
    elif kind == 'ghutra':
        pr.append(cap(1.12, .006, -.006)); pr.append(loft([(1.33, .165, .03, .10, -.05), (1.40, .15, .055, .105, -.04), (1.50, .105, .07, .095, -.03), (1.60, .085, .08, .09, -.01)], seg=18))
        cut = [ellipsoid((CX, 1.50, .125), (.069, .125, .098), seg=18, rings=12)]
    elif kind == 'beard':
        pr.append(ellipsoid((CX, 1.497, .024), (.0705 * hs, .062, .079))); pr.append(ellipsoid((CX, 1.462, .046), (.04, .028, .034)))
        cut = [ellipsoid((CX, 1.585, .03), (.2, .068, .2)), ellipsoid((CX, 1.52, -.11), (.2, .2, .1)), ellipsoid((CX, 1.497, .1), (.021, .0075, .02))]
    return pr, cut

# ---------- weights ----------
def manual_weights(o, arm, fn):
    for n in ('Head', 'Neck', 'Spine2', 'Spine1', 'Hips', 'LeftUpLeg'): o.vertex_groups.new(name='mixamorig:' + n)
    for v in o.data.vertices:
        g = B2G(v.co)
        for n, w in fn(g):
            if w > 1e-4: o.vertex_groups['mixamorig:' + n].add([v.index], w, 'REPLACE')
    m = o.modifiers.new('arm', 'ARMATURE'); m.object = arm; o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted()
def w_head(g): return [('Head', 1.)]
def w_drape(g):
    t = sstep(1.47, 1.36, g[1]); t2 = sstep(1.40, 1.30, g[1]); return [('Head', 1 - t), ('Neck', t * (1 - t2)), ('Spine2', t * t2)]
def auto_weights(objs, arm):
    for o in bpy.context.scene.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    bad = [o.name for o in objs if not any(len(v.groups) for v in o.data.vertices)]
    if bad: print('AUTO WEIGHTS FAILED', bad)

# ---------- face decals ----------
def disc_rows(cx, cy, a, b, z, n=6, lv=(-1, -.6, 0, .6, 1)):
    rows = []
    for t in lv:
        w = math.sqrt(max(0., 1 - t * t)); rows.append([(cx + a * w * lerp(-1, 1, i / n), cy + b * t, z) for i in range(n + 1)])
    return rows
def face(sx, bvh, lod):
    B = Buf(); fx = SLOT['fixed'] / 16; Z = .4; d = (0, 0, -1); f = sx == 'f'; PANEL_DEPTH[0] = 1 if lod == 0 else 0
    def pan(rows, off, col, slot=SLOT['fixed'], rough=.5): panel(B, bvh, rows, d, off, col, slot / 16, rough, 0., 0., jump=.03)
    for s in (-1, 1):
        ex = CX + s * .0305; ey = 1.558
        pan(disc_rows(ex, ey, .0155, .0072 if f else .006, Z, 6 if lod == 0 else 3), .0016, '#f4f0ea', rough=.25)
        pan(disc_rows(ex + s * .0005, ey + .0004, .0062, .0066 if f else .0058, Z, 4 if lod == 0 else 2, (-1, 0, 1) if lod else (-1, -.6, 0, .6, 1)), .0024, '#24160e', rough=.15)
        if lod == 0: pan(disc_rows(ex + .0022, ey + .0024, .0017, .0017, Z, 2, (-1, 0, 1)), .0031, '#ffffff', rough=.1)
        # upper lash line
        n = 6 if lod == 0 else 3; rows = []
        for (k, th) in ((0, 0.), (1, .0032 if f else .002)):
            rows.append([(ex + .0165 * lerp(-1, 1, i / n) + (s * .0015 * (i / n if s > 0 else 1 - i / n)), ey + (.0072 if f else .006) * math.sqrt(max(0, 1 - lerp(-1, 1, i / n) ** 2)) * .98 + th, Z) for i in range(n + 1)])
        pan(rows, .0026, '#17100b', rough=.6)
        # brow
        rows = []
        for (k, th) in ((0, 0.), (1, .0046 if f else .0062)):
            rows.append([(ex + (.0185 if f else .02) * lerp(-1, 1, i / n) , ey + (.0195 if f else .0175) + .004 * math.sin(math.pi * (i / n if s < 0 else 1 - i / n) * .8) + th, Z) for i in range(n + 1)])
        pan(rows, .002, '#ffffff', SLOT['hair'], .7)
    # lips
    pan(disc_rows(CX, 1.4925 if f else 1.490, .0195 if f else .021, .0062 if f else .0045, Z, 6 if lod == 0 else 3), .0016, '#ffffff', SLOT['lip'], .4)
    if lod == 0: pan([[(CX + .017 * lerp(-1, 1, i / 4), 1.4928 + dy if f else 1.4903 + dy, Z) for i in range(5)] for dy in (-.0006, .0006)], .0022, '#5a2a26', rough=.5)
    return B

# ---------- build ----------
def build_all(objs, mats, arm):
    made = []
    def add(name, e, tris, slot, wfn=None, extra=None, col='#ffffff', hem=None):
        for lod in (0, 1):
            src = e.copy(); src.data = e.data.copy(); link(src); v, f = finish(src, tris if lod == 0 else max(60, int(tris * .32)))
            if hem: v, f = cut_hem(v, f, *hem)
            b = Buf().add(v, f, col, slot / 16)
            o = buf_object('ppl_%s_%d' % (name, lod), b, sharp=62., mat=mats[1])
            made.append((o, wfn, len(v))); print('part', name, lod, b.tris()); sys.stdout.flush()
            if extra:
                ex = extra(v, f, lod); eo = buf_object('ppl_%s_%d' % (name.replace('head', 'face'), lod), ex, sharp=62., mat=mats[1]); made.append((eo, w_head, 0)); print('  face', ex.tris())
        kill(e)
    for sx in ('f', 'm'):
        head = solid(prims_head(sx), 0, voxel=.0045, smooth=2, floor=False)
        add('head_' + sx, head, 760, SLOT['skin'], extra=lambda v, f, lod, sx=sx: face(sx, bvh_of(v, f), lod))
        add('hands_' + sx, solid(prims_hands(sx), 0, voxel=.004, smooth=1, floor=False), 300, SLOT['skin'])
        add('arms_' + sx, solid(prims_arms(sx), 0, floor=False), 220, SLOT['skin'])
        hy = .925 if sx == 'f' else .915
        add('toplong_' + sx, solid(prims_top(sx, 'long'), 0, floor=False), 760, SLOT['top'], hem=(hy, lambda p, sx=sx: ((p.x - CX) / .225) ** 2 + ((p.z + .012) / .19) ** 2 < 1))
        add('topshort_' + sx, solid(prims_top(sx, 'short'), 0, floor=False), 620, SLOT['top'], hem=(hy, lambda p, sx=sx: ((p.x - CX) / .225) ** 2 + ((p.z + .012) / .19) ** 2 < 1))
        add('trousers_' + sx, solid(prims_trousers(sx), 0), 560, SLOT['bottom'])
        add('shoes_' + sx, solid(prims_shoes(sx), 0, voxel=.005), 260, SLOT['shoe'])
        add('robe_' + sx, solid(prims_robe(sx), 0, voxel=.007), 900, SLOT['top'], hem=(.065 if sx == 'f' else .10,))
        add('coat_' + sx, solid(prims_coat(sx, .64), 0, voxel=.007, floor=False), 760, SLOT['coat'], hem=(.64,))
    add('blazer_f', solid(prims_coat('f', .87), 0, voxel=.007, floor=False), 640, SLOT['coat'], hem=(.87, lambda p: ((p.x - CX) / .24) ** 2 + ((p.z + .012) / .2) ** 2 < 1))
    add('skirtlong', solid(prims_skirt(.15), 0, voxel=.007), 420, SLOT['bottom'], hem=(.15,))
    add('skirtknee', solid(prims_skirt(.50), 0, voxel=.007), 340, SLOT['bottom'], hem=(.50,))
    add('legs_f', solid(prims_legs('f'), 0), 260, SLOT['leg'])
    for kind, sx, tris, wf in (('long', 'f', 520, w_drape), ('bun', 'f', 420, w_head), ('pony', 'f', 460, w_drape), ('short', 'm', 420, w_head), ('shayla', 'f', 520, w_drape), ('ghutra', 'm', 520, w_drape), ('beard', 'm', 200, w_head)):
        pr, cut = prims_hair(kind, sx); add('hair_' + kind, solid(pr, 0, voxel=.005, smooth=2, cut=cut, floor=False), tris, SLOT['hair'], wfn=wf)
    # agal (black double cord on the ghutra) and a shoulder bag
    for lod in (0, 1):
        b = Buf(); seg = 14 if lod == 0 else 8
        for yy in (1.650, 1.664):
            v, f = lathe_y([(.083, -.006), (.090, 0), (.083, .006), (.079, 0), (.083, -.006)], seg); b.add([(CX + p[0] * .98, yy + p[1] - (p[2] + .0) * .12, -.004 + p[2] * 1.16) for p in v], f, '#111112', SLOT['fixed'] / 16, .6)
        o = buf_object('ppl_agal_%d' % lod, b, sharp=50., mat=mats[1]); made.append((o, w_head, 0))
        b = Buf(); hip = P('LeftUpLeg'); c = Vector((hip.x + .135, hip.y + .02, .0))
        b.add(*ellipsoid(c, (.034, .085, .105), seg=10 if lod == 0 else 6, rings=6 if lod == 0 else 4), '#ffffff', SLOT['accent'] / 16, .5)
        sh = P('RightArm') + Vector((.03, .035, -.01)); pts = [c + Vector((-.01, .08, 0)), Vector((.12, 1.18, .10)), sh, Vector((-.02, 1.2, -.11)), c + Vector((-.01, .08, -.02))]
        for a_, b_ in zip(pts, pts[1:]):
            v, f = capsule(a_, b_, .008, .008, seg=5); b.add(v, f, '#ffffff', SLOT['accent'] / 16, .6)
        o = buf_object('ppl_bag_%d' % lod, b, sharp=50., mat=mats[1])
        made.append((o, lambda g: [('Hips', sstep(1.15, .98, g[1])), ('Spine2', 1 - sstep(1.15, .98, g[1]))], 0))
    auto = [o for o, wf, _ in made if wf is None]
    # the face decals ride on the head: give them head weights after auto-weighting the skin underneath
    auto_weights(auto, arm)
    for o, wf, nbody in made:
        if wf is not None: manual_weights(o, arm, wf)
        objs.append(o)

if __name__ == '__main__':
    try:
        reset(); bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(OUT), 'her.glb'))
        arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
        for o in list(bpy.context.scene.objects):
            if o.type == 'MESH': bpy.data.objects.remove(o, do_unlink=True)
        for a in list(bpy.data.actions): bpy.data.actions.remove(a)
        arm.animation_data_clear()
        for b in arm.data.bones:
            J[b.name] = [B2G(arm.matrix_world @ b.head_local)]
            n = b.name.split(':')[-1]
            if any(k in n for k in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb', '_End', 'headfront')): b.use_deform = False
        mats = [material('KitPaint'), material('KitPeople')]; objs = []
        build_all(objs, mats, arm)
        for o in bpy.context.scene.objects: o.select_set(False)
        for o in objs: o.select_set(True)
        arm.select_set(True); bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'kit_people.glb'), export_format='GLB', use_selection=True, export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                                  export_active_vertex_color_when_no_material=True, export_materials='EXPORT', export_extras=True, export_normals=True, export_tangents=False, export_animations=False, export_skins=True)
        print('EXPORTED', len(objs))
    except Exception: traceback.print_exc(); sys.exit(1)
