# Kite B, part 2: four kiosks on the deck, the KITE BEACH letters, bulbs over the boardwalk.   Run: go.sh p2_kiosks.py
import os, math
_l = open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/kite_B/lib.py')).read(); exec(_l); exec(open(KIT + 'kite_B/shapes.py').read())
c = coll('kb_kiosks'); T = .30; IN = 'kiB_inside'; res = {}
def shell(b, F, w, dp, h, wall, trim, op, back='woodl', wk=.24, slope=None, fh=1.02):
    """Hut: boarded sides and back, open front between op = (u0, u1, v1) above a counter of height fh. F at floor level, front face at d = 0."""
    H = lambda d: h if not slope else h + slope * (-d) / dp
    R_ = lambda u, v, d=0: F(w / 2 + d, v, -u); L_ = lambda u, v, d=0: F(-w / 2 - d, v, -dp + u); K_ = lambda u, v, d=0: F(-u, v, -dp - d)
    boards(b, R_, 0, 0, dp, h, wk, wall, top=(lambda u: H(-u)) if slope else None); boards(b, L_, 0, 0, dp, h, wk, wall, top=(lambda u: H(-dp + u)) if slope else None); boards(b, K_, -w / 2, 0, w / 2, H(-dp), .5, wall)
    u0, u1, v1 = op
    boards(b, F, -w / 2, 0, u0, h, wk, wall); boards(b, F, u1, 0, w / 2, h, wk, wall); boards(b, F, u0, v1, u1, h, wk, wall); boards(b, F, u0, 0, u1, fh - .06, wk, wall)
    for s in (-1, 1): b.box(P, *[f(p, q) for f, p, q in ()]) if 0 else None
    for u in (-w / 2, w / 2): b.cb(P, F, u - .08, 0, -.08, u + .08, h, .075, .02, trim); b.cb(P, sub(F, 0, 0, -dp), u - .08, 0, -.075, u + .08, H(-dp), .08, .02, trim, back=True)
    for q in ((u0 - .10, fh, u0, v1 + .10), (u1, fh, u1 + .10, v1 + .10), (u0, v1, u1, v1 + .10)): b.cb(P, F, *q[:2], -.05, *q[2:], .07, .018, trim)
    b.cb(P, F, u0 - .16, fh - .07, -.55, u1 + .16, fh, .30, .025, back)                                # counter
    b.cb(P, F, -w / 2 - .02, 0, 0, w / 2 + .02, .16, .06, .015, trim)
    # the room: lit walls, floor, shelves
    a = .06; Rm = [F(-w / 2 + a, .02, -a), F(w / 2 - a, .02, -a), F(w / 2 - a, .02, -dp + a), F(-w / 2 + a, .02, -dp + a), F(-w / 2 + a, h - .05, -a), F(w / 2 - a, h - .05, -a), F(w / 2 - a, h - .05, -dp + a), F(-w / 2 + a, h - .05, -dp + a)]
    b.add(IN, Rm, [[0, 1, 2, 3], [4, 7, 6, 5], [0, 3, 7, 4], [2, 1, 5, 6]], cols=['wood', 'cream', 'cream', 'cream']); boards(b, sub(F, 0, 0, -dp + a), -w / 2 + a, .02, w / 2 - a, h - .05, .30, back, m=IN)
def shelf(b, F, u0, u1, v, d, items, col='trim'):
    b.cb(IN, F, u0, v - .04, d, u1, v, d + .28, .01, col); n = max(2, int((u1 - u0) / .17))
    for i in range(n):
        x = u0 + (i + .5) * (u1 - u0) / n; k = items[b.r.randrange(len(items))]; p = F(x, v, d + .15)
        if k[0] == 'b': b.lathe(IN, [(.045, 0), (.045, .17), (.018, .23), (.018, .28)], p, 6, k[1])
        elif k[0] == 'c': b.lathe(IN, [(.035, 0), (.055, .13), (.0, .13)], p, 6, k[1], top=False)
        else: ball(b, p[0], p[1] + .06, p[2], .062, k[1], 6, 3, m=IN)
