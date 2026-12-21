# Downtown B, part 8.3a: bushes, flowers, planter greenery, pots. The leaf layout comes from four Poly Haven CC0 plants
# (real/models/, see LICENSES.md); every leaf is rebuilt as a clean folded blade, colours are vertex colours (no textures).
import os, random
import numpy as np
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p7_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_plants'); NM = ('bush', 'bushf', 'planting', 'pot', 'bed')
[bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.split('.')[0].startswith(tuple('dtB_proto_' + n for n in NM) + tuple('dtB_i_' + n for n in NM))]
FACT.update({'dtB_planter': ((.86, .74, .56), .55, 0, {}), 'dtB_soil': ((.10, .055, .03), .95, 0, {})}); MATS5 += [m for m in ('dtB_planter', 'dtB_soil', 'dtB_terracotta') if m not in MATS5]
PM = bpy.data.materials['dtB_palm']; Z = np.array((0, 0, 1.0))
DK, MD, LT = np.array((.030, .135, .022)), np.array((.065, .25, .030)), np.array((.17, .42, .045))
PINK, PINK2, ORG, YEL, EYE = (.86, .065, .27), (.93, .22, .44), (.95, .21, .012), (.95, .50, .03), (.16, .05, .02)
def comps(me):
    p = list(range(len(me.vertices)))
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for e in me.edges:
        a, b = f(e.vertices[0]), f(e.vertices[1])
        if a != b: p[a] = b
    g = {}
    for q in me.polygons: g.setdefault(f(q.vertices[0]), []).append(q.index)
    return list(g.values())
def read(name):
    """[(points, mean colour, triangles)] of every loose part, centred on the plant's foot."""
    o = bpy.data.objects[name]; me = o.data; im = next(x.image for x in me.materials[0].node_tree.nodes if x.type == 'TEX_IMAGE' and 'diff' in x.image.name); w, h = im.size
    px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4); uv = me.uv_layers[0].data; V = np.array([o.matrix_world @ v.co for v in me.vertices]); out = []
    for fs in comps(me):
        vs = sorted({v for f in fs for v in me.polygons[f].vertices}); U = np.array([uv[l].uv for f in fs for l in me.polygons[f].loop_indices]); C = px[((U[:, 1] % 1) * (h - 1)).astype(int), ((U[:, 0] % 1) * (w - 1)).astype(int), :3].mean(0); out.append((V[vs], C, len(fs)))
    return out
def foot(parts): P = np.concatenate([p[0] for p in parts]); lo = P[P[:, 2] < P[:, 2].min() + .02].mean(0); lo[2] = P[:, 2].min(); return [(p - lo, q, n) for p, q, n in parts]
def axes(P): m = P.mean(0); w, v = np.linalg.eigh((P - m).T @ (P - m)); return m, v[:, 2], v[:, 1], v[:, 0]
def blade(P, k=1):
    """A loose leaf as stations along its length: [(left, spine, right)], base first (the end nearer the plant's axis)."""
    m, a, b, n = axes(P); t = (P - m) @ a; s = (P - m) @ b; lo, hi = t.min(), t.max(); A, B_ = P[t.argmin()], P[t.argmax()]
    if np.hypot(*A[:2]) + .5 * A[2] > np.hypot(*B_[:2]) + .5 * B_[2]: t, A, B_, lo, hi, = -t, B_, A, -hi, -lo
    R = []
    for j in range(1, k + 1):
        u = lo + (hi - lo) * j / (k + 1); near = np.abs(t - u) < (hi - lo) * .6 / (k + 1); Q, sq = P[near], s[near]
        if len(Q) < 2: continue
        R.append((Q[sq.argmin()], Q.mean(0), Q[sq.argmax()]))
    return A, R, B_
