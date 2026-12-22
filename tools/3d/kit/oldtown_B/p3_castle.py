# Old Town B, part 3: the castle rock (exactly on ediGround at every vertex), esplanade, curtain wall, castle buildings.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *
import json
import p2_tenements as T
CW = (.86, .78, .68)                                                      # castle stone: warm grey
CTR = (.98, .90, .78)
GX = [GATE[k] + (MILE[k] - GATE[k]) * .157 for k in (0, 1)]                # where the ramp's line crosses the edge of the plateau: the gatehouse stands here
RN = [0, .03, .09, .2, .36, .55, .74, .9, 1.0]


def radius(x, z):
    return 20 + 6 * (sin(x * .19 + z * .07) * .5 + sin(z * .23 - x * .11) * .3 + sin((x + z) * .47) * .2)


def rays():
    """(base point, outward direction) round the plateau; fans at the corners"""
    P = PLAT if area2(PLAT) > 0 else PLAT[::-1]; n = len(P); out = []; al = 0
    nr = [(lambda a, b: ((b[1] - a[1]) / hypot(b[0] - a[0], b[1] - a[1]), -(b[0] - a[0]) / hypot(b[0] - a[0], b[1] - a[1])))(P[i], P[(i + 1) % n]) for i in range(n)]
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; L = hypot(b[0] - a[0], b[1] - a[1]); m = max(1, int(L / 3.6)); d0, d1 = nr[i - 1], nr[i]
        a0, a1 = atan2(d0[1], d0[0]), atan2(d1[1], d1[0]); da = (a1 - a0 + pi) % (2 * pi) - pi; k = max(1, int(abs(da) / .16))
        for j in range(k): t = a0 + da * j / k; out.append((a, (cos(t), sin(t)), al)); al += abs(da) / k * 12
        for j in range(m): out.append(((a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m), d1, al)); al += L / m
    return out, al


LEV = [38, 34.0, 29.6, 24.8, 20.2, 15.4, 10.6, 5.8, 1.9]                     # ledge heights; each block shifts and leans them


