# Cartoon ("style B") street props for Our Little World, shared by every place: palms with real fronds (a rachis with
# leaflets, coconuts, a ringed trunk), puffy broadleaf trees, bushes (green and flowering), hedges, modern and Victorian
# street lamps (glowing heads), benches, bins, bollards, a potted plant and a cafe table set. 2-3 LODs each.
# Names: the kit's own (lamp_mod_0.., lamp_old_0.., bench_0/1, bin_0/1, bollard_steel_0/1, bollard_iron_0/1) so the game
# picks them up unchanged, plus palm_trunk_<l>, palm_crown_<l>, tree_trunk_<l>, tree_crown_<l>, shrub_<l>, shrubf_<l>,
# hedge_<l>, plant_0, table_0 (people_v20.js maps the game's own palm / tree / bush / plant / table meshes onto them).
# Colours carry the kit PBR data (uv0 = rough/metal, uv1 = glow strength / kind 2 = lamp glow, on at night).
# Shared Blender: builds only in scene "style_props"; never saves, never resets.  EXPORT=<glb>, SHOT=<png>.
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, Quaternion, noise
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
sys.path.insert(0, KIT)
import importlib, kitlib
importlib.reload(kitlib)
from kitlib import Buf, buf_object, lathe_y, lathe_x, kill, lerp, sstep, srgb, G2B

SCN = 'style_props'
sc = bpy.data.scenes.get(SCN) or bpy.data.scenes.new(SCN)
if bpy.context.window: bpy.context.window.scene = sc
for o in list(sc.objects):
    d = o.data; bpy.data.objects.remove(o, do_unlink=True)
    try:
        if d is not None and d.users == 0 and isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
    except Exception: pass
def link(o): sc.collection.objects.link(o); return o
kitlib.link = link
R = random.Random(7)

def M(col, rough=.6, metal=0., glow=0., kind=0.): return (col, rough, metal, glow, kind)
BARK = M('#a8794e', .85); BARK2 = M('#8c623d', .85); NUT = M('#6e4a2a', .55); NUTG = M('#8a9a3a', .55)
WOOD = M('#c98a4b', .55); WOOD2 = M('#b57a40', .55); IRON = M('#2f3a44', .4, .5); GOLD = M('#e2b547', .3, .9)
GLOW = M('#fff1c8', .3, 0., 1., 2.); POLE = M('#3d4a5c', .35, .4); WHITE = M('#f3f1ea', .4); CAPM = M('#2b3542', .35, .4)

def orient_out(v, f, c=None):
    c = c or sum((Vector(p) for p in v), Vector()) / len(v); vote = 0
    for ff in f:
        a, b, d = Vector(v[ff[0]]), Vector(v[ff[1]]), Vector(v[ff[2]]); n = (b - a).cross(d - a)
        m = sum((Vector(v[i]) for i in ff), Vector()) / len(ff); vote += 1 if n.dot(m - c) > 0 else -1
    return f if vote >= 0 else [tuple(reversed(ff)) for ff in f]
def tube(B, pts, r0, r1, mat, seg=8, caps=True):
    """a tapered tube through pts (game coords)"""
    pts = [Vector(p) for p in pts]; n = len(pts); v = []; f = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); q = Vector((0, 1, 0)).rotation_difference(d); r = lerp(r0, r1, i / (n - 1))
        for k in range(seg):
            a = math.tau * k / seg; v.append(tuple(p + q @ Vector((r * math.cos(a), 0, r * math.sin(a)))))
    for i in range(n - 1):
        for k in range(seg): a = i * seg + k; b = i * seg + (k + 1) % seg; f.append((a, a + seg, b + seg, b))
    if caps: f.append(tuple(range(seg))[::-1]); f.append(tuple((n - 1) * seg + k for k in range(seg)))
    # orient each quad away from the local axis point
    out = []
    for ff in f:
        if len(ff) == 4:
            i = ff[0] // seg; c = pts[min(i, n - 1)]
            a, b, d = Vector(v[ff[0]]), Vector(v[ff[1]]), Vector(v[ff[2]]); nn = (b - a).cross(d - a); m = sum((Vector(v[x]) for x in ff), Vector()) / 4
            out.append(ff if nn.dot(m - c) > 0 else tuple(reversed(ff)))
        else:
            out.append(ff)
    B.add(v, out, *mat)
