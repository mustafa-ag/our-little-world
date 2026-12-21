# Light copies of the Cartoon cars for Graphics = Fast: same body, same colours, same places as kit_cars_fn.glb, far fewer
# triangles. Reuses the shapes in ../style_cars_fn.py (read only). Output: models/kit_cars_lite_fn.glb, objects
#   lite_<type>_paint_<0|1|2>, lite_<type>_detail_<0|1|2> (no wheels), litewheel_<0|1|2>.
# run: tools/agent_test/bl.sh - kit/cars_B/build_lite.py <out.glb> <backup.blend>
import sys, os, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, '..', 'style_cars_fn.py')).read()
exec(src[:src.index('def build_car(')])
OUT, BLEND = sys.argv[sys.argv.index('--') + 1:][:2]
PAINT = (1500, 700, 260); WSEG = (20, 12, 8)

UG = ((0, .07, .29, .5, .71, .93, 1), (0, .09, .5, .91, 1), (0, .5, 1)); WG = ((0, .16, .5, .84, 1), (0, .2, .8, 1), (0, .5, 1)); OFF = (.012, .016, .03)
def patch(B, bvh, fn, d, lod):
    """one window: a shared grid projected on the body, corners cut like the full car's"""
    U, V_ = UG[lod], WG[lod]; ni, nj = len(U) - 1, len(V_) - 1; corner = lod < 2
    # the part of the pane the full car really shows: its 14 x 5 grid, cells whose rays all meet the body
    H = [[project(BODY[0], fn(i / 14, j / 5), d, .008)[0] is not None for i in range(15)] for j in range(6)]
    cell = [[all((H[j][i], H[j][i + 1], H[j + 1][i], H[j + 1][i + 1])) and ((i + .5) / 7 - 1) ** 4 + ((j + .5) / 2.5 - 1) ** 6 <= 1.05 for i in range(14)] for j in range(5)]
    mid = [i for i in range(14) if cell[2][i]]; row = [j for j in range(5) if sum(cell[j]) >= max(1, len(mid) * .6)]
    if not mid or not row: return
    u0, u1, w0, w1 = mid[0] / 14, (mid[-1] + 1) / 14, row[0] / 5, (row[-1] + 1) / 5
    U = [lerp(u0, u1, x) for x in U]; V_ = [lerp(w0, w1, x) for x in V_]
    def proj(p):
        a = project(bvh, p, d, OFF[lod])[0]
        return a if a is not None else project(BODY[0], p, d, OFF[lod])[0]
    P = [[proj(fn(U[i], V_[j])) for i in range(ni + 1)] for j in range(nj + 1)]
    v = []; f = []; ix = {}
    def vid(j, i):
        if (j, i) not in ix: ix[(j, i)] = len(v); v.append(tuple(P[j][i]))
        return ix[(j, i)]
    for j in range(nj):
        for i in range(ni):
            c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            if corner:  # drop the outer corner of each corner cell: a chamfer instead of a stair step
                k = {(0, 0): 0, (0, ni - 1): 1, (nj - 1, ni - 1): 2, (nj - 1, 0): 3}.get((j, i))
                if k is not None: c = [x for n, x in enumerate(c) if n != k]
            if any(P[a][b] is None for a, b in c): continue
            f.append(tuple(vid(a, b) for a, b in c))
    if len(f) < ni * nj: print('pane', len(f), 'of', ni * nj, 'lod', lod, 'd', d)
    if not f: return
    # lift the corners until no part of a pane dips under the paint (the body bulges between the few glass corners)
    N = Vector(d).normalized(); worst = 0.
    for it in range(12):
        lift = [0.] * len(v); worst = 0.
        for ff in f:
            for tri in [(ff[0], ff[k], ff[k + 1]) for k in range(1, len(ff) - 1)] + ([(ff[1], ff[2], ff[3])] if len(ff) == 4 else []):
                A, B_, C = (Vector(v[k]) for k in tri)
                for a in range(6):
                    for b in range(6 - a):
                        w = (a / 5, b / 5, (5 - a - b) / 5); q = A * w[0] + B_ * w[1] + C * w[2]; loc = bvh.ray_cast(q + N * .3, -N, .6)[0]
                        if loc is None: continue
                        h = (loc - q).dot(N) + .008
                        if h > 0:
                            worst = max(worst, h)
                            for k, wk in zip(tri, w): lift[k] = max(lift[k], h * min(1., wk * 1.5))
        if worst < .001: break
        v = [tuple(Vector(p) + N * l) for p, l in zip(v, lift)]
    if worst > .004: print('pane still dips', round(worst, 4), 'lod', lod)
    s = 0.
    for ff in f:
        a, b, c = (Vector(v[ff[k]]) for k in range(3)); s += (b - a).cross(c - a).dot(Vector(d))
    if s < 0: f = [tuple(reversed(x)) for x in f]
    B.add(v, f, *GLASS)