def rock():
    """a stepped crag: steep broken risers and grassy ledges round the plateau. The blocks stay near the walking height
    (ediGround): a riser crosses it at half its height; the lowest 2 m follow it exactly. Joined corners, faceted and textured in
    the game's shader (otbCrag), so the file holds only the points."""
    R0, AL = rays(); rnd = random.Random(4); R = []
    for i, (b, d, al) in enumerate(R0):                                     # twice as many columns as before
        c, e, al2 = R0[(i + 1) % len(R0)]; R.append((b, d, al)); m = norm((d[0] + e[0], 0, d[1] + e[1])); al2 = AL if i == len(R0) - 1 else al2
        if hypot(c[0] - b[0], c[1] - b[1]) > 2: R.append((((b[0] + c[0]) / 2, (b[1] + c[1]) / 2), (m[0], m[2]), (al + al2) / 2))
    n = len(R); blocks = []; a0 = 0                                        # blocks of 5 to 12 m, each with its own ledge heights
    while a0 < AL: w = rnd.uniform(5, 12); blocks.append((a0, [rnd.uniform(-1.3, 1.3) for _ in LEV], [rnd.uniform(.55, 1) if rnd.random() < .8 else rnd.uniform(.1, .4) for _ in LEV], rnd.uniform(-1.3, 1.3), [rnd.random() < .42 for _ in LEV])); a0 += w
    def dist(b, d, h):
        f = 1 - (max(0, h) / H) ** (1 / .55); s = 14.0
        for _ in range(26): s = .5 * s + .5 * f * radius(b[0] + d[0] * s, b[1] + d[1] * s)
        return s
    at('h', 0, 0); grid = []; LEDGE = []
    for i, (b, d, al) in enumerate(R):
        q = next(q for q in reversed(blocks) if q[0] <= al); rr = random.Random(i * 31 + 7); col = []; K = len(LEV)
        rx, rz = b[0] + d[0] * 9, b[1] + d[1] * 9; rt = ramp_t(rx, rz); calm = abs(rt[1]) < 19 and -.05 < rt[0] < 1.05
        wob = 0 if calm else 1; h = [LEV[0]] + [LEV[k] + q[1][k] * wob + wob * 1.5 * sin(al * .083 + k * 1.9) * min(1, k / 2) for k in range(1, K - 1)] + [LEV[-1]]
        def P(s, y, shade): col.append(((b[0] + d[0] * s, y, b[1] + d[1] * s), shade))
        P(0, H - .05, 1.0); rows = []
        for k in range(K - 1):
            top, bot = h[k], h[k + 1]; mid = (top + bot) / 2; sm = dist(b, d, mid); st = 0 if calm else q[2][k]; out = 0 if calm else q[3] * .6 + rr.uniform(-.35, .45)
            s0, s1 = dist(b, d, top), dist(b, d, bot); w = sm - s0
            e0 = s0 + (sm - .28 - s0) * st + out * .5 * st; e1 = s1 + (sm + .42 - s1) * st + out * .5 * st
            rows.append([e0, e1, top, bot, st, out])
        for k in range(K - 2):                                              # closed ledges: two risers join into one tall face
            if q[4][k] and not calm: c_ = (rows[k][1] + rows[k + 1][0]) / 2; rows[k][1] = c_ - .12; rows[k + 1][0] = c_ + .12
        for k, (e0, e1, top, bot, st, out) in enumerate(rows):
            P(max(.05, e0) if k else max(.3, e0 * .8), top - (.12 * st if k else .25), 1.06)
            P((e0 + e1) / 2 + (0 if calm else .3 + out * .5 + rr.uniform(-.1, .6)), (top + bot) / 2 + (0 if calm else rr.uniform(-.8, .8)), .94)
            P(e1, bot + .22 * st, .70)
            if k < K - 2 and not calm and i % 3 == 0 and rows[k + 1][0] - e1 > 1.0: s_ = (rows[k + 1][0] + e1) / 2; LEDGE.append([b[0] + d[0] * s_, bot + .05, b[1] + d[1] * s_, rows[k + 1][0] - e1])
        s_ = dist(b, d, .9); P(s_, .85, .62); s_ = dist(b, d, 0); P(s_ + .1, -.30, .55); grid.append(col)
    m = len(grid[0]); V, C, F = [], [], []
    for i, col in enumerate(grid):
        al = R[i][2]; big = .5 + .5 * sin(al * .16 + 1.3 * sin(al * .05))
        for j, (p, sh) in enumerate(col): V.append(p); C.append(mul(mix((.86, .76, .68), (1.0, .94, .85), big), sh))
    for i in range(n):
        for j in range(m - 1):
            q = [i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1]; d = R[i][1]
            for t in ((0, 1, 2), (0, 2, 3)) if (i * 7 + j * 5) % 3 else ((0, 1, 3), (1, 2, 3)):
                a, b_, c_ = (V[q[k]] for k in t); c0 = cross(sub(b_, a), sub(c_, a))
                if abs(c0[0]) + abs(c0[1]) + abs(c0[2]) < 1e-5: continue
                F.append(tuple(q[k] for k in t) if c0[1] * 1.2 + (c0[0] * d[0] + c0[2] * d[1]) >= 0 else (q[t[0]], q[t[2]], q[t[1]]))
    put('rock', V, [(0, 0)] * len(V), C, F, True); json.dump(LEDGE, open(HERE + '/cache/ledges.json', 'w')); print('crag columns', n, 'rows', m, 'tris', len(F), 'ledge spots', len(LEDGE))
    flat('flags', [PLAT], H - .04, (.86, .84, .80))
    # the ramp (esplanade) from the gatehouse down to the Royal Mile
    dx, dz = MILE[0] - GATE[0], MILE[1] - GATE[1]; L = hypot(dx, dz); U = (dx / L, 0, dz / L); N = (-U[2], 0, U[0]); G0 = (GATE[0], 0, GATE[1]); S = 12
    for i in range(S):
        t0, t1 = -.1 + 1.1 * i / S, -.1 + 1.1 * (i + 1) / S; h0, h1 = [H * (1 - max(0, t)) - .03 for t in (t0, t1)]
        P = [comb(G0, U, t0 * L, UP, h0, N, -14), comb(G0, U, t1 * L, UP, h1, N, -14), comb(G0, U, t1 * L, UP, h1, N, 14), comb(G0, U, t0 * L, UP, h0, N, 14)]
        quad('setts', P, UP, tuv('setts', P, U, N), (.95, .93, .9))
        for s in (-1, 1):
            nn = tuple(v * s for v in N); mt = 'lawn' if (h0 + h1) / 2 < 15 else 'rock'
            P = [comb(G0, U, t0 * L, UP, h0, N, 14 * s), comb(G0, U, t1 * L, UP, h1, N, 14 * s), comb(G0, U, t1 * L, UP, -.05, N, 26 * s), comb(G0, U, t0 * L, UP, -.05, N, 26 * s)]
            quad(mt, P, add(nn, UP), tuv(mt, P, U, norm(add(UP, nn, -.6))), (.8, .78, .7))
            if t0 >= .02 and t1 < .97:                                      # low parapets, just off the walking width
                W = norm((U[0] * L * (t1 - t0), h1 - h0, U[2] * L * (t1 - t0))); o = comb(G0, U, t0 * L, UP, h0, N, 13.55 * s); LL = sqrt((L * (t1 - t0)) ** 2 + (h1 - h0) ** 2)
                box('stone', o, W, norm(cross(cross(W, UP), W)), nn, 0, LL, -.2, .85, 0, .42, CW, skip='klru'); box('stone', o, W, norm(cross(cross(W, UP), W)), nn, 0, LL, .85, 1.02, -.08, .5, CTR, skip='lr')
    n_ = 34; W3 = (-4.2, 0, 4.2)                                            # the last climb to the gate: broad steps laid on the rock
    for i in range(n_):
        t0, t1 = .085 + .20 * i / n_, .085 + .20 * (i + 1) / n_; q = lambda t, w: (GATE[0] + dx * t - U[2] * w, GATE[1] + dz * t + U[0] * w)
        ya, yb = [max(ground(*q(t, w)) for w in W3) + .10 for t in (t0, t1)]
        P = [(q(t0, -4.2)[0], ya, q(t0, -4.2)[1]), (q(t1, -4.2)[0], ya, q(t1, -4.2)[1]), (q(t1, 4.2)[0], ya, q(t1, 4.2)[1]), (q(t0, 4.2)[0], ya, q(t0, 4.2)[1])]; quad('ashlar', P, UP, tuv('ashlar', P, U, N), mul((.95, .88, .78), .9 + .12 * (i % 2)))
        R_ = [(q(t1, -4.2)[0], yb - .6, q(t1, -4.2)[1]), (q(t1, 4.2)[0], yb - .6, q(t1, 4.2)[1]), (q(t1, 4.2)[0], ya, q(t1, 4.2)[1]), (q(t1, -4.2)[0], ya, q(t1, -4.2)[1])]; quad('ashlar', R_, U, tuv('ashlar', R_, N, UP), (.62, .57, .50))
        for w in (-4.6, 4.6):
            if t0 < .15: continue
            p = q((t0 + t1) / 2, w); box('stone', (p[0], 0, p[1]), U, UP, N, -.45, .45, ya - 1.6, ya + .8, -.4, .4, CW, skip='k' if 0 else '')
    # boulders at the foot
    k = 0
    for i in range(0, n, 5):
        if rnd.random() < .45: continue
        (b, d, al) = R[i]; s = 14.0
        for _ in range(30): s = .5 * s + .5 * .985 * radius(b[0] + d[0] * s, b[1] + d[1] * s)
        x, z = b[0] + d[0] * s, b[1] + d[1] * s
        if abs(ramp_t(x, z)[1]) < 28 and ramp_t(x, z)[0] > 0 or T.bld_at(x, z) >= 0: continue
        r = rnd.uniform(.8, 2.1); blob('rock', (x, ground(x, z) * .5 + r * .1, z), r, (1.1, rnd.uniform(.7, 1.0), 1), 1, i, .16, (.45, .42, .38), (.95, .9, .8), smooth=False); k += 1
    print('rays', n, 'boulders', k)


