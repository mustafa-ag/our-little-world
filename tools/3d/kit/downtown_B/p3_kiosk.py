# Downtown B, parts 3.4-3.5: Lakeside Coffee kiosk and its café, in the kiosk's local frame (see TASK_3_entrance.md).
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p3_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_kiosk'); clear(c)
RED, CR, TE, WO, GO, NA, ST = 'dtB_awning_red', 'dtB_cream', 'dtB_teal', 'dtB_wood', 'dtB_gold', 'dtB_navy', 'dtB_steel'
out = []
def add(o): out.append(o); return o
def bx(x0, y0, z0, x1, y1, z1, m, bev=.02): return add(box('k', c, x0, y0, z0, x1, y1, z1, m, bev=bev, seg=1))

# ---- base, counters, back wall
bx(-3.0, 0, -1.98, 3.0, .12, 1.94, 'dtB_kerb', .03)
bx(-2.8, .12, 1.20, 2.8, 1.02, 1.70, TE, .03)
for s in (-1, 1): bx(min(s * 2.35, s * 2.8), .12, -1.75, max(s * 2.35, s * 2.8), 1.02, 1.20, TE, .03)
for k in range(7):                                                                    # raised cream panels on the front
    x = -2.4 + .8 * k; bx(x - .33, .26, 1.69, x + .33, .90, 1.74, CR, .018); bx(x - .24, .35, 1.73, x + .24, .81, 1.765, TE, .012)
for s in (-1, 1):
    for k in range(3):
        z = -1.2 + .95 * k; xa, xb = sorted((s * 2.79, s * 2.84)); bx(xa, .26, z - .38, xb, .90, z + .38, CR, .018); xa, xb = sorted((s * 2.83, s * 2.865)); bx(xa, .35, z - .29, xb, .81, z + .29, TE, .012)
bx(-2.97, 1.02, 1.02, 2.97, 1.10, 1.93, WO, .025)
for s in (-1, 1): bx(min(s * 2.25, s * 2.97), 1.02, -1.80, max(s * 2.25, s * 2.97), 1.10, 1.02, WO, .025)
bx(-2.35, .12, -1.92, 2.35, 3.1, -1.75, TE, .02)
for sx in (-1, 1):
    for zz in (-1.72, 1.62):
        add(lathe('k', c, [(0, 1.10), (.12, 1.10), (.12, 1.18), (.07, 1.24), (.06, 2.2), (.07, 2.85), (.12, 2.92), (.12, 3.06), (0, 3.06)], (sx * 2.72, 0, zz), CR, seg=10))
# ---- shelves with cups and jars, menu board
for y in (1.45, 1.95): bx(.35, y, -1.75, 2.25, y + .05, -1.42, WO, .012)
CUP = [(0, 0), (.045, 0), (.06, .11), (.065, .115), (.05, .09), (0, .09)]
for k in range(7): add(lathe('k', c, CUP, (.55 + .25 * k, 1.50, -1.58), CR if k % 2 else RED, seg=8))
for k in range(5):
    add(lathe('k', c, [(0, 0), (.08, 0), (.09, .04), (.09, .2), (.07, .24), (0, .24)], (.6 + .35 * k, 2.0, -1.58), 'dtB_coffee' if k % 2 else 'dtB_pastry', seg=8))
    add(lathe('k', c, [(0, .24), (.075, .24), (.075, .28), (0, .30)], (.6 + .35 * k, 2.0, -1.58), GO, seg=8))
bx(-2.25, 1.35, -1.76, .05, 2.75, -1.68, WO, .02); bx(-2.17, 1.43, -1.70, -.03, 2.67, -1.665, NA, 0)
add(text('k', c, 'COFFEE', .26, (-1.1, 2.42, -1.667), CR, depth=.015, bold=.01))
for k, s in enumerate(('SPANISH LATTE', 'KARAK', 'FLAT WHITE')): add(text('k', c, s, .12, (-1.1, 2.05 - .23 * k, -1.667), GO, depth=.01, bold=.008))
bx(-2.3, .12, -1.74, 2.3, 1.0, -1.25, CR, .02); bx(-2.34, 1.0, -1.75, 2.34, 1.06, -1.20, WO, .015)
# ---- espresso machine and pastry case on the counter
bx(1.05, 1.16, 1.12, 2.15, 1.30, 1.66, NA, .03); bx(1.05, 1.30, 1.12, 2.15, 1.72, 1.40, RED, .05); bx(1.0, 1.62, 1.10, 2.2, 1.80, 1.68, ST, .05)
for x in (1.35, 1.85):
    add(lathe('k', c, [(0, 1.50), (.07, 1.50), (.07, 1.62), (0, 1.62)], (x, 0, 1.53), ST, seg=10))
    add(tube('k', c, [(x, 1.53, 1.53), (x, 1.50, 1.30)], .022, 'dtB_coffee', seg=5)); add(lathe('k', c, CUP, (x, 1.30, 1.53), CR, seg=8))