def glass_l(B, S, bvh, lod):
    (zb0, zb1), (zt0, zt1) = S['cab']; y0 = S['belt'] + .1; y1 = S['roof'] - .2; hw = S['W'] / 2 * .97
    H = S['roof'] - S['belt'] + .1
    def zr(y): t = (y - (S['belt'] - .1)) / H; return lerp(zb0, zt0, t ** 1.4), lerp(zb1, zt1, t ** 1.1)
    def wd(y): t = (y - (S['belt'] - .1)) / H; return lerp(hw * .95, hw * S['tw'], t)
    for s in (-1, 1):
        def side(u, w, a, b):
            y = lerp(y0, y1 - .03, w); z0, z1 = zr(y); z0 += .16; z1 -= .2
            return (s * wd(y), y, lerp(lerp(z0, z1, a), lerp(z0, z1, b), u))
        for a, b in ((0., .47), (.53, 1.)): patch(B, bvh, lambda u, w: side(u, w, a, b), (s, 0, 0), lod)
    for zs in (1, -1):
        def scr(u, w):
            y = lerp(y0 + .02, y1, w); z0, z1 = zr(y); return (lerp(-1, 1, u) * (wd(y) - .1), y, (z1 + .3) if zs > 0 else (z0 - .3))
        patch(B, bvh, scr, (0, .35, zs), lod)

def bumpers_l(B, S, bvh, lod):
    """the bumper as one swept tube with rounded ends instead of eight overlapping capsules"""
    hw = S['W'] / 2; F = S['L'] / 2; y = S['clear'] + .2; seg = (8, 6, 4)[lod]; nk = (8, 6, 4)[lod]; r = .075
    for zs in (1, -1):
        pts = []
        for k in range(nk + 1):
            p, _ = project(bvh, (lerp(-hw * .9, hw * .9, k / nk), y, zs * F), (0, 0, zs), .03)
            if p is not None: pts.append(p)
        if len(pts) < 2: continue
        d0 = (pts[0] - pts[1]).normalized(); d1 = (pts[-1] - pts[-2]).normalized()
        ring = [(p, r) for p in pts]
        if lod == 0: ring = [(pts[0] + d0 * r * .7, r * .68)] + ring + [(pts[-1] + d1 * r * .7, r * .68)]
        v = []; f = []
        for i, (p, rr) in enumerate(ring):
            t = (ring[min(i + 1, len(ring) - 1)][0] - ring[max(i - 1, 0)][0]).normalized(); up = Vector((0, 1, 0)); sd = t.cross(up).normalized(); up = sd.cross(t)
            for q in range(seg): a = math.tau * (q + .5) / seg; v.append(tuple(p + (sd * math.cos(a) + up * math.sin(a)) * rr))
        for i in range(len(ring) - 1):
            for q in range(seg): a = i * seg + q; b = i * seg + (q + 1) % seg; f.append((a, b, b + seg, a + seg))
        f.append(tuple(reversed(range(seg)))); f.append(tuple(range((len(ring) - 1) * seg, len(ring) * seg)))
        B.add(v, orient_out(v, f), *BUMP)
        p, nn = project(bvh, (0, y + .1, zs * F), (0, 0, zs), .08)
        if p is not None: dome(B, p, nn, .24, .07, .012, PLATEF if zs > 0 else PLATER, 4, 1, up=(0, 1, 0))

