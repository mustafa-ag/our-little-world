# Downtown B, part 7.1: every remaining building, by kind. One mesh per kind (chunked again at export).
import os, random
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p7_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_city'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if not o.name.startswith('dtB_address')]
SKIP = {72, 76, 77, 78, 79, 80, 81, 82}; D = {}
for i, q in enumerate(DATA['L']):
    if i in SKIP: continue
    r = clean_ring(q['r']); ds = min(segd(SP, r[j - 1], r[j]) for j in range(len(r))); R = simplify(r, .5 if ds < 320 else 1.5); D[i] = dict(r=R, raw=r, h=q['h'], ds=ds, c=centroid(R), a=abs(area(R)), y0=0.0)
for i, b_ in D.items():                                                # a tower standing on a lower, larger block starts on its roof
    for j, p in D.items():
        if i != j and p['h'] < b_['h'] and p['a'] > b_['a'] and sum(sdist(q, p['raw']) < .4 for q in b_['r']) >= .8 * len(b_['r']): b_['y0'] = max(b_['y0'], p['h'] - 1.2)
KIND = {16: 'opera', 33: 'leaf', 44: 'leaf', 6: 'glass', 18: 'glass', 70: 'stone', 2: 'bluff'}
for i in (19, 21, 23, 26, 30, 31): KIND[i] = 'stone'
for i, q in D.items():
    if i in KIND: continue
    KIND[i] = 'old' if q['c'][1] > 140 and -210 < q['c'][0] < 150 and 10 < q['h'] <= 20 and i != 1 else 'mid'
B = {k: B5() for k in ('towers', 'mid', 'old')}; cnt = {}; per = {}
def fins(b, r, y0, y1, m, w=.9, out=.45, turn=35):
    n = len(r); k = 0
    for i in range(n):
        a, p, q = r[i - 1], r[i], r[(i + 1) % n]; l0, l1 = math.dist(a, p), math.dist(p, q)
        if min(l0, l1) < 1.6: continue
        t0, t1 = ((p[0] - a[0]) / l0, (p[1] - a[1]) / l0), ((q[0] - p[0]) / l1, (q[1] - p[1]) / l1); T = math.degrees(math.atan2(t0[0] * t1[1] - t0[1] * t1[0], t0[0] * t1[0] + t0[1] * t1[1]))
        if T < turn: continue
        O = [(p[0] - t0[0] * w, p[1] - t0[1] * w), p, (p[0] + t1[0] * w, p[1] + t1[1] * w)]; N0, N1 = (t0[1], -t0[0]), (t1[1], -t1[0]); e = 1 / max(.5, math.cos(math.radians(T / 2))); mx, mz = N0[0] + N1[0], N0[1] + N1[1]; l = math.hypot(mx, mz)
        A, M, C = (O[0][0] + N0[0] * out, O[0][1] + N0[1] * out), (p[0] + mx / l * out * e, p[1] + mz / l * out * e), (O[2][0] + N1[0] * out, O[2][1] + N1[1] * out)
        for u, v, nn in ((O[0], A, (-t0[0], -t0[1], 0)), (A, M, (*N0, 0)), (M, C, (*N1, 0)), (C, O[2], (*t1, 0))): b.face(W0, [(*u, y0), (*v, y0), (*v, y1), (*u, y1)], m, nn)
        k += 1
    return k