for x in (1.2, 1.5, 1.8, 2.0): add(lathe('k', c, CUP, (x, 1.80, 1.40), CR, seg=8))
for x in (1.12, 2.08):
    for z in (1.18, 1.6): add(lathe('k', c, [(0, 1.10), (.04, 1.10), (.03, 1.17), (0, 1.17)], (x, 0, z), NA, seg=6))
bx(-2.2, 1.10, 1.15, -.9, 1.17, 1.70, ST, .02); bx(-2.2, 1.58, 1.15, -.9, 1.62, 1.70, ST, .012)
for x in (-2.18, -.92):
    for z in (1.17, 1.68): bx(x - .015, 1.17, z - .015, x + .015, 1.58, z + .015, ST, 0)
for z, w in ((1.69, 1), (1.16, -1)): add(custom('k', c, [(-2.18, 1.17, z), (-.92, 1.17, z), (-.92, 1.58, z), (-2.18, 1.58, z)], [(0, 1, 2, 3)], 'dtB_clearglass', want=(0, 0, w), closed=False))
CRO = [(-.10, 0, .05), (-.075, .03, 0), (0, .045, -.03), (.075, .03, 0), (.10, 0, .05)]
for k in range(5):
    x = -2.0 + .23 * k
    add(tube('k', c, [(x + a, 1.215 + b, 1.50 + d) for a, b, d in CRO], .036, 'dtB_pastry', seg=6))
    add(lathe('k', c, [(0, 0), (.06, 0), (.075, .05), (.09, .07), (.06, .13), (0, .14)], (x, 1.17, 1.30), 'dtB_coffee' if k % 2 else 'dtB_pastry', seg=8))
