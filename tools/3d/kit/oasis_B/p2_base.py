# Oasis B, part 2.1: SO2 forecourt, planters, podium with a real lobby behind the glass, canopy. Local frame of the tower
# (x right, z front, y up), placed at CR. Exact sizes: assets_plan/oasis/parts.json.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/oasis_B/lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('osB_so2'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith(('osB_base', 'osB_lobby', 'k'))]
CRM, TE, BRS, OAK, OKD, ST, MA, NV, WL, LED = 'osB_cream', 'osB_teal', 'osB_brass', 'dtB_wood', 'osB_oakdark', 'dtB_quay', 'dtB_marble', 'osB_dark', 'osB_wall', 'dtB_led'
out = []
def bx(x0, y0, z0, x1, y1, z1, m, bev=.03): out.append(box('k', c, x0, y0, z0, x1, y1, z1, m, bev=bev, seg=1)); return out[-1]
b = B5()
def q(P, m, want): return b.face(LOC, [(p[0], p[2], p[1]) for p in P], m, (want[0], want[2], want[1]))     # P = [(x, y, z)], want = (x, y, z)
def cb(x0, x1, z0, z1, y0, y1, m, skip='fb'): b.box(LOC, x0, x1, z0, z1, y0, y1, m, skip=skip)           # skip: f = -z, k = +z, l, r, t, b
def rnd(x0, z0, x1, z1, r, n=3, only=(0, 1, 2, 3)):
    """Rounded rectangle, ccw in (x, z) as p7_lib wants it."""
    P = []
    for i, (cx, cz, a0) in enumerate(((x0 + r, z0 + r, math.pi), (x1 - r, z0 + r, 1.5 * math.pi), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, .5 * math.pi))):
        if i in only: P += [(cx + r * math.cos(a0 + math.pi / 2 * k / n), cz + r * math.sin(a0 + math.pi / 2 * k / n)) for k in range(n + 1)]
        else: P.append(((x0, x1, x1, x0)[i], (z0, z0, z1, z1)[i]))
    return P if area(P) > 0 else P[::-1]
XW, Z0, Z1, Z2, PY = 10.54, 13.0, 20.0, 21.65, .45
# ---- forecourt: marble field, promenade border, brass inlay, ramp with nosings
B_ = .7
q([(-XW + B_, PY, Z0), (XW - B_, PY, Z0), (XW - B_, PY, Z1 - B_), (-XW + B_, PY, Z1 - B_)], MA, (0, 1, 0))
for x0, x1, z0, z1 in ((-XW, -XW + B_, Z0, Z1), (XW - B_, XW, Z0, Z1), (-XW + B_, XW - B_, Z1 - B_, Z1)): q([(x0, PY, z0), (x1, PY, z0), (x1, PY, z1), (x0, PY, z1)], 'dtB_promenade', (0, 1, 0))
W_, I = .06, XW - B_
for x0, x1, z0, z1 in ((-I, I, Z1 - B_ - W_, Z1 - B_), (-I, -I + W_, Z0, Z1 - B_), (I - W_, I, Z0, Z1 - B_), (-2.4, -2.4 + W_, Z0, Z1 - B_), (2.4 - W_, 2.4, Z0, Z1 - B_)): cb(x0, x1, z0, z1, PY - .01, PY + .006, BRS, 'b')
q([(-XW, PY, Z1), (XW, PY, Z1), (XW, 0.004, Z2), (-XW, 0.004, Z2)], ST, (0, 1, .27))
for k in range(4):
    z = Z1 + .02 + 1.63 * k / 4; y = PY * (1 - (z - Z1) / 1.65); q([(-XW, y + .012, z), (XW, y + .012, z), (XW, y + .012 - .12 * PY / 1.65, z + .12), (-XW, y + .012 - .12 * PY / 1.65, z + .12)], CRM, (0, 1, .27)); q([(-XW, y - .03, z), (XW, y - .03, z), (XW, y + .012, z), (-XW, y + .012, z)], CRM, (0, 0, -1)); q([(-XW, y - .05, z + .12), (XW, y - .05, z + .12), (XW, y + .012 - .0327, z + .12), (-XW, y + .012 - .0327, z + .12)], CRM, (0, 0, 1))
