# Damac B, part 3: the four townhouse types (footprint +-4 x +-5.5, front +z), LOD0 and LOD1. Collision is the footprint; at
# ground level nothing stands out more than 12 cm. Collection dm_houses: H_a, H_b, H_c, H_d + _1.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/damac_B/lib.py')).read(), L); globals().update({k: v for k, v in L.items() if not k.startswith('__')})
P, H_ = 'dmB_paint', 'dmB_hplaster'
CORN = [(0, 0), (.10, .04), (.10, .14), (.20, .20), (.20, .34)]
BAND = [(0, 0), (.09, .03), (.09, .17), (0, .22)]
X, Z = 3.92, 5.40
R4 = lambda u0, v0, u1, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def plinth(b, gaps=()):
    """Stone plinth .5 high round the body, broken at front openings [(u0, u1)]."""
    e = .08; F = front(Z); xs = [-X - e]
    for a, c in sorted(gaps): xs += [a, c]
    xs.append(X + e)
    for a, c in zip(xs[::2], xs[1::2]): b.cb('dmB_stone', F, a, 0, -.05, c, .5, e, .035, bottom=False)
    for G_ in (right(X), left(X)): b.cb('dmB_stone', G_, -Z - e, 0, -.05, Z + e, .5, e, .035, bottom=False)
    b.cb('dmB_stone', back(-Z), -X - e, 0, -.05, X + e, .5, e, .035, bottom=False)
def quoins(b, y0, y1, xs=(-X, X), sides=True):
    if b.lod: return
    n = int((y1 - y0) / (.60 if b.mid else .42))
    for k in range(n):
        w = .46 if k % 2 == 0 else .30; y = y0 + (y1 - y0) * k / n; h = (y1 - y0) / n - .03; e = .05
        for x in xs:
            a, c = (x - e, x + w) if x < 0 else (x - w, x + e); b.cb('dmB_stone', front(Z), a, y, -.05, c, y + h, e, .025)
            if sides and x in (-X, X):                                                      # the stones turn the corner; the back corners too
                G_ = right(X) if x > 0 else left(X); q = .76 - w; f = -1 if x > 0 else 1; u0, u1 = sorted((f * (Z + e), f * (Z - q))); b.cb('dmB_stone', G_, u0, y, -.05, u1, y + h, e, .025)
                if not b.mid: u0, u1 = sorted((-f * (Z + e), -f * (Z - w))); b.cb('dmB_stone', G_, u0, y, -.05, u1, y + h, e, .025)
def sides(b, y1, up=(3.85,), ups=1.55):
    """Sides and back dressed like the front: framed windows with shutters and lintels on both floors, flower boxes, a climber."""
    for i, F in enumerate((right(X), left(X))):
        us = ((-2.75, 0, 2.6) if i == 0 else (-2.6, .1, 2.75)); hs = []
        for v in up:
            for k, u in enumerate(us): hs.append(b.window(F, u, v, 1.05, ups, 'shut' if k != 1 else None, box='pink' if k == 1 else None))
        hs += [b.window(F, us[0], 1.0, 1.15, 1.6, 'shut'), b.window(F, us[2] - .25, 1.0, 1.5, 1.6, box='pink' if i else None)]
        b.wall(H_, F, R4(-Z, .4, Z, y1), hs, .15); u = us[1] - .35
        b.climber(F, [(u, .5, .38), (u + .12, 1.25, .42), (u - .10, 2.0, .42), (u + .05, 2.75, .36)] if i == 0 else [(us[1] + .2, .5, .40), (us[1] + .1, 1.3, .40), (us[1] + .3, 2.05, .34)], dens=.8)
    F = back(-Z); hs = [b.window(F, u, v, 1.25, ups, 'shut', box='pink' if u < 0 else None) for v in up for u in (-2.2, 2.2)] + [b.window(F, 0, v + .1, .8, 1.2) for v in up] + [b.window(F, -2.2, .95, 1.7, 1.65, 'shut'), b.door(F, 1.6, 1.15, 2.2, 'teal', arch=False, lamp=True, surround=.16)]
    b.wall(H_, F, R4(-X, 0, X, y1), hs, .15); b.awning(F, .8, 2.4, 2.92, .75, .36)
    if not b.lod: b.pot(-.75, 0, -Z - .28, .9)