class Mesh:
    def __init__(s): s.V, s.F, s.C, s.N = [], [], [], []
    def tri(s, a, b, d, col, n=None, ca=None):
        k = len(s.V); s.V += [tuple(map(float, q)) for q in (a, b, d)]; s.F.append((k, k + 1, k + 2)); s.C += [(*map(float, q), 1) for q in (ca or (col, col, col))]; s.N += [n] * 3
    def leaf(s, B, cd, cl, grow_=1.0, wide=1.0, ctr=None):
        A, R, T = B; mid = (A + T) / 2; g = lambda q: mid + (q - mid) * grow_; A, T = g(A), g(T); P = []
        for l, m, r in R: l, m, r = g(l), g(m), g(r); e = (r - l) * wide / 2; up = np.cross(T - A, e); up = up / (np.linalg.norm(up) + 1e-9) * (1 if up[2] >= 0 else -1); P.append((m - e, m - up * np.linalg.norm(e) * .35, m + e))
        nn = (mid - ctr) if ctr is not None else Z; nn = nn / (np.linalg.norm(nn) + 1e-9) + Z * .5; nn = tuple(map(float, nn / np.linalg.norm(nn))); tip = cl * 1.15
        if not P: return
        s.tri(A, P[0][1], P[0][0], cd, nn, (cd, cd, cl)); s.tri(A, P[0][2], P[0][1], cd, nn, (cd, cl, cd))
        for p, q in zip(P, P[1:]):
            s.tri(p[0], p[1], q[1], cd, nn, (cl, cd, cd)); s.tri(p[0], q[1], q[0], cl, nn, (cl, cd, cl)); s.tri(p[1], p[2], q[2], cl, nn, (cd, cl, cl)); s.tri(p[1], q[2], q[1], cl, nn, (cd, cl, cd))
        s.tri(P[-1][0], P[-1][1], T, cl, nn, (cl, cd, tip)); s.tri(P[-1][1], P[-1][2], T, cl, nn, (cd, cl, tip))
    def flower(s, p, n, r, col, col2, eye, k=5):
        n = n / np.linalg.norm(n); x = np.cross(n, (.31, .95, .1)); x /= np.linalg.norm(x); y = np.cross(n, x); nn = tuple(map(float, (n + Z * .4) / np.linalg.norm(n + Z * .4))); pt = lambda a, q, h: p + (x * math.cos(a) + y * math.sin(a)) * r * q + n * h * r
        for j in range(k): a = math.tau * j / k; w = math.pi / k; s.tri(p, pt(a - w * .8, .85, .28), pt(a, 1.05, .22), col, nn, (col2, col, col)); s.tri(p, pt(a, 1.05, .22), pt(a + w * .8, .85, .28), col, nn, (col2, col, col))
        for j in range(3): s.tri(pt(math.tau * j / 3, .28, .16), pt(math.tau * (j + 1) / 3, .28, .16), p + n * r * .34, eye, nn)
    def dome(s, r, h, y0, seg, rows, lump, col0, col1, rn, speck=None, cx=0, cz=0):
        """Leafy core: a lumpy dome with soft round shading, darker at the foot; speck tints some points with the flower colour."""
        el = [-.22] + ([.80] if rows == 1 else [1.25 * (k + 1) / rows for k in range(rows)])
        R = [[np.array((cx + math.cos(math.tau * (i + .5 * (j % 2)) / seg) * r * math.cos(e) * (q := 1 + rn.uniform(-lump, lump)), cz + math.sin(math.tau * (i + .5 * (j % 2)) / seg) * r * math.cos(e) * q, y0 + h * math.sin(e) * (1 + rn.uniform(-lump, lump) * .5))) for i in range(seg)] for j, e in enumerate(el)]
        T = np.array((cx, cz, y0 + h)); cc = np.array((cx, cz, y0 - .1 * h)); tint = {}
        def col(q):
            k = tuple(q)
            if k not in tint: g = col0 + (col1 - col0) * min(1, max(0, (q[2] - y0 + .1 * h) / h)); tint[k] = tuple(g * .2 + np.array(speck) * .8) if speck and q[2] > y0 + .2 * h and rn.random() < (.8 if rows == 1 else .45) else tuple(g)
            return tint[k]
        def nv(q): m = (q - cc) * (1, 1, r / h); return tuple(map(float, m / np.linalg.norm(m)))
        def t3(a, b, d):
            m = (a + b + d) / 3 - cc
            if np.dot(np.cross(b - a, d - a), m) < 0: b, d = d, b
            s.tri(a, b, d, None, None, (col(a), col(b), col(d))); s.N[-3:] = [nv(a), nv(b), nv(d)]
        for j_, (A, B_) in enumerate(zip(R, R[1:])):
            for i in range(seg):
                j = (i + 1) % seg
                if j_ % 2 == 0: t3(A[i], A[j], B_[i]); t3(A[j], B_[j], B_[i])
                else: t3(A[i], A[j], B_[j]); t3(A[i], B_[j], B_[i])
        for i in range(seg): t3(R[-1][i], R[-1][(i + 1) % seg], T)
    def done(s, name):
        me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); me.clear_geometry(); me.from_pydata(s.V, [], s.F); me.materials.clear(); me.materials.append(PM); me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', [x for q in s.C for x in q]) if 'Color' not in me.color_attributes else me.color_attributes['Color'].data.foreach_set('color', [x for q in s.C for x in q])
        me.polygons.foreach_set('use_smooth', [True] * len(s.F)); me.update(); me.normals_split_custom_set(s.N); o = bpy.data.objects.new(name, me); c.objects.link(o); o.hide_render = True; o.hide_set(True); return o