def lights_l(B, S, bvh, lod):
    hw = S['W'] / 2; F = S['L'] / 2; yl = S['belt'] - .16; seg, rg = ((14, 3), (10, 2), (8, 1))[lod]
    for s in (-1, 1):
        c, n = project(bvh, (s * hw * .56, yl, F), (0, 0, 1), .004)
        if c is not None:
            if lod < 2: dome(B, c - n * .006, n, .15, .15, .035, RING, seg, 2 if lod == 0 else 1)
            dome(B, c + n * .006, n, .12, .12, .05, HEAD, seg, rg)
        c, n = project(bvh, (s * hw * .6, S['belt'] - .12, -F), (0, 0, -1), .004)
        if c is not None: dome(B, c, n, .14, .07, .03, TAIL, seg, max(1, rg - 1), up=(0, 1, 0))
    c, n = project(bvh, (0, yl - .2, F), (0, 0, 1), .002)
    if c is not None: dome(B, c, n, .34, .065, .02, DARK, (14, 10, 6)[lod], 2 if lod == 0 else 1, up=(0, 1, 0))

def trims_l(B, S, bvh, lod):
    hw = S['W'] / 2
    for s in (-1, 1):
        if lod == 0:
            for zz in ((S['cab'][0][1] - .45,) if S.get('spoiler') else (S['cab'][0][1] - .45, (S['cab'][0][0] + S['cab'][0][1]) / 2 - .1)):
                p, n = project(bvh, (s * hw, S['belt'] - .08, zz), (s, 0, 0), .006)
                if p is not None: dome(B, p, n, .07, .022, .016, DARK, 8, 1, up=(0, 1, 0))
        for zw in (S['zf'], S['zr']):
            seg = (10, 7, 4)[lod]; r = S['R'] + .055; w = .3; v = []; fs = []
            for i in range(seg + 1):
                a = -.25 + (math.pi + .5) * i / seg
                for xx in (s * (S['wx'] - w / 2), s * (S['wx'] + w / 2)): v.append((xx, S['R'] + r * math.sin(a), zw + r * math.cos(a)))
            # only the side seen from outside (towards the axle)
            for i in range(seg):
                a = i * 2; q = (a, a + 1, a + 3, a + 2); A_, B_, C_ = (Vector(v[k]) for k in q[:3]); m = (A_ + B_ + C_) / 3
                fs.append(q if (B_ - A_).cross(C_ - A_).dot(Vector((0, S['R'] - m.y, zw - m.z))) > 0 else tuple(reversed(q)))
            B.add(v, fs, *DARK)
    if S.get('spoiler'):
        F = S['L'] / 2; p, n = project(bvh, (0, S['belt'] + .05, -F + .25), (0, 1, 0), .0)
        if p is not None:
            if lod < 2:
                for s in (-1, 1): v, f = kitlib.box(s * .55, p.y + .06, p.z - .025, .05, .14, .06); B.add(v, f, *DARK)
            if lod == 2: v, f = kitlib.box(0, p.y + .14, p.z - .08, 1.6, .08, .1)
            else:
                sg = (8, 6)[lod]; v = []; f = []
                for x, rr in ((-.8, .03), (-.75, .05), (.75, .05), (.8, .03)):
                    for q in range(sg): a = math.tau * q / sg; v.append((x, p.y + .14 + rr * math.sin(a), p.z - .08 + rr * math.cos(a)))
                for i in range(3):
                    for q in range(sg): a = i * sg + q; b = i * sg + (q + 1) % sg; f.append((a, b, b + sg, a + sg))
                f += [tuple(reversed(range(sg))), tuple(range(3 * sg, 4 * sg))]; f = orient_out(v, f)
            B.add(v, f, *DARK)
    v, f = kitlib.box(0, S['clear'] + .1, 0, S['W'] * .55, .06, S['L'] * .7); B.add(v, f, *DARK)