def path(b, u, w=1.3, z1=7.5):
    """Three stepping slabs from the door to the footway, 3 cm proud."""
    n = 3; g = (z1 - Z) / n; b.box('dmB_stone', u - w / 2 - .22, 0, Z - .1, u + w / 2 + .22, .05, Z + .44, .02); b.box('dmB_stone', u - w / 2 - .08, .05, Z - .1, u + w / 2 + .08, .10, Z + .24, .02)       # two low steps at the door
    for k in range(n): b.box('dmB_stone', u - w / 2, 0, Z + g * k + .06, u + w / 2, .03, Z + g * (k + 1) - .04, .02)


def A(lod):
    """Hip villa: stone-arched door on the right, one big arched window, a balcony with French doors."""
    b = B(lod, 3); F = front(Z); y1 = 6.75
    hs = [b.door(F, 2.1, 1.25, 1.95, 'woodl', arch=True, scol='stone'), b.window(F, -1.6, .95, 2.2, 1.55, head='arch', box='pink'),
          b.window(F, -1.6, 3.8, 1.5, 2.05, 'shut', sill=False, head='arch', cell=3), b.window(F, 2.1, 4.35, 1.15, 1.5, 'shut', box='pink')]
    b.wall(H_, F, R4(-X, .0, X, y1), hs); sides(b, y1); plinth(b, [(1.2, 3.0)]); quoins(b, .5, 3.3); quoins(b, 3.62, 6.4)
    b.cornice(-X, -Z, X, Z, 3.36, BAND); b.cornice(-X, -Z, X, Z, y1 - .3, CORN)
    b.balcony(F, -2.75, -.45, 3.8, .85)
    b.hip(-X, -Z, X, Z, y1 + .10, 2.35)
    b.climber(F, [(3.62, .5, .40), (3.68, 1.3, .42), (3.5, 2.1, .46), (3.62, 2.95, .45), (3.45, 3.7, .40), (3.0, 3.75, .32)], dens=.8)
    if lod == 0: b.box('dmB_hplaster', 1.2, 7.4, -2.9, 1.9, 9.2, -2.2, .04); b.box(P, 1.1, 9.2, -3.0, 2.0, 9.34, -2.1, .04, 'trim'); b.cb(P, front(-2.2), 1.3, 8.8, 0, 1.8, 9.1, .01, 0, 'iron')
    path(b, 2.1); b.pot(.95, 0, Z + .42, 1.15); return b