def battlement(o, U, N, L, y, t, col, step=2.1, caps=False):
    box('stone', o, U, UP, N, 0, L, y - .25, y, -t - .12, .14, CTR, skip='', ); n = max(1, int(L / step))
    for k in range(n):
        u = (k + .5) * L / n; box('stone', o, U, UP, N, u - .55, u + .55, y, y + .95, -t + .1, 0, col, skip='u'); 
        if caps: box('stone', o, U, UP, N, u - .62, u + .62, y + .95, y + 1.08, -t + .04, .07, CTR, skip='u')


def drum(x, z, r, y0, y1, seg=14, cap=None, col=CW, mer=8):
    lathe('stone', [(r * 1.12, y0), (r, y0 + 2.2), (r, y1 - .5), (r + .22, y1 - .3), (r + .22, y1)] + ([(r - .5, y1)] if not cap else []), (x, 0, z), seg, col, cols=[mul(col, .7), col, mul(col, 1.05), CTR, CTR] + ([CTR] if not cap else []))
    if cap: lathe('slate', [(r + .5, y1 - .1), (r * .55, y1 + cap * .52), (0, y1 + cap)], (x, 0, z), seg, T.SLATE[0]); lathe('metal', [(0, 0), (.14, .1), (.14, .3), (.04, .4), (0, 1.3)], (x, y1 + cap - .1, z), 5, (.85, .60, .16), 'p_gold')
    else:
        lathe('flags', [(r, y1 - .2), (0, y1 - .19)], (x, 0, z), seg, (.7, .68, .64))
        for k in range(mer):
            a = 2 * pi * k / mer; N = (cos(a), 0, sin(a)); U = (-sin(a), 0, cos(a)); w = r * pi / mer * .55; box('stone', (x, 0, z), U, UP, N, -w, w, y1, y1 + .95, r - .35, r + .2, col, skip='u')
    for a in (.4, 1.7, 3.0, 4.3, 5.5):
        N = (cos(a), 0, sin(a)); rectq('atlas', (x, 0, z), (-sin(a), 0, cos(a)), UP, N, -.3, .3, y1 - 4.2, y1 - 2.2, r + .04, (1, 1, 1), 'slit')


