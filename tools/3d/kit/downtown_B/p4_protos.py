# Downtown B, parts 4.1-4.3: furniture prototypes at the origin, front = local +z (the water side). LOD0 near, LOD1 far.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p3_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
FACT['dtB_frost'] = ((.90, .97, 1.0), .6, 0, {'alpha': .72}); FACT['dtB_railglass'] = ((.74, .94, .97), .08, 0, {'alpha': .42}); FACT['dtB_lampglow'] = ((1.0, .86, .58), .5, 0, {'emit': 1.2})
NA, GO, WO, ST, GL, LG = 'dtB_navy', 'dtB_gold', 'dtB_wood', 'dtB_steel', 'dtB_railglass', 'dtB_lampglow'
for _n in ('dtB_railglass',):
    _m = bpy.data.materials.get(_n)
    if _m: _m['mhB'] = 0
def smooth(P, n=3):
    """Catmull-Rom through the points (2D or 3D)."""
    Q = [tuple(2 * a - b for a, b in zip(P[0], P[1]))] + list(P) + [tuple(2 * a - b for a, b in zip(P[-1], P[-2]))]; R = []
    for i in range(1, len(Q) - 2):
        for k in range(n):
            t = k / n; R.append(tuple(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (3 * b - a - 3 * c_ + d) * t ** 3) for a, b, c_, d in zip(*Q[i - 1:i + 3])))
    return R + [tuple(P[-1])]
c = coll('dtB_protos'); clear(c)
P = {}
def bx(x0, y0, z0, x1, y1, z1, m, bev=.0): return box('p', c, x0, y0, z0, x1, y1, z1, m, bev=bev, seg=1)
def quad(pts, m, want): return custom('p', c, pts, [(0, 1, 2, 3)], m, want=want, closed=False)
def open_tube(x0, x1, y, r, seg, m):
    """Straight handrail without end caps (they sit inside the post collars), smooth."""
    V = [(x, y + r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg)) for x in (x0, x1) for k in range(seg)]
    o = custom('p', c, V, [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)], m, closed=False)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    for f in bm.faces:
        q = f.calc_center_median()
        if f.normal.dot(Vector((0, q.y, q.z - y))) < 0: f.normal_flip()
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    return o
def post(x):
    return [bx(x - .05, 0, -.04, x + .05, 1.0, .04, NA, .015), bx(x - .10, .035, -.08, x + .10, .065, .08, NA, .01),
            lathe('p', c, [(.05, .98), (.068, 1.0), (.072, 1.05), (.055, 1.10), (0, 1.125)], (x, 0, 0), GO, seg=8, caps=False)]

# ---- 4.1 rail: x -1.2..1.2, post at -1.2
def glass():                                                          # clear pane with a frosted safety stripe
    return join([quad([(-1.12, a, 0), (1.12, a, 0), (1.12, b_, 0), (-1.12, b_, 0)], m, (0, 0, 1)) for a, b_, m in ((.17, .58, GL), (.58, .72, 'dtB_frost'), (.72, .93, GL))], 'p')
P['rail'] = join(post(-1.2) + [glass(), open_tube(-1.2, 1.2, 1.045, .045, 7, WO), bx(-1.15, .11, -.03, 1.15, .18, .03, ST), bx(-1.15, .92, -.018, 1.15, .95, .018, ST)]
                 + [bx(x - .03, y - .04, -.03, x + .03, y + .04, .03, GO) for x in (-1.13, 1.13) for y in (.40, .75)], 'dtB_proto_rail')
P['rail_lod1'] = join([bx(-1.25, 0, -.04, -1.15, 1.08, .04, NA), glass(), open_tube(-1.2, 1.2, 1.045, .05, 4, WO)], 'dtB_proto_rail_lod1')
P['railpost'] = join(post(0), 'dtB_proto_railpost'); P['railpost_lod1'] = join([bx(-.05, 0, -.04, .05, 1.08, .04, NA)], 'dtB_proto_railpost_lod1')

