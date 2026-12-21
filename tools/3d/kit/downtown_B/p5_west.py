# Downtown B, part 5.3: the west arm: lakeside boardwalk, two ticket kiosks on the game's solids, two moored abras.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p5_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_west'); clear(c); T = {}
W0 = ((0, 0), (1, 0), (0, 1)); DK = 'dtB_deck'
# ---- boardwalk: a strip .50-4.60 inland of the shore line, from the mall side of Lake Ride to past the Fountain Boardwalk
run = min((r for r, cl in shore_runs()), key=lambda r: sum(min(math.dist(p, q) for p in [(a[0] + (b[0] - a[0]) * k / 20, a[1] + (b[1] - a[1]) * k / 20) for a, b in zip(r, r[1:]) for k in range(21)]) for q in ((-164, 51), (-176, 60), (-184, 68))))
def near(q): return min(range(len(run)), key=lambda i: math.dist(run[i], q))
S = [0]
for p, q in zip(run, run[1:]): S.append(S[-1] + math.dist(p, q))
def proj(q):
    best = (1e9, 0)
    for i in range(len(run) - 1):
        a, b = run[i], run[i + 1]; l = S[i + 1] - S[i]
        if l < 1e-6: continue
        t = max(0, min(1, ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / l / l)); best = min(best, (math.dist((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])), q), S[i] + t * l))
    return best[1]
def at(s):
    i = max(0, min(len(run) - 2, next((k for k in range(len(run) - 1) if S[k + 1] >= s), len(run) - 2))); l = S[i + 1] - S[i] or 1; t = (s - S[i]) / l; a, b = run[i], run[i + 1]
    d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), d, (-d[1], d[0])
s0, s1 = sorted((proj((-158, 46)), proj((-207, 88)))); b = B5(); Y = .05; st = sorted({s0, s1} | {s for s in S if s0 < s < s1} | {s0 + (s1 - s0) * k / 20 for k in range(21)}); st = [s for i, s in enumerate(st) if i == 0 or s - st[i - 1] > .4]
def off(s, d):                                                        # mean normal of both sides keeps the strip even at bends
    (p, _, n0), (_, _, n1) = at(max(0, s - .05)), at(s + .05); n = (n0[0] + n1[0], n0[1] + n1[1]); l = math.hypot(*n); k = d / max(.5, (n[0] * n0[0] + n[1] * n0[1]) / l); p = at(s)[0]; return (p[0] + n[0] / l * k, p[1] + n[1] / l * k)
for a, e in zip(st, st[1:]):
    for d0, d1, m in ((.50, .72, WA), (.72, 4.38, DK), (4.38, 4.60, WA)):
        q = [off(a, d0), off(e, d0), off(e, d1), off(a, d1)]; b.face(W0, [(x, z, Y) for x, z in q], m, (0, 0, 1), uv=[(d0 / 2.4, a / 2.4), (d0 / 2.4, e / 2.4), (d1 / 2.4, e / 2.4), (d1 / 2.4, a / 2.4)])
    for d, sg in ((.50, -1), (4.60, 1)):
        p, q = off(a, d), off(e, d); n = at((a + e) / 2)[2]; b.face(W0, [(p[0], p[1], 0), (q[0], q[1], 0), (q[0], q[1], Y), (p[0], p[1], Y)], WA, (n[0] * sg, n[1] * sg, 0))
for s, sg in ((st[0], -1), (st[-1], 1)):
    p, q, d = off(s, .5), off(s, 4.6), at(s)[1]; b.face(W0, [(p[0], p[1], 0), (q[0], q[1], 0), (q[0], q[1], Y), (p[0], p[1], Y)], WA, (d[0] * sg, d[1] * sg, 0))
deck_pts = [off(s, d) for s in st for d in (.5, 4.6)]
for s in (proj((-198, 80)) + k for k in (-12.4, -3.6, -2.0, 6.8)):     # mooring posts at the water's edge
    p = off(max(s0, min(s1, s)), .62); b.lathe((p, (1, 0), (0, 1)), 0, 0, [(.15, 0), (.13, .08), (.11, .42), (.17, .47), (.17, .56), (0, .62)], 'dtB_navy', seg=8)