for s in (-1, 1): q([(s * XW, 0, Z0), (s * XW, 0, Z2), (s * XW, PY, Z1), (s * XW, PY, Z0)], ST, (s, 0, 0))
# ---- planters on their solids: plinth, battered stone wall, rolled cap, soil
for s in (-1, 1):
    x0, x1 = sorted((s * 10.74, s * 13.74)); R0 = rnd(x0, 13.25, x1, 21.75, .55, 4)
    strip(b, grow(R0, -.02), 0, grow(R0, -.02), .16, CRM); strip(b, grow(R0, -.02), .16, grow(R0, -.10), .20, CRM); strip(b, grow(R0, -.10), .20, grow(R0, -.07), .62, ST)
    strip(b, grow(R0, -.07), .62, R0, .66, CRM); strip(b, R0, .66, R0, .76, CRM); strip(b, R0, .76, grow(R0, -.05), .80, CRM); strip(b, grow(R0, -.05), .80, grow(R0, -.34), .80, CRM); strip(b, grow(R0, -.34)[::-1], .66, grow(R0, -.34)[::-1], .80, CRM); flat(b, grow(R0, -.34), .68, 'dtB_soil')
# ---- podium walls (stone blocks), lobby opening x -10.2..10.2, y .45..5.2
X, Z, H7 = 17.0, 13.0, 7.0; R = rnd(-X, -Z, X, Z, 1.2, 3); n = len(R)
def isfront(i): a, e = R[i], R[(i + 1) % n]; return abs(a[1] - Z) < 1e-6 and abs(e[1] - Z) < 1e-6
P0 = grow(R, .06); strip(b, P0, 0, P0, .52, ST, skip=isfront); strip(b, P0, .52, R, .60, CRM, skip=isfront); strip(b, R, .60, R, H7, WL, skip=isfront)
F0 = 15.8                                                             # the straight part of the front wall
b.panel(LOC, -F0, F0, .60, H7, Z, [[(-10.2, .60), (10.2, .60), (10.2, 5.2), (-10.2, 5.2)]] + [[(s * 13 - 1.5, 1.3), (s * 13 + 1.5, 1.3), (s * 13 + 1.5, 4.9), (s * 13 - 1.5, 4.9)] for s in (-1, 1)], WL)
for f in b.bm.faces:                                                  # panel() looks to -b; ours is seen from +z
    if f.material_index == MATS5.index(WL) and abs(abs(f.normal.y) - 1) < 1e-4 and abs(f.calc_center_median().y + Z) < 1e-4 and f.normal.y > 0: f.normal_flip()
for s in (-1, 1):
    x0, x1 = sorted((s * 10.2, s * F0)); cb(x0, x1, Z, Z + .06, 0, .52, ST); q([(x0, .52, Z + .06), (x1, .52, Z + .06), (x1, .60, Z), (x0, .60, Z)], CRM, (0, 1, 1))
    # the window beside the lobby: reveal, frame, glass, sill, an awning
    a0, a1 = s * 13 - 1.5, s * 13 + 1.5; zi = Z - .3
    for P, w in (([(a0, 1.3, Z), (a0, 4.9, Z), (a0, 4.9, zi), (a0, 1.3, zi)], (1, 0, 0)), ([(a1, 1.3, Z), (a1, 4.9, Z), (a1, 4.9, zi), (a1, 1.3, zi)], (-1, 0, 0)), ([(a0, 4.9, Z), (a1, 4.9, Z), (a1, 4.9, zi), (a0, 4.9, zi)], (0, -1, 0)), ([(a0, 1.3, Z), (a1, 1.3, Z), (a1, 1.3, zi), (a0, 1.3, zi)], (0, 1, 0))): q(P, CRM, w)
    q([(a0, 1.3, zi), (a1, 1.3, zi), (a1, 4.9, zi), (a0, 4.9, zi)], 'osB_window', (0, 0, 1)); cb(a0 - .15, a1 + .15, Z, Z + .14, 1.14, 1.32, CRM, 'f')
    for u in (0, 1): cb(a0 + u * 2.88, a0 + u * 2.88 + .12, zi, zi + .1, 1.3, 4.9, TE)
    cb(s * 13 - .05, s * 13 + .05, zi, zi + .1, 1.3, 4.9, TE); cb(a0, a1, zi, zi + .1, 3.7, 3.8, TE, 'f'); cb(a0, a1, zi, zi + .1, 4.78, 4.9, TE, 'f'); cb(a0, a1, zi, zi + .1, 1.3, 1.42, TE, 'f')
    cb(a0 - .2, a1 + .2, Z, Z + .10, 4.9, 5.25, CRM, 'f'); cb(s * 13 - .22, s * 13 + .22, Z, Z + .17, 4.9, 5.38, CRM, 'f')
