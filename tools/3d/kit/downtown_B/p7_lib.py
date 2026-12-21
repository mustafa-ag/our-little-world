# Downtown B, phase 7 helpers: footprints to walls, ledges, roofs. Rings are counter-clockwise in (x, z) = inside on the left.
import os
exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p5_lib.py')).read(), globals())
TILES.update({'dtB_towerglass': ('towerglass', 12.0, 14.4), 'dtB_towerstone': ('towerstone', 12.0, 14.4), 'dtB_midwall': ('midwall', 12.0, 14.4),
              'dtB_oldtown': ('oldtown', 12.0, 15.0), 'dtB_burjglass': ('burjglass', 6.2, 8.6), 'dtB_shopwin': ('shopfront', 18.0, 6.0)})
TROUGH.update({'dtB_towerglass': .16, 'dtB_towerstone': .5, 'dtB_midwall': .6, 'dtB_oldtown': .7, 'dtB_burjglass': .14, 'dtB_shopwin': .12})
FACT.update({'dtB_white': ((.90, .80, .62), .5, 0, {}), 'dtB_burjsilver': ((.80, .83, .87), .30, .35, {}), 'dtB_roof': ((.58, .48, .35), .8, 0, {}), 'dtB_render': ((.80, .50, .25), .7, 0, {})})
WT, SV, RF, GW = 'dtB_white', 'dtB_burjsilver', 'dtB_roof', 'dtB_shopwin'
MATS5 += ['dtB_towerglass', 'dtB_towerstone', 'dtB_midwall', 'dtB_oldtown', 'dtB_burjglass', 'dtB_shopwin', WT, SV, RF, 'dtB_render']
for _n in (WT, RF):
    _m = bpy.data.materials.get(_n)
    if _m: _m['mhB'] = 0; mat(_n)
RD = 'dtB_render'
PANE = {'dtB_towerglass': (1.5, 8), 'dtB_towerstone': (3.0, 4), 'dtB_midwall': (3.0, 4), 'dtB_burjglass': (1.55, 4), 'dtB_oldtown': (4.0, 3), 'dtB_shopwin': (4.5, 4)}
W0 = ((0, 0), (1, 0), (0, 1))
def area(r): return sum(r[j - 1][0] * r[j][1] - r[j][0] * r[j - 1][1] for j in range(len(r))) / 2
def centroid(r):
    A = area(r); k = [(r[j - 1][0] * r[j][1] - r[j][0] * r[j - 1][1]) for j in range(len(r))]
    return (sum((r[j - 1][0] + r[j][0]) * k[j] for j in range(len(r))) / 6 / A, sum((r[j - 1][1] + r[j][1]) * k[j] for j in range(len(r))) / 6 / A)
def segd(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1))); return math.dist(p, (a[0] + t * dx, a[1] + t * dz))
def inside(p, r):
    c_ = False
    for i in range(len(r)):
        a, b = r[i - 1], r[i]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c_ = not c_
    return c_
def sdist(p, r): d = min(segd(p, r[j - 1], r[j]) for j in range(len(r))); return -d if inside(p, r) else d
def simplify(r, tol):
    """Douglas-Peucker on a closed ring, started at its two farthest points."""
    r = clean_ring(r); r = r if area(r) > 0 else r[::-1]; n = len(r)
    if n < 5: return r
    i0 = max(range(n), key=lambda i: math.dist(r[0], r[i])); i1 = max(range(n), key=lambda i: math.dist(r[i0], r[i])); i0, i1 = sorted((i0, i1))
    def dp(P):
        if len(P) < 3: return P
        k = max(range(1, len(P) - 1), key=lambda i: segd(P[i], P[0], P[-1]))
        return [P[0], P[-1]] if segd(P[k], P[0], P[-1]) <= tol else dp(P[:k + 1])[:-1] + dp(P[k:])
    return dp(r[i0:i1 + 1])[:-1] + dp(r[i1:] + r[:i0 + 1])[:-1]