# ---- 4.2 lamp: swan neck towards +z, lantern hanging at z .78
def neck(n, r0, r1, seg):
    """Post top and swan neck as one tapering tube."""
    pts = [(0, 3.3, 0), (0, 3.75, 0)] + [(0, 3.95 + .42 * math.sin(a), .39 - .39 * math.cos(a)) for a in [math.pi * k / n for k in range(n + 1)]] + [(0, 3.80, .78)]
    o = tube('p', c, pts, 1.0, NA, seg=seg); me = o.data
    N = len(pts)
    for i, v in enumerate(me.vertices):                              # taper: scale each ring about its centre
        k = i // seg; ce = G(*pts[k]); v.co = ce + (v.co - ce) * (r0 + (r1 - r0) * k / (N - 1))
    return o
def lantern(seg):
    z = .78; o = [lathe('p', c, [(0, 3.84), (.05, 3.82), (.07, 3.76), (.19, 3.66), (.21, 3.62), (.17, 3.61)], (0, 0, z), NA, seg=seg, caps=False),
                  lathe('p', c, [(.155, 3.61), (.165, 3.45), (.10, 3.18), (0, 3.18)], (0, 0, z), LG, seg=seg, caps=False)]
    return o
def flat(o):
    for p in o.data.polygons: p.use_smooth = False
    return o
lamp = [lathe('p', c, [(.26, 0), (.26, .10), (.22, .14), (.19, .22), (.17, .50), (.19, .54), (.19, .60), (.11, .68), (.085, .80)], (0, 0, 0), NA, seg=12, caps=False),
        lathe('p', c, [(.085, .80), (.062, 3.30)], (0, 0, 0), NA, seg=10, caps=False), neck(8, .060, .035, 8)] + [flat(o) for o in lantern(6)]
for y, r in ((.82, .105), (2.55, .085), (3.32, .085)): lamp.append(lathe('p', c, [(r - .03, y - .04), (r, y - .025), (r, y + .025), (r - .03, y + .04)], (0, 0, 0), GO, seg=10, caps=False))
for k in range(6):                                                    # lantern ribs and finial
    a = 2 * math.pi * k / 6; ca, sa = math.cos(a), math.sin(a)
    lamp.append(tube('p', c, [(.17 * ca, 3.61, .78 + .17 * sa), (.178 * ca, 3.45, .78 + .178 * sa), (.11 * ca, 3.17, .78 + .11 * sa)], .012, GO, seg=4))
lamp += [lathe('p', c, [(.115, 3.20), (.115, 3.16), (.05, 3.12), (.035, 3.06), (0, 3.02)], (0, 0, .78), GO, seg=8, caps=False),
         tube('p', c, [(0, 3.40 + .02 * k, .04 + .0045 * k * k / 2) for k in range(5)] + [(0, 3.60 + .13 * (1 - .65 * k / 14) * math.sin(-.9 + 8.2 * k / 14) + .12, .16 + .13 * (1 - .65 * k / 14) * math.cos(-.9 + 8.2 * k / 14) - .01) for k in range(15)], .014, GO, seg=5)]
P['lamp'] = join(lamp, 'dtB_proto_lamp')
P['lamp_lod1'] = join([lathe('p', c, [(.25, 0), (.17, .58), (.075, .80), (.062, 3.35)], (0, 0, 0), NA, seg=4, caps=False), neck(3, .06, .045, 3), lathe('p', c, [(0, 3.84), (.21, 3.62), (.0, 3.61)], (0, 0, .78), NA, seg=4, caps=False), lathe('p', c, [(.16, 3.61), (.10, 3.16), (0, 3.06)], (0, 0, .78), LG, seg=4, caps=False)], 'dtB_proto_lamp_lod1')

# ---- 4.3 bench (faces +z; origin = middle of its solid) and bin
def seat_pt(t): return (.25 - .50 * t, .475 - .035 * math.sin(math.pi * min(1, t * 1.05)))   # z, y over the seat, gently dished
b = []
for k in range(5):
    z, y = seat_pt((k + .5) / 5); b.append(bx(-.88, y - .04, z - .043, .88, y, z + .043, WO, .012))
for k in range(4):                                                    # leaning back slats
    y0 = .56 + .115 * k; z0 = -.262 - .035 * k; dz = .032
    o = custom('p', c, [(x, y, z) for x in (-.88, .88) for y, z in ((y0, z0), (y0 + .09, z0 - dz * .8), (y0 + .09, z0 - dz * .8 - .035), (y0, z0 - .035))],
               [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], WO, bev=.01); b.append(o)
