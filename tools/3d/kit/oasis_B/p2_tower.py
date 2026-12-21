# Oasis B, part 2.2: the SO2 tower above the podium (y 7..36.7), the crown with the big letters, the roof. Local frame, placed at CR.
import os, random
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/oasis_B/lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('osB_so2'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith(('osB_tower', 'osB_crown', 'k'))]
CRM, TE, BRS, OAK, OKD, ST, WL, LED, GL_, WIN, WL2, RG = 'osB_cream', 'osB_teal', 'osB_brass', 'dtB_wood', 'osB_oakdark', 'dtB_quay', 'osB_wall', 'dtB_led', 'dtB_towerglass', 'osB_window', 'osB_windowlit', 'osB_railglass'
b = B5(); out = []; rn = random.Random(17)
def q(P, m, want, uv=None): return b.face(LOC, [(p[0], p[2], p[1]) for p in P], m, (want[0], want[2], want[1]), uv=uv)
def cb(x0, x1, z0, z1, y0, y1, m, skip='fb'): b.box(LOC, x0, x1, z0, z1, y0, y1, m, skip=skip)
def rr(x0, z0, x1, z1, r, n=3):
    P = []
    for cx, cz, a0 in ((x0 + r, z0 + r, math.pi), (x1 - r, z0 + r, 1.5 * math.pi), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, .5 * math.pi)): P += [(cx + r * math.cos(a0 + math.pi / 2 * k / n), cz + r * math.sin(a0 + math.pi / 2 * k / n)) for k in range(n + 1)]
    return P if area(P) > 0 else P[::-1]
FH, Y0, NF = 3.3, 7.0, 9; YT = Y0 + FH * NF                              # 36.7
WX, WZ, FZ = 16.4, 12.4, 11.75                                        # wall line; FZ = the recessed front wall behind the balconies
BODY = [(-WX, -WZ), (WX, -WZ), (WX, FZ), (-WX, FZ)]
# ---- side and back walls: sand render tile with its painted windows, one storey of the tile per floor (night map lines up)
th = TILES['dtB_midwall'][2]
for f in range(NF):
    y = Y0 + f * FH; j = (f * 1) % 4
    for i in range(3):                                                # back, right, left
        p, r = (BODY[3], BODY[0]) if i == 2 else (BODY[i], BODY[i + 1]); l = math.dist(p, r); n_ = round(l / 3.0); o = (f * 3 + i * 5) % 4; w = ((0, 0, -1), (1, 0, 0), (-1, 0, 0))[i]
        q([(p[0], y, p[1]), (r[0], y, r[1]), (r[0], y + FH, r[1]), (p[0], y + FH, p[1])], 'dtB_midwall', w, uv=[(o / 4, j / 4), ((o + n_) / 4, j / 4), ((o + n_) / 4, (j + 1) / 4), (o / 4, (j + 1) / 4)])
# ---- slabs: rounded plates, deep on the front where the balconies are
SL = rr(-17.15, -12.75, 17.15, 13.3, 1.7, 4)
for f in range(NF + 1):
    y = Y0 + .38 if f == 0 else Y0 + f * FH
    if f == 0: continue
    O = grow(SL, .10); strip(b, SL, y - .16, O, y - .08, CRM); strip(b, O, y - .08, O, y + .12, CRM); strip(b, O, y + .12, SL, y + .20, CRM); flat(b, SL, y + .20, CRM); I = grow(SL, -1.9); I = rr(-15.2, -12.1, 15.2, 11.6, .4, 1)
    for t in geometry.tessellate_polygon([[Vector((p[0], p[1], 0)) for p in SL]]): b.face(LOC, [(SL[i][0], SL[i][1], y - .16) for i in t], CRM, (0, 0, -1))
# corner posts of the wings
for s in (-1, 1): cb(s * 16.4 - .35, s * 16.4 + .35, 11.6, 12.5, Y0, YT, CRM, 'tb')
# ---- centre: a glass spine 6.6 m wide standing proud, teal fins each side, brass storey lines
SX, SZ = 3.3, 13.62; tg = TILES[GL_][2]
for f in range(NF):
    y = Y0 + f * FH; y0 = y + (.4 if f == 0 else .2); j = f % 4
    uv = lambda n_, o: [(o / 8, j / 4 + .14 / 4), ((o + n_) / 8, j / 4 + .14 / 4), ((o + n_) / 8, (j + 1) / 4), (o / 8, (j + 1) / 4)]
    q([(-SX, y0, SZ), (SX, y0, SZ), (SX, y + FH, SZ), (-SX, y + FH, SZ)], GL_, (0, 0, 1), uv=uv(4, (f * 3) % 8))
    for x in (-1.65, 0, 1.65): cb(x - .05, x + .05, SZ, SZ + .09, y0, y + FH, CRM, 'ftb')
    cb(-SX, SX, SZ - .1, SZ + .14, y + FH - .18, y + FH + .16, BRS if (f + 1) % 3 == 0 else CRM, 'f')
