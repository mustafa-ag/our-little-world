# Old Town B, part 2: every building on its game footprint and height. Four families, varied per building:
#   land  Old Town tenement: rubble or coloured harl, crow-stepped gables, end stacks
#   geo   Georgian (Princes St, Rose St): ashlar, cornice + parapet, mansard with dormers
#   vic   Victorian baronial: rubble/ashlar, corner turrets, mixed roofs
#   low   low houses and outbuildings
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *
FAC = dict(facA=(2.6, 3.15, 1.0, 1.7, .17), facB=(2.6, 3.15, 1.0, 1.6, .18), facC=(3.0, 3.6, 1.15, 2.15, .2))
PLAIN = dict(facA='stone', facB='harl', facC='ashlar')
SAND = [(.98, .84, .66), (.90, .80, .68), (.98, .76, .56), (.82, .76, .70), (.88, .72, .58), (.92, .86, .76)]
HARL = [(1, .90, .70), (.98, .68, .34), (.94, .56, .46), (.60, .78, .60), (.54, .72, .86), (1, .97, .90), (.86, .44, .30), (.98, .82, .52)]
TRIM = (1.0, .93, .80); SLATE = [(.86, .90, .96), (.98, .98, 1.0), (.74, .78, .86), (.92, .84, .86)]
PAINT = [(.66, .07, .08), (.03, .25, .16), (.04, .14, .36), (.80, .42, .05), (.26, .07, .26), (.04, .28, .34), (.10, .10, .12), (.55, .10, .28), (.36, .40, .06)]
SKIPN = {'The Hub', 'The Parish Church of St Cuthbert', 'Church of St John the Evangelist', 'Royal Scottish Academy', 'National Gallery', 'New College'}   # p4 landmarks
ST = dict(shop=0, door=0, win=0, party=0)


def zone(b):
    x, z = b['c']
    if 140 < x < 400 and -120 < z < 75: return 'OT'
    if -80 < x < 270 and 120 < z < 290: return 'OT'
    if z < -215: return 'NT'
    return 'VIC'


def crowstep(o, U, N, hv, hr, thick, col):
    """stepped gable parapet: front/back faces, treads and risers. o = middle of the wall head, U along the gable, N out"""
    n = max(3, int(round(hv / .85))); du, dy = (hv + .18) / n, hr / n
    for s in (-1, 1):
        for k in range(n):
            u0, u1 = k * du, (k + 1) * du; y1 = hr - k * dy + .42; y0 = y1 - dy - .55
            a, b = (u0, u1) if s > 0 else (-u1, -u0)
            box('stone', o, U, UP, N, a, b, y0, y1, -thick, .12, col, skip='u' + ('l' if s > 0 else 'r'))


def chimney(o, U, N, w, t, y0, y1, col, n, lay='m'):
    at('b'); box('stone', o, U, UP, N, -w / 2, w / 2, y0, y1, -t / 2, t / 2, col, skip='ut')
    box('stone', o, U, UP, N, -w / 2 - .1, w / 2 + .1, y1 - .02, y1 + .2, -t / 2 - .1, t / 2 + .1, TRIM, skip='')
    at('m')
    for k in range(n):
        p = comb(o, U, (k - (n - 1) / 2) * w / n, UP, y1 + .2, N, 0); c = [(.80, .36, .18), (.86, .62, .40), (.70, .28, .16)][(k + int(w * 7)) % 3]
        INST['pot'].append([round(p[0], 2), round(p[1], 2), round(p[2], 2), (k + int(w * 7)) % 3])


def window(o, U, N, x, y, w, h, t, tex, col, flat_=False):
    """real dressings over a painted window. Only the numbers are stored: the game builds the stone ring, sill and pane
    of the squares near her (otbCell in edinburghb_v20.js), which keeps the download small"""
    ST['win'] += 1; p = comb(o, U, x, UP, y, N, 0); ti = int(tex[1:]) + (10 if tex[0] == 'g' else 0)
    WIN.append([round(p[0], 2), round(p[1], 2), round(p[2], 2), round(atan2(-U[2], U[0]), 3), round(w, 2), round(h, 2), ti, round(col[0], 2)])