def menu(b, F, w, h, col='iron', rows=5):
    b.cb(P, F, -w / 2 - .05, 0, 0, w / 2 + .05, h, .04, .015, 'woodl'); b.quad(P, F, -w / 2, .05, w / 2, h - .05, .045, (.03, .05, .055)); y = h - .14; b.quad(P, F, -w * .3, y - .035, w * .3, y + .02, .05, 'sun')
    for i in range(rows):
        y -= (h - .24) / rows; q = b.r.random() * .2 * w; cc = ('white', 'mint', 'pinkl', 'lemon')[i % 4]; b.quad(P, F, -w * .42, y, -w * .42 + w * .5 - q, y + .03, .05, cc); b.quad(P, F, w * .28, y, w * .42, y + .03, .05, 'white')
def stool(b, x, z, col, h=.68):
    b.lathe(P, [(.17, 0), (.17, .03), (.05, .05), (.028, .08), (.028, h - .08), (.10, h - .06)], (x, T, z), 8, 'iron', top=False); b.lathe(P, [(.15, h - .07), (.185, h - .05), (.185, h), (.15, h + .02)], (x, T, z), 10, col); b.lathe(P, [(.12, .22), (.135, .235), (.12, .25)], (x, T, z), 8, 'brass', top=False)
def aframe(b, x, z, a, col, rows=4):
    F = fr(x, T, z, a)
    for s in (1, -1):
        G_ = lambda u, v, d=0, s=s: F(u * s, v * .97, s * (.26 - v * .24 + d)); b.cb(P, G_, -.33, .04, -.02, .33, 1.0, .02, .012, col); menu(b, sub(G_, 0, .16, .0), .5, .78, rows=rows)
# ---- 1. juice bar
b = B(0, 1); X, Z = -20.5, -16.6; F = fr(X, T, Z); w, dp, h = 5.4, 3.8, 2.55
shell(b, F, w, dp, h, (.62, .40, .19), 'post', (-2.05, 2.05, 2.15), 'woodl')
fruit = [('o', 'sun'), ('o', 'lemon'), ('o', 'coral'), ('o', 'mint'), ('b', 'coral'), ('b', 'sun'), ('b', 'leafl'), ('c', 'pinkl')]
shelf(b, F, -2.3, 2.3, 1.35, -dp + .12, fruit); shelf(b, F, -2.3, 2.3, 1.85, -dp + .12, fruit)
for u in (-1.75, -1.45, -1.6, 1.3, 1.55, 1.8): ball(b, *F(u, 1.02 + .09 + (.13 if u == -1.6 else 0), .12), .095, 'sun' if u < 0 else 'leafl', 8, 5)
for u, cc in ((-.8, 'coral'), (-.55, 'sun'), (.45, 'pinkl')): b.lathe(P, [(.045, 1.02), (.065, 1.24), (.0, 1.23)], F(u, 0, .10), 8, cc, top=False); b.tube(P, [F(u, 1.12, .10), F(u + .05, 1.36, .13)], .009, 4, 'white')
b.lathe(P, [(.10, 1.02), (.10, 1.08), (.07, 1.10), (.09, 1.42), (.095, 1.46), (.05, 1.49)], F(.05, 0, -.1), 8, cols=['iron', 'iron', 'mint', 'iron', 'iron'])   # blender
for u in (-2.25, -.75, .75, 2.25): beam(b, F(u, 0, 1.20), F(u, 2.5, 1.20), .13, .13, 'post'); beam(b, F(u, 2.42, 1.2), F(u, 2.42, -.1), .10, .10, 'post')
beam(b, F(-3.0, 2.50, 1.20), F(3.0, 2.50, 1.20), .13, .13, 'post'); thatch(b, X - 3.45, Z - dp - .55, X + 3.45, Z + 1.75, T + h + .02, 1.85)
b.cb(P, F, -1.45, 2.58, 1.72, 1.45, 3.12, 1.80, .03, 'post'); text(b, 'JUICE', sub(F, 0, 2.68, 1.81), .50, col='sun', face='lemon')
for u in (-1.6, -.5, .6, 1.7): stool(b, *(F(u, 0, .75)[0], F(u, 0, .75)[2]), 'coral' if u < 0 else 'aqua')
for u in (-1.5, 0, 1.5): b.tube(P, [F(u, 2.45, .5), F(u, 2.12, .5)], .01, 3, 'iron'); b.lathe(P, [(.17, 1.98), (.12, 2.10), (.03, 2.14)], F(u, 0, .5), 8, 'rope'); bulb(b, *F(u, 1.97, .5), .07)
menu(b, sub(F, 2.36, 1.12, .05), .46, .95); o = b.obj('k_juice', c); res['juice'] = (tris(o), bbox(o))
# ---- 2. gelato
b = B(0, 2); X, Z = -9.4, -16.9; F = fr(X, T, Z); w, dp, h = 4.4, 3.4, 2.75
shell(b, F, w, dp, h, (.92, .62, .62), 'white', (-1.75, 1.75, 2.12), 'mint', wk=.20)
cups = [('c', 'pinkl'), ('c', 'mint'), ('c', 'lemon'), ('b', 'white'), ('c', 'coral')]; shelf(b, F, -1.8, 1.8, 1.35, -dp + .12, cups); shelf(b, F, -1.8, 1.8, 1.80, -dp + .12, cups)
b.cb(P, F, -1.45, 1.02, -.45, 1.45, 1.10, .22, .02, 'white')                                              # tubs behind a curved glass
for i, cc in enumerate(('pinkl', (.96, .90, .70), (.30, .15, .07), 'mint', 'sun', (.55, .35, .75), 'white')):
    u = -1.2 + i * .4; b.cb(P, F, u - .17, 1.10, -.38, u + .17, 1.16, .12, .012, 'grey'); ball(b, *F(u, 1.17, -.13), .165, cc, 8, 4, .62)
