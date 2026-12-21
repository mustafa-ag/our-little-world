# Downtown B, part 5.2: the souk's corner towers, gates, cornice and crenellations, roof, domes and wind towers.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p5_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_souk'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if not o.name.startswith('dtB_souk_wall')]
W, DECK, PAR = WALL, 13.0, 14.2; T = {}; N = len(SR)
def keep(b, name): o = b.done(name, c); T[name] = tris([o]); return o
def merlon(b, fr, x, y, b0, b1, s=1.0):
    P = [(x + u * s, y + v * s) for u, v in ((-.58, 0), (.58, 0), (.58, .42), (.27, .42), (.27, .82), (-.27, .82), (-.27, .42), (-.58, .42))]
    for bb_, w in ((b0, -1), (b1, 1)):
        for q in ((0, 1, 2, 7), (3, 4, 5, 6)): b.face(fr, [(P[i][0], bb_, P[i][1]) for i in q], SA, (0, w, 0))
    for i, w in ((1, (1, 0, 0)), (2, (0, 0, 1)), (3, (1, 0, 0)), (4, (0, 0, 1)), (5, (-1, 0, 0)), (6, (0, 0, 1)), (7, (-1, 0, 0))):
        p, q = P[i], P[(i + 1) % 8]; b.face(fr, [(p[0], b0, p[1]), (q[0], b0, q[1]), (q[0], b1, q[1]), (p[0], b1, p[1])], SA, w)
def merlons(b, fr, a0, a1, y, b0, b1, pitch, s=1.0):
    n = max(1, round((a1 - a0) / pitch))
    for k in range(n): merlon(b, fr, a0 + (k + .5) * (a1 - a0) / n, y, b0, b1, s)
def corn(y, out, b0): return [(b0, y), (b0 - out * .35, y + .12), (b0 - out * .45, y + .28), (b0 - out, y + .46), (b0 - out, y + .62), (b0 - out + .08, y + .70), (b0, y + .70)]

# ---- cornice, parapet, merlons, between the towers and gates
for e in range(N):
    fr, l = edge_frame(e); lake = e in (0, 8); b = B5()
    t0 = TOWER_W if e in TOWERS else mitre(e, W); t1 = l - (TOWER_W if (e + 1) % N in TOWERS else mitre((e + 1) % N, W)); sp = [(t0, t1)]
    if e in GATES: sp = [(t0, GATES[e] - GATE_W / 2), (GATES[e] + GATE_W / 2, t1)]
    for a0, a1 in sp:
        b.moulding(fr, a0, a1, corn(12.6, .45, W), TR, ends=False)
        if e in (0, 1, 7, 8):
            n = round((a1 - a0) / 1.5)
            for k in range(n): x = a0 + (k + .5) * (a1 - a0) / n; b.box(fr, x - .13, x + .13, .12, W, 12.22, 12.66, TR, skip='kt')
        b.sheet(fr, [(a0, 13.3), (a1, 13.3), (a1, PAR), (a0, PAR)], W, SA)
        b.face(fr, [(a0, W, PAR), (a1, W, PAR), (a1, W + .4, PAR), (a0, W + .4, PAR)], SA, (0, 0, 1)); b.face(fr, [(a0, W + .4, DECK), (a1, W + .4, DECK), (a1, W + .4, PAR), (a0, W + .4, PAR)], SA, (0, 1, 0))
        merlons(b, fr, a0, a1, PAR, W, W + .4, 2.15 if lake else 2.6 if e in (1, 2, 7) else 3.6)
    keep(b, 'dtB_souk_cornice_%d' % e)

