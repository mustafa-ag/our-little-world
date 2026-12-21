# Downtown B, phase 5 helpers: a mesh builder working in facade frames.
# Frame fr = (o, t, n): o a point on the footprint line, t along the wall, n INTO the building. Local coords (a, b, y):
# a along, b inward (0 = the collision line), y up. UVs come from the local coords, so stone never stretches on slanted walls.
import os, math
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
exec(open(KIT + 'downtown_B/p3_lib.py').read(), globals())
TILES.update({'dtB_sandstone': ('soukstone', 2.4, 2.4), 'dtB_lattice': ('lattice', 1.0, 1.0), 'dtB_soukshop': ('soukshop', 8.0, 2.12), 'dtB_deck': ('wood_floor', 2.4, 2.4)})
TROUGH.update({'dtB_sandstone': .72, 'dtB_lattice': .5, 'dtB_soukshop': .25, 'dtB_deck': .55})
FACT.update({'dtB_sandtrim': ((.93, .80, .56), .6, 0, {}), 'dtB_glaze': ((.01, .27, .31), .18, 0, {'coat': .5}),
             'dtB_walnut': ((.13, .055, .022), .5, 0, {}), 'dtB_lampglow': ((1.0, .86, .58), .5, 0, {'emit': 1.2}),
             'dtB_hull': ((.22, .09, .035), .4, 0, {'coat': .3})})
SA, TR, LA, WA, GZ, SH, LG, MB, GO_, BR = 'dtB_sandstone', 'dtB_sandtrim', 'dtB_lattice', 'dtB_walnut', 'dtB_glaze', 'dtB_soukshop', 'dtB_lampglow', 'dtB_marble', 'dtB_gold', 'dtB_bronze'
MATS5 = [SA, TR, LA, WA, GZ, SH, LG, MB, GO_, BR, 'dtB_awning_red', 'dtB_cream', 'dtB_hull', 'dtB_teal', 'dtB_navy', 'dtB_deck']
for _n in ('dtB_sandtrim',):
    _m = bpy.data.materials.get(_n)
    if _m: _m['mhB'] = 0; mat(_n)