# ---- roof, parapet, sign
bx(-3.0, 3.06, -1.98, 3.0, 3.22, 1.94, CR, .03)
bx(-2.85, 3.22, -1.85, 2.85, 4.0, 1.45, TE, .04); bx(-2.95, 4.0, -1.95, 2.95, 4.12, 1.55, CR, .03)
bx(-1.95, 3.60, 1.42, 1.95, 4.36, 1.60, CR, .05); bx(-1.87, 3.67, 1.58, 1.87, 4.29, 1.625, NA, .02)
add(text('k', c, 'LAKESIDE COFFEE', .30, (0, 3.98, 1.62), GO, depth=.05, bold=.015, width=3.4))
# ---- striped awning: 15 strips, curved, 25 mm thick, rounded scallops (lowest point 2.50 at z 3.0)
def aw(t): return (1.45 + 1.55 * t, 3.60 - .78 * t ** 1.5)
N = 15; W = 6.3 / N
for mi, m in enumerate((RED, 'dtB_awning_cream')):
    V, F = [], []
    for q in range(mi, N, 2):
        x0, x1 = -3.15 + W * q, -3.15 + W * (q + 1); i = len(V); K = 6
        for dy in (0, -.025): V += [(x, aw(k / (K - 1))[1] + dy, aw(k / (K - 1))[0]) for k in range(K) for x in (x0, x1)]
        for k in range(K - 1):
            a = i + 2 * k; F += [(a, a + 1, a + 3, a + 2), (a + 2 * K, a + 2 * K + 2, a + 2 * K + 3, a + 2 * K + 1), (a, a + 2, a + 2 + 2 * K, a + 2 * K), (a + 1, a + 1 + 2 * K, a + 3 + 2 * K, a + 3)]
        F += [(i, i + 2 * K, i + 2 * K + 1, i + 1)]
        j = len(V); yb = aw(1)[1]; prof = [(x0, yb), (x0, yb - .14)] + [((x0 + x1) / 2 - W / 2 * math.cos(math.pi * k / 6), yb - .14 - .15 * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [(x1, yb - .14), (x1, yb)]
        P = len(prof)
        for z in (3.0, 2.975): V += [(x, y, z) for x, y in prof]
        F += [tuple(range(j, j + P)), tuple(range(j + P, j + 2 * P))[::-1]] + [(j + k, j + P + k, j + P + (k + 1) % P, j + (k + 1) % P) for k in range(P)]
    add(custom('k', c, V, F, m))
for s in (-1, 1): add(tube('k', c, [(s * 3.0, 3.10, 1.8), (s * 3.0, 2.82, 2.93)], .03, GO, seg=6))
add(tube('k', c, [(-3.1, 2.80, 2.94), (3.1, 2.80, 2.94)], .025, GO, seg=6))
for k in range(8):
    x = -2.8 + .8 * k; add(tube('k', c, [(x, 2.80, 2.86), (x, 2.68, 2.86)], .012, NA, seg=4))
    add(lathe('k', c, [(0, -.06), (.045, -.03), (.055, .01), (.03, .06), (0, .07)], (x, 2.62, 2.86), 'dtB_led', seg=8))
# ---- the giant cup on the roof
CX, CY, CZ = 0, 4.12, -.35
add(lathe('k', c, [(0, 0), (1.15, 0), (1.30, .10), (1.28, .14), (.7, .10), (0, .10)], (CX, CY, CZ), CR, seg=28))
add(lathe('k', c, [(0, .10), (.50, .10), (.55, .18), (.72, .40), (.86, .80), (.92, 1.30), (.95, 1.38), (.90, 1.40), (.86, 1.32), (.84, 1.22), (0, 1.22)], (CX, CY, CZ), CR, seg=28))
add(lathe('k', c, [(.80, .60), (.872, .80), (.892, .95)], (CX, CY, CZ), RED, seg=28, caps=False)); out[-1].scale = (1, 1, 1)
add(lathe('k', c, [(0, 1.27), (.845, 1.25)], (CX, CY, CZ), 'dtB_coffee', seg=28, caps=False))
add(tube('k', c, [(CX + .80, CY + .48, CZ), (CX + 1.15, CY + .52, CZ), (CX + 1.32, CY + .78, CZ), (CX + 1.22, CY + 1.05, CZ), (CX + .88, CY + 1.10, CZ)], .085, CR, seg=8))
def steam(x, h, ph, r):
    V, F, n = [], [], 9
    for k in range(n):
        t = k / (n - 1); rr = r * (math.sin(math.pi * (.12 + .88 * t)) ** .8) + .004; cx = x + .13 * math.sin(t * 6 + ph)
        V += [(cx + rr * math.cos(2 * math.pi * j / 8), CY + 1.36 + h * t, CZ + rr * math.sin(2 * math.pi * j / 8)) for j in range(8)]
    for k in range(n - 1): F += [(8 * k + j, 8 * k + (j + 1) % 8, 8 * k + 8 + (j + 1) % 8, 8 * k + 8 + j) for j in range(8)]
    F += [tuple(range(8)), tuple(range(8 * n - 8, 8 * n))]
    o = add(custom('k', c, V, F, 'dtB_steam'))
    for p in o.data.polygons: p.use_smooth = True
for x, h, ph, r in ((-.32, 1.0, 0, .085), (.02, 1.35, 1.5, .10), (.36, .9, 3, .08)): steam(x, h, ph, r)
kiosk = place(join(out, 'dtB_kiosk'), DATA['kiosk'])

# ---- 3.5 café: one mesh each for stool, table + parasol (two colourways), chair; linked copies
def linked(src, name, loc, yaw):
    o = bpy.data.objects.new(name, src.data); c.objects.link(o); return place(o, DATA['kiosk'], loc, yaw)
seat = lathe('st', c, [(0, .70), (.17, .70), (.20, .73), (.20, .78), (.16, .81), (0, .815)], (0, 0, 0), RED, seg=14)
stool = join([seat, lathe('st', c, [(0, 0), (.21, 0), (.20, .03), (.05, .06), (.035, .12), (.035, .70), (0, .70)], (0, 0, 0), GO, seg=12),
              tube('st', c, [(.16 * math.cos(a), .28, .16 * math.sin(a)) for a in [2 * math.pi * k / 10 for k in range(10)]], .014, GO, seg=5, closed=True),
              tube('st', c, [(-.16, .28, 0), (.16, .28, 0)], .012, GO, seg=4)], 'dtB_stool')
SX = [-2.4, -1.5, 1.5, 2.4]; inst = [place(stool, DATA['kiosk'], (SX[0], 0, 2.26))] + [linked(stool, 'dtB_stool', (x, 0, 2.26), 0) for x in SX[1:]]
def table(name, a, b):
    o = [lathe('t', c, [(0, 0), (.30, 0), (.29, .04), (.08, .08), (.045, .16), (.045, .66), (.12, .71), (0, .71)], (0, 0, 0), NA, seg=14),
         lathe('t', c, [(0, .71), (.40, .71), (.43, .73), (.43, .75), (.41, .765), (0, .765)], (0, 0, 0), 'dtB_marble', seg=22),
         lathe('t', c, [(.425, .722), (.44, .73), (.44, .75), (.425, .758)], (0, 0, 0), GO, seg=22, caps=False),
         tube('t', c, [(0, .76, 0), (0, 2.74, 0)], .025, CR, seg=8), lathe('t', c, [(0, 2.72), (.05, 2.74), (.045, 2.80), (0, 2.86)], (0, 0, 0), GO, seg=8)]
    R, H, HT = 1.32, 2.28, 2.74; nP = 8
    for mi, m in enumerate((a, b)):                                                     # canopy wedges with a hanging valance
        V, F = [], []
        for q in range(mi, nP, 2):
            an = [2 * math.pi * (q + t / 2) / nP for t in range(3)]; i = len(V)
            def ringp(r, y): return [(r * math.cos(t), y, r * math.sin(t)) for t in an]
            V += ringp(.03, HT) + ringp(R * .5, H + .27) + ringp(R, H) + [(p[0], H - (.16 if k != 1 else .22), p[2]) for k, p in enumerate(ringp(R + .015, H))]
            for r_ in range(3): F += [(i + 3 * r_ + k, i + 3 * r_ + k + 1, i + 3 * r_ + k + 4, i + 3 * r_ + k + 3) for k in range(2)]
        n0 = len(V); V += [(x * .985, y - .02, z * .985) for x, y, z in V]; F += [tuple(j + n0 for j in f[::-1]) for f in F]   # inner skin
        up = custom('t', c, V, F, m, closed=False)
        bm = bmesh.new(); bm.from_mesh(up.data); bm.faces.ensure_lookup_table(); bm.normal_update()
        for k, f in enumerate(bm.faces):
            cen = f.calc_center_median(); want = Vector((cen.x, cen.y, 1.2)) * (1 if k < len(F) // 2 else -1)
            if f.normal.dot(want) < 0: f.normal_flip()
        bm.to_mesh(up.data); bm.free(); o.append(up)
    for q in range(8):
        a_ = 2 * math.pi * q / 8; o.append(tube('t', c, [(.04 * math.cos(a_), 2.66, .04 * math.sin(a_)), (R * .96 * math.cos(a_), H - .04, R * .96 * math.sin(a_))], .009, WO, seg=4))
    for k, (x, z) in enumerate(((.2, .1), (-.18, -.14))):
        o.append(lathe('t', c, [(0, 0), (.075, .005), (.08, .012), (0, .012)], (x, .765, z), CR, seg=10)); o.append(lathe('t', c, CUP, (x, .777, z), RED if k else CR, seg=10))
    return join(o, name)
TB = [(-2.6, 5.2), (0, 6.4), (2.6, 5.2)]
t1 = table('dtB_cafe_table_red', RED, 'dtB_awning_cream'); t2 = table('dtB_cafe_table_teal', TE, 'dtB_awning_cream')
place(t1, DATA['kiosk'], (TB[0][0], 0, TB[0][1])); place(t2, DATA['kiosk'], (TB[1][0], 0, TB[1][1])); t3 = linked(t1, 'dtB_cafe_table_red', (TB[2][0], 0, TB[2][1]), .3)
# bistro chair: round wooden seat, one bent back hoop, splayed legs; back on -z
ch = [lathe('c', c, [(0, .435), (.19, .435), (.205, .45), (.20, .47), (0, .465)], (0, 0, 0), WO, seg=14),
      tube('c', c, [(-.17, 0, -.22), (-.165, .45, -.15), (-.17, .74, -.20)] + [(-.17 * math.cos(math.pi * k / 8), .74 + .18 * math.sin(math.pi * k / 8), -.20 - .03 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(.17, .74, -.20), (.165, .45, -.15), (.17, 0, -.22)], .014, NA, seg=6),
      tube('c', c, [(-.17, .68, -.195), (0, .71, -.225), (.17, .68, -.195)], .013, NA, seg=5), tube('c', c, [(0, .71, -.225), (0, .92, -.23)], .011, NA, seg=5)]
for s in (-1, 1): ch.append(tube('c', c, [(s * .12, .44, .13), (s * .17, 0, .19)], .014, NA, seg=6))
ch.append(tube('c', c, [(.175 * math.cos(a), .42, .175 * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]], .012, NA, seg=5, closed=True))
chair = join(ch, 'dtB_cafe_chair'); chairs = []
for i, (tx, tz) in enumerate(TB):
    for q in range(4):
        a = math.pi / 4 + q * math.pi / 2 + (.0, .12, -.1)[i]; loc = (tx + .72 * math.cos(a), 0, tz + .72 * math.sin(a)); yaw = math.atan2(-math.cos(a), -math.sin(a))
        chairs.append(place(chair, DATA['kiosk'], loc, yaw) if not chairs else linked(chair, 'dtB_cafe_chair', loc, yaw))
result = {'kiosk': tris([kiosk]), 'stool': tris([stool]), 'table': tris([t1]), 'chair': tris([chair]), 'drawn_total': sum(tris([o]) for o in c.objects), 'objects': len(c.objects)}
