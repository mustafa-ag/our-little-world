# Downtown B, part 5.1: the souk's walls, bay by bay. Heights: arcade 0-5.0, string 5.0-5.4, upper wall to 12.6.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p5_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_souk'); clear(c); W = WALL; TOPW = 12.6
def sh(P, x): return [(p[0] + x, p[1]) for p in P]
def grow(a, sill, spring, apex, seg, g): return arch_pts(a, sill, spring, apex, seg)[1:] + [(-a, sill)], arch_pts(a + g, sill, spring, apex + g * 1.15, seg)[1:] + [(-a - g, sill)]
def shop_uv(x, y, col, w):                                            # goods on the shelves from the mall's shopfront tile
    return ((col + .03 + .94 * (x / w + .5)) / 4, (y - .5) / 2.2)
STR = [(W, 4.98), (.10, 5.06), (.02, 5.14), (.02, 5.30), (.10, 5.38), (W, 5.42)]
stats = {'lake': 0, 'side': 0, 'back': 0}
def window(b, fr, x, a, sill, spring, apex, seg=4, trim=True):
    P = sh(arch_pts(a, sill, spring, apex, seg), x); b.reveal(fr, P, W, W + .28, SA); b.sheet(fr, P, W + .28, LA)
    if trim:
        i, o = grow(a, sill, spring, apex, seg, .14); b.band(fr, sh(i, x), sh(o, x), W - .07, W, TR)
        b.box(fr, x - a - .2, x + a + .2, W - .14, W, sill - .14, sill, TR, skip='k')
    return P
def mashrabiya(b, fr, x, w=1.25, y0=6.3, y1=9.3, out=.62):
    """Carved wooden oriel on brackets (above walking height, may pass the line)."""
    b0 = W - out; X0, X1 = x - w, x + w
    b.sheet(fr, [(X0 + .08, y0 + .3), (X1 - .08, y0 + .3), (X1 - .08, y1 - .12), (X0 + .08, y1 - .12)], b0, LA)
    for a, s in ((X0, -1), (X1, 1)): b.face(fr, [(a, b0, y0 + .3), (a, W, y0 + .3), (a, W, y1 - .12), (a, b0, y1 - .12)], LA, (s, 0, 0))
    for q0, q1 in ((y0, y0 + .3), (y0 + 1.35, y0 + 1.47), (y1 - .12, y1 + .05)): b.box(fr, X0 - .05, X1 + .05, b0 - .05, W, q0, q1, WA, skip='k')
    for a in (X0, x - w / 3, x + w / 3, X1): b.box(fr, a - .05, a + .05, b0 - .04, b0 + .05, y0 + .3, y1 - .12, WA, skip='kbt')
    b.moulding(fr, X0 - .16, X1 + .16, [(W, y1 + .05), (b0 - .18, y1 + .05), (b0 - .18, y1 + .13), (W, y1 + .55)], WA)
    for a in (X0 + .22, x, X1 - .22):                                 # brackets
        for s in (-1, 1): b.face(fr, [(a + .07 * s, W, y0 - .62), (a + .07 * s, W, y0), (a + .07 * s, b0 + .04, y0)], WA, (s, 0, 0))
        b.face(fr, [(a - .07, W, y0 - .62), (a + .07, W, y0 - .62), (a + .07, b0 + .04, y0), (a - .07, b0 + .04, y0)], WA, (0, -1, -1))