def ball(B, c, r, mat, sub=2, lump=0., squash=1., colfn=None, seed=0.):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.)
    v = []; f = []
    for x in bm.verts:
        p = Vector(x.co); k = 1 + lump * noise.noise(p * 1.7 + Vector((seed, seed * 2, seed * 3)))
        v.append((c[0] + p.x * r * k, c[1] + p.y * r * k * squash, c[2] + p.z * r * k))
    for fa in bm.faces: f.append(tuple(x.index for x in fa.verts))
    bm.free(); f = orient_out(v, f, Vector(c))
    if colfn:
        for ff in f:
            m = sum((Vector(v[i]) for i in ff), Vector()) / 3; B.add([v[i] for i in ff], [tuple(range(len(ff)))], *colfn(m))
    else: B.add(v, f, *mat)
def lathe(B, prof, seg, mat, x=0., z=0., y=0.):
    v, f = lathe_y(prof, seg); v = [(p[0] + x, p[1] + y, p[2] + z) for p in v]; B.add(v, f, *mat)
def box(B, c, s, mat): v, f = kitlib.box(*c, *s); B.add(v, f, *mat)
def rbox(B, c, s, mat, r=.02, seg=6):
    """rounded box via a superellipsoid"""
    e = .5; v = []; f = []; rings = seg
    def sp(t, ex): return math.copysign(abs(t) ** ex, t)
    for j in range(rings + 1):
        b_ = -math.pi / 2 + math.pi * j / rings
        for i in range(seg * 2):
            a = math.tau * i / (seg * 2)
            v.append((c[0] + s[0] / 2 * sp(math.cos(b_), e) * sp(math.cos(a), e), c[1] + s[1] / 2 * sp(math.sin(b_), e), c[2] + s[2] / 2 * sp(math.cos(b_), e) * sp(math.sin(a), e)))
    n = seg * 2
    for j in range(rings):
        for i in range(n): a = j * n + i; b_ = j * n + (i + 1) % n; f.append((a, a + n, b_ + n, b_))
    B.add(v, orient_out(v, f, Vector(c)), *mat)

def green(h=0., s=0.):
    """bright leaf greens, slightly varied"""
    base = [(.25, .62, .22), (.36, .72, .26), (.48, .8, .3), (.3, .66, .3)]
    c = base[R.randrange(len(base))]
    return '#%02x%02x%02x' % tuple(int(255 * min(1, max(0, x + R.uniform(-.04, .04)))) for x in c)

