# Old Town B, part 4: Ross Fountain, The Hub, the churches, the two galleries, New College. Footprints from the game data.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *
import p2_tenements as T
from p3_castle import battlement, CTR
TEAL = (.05, .36, .33); TEAL2 = (.10, .50, .44); GOLD = (.95, .62, .13); X, Z = (1, 0, 0), (0, 0, 1)
FR = ((X, (0, 0, -1)), ((-1, 0, 0), Z), (Z, X), ((0, 0, -1), (-1, 0, 0)))


def metal(prof, pos, seg, col, **k): lathe('metal', prof, pos, seg, col, 'p_gold' if col == GOLD else 'p_iron', **k)


def figure(pos, yaw, s, seated):
    """gilded figure in folded robes: skirt with folds, belt, torso, shoulders, neck, head with a bun, two arms, a jar"""
    fx, fz = sin(yaw), cos(yaw); rx, rz = fz, -fx; q = lambda r, y, f: (pos[0] + (rx * r + fx * f) * s, pos[1] + y * s, pos[2] + (rz * r + fz * f) * s); b = pos
    if seated:
        metal([(.36 * s, 0), (.40 * s, .1 * s), (.34 * s, .42 * s), (.24 * s, .55 * s)], q(0, 0, .12), 10, GOLD, lobes=8, amp=.12)
        for r in (-.12, .12): tube('metal', [q(r, .52, .05), q(r, .54, .42), q(r * 1.1, .28, .52), q(r * 1.1, .04, .5)], [.12 * s, .115 * s, .09 * s, .07 * s], 6, GOLD, 'p_gold')
        y = .5
    else: metal([(.34 * s, 0), (.36 * s, .06 * s), (.25 * s, .55 * s), (.17 * s, .98 * s), (.19 * s, 1.02 * s)], b, 12, GOLD, lobes=10, amp=.16); y = 1.0
    metal([(.16 * s, 0), (.15 * s, .08 * s), (.20 * s, .28 * s), (.215 * s, .40 * s), (.13 * s, .50 * s), (.06 * s, .53 * s), (.055 * s, .62 * s)], q(0, y, 0), 10, GOLD)
    blob('metal', q(0, y + .72, .01), .115 * s, (.92, 1.15, 1), 1, 3, .0, GOLD, GOLD, tex='p_gold'); blob('metal', q(0, y + .78, -.08), .085 * s, (1.1, 1, 1), 1, 4, .06, GOLD, GOLD, tex='p_gold')
    if seated: tube('metal', [q(-.2, y + .42, 0), q(-.3, y + .2, .08), q(-.2, y + .1, .3)], [.06 * s, .05 * s, .04 * s], 6, GOLD, 'p_gold'); tube('metal', [q(.2, y + .42, 0), q(.33, y + .22, .06), q(.36, y + .3, .3)], [.06 * s, .05 * s, .04 * s], 6, GOLD, 'p_gold'); metal([(0, 0), (.08 * s, .02 * s), (.11 * s, .14 * s), (.05 * s, .22 * s), (.08 * s, .27 * s)], q(.38, y + .28, .36), 8, GOLD)
    else: tube('metal', [q(.2, y + .42, 0), q(.36, y + .62, .05), q(.38, y + .98, .08)], [.06 * s, .05 * s, .04 * s], 6, GOLD, 'p_gold'); tube('metal', [q(-.2, y + .42, 0), q(-.32, y + .2, .04), q(-.22, y + .04, .2)], [.06 * s, .05 * s, .04 * s], 6, GOLD, 'p_gold'); blob('metal', q(.39, y + 1.06, .08), .09 * s, (1, 1.3, 1), 1, 6, .1, GOLD, GOLD, tex='p_gold')


