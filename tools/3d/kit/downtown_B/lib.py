# Downtown B: shared helpers. Reuses kit/mamahouse_B/lib.py (box, sweep, lathe, prism, tube, box_uv, finish, bvh, ...)
# with Downtown's own scene, materials and backups. GAME coordinates: x east, y up, z south; G() -> Blender (x, -z, y).
# Use: L = {}; exec(open(KIT+'downtown_B/lib.py').read(), L)
import os, json, math
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
exec(open(KIT + 'mamahouse_B/lib.py').read(), globals())
import bpy, bmesh
from mathutils import Vector, Matrix, geometry, kdtree

SCN = 'downtown_B'
DATA = json.load(open(KIT + 'dt_fn_data.json'))
SP, FC = DATA['sp'], DATA['c']                       # spawn, fountain centre
TILES.update({'dtB_paving': ('paving', 2.4, 2.4), 'dtB_promenade': ('promenade', 3.0, 3.0), 'dtB_quay': ('stone', 1.0, 1.32),
              'dtB_asphalt': ('asphalt', 4.0, 4.0), 'dtB_lawn': ('lawn', 2.0, 2.0), 'dtB_marble': ('marble', 2.4, 2.4)})
TROUGH.update({'dtB_paving': .62, 'dtB_promenade': .6, 'dtB_quay': .62, 'dtB_asphalt': .62, 'dtB_lawn': .85, 'dtB_marble': .25})
FACT.update({
    'dtB_coping': ((.90, .86, .78), .55, 0, {}), 'dtB_terracotta': ((.62, .24, .10), .65, 0, {}),
    'dtB_kerb': ((.66, .64, .60), .62, 0, {}), 'dtB_roadpaint': ((.90, .88, .80), .62, 0, {}),
    'dtB_rim': ((.92, .90, .86), .4, 0, {}), 'dtB_poolwater': ((.02, .30, .42), .03, 0, {'coat': .5}),
    'dtB_wetstone': ((.30, .27, .22), .35, 0, {}),
})


def backup(tag=''):
    os.makedirs(BLEND, exist_ok=True); n = 1
    while os.path.exists(BLEND + 'downtown_v%03d.blend' % n): n += 1
    p = BLEND + 'downtown_v%03d.blend' % n
    bpy.data.libraries.write(p, {bpy.data.scenes[SCN]}, fake_user=True, compress=True)
    return os.path.basename(p)


def zone_d(x, z):
    return math.hypot(x - SP[0], z - SP[1])


def mesh_from(name, c, V, F, mats, fmat, smooth=False):
    """Mesh from game-coord verts V [(x,y,z)], faces F, material names, per-face material index."""
    me = bpy.data.meshes.new(name); me.from_pydata([G(*v) for v in V], [], F); me.update()
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    for m in mats: me.materials.append(mat(m))
    me.polygons.foreach_set('material_index', fmat)
    for p in me.polygons: p.use_smooth = smooth
    box_uv(o); return o


def rings_of(poly):
    """A data polygon: either a ring [[x,z],...] or rings [[[x,z],...], holes...]."""
    return poly if isinstance(poly[0][0], (list, tuple)) else [poly]


def clean_ring(r, eps=.05):
    out = []
    for p in r:
        if not out or math.dist(out[-1], p) > eps: out.append((float(p[0]), float(p[1])))
    if len(out) > 2 and math.dist(out[0], out[-1]) <= eps: out.pop()
    return out


def border_edge(a, b, H=480.0, eps=.5):
    """True for an edge lying on the map's outer border (not a shore)."""
    return any(abs(a[k] - s * H) < eps and abs(b[k] - s * H) < eps for k in (0, 1) for s in (-1, 1))


