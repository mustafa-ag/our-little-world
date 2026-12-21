# Downtown B, part 2.1: the Dubai Mall's shell, swept round footprint L[76] (CCW: inside on the left).
# Profile points (inward, up) in metres; inward = left of travel. Negative inward = projects out over the street
# (only above 6 m). Collision = the footprint line: at walking height nothing is outside it.
#   UPPER (closed loop, everywhere): gold LED band 6.0-7.2, stone 7.2-12, glass band 12-15 (0.15 back), stone 15-21.2,
#     stepped cornice 21.2-21.95 (0.6 out), stone parapet to 27.0 with a cap, roof deck level 25.8 inside.
#   GROUND (0-6 m, open runs off the hero front): plinth on the line, shop window recess 0.30 (0.3-4.4), stone to 6.0;
#     textured with sB_shopfront (v = height / 6). The hero front gets real bays in part 2.2.
import os, math
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
L = {}; exec(open(KIT + 'downtown_B/lib.py').read(), L)
bpy, bmesh, G = L['bpy'], L['bmesh'], L['G']
L['TILES'].update({'dtB_mallstone': ('mallstone', 2.4, 2.4), 'dtB_shopfront': ('shopfront', 18.0, 6.0),
                   'dtB_mallglass': ('mallglass', 6.0, 3.0)})
L['TROUGH'].update({'dtB_mallstone': .55, 'dtB_shopfront': .2, 'dtB_mallglass': .08})
L['FACT'].update({'dtB_gold': ((.96, .61, .15), .30, .55, {}), 'dtB_led': ((1.0, .80, .45), .4, 0, {'emit': 3.0})})
HERO_R = 160.0
c = L['coll']('dtB_mall'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith('dtB_mall_shell')]
ring = L['clean_ring'](L['DATA']['L'][76]['r'])
A = sum(ring[j - 1][0] * ring[j][1] - ring[j][0] * ring[j - 1][1] for j in range(len(ring))) / 2
if A < 0: ring = ring[::-1]
n = len(ring)
S, Gd, Gl, LED, GOLD = 0, 1, 2, 3, 4                                   # material slots
MATS = ['dtB_mallstone', 'dtB_shopfront', 'dtB_mallglass', 'dtB_led', 'dtB_gold']
UPPER = [((0, 6.0), S), ((-.20, 6.0), S), ((-.20, 6.35), GOLD), ((-.12, 6.35), LED), ((-.12, 6.55), GOLD),
         ((-.20, 6.55), S), ((-.20, 7.0), S), ((0, 7.2), S), ((0, 12.0), S), ((.15, 12.0), Gl), ((.15, 15.0), S),
         ((0, 15.0), S), ((0, 21.2), S), ((-.25, 21.2), S), ((-.25, 21.45), S), ((-.45, 21.45), S), ((-.45, 21.65), S),
         ((-.60, 21.65), S), ((-.60, 21.95), S), ((0, 21.95), S), ((0, 26.75), S), ((-.08, 26.75), S), ((-.08, 27.0), S),
         ((.50, 27.0), S), ((.50, 25.8), None)]
GROUND = [((0, 0.0), Gd), ((0, .3), Gd), ((.30, .3), Gd), ((.30, 4.4), Gd), ((0, 4.4), Gd), ((0, 6.0), None)]
# each entry: point, material of the segment that starts at this point (None = last point)


def frame(i, closed_idx):
    """Mitred inward offset direction and scale at ring vertex i."""
    P = ring; a, b, cc = P[i - 1], P[i], P[(i + 1) % n]
    d0 = (b[0] - a[0], b[1] - a[1]); l0 = math.hypot(*d0); d0 = (d0[0] / l0, d0[1] / l0)
    d1 = (cc[0] - b[0], cc[1] - b[1]); l1 = math.hypot(*d1); d1 = (d1[0] / l1, d1[1] / l1)
    n0 = (-d0[1], d0[0]); n1 = (-d1[1], d1[0])                         # left of travel in (x, z) for a CCW ring: (-dz, dx)
    m = (n0[0] + n1[0], n0[1] + n1[1]); lm = math.hypot(*m); m = (m[0] / lm, m[1] / lm)
    return m, 1.0 / max(.4, m[0] * n0[0] + m[1] * n0[1])


# arc length at every ring vertex
U = [0.0]
for i in range(1, n + 1): U.append(U[-1] + math.dist(ring[i - 1], ring[i % n]))