# string course and cornice right round
ledge(b, R, 5.92, .16, .26, CRM); ledge(b, R, H7 - .35, .42, .75, CRM); flat(b, R, H7 + .38, CRM)
# ---- lobby shell: x +-10.2, z 6.6..13, y .45..5.2
LX, LZ, LT = 10.2, 6.6, 5.2
q([(-LX, PY, LZ), (LX, PY, LZ), (LX, PY, Z), (-LX, PY, Z)], MA, (0, 1, 0)); q([(-LX, LT, LZ), (LX, LT, LZ), (LX, LT, Z), (-LX, LT, Z)], CRM, (0, -1, 0)); q([(-LX, PY, LZ), (LX, PY, LZ), (LX, LT, LZ), (-LX, LT, LZ)], 'dtB_lobby', (0, 0, 1))
for s in (-1, 1): q([(s * LX, PY, LZ), (s * LX, PY, Z), (s * LX, LT, Z), (s * LX, LT, LZ)], 'dtB_lobby', (-s, 0, 0))
for x0, x1 in ((-9.4, -6.3), (6.3, 9.4)):                             # slatted oak walls either side of the lifts
    q([(x0, PY + .1, LZ + .02), (x1, PY + .1, LZ + .02), (x1, 4.7, LZ + .02), (x0, 4.7, LZ + .02)], OKD, (0, 0, 1)); m_ = 13
    for k in range(m_): x = x0 + (k + .5) * (x1 - x0) / m_; cb(x - .07, x + .07, LZ + .02, LZ + .12, PY + .1, 4.7, OAK)
cb(-3.1, 3.1, LZ, LZ + .22, PY, 4.75, ST, 'fb'); cb(-3.2, 3.2, LZ, LZ + .3, 4.75, 4.9, BRS, 'f'); cb(-3.0, 3.0, LZ + .22, LZ + .24, 4.62, 4.70, LED, 'f')
for s in (-1, 1):                                                     # lift doors in brass surrounds
    x0, x1 = sorted((s * 3.65, s * 5.75)); cb(x0, x1, LZ, LZ + .12, PY, 3.25, BRS); cb(x0 + .16, (x0 + x1) / 2 - .012, LZ + .12, LZ + .14, PY, 3.05, 'dtB_steel'); cb((x0 + x1) / 2 + .012, x1 - .16, LZ + .12, LZ + .14, PY, 3.05, 'dtB_steel'); cb((x0 + x1) / 2 - .3, (x0 + x1) / 2 + .3, LZ + .12, LZ + .16, 3.36, 3.56, LED)
for z in (8.2, 10.2):
    for x in (-7.2, -2.4, 2.4, 7.2): cb(x - 1.5, x + 1.5, z - .08, z + .08, LT - .05, LT + .01, LED, 't')
# glazing: clear panes, bronze mullions, transom; the revolving door drum in the middle
GZ_ = 12.78; MU = [-10.2, -7.7, -5.2, -2.9, 2.9, 5.2, 7.7, 10.2]
for a0, a1 in zip(MU, MU[1:]):
    y0 = PY if a0 != -2.9 else 3.35; q([(a0, y0, GZ_), (a1, y0, GZ_), (a1, LT, GZ_), (a0, LT, GZ_)], 'dtB_clearglass', (0, 0, 1))
    cb(a0, a1, GZ_ - .06, GZ_ + .10, 3.28, 3.42, BRS, ''); 
    if a0 != -2.9: cb(a0, a1, GZ_ - .06, GZ_ + .10, PY, PY + .14, BRS, 'b')