o = b.done('dtB_boardwalk', c); T['deck'] = tris([o])
# ---- ticket kiosks: posts, counter, warm hatch, striped tent roof; inside the 2.2 m solids
def kiosk(name, R, stripe):
    if sum(R[j - 1][0] * R[j][1] - R[j][0] * R[j - 1][1] for j in range(4)) < 0: R = R[::-1]
    b = B5(); cen = (sum(p[0] for p in R) / 4, sum(p[1] for p in R) / 4); lf = proj(cen); wn = at(lf)[2]
    for j in range(4):
        A, B_ = R[j], R[(j + 1) % 4]; l = math.dist(A, B_); t = ((B_[0] - A[0]) / l, (B_[1] - A[1]) / l); n = (-t[1], t[0]); fr = (A, t, n); front = abs(n[0] * wn[0] + n[1] * wn[1]) > .7
        b.panel(fr, .05, l - .05, 0, 1.0, .07, [], stripe); b.box(fr, .05, l - .05, .03, .07, 0, .14, WA, skip='kb'); b.box(fr, .30, l - .30, .03, .07, .30, .82, 'dtB_cream', skip='k')
        if front:                                                     # open hatch with a counter, goods behind
            b.box(fr, 0, l, .0, .40, 1.0, 1.08, WA, skip=''); q = [(.1, 1.08), (l - .1, 1.08), (l - .1, 2.3), (.1, 2.3)]
            b.face(fr, [(x, .45, y) for x, y in q], SH, (0, -1, 0), uv=[((1 if j < 2 else 2) / 4 + .02 + .21 * x / l, (y - 1.0) / 2.12 + .3) for x, y in q])
        else: b.panel(fr, .05, l - .05, 1.0, 2.3, .07, [[(x + l / 2, y) for x, y in arch_pts(.5, 1.25, 1.75, 2.1, 4)]], 'dtB_cream'); b.sheet(fr, [(.1, 1.1), (l - .1, 1.1), (l - .1, 2.25), (.1, 2.25)], .14, LA)
        b.box(fr, .0, .14, .0, .14, 0, 2.3, WA, skip='b'); b.box(fr, 0, l, -.03, .12, 2.3, 2.5, WA, skip='k')
        n_ = 6; w = l + .7
        for k in range(n_):                                           # tent roof from 3 m up, scalloped hem
            x0, x1 = -.35 + w * k / n_, -.35 + w * (k + 1) / n_; m = stripe if k % 2 == 0 else 'dtB_cream'; top = lambda x: (l / 2 + (x - l / 2) * .12, l / 2 * .88, 3.75)
            b.face(fr, [(x0, -.35, 2.95), (x1, -.35, 2.95), top(x1), top(x0)], m, (0, -.5, .8)); b.face(fr, [(x0, -.35, 2.95), (x1, -.35, 2.95), ((x0 + x1) / 2, -.35, 2.68)], m, (0, -1, 0))
        b.face(fr, [(-.35, -.35, 2.94), (l + .35, -.35, 2.94), (l / 2, l / 2, 2.94)], 'dtB_cream', (0, 0, -1)); b.box(fr, .02, .12, .02, .12, 2.5, 3.0, WA, skip='tb')
    b.lathe((cen, (1, 0), (0, 1)), 0, 0, [(.22, 3.68), (.20, 3.80), (.08, 3.88), (.15, 4.02), (.04, 4.16), (0, 4.45)], GO_, seg=8); o = b.done(name, c); T[name] = tris([o])
K_ = [x['r'] for x in DATA['M'] if x['h'] == 7]; kiosk('dtB_ticket_0', [tuple(p) for p in K_[0]], 'dtB_awning_red'); kiosk('dtB_ticket_1', [tuple(p) for p in K_[1]], 'dtB_teal')
# ---- abra: lofted wooden hull (length 9 along a), thwart benches, canopy on posts. y 0 = the water
b = B5(); NS = 13; secs = []
for i in range(NS):
    u = -1 + 2 * i / (NS - 1); hb = 1.3 * (1 - abs(u) ** 2.6) ** .75 + .05; sheer = .55 + .75 * abs(u) ** 3; keel = -.38 + .34 * abs(u) ** 6; x = 4.5 * u
    secs.append([(x, 0, keel), (x, hb * .55, keel + .06), (x, hb * .88, keel + .30), (x, hb, sheer - .16), (x, hb * 1.03, sheer)])
for i in range(NS - 1):
    for j in range(4):
        for sg in (-1, 1):
            q = [secs[i][j], secs[i + 1][j], secs[i + 1][j + 1], secs[i][j + 1]]; q = [(p[0], p[1] * sg, p[2]) for p in q]; d = (0, sg * (1 if j else .2), -.1 if j else -1)
            b.face(W0, q, 'dtB_cream' if j == 3 else 'dtB_hull', d, smooth=j < 3)
    for sg in (-1, 1):                                                # gunwale cap, inner side, deck
        p, q = secs[i][4], secs[i + 1][4]; iw = lambda r: max(0, r[1] - .16)
        b.face(W0, [(p[0], p[1] * sg, p[2]), (q[0], q[1] * sg, q[2]), (q[0], iw(q) * sg, q[2]), (p[0], iw(p) * sg, p[2])], WA, (0, 0, 1))
        b.face(W0, [(p[0], iw(p) * sg, p[2]), (q[0], iw(q) * sg, q[2]), (q[0], iw(q) * sg, .12), (p[0], iw(p) * sg, .12)], 'dtB_hull', (0, -sg, 0))
        if iw(p) + iw(q) > .02: b.face(W0, [(p[0], 0, .12), (q[0], 0, .12), (q[0], iw(q) * sg, .12), (p[0], iw(p) * sg, .12)], DK, (0, 0, 1), uv=[(0, p[0] / 2.4), (0, q[0] / 2.4), (iw(q) / 2.4, q[0] / 2.4), (iw(p) / 2.4, p[0] / 2.4)])