def flowerbox(o, U, N, x, y, w, rnd):
    p = comb(o, U, x, UP, y, N, 0); INST['fbox%s' % 'abc'[rnd.randrange(3)]].append([round(p[0], 2), round(p[1], 2), round(p[2], 2), round(atan2(-U[2], U[0]), 3), round(w, 2), 1, 1])


def lantern(o, U, N, x, y):
    p = comb(o, U, x, UP, y, N, 0); INST['lantern'].append([round(p[0], 2), round(p[1], 2), round(p[2], 2), round(atan2(-U[2], U[0]), 3), 1, 1, 1]); LANT.append([round(v, 2) for v in comb(p, N, .5, UP, 0, U, 0)])


LANT, WIN, QUO = [], [], []; INST = {k: [] for k in ('awna', 'awnb', 'awnc', 'awnd', 'pot', 'fboxa', 'fboxb', 'fboxc', 'lantern')}


def awning(o, U, N, x0, x1, y, c):
    """awnings are 1.7 m striped modules side by side (prototypes P_awna..d in p5)"""
    n = max(1, round((x1 - x0) / 1.7)); w = (x1 - x0) / n
    for k in range(n): p = comb(o, U, x0 + (k + .5) * w, UP, y, N, 0); INST['awn' + 'abcd'[c]].append([round(p[0], 2), round(p[1], 2), round(p[2], 2), round(atan2(-U[2], U[0]), 3), round(w / 1.7, 2), 1, 1])


SIGNS = []


def shop(o, U, N, L, rnd, wallc):
    """timber shopfront: stall riser, windows with goods, door, fascia with the name; pilasters, cornice, awning near her"""
    ST['shop'] += 1; col = rnd.choice(PAINT); W = min(L - .5, 9.5); x0 = (L - W) / 2; x1 = x0 + W; h = 3.62; at('m')
    box('atlas', o, U, UP, N, x0, x1, 0, h, 0, .10, col, skip='ku', tex='p_paint')
    box('atlas', o, U, UP, N, x0 - .06, x1 + .06, 2.88, h, .1, .30, col, skip='k', tex='p_paint', ch=.03)
    sign = rnd.randrange(12); px = comb(o, U, L / 2, UP, 0, N, 0)            # goods follow the name; the same name never twice within 70 m
    near = [n for a, b, n in SIGNS if hypot(a - px[0], b - px[2]) < 70]; sign = min(range(12), key=lambda q: (near.count((sign + q) % 12), q)) + sign; sign %= 12; SIGNS.append((px[0], px[2], sign))
    sw = min(3.3, W - .5); mx = (x0 + x1) / 2
    rectq('atlas', o, U, UP, N, mx - sw / 2, mx + sw / 2, 2.93, 2.93 + .62 * sw / 3.3, .312, (1, 1, 1), 'n%d' % sign)
    nb = max(1, int(round((W - 1.5) / 2.3))); dw = 1.12; bw = (W - .3 - dw - .2) / nb; dn = rnd.randint(0, nb); x = x0 + .15; goods = rnd.randrange(8); edges = [x0 + .06]
    for k in range(nb + 1):
        if k == dn:
            rectq('atlas', o, U, UP, N, x + .05, x + .05 + dw, .02, 2.84, .125, (1, 1, 1), 'd%d' % rnd.randrange(7)); x += dw + .2; edges.append(x - .05)
        if k < nb:
            rectq('atlas', o, U, UP, N, x + .1, x + bw - .1, .62, 2.80, .125, (1, 1, 1), 's%d' % (sign * 2 + (goods + k) % 2)); box('atlas', o, U, UP, N, x + .02, x + bw - .02, .0, .56, .1, .24, mul(col, .8), skip='ku', tex='p_paint')
            x += bw; edges.append(x)
    at('d')
    for e in edges[:-1] + [x1 - .06]: box('atlas', o, U, UP, N, e - .11, e + .11, 0, 2.95, .1, .26, mul(col, 1.15), skip='kut', tex='p_paint', ch=.025)
    box('stone', o, U, UP, N, x0 - .16, x1 + .16, h, h + .2, 0, .46, TRIM, skip='k', ch=.04)
    if rnd.random() < .62: awning(o, U, N, x0 + .1, x1 - .1, 2.86, rnd.randrange(4))
    lantern(o, U, N, x0 - .12 if x0 > .2 else x0 + .1, 3.75)