gl = [F(-1.45 + 2.9 * i, 1.10 + .42 * math.sin(a), -.14 + .34 * math.cos(a)) for a in (0, .5, 1.0, 1.4) for i in (0, 1)]; b.add('kiB_glass', gl, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(3)], smooth=True)
b.cb(P, F, -1.5, 1.50, -.12, 1.5, 1.55, -.04, .01, 'brass', back=True)
scallops(b, F, -2.35, 2.35, 2.62, .02, 1.25, .48, ('pinkl', 'cream'), .34)
for s in (-1, 1): b.tube(P, [F(s * 2.2, 2.12, 1.2), F(s * 2.2, 1.55, .05)], .02, 5, 'brass')
b.cornice(X - w / 2, Z - dp, X + w / 2, Z, T + h, [(.0, -.05), (.16, 0), (.16, .16), (.10, .20), (.0, .20)], col='white'); b.add(P, [F(-w / 2, h + .2), F(w / 2, h + .2), F(w / 2, h + .2, -dp), F(-w / 2, h + .2, -dp)], [[0, 1, 2, 3]], 'cream')
b.cb(P, F, -1.55, h + .10, -.16, 1.55, h + .78, -.04, .05, 'mint', back=True); text(b, 'GELATO', sub(F, 0, h + .24, -.03), .52, col='pink', face='white')
cx, cy, cz = F(0, h + .15, -1.7); R_ = .56                                                          # the giant cone on the roof
for i in range(7):
    a, q = i / 7, (i + 1) / 7; b.lathe(P, [(.05 + a * R_ * .92, a * 1.35), (.05 + q * R_ * .92 + .03, q * 1.35 - .02)], (cx, cy + .1, cz), 14, cols=[(.80, .48, .18) if i % 2 else (.70, .39, .13)], top=False)
b.lathe(P, [(R_ + .02, 1.40), (R_ + .07, 1.46), (R_ + .07, 1.54), (R_, 1.58)], (cx, cy, cz), 14, (.74, .42, .15), top=False)
for y, r, cc in ((1.72, .58, 'pinkl'), (2.22, .47, (.96, .90, .70)), (2.62, .34, 'mint')):
    ball(b, cx, cy + y, cz, r, cc, 14, 8, .86); b.lathe(P, [(r * (1.10 + .06 * (k % 2)), y - r * .42 + (0 if k % 2 else -.05)) for k in ()], (cx, cy, cz), 8) if 0 else None
    V = []; n = 14
    for k in range(n): a = 6.2832 * k / n; rr = r * (1.10 if k % 2 else 1.0); V += [(cx + math.cos(a) * r * .97, cy + y - r * .10, cz - math.sin(a) * r * .97), (cx + math.cos(a) * rr, cy + y - r * (.52 if k % 2 else .34), cz - math.sin(a) * rr)]
    b.paint(cc, V, [[2 * k, 2 * k + 1, (2 * k + 3) % (2 * n), (2 * k + 2) % (2 * n)] for k in range(n)], smooth=True)