def fountain():
    at('h', *FC); at(None, name='fountain'); c = (FC[0], 0, FC[1])
    S = [(7.62, -.1), (7.62, .16), (7.40, .24), (7.30, .62), (7.44, .72), (7.56, .80), (7.56, .92), (6.70, .92), (6.62, .3)]
    lathe('ashlar', S, c, 40, CTR, smooth=False, cols=[mul(CTR, .6), mul(CTR, .8), CTR, CTR, CTR, CTR, CTR, CTR, mul(CTR, .5)])
    for k in range(12):                                                   # pilaster blocks round the basin
        a = 2 * pi * k / 12; N = (cos(a), 0, sin(a)); box('stone', c, (-sin(a), 0, cos(a)), UP, N, -.34, .34, 0, 1.0, 7.2, 7.72, CTR, skip='ku', ch=.04)
    lathe('water', [(6.64, .62), (0, .621)], c, 32, (.10, .45, .55), smooth=True)
    metal([(2.6, .3), (2.62, .55), (2.2, .75), (2.05, 1.05), (1.5, 1.3), (1.2, 1.8), (1.25, 2.3), (1.5, 2.45)], c, 20, TEAL, lobes=8, amp=.05); metal([(1.5, 2.42), (1.66, 2.5), (1.5, 2.6)], c, 20, GOLD)
    metal([(1.4, 2.55), (1.0, 2.85), (.86, 3.3), (1.1, 3.5), (1.9, 3.72), (3.0, 4.02), (3.6, 4.3), (3.70, 4.42), (3.55, 4.44), (2.2, 4.1), (0, 4.0)], c, 32, TEAL, lobes=16, amp=.03, cols=[TEAL, TEAL, TEAL, TEAL2, TEAL2, TEAL, TEAL, TEAL2, TEAL2, (.1, .4, .45), (.1, .4, .45)])
    metal([(3.60, 4.36), (3.76, 4.42), (3.72, 4.50), (3.56, 4.47)], c, 32, GOLD, lobes=16, amp=.03)
    metal([(.8, 4.05), (.72, 4.5), (.5, 4.9), (.44, 5.9), (.62, 6.25), (.42, 6.5), (.5, 6.66), (1.2, 6.82), (1.85, 7.05), (1.97, 7.18), (1.84, 7.18), (0, 6.95)], c, 20, TEAL, cols=[TEAL, TEAL2, TEAL, TEAL, TEAL2, TEAL, TEAL, TEAL2, TEAL, TEAL2, TEAL2, (.1, .4, .45)])
    metal([(1.86, 7.13), (2.03, 7.18), (1.98, 7.26), (1.86, 7.22)], c, 24, GOLD); metal([(.62, 6.2), (.72, 6.26), (.62, 6.34)], c, 14, GOLD); metal([(.5, 6.9), (.46, 7.3), (.3, 7.45), (.34, 7.75), (.42, 7.82), (0, 7.86)], c, 12, GOLD)
    figure((c[0], 7.82, c[2]), atan2(SPAWN[0] - c[0], SPAWN[1] - c[2]), 1.12, False)
    for k in range(4): a = k * pi / 2 + pi / 4; figure((c[0] + cos(a) * 1.95, .98, c[2] + sin(a) * 1.95), pi / 2 - a, .98, True)
    for k in range(8):                                                    # scroll brackets under the big bowl, lion masks on the pedestal
        a = k * pi / 4; N = (cos(a), 0, sin(a)); tube('metal', [comb(c, N, 1.0, UP, 2.62, Z, 0), comb(c, N, 1.42, UP, 2.86, Z, 0), comb(c, N, 1.36, UP, 3.16, Z, 0), comb(c, N, 1.12, UP, 3.2, Z, 0)], [.13, .15, .13, .07], 7, GOLD, 'p_gold')   # scroll brackets close to the stem
    # flower beds in the four corners of the fountain's square solid
    rnd = random.Random(8)
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = [(sx * 7.0, sz * 3.6), (sx * 7.0, sz * 7.0), (sx * 3.6, sz * 7.0), (sx * 5.55, sz * 5.55)]; m = [(c[0] + a, c[2] + b) for a, b in p]
            for i in range(4):
                a, b = m[i], m[(i + 1) % 4]; L = hypot(b[0] - a[0], b[1] - a[1]); U = ((b[0] - a[0]) / L, 0, (b[1] - a[1]) / L); N = (U[2], 0, -U[0]); q = [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], .34, b[1]), (a[0], .34, a[1])]; cx, cz = sum(v[0] for v in m) / 4, sum(v[1] for v in m) / 4
                if (a[0] - cx) * N[0] + (a[1] - cz) * N[2] < 0: N = tuple(-v for v in N)
                box('stone', (a[0], 0, a[1]), U, UP, N, 0, L, 0, .36, -.12, .10, CTR, skip='u')
            cs = rnd.sample([(.92, .08, .14), (1, .75, .10), (.80, .22, .66), (1, .96, .90), (.45, .20, .80), (1, .42, .10)], 3)
            for k in range(26):
                u, v = rnd.random(), rnd.random(); e = [(m[0][i] * (1 - u) + m[1][i] * u) * (1 - v) + (m[3][i] * (1 - u) + m[2][i] * u) * v for i in (0, 1)]
                e = [cx + (e[0] - cx) * .82, cz + (e[1] - cz) * .82]; r = rnd.uniform(.26, .40); blob('atlas', (e[0], .40 + r * .2, e[1]), r, (1, .8, 1), 0, k, .08, (.03, .26, .06), cs[k % 3], tex='p_flowers')
    at('b')


