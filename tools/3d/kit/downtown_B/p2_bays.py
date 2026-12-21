# Downtown B, part 2.2: the hero shopfront bays on the mall's lake front (edges within 160 m of the spawn).
# Local frame per bay: t = along the facade, n = inward (into the mall), y = up. Distances 'in' from the footprint line.
#   pier   1.0 wide, front ON the line, 0..0.6 in, 0..6.0 (plinth 1.1 wide 0..0.45, capital 1.2 wide 5.55..6.0, 0.10 out)
#   lintel between piers 5.5..6.0, front on the line         sign wall 4.2..5.5 at 0.30 in, bronze board 0.22..0.30 in
#   window 0.35..4.2 at 0.40 in (one shop from sB_shopfront), bronze frame + mullions at thirds + transom at 3.0
#   stone plinth 0..0.35 at 0.20 in                           awning on every third bay (above 3.5 m, 1.2 out)
# The entrance (pylons L80-L82) is left open for phase 3.
import os, math
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
g = {}; exec(open(KIT + 'downtown_B/p2_shell.py').read(), g)          # shell + its materials and helpers (ring, hero)
L = g['L']; bpy, bmesh, G = L['bpy'], L['bmesh'], L['G']
from mathutils import Vector
L['TILES'].update({'dtB_shopwin': ('shopfront', 18.0, 6.0)}); L['TROUGH'].update({'dtB_shopwin': .12})
L['FACT'].update({'dtB_bronze': ((.20, .13, .07), .35, 1.0, {}), 'dtB_awning_a': ((.04, .36, .38), .7, 0, {'sheen': .4}),
                  'dtB_awning_b': ((.86, .80, .66), .7, 0, {'sheen': .4})})
c = g['c']; [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith(('dtB_mall_bays', 'dtB_mall_win'))]
ring, n, hero, U = g['ring'], g['n'], g['hero'], g['U']
BAY = 6.0
ENT = [L['DATA']['L'][i]['r'] for i in (80, 81, 82)]


def near_entrance(p, pad=2.5):
    for poly in ENT:
        xs = [q[0] for q in poly]; zs = [q[1] for q in poly]
        # distance to polygon (edges) or inside
        for j in range(len(poly)):
            a, b = poly[j - 1], poly[j]; dx, dz = b[0] - a[0], b[1] - a[1]
            t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz)))
            if math.dist((a[0] + t * dx, a[1] + t * dz), p) < pad: return True
    return False


# hero runs as vertex lists
runs, cur = [], []
start = hero.index(False)
for k in range(1, n + 1):
    i = (start + k) % n
    if hero[i]: cur.append(i)
    elif cur: runs.append(cur); cur = []
if cur: runs.append(cur)


def run_points(run):
    """Pier stations along a run: at sharp corners (> 25 deg) and evenly ~BAY apart between them."""
    vids = [(run[0] - 1) % n] + run
    P = [ring[i] for i in vids]
    keep = [0]
    for k in range(1, len(P) - 1):
        a, b, cc = P[k - 1], P[k], P[k + 1]
        d0 = (b[0] - a[0], b[1] - a[1]); d1 = (cc[0] - b[0], cc[1] - b[1])
        t = abs(math.degrees(math.atan2(d0[0] * d1[1] - d0[1] * d1[0], d0[0] * d1[0] + d0[1] * d1[1])))
        if t > 25: keep.append(k)
    keep.append(len(P) - 1)
    st = []                                                             # (point, tangent, corner?)
    for s0, s1 in zip(keep, keep[1:]):
        seg = P[s0:s1 + 1]; Ls = [0]
        for a, b in zip(seg, seg[1:]): Ls.append(Ls[-1] + math.dist(a, b))
        nb = max(1, round(Ls[-1] / BAY))
        for q in range(nb + (1 if s1 == keep[-1] else 0)):
            d = Ls[-1] * q / nb
            j = max(0, min(len(seg) - 2, next((m for m in range(len(seg) - 1) if Ls[m + 1] >= d - 1e-9), len(seg) - 2)))
            f = (d - Ls[j]) / max(1e-9, Ls[j + 1] - Ls[j]); a, b = seg[j], seg[j + 1]
            p = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            st.append([p, q == 0 and s0 in keep[1:-1]])
    return st


def tan_in(a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz); t = (dx / l, dz / l); return t, (-t[1], t[0])


bm = bmesh.new(); bmb = bmesh.new(); bmw = bmesh.new(); uvw = bmw.loops.layers.uv.new('UVMap')
MI = {}
MATS = ['dtB_mallstone', 'dtB_bronze', 'dtB_awning_a', 'dtB_awning_b']
MATW = ['dtB_shopwin']