ball(b, cx, cy + 2.98, cz, .12, 'red', 8, 5); b.tube(P, [(cx, cy + 3.08, cz), (cx + .05, cy + 3.22, cz)], .012, 4, 'leaf')
for u in (-1.0, 1.0): stool(b, *(F(u, 0, .62)[0], F(u, 0, .62)[2]), 'pinkl')
for u in (-1.7, -.85, 0, .85, 1.7): bulb(b, *F(u, 2.02, .55), .06)
aframe(b, X + 2.6, Z + 1.0, -.3, 'white'); o = b.obj('k_gelato', c); res['gelato'] = (tris(o), bbox(o))
# ---- 3. kite and board shop
b = B(0, 3); X, Z = 9.7, -16.8; F = fr(X, T, Z); w, dp, h = 5.0, 3.8, 3.05
shell(b, F, w, dp, h, (.10, .42, .52), 'cream', (-1.9, 1.05, 2.25), 'woodl', slope=-.55, wk=.26)
hang = [('b', 'coral'), ('b', 'sun'), ('o', 'aqua'), ('c', 'white')]; shelf(b, F, -2.1, 2.1, 1.75, -dp + .12, hang)
for i, cc in enumerate(('coral', 'sun', 'aqua', 'pink', 'lemon', 'navy')): u = -1.7 + i * .5; b.cb(IN, sub(F, 0, 0, -dp + .1), u - .17, .75, .02, u + .17, 1.45, .10, .03, cc)     # folded kites
Rf = lambda u, d, e: F(u, h + .10 - .55 * (-d) / dp + e, d); u0, u1, d0, d1 = -2.95, 2.95, .95, -dp - .45                             # roof of boards
n = 20
for i in range(n):
    a, q = u0 + (u1 - u0) * i / n + .01, u0 + (u1 - u0) * (i + 1) / n - .01; cc = vary(b, 'cream' if i % 2 else (.80, .74, .62), .05); V = [Rf(a, d0, 0), Rf(q, d0, 0), Rf(q, d1, 0), Rf(a, d1, 0), Rf(a, d0, .07), Rf(q, d0, .07), Rf(q, d1, .07), Rf(a, d1, .07)]; hexa(b, P, V, cc)
beam(b, Rf(u0 - .05, d0, .02), Rf(u1 + .05, d0, .02), .06, .20, 'coral'); beam(b, Rf(u0, d0, .02), Rf(u0, d1, .02), .06, .18, 'coral'); beam(b, Rf(u1, d0, .02), Rf(u1, d1, .02), .06, .18, 'coral')
for u in (-2.35, 2.35): beam(b, F(u, 1.6, .05), Rf(u, .8, -.05), .08, .08, 'cream')
b.cb(P, F, -1.95, 2.42, .05, 1.10, 2.98, .12, .03, 'coral'); text(b, 'KITES', sub(F, -.42, 2.53, .12), .50, col='navy', face='white')
F3 = sub(F, 1.72, 0, .04); b.cb(P, F3, -.50, 0, 0, .50, 2.15, .06, .02, 'cream'); b.quad('kiB_glass', F3, -.36, 1.05, .36, 2.0, .066); b.cb(P, F3, .30, .95, .06, .38, 1.15, .12, .01, 'brass')
def surf(x, z, a, lean, L_, w_, c0, c1, y=T):                                              # a board standing on its tail
    F = fr(x, y, z, a); m = 12; pr = [(math.sin(math.pi * (k / m) ** .82) ** .62 * w_ / 2 if 0 < k < m else .012, L_ * k / m) for k in range(m + 1)]; q = lambda u, v, d: F(u, v, d - v * lean + .10 * (v / L_ - .35) ** 2)
    V = [q(s * r, v, 0) for r, v in pr for s in (-1, -.55, 0, .55, 1)] ; V = [q(s * r, v, (.035 if abs(s) < .9 else 0) * min(1, r * 9)) for r, v in pr for s in (-1, -.6, -.2, .2, .6, 1)]; Fa = []; co = []
    for k in range(m):
        for i in range(5): Fa.append([k * 6 + i, k * 6 + i + 1, k * 6 + i + 7, k * 6 + i + 6]); co.append(c1 if i == 2 or k in (3, 9) else c0)
    b.paint(None, V, Fa, True, co); V2 = [q(s * r, v, -.03 * min(1, r * 9) if abs(s) < .9 else 0) for r, v in pr for s in (-1, 0, 1)]; b.paint('white', V2, [[k * 3 + i + 1, k * 3 + i, k * 3 + i + 3, k * 3 + i + 4] for k in range(m) for i in range(2)], True)