def castle():
    at('h', 0, 0); P = PLAT if area2(PLAT) > 0 else PLAT[::-1]; n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; L = hypot(b[0] - a[0], b[1] - a[1]); U = ((b[0] - a[0]) / L, 0, (b[1] - a[1]) / L); N = (U[2], 0, -U[0]); m = max(1, round(L / 14))
        for k in range(m):
            u0, u1 = L * k / m, L * (k + 1) / m; mid = comb((a[0], 0, a[1]), U, (u0 + u1) / 2, UP, 0, N, 0)
            if hypot(mid[0] - GX[0], mid[2] - GX[1]) < 13: continue
            o = comb((a[0], 0, a[1]), U, u0, UP, 0, N, 0); top = H + 4.6
            Q = [comb(o, U, 0, UP, H - 2.6, N, .5), comb(o, U, u1 - u0, UP, H - 2.6, N, .5), comb(o, U, u1 - u0, UP, top, N, 0), comb(o, U, 0, UP, top, N, 0)]; quad('stone', Q, N, tuv('stone', Q, U, UP), [mul(CW, .72)] * 2 + [CW] * 2)
            Q = [comb(o, U, 0, UP, H - .1, N, -1.3), comb(o, U, u1 - u0, UP, H - .1, N, -1.3), comb(o, U, u1 - u0, UP, top, N, -1.3), comb(o, U, 0, UP, top, N, -1.3)]; quad('stone', Q, tuple(-v for v in N), tuv('stone', Q, U, UP), mul(CW, .85))
            battlement(o, U, N, u1 - u0, top, 1.3, CW, 2.4)
            box('stone', o, U, UP, N, -.6, .6, H - 3.4, top - 1.2, -.3, 1.1, CW, skip='ku', taper=0)                         # buttress between the lengths
        if hypot(a[0] - GX[0], a[1] - GX[1]) > 16: drum(a[0], a[1], 4.6, H - 7, H + (14 if i % 2 else 10.5), 14, 8.5 if i % 2 else None)
        nt = int(L / 42)                                                   # wall towers between the corners: the skyline from the gardens
        for k in range(1, nt + 1):
            p = comb((a[0], 0, a[1]), U, L * k / (nt + 1), UP, 0, N, .6)
            if hypot(p[0] - GX[0], p[2] - GX[1]) > 20: drum(p[0], p[2], 3.4, H - 6, H + (12.5 if (k + i) % 2 else 8.6), 12, 7.0 if (k + i) % 2 else None)
    # the Half Moon Battery beside the gate, and the gatehouse: two drum towers and an arch
    dx, dz = MILE[0] - GATE[0], MILE[1] - GATE[1]; L = hypot(dx, dz); N = (dx / L, 0, dz / L); U = (-N[2], 0, N[0]); g = (GX[0] - N[0] * 5, 0, GX[1] - N[2] * 5); hm = comb(g, U, 27, UP, 0, N, -5)
    drum(hm[0], hm[2], 13, H - 6, H + 9, 26, None, CW, 16)
    for s in (-1, 1): p = comb(g, U, s * 6.0, UP, 0, N, 5.5); drum(p[0], p[2], 3.0, H - 1.5, H + 11.5, 12, 5.0)
    f = comb(g, N, 5.2, UP, H, U, 0); box('stone', f, U, UP, N, -4.2, 4.2, 5.0, 10.5, -3.5, 0, CW, skip='u'); battlement(comb(f, U, -4.0, UP, 0, N, 0), U, N, 8.0, 10.5, 1.0, CW, 2.0)
    for s in (-1, 1): box('stone', f, U, UP, N, min(s * 2.0, s * 4.2), max(s * 2.0, s * 4.2), -.6, 5.1, -3.5, 0, CW, skip='ut')
    K = 8                                                                  # the arch over the passage
    for k in range(K):
        a0, a1 = pi * k / K, pi * (k + 1) / K; A = [(2.0 * cos(a0), 3.0 + 2.0 * sin(a0)), (2.0 * cos(a1), 3.0 + 2.0 * sin(a1)), (2.7 * cos(a1), 3.0 + 2.7 * sin(a1)), (2.7 * cos(a0), 3.0 + 2.7 * sin(a0))]
        Q = [comb(f, U, u, UP, w, N, .12) for u, w in A]; quad('stone', Q, N, tuv('stone', Q, U, UP), mul(CTR, .85 + .15 * (k % 2)))
        Q = [comb(f, U, A[0][0], UP, A[0][1], N, .12), comb(f, U, A[1][0], UP, A[1][1], N, .12), comb(f, U, A[1][0], UP, A[1][1], N, -3.5), comb(f, U, A[0][0], UP, A[0][1], N, -3.5)]; quad('stone', Q, (0, -1, 0), tuv('stone', Q, U, N), mul(CW, .6))
    rectq('atlas', f, U, UP, N, -1.0, 1.0, 7.0, 9.0, .06, (1, 1, 1), 'saltire')
    # castle buildings
    for k, b in enumerate(BLD):
        if b['inC']: cbuild(k)
    b = next(b for b in BLD if b['n'] == 'Royal Palace'); x, z = b['c']; at('h', 0, 0)                                    # the palace clock tower with the flag
    sq = 3.4; y1 = H + 27; o = (x, 0, z); X, Z = (1, 0, 0), (0, 0, 1)
    for N, U in ((X, (0, 0, -1)), ((-1, 0, 0), Z), (Z, X), ((0, 0, -1), (-1, 0, 0))):
        Q = [comb(o, U, -sq, UP, H + 10, N, sq), comb(o, U, sq, UP, H + 10, N, sq), comb(o, U, sq, UP, y1, N, sq), comb(o, U, -sq, UP, y1, N, sq)]; quad('ashlar', Q, N, tuv('ashlar', Q, U, UP), CW)
        battlement(comb(o, U, -sq, UP, 0, N, sq), U, N, 2 * sq, y1, .7, CW, 1.7); rectq('atlas', o, U, UP, N, -1.2, 1.2, y1 - 4.4, y1 - 2.0, sq + .06, (1, 1, 1), 'clock'); rectq('atlas', o, U, UP, N, -.8, .8, y1 - 9.5, y1 - 6.4, sq + .05, (1, 1, 1), 'l0')
    lathe('slate', [(3.0, y1), (2.2, y1 + 2.4), (1.0, y1 + 3.4), (0, y1 + 5.4)], o, 8, T.SLATE[1], smooth=False); tube('atlas', [(x, y1 + 5, z), (x, y1 + 13, z)], .09, 5, (.9, .9, .88), 'p_iron')
    uv = auv('saltire'); S = 5
    for k in range(S):
        a, c = k / S, (k + 1) / S; w = lambda t: (x - 5.0 * t, 0, z + .55 * t * sin(t * 6.5)); p, q = w(a), w(c); u = lambda t: uv[0][0] + (uv[1][0] - uv[0][0]) * t
        for sgn in (1, -1): quad('atlas', [(p[0], y1 + 10.0 - .3 * a, p[2]), (q[0], y1 + 10.0 - .3 * c, q[2]), (q[0], y1 + 12.7 - .3 * c, q[2]), (p[0], y1 + 12.7 - .3 * a, p[2])], (0, 0, sgn), [(u(a), uv[0][1]), (u(c), uv[0][1]), (u(c), uv[2][1]), (u(a), uv[2][1])], (1, 1, 1))