for x in MU: cb(x - .055, x + .055, GZ_ - .08, GZ_ + .14, PY, LT, BRS, 'tb')
cb(-10.2, 10.2, GZ_ - .08, Z + .02, LT - .12, LT, BRS, 't')
for s in (-1, 1):                                                     # flanking swing doors with long handles
    x0, x1 = sorted((s * 1.42, s * 2.85)); q([(x0, PY, GZ_), (x1, PY, GZ_), (x1, 3.3, GZ_), (x0, 3.3, GZ_)], 'dtB_clearglass', (0, 0, 1))
    for x in (x0, x1 - .09): cb(x, x + .09, GZ_ - .04, GZ_ + .06, PY, 3.3, BRS, 'tb')
    cb(x0, x1, GZ_ - .04, GZ_ + .06, PY, PY + .22, BRS, 'b'); out.append(tube('k', c, [(s * 1.72, 1.1, GZ_ + .07), (s * 1.72, 1.12, GZ_ + .17), (s * 1.72, 2.15, GZ_ + .17), (s * 1.72, 2.17, GZ_ + .07)], .028, BRS, seg=6))
DZ, DR = 11.75, 1.32
b.lathe(LOC, 0, DZ, [(DR + .06, 3.02), (DR + .10, 3.05), (DR + .10, 3.36), (DR + .03, 3.42), (0, 3.44)], BRS, seg=24, smooth=False); b.lathe(LOC, 0, DZ, [(0, 3.03), (DR, 3.03)], CRM, seg=24, smooth=False); b.lathe(LOC, 0, DZ, [(DR + .11, 3.16), (DR + .11, 3.24)], LED, seg=24)
b.lathe(LOC, 0, DZ, [(DR + .03, PY), (DR + .03, PY + .05), (DR - .05, PY + .055), (0, PY + .012)], BRS, seg=24, smooth=False); b.lathe(LOC, 0, DZ, [(.06, PY), (.06, 3.03)], BRS, seg=8)
for a_ in [math.pi / 4 + k * math.pi / 2 for k in range(4)]:          # four wings, each a brass frame round a pane
    ca, sa = math.cos(a_), math.sin(a_); fr = ((0, DZ), (ca, sa), (-sa, ca))
    b.face(fr, [(.06, 0, PY + .1), (DR - .06, 0, PY + .1), (DR - .06, 0, 2.95), (.06, 0, 2.95)], 'dtB_clearglass', (0, 1, 0)); b.box(fr, DR - .10, DR - .04, -.025, .025, PY + .06, 3.0, BRS, skip='tb')
    for y in (PY + .06, 1.45, 2.9): b.box(fr, .05, DR - .05, -.025, .025, y, y + .08, BRS, skip='lr')
for a0, a1 in ((-.42, .42), (math.pi - .42, math.pi + .42)):          # curved side glass with posts
    for k in range(4):
        u, v = a0 + (a1 - a0) * k / 4, a0 + (a1 - a0) * (k + 1) / 4; q([(DR * math.cos(u), PY, DZ + DR * math.sin(u)), (DR * math.cos(v), PY, DZ + DR * math.sin(v)), (DR * math.cos(v), 3.03, DZ + DR * math.sin(v)), (DR * math.cos(u), 3.03, DZ + DR * math.sin(u))], 'dtB_clearglass', (math.cos(u), 0, 0))
    for u in (a0, a1): b.lathe(LOC, DR * math.cos(u), DZ + DR * math.sin(u), [(.045, PY), (.045, 3.03)], BRS, seg=6)
# ---- reception desk: a curved counter with a marble top, fluted oak front and a light line. Seen past the door on both sides.
CX, CZ, RD = 0, 6.2, 3.1; A0, A1, NS = math.radians(28), math.radians(152), 18
def arc(r, y): return [(CX + r * math.cos(A0 + (A1 - A0) * k / NS), y, CZ + r * .78 * math.sin(A0 + (A1 - A0) * k / NS)) for k in range(NS + 1)]
def band(r0, y0, r1, y1, m, want): 
    P, Q = arc(r0, y0), arc(r1, y1)
    for k in range(NS):
        a_ = A0 + (A1 - A0) * (k + .5) / NS; q([P[k], P[k + 1], Q[k + 1], Q[k]], m, (math.cos(a_) * want[0], want[1], math.sin(a_) * want[0]))
