# Oasis B, parts 4-5: every other building on its collision footprint (150): family villas, mid-rise homes with stacked balconies
# over shops, the two Binghatti blocks (zigzag balconies that lock into diamonds: our design for the names), the supermarket,
# the towers. One mesh per kind; the export cuts them into map squares.
import os, random
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/oasis_B/lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
src = open(KIT + 'downtown_B/p7_blocks.py').read(); cut = lambda a, e: src[src.index(a):src.index(e)]
_t = src.replace("strip(b, r, 0, r, 5.6, GW, (0, .93), i)", "shops(b, r, 5.6, i)").replace("strip(b, r, 0, r, 5.0, GW, (0, .83), i)", "shops(b, r, 5.0, i)"); src = _t   # GW_T: towers get the single shops as well
exec(cut('def fins', 'def leaf') + cut('def roofrooms', 'def mid('), globals())
c = coll('osB_town'); clear(c); CRM, TE, BRS, RG, WIN = 'osB_cream', 'osB_teal', 'osB_brass', 'osB_railglass', 'osB_window'
D = {}
for i, q in enumerate(OS['L']):
    r = clean_ring(q['r']); ds = min(segd(SP, r[j - 1], r[j]) for j in range(len(r))); R = simplify(r, .3 if ds < 160 else .6 if ds < 320 else 1.5); D[i] = dict(r=R, h=q['h'], ds=ds, c=centroid(R), a=abs(area(R)), y0=0.0, n=q['n'])
def kind(i, q):
    if i in (25, 28): return 'bing'
    if i in (148, 149): return 'mart'
    if q['h'] < 11: return 'villa' if q['a'] < 450 else 'mid'
    return 'tower' if q['h'] > 50 else 'mid'