def xf(P, s, yaw, t): k, q = math.cos(yaw), math.sin(yaw); return np.stack([(P[:, 0] * k - P[:, 1] * q) * s + t[0], (P[:, 0] * q + P[:, 1] * k) * s + t[1], P[:, 2] * s + t[2]], 1)
# ---- sources
sh = read('ph_shrub_04'); cx = [p[0].mean(0)[0] for p in sh]; shr = []                # four shrubs in one mesh: split at the gaps in x
g_ = sorted(range(len(sh)), key=lambda i: cx[i]); cur = [g_[0]]
for i, j in zip(g_, g_[1:]):
    if cx[j] - cx[i] > .03 and len(cur) > 20: shr.append(cur); cur = []
    cur.append(j)
shr.append(cur); SHR = [foot([sh[i] for i in q]) for q in shr]
LEAF = lambda p: np.ptp(p[0], 0).max() > .012 and p[2] <= 60
GZ = {k: foot(read('ph_flower_gazania_%s_LOD0' % k)) for k in 'efgh'}; PW = [foot(read('ph_periwinkle_plant_0%d_LOD0' % k)) for k in (2, 3, 4)]; AN = {k: foot(read('ph_anthurium_botany_' + k)) for k in ('01_a', '01_b', '04_d')}
isflow = lambda q: q[0] > q[1] * 1.25 and q[0] > .3
rn = random.Random(4); P = {}
def shell(n, r, h, y0, lo=-.12):
    """Evenly spread points and outward directions over a dome (golden-angle spiral)."""
    for k in range(n): z = lo + (1 - lo) * (k + .5) / n; a = k * 2.39996; q = math.sqrt(max(0, 1 - z * z)); d = np.array((math.cos(a) * q, math.sin(a) * q, z)); yield np.array((d[0] * r, d[1] * r, y0 + d[2] * h)), d / np.linalg.norm(d)