band(RD - .10, PY, RD - .10, PY + .12, NV, (1, 0)); band(RD, PY + .12, RD, 1.42, OKD, (1, 0)); band(RD + .02, 1.42, RD + .02, 1.47, LED, (1, 0)); band(RD + .10, 1.47, RD + .12, 1.56, MA, (1, 0)); band(RD + .12, 1.56, RD - .55, 1.56, MA, (0, 1)); band(RD - .55, 1.56, RD - .55, PY, OKD, (-1, 0)); band(RD + .10, 1.47, RD, 1.47, MA, (0, -1))
for k in range(NS * 2):                                               # flutes
    a_ = A0 + (A1 - A0) * (k + .5) / (NS * 2); x, z = CX + (RD + .03) * math.cos(a_), CZ + (RD + .03) * .78 * math.sin(a_); b.lathe(LOC, x, z, [(.062, PY + .13), (.062, 1.42)], OAK, seg=5)
for x, z in ((-.7, 8.35), (.95, 8.3)): cb(x - .32, x + .32, z - .03, z + .02, 1.68, 2.08, NV, ''); cb(x - .04, x + .04, z - .04, z, 1.56, 1.7, NV, '')
b.lathe(LOC, 2.15, 7.75, [(0, 1.56), (.10, 1.56), (.13, 1.70), (.08, 1.84), (.10, 1.88), (0, 1.88)], TE, seg=10)
# ---- pendants, sofas, rugs, low tables
for x, y in ((-1.7, 3.15), (0, 3.5), (1.7, 3.15)): b.lathe(LOC, x, 8.4, [(.012, y + .3), (.012, LT)], NV, seg=4); b.lathe(LOC, x, 8.4, [(.05, y + .32), (.09, y + .28), (.27, y + .04), (.28, y), (.25, y)], BRS, seg=14); b.lathe(LOC, x, 8.4, [(.25, y + .01), (.13, y - .10), (0, y - .13)], 'dtB_lampglow', seg=12)
for s in (-1, 1):
    cx = s * 7.0; b.lathe(LOC, cx, 10.4, [(0, PY + .012), (1.75, PY + .012), (1.78, PY + .002)], 'osB_rug', seg=24, smooth=False)
    for dx, dz, w, d, yaw in ((0, -1.15, 2.2, .85, 0), (s * 1.6, .1, .85, 1.0, 1)):
        x0, x1, z0, z1 = cx + dx - w / 2, cx + dx + w / 2, 10.4 + dz - d / 2, 10.4 + dz + d / 2
        bx(x0, PY + .10, z0, x1, PY + .36, z1, 'osB_sofa', .06); bx(x0 + .10, PY + .36, z0 + .16, x1 - .10, PY + .50, z1 - .02, 'osB_sofa', .06)
        if not yaw: bx(x0, PY + .30, z0, x1, PY + .86, z0 + .22, 'osB_sofa', .08); [bx(x0 + .2 + u, PY + .50, z0 + .2, x0 + .62 + u, PY + .86, z0 + .36, m, .06) for u, m in ((.05, 'osB_ochre'), (1.2, CRM))]
        else: xa, xb = sorted((s * (abs(cx) + 1.6 + .43), s * (abs(cx) + 1.6 + .21))); bx(xa, PY + .30, z0, xb, PY + .84, z1, 'osB_sofa', .08)
        for u in (x0 + .1, x1 - .1): b.lathe(LOC, u, z1 - .1, [(.03, PY), (.03, PY + .12)], BRS, seg=5)
    b.lathe(LOC, cx, 10.5, [(.22, PY), (.05, PY + .04), (.04, PY + .36), (.46, PY + .38), (.48, PY + .41), (0, PY + .42)], MA, seg=16, smooth=False)