def obox(o, t, nn, a0, a1, b0, b1, y0, y1, m):
    """Box in a local frame: along t a0..a1, inward b0..b1, up y0..y1. No back face (hidden inside the mall) and no
    bottom on the ground. Stone goes to the bevelled mesh, bronze to a plain one. Faces wound outward."""
    B = bmb if m == 'dtB_bronze' else bm
    def P(a, b, y): return B.verts.new(G(o[0] + t[0] * a + nn[0] * b, y, o[1] + t[1] * a + nn[1] * b))
    v = [P(a, b, y) for y in (y0, y1) for b in (b0, b1) for a in (a0, a1)]
    F = {'bot': (0, 1, 3, 2), 'top': (4, 6, 7, 5), 'front': (0, 4, 5, 1), 'back': (2, 3, 7, 6), 'l': (0, 2, 6, 4), 'r': (1, 5, 7, 3)}
    for k_, f in F.items():
        if k_ == 'back' or (k_ == 'bot' and y0 <= 0): continue
        ff = B.faces.new([v[i] for i in f]); ff.material_index = MATS.index(m)
        ff.normal_update()
        cen = sum((v[i].co for i in range(8)), Vector()) / 8
        if ff.normal.dot(ff.calc_center_median() - cen) < 0: ff.normal_flip()


def oprism(o, t, nn, a0, a1, prof, m):
    """Closed prism: profile [(in, up)] extruded along t from a0 to a1."""
    def P(a, b, y): return bm.verts.new(G(o[0] + t[0] * a + nn[0] * b, y, o[1] + t[1] * a + nn[1] * b))
    r0 = [P(a0, b, y) for b, y in prof]; r1 = [P(a1, b, y) for b, y in prof]; k = len(prof)
    fs = [bm.faces.new(r0), bm.faces.new(r1[::-1])] + [bm.faces.new((r0[i], r0[(i + 1) % k], r1[(i + 1) % k], r1[i])) for i in range(k)]
    for ff in fs: ff.material_index = MATS.index(m)


def quad_win(o, t, nn, a0, a1, b, y0, y1, shop, vt0, vt1):
    """Window or logo face facing out (-nn), UVs from shop column `shop` of sB_shopfront, texture rows vt0..vt1 (m)."""
    def P(a, y): return bmw.verts.new(G(o[0] + t[0] * a + nn[0] * b, y, o[1] + t[1] * a + nn[1] * b))
    v = [P(a0, y0), P(a1, y0), P(a1, y1), P(a0, y1)]
    f = bmw.faces.new(v); f.normal_update()
    if f.normal.dot(G(-nn[0], 0, -nn[1])) < 0: f.normal_flip()
    u0, u1 = shop * 4.5 / 18 + .004, (shop + 1) * 4.5 / 18 - .004
    for l in f.loops:
        p = l.vert.co; a = (Vector((p.x, p.y)) - Vector((o[0], -o[1]))).dot(Vector((t[0], -t[1])))
        y = p.z; fu = (a - a0) / (a1 - a0); fv = (y - y0) / (y1 - y0)
        l[uvw].uv = (u0 + (u1 - u0) * fu, (vt0 + (vt1 - vt0) * fv) / 6.0)


def sd(p):
    """Signed distance of a game (x, z) point to the footprint line: + outside the mall."""
    best = 1e9; inside = False
    for j in range(n):
        a, b = ring[j - 1], ring[j]; dx, dz = b[0] - a[0], b[1] - a[1]
        t_ = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz)))
        best = min(best, math.dist((a[0] + t_ * dx, a[1] + t_ * dz), p))
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: inside = not inside
    return -best if inside else best


def push_in(o, t, nn, pts):
    """Move the local origin inward until every (a, b) sample point is on or inside the line."""
    out = max(sd((o[0] + t[0] * a + nn[0] * b, o[1] + t[1] * a + nn[1] * b)) for a, b in pts)
    sh = max(0.0, out + .01); return (o[0] + nn[0] * sh, o[1] + nn[1] * sh), sh