rx, rz = X - 2.95, Z + .75                                                                      # rack beside the shop
for i, (cc, c1) in enumerate((('coral', 'white'), ('lemon', 'navy'), ('aqua', 'white'), ('white', 'pink'))): surf(rx - .05 - i * .02 - (0 if i < 2 else .0), rz - i * .62, math.pi / 2 * -1, .10, 2.1 + .12 * (i % 2), .52, cc, c1)
for v in (.45, 1.45): beam(b, (rx + .16 - (.045 if v > 1 else 0), T + v, rz + .4), (rx + .16 - (.045 if v > 1 else 0), T + v, rz - 2.3), .07, .07, 'post')
for z in (rz + .4, rz - 2.3): beam(b, (rx + .2, T, z), (rx + .2, T + 1.6, z), .09, .09, 'post')
for u in (-1.6, -.8, 0, .8): b.tube(P, [F(u, 2.2, -.3), F(u, 1.98, -.3)], .01, 3, 'iron'); bulb(b, *F(u, 1.95, -.3), .06)
o = b.obj('k_kites', c); res['kites'] = (tris(o), bbox(o))
# ---- 4. cafe with a pergola terrace
b = B(0, 4); X, Z = 20.4, -17.2; F = fr(X, T, Z); w, dp, h = 5.6, 3.8, 2.85
shell(b, F, w, dp, h, (.92, .84, .68), 'teal', (-2.1, .9, 2.15), 'woodl', wk=.28)
cof = [('c', 'white'), ('c', 'coral'), ('b', 'teal'), ('c', 'teal'), ('b', 'woodl')]; shelf(b, F, -2.4, 2.4, 1.35, -dp + .12, cof); shelf(b, F, -2.4, 2.4, 1.85, -dp + .12, cof)
b.cb(P, F, -1.7, 1.02, -.42, -.7, 1.46, .02, .05, 'coral'); b.cb(P, F, -1.6, 1.10, .02, -.8, 1.22, .10, .02, 'grey'); b.cb(P, F, -1.75, 1.46, -.45, -.65, 1.52, .05, .02, 'brass')            # espresso machine
for u in (-.2, .05, .3): b.lathe(P, [(.04, 1.02), (.055, 1.12), (.0, 1.115)], F(u, 0, .12), 8, 'white', top=False)
scallops(b, F, -2.35, 1.15, 2.62, .02, 1.05, .42, ('teal', 'cream'), .32)
F3 = sub(F, 1.85, 0, .04); b.cb(P, F3, -.52, 0, 0, .52, 2.2, .06, .02, 'teal'); b.quad('kiB_glass', F3, -.38, .95, .38, 2.05, .066); b.cb(P, F3, -.42, .95, .06, -.34, 1.15, .12, .01, 'brass'); b.lantern(F, 2.52, 2.0)
b.cornice(X - w / 2, Z - dp, X + w / 2, Z, T + h, [(.0, -.06), (.12, 0), (.20, .10), (.20, .22), (.12, .26), (0, .26)], col='trim'); b.add(P, [F(-w / 2, h + .26), F(w / 2, h + .26), F(w / 2, h + .26, -dp), F(-w / 2, h + .26, -dp)], [[0, 1, 2, 3]], 'cream')
b.cb(P, F, -1.0, h + .02, .20, 1.0, h + .62, .30, .06, 'teal', back=True); text(b, 'CAFE', sub(F, 0, h + .13, .31), .50, col='brass', face='cream')
gx0, gx1, gz0, gz1 = X + 2.95, 26.75, -21.3, -15.4                                              # pergola on the right end of the deck
for x in (gx0 + .1, gx1 - .1):
    for z in (gz0, gz1): beam(b, (x, T, z), (x, 2.95, z), .15, .15, 'white')
    beam(b, (x, 2.98, gz0 - .35), (x, 2.98, gz1 + .35), .12, .18, 'white')