def lancet(o, U, N, x, y, w, h, i):
    rectq('atlas', o, U, UP, N, x - w / 2, x + w / 2, y, y + h, .05, (1, 1, 1), 'l%d' % (i % 2))
    for s in (-1, 1): box('stone', o, U, UP, N, x + s * (w / 2 + .1) - .12, x + s * (w / 2 + .1) + .12, y - .1, y + h * .8, 0, .18, CTR, skip='kut')
    for s in (-1, 1): p = [comb(o, U, x + s * (w / 2 + .22), UP, y + h * .8, N, .18), comb(o, U, x + s * (w / 2 - .02), UP, y + h * .78, N, .18), comb(o, U, x, UP, y + h - .02, N, .18), comb(o, U, x, UP, y + h + .32, N, .18)]; quad('stone', p, N, tuv('stone', p, U, UP), CTR)
    box('stone', o, U, UP, N, x - w / 2 - .3, x + w / 2 + .3, y - .2, y, 0, .28, CTR, skip='k')


def walls(b, col, mat='stone', win=True, lay='m', butt=True, sp=3.6, wy=1.6):
    ring = simplify(b['rings'][0], .6); h = b['h']; k = 0
    for i in range(len(ring)):
        a, c = ring[i], ring[(i + 1) % len(ring)]; L = hypot(c[0] - a[0], c[1] - a[1])
        if L < .1: continue
        U = ((c[0] - a[0]) / L, 0, (c[1] - a[1]) / L); N = (U[2], 0, -U[0]); o = (a[0], b['y0'], a[1]); at('b'); q = [(a[0], -.6, a[1]), (c[0], -.6, c[1]), (c[0], h, c[1]), (a[0], h, a[1])]; quad(mat, q, N, tuv(mat, q, U, UP), [mul(col, .74)] * 2 + [col] * 2)
        at(lay); box('stone', o, U, UP, N, 0, L, -.3, .7, 0, .14, mul(CTR, .8), skip='kulr'); box('stone', o, U, UP, N, -.1, L + .1, h - .35, h + .15, 0, .28, CTR, skip='k')
        if win and L > 1.7:
            n = max(1, int(L / sp)); wh = min(4.6, h - wy - 1.4)
            for j in range(n):
                lancet(o, U, N, (j + .5) * L / n, wy, min(1.5, wh * .4), wh, k); k += 1
                if butt and j: u = j * L / n; box('stone', o, U, UP, N, u - .28, u + .28, 0, h - 1.6, 0, .30, CTR, skip='ku', ch=.05)
    return ring


def pitched(ring, top, rise, col, sl, crow=False, fit=1.0, fu=1.0):
    (gx, gz), (ux, uz), hu, hv, _ = min_rect(ring); hv *= fit; hu *= fu; U = (ux, 0, uz); V = (-uz, 0, ux); C = (gx, top, gz); at('b')
    for s in (-1, 1):
        VV = tuple(v * s for v in V); P = [comb(C, U, -hu, VV, hv + .3, UP, -.1), comb(C, U, hu, VV, hv + .3, UP, -.1), comb(C, U, hu, VV, 0, UP, rise), comb(C, U, -hu, VV, 0, UP, rise)]; quad('slate', P, norm((VV[0] * rise, hv, VV[2] * rise)), tuv('slate', P, U, norm((-VV[0] * hv, rise, -VV[2] * hv))), [mul(sl, .8)] * 2 + [sl] * 2)
        G = tuple(u * s for u in U); g0 = comb(C, G, hu, V, 0, UP, 0); t = [comb(g0, V, -hv, UP, -.2, G, 0), comb(g0, V, hv, UP, -.2, G, 0), comb(g0, V, 0, UP, rise, G, 0)]; quad('stone', t, G, tuv('stone', t, V, UP), col)
        for q in (-1, 1): W = norm((V[0] * q * hv, -rise, V[2] * q * hv)); box('stone', comb(g0, V, 0, UP, rise, G, 0), W, norm(cross(G, W)) if cross(G, W)[1] > 0 else norm(cross(W, G)), G, -.1, hypot(hv, rise) + .3, -.15, .32, -.25, .22, CTR, skip='')
    return C, U, V, hu, hv