def wheel_l(lod, R=.335):
    B = Buf(); seg = WSEG[lod]; w = .125
    prof = ([(R * .64, -w), (R * .92, -w), (R, -w * .6), (R, w * .6), (R * .92, w + .003), (R * .66, w + .006)],
            [(R * .64, -w), (R, -w * .8), (R, w * .8), (R * .66, w + .006)], [(R, -w), (R, w), (R * .62, w + .006)])[lod]
    v, f = lathe_x(prof, seg); B.add(v, f, *TYRE)
    hub = ([(R * .66, w + .006), (R * .45, w + .04), (.001, w + .055)], [(R * .66, w + .006), (.001, w + .055)], [(R * .62, w + .006), (.001, w + .04)])[lod]
    v, f = lathe_x(hub, seg); B.add(v, f, *CAP)
    if lod == 0:  # five bolts and a centre button, as on the full wheel
        for i in range(5):
            a = math.tau * i / 5 + .3; v, f = lathe_x([(.018, 0), (.0005, .014)], 5)
            B.add([(p[0] + w + .034, p[1] + math.cos(a) * R * .3, p[2] + math.sin(a) * R * .3) for p in v], f, *CAPD)
        v, f = lathe_x([(.045, .003), (.0005, .02)], 10); B.add([(p[0] + w + .046, p[1], p[2]) for p in v], f, *RING)
    if lod < 2: v, f = lathe_x([(R * .66, -w - .002), (.001, -w + .02)], seg); B.add(v, [tuple(reversed(x)) for x in f] if lod else f, *DARK); 
    if lod == 0: B.add(v, [tuple(reversed(x)) for x in f], *DARK)
    return B

mats = [bpy.data.materials.new('KitPaint'), bpy.data.materials.new('KitDetail')]; objs = []
for name, S in SPECS.items():
    body, cab = build_body(S); hv, hf, _ = mesh_data(body); bvh = bvh_of(hv, hf); BODY = [bvh]
    for lod in range(3):
        o = body.copy(); o.data = body.data.copy(); link(o); o = decimate(o, PAINT[lod]); v, f, _ = mesh_data(o); kill(o)
        P = Buf().add(v, f, '#ffffff'); n = 'lite_%s_paint_%d' % (name, lod); a = buf_object(n, P, sharp=50., mat=mats[0], attrs=False); a.name = n
        D = Buf(); lb = bvh_of(v, f); glass_l(D, S, lb, lod); lights_l(D, S, lb, lod); bumpers_l(D, S, bvh, lod); trims_l(D, S, bvh, lod)
        n = 'lite_%s_detail_%d' % (name, lod); b = buf_object(n, D, sharp=40., mat=mats[1]); b.name = n; objs += [a, b]
    kill(body)
for lod in range(3):
    n = 'litewheel_%d' % lod; o = buf_object(n, wheel_l(lod), sharp=35., mat=mats[1]); o.name = n; objs.append(o)
for o in objs:
    bb = [Vector(c) for c in o.bound_box]; lo = [min(c[i] for c in bb) for i in range(3)]; hi = [max(c[i] for c in bb) for i in range(3)]
    print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(x, 2) for x in lo + hi])
for o in sc.objects: o.select_set(o in objs)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, use_active_scene=True, export_apply=False, export_yup=True,
    export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_materials='EXPORT',
    export_extras=True, export_normals=True, export_tangents=False, export_animations=False)
print('bytes', os.path.getsize(OUT)); bpy.ops.wm.save_as_mainfile(filepath=BLEND)