def tower(b, q, i, m, trim, crown):
    r, h, y = q['r'], q['h'], q['y0']; Hs = [(1.0, y, y + (h - y) * .58), (.90, y + (h - y) * .58, y + (h - y) * .84), (.76, y + (h - y) * .84, h)]; c_ = q['c']
    if y == 0: strip(b, r, 0, r, 5.6, GW, (0, .93), i); ledge(b, r, 5.6, .7, 1.2, trim); y = 6.8; Hs[0] = (1.0, 6.8, Hs[0][2])
    for k, (s, a0, a1) in enumerate(Hs):
        R = scale(r, s, c_) if s < 1 else r; n = max(1, round((a1 - a0) / 28.8)); st = (a1 - a0) / n
        for j in range(n):
            wall(b, R, a0 + j * st, a0 + (j + 1) * st, m, i, yb=a0 + j * st)
            if j < n - 1: O = grow(R, .5); strip(b, R, a0 + (j + 1) * st - .5, O, a0 + (j + 1) * st - .3, trim); strip(b, O, a0 + (j + 1) * st - .3, R, a0 + (j + 1) * st + .3, trim)
        fins(b, R, a0, a1, trim); ledge(b, R, a1 - .2, .8, 1.3, trim); flat(b, R, a1 + 1.09, RF)
    R = scale(r, .76, c_)
    if crown == 'mast':
        S1, S2 = scale(r, .56, c_), scale(r, .34, c_); wall(b, S1, h + 1, h + 9, m, i); ledge(b, S1, h + 8.6, .5, .9, trim); flat(b, S1, h + 9.5, RF); wall(b, S2, h + 9, h + 16, m, i); ledge(b, S2, h + 15.6, .5, .9, trim); flat(b, S2, h + 16.5, RF)
        b.lathe(W0, *c_, [(1.1, h + 16), (.8, h + 26), (.95, h + 26.4), (.5, h + 27), (.35, h + 38), (0, h + 41)], SV, seg=6)
    else:                                                             # open post crown carrying a ring
        P = [p for p in R]; S = scale(r, .52, c_); wall(b, S, h + 1, h + 6.5, m, i); flat(b, S, h + 6.5, RF); I = grow(R, -1.2); O = grow(R, .3)
        for j in range(len(P)):
            p, o = P[j], P[j - 1]; l = math.dist(p, o)
            if l < 3: continue
            t = ((p[0] - o[0]) / l, (p[1] - o[1]) / l); fr = (o, t, (-t[1], t[0])); k = max(1, round(l / 5))
            for e in range(k): b.box(fr, e * l / k, e * l / k + .7, 0, .7, h + 1, h + 8, trim, skip='tb')
        strip(b, O, h + 8, O, h + 9.2, trim); strip(b, O, h + 9.2, I, h + 9.2, trim)
        rv = I[::-1]; strip(b, rv, h + 8, rv, h + 9.2, trim); 
        n = len(O)
        for j in range(n): b.face(W0, [(*O[j], h + 8), (*O[(j + 1) % n], h + 8), (*I[(j + 1) % n], h + 8), (*I[j], h + 8)], trim, (0, 0, -1))
def leaf(b, q, i):
    """Boulevard Plaza: a pointed leaf; the plan narrows along its short axis towards the top."""
    r, h, c_ = q['r'], q['h'], q['c']; t = mainaxis(r); n_ = (-t[1], t[0]); strip(b, r, 0, r, 5.6, GW, (0, .93), i); ledge(b, r, 5.6, .7, 1.2, SV)
    def sq(f, g): return [(c_[0] + t[0] * u * f + n_[0] * w * g, c_[1] + t[1] * u * f + n_[1] * w * g) for p in r for u, w in [((p[0] - c_[0]) * t[0] + (p[1] - c_[1]) * t[1], (p[0] - c_[0]) * n_[0] + (p[1] - c_[1]) * n_[1])]]
    lv = [(6.8 / h, 1, 1), (.40, 1, 1), (.62, .99, .94), (.78, .96, .80), (.90, .90, .58), (1.0, .80, .26), (1.08, .62, .04)]; yb = 6.8
    for (a, f0, g0), (e, f1, g1) in zip(lv, lv[1:]): wall(b, sq(f0, g0), a * h, e * h, 'dtB_burjglass', i, r1=sq(f1, g1), yb=yb, smooth=False)
    for e, f, g in lv[1:5]: ledge(b, sq(f, g), e * h - .5, .55, 1.0, SV)
    top = sq(.62, .04); flat(b, top, 1.08 * h, SV); ps = [((p[0] - c_[0]) * t[0] + (p[1] - c_[1]) * t[1]) for p in top]
    b.lathe(W0, *c_, [(.7, 1.08 * h - 2), (.5, 1.08 * h + 8), (0, 1.08 * h + 16)], SV, seg=6)
def roofrooms(b, r, y, i, k):
    rn = random.Random(i); t = mainaxis(r)
    for d, x, z in spot(r, k, 14):
        if d < 4: continue
        w, e = min(9, d * 1.0) * rn.uniform(.7, 1), min(6, d * .9) * rn.uniform(.6, 1); R = block(x, z, t, w, e); y2 = y + rn.choice((2.6, 3.2)); strip(b, R, y, R, y2, WT); O = grow(R, .3); strip(b, O, y2, O, y2 + .35, RF); flat(b, O, y2 + .35, RF)