def front_door(o, U, N, x, rnd, col):
    ST['door'] += 1; at('m')
    if rnd.random() < .3:                                            # a close: the vaulted passage through the building
        box('stone', o, U, UP, N, x - 1.2, x + 1.2, 0, 3.05, 0, .10, col, skip='kuf'); rectq('atlas', o, U, UP, N, x - 1.2, x + 1.2, 0, 3.05, .10, (1, 1, 1), 'c%d' % rnd.randrange(2)); at('d'); lantern(o, U, N, x + 1.35, 2.7); return
    box('stone', o, U, UP, N, x - .95, x + .95, 0, 3.12, 0, .10, TRIM, skip='ku'); rectq('atlas', o, U, UP, N, x - .62, x + .62, .14, 2.9, .115, (1, 1, 1), 'd%d' % rnd.randrange(7))
    at('d')
    for s in (-1, 1): box('stone', o, U, UP, N, x + s * .80 - .17, x + s * .80 + .17, 0, 2.95, .1, .26, TRIM, skip='ku', ch=.03)
    box('stone', o, U, UP, N, x - 1.12, x + 1.12, 2.93, 3.24, 0, .42, TRIM, skip='k', ch=.04)
    box('stone', o, U, UP, N, x - .9, x + .9, -.05, .14, 0, .62, (.9, .85, .76), skip='ku', ch=.02); lantern(o, U, N, x + 1.3, 2.35)


def cornice(o, U, N, L, y, out=.32, h=.42, e=.3, col=TRIM):
    box('stone', o, U, UP, N, -e, L + e, y - h, y, 0, out, col, skip='k', ch=.0); box('stone', o, U, UP, N, -e * .5, L + e * .5, y - h - .2, y - h, 0, out * .5, col, skip='kt')


def turret(x, z, y0, y1, r, col, seed):
    """corner bartizan: corbel, drum, slit windows, conical slate cap with a ball"""
    at('m'); w = PLAIN['facA']
    lathe(w, [(.12, y0 - 1.6), (r * .55, y0 - .8), (r, y0), (r, y1)], (x, 0, z), 10, col); lathe('stone', [(r + .02, y1 - .25), (r + .18, y1 - .1), (r + .18, y1 + .08), (r * .6, y1 + .1)], (x, 0, z), 10, TRIM)
    lathe('slate', [(r + .26, y1 + .02), (r * .55, y1 + r * 1.5), (0, y1 + r * 2.9)], (x, 0, z), 10, SLATE[seed % 4]); lathe('atlas', [(0, -.1), (.12, .05), (.12, .2), (.03, .3), (0, .9)], (x, y1 + r * 2.9, z), 5, (.75, .50, .12), 'p_gold')