def seat(M, B, p, d, size, r, cd, cl, ctr, lift=.38):
    """Put a real leaf's blade at p: it hangs outward and down a little, as on a clipped bush. Its own width and curl stay."""
    A, R, T = B; l0 = np.linalg.norm(T - A)
    if not R: return
    ax = (T - A) / l0; w = R[len(R) // 2][2] - R[len(R) // 2][0]; w = w - ax * (w @ ax); wl = min(.62, max(.34, np.linalg.norm(w) / l0 * 1.25)) * size
    side = np.cross(d, (0.01, .02, 1.0)); side /= np.linalg.norm(side) + 1e-9; down = np.cross(side, d); down = down * (-1 if down[2] > 0 else 1); t = r.uniform(-1.1, 1.1); run = down * math.cos(t) + side * math.sin(t); ln = run * .85 + d * lift; ln /= np.linalg.norm(ln); e = np.cross(ln, d); e /= np.linalg.norm(e)
    a = p - ln * size * .35 + d * .01; tip = a + ln * size; m = a + ln * size * .45 + d * size * .10; M.leaf((a, [(m - e * wl / 2, m, m + e * wl / 2)], tip), cd, cl, 1, 1, ctr)
SL = [blade(p[0]) for S in SHR for p in S if LEAF(p)]; PL = [blade(p[0]) for S in PW for p in S if p[2] >= 40 and p[1][1] > p[1][0] * .85]
def clad(M, n, size, r_, h, y0, src, seed):
    r = random.Random(seed); ctr = np.array((0, 0, y0))
    for p, d in shell(n, r_, h, y0): t = min(1, max(0, d[2])) * .6 + r.uniform(0, .4); seat(M, r.choice(src), p * (1 + r.uniform(-.03, .05)), d, size * r.uniform(.8, 1.2), r, DK * (1 - t) + MD * t, MD * (1 - t) + LT * t, ctr)
def blooms(M, n, fr, r_, h, y0, seed, k=5, lo=.05):
    r = random.Random(seed)
    for p, d in shell(n, r_, h, y0, lo): M.flower(p + d * .05, d + np.array([r.uniform(-.25, .25) for _ in range(3)]), fr * r.uniform(.85, 1.2), PINK, PINK2, YEL, k)
M = Mesh(); M.dome(.48, .66, .22, 10, 3, .05, DK * .6, DK * 1.3, rn); clad(M, 135, .25, .52, .70, .22, SL, 1); P['bush'] = [M.done('dtB_proto_bush')]
M = Mesh(); M.dome(.54, .72, .20, 7, 2, .06, DK, MD * 1.1, rn); clad(M, 14, .42, .54, .72, .20, SL, 2); P['bush'].append(M.done('dtB_proto_bush_lod1'))
M = Mesh(); M.dome(.66, .80, .16, 5, 1, .05, DK, MD * 1.4, rn); P['bush'].append(M.done('dtB_proto_bush_lod2'))
M = Mesh(); M.dome(.48, .62, .22, 10, 3, .05, DK * .6, DK * 1.4, rn); clad(M, 80, .27, .52, .66, .22, PL, 3); blooms(M, 24, .095, .55, .70, .22, 3); P['bushf'] = [M.done('dtB_proto_bushf')]
M = Mesh(); M.dome(.55, .72, .20, 7, 2, .06, DK, MD * 1.1, rn); blooms(M, 9, .13, .55, .70, .20, 5, 3); P['bushf'].append(M.done('dtB_proto_bushf_lod1'))
M = Mesh(); M.dome(.66, .78, .16, 5, 1, .05, DK, MD * 1.4, rn, speck=PINK); P['bushf'].append(M.done('dtB_proto_bushf_lod2'))
def anth(M, key, s, yaw, t, k=2):
    S = AN[key]; ctr = np.array((t[0], t[1], t[2]))
    for p in S:
        X = xf(p[0], s, yaw, t); u = rn.uniform(0, .35); M.leaf(blade(X, k), DK + (MD - DK) * (.3 + u), MD + (LT - MD) * (.15 + u), 1.0, 1.15, ctr)
def gaz(M, key, s, yaw, t, col=ORG, col2=YEL, nl=14, nf=3):
    S = GZ[key]; ctr = np.array((t[0], t[1], t[2] - .1)); Q = []; FL = []
    for p in S:
        X = xf(p[0], s, yaw, t)
        if p[1][0] > p[1][1] * 1.25: FL.append((X.mean(0), p[2]))
    top = sorted(FL, key=lambda q: -q[1])[:nf + 2]; K = []
    for p, _ in top:
        if all(np.linalg.norm(p - q) > .10 for q in K): K.append(p)
    for j in range(nl):                                              # its strap leaves are strips of small faces: one blade per direction, at the plant's own reach
        a = yaw + math.tau * j / nl; reach = s * (.15 + .03 * (j % 3)); d = np.array((math.cos(a), math.sin(a), 0)); e = np.array((-d[1], d[0], 0)); A = np.array(t); h = s * (.045 if j % 2 else .075); T_ = A + d * reach + Z * h * .5; m = A + d * reach * .6 + Z * h; w = e * reach * .16
        M.leaf((A, [(m - w, m, m + w)], T_), MD * .8, (MD + LT) / 2, 1, 1, ctr)
    for p in K[:nf]: M.flower(np.array((p[0], p[1], max(p[2], t[2] + s * .10))), np.array((p[0] - t[0], p[1] - t[1], .25 * s)), s * .052, col, col2, EYE, 5)
# greenery in a palm planter: gazanias round the rim, two leafy tufts by the trunk
M = Mesh(); M.dome(.74, .20, .46, 12, 2, .04, DK * .7, MD * .8, rn)
for k in range(7): a = math.tau * k / 7; gaz(M, 'efgh'[k % 4], 2.1, rn.uniform(0, 6), (math.cos(a) * .52, math.sin(a) * .52, .56), *((ORG, YEL) if k % 2 else (PINK, PINK2)), nl=8, nf=3)
P['planting'] = [M.done('dtB_proto_planting')]
M = Mesh(); M.dome(.80, .34, .50, 6, 1, .05, MD * .8, MD * 1.3, rn, speck=ORG)
P['planting'].append(M.done('dtB_proto_planting_lod1'))
# kiosk pot and round flower bed: stone part by lathe, plants as a second mesh at the same origin
b = B5(); b.lathe(W0, 0, 0, [(.19, 0), (.21, .03), (.20, .06), (.27, .34), (.31, .52), (.335, .54), (.335, .60), (.30, .62), (.27, .58), (.265, .52)], 'dtB_terracotta', seg=13); flat(b, [(.268 * math.cos(math.tau * k / 13), .268 * math.sin(math.tau * k / 13)) for k in range(13)], .53, 'dtB_soil'); o = b.done('dtB_proto_potbase', c, dist=.001); o.hide_render = True; o.hide_set(True); P['potbase'] = [o]
M = Mesh(); anth(M, '01_a', 1.25, .4, (0, 0, .53), 3); anth(M, '01_b', 1.1, 2.4, (0, 0, .53), 3); P['pot'] = [M.done('dtB_proto_pot')]
BR = 1.5; b = B5(); n = 18; b.lathe(W0, 0, 0, [(BR, 0), (BR + .02, .05), (BR + .02, .26), (BR - .02, .32), (BR - .22, .32), (BR - .26, .28), (BR - .26, .20)], 'dtB_planter', seg=n); flat(b, [((BR - .25) * math.cos(math.tau * k / n), (BR - .25) * math.sin(math.tau * k / n)) for k in range(n)], .22, 'dtB_soil'); o = b.done('dtB_proto_bedbase', c, dist=.001); o.hide_render = True; o.hide_set(True); P['bedbase'] = [o]
M = Mesh(); M.dome(1.22, .24, .20, 14, 2, .04, DK * .7, MD * .8, rn)
for k in range(10): a = math.tau * k / 10; gaz(M, 'efgh'[k % 4], 2.8, rn.uniform(0, 6), (math.cos(a) * .88, math.sin(a) * .88, .32), *((ORG, YEL) if k % 2 else (YEL, (.98, .75, .25))), nl=5, nf=3)
for k in range(3): anth(M, ('01_b', '01_a', '01_b')[k], 1.7, k * 2.1, (math.cos(k * 2.1) * .22, math.sin(k * 2.1) * .22, .36), 2)
P['bed'] = [M.done('dtB_proto_bed')]; M = Mesh(); M.dome(1.24, .42, .22, 9, 2, .05, DK, MD, rn, speck=ORG); P['bed'].append(M.done('dtB_proto_bed_lod1')); bpy.context.view_layer.update()
bx = lambda o: [round(x, 2) for x in o.dimensions]
result = {'shrubs': [len(s) for s in SHR], 'tris': {o.name[10:]: (tris([o]), bx(o)) for q in P.values() for o in q}}