def spire(x, z, w, h, sh, col, ang=0.0, clock=False, gold=True):
    """square belfry with angle buttresses, lancets, pinnacles and an octagonal stone spire with bands and lucarnes"""
    ca, sa = cos(ang), sin(ang); o = (x, 0, z); at('h', 0, 0)
    for k in range(4):
        a = ang + k * pi / 2; N = (cos(a), 0, sin(a)); U = (-sin(a), 0, cos(a)); q = [comb(o, U, -w, UP, -.5, N, w), comb(o, U, w, UP, -.5, N, w), comb(o, U, w, UP, h, N, w), comb(o, U, -w, UP, h, N, w)]; quad('stone', q, N, tuv('stone', q, U, UP), [mul(col, .72)] * 2 + [col] * 2)
        for y in (h * .36, h * .7, h): box('stone', o, U, UP, N, -w - .22, w + .22, y - .3, y + .15, w - .2, w + .24, CTR, skip='k')
        lancet(comb(o, N, w, UP, 0, U, 0), U, N, 0, h * .74, w * .62, h * .21, k)
        if clock: rectq('atlas', o, U, UP, N, -w * .42, w * .42, h * .50, h * .50 + w * .84, w + .07, (1, 1, 1), 'clock')
        else: lancet(comb(o, N, w, UP, 0, U, 0), U, N, 0, h * .42, w * .5, h * .2, k + 1)
        for s in (-1, 1): box('stone', o, U, UP, N, s * w * .86 - w * .13, s * w * .86 + w * .13, 0, h * .7 - .3, w, w + .45, CTR, skip='ku', ch=.08)
        p = comb(o, N, w * .86, UP, h, U, w * .86); lathe('stone', [(.52, 0), (.52, 2.2), (.72, 2.3), (.72, 2.55), (.42, 2.7), (0, 6.2)], p, 4, CTR, smooth=False, a0=a, a1=a + 2 * pi)
        l = comb(o, N, w * .60, UP, h + sh * .10, U, 0); box('stone', l, U, UP, N, -.45, .45, -.2, 1.7, -1, .25, CTR, skip='ku'); rectq('atlas', l, U, UP, N, -.3, .3, .1, 1.6, .28, (1, 1, 1), 'slit')
    r = w * .93; lathe('ashlar', [(r, h), (r * .52, h + sh * .47), (.12, h + sh)], o, 8, mul(col, 1.02), smooth=False, a0=ang + pi / 8, a1=ang + pi / 8 + 2 * pi)
    for t in (.18, .38, .58, .78): rr = r * (1 - t) + .12; lathe('stone', [(rr + .02, h + sh * t - .15), (rr + .2, h + sh * t), (rr, h + sh * t + .2)], o, 8, CTR, smooth=False, a0=ang + pi / 8, a1=ang + pi / 8 + 2 * pi)
    metal([(0, -.2), (.3, 0), (.3, .4), (.08, .6), (.05, 2.2), (0, 2.4)], (x, h + sh, z), 6, GOLD)


PALE = (1.0, .95, .84)