class B5:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap')

    def face(s, fr, pts, m, want, uv=None, smooth=False):
        o, t, n = fr; W = lambda a, b, y: G(o[0] + t[0] * a + n[0] * b, y, o[1] + t[1] * a + n[1] * b)
        f = s.bm.faces.new([s.bm.verts.new(W(*p)) for p in pts]); f.material_index = MATS5.index(m); f.smooth = smooth; f.normal_update()
        w = G(t[0] * want[0] + n[0] * want[1], want[2], t[1] * want[0] + n[1] * want[1])
        if uv is None:
            tw, th = TILES[m][1:] if m in TILES else (1, 1); k = max(range(3), key=lambda i: abs(want[i]))
            uv = [((p[1], p[0], p[0])[k] / tw, (p[2], p[2], p[1])[k] / th) for p in pts]
        for l, q in zip(list(f.loops), uv): l[s.uv].uv = q
        if f.normal.dot(w) < 0: f.normal_flip()
        return f

    def box(s, fr, a0, a1, b0, b1, y0, y1, m, skip='kb'):
        """Box; skip: k back (inside), b bottom, t top, l, r, f."""
        P = lambda a, b, y: (a, b, y)
        for k, w, q in (('f', (0, -1, 0), [P(a0, b0, y0), P(a1, b0, y0), P(a1, b0, y1), P(a0, b0, y1)]), ('k', (0, 1, 0), [P(a0, b1, y0), P(a1, b1, y0), P(a1, b1, y1), P(a0, b1, y1)]),
                        ('l', (-1, 0, 0), [P(a0, b0, y0), P(a0, b1, y0), P(a0, b1, y1), P(a0, b0, y1)]), ('r', (1, 0, 0), [P(a1, b0, y0), P(a1, b1, y0), P(a1, b1, y1), P(a1, b0, y1)]),
                        ('t', (0, 0, 1), [P(a0, b0, y1), P(a1, b0, y1), P(a1, b1, y1), P(a0, b1, y1)]), ('b', (0, 0, -1), [P(a0, b0, y0), P(a1, b0, y0), P(a1, b1, y0), P(a0, b1, y0)])):
            if k not in skip: s.face(fr, q, m, w)

    def panel(s, fr, a0, a1, y0, y1, b, holes, m):
        """Flat wall with arched holes: the rectangle and every hole outline are tessellated together."""
        loops = [[(a0, y0), (a1, y0), (a1, y1), (a0, y1)]] + holes; flat = [p for l in loops for p in l]
        for tri in geometry.tessellate_polygon([[Vector((x, y, 0)) for x, y in l] for l in loops]):
            q = [flat[i] for i in tri]
            if abs((q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1])) > 1e-5: s.face(fr, [(x, b, y) for x, y in q], m, (0, -1, 0))

    def sheet(s, fr, pts, b, m): s.face(fr, [(x, b, y) for x, y in pts], m, (0, -1, 0))

    def reveal(s, fr, pts, b0, b1, m, sill=True):
        """The inside faces of an opening (convex outline, pts[0]-pts[1] is the bottom)."""
        cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); L_ = 0
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            if math.dist(p, q) < 1e-6 or (i == 0 and not sill): continue
            nx, ny = -(q[1] - p[1]), q[0] - p[0]                          # ccw outline: inside on the left
            d = math.dist(p, q); tw, th = TILES[m][1:] if m in TILES else (1, 1)
            s.face(fr, [(p[0], b0, p[1]), (q[0], b0, q[1]), (q[0], b1, q[1]), (p[0], b1, p[1])], m, (nx, 0, ny), uv=[(b0 / tw, L_ / th), (b0 / tw, (L_ + d) / th), (b1 / tw, (L_ + d) / th), (b1 / tw, L_ / th)]); L_ += d

    def band(s, fr, inner, outer, b0, b1, m):
        """Raised band between two open outlines of equal length (archivolt): front face and outer rim."""
        for i in range(len(inner) - 1):
            p, q, P, Q = inner[i], inner[i + 1], outer[i], outer[i + 1]
            if math.dist(P, Q) < 1e-5: continue
            s.face(fr, [(p[0], b0, p[1]), (q[0], b0, q[1]), (Q[0], b0, Q[1]), (P[0], b0, P[1])], m, (0, -1, 0))
            nx, ny = Q[1] - P[1], -(Q[0] - P[0]); s.face(fr, [(P[0], b0, P[1]), (Q[0], b0, Q[1]), (Q[0], b1, Q[1]), (P[0], b1, P[1])], m, (nx, 0, ny))

    def lathe(s, fr, a, b, prof, m, seg=8, half=False, smooth=True, mats=None):
        """Turned shape about the vertical through (a, b); half = only the outer half (engaged columns)."""
        N = seg; A = [(math.pi * k / N + math.pi) if half else 2 * math.pi * k / N for k in range(N + 1)]
        for j in range(len(prof) - 1):
            (r0, y0), (r1, y1) = prof[j], prof[j + 1]
            for k in range(N):
                c0, s0, c1, s1 = math.cos(A[k]), math.sin(A[k]), math.cos(A[k + 1]), math.sin(A[k + 1]); cm, sm = (c0 + c1) / 2, (s0 + s1) / 2
                q = [(a + r0 * c0, b + r0 * s0, y0), (a + r0 * c1, b + r0 * s1, y0), (a + r1 * c1, b + r1 * s1, y1), (a + r1 * c0, b + r1 * s0, y1)]
                if r0 < 1e-6: q = q[1:]
                if r1 < 1e-6: q = q[:3]
                s.face(fr, q, (mats[j] if mats else m), (cm * (y1 - y0), sm * (y1 - y0), r0 - r1), smooth=smooth,
                       uv=[((k + e) * r0 * 6.28 / N / 2.4, y / 2.4) for e, y in ((0, y0), (1, y0), (1, y1), (0, y1))][:len(q)])

    def moulding(s, fr, a0, a1, prof, m, ends=True):
        """Profile [(b, y)] (from bottom to top, outward = smaller b) extruded along the wall, with chamfered steps."""
        for (b0, y0), (b1, y1) in zip(prof, prof[1:]):
            s.face(fr, [(a0, b0, y0), (a1, b0, y0), (a1, b1, y1), (a0, b1, y1)], m, (0, -(y1 - y0), b1 - b0))
        if ends:
            for a, w in ((a0, -1), (a1, 1)): s.face(fr, [(a, b, y) for b, y in prof], m, (w, 0, 0))

    def done(s, name, c, dist=.0008):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=dist)
        used = sorted({f.material_index for f in s.bm.faces}); rm = {u: i for i, u in enumerate(used)}
        for f in s.bm.faces: f.material_index = rm[f.material_index]
        for e in s.bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(50): e.smooth = False
        o = from_bm(name, c, s.bm, [MATS5[u] for u in used]); return o


SOUK = DATA['L'][72]; SR = [tuple(p) for p in SOUK['r']]
def edge_frame(i):
    a, b = SR[i], SR[(i + 1) % len(SR)]; l = math.dist(a, b); t = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); return (a, t, (-t[1], t[0])), l
TOWER_W = 4.6                                                         # corner tower: wall length it takes from each edge
TOWERS = [0, 1, 3, 4, 7, 8]                                           # corners with a tower
GATES = {}                                                            # edge -> centre of the gate along the edge
for e, p in ((8, (-51, 142.7)), (0, (-1.2, 152.4))):
    (o, t, n), l = edge_frame(e); GATES[e] = (p[0] - o[0]) * t[0] + (p[1] - o[1]) * t[1]
GATE_W = 9.6
WALL = .35                                                            # wall plane behind the line; the columns stand in front of it
def mitre(i, d):
    """How much shorter (+) or longer (-) a wall line moved d inward gets at corner i."""
    t0, t1 = edge_frame(i - 1)[0][1], edge_frame(i)[0][1]
    return d * math.tan(math.atan2(t0[0] * t1[1] - t0[1] * t1[0], t0[0] * t1[0] + t0[1] * t1[1]) / 2)
def inset_ring(d):
    out = []
    for i in range(len(SR)):
        (o, t, n), l = edge_frame(i); m = mitre(i, d); out.append((o[0] + t[0] * m + n[0] * d, o[1] + t[1] * m + n[1] * d))
    return out