flips = [0]
def build(name, idx, prof, closed):
    """Sweep prof along ring vertices idx (list of ring indices, in order)."""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    pts = [p for p, _ in prof]
    vlen = [0.0]
    for k in range(1, len(pts)): vlen.append(vlen[-1] + math.dist(pts[k - 1], pts[k]))
    rings = []
    for i in idx:
        m, s = frame(i, closed); x, z = ring[i]
        rings.append([bm.verts.new(G(x + m[0] * o * s, y, z + m[1] * o * s)) for o, y in pts])
    segs = len(idx) if closed else len(idx) - 1
    for t in range(segs):
        i0, i1 = idx[t], idx[(t + 1) % len(idx)]
        u0 = U[i0]; u1 = U[i1] if i1 != 0 or not closed else U[n]
        if u1 < u0: u1 = U[n] + U[i1]
        ra, rb = rings[t], rings[(t + 1) % len(idx)]
        mm = frame(i0, closed)[0]; mm2 = frame(i1, closed)[0]; mx, mz = (mm[0] + mm2[0]) / 2, (mm[1] + mm2[1]) / 2
        for k in range(len(pts) - 1):
            mi = prof[k][1]
            f = bm.faces.new((ra[k], rb[k], rb[k + 1], ra[k + 1])); f.material_index = mi
            do, du = pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]
            want = G(mx * -du, do, mz * -du)                              # outward normal of the profile segment
            f.normal_update()
            if f.normal.dot(want) < 0: f.normal_flip(); flips[0] += 1
            tw, th = L['TILES'].get(MATS[mi], ('', 1.0, 1.0))[1:]
            if mi == Gd: vv = (pts[k][1] / 6.0, pts[k + 1][1] / 6.0)
            else: vv = (vlen[k] / th, vlen[k + 1] / th)
            for l, (uu, v_) in zip(f.loops, ((u0, vv[0]), (u1, vv[0]), (u1, vv[1]), (u0, vv[1]))):
                l[uvl].uv = (uu / tw, v_)
    if not closed:                                                      # end caps (stone), facing out of the run
        for r_, a_, b_ in ((rings[0], idx[1], idx[0]), (rings[-1], idx[-2], idx[-1])):
            try:
                f = bm.faces.new(r_); f.material_index = S; f.normal_update()
                t_ = G(ring[b_][0] - ring[a_][0], 0, ring[b_][1] - ring[a_][1])
                if f.normal.dot(t_) < 0: f.normal_flip()
            except ValueError: pass
    o = L['from_bm'](name, c, bm, MATS)
    for p in o.data.polygons: p.use_smooth = False
    return o


objs = [build('dtB_mall_shell_upper', list(range(n)), UPPER, True)]
# ground storey: runs of edges NOT within HERO_R of the spawn (edge i goes ring[i-1] -> ring[i])
def seg_d(a, b, p):
    dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz)))
    return math.dist((a[0] + t * dx, a[1] + t * dz), p)
hero = [seg_d(ring[i - 1], ring[i], L['SP']) < HERO_R for i in range(n)]
runs, cur = [], []
start = hero.index(True) if any(hero) else 0
for k in range(1, n + 1):
    i = (start + k) % n
    if not hero[i]: cur.append(i)
    elif cur: runs.append(cur); cur = []
if cur: runs.append(cur)
for r_i, run in enumerate(runs):
    idx = [(run[0] - 1) % n] + run                                      # vertices of the run's edges
    objs.append(build('dtB_mall_shell_ground_%02d' % r_i, idx, GROUND, False))
# check: facade faces at walking height must lie on the line (inward offset 0..0.30) and face outward
import numpy as np
R_ = np.array(ring); x0, z0 = R_[:, 0], R_[:, 1]; x1, z1 = np.roll(x0, -1), np.roll(z0, -1)
def pip(x, z):
    cr = ((z0 > z) != (z1 > z)) & (x < (x1 - x0) * (z - z0) / np.where(z1 == z0, 1e-12, z1 - z0) + x0); return cr.sum() % 2 == 1
bad = tot = out_low = 0
for o in objs:
    mw = o.matrix_world; P = o.data.polygons
    for j in range(0, len(P), 7):
        p = P[j]; w = mw @ p.center; nn = p.normal
        if abs(nn.z) > .3 or w.z > 25.7: continue
        tot += 1
        if not pip(w.x - nn.x * .5, -(w.y - nn.y * .5)): bad += 1          # behind every outer face is the inside
    if 'ground' in o.name:
        for v in o.data.vertices:
            w = mw @ v.co
            if w.z < 3 and not pip(w.x - .0, -w.y) and min(math.dist((w.x, -w.y), q) for q in ring[::1]) > .06:
                pass
result = {'objects': len(objs), 'ground_runs': len(runs), 'hero_edges': sum(hero), 'tris': L['tris'](objs),
          'tris_upper': L['tris'](objs[:1]), 'normal_samples': tot, 'facing_inside': bad, 'flipped_at_build': flips[0],
          'perimeter': round(U[n])}