def Dt(lod):
    """Garage house: timber garage, striped awning over the door, a long timber balcony under a deep eave."""
    b = B(lod, 5); F = front(Z); y1 = 6.4
    hs = [b.door(F, 2.45, 1.15, 2.25, 'teal', arch=False, lamp=True)]
    a, c, t = -3.3, .55, 2.35; g = [(a, 0), (c, 0), (c, t), (a, t)]; hs.append(g)
    d = -.35 if lod == 0 else .012
    n = 5
    for k in range(n): b.cb(P, F, a, t * k / n + .01, d - .04, c, t * (k + 1) / n - .015, d, .03 if lod == 0 else 0, 'wood', bottom=False)
    if lod == 0:
        for u in (a + .5, (a + c) / 2, c - .5): b.cb('dmB_pane', F, u - .32, t * .82, d, u + .32, t * .97, d + .02, 0)
    b.cb('dmB_stone', F, a - .25, t, -.02, c + .25, t + .34, .10, .035); 
    for p in (a - .25, c): b.cb('dmB_stone', F, p, 0, -.02, p + .25, t, .10, .03, bottom=False)
    for u in (-2.6, 0, 2.6): hs.append(b.window(F, u, 3.55, 1.25, 2.1, 'shut' if u else None, sill=False))
    b.wall(H_, F, R4(-X, 0, X, y1), hs, .35 if False else .16); plinth(b, [(a - .25, c + .25), (1.6, 3.3)])
    rise = 2.1; hb = Z + .5; sl = math.hypot(hb, rise)
    sides(b, y1)
    for Fs in (right(X), left(X)):                                                        # gable triangles
        yy = lambda u: y1 + .02 + rise * (1 - abs(u) / hb); b.wall(H_, Fs, [(-Z, y1 - .05), (Z, y1 - .05), (Z, yy(Z)), (0, yy(0)), (-Z, yy(Z))])
        if lod == 0: b.cb(P, Fs, -.45, 6.75, 0, .45, 7.5, .06, .04, 'trim'); b.cb(P, Fs, -.33, 6.87, .03, .33, 7.38, .065, 0, 'iron')
    x0, x1 = -X - .35, X + .35; W = x1 - x0; s, c_ = rise / sl, hb / sl
    b.slope((x0, y1 + .02, hb), (1, 0, 0), (0, s, -c_), W, lambda u: sl); b.slope((x1, y1 + .02, -hb), (-1, 0, 0), (0, s, c_), W, lambda u: sl); b.ridge((x0, y1 + rise + .04, 0), (x1, y1 + rise + .04, 0))
    for zs in (1, -1):                                                                      # eave board and verge
        V = [(x0, y1 - .1, zs * hb), (x1, y1 - .1, zs * hb), (x1, y1 + .02, zs * hb), (x0, y1 + .02, zs * hb), (x0, y1 - .1, zs * Z * .98), (x1, y1 - .1, zs * Z * .98)]
        b.paint('woodl', V, [[0, 1, 2, 3], [4, 5, 1, 0]] if zs > 0 else [[3, 2, 1, 0], [0, 1, 5, 4]])
        for xe, fl in ((x0, zs > 0), (x1, zs < 0)):
            q = [(xe, y1 - .12, zs * hb), (xe, y1 + rise - .12, 0), (xe, y1 + rise + .06, 0), (xe, y1 + .06, zs * hb)]; b.paint('woodl', q, [[0, 1, 2, 3]]); b.paint('woodl', [(x - math.copysign(.03, x), y, z) for x, y, z in q], [[3, 2, 1, 0]])
    b.cornice(-X, -Z, X, Z, 3.02, BAND)
    v, dd = 3.5, 1.0; b.cb(P, F, -3.85, v - .16, 0, 3.85, v, dd, .03, 'woodl')                       # timber balcony
    ps = [-3.75, -1.25, 1.25, 3.75]
    for u in ps:
        b.cb(P, F, u - .07, v, dd - .16, u + .07, y1 - .1, dd - .02, .02, 'wood', back=True)
        if lod == 0: b.add(P, [F(u - .06, v - .16, .02), F(u + .06, v - .16, .02), F(u + .06, v - .75, .02), F(u - .06, v - .75, .02), F(u - .06, v - .16, dd - .15), F(u + .06, v - .16, dd - .15)], [[3, 2, 5, 4], [3, 4, 0], [2, 1, 5]], 'wood')
    b.cb(P, F, -3.82, v + .92, dd - .15, 3.82, v + 1.02, dd - .01, .02, 'wood', back=True); b.cb(P, F, -3.82, v + .12, dd - .12, 3.82, v + .19, dd - .05, 0, 'wood', back=True)
    if lod == 0:
        for k in range(19 if b.mid else 38):
            u = -3.7 + k * (.41 if b.mid else .2); b.cb(P, F, u - .025, v + .19, dd - .105, u + .025, v + .92, dd - .065, 0, 'woodl', back=True, bottom=False)
    for u in (-2.5, 2.5): b.flowerbox(lambda a_, b_, c__=0: F(a_, b_, c__ + dd), u, v + .75, 1.1, 'pink')
    quoins(b, .5, 2.95, sides=True); b.awning(F, 1.65, 3.25, 3.02, .95, .42)
    path(b, 2.45); b.pot(1.35, 0, Z + .40, 1.0); return b


