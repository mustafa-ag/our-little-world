# Downtown B, phase 6: the Burj Khalifa (full and far version), from the game's own recipe. Local frame at its centre.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p5_lib.py')).read(), L)
TIL = L['TILES']; TIL['dtB_burjglass'] = ('burjglass', 6.2, 8.6); L['TROUGH']['dtB_burjglass'] = .14
L['FACT'].update({'dtB_burjsilver': ((.80, .83, .87), .30, .35, {}), 'dtB_burjled': ((.80, .91, 1.0), .4, 0, {'emit': 1.6}), 'dtB_burjplant': ((.16, .20, .25), .45, .5, {}),
                  'dtB_beacon': ((1.0, .05, .03), .4, 0, {'emit': 5.0})})
L['MATS5'] += ['dtB_burjglass', 'dtB_burjsilver', 'dtB_burjled', 'dtB_burjplant', 'dtB_beacon', 'dtB_lobby']
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
GLS, SIL, LED, PLT = 'dtB_burjglass', 'dtB_burjsilver', 'dtB_burjled', 'dtB_burjplant'
BX, BZ = DATA['burj']; NT, TH_ = 27, 21.5; ARM = [math.pi / 2 + i * 2 * math.pi / 3 for i in range(3)]; K3 = 2 / math.sqrt(3); W0 = ((0, 0), (1, 0), (0, 1))
c = coll('dtB_burj'); clear(c)
TIER = []; ln = [60.0] * 3
for k in range(NT):
    f = k * TH_ / 600; w, rc = 32 - 11 * f, 18 - 8 * f
    if k >= 3: ln[k % 3] = max(0, ln[k % 3] - 6.4)
    TIER.append((w / 2, rc, [min(l, 58.3) if l > rc + 3 else 0 for l in ln]))
def ring(k, d, seg):
    """Outline of tier k grown by d: list of (x, z, u, smooth-group); the same point count for every d."""
    r, rc, ls = TIER[k]; P = []; R_ = r + d
    def rho(l):                                                       # how far a wing reaches along the bisector between two arms
        if not l: return rc + d
        cc = l - r; return R_ * K3 if cc >= R_ * K3 / 2 else cc / 2 + math.sqrt(R_ * R_ - .75 * cc * cc)
    for i, (a, l) in enumerate(zip(ARM, ls)):
        ca, sa = math.cos(a), math.sin(a); T_ = lambda s, q: (ca * s - sa * q, sa * s + ca * q)     # s along the arm, q sideways
        nd = max(rho(ls[i - 1]), rho(l), rc + d); P.append((*T_(nd * .5, -nd * math.sqrt(3) / 2), nd * .5))      # the notch towards the previous arm
        if l:
            cc = l - r; t0 = math.pi / 2 if cc >= R_ * K3 / 2 else math.atan2(rho(l) * math.sqrt(3) / 2, rho(l) / 2 - cc) * .97
            for j in range(seg + 1): t = -t0 + 2 * t0 * j / seg; P.append((*T_(cc + R_ * math.cos(t), R_ * math.sin(t)), cc + r * t0 * 2 * j / seg))
        else: P.append((*T_(rc + d, 0), rc))
    return P
def strip(b, R0, y0, R1, y1, m, smooth=False, uv=False):
    n = len(R0)
    for i in range(n):
        p, q, P, Q = R0[i], R0[(i + 1) % n], R1[i], R1[(i + 1) % n]; dx, dz = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dz)
        # outward normal of the counter-clockwise (x, z) outline is (dz, -dx); a sloped strip also looks up or down
        run = ((p[0] - P[0]) * dz - (p[1] - P[1]) * dx) / l
        u0 = p[2] if uv else 0; b.face(W0, [(p[0], p[1], y0), (q[0], q[1], y0), (Q[0], Q[1], y1), (P[0], P[1], y1)], m, (dz / l * (y1 - y0) if y1 > y0 else 0, -dx / l * (y1 - y0) if y1 > y0 else 0, run if abs(run) > 1e-6 else 0),
            uv=[(u0 / 6.2, y0 / 8.6), ((u0 + l) / 6.2, y0 / 8.6), ((u0 + l) / 6.2, y1 / 8.6), (u0 / 6.2, y1 / 8.6)] if uv else None, smooth=smooth)
def flat(b, R, y, m, up=1):
    for t in geometry.tessellate_polygon([[Vector((p[0], p[1], 0)) for p in R]]): b.face(W0, [(R[i][0], R[i][1], y) for i in t], m, (0, 0, up))
def fin(b, x, z, nx, nz, y0, y1, w=.9, out=.6):
    """A tall silver fin: front and two sides; (nx, nz) points outward."""
    tx, tz = -nz, nx; h = w / 2; A = [(x - tx * h - nx * .1, z - tz * h - nz * .1), (x - tx * h * .6 + nx * out, z - tz * h * .6 + nz * out), (x + tx * h * .6 + nx * out, z + tz * h * .6 + nz * out), (x + tx * h - nx * .1, z + tz * h - nz * .1)]
    for (p, q), w_ in zip(zip(A, A[1:]), ((-tx, -tz, 0), (nx, nz, 0), (tx, tz, 0))): b.face(W0, [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], SIL, w_)