def shore_edges():
    """Every land-ring edge that borders water (not the map border), as ((x,z),(x,z)) with land on the LEFT."""
    E = []
    for poly in DATA['land']:
        for i, r in enumerate(rings_of(poly)):
            r = clean_ring(r)
            # outer rings CCW (land inside on the left), holes CW: orient by signed area
            A = sum(r[j - 1][0] * r[j][1] - r[j][0] * r[j - 1][1] for j in range(len(r))) / 2
            want_ccw = (i == 0)
            if (A > 0) != want_ccw: r = r[::-1]
            for j in range(len(r)):
                a, b = r[j - 1], r[j]
                if not border_edge(a, b): E.append((a, b))
    return E


def shore_kd(E, step=.5):
    """KD tree over shore edges sampled every `step` m: distance-to-shore lookups."""
    pts = []
    for a, b in E:
        n = max(1, int(math.dist(a, b) / step))
        for k in range(n): t = k / n; pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    kd = kdtree.KDTree(len(pts))
    for i, p in enumerate(pts): kd.insert((p[0], p[1], 0), i)
    kd.balance(); return kd


def chains(E):
    """Link edges (a,b) into runs where one ends where the next starts. Returns [(points, closed)]."""
    runs, cur = [], [E[0]]
    for a, b in E[1:]:
        if math.dist(cur[-1][1], a) < 1e-3: cur.append((a, b))
        else: runs.append(cur); cur = [(a, b)]
    runs.append(cur)
    out = []
    for r in runs:
        pts = [tuple(r[0][0])] + [tuple(b) for a, b in r]
        closed = math.dist(pts[0], pts[-1]) < 1e-3
        if closed: pts.pop()
        out.append((pts, closed))
    return out


def fillet(pts, closed, r=.6, step=15.0):
    """Round every corner of a polyline with a quadratic curve (tangent length r*tan(turn/2), capped at 45 % of the
    shorter neighbour edge), sampled every <= `step` degrees, so a swept profile never spikes at sharp corners."""
    n = len(pts); res = []
    for i in range(n):
        p = Vector(pts[i])
        if not closed and (i == 0 or i == n - 1): res.append(tuple(p)); continue
        a, b = Vector(pts[i - 1]), Vector(pts[(i + 1) % n])
        d0, d1 = (p - a), (b - p); l0, l1 = d0.length, d1.length
        if l0 < 1e-6 or l1 < 1e-6: continue
        d0 /= l0; d1 /= l1
        th = math.acos(max(-1, min(1, d0.dot(d1))))
        if th < math.radians(8): res.append(tuple(p)); continue
        t = min(r * math.tan(min(th, math.radians(170)) / 2), .45 * l0, .45 * l1)
        P0, P1 = p - d0 * t, p + d1 * t
        k = max(2, int(math.ceil(math.degrees(th) / step)))
        for j in range(k + 1):
            s = j / k; q = P0 * (1 - s) ** 2 + p * 2 * s * (1 - s) + P1 * s * s
            res.append((q.x, q.y))
    return res


def shore_runs():
    return [(fillet(p, c), c) for p, c in chains(shore_edges())]


def land_test():
    """Fast point-in-land test (any land polygon, ring parity)."""
    import numpy as np
    polys = [[np.array(clean_ring(r)) for r in rings_of(p)] for p in DATA['land']]
    def inland(x, z):
        for pr in polys:
            par = False
            for r in pr:
                x0, z0 = r[:, 0], r[:, 1]; x1, z1 = np.roll(x0, -1), np.roll(z0, -1)
                cr = ((z0 > z) != (z1 > z)) & (x < (x1 - x0) * (z - z0) / np.where(z1 == z0, 1e-12, z1 - z0) + x0)
                par ^= bool(cr.sum() % 2)
            if par: return True
        return False
    return inland


def face_water(o, inland, every=7):
    """Flip a one-sided shore strip so its faces look out over the water (majority vote on sampled faces)."""
    me = o.data; to_land = to_water = 0
    for p in list(me.polygons)[::every]:
        if abs(p.normal.z) > .9: continue
        cc, n = p.center, p.normal
        if inland(cc.x + n.x * .3, -(cc.y + n.y * .3)): to_land += 1
        else: to_water += 1
    if to_land > to_water:
        for p in me.polygons: p.flip()
        me.update()
    return to_land, to_water