def temple(b, col, order_h):
    ring = simplify(b['rings'][0], .8); h = b['h']; c = b['c']; at('b', *c)
    for i in range(len(ring)):
        a, d = ring[i], ring[(i + 1) % len(ring)]; L = hypot(d[0] - a[0], d[1] - a[1])
        if L < .2: continue
        U = ((d[0] - a[0]) / L, 0, (d[1] - a[1]) / L); N = (U[2], 0, -U[0]); o = (a[0], 0, a[1]); q = [(a[0], -.6, a[1]), (d[0], -.6, d[1]), (d[0], h, d[1]), (a[0], h, a[1])]; quad('ashlar', q, N, tuv('ashlar', q, U, UP), [mul(col, .50)] * 2 + [mul(col, .60)] * 2)
        box('harl', o, U, UP, N, -.6, L + .6, h - 2.4, h - .5, 0, 1.25, PALE, skip='k'); box('harl', o, U, UP, N, -.8, L + .8, h - .5, h + .15, 0, 1.6, PALE, skip='k', ch=.12); box('stone', o, U, UP, N, -.5, L + .5, -.3, 1.0, 0, 1.5, mul(PALE, .85), skip='ku')
        at('m')
        if L > 4:
            n = max(2, int(L / 3.7))
            for k in range(n): p = comb(o, U, (k + .5) * L / n, UP, 1.0, N, .55); lathe('harl', [(.95, 0), (.95, .2), (.74, .45), (.70, 4), (.58, h - 4.2), (.88, h - 3.75), (.95, h - 3.4)], p, 9, PALE, cols=[mul(PALE, .7), mul(PALE, .8), PALE, PALE, PALE, PALE, PALE], a0=atan2(U[2], U[0]) - pi - .3, a1=atan2(U[2], U[0]) + .3)
        at('b')
    C, U, V, hu, hv = pitched(ring, h + .15, min(5.4, min_rect(ring)[3] * .32), PALE, T.SLATE[0])
    return ring


if __name__ == '__main__':
    N_ = {b['n']: b for b in BLD if b['n']}; fountain()
    b = N_['The Parish Church of St Cuthbert']; at('b', *b['c']); r = walls(b, (.86, .74, .60)); C, U, V, hu, hv = pitched(r, 8, 5.4, (.86, .74, .60), T.SLATE[1]); p = comb(C, U, -(hu - 3.6), V, 0, UP, 0); spire(p[0], p[2], 3.2, 19, 17, (.90, .78, .62), atan2(U[2], U[0]), True)
    b = N_['Church of St John the Evangelist']; at('b', *b['c']); r = walls(b, (.80, .72, .64)); C, U, V, hu, hv = pitched(r, 7.4, 4.6, (.80, .72, .64), T.SLATE[0]); p = comb(C, U, -(hu - 3.2), V, 0, UP, 0); spire(p[0], p[2], 2.8, 17, 6, (.84, .76, .66), atan2(U[2], U[0]))
    b = N_['The Hub']; at('b', *b['c']); r = walls(b, (.74, .66, .58), sp=4.2, wy=3); flat('slate', [r], 15.02, mul(T.SLATE[2], .75)); pitched(r, 15.1, 8.5, (.74, .66, .58), T.SLATE[2], fit=.62, fu=.86); hx, hz = D['hub']; q = min_rect(r)[1]; spire(hx, hz, 4.5, 30, 42, (.76, .68, .60), atan2(q[1], q[0]))
    temple(N_['Royal Scottish Academy'], (.94, .82, .66), 9); temple(N_['National Gallery'], (.96, .84, .66), 9)
    b = N_['New College']; at('b', *b['c']); r = walls(b, (.78, .70, .60), sp=4.0, wy=4); at('b', *b['c']); flat('slate', [r] + [simplify(q) for q in b['rings'][1:]], 15, mul(T.SLATE[0], .8)); q = min_rect(r)
    k = min(range(len(r)), key=lambda i: r[i][1]); a = max((i for i in range(len(r))), key=lambda i: hypot(r[i][0] - r[i - 1][0], r[i][1] - r[i - 1][1])); m = ((r[a][0] + r[a - 1][0]) / 2, (r[a][1] + r[a - 1][1]) / 2); L = hypot(r[a][0] - r[a - 1][0], r[a][1] - r[a - 1][1]); e = ((r[a][0] - r[a - 1][0]) / L, (r[a][1] - r[a - 1][1]) / L); inn = (-e[1], e[0])
    for s in (-1, 1): spire(m[0] + e[0] * s * 7 + inn[0] * 3.2, m[1] + e[1] * s * 7 + inn[1] * 3.2, 2.6, 26, 5, (.80, .72, .62), atan2(e[1], e[0]), s > 0)
    save('p4')