def grow(r, d):
    """Offset a ring outward by d (negative = inward) with mitred corners, limited to 2 d."""
    out = []; n = len(r)
    for i in range(n):
        a, p, q = r[i - 1], r[i], r[(i + 1) % n]; l0, l1 = math.dist(a, p), math.dist(p, q); n0 = ((p[1] - a[1]) / l0, -(p[0] - a[0]) / l0); n1 = ((q[1] - p[1]) / l1, -(q[0] - p[0]) / l1)
        mx, mz = n0[0] + n1[0], n0[1] + n1[1]; l = math.hypot(mx, mz)
        if l < .2: out.append((p[0] + n0[0] * d, p[1] + n0[1] * d)); continue
        k = min(2.0, 1 / ((mx * n0[0] + mz * n0[1]) / l)) * d; out.append((p[0] + mx / l * k, p[1] + mz / l * k))
    return out
def scale(r, s, c_=None): c_ = c_ or centroid(r); return [(c_[0] + (p[0] - c_[0]) * s, c_[1] + (p[1] - c_[1]) * s) for p in r]
def strip(b, R0, y0, R1, y1, m, v=None, seed=0, smooth=False, skip=None):
    """Wall or sloped band between two rings. Facade tiles get whole panes on every edge; v = (v0, v1) in tile units."""
    n = len(R0)
    for i in range(n):
        if skip and skip(i): continue
        p, q, P, Q = R0[i], R0[(i + 1) % n], R1[i], R1[(i + 1) % n]; dx, dz = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dz)
        if l < 1e-4: continue
        run = ((p[0] - P[0]) * dz - (p[1] - P[1]) * dx) / l; up = y1 - y0; uv = None
        if m in PANE and v:
            w, k = PANE[m]; c_ = max(1, round(l / w)); o = (i * 5 + seed) % k; u0, u1 = o / k, (o + c_) / k
            if m == 'dtB_oldtown' and l < 2.2: u0, u1 = .29, .38
            uv = [(u0, v[0]), (u1, v[0]), (u1, v[1]), (u0, v[1])]
        b.face(W0, [(p[0], p[1], y0), (q[0], q[1], y0), (Q[0], Q[1], y1), (P[0], P[1], y1)], m, (dz / l * up, -dx / l * up, run) if abs(up) > 1e-6 else (0, 0, 1 if run > 0 else -1), uv=uv, smooth=smooth)
def wall(b, r, y0, y1, m, seed=0, r1=None, smooth=False, yb=None): th = TILES[m][2]; yb = y0 if yb is None else yb; strip(b, r, y0, r1 or r, y1, m, ((y0 - yb) / th, (y1 - yb) / th), seed, smooth)
def flat(b, r, y, m):
    for t in geometry.tessellate_polygon([[Vector((p[0], p[1], 0)) for p in r]]): b.face(W0, [(r[i][0], r[i][1], y) for i in t], m, (0, 0, 1))
def ledge(b, r, y, out, h, m, inner=None):
    """Chamfered stone band: sloped underside, face, sloped top back to the wall (or to the ring `inner`)."""
    O = grow(r, out); strip(b, r, y, O, y + h * .35, m); strip(b, O, y + h * .35, O, y + h * .85, m); strip(b, O, y + h * .85, inner or r, y + h, m)
def spot(r, k=1, gap=10.0):
    """Roomy places inside a footprint: the k points farthest from its edges, at least gap apart."""
    xs, zs = [p[0] for p in r], [p[1] for p in r]; st = max(1.5, (max(xs) - min(xs)) / 24); P = []
    x = min(xs)
    while x < max(xs):
        z = min(zs)
        while z < max(zs):
            if inside((x, z), r): P.append((-sdist((x, z), r), x, z))
            z += st
        x += st
    P.sort(reverse=True); out = []
    for d, x, z in P:
        if all(math.hypot(x - q[1], z - q[2]) > gap for q in out): out.append((d, x, z))
        if len(out) == k: break
    return out
def mainaxis(r): a, b = max(((r[j - 1], r[j]) for j in range(len(r))), key=lambda e: math.dist(*e)); l = math.dist(a, b); return ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
def block(cx, cz, t, w, d): n = (-t[1], t[0]); return [(cx + t[0] * a * w / 2 + n[0] * e * d / 2, cz + t[1] * a * w / 2 + n[1] * e * d / 2) for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