def building(k):
    b = BLD[k]
    if b['n'] in SKIPN or b['inC']: return
    rnd = random.Random(b['i'] * 7919 + 13); z = zone(b); h, y0 = b['h'], b['y0']; cx, cz = b['c']; at('b', cx, cz)
    ring = simplify(b['rings'][0]); rings = [ring] + [simplify(r) for r in b['rings'][1:]]; rect = min_rect(ring); A = area2(ring); ratio = A / max(1e-6, rect[4])
    fac = {'OT': rnd.choice(['facA', 'facB', 'facB', 'facA']), 'NT': rnd.choice(['facC', 'facC', 'facC', 'facB']), 'VIC': rnd.choice(['facA', 'facC', 'facA', 'facB'])}[z]
    wc = rnd.choice(HARL if fac == 'facB' else SAND); wc = mul(wc, rnd.uniform(.9, 1.02)); BW, FH, ww, wh, dr = FAC[fac]; plain = PLAIN[fac]; sl = rnd.choice(SLATE)
    gable = len(rings) == 1 and ratio > .86 and 2.0 < rect[3] < 9.5 and h < 30 and (z != 'NT' or h < 10); crow = gable and h > 9 and (z == 'OT' or rnd.random() < .45)
    ns = max(1, int(round(h / FH))); sy = h / (ns * FH); yb = y0 - .6; edges = []; shops = z in ('OT', 'NT') or rnd.random() < .25; door = False
    for ri, r in enumerate(rings):
        n = len(r)
        for i in range(n):
            a, c = r[i], r[(i + 1) % n]; L = hypot(c[0] - a[0], c[1] - a[1])
            if L < .05: continue
            U = ((c[0] - a[0]) / L, 0, (c[1] - a[1]) / L); N = (U[2], 0, -U[0]); o = (a[0], y0, a[1])
            nb = [bld_at(a[0] + U[0] * L * f + N[0] * .7, a[1] + U[2] * L * f + N[2] * .7, k) for f in (.12, .5, .88)]
            party = nb[1] >= 0; ends = [bld_at(a[0] + U[0] * u + N[0] * .4, a[1] + U[2] * u + N[2] * .4, k) for u in (min(.25, L / 8), L - min(.25, L / 8))]   # a wall that sticks out past its neighbour is built whole
            lowest = min([BLD[q]['h'] + BLD[q]['y0'] if q >= 0 else -9 for q in nb + ends])
            street = not party and ri == 0 and near_street((a[0] + c[0]) / 2 + N[0] * 2, (a[1] + c[1]) / 2 + N[2] * 2)
            edges.append(dict(o=o, U=U, N=N, L=L, party=party, street=street, a=a, c=c)); at('b')
            if lowest >= y0 + h - .4: ST['party'] += 1; continue
            y1 = 0.0 if lowest < 0 else max(0, lowest - 1.0 - y0); cb, ct = mul(wc, .74 if y1 <= 0 else .86), mul(wc, 1.05); e = edges[-1]
            P = lambda q0, q1: [(a[0], y0 + q0, a[1]), (c[0], y0 + q0, c[1]), (c[0], y0 + q1, c[1]), (a[0], y0 + q1, a[1])]
            if party or L < 2.1:
                quad(plain, P(min(y1, 0) - (.6 if y1 <= 0 else 0) if y1 <= 0 else y1, h), N, tuv(plain, P(y1 - .6 if y1 <= 0 else y1, h), U, UP), [cb, cb, ct, ct]); continue
            nbay = max(1, int(round(L / BW))); u0, v0 = rnd.randrange(16) / 4, rnd.randrange(16) / 4
            quad(fac, P(0, h), N, [(u0, v0), (u0 + nbay / 4, v0), (u0 + nbay / 4, v0 + ns / 4), (u0, v0 + ns / 4)], [cb, cb, ct, ct])
            quad('stone', P(-.6, 0), N, tuv('stone', P(-.6, 0), U, UP), mul(TRIM, .6)); e['fac'] = (nbay, u0, v0); sx = L / (nbay * BW)
            at('m'); box('stone', o, U, UP, N, 0, L, -.3, .5, 0, .09, (.70, .64, .56), skip='kulr')                      # plinth
            shopd = shops and street and L > 4.2 and h > 6.5 and rnd.random() < .85; dbay = -1
            if shopd: shop(o, U, N, L, rnd, wc)
            elif street and not door and L > 3.4: dbay = nbay // 2; front_door(o, U, N, (dbay + .5) * L / nbay, rnd, wc); door = True
            if street:                                                                                                  # real windows near her
                at('d')
                for j in range(ns):
                    if j == 0 and shopd: continue
                    if j * FH * sy > 9.5: break                                                                          # above that the painted ones do
                    for q in range(nbay):
                        if j == 0 and q == dbay: continue
                        X, Y = (q + .5) * L / nbay, (j * FH + 1.0) * sy; W_, H_ = ww * sx, wh * sy
                        window(o, U, N, X, Y, W_, H_, dr, ('g%d' % rnd.randrange(4)) if fac == 'facC' else 'w%d' % rnd.randrange(10), mul(TRIM, rnd.uniform(.86, 1)))
                        if j in (1, 2) and rnd.random() < .22: flowerbox(o, U, N, X, Y + .02, W_ + .1, rnd)
    ex = [e for e in edges if not e['party'] and e['L'] > 1]
    # quoins on the street corners
    at('d'); R0 = rings[0]; E0 = [e for e in edges if e['a'] in R0]
    for i in range(len(E0)):
        p, q = E0[i - 1], E0[i]
        if p['party'] or q['party'] or not (p['street'] or q['street']) or p['c'] != q['a'] or cross(p['U'], q['U'])[1] > -.5: continue
        QUO.append([round(q['a'][0], 2), y0, round(q['a'][1], 2), round(atan2(-p['U'][2], p['U'][0]), 3), round(atan2(-q['U'][2], q['U'][0]), 3), round(min(h - .5, 11), 2)])
    top = y0 + h
    if gable:
        (gx, gz), (ux, uz), hu, hv, _ = rect; U = (ux, 0, uz); V = (-uz, 0, ux); C = (gx, top, gz); hr = min(hv * .95, 7.0); oh = .35; ou = 0 if crow else .25
        n1 = norm((V[0] * hr, hv, V[2] * hr)); at('b')
        for s in (-1, 1):
            VV = tuple(v * s for v in V); ev, rd = (hv + oh), hr + .16; ey = -oh * hr / hv + .16; W = norm((-VV[0] * hv, hr, -VV[2] * hv)); nn = norm((VV[0] * hr, hv, VV[2] * hr))
            P = [comb(C, U, -hu - ou, VV, ev, UP, ey), comb(C, U, hu + ou, VV, ev, UP, ey), comb(C, U, hu + ou, VV, 0, UP, rd), comb(C, U, -hu - ou, VV, 0, UP, rd)]
            quad('slate', P, nn, tuv('slate', P, U, W), [mul(sl, .82)] * 2 + [sl] * 2)
            P2 = [P[0], P[1], add(P[1], UP, -.2), add(P[0], UP, -.2)]; quad('slate', P2, VV, tuv('slate', P2, U, UP), mul(sl, .5))
            G = tuple(u * s for u in U); g0 = comb(C, G, hu, V, 0, UP, 0); T = [comb(g0, V, -hv, UP, 0, G, 0), comb(g0, V, hv, UP, 0, G, 0), comb(g0, V, 0, UP, hr, G, 0)]; quad(plain, T, G, tuv(plain, T, V, UP), mul(wc, 1.05))
            if crow: at('m'); crowstep(g0, V, G, hv, hr, .42, mul(TRIM, .95)); at('b')
            else:
                P3 = [comb(g0, V, -hv - oh, UP, ey - .2, G, ou), comb(g0, V, 0, UP, hr - .04, G, ou), comb(g0, V, 0, UP, rd, G, ou), comb(g0, V, -hv - oh, UP, ey, G, ou)]; P4 = [comb(g0, V, hv + oh, UP, ey - .2, G, ou), comb(g0, V, 0, UP, hr - .04, G, ou), comb(g0, V, 0, UP, rd, G, ou), comb(g0, V, hv + oh, UP, ey, G, ou)]
                quad('stone', P3, G, tuv('stone', P3, V, UP), TRIM); quad('stone', P4, G, tuv('stone', P4, V, UP), TRIM)
            if h > 6 and (s > 0 or rnd.random() < .7): cw = min(2.2, hv * .7); chimney(comb(g0, G, -.55, UP, 0, V, 0), V, G, cw, .95, hr - cw * hr / hv * .5 - .3, hr + 1.35, mul(wc, .95), 4 if cw > 1.5 else 3); at('b')
        if h > 6:
            at('m')
            for e in ex:                                                                                                # wall-head dormers on the long street side
                if e['street'] and abs(dot(e['U'], U)) > .9 and e['L'] > 4 and hr > 2.4 and rnd.random() < .8:
                    nd = max(1, int(e['L'] / 4.2))
                    for j in range(nd): dormer(e, (j + .5) * e['L'] / nd, h, hr / hv, wc, sl, rnd)
    else:
        at('b'); done = False
        if len(rings) == 1:
            for d, rise in ((2.4, 3.0), (1.6, 2.2), (1.0, 1.5)):
                r2 = offset_ring(ring, d)
                if ring_ok(ring, r2, d):
                    n = len(ring)
                    for i in range(n):
                        a, c, c2, a2 = ring[i], ring[(i + 1) % n], r2[(i + 1) % n], r2[i]; P = [(a[0], top, a[1]), (c[0], top, c[1]), (c2[0], top + rise, c2[1]), (a2[0], top + rise, a2[1])]
                        L = hypot(c[0] - a[0], c[1] - a[1]) or 1; U = ((c[0] - a[0]) / L, 0, (c[1] - a[1]) / L); N = (U[2], 0, -U[0]); quad('slate', P, (N[0], .7, N[2]), tuv('slate', P, U, norm((-N[0] * d, rise, -N[2] * d))), [mul(sl, .8)] * 2 + [sl] * 2)
                    flat('slate', [r2], top + rise, mul(sl, .7)); done = rise; break
        if not done: flat('slate', rings, top + .02, mul(sl, .72)); done = 0.0
        at('m')
        for e in ex:
            cornice(e['o'], e['U'], e['N'], e['L'], h + .12)
            if e['street'] and done > 1.9 and e['L'] > 3.4:
                nd = max(1, int(e['L'] / 3.6))
                for j in range(nd): dormer(e, (j + .5) * e['L'] / nd, h, 1.25, wc, sl, rnd, inset=.35)
        pe = sorted([e for e in edges if e['party'] and e['L'] > 3.5], key=lambda e: -e['L'])[:2] or [max(edges, key=lambda e: e['L'])]
        for e in pe:
            if h < 6: break
            w = min(2.4, e['L'] * .3); chimney(comb(e['o'], e['U'], e['L'] / 2, UP, h, e['N'], -.6 if e['party'] else -min(2.6, A / 60 + 1)), e['U'], e['N'], w, .95, -.1, done + 1.5, mul(wc, .95), 4 if w > 1.6 else 3)
    if z != 'NT' and h > 12 and rnd.random() < .34:                                                                    # a corner turret
        for i in range(len(E0)):
            p, q = E0[i - 1], E0[i]
            if p['party'] or q['party'] or not (p['street'] and q['street']) or p['c'] != q['a'] or cross(p['U'], q['U'])[1] > -.7: continue
            turret(q['a'][0], q['a'][1], top - 3.0, top + 1.0, 1.15, mul(wc, 1.02), b['i']); break