bays = piers = skipped = 0; shifts = []
for run in runs:
    st = run_points(run)
    for k, (p, corner) in enumerate(st):
        a = st[max(0, k - 1)][0]; b = st[min(len(st) - 1, k + 1)][0]
        t, nn = tan_in(a, b)
        if near_entrance(p): continue
        w0 = .7 if corner else .5; p0 = p
        for w in (w0, .4, .3, .22):                                     # tight corners: a narrower pier
            S_ = [(-w - .05, 0), (w + .05, 0), (0, 0), (-w - .05, .65), (w + .05, .65)]
            p, sh = push_in(p0, t, nn, S_)
            if max(sd((p[0] + t[0] * a + nn[0] * b, p[1] + t[1] * a + nn[1] * b)) for a, b in S_) <= .02 and sh < .4: break
        shifts.append(sh)
        obox(p, t, nn, -w - .05, w + .05, 0, .65, 0, .45, 'dtB_mallstone')              # plinth (front on the line)
        obox(p, t, nn, -w, w, .05, .6, .45, 5.55, 'dtB_mallstone')                      # shaft
        obox(p, t, nn, -w - .1, w + .1, -.10, .6, 5.55, 6.0, 'dtB_mallstone')            # capital (above 3 m)
        obox(p, t, nn, -.45, .45, -.20, .3, 7.0, 20.7, 'dtB_mallstone')                  # pilaster (giant order)
        obox(p, t, nn, -.55, .55, -.28, .3, 20.7, 21.2, 'dtB_mallstone')                # pilaster cap
        piers += 1
    for k in range(len(st) - 1):
        pa, pb = st[k][0], st[k + 1][0]
        if near_entrance(pa) or near_entrance(pb): skipped += 1; continue
        t, nn = tan_in(pa, pb); Lb = math.dist(pa, pb)
        o = pa; a0, a1 = .5 if not st[k][1] else .7, Lb - (.5 if not st[k + 1][1] else .7)
        if a1 - a0 < 1.0: continue
        shop = bays % 4
        o, sh = push_in(o, t, nn, [(a0 + (a1 - a0) * f_, b_) for f_ in (0, .25, .5, .75, 1) for b_ in (.18, .6)]); shifts.append(sh)
        obox(o, t, nn, a0, a1, .20, .6, 0, .35, 'dtB_mallstone')                       # bay plinth
        obox(o, t, nn, a0, a1, 0, .6, 5.5, 6.0, 'dtB_mallstone')                        # lintel on the line
        obox(o, t, nn, a0, a1, .30, .6, 4.2, 5.5, 'dtB_mallstone')                      # sign wall
        mid = (a0 + a1) / 2; bw = min(2.8, (a1 - a0) - .8)
        obox(o, t, nn, mid - bw / 2, mid + bw / 2, .22, .30, 4.45, 5.25, 'dtB_bronze')  # sign board
        quad_win(o, t, nn, mid - bw / 2 + .05, mid + bw / 2 - .05, .219, 4.5, 5.2, shop, 3.62, 4.38)
        # window frame: sill, head, jambs, mullions at thirds, transom
        obox(o, t, nn, a0, a1, .18, .42, .35, .43, 'dtB_bronze')
        obox(o, t, nn, a0, a1, .30, .42, 4.12, 4.2, 'dtB_bronze')
        for x0 in (a0, a1 - .08): obox(o, t, nn, x0, x0 + .08, .30, .42, .43, 4.12, 'dtB_bronze')
        for f_ in (1 / 3, 2 / 3):
            x = a0 + (a1 - a0) * f_; obox(o, t, nn, x - .03, x + .03, .34, .42, .43, 4.12, 'dtB_bronze')
        obox(o, t, nn, a0, a1, .34, .42, 2.97, 3.03, 'dtB_bronze')
        quad_win(o, t, nn, a0, a1, .40, .43, 4.12, shop, .4, 3.55)
        if bays % 3 == 1:                                                                # awning (all above 3.5 m)
            oprism(o, t, nn, a0 + .05, a1 - .05, [(.30, 4.32), (.30, 4.40), (-1.2, 3.82), (-1.2, 3.55), (-1.14, 3.55), (-1.14, 3.76)],
                   'dtB_awning_a' if (bays // 3) % 2 else 'dtB_awning_b')
        bays += 1
for B in (bm,):
    pr = [f for f in B.faces if f.material_index in (2, 3)]
    if pr: bmesh.ops.recalc_face_normals(B, faces=pr)
pr = [f for f in bm.faces if f.material_index in (2, 3)]
o1 = L['from_bm']('dtB_mall_bays', c, bm, MATS); L['box_uv'](o1); L['finish'](o1, bev=.025, seg=1)
o3 = L['from_bm']('dtB_mall_bays_bronze', c, bmb, MATS); L['box_uv'](o3)
# pilasters round the rest of the mall, every ~12 m, plain (no bevel: seen from far)
[bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith('dtB_mall_pilasters')]
bm = bmesh.new(); far_n = 0
U_, acc = 0.0, 6.0
for i in range(n):
    if hero[i]: acc = 6.0; continue
    a, b = ring[i - 1], ring[i]; Le = math.dist(a, b); d = 12.0 - acc
    t, nn = tan_in(a, b)
    while d < Le:
        p = (a[0] + (b[0] - a[0]) * d / Le, a[1] + (b[1] - a[1]) * d / Le)
        if d > .6 and Le - d > .6:
            obox(p, t, nn, -.45, .45, -.20, .3, 7.0, 20.7, 'dtB_mallstone'); obox(p, t, nn, -.55, .55, -.28, .3, 20.7, 21.2, 'dtB_mallstone')
            far_n += 1
        d += 12.0
    acc = Le - (d - 12.0)
o4 = L['from_bm']('dtB_mall_pilasters_far', c, bm, MATS); L['box_uv'](o4)
for p in o4.data.polygons: p.use_smooth = False
for p in o3.data.polygons: p.use_smooth = False
o2 = L['from_bm']('dtB_mall_windows', c, bmw, MATW)
for p in o2.data.polygons: p.use_smooth = False
result = {'max_push_in': round(max(shifts), 3), 'pushed': sum(1 for x in shifts if x > .011), 'pilasters_far': far_n, 'tris_far': L['tris']([o4]), 'runs': len(runs), 'bays': bays, 'piers': piers, 'skipped_entrance': skipped,
          'tris_bays': L['tris']([o1]), 'tris_bronze': L['tris']([o3]), 'tris_windows': L['tris']([o2]), 'tris_shell': g['result']['tris']}