b.box(W0, -2.4, 2.4, -.28, .28, .12, .50, 'dtB_hull', skip='b'); b.box(W0, -2.5, 2.5, -.36, .36, .50, .58, WA, skip='')       # the long middle bench
b.box(W0, -.05, 2.2, -.05, .05, .58, .95, WA, skip='b')
PX = (-2.6, 0, 2.6)
for x in PX:
    for sg in (-1, 1): b.box(W0, x - .04, x + .04, sg * 1.1 - .04, sg * 1.1 + .04, .3, 2.15, WA, skip='tb')
NC = 6; arc = [(-1.4 + 2.8 * k / NC, 2.12 + .42 * math.sin(math.pi * k / NC)) for k in range(NC + 1)]
for k in range(NC):
    (z0, y0), (z1, y1) = arc[k], arc[k + 1]; m = 'dtB_awning_red' if k % 2 == 0 else 'dtB_cream'
    b.face(W0, [(-3.0, z0, y0), (3.0, z0, y0), (3.0, z1, y1), (-3.0, z1, y1)], m, (0, y0 - y1, z1 - z0)); b.face(W0, [(-3.0, z0, y0 - .05), (3.0, z0, y0 - .05), (3.0, z1, y1 - .05), (-3.0, z1, y1 - .05)], 'dtB_cream', (0, y1 - y0, z0 - z1))
for x, w in ((-3.0, -1), (3.0, 1)): b.face(W0, [(x, z, y - .05) for z, y in arc] + [(x, z, y) for z, y in arc[::-1]], WA, (w, 0, 0))
for z, w in ((-1.4, -1), (1.4, 1)):
    for k in range(12):
        x0, x1 = -3 + .5 * k, -2.5 + .5 * k; b.face(W0, [(x0, z, 2.12), (x1, z, 2.12), ((x0 + x1) / 2, z, 1.92)], 'dtB_awning_red' if k % 2 else 'dtB_cream', (0, w, 0)); b.face(W0, [(x0, z - .01 * w, 2.12), (x1, z - .01 * w, 2.12), ((x0 + x1) / 2, z - .01 * w, 1.92)], 'dtB_cream', (0, -w, 0))
for x in (-2.8, 2.8): b.lathe(W0, x, 0, [(0, 2.0), (.09, 2.06), (.12, 2.24), (.04, 2.38)], LG, seg=6, smooth=False)
ab = b.done('dtB_abra', c); T['abra'] = tris([ab]); spots = []
for i, s in enumerate((proj((-198, 80)) - 8, proj((-198, 80)) + 2.4)):
    p, d, n = at(s); x, z = p[0] - n[0] * 2.1, p[1] - n[1] * 2.1; ob = ab if i == 0 else bpy.data.objects.new('dtB_abra_2', ab.data)
    if i: c.objects.link(ob)
    ob.location = G(x, -.75, z); ob.rotation_euler = (0, 0, math.atan2(-d[1], d[0])); spots.append([x, z, math.atan2(-d[1], d[0])])
bpy.context.view_layer.update(); inland = land_test()
json.dump({'abra': spots}, open(KIT + 'downtown_B/cache/west.json', 'w'))
lam = json.load(open(KIT + 'downtown_B/cache/furniture.json'))
result = {'tris': T, 'deck_len': round(s1 - s0, 1), 'deck_off_land': sum(not inland(*p) for p in deck_pts), 'abra_on_land': sum(inland(x + math.cos(r) * a + math.sin(r) * w, z - math.sin(r) * a + math.cos(r) * w) for x, z, r in spots for a in (-4.3, -2, 0, 2, 4.3) for w in (-1.3, 1.3)),
          'abra_spots': spots, 'kiosk_to_shore': [round(min(math.dist((sum(p[0] for p in R) / 4, sum(p[1] for p in R) / 4), q) for q in run), 1) for R in K_], 'rail_end_gap': round(min(math.dist(r[:2], sp[:2]) for r in lam['rail'] for sp in spots), 1)}