# ---- corner towers (front faces .10 behind the line, plinth .02 behind it)
HT = 16.4
for i in TOWERS:
    b = B5(); d = .10; (fr1, l1), (fr0, l0) = edge_frame(i), edge_frame(i - 1); m = mitre(i, d); TW = TOWER_W
    for fr, a0, a1 in ((fr1, m, TW), (fr0, l0 - TW, l0 - m)):
        x = (a0 + a1) / 2; H = []
        A = [(p[0] + x, p[1]) for p in arch_pts(.95, 5.9, 9.6, 11.4, 5)]; b.reveal(fr, A, d, d + .35, SA)        # tall lattice window
        b.sheet(fr, A, d + .35, LA); I, O = arch_pts(.95, 5.9, 9.6, 11.4, 5), arch_pts(1.2, 5.9, 9.6, 11.68, 5)
        f = lambda P: [(p[0] + x, p[1]) for p in P[1:] + [P[0]]]; b.band(fr, f(I), f(O), d - .08, d, TR); b.box(fr, x - 1.3, x + 1.3, d - .2, d, 5.72, 5.9, TR, skip='k')
        B_ = [(p[0] + x, p[1]) for p in arch_pts(.75, .9, 2.6, 3.8, 4)]; b.reveal(fr, B_, d, d + .25, SA); b.sheet(fr, B_, d + .25, SA)   # blind niche
        b.panel(fr, a0, a1, 0, HT, d, [A, B_], SA)
        e0, e1 = (a0 - .08, a1) if fr is fr1 else (a0, a1 + .08)
        b.box(fr, a0, a1, .02, d, 0, .6, TR, skip='kb'); b.moulding(fr, a0, a1, [(d, 4.98), (.02, 5.06), (.02, 5.30), (d, 5.42)], TR)
        b.sheet(fr, [(a0 + .25, 12.5), (a1 - .25, 12.5), (a1 - .25, 13.3), (a0 + .25, 13.3)], d - .03, GZ)                                # glazed frieze
        b.box(fr, a0 + .2, a1 - .2, d - .06, d, 12.4, 12.5, TR, skip='k'); b.box(fr, a0 + .2, a1 - .2, d - .06, d, 13.3, 13.4, TR, skip='k')
        b.moulding(fr, e0 - (.3 if fr is fr1 else 0), e1 + (.3 if fr is fr0 else 0), corn(15.0, .4, d), TR)
        merlons(b, fr, a0, a1, HT, d, d + .4, 1.5, .95)
    # back sides and roof of the tower
    P = lambda fr, a, bb_: (fr[0][0] + fr[1][0] * a + fr[2][0] * bb_, fr[0][1] + fr[1][1] * a + fr[2][1] * bb_)
    q1, q0, v = P(fr1, TW, d), P(fr0, l0 - TW, d), P(fr1, m, d); inn = (q1[0] + q0[0] - v[0], q1[1] + q0[1] - v[1]); cen = ((v[0] + inn[0]) / 2, (v[1] + inn[1]) / 2)
    for A, B_ in ((q1, inn), (inn, q0)):
        ll = math.dist(A, B_); t = ((B_[0] - A[0]) / ll, (B_[1] - A[1]) / ll); fr = (A, t, (-t[1], t[0]))
        b.sheet(fr, [(0, 0), (ll, 0), (ll, HT), (0, HT)], 0, SA); b.moulding(fr, 0, ll, corn(15.0, .4, 0), TR); merlons(b, fr, 0, ll, HT, 0, .4, 1.5, .95)
    W0 = ((0, 0), (1, 0), (0, 1)); b.face(W0, [(p[0], p[1], HT - .02) for p in (v, q1, inn, q0)], SA, (0, 0, 1)); keep(b, 'dtB_souk_tower_%d' % i)