def tower(far):
    b = B5(); seg = 4 if far else 8
    for k in range(NT):
        y0, y1 = k * TH_, (k + 1) * TH_; r, rc, ls = TIER[k]; R = ring(k, 0, seg); led = k % 3 == 2; base = 7.4 if k == 0 and not far else y0
        ledge = y1 - 1.5; top = y1 - 1.0
        if k in (6, 13, 20):                                          # plant floor: a dark louvred belt under the ledge
            belt = ledge - 5.2; strip(b, R, y0, R, belt, GLS, True, True); B_ = ring(k, -.35, seg)
            if far: strip(b, R, belt, R, ledge, PLT, True)
            else: strip(b, B_, belt, B_, ledge, PLT, True); strip(b, R, belt, B_, belt + .0001, SIL)
        else: strip(b, R, base, R, ledge, GLS, True, True)
        if far: O = ring(k, .9, seg); strip(b, R, ledge, O, ledge + .5, SIL); strip(b, O, ledge + .5, O, y1, LED if led else SIL); flat(b, O, y1, SIL)
        else:                                                         # chamfered ledge with a light line
            O, I = ring(k, .8, seg), ring(k, .55, seg); strip(b, R, ledge, O, ledge + .35, SIL); strip(b, O, ledge + .35, O, y1 - .25, LED if led else SIL); strip(b, O, y1 - .25, I, y1, SIL); flat(b, I, y1, SIL)
            for a, l in zip(ARM, ls):                                 # fins, lined up through the whole tower
                ca, sa = math.cos(a), math.sin(a); X = lambda s, q: (ca * s - sa * q, sa * s + ca * q)
                if not l: fin(b, *X(rc, 0), ca, sa, y0, ledge + .1); continue
                s = 6.4
                while s < l - r - 1:
                    if s > r * K3 * .5 + 1.2:
                        for sg in (-1, 1): fin(b, *X(s, sg * r), -sa * sg, ca * sg, base if k else 7.4, ledge + .1)
                    s += 6.4
                for j in (0, 2, 4, 6, 8): t = -math.pi / 2 + math.pi * j / 8; n = X(math.cos(t), math.sin(t)); fin(b, *X(l - r + r * math.cos(t), r * math.sin(t)), *n, base if k else 7.4, ledge + .1)
    # drums and spire
    top = NT * TH_; sg = 8 if far else 14; h = lambda prof, m, sm=True: b.lathe(W0, 0, 0, prof, m, seg=sg, smooth=sm)
    def drum(r0, r1, y0, hh, n):
        rr = lambda y: r0 + (r1 - r0) * (y - y0) / hh
        for j in range(sg):                                          # glass with real pane sizes
            a0, a1 = 2 * math.pi * j / sg, 2 * math.pi * (j + 1) / sg; q = [(r0 * math.cos(a0), r0 * math.sin(a0), y0), (r0 * math.cos(a1), r0 * math.sin(a1), y0), (r1 * math.cos(a1), r1 * math.sin(a1), y0 + hh), (r1 * math.cos(a0), r1 * math.sin(a0), y0 + hh)]
            pu = max(1, round(2 * math.pi * r0 / sg / 1.55)) * 1.55; b.face(W0, q, GLS, (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0), uv=[(j * pu / 6.2, y0 / 8.6), ((j + 1) * pu / 6.2, y0 / 8.6), ((j + 1) * pu / 6.2, (y0 + hh) / 8.6), (j * pu / 6.2, (y0 + hh) / 8.6)], smooth=True)
        for i in range(1, n + 1):
            y = y0 + hh * i / n; q = rr(y); m = LED if i == n else SIL
            if far: h([(q, y - 1.4), (q + .7, y - 1.1), (q + .7, y), (0, y)], m, False)
            else: b.lathe(W0, 0, 0, [(q, y - 1.5), (q + .7, y - 1.15), (q + .7, y - .25), (q + .45, y), (0 if i == n else q, y)], SIL, seg=sg, smooth=False, mats=[SIL, m, SIL, SIL])
        if not far:
            for j in range(0, sg, 2): a = 2 * math.pi * j / sg; nx, nz = math.cos(a), math.sin(a); fin(b, r1 * nx, r1 * nz, nx, nz, y0, y0 + hh - 1.4, out=.6 + r0 - r1)
    drum(10, 9, top, 22, 2); drum(8.5, 7, top + 22, 26, 2); drum(6.5, 5.5, top + 48, 22, 2)
    ys = top + 70; sp = lambda y: 4.6 + (.35 - 4.6) * ((y - ys) / (828 - ys)) ** .85
    if far: h([(sp(y), y) for y in (ys, ys + 50, ys + 110, 826)] + [(0, 828)], SIL)
    else:
        Y = ys; i = 0
        while Y < 800:                                                # tapering steel tube with collars
            y2 = min(826, Y + 18); r0, r1 = sp(Y), sp(y2); h([(r0, Y), (r1, y2)], SIL); h([(r1, y2 - 1.0), (r1 + .35, y2 - .75), (r1 + .35, y2 + .15), (r1, y2 + .4)], LED if i % 3 == 2 else SIL, False); Y = y2; i += 1
        h([(sp(Y), Y), (.35, 827), (0, 828)], SIL)
        for a, yt, rp in zip(ARM, (ys + 64, ys + 44, ys + 26), (1.5, 1.6, 1.7)):      # three stepped pipes hugging the spire's foot
            q = 3.7; b.lathe(W0, q * math.cos(a), q * math.sin(a), [(rp, ys), (rp * .9, yt - 2), (rp * .5, yt), (0, yt + .4)], SIL, seg=8)
            for y in (ys + 12, yt - 4): b.lathe(W0, q * math.cos(a), q * math.sin(a), [(rp, y), (rp + .25, y + .2), (rp + .25, y + .9), (rp * .9, y + 1.1)], SIL, seg=8, smooth=False)
    b.lathe(W0, 0, 0, [(0, 827.6), (.8, 828.2), (.8, 829), (0, 829.8)], 'dtB_beacon', seg=6)
    if not far: lobby(b)
    return b