def Bt(lod):
    """Terrace house: three storeys, a two-arch loggia, a stone balcony, a roof room with a pergola terrace in front."""
    b = B(lod, 8); F = front(Z); y1 = 6.75; rec = 1.25
    ar = lambda u, w, t: [(u - w / 2, 0), (u + w / 2, 0), (u + w / 2, t)] + [(u + math.cos(k / 10 * math.pi) * w / 2, t + math.sin(k / 10 * math.pi) * w / 2) for k in range(1, 10)] + [(u - w / 2, t)]
    A1, A2 = ar(-1.95, 2.5, 1.7), ar(1.45, 2.9, 1.5)
    hs = [A1, A2, b.window(F, -2.45, 4.0, 1.15, 1.95, 'shut', sill=False), b.window(F, 0, 3.6, 1.5, 2.3, None, sill=False, head='arch', cell=5), b.window(F, 2.45, 4.0, 1.15, 1.95, 'shut', sill=False)]
    if lod == 0:
        b.wall(H_, F, R4(-X, 0, X, y1), hs, .16); Fi = front(Z - rec)
        for h in (A1, A2):                                                                  # deep loggia behind the arches
            V = [F(*p, -.16) for p in h] + [F(*p, -rec) for p in h]; n = len(h); b.add(H_, V, [[k, (k + 1) % n, (k + 1) % n + n, k + n] for k in range(1, n)]); 
        b.quad('dmB_cement', flat(.03), -3.2, -(Z - .02), 2.9, -(Z - rec)); 
        hi = [b.door(Fi, 1.45, 1.2, 2.2, 'woodl', arch=False, lamp=True), b.window(Fi, -1.95, .9, 1.6, 1.5, cell=1)]; b.wall(H_, Fi, R4(-X, 0, X, 3.2), hi, .12)
    else:
        b.wall(H_, F, R4(-X, 0, X, y1))
        for h in (A1, A2): b.add(P, [F(*p, .015) for p in h], [list(range(len(h)))], (.16, .11, .07))
        b.pane(F, -2.5, .9, -1.4, 2.3, .03, 1); b.quad(P, F, .95, 0, 2.0, 2.2, .03, 'woodl')
    b.arch(F, -1.95, 1.7, 1.25, 1.25, .22, .08, 'stone'); b.arch(F, 1.45, 1.5, 1.45, 1.45, .22, .08, 'stone')
    for u in (-3.42, -.35, 3.15): b.cb('dmB_stone', F, u - (.22 if abs(u) > 1 else .32), 0, -.03, u + (.22 if abs(u) > 1 else .32), 1.5, .08, .03, bottom=False)
    sides(b, y1, (4.0,), 1.5); quoins(b, 2.0, 6.3, ()) ; b.cornice(-X, -Z, X, Z, 3.36, BAND) if 0 else [b.cb(P, G_, -Z - .05, 3.36, -.02, Z + .05, 3.56, .09, .03, 'trim') for G_ in (right(X), left(X))]
    e = .08
    for G_ in (right(X), left(X)): b.cb('dmB_stone', G_, -Z - e, 0, -.05, Z + e, .5, e, .035, bottom=False)
    b.balcony(F, -3.6, 3.6, 3.55, .95, .95, kind='stone', boxes=False)
    b.cornice(-X, -Z, X, Z, y1 - .3, CORN)
    # terrace deck, parapet, roof room
    y2 = y1 + .05; b.quad('dmB_paving', flat(y2), -X - .1, -Z - .1, X + .1, Z + .1); pt = .22
    for a0, z0, a1, z1 in ((-X, Z - pt, X, Z), (-X, .2, -X + pt, Z - pt), (X - pt, .2, X, Z - pt)):
        b.box(H_, a0, y2, z0, a1, y2 + .80, z1, .02); b.box(P, a0 - .05, y2 + .80, z0 - .05, a1 + .05, y2 + .92, z1 + .05, .03, 'trim', bottom=True)
    zr = .4; Fr = front(zr); yr = 9.75
    b.wall(H_, Fr, R4(-X, y2, X, yr), [b.window(Fr, -1.9, y2 + .05, 1.9, 2.1, None, sill=False, cell=2), b.window(Fr, 1.9, y2 + .75, 1.3, 1.4, 'shut')])
    for Fs, sg in ((right(X), 1), (left(X), -1)): b.wall(H_, Fs, [(-zr if sg > 0 else -Z, y2 - .1), (Z if sg > 0 else zr, y2 - .1), (Z if sg > 0 else zr, yr), (-zr if sg > 0 else -Z, yr)], [b.window(Fs, sg * 2.6, y2 + .8, 1.0, 1.3, fine=False)], .15)
    b.wall(H_, back(-Z), R4(-X, y2 - .1, X, yr), [b.window(back(-Z), 0, y2 + .8, 1.4, 1.3, fine=False)], .15)
    b.cornice(-X, -Z, X, zr, yr - .28, CORN); b.quad('dmB_paving', flat(yr + .02), -X - .15, -zr - .15, X + .15, Z + .15)
    for (a0, z0, a1, z1) in ((-X, zr - .2, X, zr), (-X, -Z, X, -Z + .2), (-X, -Z + .2, -X + .2, zr - .2), (X - .2, -Z + .2, X, zr - .2)): b.box(H_, a0, yr, z0, a1, yr + .55, z1, .03)
    for x in (-3.4, 0, 3.4): b.box(P, x - .08, y2 + (.92 if abs(x) > 1 else .92), Z - .19, x + .08, y2 + 2.45, Z - .03, .02, 'wood')      # pergola
    b.box(P, -3.7, y2 + 2.45, Z - .2, 3.7, y2 + 2.63, Z - .02, .025, 'wood', bottom=True); b.box(P, -3.7, y2 + 2.45, zr, 3.7, y2 + 2.63, zr + .14, .025, 'wood', bottom=True)
    for k in range(9 if lod == 0 else 4):
        x = -3.5 + 7 * k / (8 if lod == 0 else 3); b.box(P, x - .05, y2 + 2.63, zr - .05, x + .05, y2 + 2.77, Z + .35, .015, 'woodl', bottom=True)
    for (x, z_) in ((-3.0, Z - .5), (-1.2, Z - .45), (2.6, Z - .5)): b.tuft((x, y2 + 2.7, z_), .55, .38, 'pink')
    b.climber(F, [(-3.68, .6, .36), (-3.6, 1.6, .42), (-3.7, 2.6, .42), (-3.55, 3.5, .40)], dens=.8)
    path(b, 1.45); return b