# ---- gates on the two lake faces
HG = 15.6
for e, g0 in GATES.items():
    fr, l = edge_frame(e); b = B5(); d = .10; a0, a1 = g0 - GATE_W / 2, g0 + GATE_W / 2; X = lambda P: [(p[0] + g0, p[1]) for p in P]
    A = arch_pts(2.7, 0, 5.4, 9.3, 8); b.panel(fr, a0, a1, 0, HG, d, [X(A)], SA); D = d + 1.5
    b.reveal(fr, X(A), d, D, SA, sill=False); b.face(fr, [(g0 - 2.7, 0, 0), (g0 + 2.7, 0, 0), (g0 + 2.7, D, 0), (g0 - 2.7, D, 0)], SA, (0, 0, 1))
    In = arch_pts(1.5, 0, 2.9, 4.5, 6); b.panel(fr, g0 - 2.7, g0 + 2.7, 0, 5.2, D, [X(In)], SA); b.reveal(fr, X(In), D, D + .4, TR, sill=False)
    b.face(fr, [(g0 - 1.5, D, 0), (g0 + 1.5, D, 0), (g0 + 1.5, D + .4, 0), (g0 - 1.5, D + .4, 0)], SA, (0, 0, 1))
    b.sheet(fr, X(In), D + .4, LA); b.box(fr, g0 - 1.5, g0 + 1.5, D + .28, D + .4, 2.75, 2.95, WA); b.box(fr, g0 - .06, g0 + .06, D + .26, D + .4, 0, 2.75, WA)   # double door
    for s in (-1, 1):
        x0, x1 = sorted((g0 + s * .10, g0 + s * 1.46))
        for p0, p1, y0, y1 in ((x0, x0 + .16, 0, 2.75), (x1 - .16, x1, 0, 2.75), (x0, x1, 0, .9), (x0, x1, 2.55, 2.75)): b.box(fr, p0, p1, D + .30, D + .4, y0, y1, WA)
        b.lathe(fr, g0 + s * .22, D + .27, [(0, 1.30), (.05, 1.35), (.05, 1.42), (0, 1.47)], GO_, seg=6)
    I, O = arch_pts(1.5, 0, 2.9, 4.5, 6), arch_pts(1.75, 0, 2.9, 4.78, 6); b.band(fr, X(I[1:] + [I[0]]), X(O[1:] + [O[0]]), D - .08, D, TR)
    up = [p for p in X(arch_pts(2.7, 0, 5.4, 9.3, 8)) if p[1] >= 5.39]; b.sheet(fr, [(g0 - 2.7, 5.2), (g0 + 2.7, 5.2)] + up, D, LA); b.box(fr, g0 - 2.7, g0 + 2.7, D - .12, D, 5.1, 5.3, TR, skip='k')
    I, O = arch_pts(2.7, 0, 5.4, 9.3, 8), arch_pts(2.98, 0, 5.4, 9.62, 8); b.band(fr, X(I[1:] + [I[0]]), X(O[1:] + [O[0]]), .02, d, TR)
    R_ = [p for p in O[2:] if p[0] >= -1e-6]                                                                          # glazed spandrels, framed
    for s in (-1, 1):
        lp = [(g0 + s * p[0], p[1]) for p in R_] + [(g0, 10.1), (g0 + s * 3.6, 10.1), (g0 + s * 3.6, 5.4)]
        for tri in geometry.tessellate_polygon([[Vector((x, y, 0)) for x, y in lp]]): b.sheet(fr, [lp[i] for i in tri], d - .04, GZ)
        b.box(fr, *sorted((g0 + s * 3.6, g0 + s * 3.85)), .01, d, 0, 10.35, TR, skip='kb')
        x = g0 + s * 4.35; Nn = [(p[0] + x, p[1]) for p in arch_pts(.28, 5.6, 8.4, 9.0, 3)]; b.sheet(fr, Nn, d - .03, LA)
    b.box(fr, g0 - 3.6, g0 + 3.6, .01, d, 10.1, 10.35, TR, skip='k')
    b.sheet(fr, [(a0 + .5, 10.9), (a1 - .5, 10.9), (a1 - .5, 12.7), (a0 + .5, 12.7)], d - .03, GZ)
    for y in (10.75, 12.7): b.box(fr, a0 + .4, a1 - .4, d - .08, d, y, y + .15, TR, skip='k')
    b.moulding(fr, a0 - .25, a1 + .25, corn(14.0, .5, d), TR); merlons(b, fr, a0, a1, HG, d, d + .4, 1.6, 1.1)
    for a, w in ((a0, -1), (a1, 1)): b.face(fr, [(a, d, 0), (a, 4.5, 0), (a, 4.5, HG), (a, d, HG)], SA, (w, 0, 0))
    b.face(fr, [(a0, 4.5, DECK), (a1, 4.5, DECK), (a1, 4.5, HG), (a0, 4.5, HG)], SA, (0, 1, 0)); b.face(fr, [(a0, d, HG - .02), (a1, d, HG - .02), (a1, 4.5, HG - .02), (a0, 4.5, HG - .02)], SA, (0, 0, 1))
    b.lathe(fr, g0, d + .75, [(0, 5.75), (.22, 5.9), (.34, 6.5), (.20, 6.85)], LG, seg=6, smooth=False); b.lathe(fr, g0, d + .75, [(.38, 6.82), (.12, 7.15), (.03, 7.3), (.03, 9.2)], BR, seg=6, smooth=False)
    keep(b, 'dtB_souk_gate_%d' % e)
    t = fr[1]; o = text('dtB_souk_sign_%d' % e, c, 'SOUK AL BAHAR', .95, (0, 11.8, 0), GO_, depth=.08, width=7.6, res=3)
    place(o, {'x': fr[0][0] + t[0] * g0 + fr[2][0] * (d - .03), 'z': fr[0][1] + t[1] * g0 + fr[2][1] * (d - .03), 'rot': math.atan2(t[1], -t[0])}); T[o.name] = tris([o])