# ---- canopy: rounded plate, teal fascia with brass lines, oak soffit with slats and downlights, two turned columns
CNP = rnd(-11.9, 12.0, 11.9, 20.6, 1.6, 5, only=(2, 3)); IN_ = grow(CNP, -.35); IN_ = [(x, max(12.0, z)) for x, z in IN_]
flat(b, CNP, 5.80, 'dtB_roof'); O2 = grow(CNP, .08)
back = lambda i: CNP[i][1] < 12.01 and CNP[(i + 1) % len(CNP)][1] < 12.01
strip(b, CNP, 5.08, CNP, 5.66, TE, skip=back); strip(b, O2, 5.00, O2, 5.09, BRS, skip=back); strip(b, O2, 5.09, CNP, 5.10, BRS, skip=back); strip(b, CNP, 5.62, O2, 5.64, CRM, skip=back); strip(b, O2, 5.64, O2, 5.80, CRM, skip=back); strip(b, O2, 5.80, CNP, 5.81, CRM, skip=back); strip(b, IN_, 5.02, O2, 5.00, CRM, skip=back)
for t in geometry.tessellate_polygon([[Vector((p[0], p[1], 0)) for p in IN_]]): b.face(LOC, [(IN_[i][0], IN_[i][1], 5.06) for i in t], OAK, (0, 0, -1))
for k in range(22):
    x = -11 + 22 * k / 21; z1 = 20.1 if abs(x) < 10.2 else 19.3; cb(x - .05, x + .05, 13, z1, 4.99, 5.06, OKD, 't')
for x in (-8.4, -5.0, -1.7, 1.7, 5.0, 8.4):
    for z in (14.8, 18.2): b.lathe(LOC, x, z, [(.17, 4.985), (.20, 4.97), (.20, 5.0)], BRS, seg=10); b.lathe(LOC, x, z, [(0, 4.982), (.17, 4.982)], LED, seg=10, smooth=False)
for s in (-1, 1):
    b.lathe(LOC, s * 10.2, 19.6, [(.36, PY), (.36, PY + .10), (.30, PY + .16), (.33, PY + .24), (.24, PY + .34), (.215, PY + .5), (.20, 2.6), (.19, 4.25), (.24, 4.33), (.20, 4.40), (.21, 4.55), (.34, 4.85), (.36, 5.02)], CRM, seg=16, mats=[CRM] * 8 + [BRS, BRS, CRM, CRM])
bx(-2.35, 5.0, 20.5, 2.35, 6.32, 20.78, TE, .06); bx(-2.42, 4.96, 20.48, 2.42, 5.06, 20.82, BRS, .02); bx(-2.42, 6.28, 20.48, 2.42, 6.38, 20.82, BRS, .02)
out.append(text('k', c, 'SO2', .92, (0, 5.67, 20.78), 'osB_sign', depth=.10, bold=.012, res=7))
out.append(text('k', c, 'SO2', .70, (0, 4.16, 6.82), 'osB_sign', depth=.06, bold=.012, res=5))
# lanterns on the piers
for s in (-1, 1): 
    x = s * 10.85; b.lathe(LOC, x, 13.16, [(.0, 2.55), (.10, 2.62), (.12, 2.68), (.13, 3.22), (.17, 3.26), (.05, 3.42), (0, 3.5)], BRS, seg=8, mats=[BRS, BRS, 'dtB_lampglow', BRS, BRS, BRS], smooth=False); cb(x - .05, x + .05, 13.0, 13.16, 3.3, 3.38, BRS)
o1 = b.done('k', c); base = place(join(out + [o1], 'osB_base'), CR)
sz = [round(v, 3) for v in (min(v.co.x for v in base.data.vertices), max(v.co.x for v in base.data.vertices), min(-v.co.y for v in base.data.vertices), max(-v.co.y for v in base.data.vertices), min(v.co.z for v in base.data.vertices), max(v.co.z for v in base.data.vertices))]
say(tris=tris([base]), local_bounds_x_z_y=sz, mats=len(base.data.materials), degenerate=sum(p.area < 1e-8 for p in base.data.polygons)); save('so2 base')