for i in range(11): z = gz0 - .2 + (gz1 - gz0 + .4) * i / 10; beam(b, (gx0 - .3, 3.13, z), (gx1 + .3, 3.13, z), .06, .13, 'white')
for x, z, r in ((gx1, gz0 + .3, .5), (gx1 - .2, gz0 + 1.4, .45), (gx1 - .9, gz0 + .2, .5), (gx1 - .05, gz1 - .2, .4), (gx1 - 2.0, gz0 + .1, .42), (gx1 - .1, gz0 + 2.6, .38)): b.tuft((x, 3.02, z), r, .38, 'pink', leaves=20)
for x, z in ((gx1, gz0), (gx1, gz1)): b.tube(P, [(x + .1 * math.sin(k * 1.7), T + .2 + k * .55, z + .1 * math.cos(k * 1.9)) for k in range(6)], .035, 5, 'wood')
def table(x, z, a):
    b.lathe(P, [(.24, 0), (.24, .03), (.04, .06), (.035, .70)], (x, T, z), 8, 'iron', top=False); b.lathe(P, [(.36, .70), (.40, .715), (.40, .75), (.36, .765)], (x, T, z), 14, 'woodl'); b.lathe(P, [(.05, .77), (.045, .86), (.0, .85)], (x + .12, T, z), 6, 'white', top=False); b.lathe(P, [(.05, .765), (.06, .80), (.02, .88)], (x - .13, T, z - .08), 6, 'glow' if 0 else 'coral')
    for s in (-1, 1):
        G_ = fr(x + s * .68 * math.cos(a), T, z - s * .68 * math.sin(a), a - s * math.pi / 2); cc = 'teal'
        b.cb(P, lie(G_, .42), -.21, -.21, 0, .21, .21, .05, .02, cc)
        for u in (-.18, .18):
            for d in (-.18, .18): beam(b, G_(u, 0, d), G_(u, .42, d), .035, .035, cc, c=0)
            beam(b, G_(u, .45, -.19), G_(u, .88, -.25), .035, .035, cc, c=0)
        for v in (.62, .80): beam(b, G_(-.19, v, -.22), G_(.19, v, -.24), .03, .07, cc, c=0)
table(25.0, -16.6, .3); table(25.2, -19.4, -.5); wire(b, (gx0 + .1, 2.85, gz0), (gx1 - .1, 2.85, gz1), .25, .6); wire(b, (gx0 + .1, 2.85, gz1), (gx1 - .1, 2.85, gz0), .25, .6)
aframe(b, X - 3.3, Z + 1.1, .25, 'teal'); o = b.obj('k_cafe', c); res['cafe'] = (tris(o), bbox(o))
# ---- letters on a plinth, facing the sea, between gelato and kites
b = B(0, 5); F = fr(.25, T, -17.0); b.box(P, -5.0 + .25, T, -17.75, 5.0 + .25, T + .28, -16.75, .05, 'trim'); b.box(P, -4.9 + .25, T, -17.65, 4.9 + .25, T + .14, -16.60, .03, 'woodl')
ww = text(b, 'KITE BEACH', sub(F, 0, .33, -.12), 1.50, col='coral', face='white', depth=.30, off=.045, bev=.025, res=4); o = b.obj('k_letters', c); res['letters'] = (tris(o), bbox(o), round(ww, 2))
# ---- poles and bulbs zigzagging over the boardwalk
b = B(0, 6); xs = [-60 + 7.5 * i for i in range(17)]; pol = []
for i, x in enumerate(xs):
    z = (-11.62 if i % 2 else -14.55) + bway(x)
    if i % 2 == 0 and abs(x) < 27: z = -14.62
    pol.append((x, 4.0, z)); b.lathe(P, [(.10, 0), (.10, .5), (.055, .56), (.045, 3.7), (.07, 3.72), (.07, 3.78), (.0, 3.86)], (x, T, z), 8, cols=['post', 'trim', 'trim', 'trim', 'brass', 'brass'], top=False)
for p, q in zip(pol, pol[1:]): wire(b, p, q, .42, .62)
o = b.obj('k_bulbs', c); res['bulbs'] = (tris(o), bbox(o))
print('PART2', res, 'sum', sum(v[0] for v in res.values())); backup()