def lobby(b):
    """Ground storey: clear lobby glass set back under the fins' line, round columns, and a swept canopy round each wing end."""
    R, I = ring(0, 0, 8), ring(0, -1.6, 8); strip(b, I, .0, I, 7.0, 'dtB_lobby', True); strip(b, I, 7.0, R, 7.02, SIL); strip(b, R, 7.0, R, 7.4, SIL)
    flat_ = ring(0, 0, 8); n = len(R)
    for i in range(n):                                                # stone floor under the overhang, glass mullions
        p, q, P, Q = R[i], R[(i + 1) % n], I[i], I[(i + 1) % n]; b.face(W0, [(p[0], p[1], 0), (q[0], q[1], 0), (Q[0], Q[1], 0), (P[0], P[1], 0)], MB, (0, 0, 1))
        l = math.dist(P[:2], Q[:2]); dx, dz = (Q[0] - P[0]) / l, (Q[1] - P[1]) / l; m = max(1, round(l / 3.1)); fr = ((P[0], P[1]), (dx, dz), (-dz, dx))
        for j in range(m): b.box(fr, j * l / m - .09, j * l / m + .09, -.16, 0, 0, 7.0, PLT, skip='kbt')
        b.box(fr, 0, l, -.14, 0, 3.1, 3.3, PLT, skip='klr'); b.box(fr, 0, l, -.10, 0, 0, .35, SIL, skip='kblr')
    for a in ARM:
        ca, sa = math.cos(a), math.sin(a); X = lambda s, q: (ca * s - sa * q, sa * s + ca * q); r, _, ls = TIER[0]; l = ls[0]
        for s, q in [(l - r + (r - .5) * math.cos(t), (r - .5) * math.sin(t)) for t in [-math.pi / 2 + math.pi * j / 8 for j in range(9)]] + [(s_, sg * (r - .5)) for s_ in (22, 29, 36) for sg in (-1, 1)]:
            x, z = X(s, q); b.lathe(W0, x, z, [(.48, 0), (.48, .3), (.34, .45), (.34, 6.4), (.5, 7.0)], SIL, seg=8)
        N = 10; A = [(-math.pi / 2 + math.pi * j / N) for j in range(N + 1)]                     # canopy 5.2-5.9 m up
        def arc(rad, y): return [(*X(l - r + rad * math.cos(t), rad * math.sin(t)), y) for t in A]
        prof = [(r - .9, 5.2), (r + 3.2, 5.45), (r + 3.6, 5.62), (r + 3.6, 5.85), (r + 3.3, 5.98), (r - .9, 6.2)]; ms = [SIL, SIL, LED, SIL, SIL]
        for (r0, y0), (r1, y1), m in zip(prof, prof[1:], ms):
            P, Q = arc(r0, y0), arc(r1, y1)
            for j in range(N):
                t = (A[j] + A[j + 1]) / 2; n = X(math.cos(t), math.sin(t)); dr, dy = r1 - r0, y1 - y0; b.face(W0, [P[j], P[j + 1], Q[j + 1], Q[j]], m, (n[0] * dy, n[1] * dy, -dr))
        for t, sg in ((A[0], -1), (A[-1], 1)): n = X(0, 0); b.face(W0, [(*X(l - r + rr * math.cos(t), rr * math.sin(t)), y) for rr, y in prof], SIL, (-ca, -sa, 0))
res = {}
for nm, far in (('dtB_burj', False), ('dtB_burj_lod1', True)):
    o = tower(far).done(nm, c); o.location = G(BX, 0, BZ); res[nm] = tris([o])
o.hide_render = True; bpy.context.view_layer.update()
result = {'tris': res, 'tiers': [[round(r, 1), [round(x) for x in ls]] for r, _, ls in TIER[::6]]}