for s in (-1, 1):
    x0, x1 = sorted((s * 3.3, s * 3.95)); cb(x0, x1, 11.7, 14.15, Y0 + .38, YT + .2, TE, 'fb'); xb0, xb1 = sorted((s * 3.56, s * 3.69)); cb(xb0, xb1, 14.15, 14.20, Y0 + .6, YT, LED, 'f')
# ---- wings: 3 bays of 4.1 m each side: sliding doors behind deep balconies
def bay(x0, x1, y, f, k):
    w = x1 - x0; z = FZ; a0, a1 = x0 + .5, x1 - .5; y0, y1 = y + .24, y + 2.75; lit = rn.random() < .3
    q([(x0, y, z), (x1, y, z), (x1, y + FH, z), (x0, y + FH, z)], WL, (0, 0, 1))
    zg = z + .05; g = WL2 if lit else WIN
    for u0, u1, gm in ((a0, (a0 + a1) / 2, g), ((a0 + a1) / 2, a1, WIN if lit else g)): q([(u0, y0, zg), (u1, y0, zg), (u1, y1, zg), (u0, y1, zg)], gm, (0, 0, 1))
    cv = rn.random(); cw = (.55, .85, 1.15)[int(cv * 3)]; cm = ('dtB_awning_cream', 'osB_ochre', 'dtB_awning_cream', 'osB_blush')[(f + k) % 4]
    if cv > .25:
        for e, (u0, u1) in enumerate(((a0 + .08, a0 + .08 + cw), (a1 - .08 - cw * .7, a1 - .08))):
            if e and cv < .6: continue
            m_ = max(2, round((u1 - u0) / .28))
            for h in range(m_): u, v = u0 + (u1 - u0) * h / m_, u0 + (u1 - u0) * (h + 1) / m_; za, zb = (zg + .02, zg + .06)[::1 if h % 2 else -1]; q([(u, y0 + .06, za), (v, y0 + .06, zb), (v, y1 - .08, zb), (u, y1 - .08, za)], cm, (0, 0, 1))
    zf = z + .08
    for u in (a0, a1): cb(u - .07, u + .07, z, z + .16, y0, y1 + .07, TE, 'ftb')
    cb((a0 + a1) / 2 - .05, (a0 + a1) / 2 + .05, z, z + .13, y0, y1, TE, 'ftb'); cb(a0 - .12, a1 + .12, z, z + .18, y1, y1 + .16, TE, 'f')
    q([(a0, y0 + 2.0, zg + .07), (a1, y0 + 2.0, zg + .07), (a1, y0 + 2.07, zg + .07), (a0, y0 + 2.07, zg + .07)], TE, (0, 0, 1))
XB = [3.95, 8.1, 12.25, 16.05]
for f in range(NF):
    y = Y0 + f * FH; ys = y + (.38 if f == 0 else .20)
    for s in (-1, 1):
        for k in range(3):
            x0, x1 = sorted((s * XB[k], s * XB[k + 1])); bay(x0, x1, y, f, k + (s > 0) * 3)
        for k in (1, 2): cb(s * XB[k] - .11, s * XB[k] + .11, FZ, 13.0, ys, y + FH - .16, CRM, 'ftb')
        # rail: solid cream upstand with a planter on alternate bays, glass on the others, brass handrail round the corner
        zr = 13.12
        for k in range(3):
            x0, x1 = sorted((s * XB[k], s * (XB[k + 1] if k < 2 else 15.6)))
            if (f + k + (s > 0)) % 3 == 0:
                cb(x0 + .05, x1 - .05, zr - .32, zr + .10, ys, ys + .62, (CRM, WL)[f % 2], 'b'); cb(x0 + .02, x1 - .02, zr - .35, zr + .14, ys + .62, ys + .70, CRM, 'b')
            else: q([(x0, ys + .10, zr), (x1, ys + .10, zr), (x1, ys + .98, zr), (x0, ys + .98, zr)], RG, (0, 0, 1)); cb(x0, x1, zr - .03, zr + .03, ys + .04, ys + .11, BRS, 'fb')
        A_ = [(s * 3.95, zr), (s * 15.45, zr)] + [(s * (15.45 + 1.5 * math.sin(t)), zr - 1.5 + 1.5 * math.cos(t)) for t in (math.pi / 8, math.pi / 4, 3 * math.pi / 8, math.pi / 2)] + [(s * 16.95, 11.9)]
        for (xa, za), (xc, zc) in zip(A_, A_[1:]):
            l = math.dist((xa, za), (xc, zc)); t = ((xc - xa) / l, (zc - za) / l); nn = (t[1], -t[0]); nn = nn if nn[0] * s + nn[1] > 0 else (-nn[0], -nn[1]); fr = ((xa, za), t, (-t[1], t[0]))
            b.box(fr, 0, l, -.045, .045, ys + .98, ys + 1.06, BRS, skip='lr')
            if xa * s > 15.4: b.face(fr, [(0, 0, ys + .06), (l, 0, ys + .06), (l, 0, ys + .98), (0, 0, ys + .98)], RG, (0, 1, 0))