def scroll(cz, cy, r, a0, turns, n): return [(cz + r * (1 - .6 * k / n) * math.cos(a0 + turns * 2 * math.pi * k / n), cy + r * (1 - .6 * k / n) * math.sin(a0 + turns * 2 * math.pi * k / n)) for k in range(n + 1)]
for x in (-.80, .80):
    T = lambda pts, r, m=NA, s=6: b.append(tube('p', c, [(x, y, z) for z, y in pts], r, m, seg=s))
    T(smooth([(.30, .0), (.235, .17), (.25, .36), (.19, .415), (.0, .385), (-.22, .405), (-.325, .56), (-.465, 1.02)], 2), .034, s=6)        # front leg, seat bearer, back stay
    T(smooth([(-.34, .0), (-.24, .19), (-.20, .40)], 3), .034, s=6)                                                                       # back leg
    T([(-.37, .72), (-.15, .705), (.06, .70)] + scroll(.21, .61, .09, math.pi * .62, -1.1, 9), .027, GO)                              # arm with a scroll
    T([(.235, .42), (.20, .55)], .027)
    T(smooth([(.235, .17), (.0, .11), (-.24, .17)], 3), .022, s=5)                                                                                     # stretcher
    for z in (.30, -.34): b.append(lathe('p', c, [(.062, 0), (.062, .03), (.034, .065)], (x, 0, z), NA, seg=8, caps=False))
P['bench'] = join(b, 'dtB_proto_bench')
b = [bx(-.88, .43, -.25, .88, .47, .25, WO), custom('p', c, [(x, y, z) for x in (-.88, .88) for y, z in ((.56, -.27), (.99, -.40), (.99, -.44), (.56, -.31))], [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], WO)]
for x in (-.80, .80): b += [bx(x - .025, 0, .20, x + .025, .67, .25, NA), bx(x - .025, 0, -.31, x + .025, .67, -.26, NA), bx(x - .025, .67, -.31, x + .025, .71, .25, GO)]
P['bench_lod1'] = join(b, 'dtB_proto_bench_lod1')
R = .20
bn = [lathe('p', c, [(R - .03, 0), (R - .01, .02), (R - .02, .06), (R - .015, .66), (R + .01, .68), (R + .01, .71), (R - .03, .71), (R - .04, .45), (0, .45)], (0, 0, 0), NA, seg=14, caps=False)]
for k in range(12):                                                   # wooden staves round the body
    a = 2 * math.pi * k / 12; ca, sa = math.cos(a), math.sin(a); w = .040
    V = [(ca * r - sa * u, y, sa * r + ca * u) for y in (.09, .63) for r, u in ((R - .02, -w), (R + .008, -w * .9), (R + .008, w * .9), (R - .02, w))]
    bn.append(custom('p', c, V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (4, 5, 6, 7)], WO, want=None, closed=True))
for k in range(3):
    a = 2 * math.pi * k / 3 + .5; bn.append(tube('p', c, [((R - .015) * math.cos(a), .69, (R - .015) * math.sin(a)), ((R - .015) * math.cos(a), .82, (R - .015) * math.sin(a))], .013, GO, seg=5))
bn.append(lathe('p', c, [(0, .81), (R + .02, .81), (R + .03, .825), (R, .86), (.09, .905), (.03, .915), (.03, .94), (0, .95)], (0, 0, 0), NA, seg=14, caps=False))
P['bin'] = join(bn, 'dtB_proto_bin')
P['bin_lod1'] = join([lathe('p', c, [(R - .01, 0), (R, .70)], (0, 0, 0), WO, seg=7, caps=False), lathe('p', c, [(R + .02, .70), (R + .02, .84), (0, .93)], (0, 0, 0), NA, seg=7, caps=False)], 'dtB_proto_bin_lod1')
for o in P.values(): o.hide_render = True; o.hide_set(False)
bpy.context.view_layer.update()
result = {k: {'tris': tris([o]), 'mats': len(o.data.materials), 'size': [round(d, 2) for d in o.dimensions], 'degenerate': sum(p.area < 1e-8 for p in o.data.polygons)} for k, o in P.items()}