def mid(b, q, i):
    r, h, y = q['r'], q['h'], q['y0']; near = q['ds'] < 480; big = q['a'] > 9000
    if y == 0 and h > 8: strip(b, r, 0, r, 5.0, GW, (0, .83), i); O = grow(r, .35); strip(b, r, 4.9, O, 5.05, WT); strip(b, O, 5.05, O, 5.45, WT); strip(b, O, 5.45, r, 5.6, WT); y = 5.6
    elif h <= 8: strip(b, r, 0, r, h - .6, GW, (0, .83), i); ledge(b, r, h - .6, .6, .9, WT); flat(b, r, h + .1, RF); return
    wall(b, r, y, h - 1.2, 'dtB_towerstone' if i % 3 == 0 else 'dtB_midwall', i)
    if near and not big:
        I = grow(r, -.4); ledge(b, r, h - 1.3, .45, 1.3, WT, inner=r); strip(b, r, h, I, h, WT); strip(b, I[::-1], h - .9, I[::-1], h, WT); flat(b, I, h - .9, RF); yr = h - .9
    else: O = grow(r, .4); strip(b, r, h - 1.3, O, h - .9, WT); strip(b, O, h - .9, O, h, WT); flat(b, O, h, RF); yr = h
    roofrooms(b, r, yr, i, 3 if q['a'] > 2500 else 1)
def merlons(b, r, y, lim=270):
    k = 0
    for j in range(len(r)):
        o, p = r[j - 1], r[j]; l = math.dist(o, p); m = ((o[0] + p[0]) / 2, (o[1] + p[1]) / 2)
        if l < 2.4: continue
        t = ((p[0] - o[0]) / l, (p[1] - o[1]) / l); n_ = (-t[1], t[0])
        if math.dist(m, FC) > lim or (FC[0] - m[0]) * -n_[0] + (FC[1] - m[1]) * -n_[1] < 0: continue
        e = max(1, round(l / 2.7)); fr = (o, t, n_)
        for s in range(e): x = (s + .5) * l / e; b.box(fr, x - .62, x + .62, 0, .35, y, y + .55, RD, skip='b'); b.box(fr, x - .28, x + .28, 0, .35, y + .55, y + 1.0, RD, skip='b'); k += 1
    return k
def dome(b, x, z, y, r):
    b.lathe(W0, x, z, [(r * 1.08, y), (r * 1.08, y + .3), (r, y + .35), (r, y + 1.3), (r * 1.08, y + 1.5)], TR, seg=12, smooth=False)
    pr = [(r * math.cos(u) ** .9 if u < 1.5 else 0, y + 1.5 + r * 1.12 * math.sin(u)) for u in [math.pi / 2 * k / 5 for k in range(6)]]; b.lathe(W0, x, z, pr, GZ, seg=12); yt = pr[-1][1]
    b.lathe(W0, x, z, [(.25, yt - .1), (.1, yt + .2), (.24, yt + .5), (0, yt + 1.8)], GO_, seg=5)
def windtower(b, x, z, t, y, w=1.4, h=6.0):
    R = block(x, z, t, 2 * w, 2 * w); strip(b, R, y, R, y + h, RD); ledge(b, R, y + h * .40, .12, .3, TR); ledge(b, R, y + h - .5, .22, .5, TR); flat(b, R, y + h - .02, RD)
    for j in range(4):
        o, p = R[j - 1], R[j]; l = math.dist(o, p); tt = ((p[0] - o[0]) / l, (p[1] - o[1]) / l); fr = (o, tt, (-tt[1], tt[0]))
        for u in (-.82, 0, .82): b.sheet(fr, [(q[0] + l / 2 + u, q[1]) for q in arch_pts(.27, y + h * .46, y + h * .78, y + h * .86, 2)], -.02, WA)
def old(b, q, i):
    r, h = q['r'], q['h']; hw = h - .1; strip(b, r, 0, r, hw, 'dtB_oldtown', (0, 1), i); near = q['ds'] < 330
    I = grow(r, -.4); strip(b, r, hw, I, hw, RD); strip(b, I[::-1], h - 1.0, I[::-1], hw, RD); flat(b, I, h - 1.0, RD); k = merlons(b, r, hw); t = mainaxis(r); rn = random.Random(i)
    S = spot(r, {7: 9, 73: 10}.get(i, 2 if q['a'] > 700 else 1), 17)
    for j, (d, x, z) in enumerate(S):
        if i == 7 and j < 3: dome(b, x, z, h - 1.0, min(d - .6, (5.5, 4.2, 4.2)[j]))
        elif i == 73 and j in (0, 3): dome(b, x, z, h - 1.0, min(d - .5, 3.6))
        elif d > 2.6 and (j % 3 != 2 or i not in (7, 73)): windtower(b, x, z, t, h - 1.0, w=1.3 if d < 5 else 1.5)
        elif d > 3.2: roofrooms(b, block(x, z, t, 2 * d, 2 * d), h - 1.0, i + j, 1)
    return k