# ---- top: parapet at the solid height, crown frame with the letters, pavilion, pergola
YR = 40.0
T1 = rr(-16.7, -12.6, 16.7, 12.7, 1.6, 4); strip(b, T1, YT + .2, T1, YR - .1, WL); ledge(b, T1, YT + 1.0, .10, .22, CRM); ledge(b, T1, YR - .5, .34, .8, CRM, inner=T1); I1 = grow(T1, -.35); strip(b, T1, YR + .3, I1, YR + .3, CRM); strip(b, I1[::-1], YR - .7, I1[::-1], YR + .3, CRM); flat(b, I1, YR - .7, 'dtB_roof')
for s in (-1, 1):                                                     # small square windows in the attic storey
    for k in range(3): x = s * (6.6 + k * 0 + 4.0 * k + .9); x0, x1 = x - .75, x + .75; q([(x0, 38.05, 12.73), (x1, 38.05, 12.73), (x1, 39.15, 12.73), (x0, 39.15, 12.73)], WIN, (0, 0, 1)); [cb(u - .06, u + .06, 12.68, 12.86, 37.97, 39.23, TE, 'fb') for u in (x0, x, x1)]; cb(x0 - .06, x1 + .06, 12.68, 12.90, 37.9, 38.05, CRM, 'f'); cb(x0 - .06, x1 + .06, 12.68, 12.90, 39.15, 39.32, CRM, 'f')
def bx(x0, y0, z0, x1, y1, z1, m, bev=.05): out.append(box('k', c, x0, y0, z0, x1, y1, z1, m, bev=bev, seg=1)); return out[-1]
bx(-5.4, YT - .1, 12.2, 5.4, 41.35, 14.05, CRM, .12); bx(-5.75, 41.2, 11.9, 5.75, 41.75, 14.4, CRM, .10); bx(-5.75, YT - .45, 11.9, 5.75, YT + .1, 14.4, CRM, .10)
bx(-4.95, YT + .35, 14.0, 4.95, 41.0, 14.12, TE, .03)
for x0, x1, y0, y1 in ((-4.95, 4.95, YT + .35, YT + .45), (-4.95, 4.95, 40.9, 41.0), (-4.95, -4.85, YT + .35, 41.0), (4.85, 4.95, YT + .35, 41.0)): bx(x0, y0, 14.1, x1, y1, 14.22, BRS, 0)
out.append(text('k', c, 'SO2', 2.9, (0, 38.98, 14.12), 'osB_sign', depth=.30, bold=.012, res=8))
PV = rr(-9.5, -7, 9.5, 5.2, 1.4, 3); strip(b, PV, YR - .7, PV, 43.0, GL_, (0, .24), 3); ledge(b, PV, 42.8, .55, .75, CRM); flat(b, PV, 43.4, 'dtB_roof')
for s in (-1, 1):                                                     # pergolas over the roof terrace
    for x in (10.4, 15.2):
        for z in (-3, 3.4, 9.8): cb(s * x - .10, s * x + .10, z - .1, z + .1, YR - .7, 42.4, CRM, 'b')
        x_ = s * x; cb(x_ - .09, x_ + .09, -3.5, 10.4, 42.4, 42.62, CRM, '')
    for k in range(17): z = -3.2 + k * .82; x0, x1 = sorted((s * 9.95, s * 15.65)); cb(x0, x1, z - .06, z + .06, 42.62, 42.78, OAK, 'b')
o1 = b.done('k', c); tower = place(join(out + [o1], 'osB_tower'), CR)
vs = tower.data.vertices; say(tris=tris([tower]), local=[round(f([v.co[i] for v in vs]), 2) for i in (0, 1, 2) for f in (min, max)], degenerate=sum(p.area < 1e-8 for p in tower.data.polygons), mats=len(tower.data.materials)); save('so2 tower')