def Ct(lod):
    """Gable house: the gable faces the street, a triple arcade porch, French doors with a small balcony, a round attic window."""
    b = B(lod, 12); F = front(Z); y1 = 6.2; rec = 1.3; hw = X + .38; rise = 2.55; sl = math.hypot(hw, rise)
    yy = lambda u: y1 + rise * (1 - abs(u) / hw); r = .92; us = (-2.35, 0, 2.35); t = 1.65
    ar = lambda u: [(u - r, 0), (u + r, 0), (u + r, t)] + [(u + math.cos(k / 8 * math.pi) * r, t + math.sin(k / 8 * math.pi) * r) for k in range(1, 8)] + [(u - r, t)]
    rd_ = [(math.cos(k / 12 * 2 * math.pi) * .42, 7.35 + math.sin(k / 12 * 2 * math.pi) * .42) for k in range(12)]
    hs = [ar(u) for u in us] + [b.window(F, -2.45, 4.05, 1.1, 1.45, 'shut', box='pink'), b.window(F, 0, 3.55, 1.45, 2.05, 'shut' if False else None, sill=False, cell=7), b.window(F, 2.45, 4.05, 1.1, 1.45, 'shut', box='pink')]
    out = [(-X, 0), (X, 0), (X, yy(X)), (0, yy(0)), (-X, yy(X))]
    if lod == 0:
        b.wall(H_, F, out, hs + [rd_]); Fi = front(Z - rec); b.quad('dmB_pane', F, -.42, 6.93, .42, 7.77, -.14, uv=[(.02, .52), (.23, .52), (.23, .98), (.02, .98)])
        for k in range(12):
            a0, a1 = k / 12 * 2 * math.pi, (k + 1) / 12 * 2 * math.pi; p = lambda a, q: (math.cos(a) * q, 7.35 + math.sin(a) * q); q = [p(a0, .42), p(a0, .58), p(a1, .58), p(a1, .42)]
            b.add(P, [F(*x, 0) for x in q] + [F(*x, .06) for x in q], [[4, 5, 6, 7], [1, 2, 6, 5], [3, 0, 4, 7]], 'trim')
        for u in us:
            h = ar(u); n = len(h); V = [F(*p, -.16) for p in h] + [F(*p, -rec) for p in h]; b.add(H_, V, [[k, (k + 1) % n, (k + 1) % n + n, k + n] for k in range(1, n)])
        b.quad('dmB_cement', flat(.03), -3.4, -(Z - .02), 3.4, -(Z - rec))
        hi = [b.door(Fi, 0, 1.15, 2.2, 'teal', arch=False, lamp=False)] + [b.window(Fi, u, .8, 1.2, 1.6) for u in (-2.35, 2.35)]; b.wall(H_, Fi, R4(-X, 0, X, 3.0), hi, .12)
    else:
        b.wall(H_, F, out)
        for u in us: b.add(P, [F(*p, .015) for p in ar(u)], [list(range(11 - 1 + 0))] if False else [list(range(len(ar(u))))], (.17, .115, .07))
        b.quad(P, F, -.55, 0, .55, 2.1, .03, 'teal'); b.pane(F, -2.9, .8, -1.8, 2.2, .03, 1); b.pane(F, 1.8, .8, 2.9, 2.2, .03, 5)
        b.quad(P, F, -.42, 6.95, .42, 7.75, .02, 'iron')
    for u in us: b.arch(F, u, t, r, r, .2, .08, 'trim')
    for u in (-3.6, -1.175, 1.175, 3.6): b.cb('dmB_stone', F, u - .27, 0, -.02, u + .27, t - .04, .08, .03, bottom=False); b.cb(P, F, u - .33, t - .04, 0, u + .33, t + .12, .13, .03, 'trim')
    b.balcony(F, -.95, .95, 3.55, .7, .95); quoins(b, 3.4, 6.0)
    b.climber(F, [(3.62, 1.9, .34), (3.6, 2.6, .38), (3.5, 3.3, .36), (3.3, 3.75, .28)], dens=.8)
    sides(b, y1); e = .08
    for G_ in (right(X), left(X)): b.cb('dmB_stone', G_, -Z - e, 0, -.05, Z + e, .5, e, .035, bottom=False)
    b.wall(H_, back(-Z), [(-X, y1 - .02), (X, y1 - .02), (X, yy(X)), (0, yy(0)), (-X, yy(X))])
    b.cornice(-X, -Z, X, Z, 3.12, BAND)
    z0, z1 = -Z - .35, Z + .42; Ln = z1 - z0; s, c_ = rise / sl, hw / sl
    b.slope((hw, y1, z1), (0, 0, -1), (-c_, s, 0), Ln, lambda u: sl); b.slope((-hw, y1, z0), (0, 0, 1), (c_, s, 0), Ln, lambda u: sl); b.ridge((0, y1 + rise + .04, z1), (0, y1 + rise + .04, z0))
    for sx in (1, -1):
        V = [(sx * hw, y1 - .12, z1), (sx * hw, y1 - .12, z0), (sx * hw, y1 + .02, z0), (sx * hw, y1 + .02, z1), (sx * X * .98, y1 - .12, z1), (sx * X * .98, y1 - .12, z0)]; b.paint('woodl', V, [[0, 1, 2, 3], [5, 1, 0, 4]] if sx > 0 else [[3, 2, 1, 0], [4, 0, 1, 5]])
    for ze, sg in ((z1, 1), (z0, -1)):                                                     # barge boards under the verge
        for sx in (1, -1):
            q = [(sx * hw, y1 - .16, ze), (0, y1 + rise - .16, ze), (0, y1 + rise + .05, ze), (sx * hw, y1 + .05, ze)]; b.paint('trim', q, [[0, 1, 2, 3]] if sx * sg < 0 else [[3, 2, 1, 0]]); b.paint('trim', [(x, y, z - sg * .03) for x, y, z in q], [[3, 2, 1, 0]] if sx * sg < 0 else [[0, 1, 2, 3]])
            if lod == 0: b.paint('trim', [(sx * hw, y1 - .16, ze), (0, y1 + rise - .16, ze), (0, y1 + rise - .16, sg * Z), (sx * hw, y1 - .16, sg * Z)], [[0, 1, 2, 3], [3, 2, 1, 0]])
    path(b, 0, 1.5); b.pot(-1.18, 0, Z + .36, 1.0); b.pot(1.18, 0, Z + .36, 1.0); return b


if __name__ == '__main__' or globals().get('RUN', 1):
    c = coll('dm_houses')                      # H_x (0-20 m), H_x_1 (middle, to ~65 m: the same house with plain edges), H_x_2 comes from p5_far.py
    for n, fn in (('a', A), ('b', Bt), ('c', Ct), ('d', Dt)):
        for lev in (0, 1):
            L['MID'] = lev == 1; o = fn(0).obj('H_%s%s' % (n, '_1' if lev else ''), c); L['MID'] = False; print('HOUSE', o.name, tris(o), bbox(o), len(o.data.materials))