def opera(b, q, i):
    """Dubai Opera: a dhow. Glass walls that lean out, dark ribs, a thick white oversailing roof with a raised prow."""
    r, h, c_ = q['r'], q['h'], q['c']; t = mainaxis(r); R1 = scale(r, 1.07, c_); strip(b, r, 0, r, 5.6, GW, (0, .93), i); ledge(b, r, 5.6, .5, 1.0, WT); wall(b, r, 6.6, h - 6, 'dtB_towerglass', i, r1=R1)
    ext = max((p[0] - c_[0]) * t[0] + (p[1] - c_[1]) * t[1] for p in r); lift = lambda p: 5.0 * max(0, ((p[0] - c_[0]) * t[0] + (p[1] - c_[1]) * t[1]) / ext) ** 2
    O, I = scale(r, 1.13, c_), scale(r, 1.10, c_); n = len(r)
    for j in range(n):
        k = (j + 1) % n; P = [(R1, h - 6, 0), (O, h - 4.4, 1), (O, h - 3.0, 1), (I, h - 2.4, 1)]
        dx, dz = r[k][0] - r[j][0], r[k][1] - r[j][1]
        for (A, ya, la), (C, yc, lc), w in zip(P, P[1:], ((dz * .3, -dx * .3, -math.hypot(dx, dz)), (dz, -dx, 0), (dz * .3, -dx * .3, math.hypot(dx, dz)))):
            b.face(W0, [(*A[j], ya + la * lift(A[j])), (*A[k], ya + la * lift(A[k])), (*C[k], yc + lc * lift(C[k])), (*C[j], yc + lc * lift(C[j]))], WT, w)
        b.face(W0, [(*I[j], h - 2.4 + lift(I[j])), (*I[k], h - 2.4 + lift(I[k])), (*c_, h)], WT, (0, 0, 1))
    strip(b, R1, h - 6.02, R1, h - 6, WT)
def bluff(b, q, i):
    """The 50 m block west of the mall: stone-framed, two setbacks, corner fins."""
    r, h, c_ = q['r'], q['h'], q['c']; strip(b, r, 0, r, 5.6, GW, (0, .93), i); ledge(b, r, 5.6, .7, 1.2, WT); R = r
    for s, y0, y1 in ((1, 6.8, 35.6), (.88, 35.6, h)):
        R = scale(r, s, c_) if s < 1 else r; wall(b, R, y0, y1, 'dtB_towerstone', i); fins(b, R, y0, y1, WT, w=1.2, out=.4); ledge(b, R, y1 - 1.0, .7, 1.4, WT); flat(b, R, y1 + .39, RF)
    roofrooms(b, R, h + .39, i, 3)
for i, q in D.items():
    k = KIND[i]; g_ = 'old' if k == 'old' else 'mid' if k == 'mid' else 'towers'; b = B[g_]; f0 = sum(len(f.verts) - 2 for f in b.bm.faces)
    if k == 'glass': tower(b, q, i, 'dtB_towerglass', WT, 'mast')
    elif k == 'stone': tower(b, q, i, 'dtB_towerstone', WT, 'posts')
    else: {'leaf': leaf, 'mid': mid, 'old': old, 'opera': opera, 'bluff': bluff}[k](b, q, i)
    per[i] = (k, sum(len(f.verts) - 2 for f in b.bm.faces) - f0); cnt[k] = cnt.get(k, 0) + 1
objs = {k: b.done('dtB_city_' + k, c, dist=.002) for k, b in B.items()}; bpy.context.view_layer.update()
json.dump({str(i): {'r': q['r'], 'h': q['h'], 'y0': q['y0'], 'kind': KIND[i]} for i, q in D.items()}, open(KIT + 'downtown_B/cache/city.json', 'w'))
result = {'kinds': cnt, 'tris': {k: tris([o]) for k, o in objs.items()}, 'heaviest': sorted(((v[1], i, v[0]) for i, v in per.items()), reverse=True)[:14], 'on_podium': [i for i, q in D.items() if q['y0'] > 0]}