B = {k: B5() for k in ('villa', 'mid', 'bing', 'tower', 'mart')}
def shops(b, r, y1, i):
    """Ground floor as single shops of about 4.5 m: 16 designs, walked in a step that changes per building."""
    k = i * 5
    for a, e in edges(r):
        fr, l = fr_of(a, e)
        if l < 2.6: b.face(fr, [(0, 0, 0), (l, 0, 0), (l, 0, y1), (0, 0, y1)], 'osB_wall', (0, -1, 0)); continue
        n = max(1, round(l / 4.5)); w = l / n
        for s in range(n):
            c_ = (k * (3, 7, 5, 11, 13, 9)[i % 6] + i * 3) % 16; k += 1; u, v = (c_ % 4) / 4, (c_ // 4) / 4; g = .0012; b.face(fr, [(s * w, 0, 0), ((s + 1) * w, 0, 0), ((s + 1) * w, 0, y1), (s * w, 0, y1)], 'osB_shops', (0, -1, 0), uv=[(u + .25 - g, v), (u + g, v), (u + g, v + y1 / 24), (u + .25 - g, v + y1 / 24)])
def edges(r): return [(r[j], r[(j + 1) % len(r)]) for j in range(len(r))]
def fr_of(a, e): l = math.dist(a, e); t = ((e[0] - a[0]) / l, (e[1] - a[1]) / l); return (a, t, (-t[1], t[0])), l
def road_d(p): return min(segd(p, rl['p'][j - 1], rl['p'][j]) for rl in OS['roadLines'] for j in range(1, len(rl['p'])))
VCOL = [('osB_villa0', CRM), ('osB_villa1', CRM), ('osB_villa2', CRM)]
def villa(b, q, i):
    r, h = q['r'], q['h']; m, tr = VCOL[(i * 7 + i // 5) % 3]; rn = random.Random(i); near = q['ds'] < 190
    fe = min(range(len(r)), key=lambda j: road_d(((r[j][0] + r[(j + 1) % len(r)][0]) / 2, (r[j][1] + r[(j + 1) % len(r)][1]) / 2)))       # street front
    for j, (a, e) in enumerate(edges(r)):                             # bay 0 of the tile has the door: only the street front starts there
        fr, l = fr_of(a, e); n_ = max(2, round(l / 3.0)); o = 0 if j == fe else 1
        for f in range(3):
            y0, y1 = f * h / 3, (f + 1) * h / 3; cells = [(o + k) % 4 if f else ((o + k) % 4 if j == fe else 1 + k % 3) for k in range(n_)]; k = 0
            while k < n_:                                             # merge runs of neighbouring tile cells
                k1 = k
                while k1 + 1 < n_ and cells[k1 + 1] == cells[k1] + 1: k1 += 1
                b.face(fr, [(k * l / n_, 0, y0), ((k1 + 1) * l / n_, 0, y0), ((k1 + 1) * l / n_, 0, y1), (k * l / n_, 0, y1)], m, (0, -1, 0), uv=[(cells[k] / 4, f / 3), ((cells[k1] + 1) / 4, f / 3), ((cells[k1] + 1) / 4, (f + 1) / 3), (cells[k] / 4, (f + 1) / 3)]); k = k1 + 1
    fins(b, r, 0, h - .6, tr, w=.55, out=.10); O = grow(r, .24)
    if near: strip(b, r, 3.52, O, 3.6, tr); strip(b, O, 3.6, O, 3.78, tr); strip(b, O, 3.78, r, 3.84, tr)
    fr, l = fr_of(*edges(r)[fe]); n_ = max(2, round(l / 3.0)); xd = 1.5 * l / 3.0 / n_ * 1.0 if 0 else l / n_ / 2     # door canopy
    b.box(fr, xd - 1.15, xd + 1.15, -.62, 0, 2.86, 3.06, tr, skip='k'); b.box(fr, xd - 1.0, xd + 1.0, -.30, 0, 0, .12, 'dtB_quay', skip='kb')
    if near:                                                          # real balcony on the street side, second storey
        for k in range(1, n_, 2):
            x0, x1 = (k + .08) * l / n_, (k + .92) * l / n_; b.box(fr, x0, x1, -1.0, 0, 3.56, 3.76, tr, skip='k'); b.face(fr, [(x0, -.95, 3.8), (x1, -.95, 3.8), (x1, -.95, 4.62), (x0, -.95, 4.62)], RG, (0, -1, 0)); b.box(fr, x0, x1, -1.0, -.92, 4.62, 4.70, BRS, skip='')
            for x in (x0, x1): b.face(fr, [(x, -.95, 3.8), (x, 0, 3.8), (x, 0, 4.62), (x, -.95, 4.62)], RG, (-1 if x == x0 else 1, 0, 0))
    if (i // 2) % 3 != 2 and len(r) == 4:                             # terracotta hip roof with deep eaves
        E = grow(r, .75); strip(b, r, h - .62, E, h - .42, tr); strip(b, E, h - .42, E, h - .16, tr); e0, e1 = math.dist(r[0], r[1]), math.dist(r[1], r[2]); s = 0 if e0 >= e1 else 1; P = E[s:] + E[:s]; w = min(e0, e1) / 2 + .7; H_ = w * .42
        ma, mb = ((P[1][0] + P[2][0]) / 2, (P[1][1] + P[2][1]) / 2), ((P[3][0] + P[0][0]) / 2, (P[3][1] + P[0][1]) / 2); l = math.dist(ma, mb); t = ((ma[0] - mb[0]) / l, (ma[1] - mb[1]) / l); k = min(w, l / 2 - .3); ra, rb = (ma[0] - t[0] * k, ma[1] - t[1] * k), (mb[0] + t[0] * k, mb[1] + t[1] * k); y = h - .16
        nrm = lambda p, q_: ((q_[1] - p[1]) / math.dist(p, q_), -(q_[0] - p[0]) / math.dist(p, q_))
        for pts, (p, q_) in (((P[0], P[1], ra, rb), (P[0], P[1])), ((P[2], P[3], rb, ra), (P[2], P[3])), ((P[1], P[2], ra), (P[1], P[2])), ((P[3], P[0], rb), (P[3], P[0]))): n = nrm(p, q_); b.face(W0, [(x, z, y + (H_ if (x, z) in (ra, rb) else 0)) for x, z in pts], 'osB_rooftile', (n[0], n[1], 1.8))
        for p, q_ in ((ra, rb),): fr2, l2 = fr_of(p, q_); b.box(fr2, -.1, l2 + .1, -.14, .14, y + H_ - .06, y + H_ + .12, tr)
        cx, cz = ra[0] * .7 + rb[0] * .3 + t[1] * w * .45, ra[1] * .7 + rb[1] * .3 - t[0] * w * .45; C = block(cx, cz, t, 1.0, 1.0); strip(b, C, y + H_ * .3, C, y + H_ + .5, tr); flat(b, grow(C, .15), y + H_ + .5, 'osB_rooftile')
    else:                                                             # roof terrace: parapet, stair room, pergola
        I = grow(r, -.3); ledge(b, r, h - .75, .28, .5, tr); strip(b, r, h - .25, r, h + .75, tr); strip(b, r, h + .75, I, h + .75, tr); strip(b, I[::-1], h - .1, I[::-1], h + .75, tr); flat(b, I, h - .1, 'dtB_roof'); t = mainaxis(r); n = (-t[1], t[0]); c0 = q['c']
        S = block(c0[0] - t[0] * 2.6, c0[1] - t[1] * 2.6, t, 4.2, 4.6); strip(b, S, h - .1, S, h + 2.7, m, (.66, .97), i); O = grow(S, .3); strip(b, S, h + 2.68, O, h + 2.7, tr); strip(b, O, h + 2.7, O, h + 2.95, tr); flat(b, O, h + 2.95, 'dtB_roof')
        if near:
            fr3 = ((c0[0] + t[0] * .8 - n[0] * 2.2, c0[1] + t[1] * .8 - n[1] * 2.2), t, n)
            for x in (0, 3.8):
                for z in (0, 4.4): b.box(fr3, x - .09, x + .09, z - .09, z + .09, h - .1, h + 2.3, tr, skip='tb')
            for k in range(8): b.box(fr3, -.3, 4.1, k * .63 - .06, k * .63 + .06, h + 2.3, h + 2.44, 'dtB_wood', skip='b')
def awnings(b, r, i, y=3.72):
    k = 0
    for a, e in edges(r):
        fr, l = fr_of(a, e)
        if l < 7: continue
        n = max(1, round(l / 4.5)); w = l / n
        for s in range(n):
            if (s * 5 + i) % 3 != 1: continue
            m = ('osB_teal', 'dtB_awning_red', 'osB_forest', 'osB_ochre')[(i + s // 3) % 4]; x0, x1 = s * w + .35, (s + 1) * w - .35; N = 6
            for u in range(N):
                xa, xb = x0 + (x1 - x0) * u / N, x0 + (x1 - x0) * (u + 1) / N; mm = m if u % 2 else 'dtB_awning_cream'; b.face(fr, [(xa, -1.35, y - .85), (xb, -1.35, y - .85), (xb, 0, y), (xa, 0, y)], mm, (0, -.8, 1)); xm = (xa + xb) / 2; b.face(fr, [(xa, -1.35, y - .85), (xa, -1.35, y - 1.0), (xm, -1.35, y - 1.12), (xb, -1.35, y - 1.0), (xb, -1.35, y - .85)], mm, (0, -1, 0))
            k += 1
    return k
ACC = ['osB_teal', 'osB_blush', 'osB_ochre', 'osB_forest', 'osB_cream']
def midr(b, q, i):
    r, h = q['r'], q['h']; near = q['ds'] < 200; tall = h > 12; wm = ('dtB_midwall', 'dtB_towerstone', 'dtB_midwall', 'dtB_towerglass')[i % 4] if tall else 'dtB_midwall'; acc = ACC[i % 5]
    shops(b, r, 5.0, i); O = grow(r, .4); strip(b, r, 4.85, O, 5.0, CRM); strip(b, O, 5.0, O, 5.45, CRM); strip(b, O, 5.45, r, 5.6, CRM)
    if near: awnings(b, r, i)
    top = h - 1.2; NF = max(1, round((top - 5.6) / 3.45)); fh = (top - 5.6) / NF; th = TILES[wm][2]
    for f0 in range(0, NF, 4):                                        # four storeys per tile height
        f1 = min(NF, f0 + 4); strip(b, r, 5.6 + f0 * fh, r, 5.6 + f1 * fh, wm, (0, (f1 - f0) / 4), i + f0)
    fins(b, r, 5.6, top, CRM, w=1.0, out=.22)
    if tall:
        for a, e in edges(r):
            fr, l = fr_of(a, e)
            if l < 9: continue
            ns = max(1, round((l - 2) / (10.5 if near else 14))); st = l / ns
            for s in range(ns):
                xc = (s + .5) * st; bw = 2.35
                if near or s % 2 == 0:
                    b.box(fr, xc - bw - .42, xc - bw - .10, -.55, 0, 5.6, top, acc, skip='ktb')
                    if near: b.box(fr, xc + bw + .10, xc + bw + .42, -.55, 0, 5.6, top, acc, skip='ktb')
                for f in range(NF):
                    y = 5.6 + f * fh; solid = (f + s) % 3 == 0
                    b.box(fr, xc - bw, xc + bw, -1.3, 0, y - .12, y + (.85 if solid else .12), CRM, skip='k' if near else 'kb')
                    if not solid:
                        b.face(fr, [(xc - bw, -1.26, y + .12), (xc + bw, -1.26, y + .12), (xc + bw, -1.26, y + 1.0), (xc - bw, -1.26, y + 1.0)], RG, (0, -1, 0))
                        if near: b.box(fr, xc - bw, xc + bw, -1.31, -1.22, y + 1.0, y + 1.08, acc, skip='bk')
    ledge(b, r, h - 1.3, .5, 1.3, CRM); I = grow(r, -.45); strip(b, r, h, I, h, CRM); strip(b, I[::-1], h - .9, I[::-1], h, CRM); flat(b, I, h - .9, 'dtB_roof'); roofrooms(b, r, h - .9, i, 3 if q['a'] > 1800 else 2)
def bing(b, q, i):
    """Glass body; on every storey a deep parapet whose plan zigzags. The zigzag shifts half a tooth per storey, so the fronts lock into diamonds."""
    r, h = q['r'], q['h']; shops(b, r, 5.6, i); O = grow(r, .5); strip(b, r, 5.4, O, 5.6, CRM); strip(b, O, 5.6, O, 6.2, CRM); strip(b, O, 6.2, r, 6.3, CRM); awnings(b, r, i)
    NF = 10; y0, y1 = 6.3, h - 2.2; fh = (y1 - y0) / NF
    for f0 in range(0, NF, 4): f1 = min(NF, f0 + 4); strip(b, r, y0 + f0 * fh, r, y0 + f1 * fh, 'dtB_towerglass', (0, (f1 - f0) / 4), i + f0)
    acc = 'osB_blush' if i == 28 else 'osB_ochre'
    E = [(j, *fr_of(a, e)) for j, (a, e) in enumerate(edges(r))]; per = sum(l for _, _, l in E); nt = round(per / 5.2); st = per / nt
    def at(s):
        s %= per
        for j, fr, l in E:
            if s <= l: return (fr[0][0] + fr[1][0] * s, fr[0][1] + fr[1][1] * s), (-fr[2][0], -fr[2][1])
            s -= l
        return at(0)
    for f in range(NF):
        y = y0 + f * fh; ph = (f % 2) * .5; m = acc if f % 5 == 2 else CRM
        for k in range(nt):
            A, M, C = (at((k + ph + u) * st) for u in (0, .5, 1)); pa, pc = A[0], C[0]; out = (M[0][0] + M[1][0] * 1.55, M[0][1] + M[1][1] * 1.55)
            for p, q_ in ((pa, out), (out, pc)):
                l = math.dist(p, q_); n = ((q_[1] - p[1]) / l, -(q_[0] - p[0]) / l); b.face(W0, [(*p, y - .15), (*q_, y - .15), (*q_, y + 1.05), (*p, y + 1.05)], m, (n[0], n[1], 0))
            b.face(W0, [(*pa, y - .15), (*out, y - .15), (*pc, y - .15)], m, (0, 0, -1)); b.face(W0, [(*pa, y + 1.05), (*out, y + 1.05), (*pc, y + 1.05)], m, (0, 0, 1))
            if f < NF - 1: tip = (M[0][0] + M[1][0] * .08, M[0][1] + M[1][1] * .08); b.face(W0, [(*out, y + 1.05), (*at((k + ph + .5 + .5) * st)[0], y + fh - .15), (*at((k + ph) * st)[0], y + fh - .15)], RG, (M[1][0], M[1][1], .5)) if f % 5 == 1 else None
    fins(b, r, 6.3, y1, CRM, w=.6, out=.25); ledge(b, r, y1, 1.0, 1.4, CRM); I = grow(r, -.5); strip(b, r, y1 + 1.4, r, h, CRM); strip(b, r, h, I, h, CRM); strip(b, I[::-1], h - .9, I[::-1], h, CRM); flat(b, I, h - .9, 'dtB_roof'); roofrooms(b, r, h - .9, i, 3)
    P = scale(r, .42, q['c']); strip(b, P, h - .9, P, h + 3.6, 'dtB_towerglass', (0, .3), i); ledge(b, P, h + 3.4, .6, .8, CRM); flat(b, P, h + 4.1, 'dtB_roof')
extra = []
def mart(b, q, i):
    r, h = q['r'], q['h']; shops(b, r, 5.0, i); ledge(b, r, 5.0, .55, .8, CRM); strip(b, r, 5.8, r, h - 1.0, 'osB_wall'); ledge(b, r, h - 1.1, .5, 1.1, CRM); I = grow(r, -.5); strip(b, I[::-1], h - .9, I[::-1], h, CRM); strip(b, r, h, I, h, CRM); flat(b, I, h - .9, 'dtB_roof'); awnings(b, r, i)
    j = min(range(len(r)), key=lambda j: segd(SP, r[j], r[(j + 1) % len(r)]) if math.dist(r[j], r[(j + 1) % len(r)]) > 12 else 1e9); a, e = r[j], r[(j + 1) % len(r)]; fr, l = fr_of(a, e); x = l / 2; A = 'osB_teal' if i == 148 else 'osB_blush'
    b.box(fr, x - 9, x + 9, -.5, 0, 5.9, h + 1.6, A, skip='kb'); b.box(fr, x - 9.3, x + 9.3, -.62, .1, h + 1.6, h + 2.0, CRM, skip='b'); b.box(fr, x - 7.5, x + 7.5, -2.6, 0, 4.2, 4.65, CRM, skip='k')
    for s in range(-3, 4): b.box(fr, x + s * 2.4 - .08, x + s * 2.4 + .08, -.62, -.5, 5.95, 6.75, CRM, skip='k')
    o = text('sg', c, 'SUPERMARKET' if i == 148 else 'MARKET', 1.7, (0, 0, 0), 'osB_sign', depth=.22, bold=.03, width=15.5, res=3); n = (-fr[2][0], -fr[2][1]); place(o, {'x': a[0] + fr[1][0] * x + n[0] * .5, 'z': a[1] + fr[1][1] * x + n[1] * .5, 'rot': math.atan2(n[0], n[1])}); o.matrix_world = Matrix.Translation((0, 0, 9.1)) @ o.matrix_world; o.name = 'osB_town_sign%d' % i
    t = mainaxis(r); S = spot(r, 10, 9)
    for d, x, z in S:                                                 # saw-tooth skylights
        if d < 5: continue
        R = block(x, z, t, 7, 2.2); T = [R[0], R[1]]; b.face(W0, [(*R[0], h - .9), (*R[1], h - .9), (*R[1], h + .7), (*R[0], h + .7)], WIN, (t[1], -t[0], 0)); b.face(W0, [(*R[0], h + .7), (*R[1], h + .7), (*R[2], h - .9), (*R[3], h - .9)], CRM, (0, 0, 1)); b.face(W0, [(*R[1], h - .9), (*R[2], h - .9), (*R[1], h + .7)], CRM, (t[0], t[1], 0)); b.face(W0, [(*R[0], h - .9), (*R[3], h - .9), (*R[0], h + .7)], CRM, (-t[0], -t[1], 0))
per = {}; cnt = {}
for i, q in D.items():
    k = kind(i, q); b = B[k]; f0 = sum(len(f.verts) - 2 for f in b.bm.faces)
    if k == 'tower': tower(b, q, i, 'dtB_towerglass' if i in (3, 22) else 'dtB_towerstone', WT, 'mast' if i in (3, 29) else 'posts')
    else: {'villa': villa, 'mid': midr, 'bing': bing, 'mart': mart}[k](b, q, i)
    per[i] = (sum(len(f.verts) - 2 for f in b.bm.faces) - f0, i, k, q['n']); cnt[k] = cnt.get(k, 0) + 1
objs = {k: b.done('osB_town_' + k, c, dist=.002) for k, b in B.items()}; bpy.context.view_layer.update()
say(kinds=cnt, tris={k: tris([o]) for k, o in objs.items()}, signs=tris([o for o in c.objects if 'sign' in o.name]), heaviest=sorted(per.values(), reverse=True)[:12], bb={k: bb(o) for k, o in objs.items()}); save('town')