def bay(b, fr, a0, a1, k, kind, objs):
    x = (a0 + a1) / 2; w = a1 - a0; H = []
    if kind == 'lake':
        ha = min(1.5, w / 2 - .62); A = sh(arch_pts(ha, 0, 2.6, 4.35, 5), x); H.append(A); bk = W + .95
        b.reveal(fr, A, W, bk, SA, sill=False); b.face(fr, [(x - ha, 0, 0), (x + ha, 0, 0), (x + ha, bk, 0), (x - ha, bk, 0)], SA, (0, 0, 1))
        i, o = grow(ha, 0, 2.6, 4.35, 5, .24); b.band(fr, sh(i, x), sh(o, x), W - .09, W, TR)
        ha2 = ha * .999; col = k % 4                                  # shop: plinth, goods, transom, star lattice in the arch head
        b.sheet(fr, [(x - ha2, 0), (x + ha2, 0), (x + ha2, .5), (x - ha2, .5)], bk - .12, WA); b.face(fr, [(x - ha, bk - .12, .5), (x + ha, bk - .12, .5), (x + ha, bk, .5), (x - ha, bk, .5)], WA, (0, 0, 1))
        q = [(-ha2, .5), (ha2, .5), (ha2, 2.7), (-ha2, 2.7)]; b.face(fr, [(x + u, bk, y) for u, y in q], SH, (0, -1, 0), uv=[shop_uv(u, y, col, 2 * ha) for u, y in q])
        b.sheet(fr, sh([p for p in [(-ha, 2.7), (ha, 2.7)] + [p for p in arch_pts(ha, 0, 2.6, 4.35, 5)[2:] if p[1] > 2.71]], x), bk, LA)
        b.box(fr, x - ha, x + ha, bk - .12, bk, 2.62, 2.80, WA)
        for u in (-ha + .06, -ha / 3, ha / 3, ha - .06): b.box(fr, x + u - .05, x + u + .05, bk - .09, bk, .5, 2.62, WA, skip='kbt')
        b.lathe(fr, x, W + .42, [(0, 2.92), (.11, 3.0), (.17, 3.28), (.10, 3.46)], LG, seg=5, smooth=False); b.lathe(fr, x, W + .42, [(.19, 3.44), (.02, 3.64), (.02, 4.3)], BR, seg=4, smooth=False)
        if k % 3 == 0:                                                # fabric awning, 3.05 m and up, with a hanging hem
            m_ = ('dtB_awning_red', 'dtB_teal')[(k // 3) % 2]; n_ = 6; w_ = 2 * ha + .3
            for j in range(n_):
                u0, u1 = x - w_ / 2 + w_ * j / n_, x - w_ / 2 + w_ * (j + 1) / n_; mm = m_ if j % 2 == 0 else 'dtB_cream'
                b.face(fr, [(u0, W - .1, 3.95), (u1, W - .1, 3.95), (u1, -.75, 3.62), (u0, -.75, 3.62)], mm, (0, -.6, .85)); b.face(fr, [(u0, -.75, 3.62), (u1, -.75, 3.62), ((u0 + u1) / 2, -.75, 3.32)], mm, (0, -1, 0))
                b.face(fr, [(u0, W - .1, 3.93), (u1, W - .1, 3.93), (u1, -.74, 3.60), (u0, -.74, 3.60)], mm, (0, .6, -.85)); b.face(fr, [(u0, -.74, 3.62), (u1, -.74, 3.62), ((u0 + u1) / 2, -.74, 3.32)], mm, (0, 1, 0))
    elif kind == 'side':
        ha = min(1.45, w / 2 - .6); A = sh(arch_pts(ha, 0, 2.6, 4.35, 4), x); H.append(A); b.reveal(fr, A, W, W + .4, SA, sill=False)
        b.face(fr, [(x - ha, 0, 0), (x + ha, 0, 0), (x + ha, W + .4, 0), (x - ha, W + .4, 0)], SA, (0, 0, 1))
        if k % 2: b.sheet(fr, A, W + .4, LA)
        else: b.sheet(fr, A, W + .4, SA)
    if kind != 'back' and k % 3 == 1: mashrabiya(b, fr, x, w=min(1.25, w / 2 - .5))
    elif kind != 'back': H += [window(b, fr, x + u, .46, 6.5, 8.1, 9.1) for u in (-.78, .78)]
    else: H.append(window(b, fr, x, .75, 6.4, 8.2, 9.4, trim=True))
    if kind != 'back': [b.sheet(fr, sh(arch_pts(.30, 10.4, 11.2, 11.8, 2), x + u), W - .02, LA) for u in (-w / 4, w / 4)]
    b.panel(fr, a0, a1, 0, TOPW, W, H, SA)
    stats[kind] += 1
def column(b, fr, a):
    b.box(fr, a - .33, a + .33, .02, W, 0, .34, TR, skip='kb')
    b.lathe(fr, a, .30, [(.30, .34), (.30, .42), (.235, .50), (.225, 1.0), (.20, 3.9), (.25, 3.98), (.21, 4.06), (.32, 4.50)], TR, seg=6, half=True)
    b.box(fr, a - .36, a + .36, -.04, W, 4.50, 4.99, TR, skip='k')
res = {}
for e in range(len(SR)):
    fr, l = edge_frame(e); kind = 'lake' if e in (0, 8) else 'side' if e in (1, 2, 7) else 'back'; w0 = {'lake': 4.4, 'side': 5.0, 'back': 7.0}[kind]
    t0 = TOWER_W if e in TOWERS else mitre(e, W); t1 = l - (TOWER_W if (e + 1) % len(SR) in TOWERS else mitre((e + 1) % len(SR), W)); spans = [(t0, t1)]
    if e in GATES: spans = [(t0, GATES[e] - GATE_W / 2), (GATES[e] + GATE_W / 2, t1)]
    b = B5()
    for s0, s1 in spans:
        if s1 - s0 < 2.6:                                             # a sliver between a corner and a tower: plain wall
            if s1 - s0 > .05: b.panel(fr, s0, s1, 0, TOPW, W, [], SA)
            continue
        n = max(1, round((s1 - s0) / w0)); w = (s1 - s0) / n
        for k in range(n): bay(b, fr, s0 + k * w, s0 + (k + 1) * w, k, kind, None)
        b.moulding(fr, s0, s1, STR, TR, ends=False)
        if kind == 'lake':
            for k in range(1, n): column(b, fr, s0 + k * w)
        else: b.box(fr, s0, s1, W - .12, W, 0, .5, SA) if kind == 'back' else None
    ob = b.done('dtB_souk_wall_%d' % e, c); res[e] = [round(l, 1), tris([ob])]
bpy.context.view_layer.update()
result = {'edges_len_tris': res, 'bays': stats, 'total': sum(v[1] for v in res.values()), 'gates': GATES}