def dormer(e, x, h, slope, wc, sl, rnd, inset=.0):
    """stone dormer: window front, cheeks, a little pitched slate roof with a triangular head"""
    o, U, N = add(e['o'], UP, h), e['U'], e['N']; w = .82; y0, y1 = .12, 2.0; d = 2.0 / slope + .3; n0 = -inset + .06
    F = [comb(o, U, x - w, UP, y0, N, n0), comb(o, U, x + w, UP, y0, N, n0), comb(o, U, x + w, UP, y1, N, n0), comb(o, U, x, UP, y1 + .85, N, n0), comb(o, U, x - w, UP, y1, N, n0)]
    quad('stone', F, N, tuv('stone', F, U, UP), TRIM); rectq('atlas', o, U, UP, N, x - .5, x + .5, y0 + .22, y1 - .02, n0 + .03, (1, 1, 1), 'w%d' % rnd.randrange(10))
    for s in (-1, 1):
        S = tuple(v * s for v in U); q = [comb(o, U, x + s * w, UP, y0, N, n0), comb(o, U, x + s * w, UP, y1, N, n0), comb(o, U, x + s * w, UP, y1, N, n0 - d)]; quad('slate', q, S, tuv('slate', q, N, UP), mul(sl, .8))
        r = [comb(o, U, x + s * (w + .16), UP, y1 - .12, N, n0 + .16), comb(o, U, x, UP, y1 + 1.0, N, n0 + .16), comb(o, U, x, UP, y1 + 1.0, N, n0 - d - .7), comb(o, U, x + s * (w + .16), UP, y1 - .12, N, n0 - d)]
        quad('slate', r, (S[0] * .8, .8, S[2] * .8), tuv('slate', r, N, norm((-S[0] * .5, .8, -S[2] * .5))), sl)


if __name__ == '__main__':
    for k in range(len(BLD)): building(k)
    save('p2'); json.dump(LANT, open(HERE + '/cache/lanterns.json', 'w')); json.dump(dict(win=WIN, quo=QUO, inst=INST), open(HERE + '/cache/gen.json', 'w')); print(ST, 'lanterns', len(LANT), 'quoins', len(QUO), {k: len(v) for k, v in INST.items()})