def cbuild(k):
    b = BLD[k]; rnd = random.Random(b['i'] * 131 + 5); h, y0 = b['h'], b['y0']; ring = simplify(b['rings'][0], .5); rect = min_rect(ring); ratio = area2(ring) / max(1e-6, rect[4]); named = b['n'] != ''; big = named and area2(ring) > 160
    at('h', 0, 0); wc = mul(rnd.choice([CW, (.92, .82, .68), (.80, .74, .68), (.90, .76, .62)]), rnd.uniform(.92, 1.05)); gable = ratio > .82 and rect[3] < 11; edge = min(seg_dist(*b['c'], PLAT[i], PLAT[(i + 1) % len(PLAT)]) for i in range(len(PLAT)))
    tower = not named and rnd.random() < .2 and edge < 60; hh = h + (4.5 if tower else 0); top = y0 + hh; fac = 'facC' if big else 'facA'; BW, FH = (3.0, 3.6) if big else (2.6, 3.15); ns = max(1, round(hh / FH)); pl = T.PLAIN[fac]
    for i in range(len(ring)):
        a, c = ring[i], ring[(i + 1) % len(ring)]; L = hypot(c[0] - a[0], c[1] - a[1])
        if L < .1: continue
        U = ((c[0] - a[0]) / L, 0, (c[1] - a[1]) / L); N = (U[2], 0, -U[0]); q = [(a[0], y0 - .3, a[1]), (c[0], y0 - .3, c[1]), (c[0], top, c[1]), (a[0], top, a[1])]; cc = [mul(wc, .78)] * 2 + [mul(wc, 1.05)] * 2
        if L < 2.4 or tower: quad(pl, q, N, tuv(pl, q, U, UP), cc)
        else: nb = max(1, round(L / BW)); u0, v0 = rnd.randrange(16) / 4, rnd.randrange(16) / 4; quad(fac, q, N, [(u0, v0), (u0 + nb / 4, v0), (u0 + nb / 4, v0 + ns / 4), (u0, v0 + ns / 4)], cc)
        if tower: rectq('atlas', (a[0], 0, a[1]), U, UP, N, L / 2 - .35, L / 2 + .35, top - 5, top - 2.7, .05, (1, 1, 1), 'slit')
        if tower or not gable: battlement((a[0], 0, a[1]), U, N, L, top, .6, wc, 2.0)
    sl = rnd.choice(T.SLATE)
    if tower or not gable: flat('slate', [ring], top - .1, mul(sl, .7)); return
    (gx, gz), (ux, uz), hu, hv, _ = rect; U = (ux, 0, uz); V = (-uz, 0, ux); C = (gx, top, gz); hr = min(hv * 1.0, 8.0)
    for s in (-1, 1):
        VV = tuple(v * s for v in V); P = [comb(C, U, -hu, VV, hv + .35, UP, -.35 * hr / hv + .15), comb(C, U, hu, VV, hv + .35, UP, -.35 * hr / hv + .15), comb(C, U, hu, VV, 0, UP, hr + .15), comb(C, U, -hu, VV, 0, UP, hr + .15)]
        quad('slate', P, norm((VV[0] * hr, hv, VV[2] * hr)), tuv('slate', P, U, norm((-VV[0] * hv, hr, -VV[2] * hv))), [mul(sl, .82)] * 2 + [sl] * 2)
        G = tuple(u * s for u in U); g0 = comb(C, G, hu, V, 0, UP, 0); t = [comb(g0, V, -hv, UP, 0, G, 0), comb(g0, V, hv, UP, 0, G, 0), comb(g0, V, 0, UP, hr, G, 0)]; quad(pl, t, G, tuv(pl, t, V, UP), mul(wc, 1.05))
        if edge < 42 or named: T.crowstep(g0, V, G, hv, hr, .42, CTR); w = min(1.8, hv * .7); box('stone', comb(g0, G, -.5, UP, 0, V, 0), V, UP, G, -w / 2, w / 2, hr - 1.2, hr + 1.5, -.4, .4, wc, skip='u'); box('stone', comb(g0, G, -.5, UP, 0, V, 0), V, UP, G, -w / 2 - .1, w / 2 + .1, hr + 1.5, hr + 1.72, -.5, .5, CTR, skip='')
    if named and ring:                                                    # round stair turrets on two corners of the named blocks
        for i in (0, len(ring) // 2): drum(ring[i][0], ring[i][1], 1.5, y0 - 1, top + 1.6, 9, 3.6, wc)


if __name__ == '__main__':
    rock(); castle(); save('p3')
