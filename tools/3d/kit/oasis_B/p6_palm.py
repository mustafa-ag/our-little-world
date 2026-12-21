# Oasis B, round 2: our own date palm in 4 levels, same shape in all (the shared one had flat striped fronds and a hard banded trunk).
# Trunk: overlapping leaf-boot collars, small colour steps. Crown: arched fronds of separate drooping leaflets, colour from deep
# green at the rib to yellow-green tips; normals lean outward so a frond shades as one soft shape. 8 m tall, base at 0, 0.
import os, random
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/oasis_B/lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_protos'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith('osB_proto_palm')]
PM = bpy.data.materials['dtB_palm']; vlay = next(n for n in PM.node_tree.nodes if n.type == 'VERTEX_COLOR').layer_name
def lean(y): t = y / 8; return .46 * t * t                              # same lean as the old one: the top at x .46
def build(lv):
    rn = random.Random(21); V, F, C, N = [], [], [], []
    def face(P, col, nr):
        k = len(V); V.extend(G(*p) for p in P); F.append(tuple(range(k, k + len(P)))); cs = col if isinstance(col, list) else [col] * len(P); C.extend((*q, 1) for q in cs); N.extend(G(*(n if isinstance(n, (tuple, list)) else nr)) for n in (nr if isinstance(nr, list) else [nr] * len(P)))
    seg, col_n = ((11, 17), (7, 7), (5, 1), (3, 1))[lv]
    rad = lambda y: .20 + .13 * math.exp(-y * 1.6) + .05 * max(0, (y - 7) / 1) ** 2
    for k in range(col_n):
        y0, y1 = 7.9 * k / col_n, 7.9 * (k + 1) / col_n; off = .5 * (k % 2); sh = rn.uniform(.90, 1.08)
        for s in range(seg):
            a, b_ = math.tau * (s + off) / seg, math.tau * (s + 1 + off) / seg; flare = 1.13 if lv < 2 else 1.0; t = rn.uniform(.93, 1.06) * sh
            P = [(lean(y) + rad(y) * f * math.cos(q), y, rad(y) * f * math.sin(q)) for q, y, f in ((a, y0, 1), (b_, y0, 1), (b_, y1, flare), (a, y1, flare))]; lo, hi = tuple(v * t * .80 for v in (.36, .235, .145)), tuple(v * t for v in (.43, .29, .18))
            na, nb = (math.cos(a), .1, math.sin(a)), (math.cos(b_), .1, math.sin(b_)); face(P, [lo, lo, hi, hi], [na, nb, nb, na])
            if lv < 2: m = (a + b_) / 2; face([P[3], P[2], (lean(y1) + rad(y1) * .98 * math.cos(m), y1 + .03, rad(y1) * .98 * math.sin(m))], tuple(v * .62 for v in hi), (math.cos(m) * .4, 1, math.sin(m) * .4))
    top = (lean(7.9), 7.9, 0); nf = (19, 17, 15, 9)[lv]
    if lv < 2:                                                          # heart of the crown, with two date bunches
        for s in range(6): a, b_ = math.tau * s / 6, math.tau * (s + 1) / 6; face([(top[0] + .27 * math.cos(a), 7.8, .27 * math.sin(a)), (top[0] + .27 * math.cos(b_), 7.8, .27 * math.sin(b_)), (top[0], 8.6, 0)], (.13, .22, .05), (math.cos(a), .5, math.sin(a)))
    for i in range(nf):
        tier = i / (nf - 1); az = i * 2.39996 + .3; up = math.radians(66 - 74 * tier ** .8); R_ = 3.35 + .45 * math.sin(i * 1.7) * .6 + (.25 if tier > .3 else -.35); droop = 1.05 + .55 * tier
        d = (math.cos(az), math.sin(az)); sd = (-d[1], d[0]); ns = (8, 5, 3, 1)[lv]
        def rib(t): r = R_ * t; y = r * math.sin(up) * (1 - .12 * t) - droop * t * t * 1.35; h = r * math.cos(up) ** .8 if up > 0 else r * math.cos(up); return (top[0] + d[0] * h, top[1] + .1 + y, top[2] + d[1] * h)
        def tang(t): p, q = rib(max(0, t - .02)), rib(min(1, t + .02)); l = math.dist(p, q); return tuple((q[k] - p[k]) / l for k in range(3))
        gb = (.045, .15, .028); gt = (.20, .34, .06) if tier < .75 else (.27, .30, .075); w0 = rn.uniform(.88, 1.12)
        mixc = lambda t: tuple((gb[k] + (gt[k] - gb[k]) * t) * w0 for k in range(3))
        def nrm(s, t): T = tang(t); u = Vector((-T[1] * d[0], math.hypot(T[0], T[2]), -T[1] * d[1])); v = u + Vector((sd[0] * s, 0, sd[1] * s)) * .55; v.normalize(); return tuple(v)
        if lv < 2:
            for k in range(ns):                                         # rib
                p, q = rib(k / ns), rib((k + 1) / ns); w = .045 * (1 - k / ns) + .012; face([(p[0] + sd[0] * w, p[1] + .01, p[2] + sd[1] * w), (p[0] - sd[0] * w, p[1] + .01, p[2] - sd[1] * w), (q[0] - sd[0] * w * .7, q[1] + .01, q[2] - sd[1] * w * .7), (q[0] + sd[0] * w * .7, q[1] + .01, q[2] + sd[1] * w * .7)], (.24, .27, .07), nrm(0, k / ns))
            m = (25, 9)[lv]
            for s in (-1, 1):
                for k in range(m):
                    t = .13 + .87 * (k + (.5 if s > 0 else .1)) / m; p, T = rib(t), tang(t); ln = .92 * math.sin(math.pi * min(1, .16 + t * .80)) ** .7 * rn.uniform(.92, 1.06); hw = R_ * .87 / m * (.60 if lv == 0 else .56)
                    D = (sd[0] * s * .84 + T[0] * .54, T[1] * .54 + .12, sd[1] * s * .84 + T[2] * .54); mid = tuple(p[j] + D[j] * ln * .5 for j in range(3)); tip = tuple(p[j] + D[j] * ln for j in range(3)); tip = (tip[0], tip[1] - .30 * ln, tip[2])
                    A, B_ = tuple(mid[j] - T[j] * hw for j in range(3)), tuple(mid[j] + T[j] * hw for j in range(3)); n = nrm(s, t); j_ = rn.uniform(.93, 1.07); q0, q1, q2 = (tuple(v * j_ for v in mixc(e)) for e in (.05, .30 + .25 * t, .75 + .25 * t)); face([p, A, tip, B_], [q0, q1, q2, q1], n)
        else:
            K = (4, 2)[lv - 2]; wd = lambda t: .72 * math.sin(math.pi * min(1, .16 + t * .80)) ** .7
            for s in (-1, 1):
                for k in range(K):
                    t0, t1 = k / K, (k + 1) / K; p, q = rib(t0), rib(t1); w, x = wd(t0) if k else .06, wd(t1) if k < K - 1 else .02
                    if lv == 2 and k: w *= .72                         # saw-tooth outline
                    e = lambda o, w_: (o[0] + sd[0] * s * w_, o[1] - .30 * w_, o[2] + sd[1] * s * w_); face([p, q, e(q, x), e(p, w)], [mixc(.12), mixc(.2 + .3 * t1), mixc(.45 + .4 * t1), mixc(.5)], nrm(s, (t0 + t1) / 2))
    n = 'osB_proto_palm' + ('_lod%d' % lv if lv else ''); me = bpy.data.meshes.new(n); me.from_pydata(V, [], F); me.materials.append(PM)
    a = me.color_attributes.new(vlay, 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', [x for q in C for x in q]); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); me.normals_split_custom_set([Vector(v).normalized() for v in N])
    o = bpy.data.objects.new(n, me); c.objects.link(o); o.hide_render = True; return o
T = {o.name: tris([o]) for o in [build(l) for l in range(4)]}
for o in [o for o in coll('osB_props').objects if o.name.startswith('osB_i_palm')]:
    d = zone_d(o.location.x, -o.location.y); l = sum(d >= v for v in (22, 65, 150)); o.data = bpy.data.objects['osB_proto_palm' + ('_lod%d' % l if l else '')].data
say(tris=T, height=bb(bpy.data.objects['osB_proto_palm'])); save('palm')