# ---- roof: deck, two upper rooms with domes, a third dome, four wind towers
b = B5(); W0 = ((0, 0), (1, 0), (0, 1)); ring = inset_ring(W + .2)
for tri in geometry.tessellate_polygon([[Vector((x, z, 0)) for x, z in ring]]): b.face(W0, [(ring[i][0], ring[i][1], DECK) for i in tri], SA, (0, 0, 1))
def room(fr, a0, a1, b0, b1, y1):
    C_ = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; o, t, n = fr; w = lambda p: (o[0] + t[0] * p[0] + n[0] * p[1], o[1] + t[1] * p[0] + n[1] * p[1])
    for i in range(4):
        A, B_ = w(C_[i]), w(C_[(i + 1) % 4]); ll = math.dist(A, B_); tt = ((B_[0] - A[0]) / ll, (B_[1] - A[1]) / ll); f = (A, tt, (-tt[1], tt[0])); k = max(1, round(ll / 2.6))
        H = [[(p[0] + (j + .5) * ll / k, p[1]) for p in arch_pts(.5, DECK + .7, DECK + 1.6, DECK + 2.3, 3)] for j in range(k)]
        b.panel(f, 0, ll, DECK, y1, 0, H, SA)
        for h in H: b.reveal(f, h, 0, .25, SA); b.sheet(f, h, .25, LA)
        b.moulding(f, -.2, ll + .2, [(0, y1 - .35), (-.22, y1 - .1), (-.22, y1), (0, y1 + .06)], TR)
    b.face(fr, [(a0, b0, y1), (a1, b0, y1), (a1, b1, y1), (a0, b1, y1)], SA, (0, 0, 1))
def dome(fr, a, bb_, y, r):
    b.lathe(fr, a, bb_, [(r * 1.06, y), (r * 1.06, y + .25), (r, y + .3), (r, y + 1.1), (r * 1.08, y + 1.2), (r * 1.08, y + 1.4)], TR, seg=14, smooth=False)
    pr = [(r * math.cos(u) ** .9 if u < 1.5 else 0, y + 1.4 + r * 1.12 * math.sin(u)) for u in [math.pi / 2 * k / 7 for k in range(8)]]
    b.lathe(fr, a, bb_, pr, GZ, seg=14); yt = pr[-1][1]
    b.lathe(fr, a, bb_, [(.28, yt - .12), (.10, yt + .15), (.26, yt + .45), (.08, yt + .7), (.16, yt + .9), (.03, yt + 1.1), (0, yt + 1.8)], GO_, seg=8)
def windtower(fr, a, bb_, w=1.5, h=6.5):
    o, t, n = fr; cen = (o[0] + t[0] * a + n[0] * bb_, o[1] + t[1] * a + n[1] * bb_); y0, y1 = DECK, DECK + h
    for s in range(4):
        tt = (t, n, (-t[0], -t[1]), (-n[0], -n[1]))[s]; nn = (-tt[1], tt[0]); f = ((cen[0] - tt[0] * w - nn[0] * w, cen[1] - tt[1] * w - nn[1] * w), tt, nn); x = [w + u * .88 for u in (-1, 0, 1)]
        H = [[(p[0] + q, p[1]) for p in arch_pts(.30, y0 + 2.9, y0 + 4.8, y0 + 5.3, 3)] for q in x]; b.panel(f, 0, 2 * w, y0, y1, 0, H, SA)
        for p in H: b.reveal(f, p, 0, .35, SA); b.sheet(f, p, .35, WA)
        b.moulding(f, -.12, 2 * w + .12, [(0, y0 + 2.45), (-.12, y0 + 2.55), (-.12, y0 + 2.7), (0, y0 + 2.78)], TR); b.moulding(f, -.22, 2 * w + .22, [(0, y1 - .75), (-.22, y1 - .5), (-.22, y1 - .35), (0, y1 - .28)], TR)
        for q in (.55, 2 * w - .55): b.box(f, q - .07, q + .07, -.75, .1, y0 + 1.75, y0 + 1.89, WA, skip='k')               # beam ends
        for q in (.4, w, 2 * w - .4)[::2]: merlon(b, f, q, y1, 0, .3, .55)
    b.face(fr, [(a + u * w, bb_ + v * w, y1 - .01) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], SA, (0, 0, 1))
f8, l8 = edge_frame(8); f0, l0 = edge_frame(0)
for fr, g0 in ((f8, GATES[8]), (f0, GATES[0])): room(fr, g0 - 6, g0 + 6, 9, 19, DECK + 3.0); dome(fr, g0, 14, DECK + 3.0, 3.6)
dome(f8, l8 - 7.6, 17.5, DECK, 4.0)
for fr, a in ((f8, 13.0), (f8, 37.0), (f0, 14.5), (f0, l0 - 13.5)): windtower(fr, a, 8.0)
keep(b, 'dtB_souk_roof'); bpy.context.view_layer.update()
result = {'tris': {k: v for k, v in T.items()}, 'total': sum(T.values()), 'souk_total': tris([o for o in c.objects if o.type == 'MESH'])}