# ---------------- palm ----------------
PH = 8.0
def palm_x(y): return .06 * y * y / 8
def palm_trunk(lod):
    B = Buf(); seg = (10, 7, 5)[lod]; n = (34, 12, 5)[lod]; rows = []
    for j in range(n + 1):
        y = PH * j / n; t = y / PH; r = .27 - .1 * t + .08 * math.exp(-y * 2.2)
        if lod == 0: r *= 1 + .07 * (j % 2)  # ringed bark
        rows.append([Vector((palm_x(y) + r * math.cos(math.tau * k / seg), y, r * math.sin(math.tau * k / seg))) for k in range(seg)])
    for j in range(n):
        for k in range(seg):
            q = [rows[j][k], rows[j + 1][k], rows[j + 1][(k + 1) % seg], rows[j][(k + 1) % seg]]
            nn = (q[1] - q[0]).cross(q[3] - q[0]); c = Vector((palm_x(q[0].y), q[0].y, 0))
            if nn.dot(q[0] - c) < 0: q.reverse()
            B.add([tuple(x) for x in q], [(0, 1, 2, 3)], *(BARK if (j // 2) % 2 == 0 or lod else BARK2))
    return B
def frond(B, base, yaw, L, lift, droop, lod, col):
    d = Vector((math.cos(yaw), 0, math.sin(yaw))); side = Vector((-d.z, 0, d.x)); N = (14, 6, 3)[lod]
    def at(t): return Vector(base) + d * (L * t) + Vector((0, 1, 0)) * (lift * t * L - droop * (t * L) ** 2)
    pts = [at(i / 10) for i in range(11)]
    if lod < 2: tube(B, pts, .045, .012, M('#6c8a2c', .6), 5 if lod == 0 else 4, caps=False)
    dark = col; light = M('#8fd14f', .55)
    if lod == 0:
        for i in range(1, N + 1):
            t = .08 + .9 * i / (N + 1); p = at(t); tg = (at(min(1, t + .02)) - at(t - .02)).normalized()
            ll = L * .36 * math.sin(math.pi * min(1., t * 1.05)) ** .7 + .12
            for s in (-1, 1):
                out = (side * s * .9 + tg * .55).normalized(); out.y -= .35 + .25 * t
                tip = p + out.normalized() * ll; mid = p.lerp(tip, .45); w = ll * .13
                crease = Vector((0, 1, 0)) * w * .35
                l1 = mid + tg * w; r1 = mid - tg * w
                v = [tuple(p), tuple(l1), tuple(tip), tuple(r1), tuple(mid + crease)]
                B.add(v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], *(dark if i % 3 else light))
    else:
        # a single serrated leaf blade along the rachis (far detail)
        for i in range(N):
            t0, t1 = .05 + .95 * i / N, .05 + .95 * (i + 1) / N; p0, p1 = at(t0), at(t1)
            w0 = L * .3 * math.sin(math.pi * min(1., t0 * 1.05)) ** .7 + .1; w1 = L * .3 * math.sin(math.pi * min(1., t1 * 1.05)) ** .7 + .1
            q = [p0 + side * w0 + Vector((0, -.25 * w0, 0)), p1 + side * w1 * .5 + Vector((0, -.25 * w1, 0)), p1, p0]
            B.add([tuple(x) for x in q], [(0, 1, 2, 3)], *dark)
            q = [p0, p1, p1 - side * w1 * .5 + Vector((0, -.25 * w1, 0)), p0 - side * w0 + Vector((0, -.25 * w0, 0))]
            B.add([tuple(x) for x in q], [(0, 1, 2, 3)], *dark)
def palm_crown(lod):
    B = Buf(); R.seed(3); top = Vector((palm_x(PH), PH, 0))
    # a fat boot of old frond stubs and a cluster of coconuts
    if lod < 2:
        lathe(B, [(.001, -.5), (.24, -.45), (.36, -.2), (.33, .05), (.18, .2), (.001, .25)], (12, 7)[lod], BARK2, top.x, top.z, top.y)
        for k in range(5 if lod == 0 else 3):
            a = k * 1.3 + .4; ball(B, (top.x + math.cos(a) * .26, top.y - .3 - .06 * (k % 2), top.z + math.sin(a) * .26), .13, NUT if k % 2 else NUTG, sub=1 if lod else 2)
    nf = (11, 9, 6)[lod]
    for k in range(nf):
        yaw = k / nf * math.tau + R.uniform(-.15, .15); up = k % 3 == 0
        L = R.uniform(3.2, 4.2) * (.85 if up else 1.); lift = R.uniform(.5, .8) if up else R.uniform(.15, .45); droop = R.uniform(.09, .14)
        frond(B, top + Vector((0, .1, 0)), yaw, L, lift, droop, lod, M(green(), .55))
    return B

# ---------------- broadleaf tree ----------------
TC = Vector((0, 5.3, 0))
def tree_trunk(lod):
    B = Buf(); seg = (9, 6, 4)[lod]
    tube(B, [(0, 0, 0), (.02, 1.2, 0), (.06, 2.5, .02), (0, 3.6, 0), (-.04, 4.4, 0)], .34, .17, M('#8a5a3a', .85), seg)
    if lod < 2:
        lathe(B, [(.5, 0), (.36, .15), (.3, .35), (.001, .4)], seg, M('#8a5a3a', .85))  # root flare
        for k in range(4):
            a = k * 1.7 + .3; b0 = Vector((0, 2.7 + k * .35, 0)); b1 = b0 + Vector((math.cos(a) * 1.3, 1.1, math.sin(a) * 1.3))
            tube(B, [b0, b0.lerp(b1, .5) + Vector((0, .15, 0)), b1], .12, .05, M('#8a5a3a', .85), (6, 4)[lod])
    return B
def leaf_col(p, c0='#2f7d32', c1='#8fd65a'):
    t = sstep(TC.y - 1.6, TC.y + 1.8, p.y)
    a = Vector(srgb(c0)); b = Vector(srgb(c1)); c = a.lerp(b, t)
    lin2s = lambda x: 255 * (x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)
    return M('#%02x%02x%02x' % tuple(int(min(255, lin2s(x))) for x in c), .6)
def tree_crown(lod):
    B = Buf(); R.seed(11); blobs = [(0, .7, 0, 1.75)]
    for i in range(7):
        a = i / 7 * math.tau + R.uniform(-.2, .2); r = R.uniform(1.1, 1.6)
        blobs.append((math.cos(a) * r, R.uniform(-.6, .9), math.sin(a) * r, R.uniform(1.05, 1.45)))
    blobs.append((0, 1.9, 0, 1.25))
    if lod == 2: blobs = [blobs[0], blobs[2], blobs[5], blobs[-1]]
    for i, (x, y, z, r) in enumerate(blobs):
        ball(B, (x, TC.y + y, z), r, None, sub=(3, 2, 2)[lod], lump=.16, squash=.9, colfn=leaf_col, seed=i * 1.7)
    return B

# ---------------- bushes and hedges ----------------
def bush(lod, flowers=False, hedge=False):
    B = Buf(); R.seed(21 if not hedge else 33)
    bl = [(-.8 + i * .4, .42, R.uniform(-.05, .05), R.uniform(.36, .46)) for i in range(5)] if hedge else \
         [(0, .62, 0, .5)] + [(math.cos(i / 5 * math.tau) * .42, .45, math.sin(i / 5 * math.tau) * .42, R.uniform(.36, .48)) for i in range(5)]
    if lod: bl = bl[::2] + ([bl[-1]] if hedge else [])
    c0, c1 = ('#2e7a34', '#7fcf55') if not flowers else ('#2f7a3a', '#6cc25a')
    for i, (x, y, z, r) in enumerate(bl):
        ball(B, (x, y, z), r, None, sub=2 if lod == 0 else 1, lump=.15, colfn=lambda p: leaf_col(Vector((p.x, p.y * 5 + 2.5, p.z)), c0, c1), seed=i * 2.3)
    if flowers and lod == 0:
        pal = ['#ff7eb6', '#ffffff', '#ffd84d', '#c77dff']
        for k in range(18):
            x, y, z, r = bl[k % len(bl)]; d = Vector((R.uniform(-1, 1), R.uniform(.1, 1), R.uniform(-1, 1))).normalized()
            p = Vector((x, y, z)) + d * r * 1.02
            ball(B, tuple(p), .06, M(pal[k % 4], .45), sub=1, squash=.7)
            ball(B, tuple(p + d * .03), .025, M('#ffcf3a', .4), sub=1)
    return B

# ---------------- street lamps ----------------
def lamp_mod(lod):
    """modern: a slim rounded pole and a big glowing ball lantern under a little hat"""
    B = Buf(); s = (16, 10, 6)[lod]
    lathe(B, [(.001, 0), (.2, 0), (.2, .06), (.15, .12), (.12, .4), (.09, .5), (.001, .5)], s, POLE)
    tube(B, [(0, .45, 0), (0, 3.25, 0)], .09, .065, POLE, (10, 7, 5)[lod], caps=False)
    lathe(B, [(.001, 3.2), (.09, 3.22), (.12, 3.27), (.001, 3.3)], s, CAPM)
    if lod < 2: ball(B, (0, 3.42, 0), .17, GLOW, sub=2 if lod == 0 else 1)
    else: lathe(B, [(.001, 3.27), (.15, 3.3), (.17, 3.42), (.15, 3.54), (.001, 3.57)], 6, GLOW)
    lathe(B, [(.001, 3.52), (.2, 3.55), (.22, 3.58), (.12, 3.63), (.001, 3.665)], s, CAPM)
    return B
def lamp_old(lod):
    """Victorian: fluted base, pole with a ladder bar, a four-sided glowing lantern with a crown"""
    B = Buf(); s = (12, 8, 4)[lod]; IR = M('#24352c', .45, .4)
    lathe(B, [(.001, 0), (.24, 0), (.24, .08), (.18, .14), (.16, .45), (.11, .62), (.09, .95), (.001, .95)], s, IR)
    tube(B, [(0, .9, 0), (0, 3.0, 0)], .06, .045, IR, (8, 6, 4)[lod], caps=False)
    if lod < 2:
        lathe(B, [(.001, 2.62), (.07, 2.62), (.07, 2.7), (.001, 2.7)], s, GOLD)
        tube(B, [(-.3, 2.66, 0), (.3, 2.66, 0)], .02, .02, IR, 5)
        for sx in (-1, 1): ball(B, (sx * .3, 2.66, 0), .03, GOLD, sub=1)
    lathe(B, [(.001, 3.0), (.12, 3.02), (.17, 3.06), (.15, 3.1), (.001, 3.1)], s, IR)
    lathe(B, [(.12, 3.1), (.19, 3.48), (.001, 3.48)], 4, GLOW)  # tapered glass box (square)
    if lod == 0:
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            tube(B, [(math.cos(a) * .12, 3.1, math.sin(a) * .12), (math.cos(a) * .19, 3.48, math.sin(a) * .19)], .012, .012, IR, 4)
    lathe(B, [(.001, 3.46), (.25, 3.48), (.26, 3.52), (.08, 3.68), (.001, 3.7)], 4, IR)
    lathe(B, [(.001, 3.68), (.035, 3.72), (.04, 3.78), (.001, 3.87)], s, GOLD)
    return B

# ---------------- benches, bins, bollards ----------------
def bench(lod):
    B = Buf()
    for i, z in enumerate((-.17, -.06, .05, .16)):
        rbox(B, (0, .455, z), (1.8, .045, .095), WOOD if i % 2 else WOOD2, seg=4 if lod else 6)
    for i, (y, z) in enumerate(((.62, -.29), (.76, -.32))):
        rbox(B, (0, y, z), (1.8, .1, .04), WOOD2 if i % 2 else WOOD, seg=4 if lod else 6)
    for sx in (-.78, .78):
        tube(B, [(sx, 0, .17), (sx, .2, .16), (sx, .43, .12)], .03, .025, IRON, 6 if lod == 0 else 4)
        tube(B, [(sx, 0, -.2), (sx, .43, -.24), (sx, .86, -.35)], .03, .025, IRON, 6 if lod == 0 else 4)
        tube(B, [(sx, .43, .16), (sx, .62, .12), (sx, .64, -.05), (sx, .6, -.24)], .025, .025, IRON, 6 if lod == 0 else 4)  # curly arm
        if lod == 0: ball(B, (sx, .43, .16), .04, IRON, sub=1)
    return B
def bin_(lod):
    B = Buf(); s = (18, 10)[lod]
    lathe(B, [(.001, 0), (.22, 0), (.24, .05), (.255, .45), (.255, .8), (.24, .82), (.001, .82)], s, M('#2e8b61', .45))
    lathe(B, [(.258, .55), (.262, .58), (.262, .66), (.258, .69)], s, M('#ffd24a', .4))
    lathe(B, [(.001, .8), (.27, .8), (.275, .84), (.22, .89), (.06, .915), (.001, .915)], s, M('#246f4e', .4))
    return B
def bollard(lod, iron):
    B = Buf(); s = (14, 8)[lod]; body = M('#2a2f36', .4, .5) if iron else M('#d6dde5', .3, .6)
    lathe(B, [(.001, 0), (.1, 0), (.095, .06), (.085, .7), (.09, .76), (.075, .86), (.04, .895), (.001, .9)], s, body)
    lathe(B, [(.088, .58), (.091, .6), (.091, .68), (.088, .7)], s, GOLD if iron else M('#ff4d4d', .35, 0., .15, 2.))
    return B

# ---------------- potted plant and cafe table ----------------
def plant():
    B = Buf(); R.seed(5)
    lathe(B, [(.001, 0), (.16, 0), (.2, .05), (.24, .3), (.27, .32), (.27, .36), (.23, .36), (.001, .34)], 18, M('#d9774b', .6))
    for k in range(14):
        a = k / 14 * math.tau + R.uniform(-.2, .2); L = R.uniform(.35, .5); up = R.uniform(.5, .9)
        d = Vector((math.cos(a), 0, math.sin(a))); side = Vector((-d.z, 0, d.x)); p0 = Vector((0, .33, 0)) + d * .04
        pts = [p0 + d * (L * t) + Vector((0, (up - .8 * t) * L * t + .02, 0)) for t in (0, .25, .5, .75, 1.)]
        col = M(green(), .5); v = []; f = []
        for i, p in enumerate(pts):
            w = .085 * math.sin(math.pi * min(1, i / 4 * .95 + .05)) + .005
            v += [tuple(p + side * w), tuple(p + Vector((0, .02, 0))), tuple(p - side * w)]
        for i in range(4):
            a_ = i * 3; f += [(a_, a_ + 3, a_ + 4, a_ + 1), (a_ + 1, a_ + 4, a_ + 5, a_ + 2)]
        B.add(v, f, *col)
    return B
def table():
    B = Buf(); s = 20
    lathe(B, [(.001, .7), (.42, .7), (.44, .72), (.44, .75), (.001, .76)], s, WHITE)
    tube(B, [(0, .05, 0), (0, .7, 0)], .04, .035, IRON, 8)
    lathe(B, [(.001, 0), (.26, 0), (.24, .05), (.001, .07)], s, IRON)
    for k, a in enumerate((math.pi * .1, math.pi * 1.1)):
        c = Vector((math.cos(a) * .62, 0, math.sin(a) * .62)); fwd = -c.normalized(); side = Vector((-fwd.z, 0, fwd.x))
        rbox(B, tuple(c + Vector((0, .45, 0))), (.44, .06, .44), M('#ff6f61' if k else '#3ec1d3', .5), seg=5)
        for sx in (-1, 1):
            for sz in (-1, 1):
                p = c + side * sx * .17 + fwd * sz * .17; tube(B, [tuple(p + Vector((0, .42, 0))), tuple(p)], .018, .018, IRON, 5)
        b0 = c - fwd * .2 + Vector((0, .45, 0))
        for sx in (-1, 1): tube(B, [tuple(b0 + side * sx * .18), tuple(b0 + side * sx * .2 + Vector((0, .42, 0)) - fwd * .04)], .018, .018, IRON, 5)
        tube(B, [tuple(b0 + side * -.2 + Vector((0, .42, 0)) - fwd * .04), tuple(b0 + Vector((0, .48, 0)) - fwd * .05), tuple(b0 + side * .2 + Vector((0, .42, 0)) - fwd * .04)], .03, .03, M('#ff6f61' if k else '#3ec1d3', .5), 6)
    return B

mat = bpy.data.materials.get('KitDetail') or bpy.data.materials.new('KitDetail')
objs = []
def emit(name, B):
    o = buf_object(name, B, sharp=89. if name.split('_')[0] in ('tree', 'shrub', 'shrubf', 'hedge') and 'trunk' not in name else 46., mat=mat); o.name = name; objs.append(o)
for l in range(3):
    emit('palm_trunk_%d' % l, palm_trunk(l)); emit('palm_crown_%d' % l, palm_crown(l))
    emit('tree_trunk_%d' % l, tree_trunk(l)); emit('tree_crown_%d' % l, tree_crown(l))
    emit('lamp_mod_%d' % l, lamp_mod(l)); emit('lamp_old_%d' % l, lamp_old(l))
for l in range(2):
    emit('shrub_%d' % l, bush(l)); emit('shrubf_%d' % l, bush(l, True)); emit('hedge_%d' % l, bush(l, hedge=True))
    emit('bench_%d' % l, bench(l)); emit('bin_%d' % l, bin_(l))
    emit('bollard_steel_%d' % l, bollard(l, False)); emit('bollard_iron_%d' % l, bollard(l, True))
emit('plant_0', plant()); emit('table_0', table())
result = {'objs': len(objs), 'tris': {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}}

if globals().get('EXPORT'):
    for o in sc.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True, export_apply=False, export_yup=True,
                              export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True,
                              export_materials='EXPORT', export_extras=True, export_normals=True, export_tangents=False, export_animations=False)
    result['export'] = EXPORT; result['bytes'] = os.path.getsize(EXPORT)

if globals().get('SHOT'):
    vm = bpy.data.materials.get('sp_vcol') or bpy.data.materials.new('sp_vcol'); vm.use_nodes = True; nt = vm.node_tree; b = nt.nodes.get('Principled BSDF')
    a = nt.nodes.get('sp_attr') or nt.nodes.new('ShaderNodeVertexColor'); a.name = 'sp_attr'; a.layer_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .5; b.inputs['Emission Strength'].default_value = 0.
    vm.use_backface_culling = False
    show = [('palm_trunk_0', 'palm_crown_0', (-9, 0)), ('palm_trunk_0', 'palm_crown_0', (-5.5, -2)), ('tree_trunk_0', 'tree_crown_0', (0, 2)), ('lamp_mod_0', None, (4, -3)), ('lamp_old_0', None, (5.5, -3)),
            ('bench_0', None, (2.5, -4)), ('bin_0', None, (1, -4.5)), ('bollard_steel_0', None, (-1, -5)), ('bollard_iron_0', None, (-1.6, -5)), ('shrub_0', None, (-3, -4)), ('shrubf_0', None, (-2, -3.2)),
            ('hedge_0', None, (6, 0)), ('plant_0', None, (3.5, -5.2)), ('table_0', None, (7.5, -4))]
    for o in objs: o.hide_render = True
    for names in show:
        for nm in names[:2]:
            if not nm: continue
            src = sc.objects[nm]; o = src.copy(); o.data = src.data.copy(); link(o); o.hide_render = False; o.data.materials.clear(); o.data.materials.append(vm)
            o.matrix_world = Matrix.Translation(G2B((names[2][0], 0, names[2][1])))
    gm = bpy.data.materials.get('sp_ground') or bpy.data.materials.new('sp_ground'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.85, .72, .52, 1)
    me = bpy.data.meshes.new('sp_ground'); me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); me.materials.append(gm); link(bpy.data.objects.new('sp_ground', me))
    ld = bpy.data.lights.get('sp_sun') or bpy.data.lights.new('sp_sun', 'SUN'); ld.energy = 4.5; ld.color = (1, .93, .82); ld.angle = math.radians(8)
    s_ = bpy.data.objects.new('sp_sun', ld); link(s_); s_.rotation_euler = (math.radians(50), 0, math.radians(30))
    cd = bpy.data.cameras.get('sp_cam') or bpy.data.cameras.new('sp_cam'); cam = bpy.data.objects.new('sp_cam', cd); link(cam); sc.camera = cam; cd.lens = 28
    cam.location = Vector((0, -17, 4.5)); cam.rotation_euler = (Vector((0, 0, 3.2)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.get('pp_world') or bpy.data.worlds.new('pp_world'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .66, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.1
    sc.render.engine = 'BLENDER_EEVEE'
    for a_, v_ in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('taa_render_samples', 48), ('use_fast_gi', True)):
        try: setattr(sc.eevee, a_, v_)
        except Exception: pass
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = 1800, 900; sc.render.use_compositing = False; sc.render.filepath = SHOT
    bpy.ops.render.render(write_still=True, scene=sc.name)
    result['shot'] = SHOT
