# Cars for Our Little World: smooth subdivision bodies, projected glass / lamps / trim, real wheel wells, alloy wheels, 3 LODs.
import sys, os, math, json, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import *

OUT = sys.argv[sys.argv.index('--') + 1]
GLASS = ('#0b0f14', .05, .1, 0., 0.); DARK = ('#101113', .8, 0., 0., 0.); GLOSSK = ('#08090a', .22, .2, 0., 0.)
CHROME = ('#d6dae0', .2, 1., 0., 0.); HEAD = ('#f2f6fb', .08, .2, 1., 0.); TAIL = ('#b3060a', .18, .1, 1., 1.)
HEAD2 = ('#8f99a6', .12, .85, .25, 0.); TAIL2 = ('#5e0608', .15, .2, .35, 1.); SEAM = ('#050506', .9, 0., 0., 0.)

SPECS = {
 'sedan': dict(L=4.86, W=1.84, R=.335, zf=1.45, zr=-1.37, y0=.19, belt=.985, wedge=.04, tum=.44, flare=.022, cpil=.17, rear='slope',
    ts=[0, .018, .07, .165, .20, .285, .37, .46, .555, .60, .70, .737, .80, .88, .95, .988, 1],
    ty=[.80, .975, 1.035, 1.055, 1.10, 1.33, 1.435, 1.458, 1.44, 1.385, 1.12, 1.035, 1.0, .955, .865, .765, .64],
    hl=dict(y=.70, u=(-.30, .30), h=(.032, .05), sweep=.10), tl=dict(y=.91, u=(-.30, .30), h=(.045, .04), sweep=.02),
    grille=dict(y=(.50, .70), w=(.52, .40), slats=5, chrome=True), trim=CHROME, doors=4, sunroof=True, exhaust=2),
 'suv': dict(L=5.0, W=1.98, R=.40, zf=1.52, zr=-1.38, y0=.30, belt=1.225, wedge=.02, tum=.24, flare=.04, cpil=.10, rear='hatch',
    ts=[0, .015, .045, .075, .11, .20, .40, .56, .62, .69, .735, .80, .88, .95, .988, 1],
    ty=[.96, 1.21, 1.31, 1.72, 1.845, 1.895, 1.90, 1.875, 1.80, 1.50, 1.31, 1.275, 1.24, 1.165, 1.04, .88],
    hl=dict(y=1.0, u=(-.26, .30), h=(.055, .065), sweep=.02), tl=dict(y=1.17, u=(-.05, .30), h=(.14, .12), sweep=0.),
    grille=dict(y=(.66, 1.0), w=(.60, .54), slats=6, chrome=True), trim=CHROME, doors=4, sunroof=True, rails=True, clad=True, exhaust=1),
 'hatch': dict(L=4.20, W=1.79, R=.32, zf=1.26, zr=-1.36, y0=.19, belt=.995, wedge=.05, tum=.40, flare=.02, cpil=.10, rear='hatch',
    ts=[0, .015, .05, .09, .16, .30, .48, .56, .61, .715, .76, .83, .90, .955, .988, 1],
    ty=[.80, 1.0, 1.065, 1.30, 1.43, 1.47, 1.468, 1.45, 1.39, 1.11, 1.04, 1.0, .95, .87, .77, .64],
    hl=dict(y=.725, u=(-.26, .30), h=(.04, .058), sweep=.10), tl=dict(y=.98, u=(-.16, .30), h=(.07, .06), sweep=.03),
    grille=dict(y=(.56, .68), w=(.46, .40), slats=3, chrome=False), trim=GLOSSK, doors=4, spoiler='roof', exhaust=1),
 'coupe': dict(L=4.50, W=1.90, R=.345, zf=1.33, zr=-1.27, y0=.165, belt=.90, wedge=.05, tum=.52, flare=.045, cpil=.12, rear='slope',
    ts=[0, .02, .07, .15, .22, .33, .44, .52, .58, .70, .745, .82, .90, .955, .988, 1],
    ty=[.76, .925, .985, 1.02, 1.10, 1.25, 1.288, 1.28, 1.24, .98, .93, .90, .85, .77, .68, .56],
    hl=dict(y=.62, u=(-.28, .32), h=(.028, .045), sweep=.14), tl=dict(y=.86, u=(-.40, .30), h=(.028, .034), sweep=.0),
    grille=dict(y=(.33, .50), w=(.62, .50), slats=3, chrome=False), trim=GLOSSK, doors=2, spoiler='duck', exhaust=2, lightbar=True),
}
STATIONS = [0, .008, .028, .06, .10, .165, .21, .285, .37, .46, .555, .61, .70, .745, .81, .88, .94, .972, .992, 1.0]

def setup(S):
    S['_top'] = pchip(S['ts'], S['ty']); S['ra'] = S['R'] + .055
def zof(S, s): return -S['L'] / 2 + s * S['L']
def sof(S, z): return (z + S['L'] / 2) / S['L']
def beltf(S, s): return S['belt'] + S['wedge'] * (.5 - s)
def halfw(S, s):
    u = (s - .5) * 2; k = .20 if u > 0 else .15
    w = S['W'] / 2 * (1 - k * abs(u) ** 3.6)
    w *= 1 - .06 * sstep(.965, 1., s) - .05 * sstep(.035, 0., s)
    return w
def bottom(S, s): return S['y0'] + .10 * sstep(.92, 1., s) + .09 * sstep(.07, 0., s)
def hcab(S, s): return max(0., S['_top'](s) - min(beltf(S, s), S['_top'](s)))
def cabf(S, s): return sstep(.07, .26, hcab(S, s))
def ring(S, s):
    w = halfw(S, s); yt = S['_top'](s); yb = min(beltf(S, s), yt); y0 = min(bottom(S, s), yb - .14); h = yt - yb; cab = cabf(S, s); z = zof(S, s)
    fl = S['flare'] * max(math.exp(-((z - zw) / (S['R'] + .16)) ** 4) for zw in (S['zf'], S['zr'])); tum = S['tum']
    a = [(0, y0), (.78 * w, y0), (.965 * w, y0 + .07), (w + fl, y0 + .45 * (yb - y0)), (.99 * w + fl, yb - .10), (.955 * w, yb - .028), (.86 * w, yt - .004), (.62 * w, yt + .012), (.3 * w, yt + .02), (0, yt + .022)]
    rx = .955 * w - tum * .93 * h
    b = [(0, y0), (.78 * w, y0), (.965 * w, y0 + .07), (w + fl, y0 + .45 * (yb - y0)), (.99 * w + fl, yb - .07), (.955 * w, yb), (.955 * w - tum * .5 * h, yb + .5 * h), (rx, yb + .93 * h), (.5 * rx, yt + .004), (0, yt + .014)]
    return [(lerp(p[0], q[0], cab), lerp(p[1], q[1], cab)) for p, q in zip(a, b)]
def railx(S, s): return ring(S, s)[7][0]

def body_hi(S, level, cutit=True):
    """Subdivided, arch-cut body. Returns blender object (faces: mat 0 paint, 1 wheel well)."""
    NR = 10; M = NR * 2 - 2; verts = []; faces = []
    for s in STATIONS:
        r = ring(S, s); full = r + [(-x, y) for (x, y) in reversed(r[1:NR - 1])]
        for (x, y) in full: verts.append((x, y, zof(S, s)))
    n = len(STATIONS)
    for i in range(n - 1):
        for j in range(M): faces.append((i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M, (i + 1) * M + j))
    faces.append(tuple(range(M))); faces.append(tuple((n - 1) * M + j for j in range(M)))
    o = raw_object('cage', verts, faces); fix_normals(o)
    bm = bmesh.new(); bm.from_mesh(o.data); cl = bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
    for e in bm.edges:
        a, b = e.verts[0].index, e.verts[1].index; ia, ja = divmod(a, M); ib, jb = divmod(b, M)
        if ja == jb and ia != ib and ja in (5, M - 5):
            c = min(cabf(S, STATIONS[ia]), cabf(S, STATIONS[ib])); e[cl] = .6 * c + .3 * (1 - c)
        if ja == jb and ia != ib and ja in (2, M - 2): e[cl] = .45
        if ja == jb and ia != ib and ja in (4, M - 4): e[cl] = .3
        if ia == ib and ia in (0, len(STATIONS) - 1): e[cl] = .55
    bm.to_mesh(o.data); bm.free()
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = level; m.render_levels = level
    hi = evaluated(o, 'hi'); kill(o)
    if not cutit:
        bm = bmesh.new(); bm.from_mesh(hi.data); dele = [f for f in bm.faces if B2G(f.normal)[1] < -.75 and B2G(f.calc_center_median())[1] < S['y0'] + .2]
        bmesh.ops.delete(bm, geom=dele, context='FACES'); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(hi.data); bm.free(); return hi
    # wheel-arch cutters
    ra = S['ra']; cv = []; cf = []; seg = 28
    for zw in (S['zf'], S['zr']):
        for sx in (-1, 1):
            x0 = sx * (S['W'] / 2 - .36); x1 = sx * (S['W'] / 2 + .3); o0 = len(cv)
            for x in (x0, x1):
                for i in range(seg):
                    a = math.tau * i / seg; cv.append((x, S['R'] + ra * math.cos(a), zw + ra * math.sin(a)))
            for i in range(seg): cf.append((o0 + i, o0 + (i + 1) % seg, o0 + seg + (i + 1) % seg, o0 + seg + i))
            cf.append(tuple(o0 + i for i in range(seg))); cf.append(tuple(o0 + seg + i for i in range(seg)))
    cut = raw_object('cut', cv, cf); fix_normals(cut)
    bm_ = hi.modifiers.new('b', 'BOOLEAN'); bm_.operation = 'DIFFERENCE'; bm_.object = cut; bm_.solver = 'EXACT'
    res = evaluated(hi, 'body'); kill(hi, cut)
    me = res.data; dele = []
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for f in bm.faces:
        c = B2G(f.calc_center_median()); nrm = B2G(f.normal); well = False
        for zw in (S['zf'], S['zr']):
            d = math.hypot(c[1] - S['R'], c[2] - zw)
            if d < ra + .004 and abs(c[0]) < S['W'] / 2 + .05:
                # on the cylinder wall or on the inner flat wall of the pocket
                if abs(d - ra) < .012 and abs(nrm[0]) < .5: well = True
                if abs(abs(c[0]) - (S['W'] / 2 - .36)) < .004: well = True
        f.material_index = 1 if well else 0
        if not well and nrm[1] < -.75 and c[1] < S['y0'] + .2: dele.append(f)
    bmesh.ops.delete(bm, geom=dele, context='FACES'); bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()
    return res

def scan(S):
    top = S['_top']; N = 800; ss = [i / N for i in range(N + 1)]; sp = max(ss[200:600], key=top); L = S['L']
    slope = lambda s: (top(min(1, s + .004)) - top(max(0, s - .004))) / (.008 * L)
    fh = next(s for s in ss if s > sp and slope(s) < -.22); fc = next(s for s in ss if s > fh and hcab(S, s) < .075)
    rh = next(s for s in reversed(ss) if s < sp and slope(s) > .22); rc = next(s for s in reversed(ss) if s < rh and hcab(S, s) < .075)
    return dict(sp=sp, fh=fh, fc=fc, rh=rh, rc=rc)

def build_details(S, bvh, q, off, lod):
    B = Buf(); top = S['_top']; L = S['L']; W = S['W']; K = scan(S); X = W / 2 + 1.2; trim = S['trim']
    o1, o2, o3 = off, off * 1.6, off * 2.2
    # ---- side glass (continuous band) + B-pillar + belt trim + seams + handles + mirrors + sills
    nz = max(6, int(26 * q)); ny = 3 if q > .6 else (2 if q > .3 else 1); z0 = zof(S, K['rc']); z1 = zof(S, K['fc'])
    sb = lerp(K['rh'], K['fh'], .52 if S['doors'] == 4 else .40); zb = zof(S, sb)
    for sx in (-1, 1):
        rows = []
        for j in range(ny + 1):
            r = []
            for i in range(nz + 1):
                z = lerp(z0, z1, i / nz); s = sof(S, z); yb = beltf(S, s) + .022; ytop = top(s) - .092
                ok = ytop - yb > .03 and not (s < K['sp'] and hcab(S, s) < S['cpil']) and not (S['rear'] == 'hatch' and s < K['rh'] + .012)
                r.append((sx * X, lerp(yb, ytop, j / ny), z) if ok else None)
            rows.append(r)
        panel(B, bvh, rows, (-sx, 0, 0), o1, *GLASS)
        if lod < 2:
            pil = [[(sx * X, lerp(beltf(S, sb) + .02, top(sb) - .075, j / 2), zb + dz) for dz in (-.035, .035)] for j in range(3)]
            panel(B, bvh, pil, (-sx, 0, 0), o2, *GLOSSK)
            if S['rear'] == 'hatch':
                sq = lerp(K['rc'], K['rh'], .5) + .09; zq = zof(S, sq)
                pil = [[(sx * X, lerp(beltf(S, sq) + .02, top(sq) - .075, j / 2), zq + dz) for dz in (-.04, .04)] for j in range(3)]
                panel(B, bvh, pil, (-sx, 0, 0), o2, *GLOSSK)
            nb = max(4, int(14 * q)); zt0 = zof(S, K['rc'] + .01); zt1 = zof(S, K['fc'] - .015)
            bt = [[(sx * X, beltf(S, sof(S, lerp(zt0, zt1, i / nb))) + dy, lerp(zt0, zt1, i / nb)) for i in range(nb + 1)] for dy in (-.006, .02)]
            panel(B, bvh, bt, (-sx, 0, 0), o2, *trim)
        if lod == 0:
            ra = S['ra']; seams = [S['zf'] - ra - .11, zb] + ([S['zr'] + ra + .05] if S['doors'] == 4 else [])
            for zs in seams:
                s = sof(S, zs); sm = [[(sx * X, lerp(S['y0'] + .09, beltf(S, s) - .012, j / 4), zs + dz) for dz in (-.005, .005)] for j in range(5)]
                panel(B, bvh, sm, (-sx, 0, 0), off * .5, *SEAM)
            hz = [zb + .14] + ([S['zr'] + ra + .05 + .14] if S['doors'] == 4 else [])
            for z in hz:
                s = sof(S, z); y = beltf(S, s) - .105; h = cast(bvh, (sx * X, y, z), (-sx, 0, 0), .014)
                if h: B.add(*box(h[0], h[1], h[2], .026, .03, .17), *(CHROME if trim is CHROME else GLOSSK))
        # mirror
        if lod < 2:
            sm_ = K['fc'] - .035; zm = zof(S, sm_); ym = beltf(S, sm_) + .075; h = cast(bvh, (sx * X, ym - .03, zm), (-sx, 0, 0), 0.)
            if h:
                seg = 8 if lod == 0 else 5; prof = [(.001, -.085), (.036, -.07), (.052, -.03), (.055, .02), (.04, .06), (.001, .075)]
                v, f = lathe_y(prof, seg); v = [(h[0] + sx * .125 + p[0] * 1.25, ym + p[2] * .95 + .012, zm + p[1] - .02 - abs(p[0]) * .0) for p in v]
                B.add(v, [tuple(reversed(ff)) for ff in f], *GLOSSK)
                B.add(*box(h[0] + sx * .04, ym - .02, zm - .01, .1, .03, .07), *DARK)
        # sill / cladding
        if lod < 2:
            n = max(4, int(12 * q)); za = S['zr'] + S['ra'] + .02; zc = S['zf'] - S['ra'] - .02; hh = .15 if S.get('clad') else .06
            sl = [[(sx * X, S['y0'] + dy, lerp(za, zc, i / n)) for i in range(n + 1)] for dy in (.012, hh)]
            panel(B, bvh, sl, (-sx, 0, 0), o1, *DARK)
            if S.get('clad'):
                for zw in (S['zf'], S['zr']):
                    na = max(6, int(14 * q)); rr = [[(sx * X, S['R'] + r * math.sin(a), zw + r * math.cos(a)) for a in [math.pi * (-.08 + 1.16 * i / na) for i in range(na + 1)]] for r in (S['ra'] + .004, S['ra'] + .075)]
                    panel(B, bvh, rr, (-sx, 0, 0), o1, *DARK)
        if lod == 2:
            # painted-on wheels for the far LOD
            for zw in (S['zf'], S['zr']):
                for (r, c, o_) in ((S['ra'], DARK, .03), (S['R'] * .62, ('#9aa0a8', .4, .8, 0., 0.), .045)):
                    ring_ = [[(sx * X, S['R'] + rr_ * math.sin(a), zw + rr_ * math.cos(a)) for a in [math.tau * i / 8 for i in range(9)]] for rr_ in (.01, r)]
                    for row in ring_:
                        for k_, p in enumerate(row):
                            if p[1] < .03: row[k_] = (p[0], .03, p[2])
                    hits = [[(sx * (halfw(S, sof(S, p[2])) + o_), p[1], p[2]) for p in row] for row in ring_]
                    for i in range(8):
                        quad_facing(B, [hits[0][i], hits[0][i + 1], hits[1][i + 1], hits[1][i]], (sx, 0, 0), c)
    # ---- windscreen + rear window: project along the screen normal
    def screen(sa, sb_, back):
        za, zb_ = zof(S, sa), zof(S, sb_); ya, yb_ = top(sa), top(sb_); t = Vector((0, yb_ - ya, zb_ - za)).normalized(); nrm = Vector((0, t.z, -t.y))
        if nrm.y < 0: nrm = -nrm
        nu = max(4, int(10 * q)); nv = max(2, int(6 * q)); rows = []
        for j in range(nv + 1):
            a = lerp(.07, .955, j / nv); s = lerp(sa, sb_, a); c = cabf(S, s); xw = lerp(.80 * halfw(S, s), railx(S, s) - .075, c)
            P = Vector((0, lerp(ya, yb_, a), lerp(za, zb_, a))) + nrm * 1.2
            rows.append([(lerp(-xw, xw, i / nu), P.y, P.z) for i in range(nu + 1)])
        panel(B, bvh, rows, tuple(-nrm), o1, *GLASS, jump=.5)
        return nrm
    screen(K['fc'], K['fh'], False)
    if S['rear'] == 'slope': screen(K['rc'], K['rh'], True)
    else:
        nu = max(4, int(10 * q)); nv = max(2, int(5 * q)); s_t = K['rh']; rows = []
        yb0 = beltf(S, K['rc']) + .05; yt0 = top(K['rh']) - .13
        for j in range(nv + 1):
            y = lerp(yb0, yt0, j / nv); xw = .955 * halfw(S, .03) - S['tum'] * (y - beltf(S, .05)) - .10
            rows.append([(lerp(-xw, xw, i / nu), y, -L / 2 - 1.2) for i in range(nu + 1)])
        panel(B, bvh, rows, (0, 0, 1), o1, *GLASS, jump=.6)
    if S.get('sunroof') and lod < 2:
        s0, s1 = K['sp'] - .035, K['sp'] + .075; xw = railx(S, K['sp']) * .62
        rows = [[(lerp(-xw, xw, i / 3), 3., zof(S, lerp(s0, s1, j / 3))) for i in range(4)] for j in range(4)]
        panel(B, bvh, rows, (0, -1, 0), o1, *GLASS)
    # ---- lamps: projected from the corners so they wrap round
    def lamp(spec, front, mat, frame=True):
        ang = math.radians(33)
        for sx in (-1, 1):
            zs = 1 if front else -1; d = Vector((-sx * math.sin(ang), 0, -zs * math.cos(ang))); u = Vector((sx * math.cos(ang), 0, -zs * math.sin(ang)))
            C = Vector((sx * (W / 2 - .40), spec['y'], zs * (L / 2 - .16))); u0, u1 = spec['u']; nu = max(3, int(9 * q))
            def rows_(grow, vs=None):
                rr = []
                for vv in (vs or ((-1, 0, 1) if q > .3 else (-1, 1))):
                    r = []
                    for i in range(nu + 1):
                        a = i / nu; uu = lerp(u0 - grow, u1 + grow, a); hh = lerp(spec['h'][0], spec['h'][1], a) + grow
                        P = C - d * 1.5 + u * uu + Vector((0, spec['sweep'] * uu + vv * hh, 0)); r.append(tuple(P))
                    rr.append(r)
                return rr
            if lod == 2: panel(B, bvh, rows_(0.), tuple(d), o2, *mat[1], jump=.5); continue
            panel(B, bvh, rows_(.016), tuple(d), o1, *GLOSSK, jump=.5)
            panel(B, bvh, rows_(0., (-1, .25, 1)), tuple(d), o2, GLOSSK[0], rowcols=[mat[0], mat[1]], jump=.5)
    lamp(S['hl'], True, (HEAD2, HEAD)); lamp(S['tl'], False, (TAIL2, TAIL))
    if S.get('lightbar') and lod < 2:
        y = S['tl']['y']; rows = [[(lerp(-W / 2 + .3, W / 2 - .3, i / 6), y + dy, -L / 2 - 1) for i in range(7)] for dy in (-.018, .018)]
        panel(B, bvh, rows, (0, 0, 1), o2, *TAIL)
    # ---- grille, intakes, plates, bumper trim
    g = S['grille']; ns = g['slats'] * 2 if lod == 0 else 2; nx = max(3, int(8 * q)); rows = []
    for j in range(ns + 1):
        a = j / ns; y = lerp(g['y'][0], g['y'][1], a); wv = lerp(g['w'][1], g['w'][0], a); rows.append([(lerp(-wv, wv, i / nx), y, L / 2 + 1) for i in range(nx + 1)])
    rc = [(CHROME if (j % 2 and g['chrome']) else DARK) for j in range(ns)]
    panel(B, bvh, rows, (0, 0, -1), o1, DARK[0], rowcols=rc, jump=.4)
    if lod < 2:
        yl0 = bottom(S, 1) + .0; rows = [[(lerp(-wv, wv, i / nx), y, L / 2 + 1) for i in range(nx + 1)] for (y, wv) in ((S['y0'] + .115, .62), (min(g['y'][0] - .05, S['y0'] + .26), .70))]
        if rows[1][0][1] - rows[0][0][1] > .04: panel(B, bvh, rows, (0, 0, -1), o1, *DARK, jump=.4)
        rows = [[(lerp(-.62, .62, i / nx), y, -L / 2 - 1) for i in range(nx + 1)] for y in (S['y0'] + .10, S['y0'] + .25)]
        panel(B, bvh, rows, (0, 0, 1), o1, *DARK, jump=.4)
        py = max(g['y'][0] - .02, S['y0'] + .22) if not g['chrome'] else g['y'][0] + .06
        for (zs, y, kind) in ((1, py, 3.), (-1, S['tl']['y'] - (.20 if S['rear'] == 'slope' else .30), 4.)):
            rows = [[(x, y + dy, zs * (L / 2 + 1)) for x in (-.275, 0, .275)] for dy in (-.07, .07)]
            panel(B, bvh, rows, (0, 0, -zs), o2, *GLOSSK, jump=.4)
            rows = [[(x, y + dy, zs * (L / 2 + 1)) for x in (-.26, 0, .26)] for dy in (-.055, .055)]
            panel(B, bvh, rows, (0, 0, -zs), o3, '#f3f3ef', .5, 0., 0., kind, jump=.4)
        for k in range(S.get('exhaust', 0)):
            x = (.52 if S['exhaust'] == 2 else .5) * (1 if k == 0 else -1); h = cast(bvh, (x, S['y0'] + .17, -L / 2 - 1), (0, 0, 1), 0.)
            if h and lod == 0:
                v, f = lathe_y([(.045, 0), (.045, .09), (.034, .09), (.034, .02)], 8); v = [(h[0] + p[0], h[1] + p[2], h[2] + .03 - p[1]) for p in v]
                B.add(v, f, *CHROME)
    # ---- roof kit
    if S.get('rails') and lod < 2:
        for sx in (-1, 1):
            s0, s1 = K['rh'] + .03, K['fh'] - .03; n = 4
            for i in range(n):
                sa, sb2 = lerp(s0, s1, i / n), lerp(s0, s1, (i + 1) / n); x = sx * (railx(S, K['sp']) - .07)
                p0 = cast(bvh, (x, 3, zof(S, sa)), (0, -1, 0), .035); p1 = cast(bvh, (x, 3, zof(S, sb2)), (0, -1, 0), .035)
                if p0 and p1:
                    v = [(p0[0] - .02, p0[1] - .012, p0[2]), (p0[0] + .02, p0[1] - .012, p0[2]), (p0[0] + .02, p0[1] + .012, p0[2]), (p0[0] - .02, p0[1] + .012, p0[2]),
                         (p1[0] - .02, p1[1] - .012, p1[2]), (p1[0] + .02, p1[1] - .012, p1[2]), (p1[0] + .02, p1[1] + .012, p1[2]), (p1[0] - .02, p1[1] + .012, p1[2])]
                    B.add(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], *(CHROME if i in (0, n - 1) else GLOSSK))
    if lod == 0:
        h = cast(bvh, (0, 3, zof(S, K['rh'] + .012)), (0, -1, 0), 0.)
        if h: B.add([(h[0] - .025, h[1], h[2] - .09), (h[0] + .025, h[1], h[2] - .09), (h[0] + .02, h[1], h[2] + .09), (h[0] - .02, h[1], h[2] + .09), (h[0], h[1] + .055, h[2] - .07)], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)], *GLOSSK)
    if S.get('spoiler') and lod < 2:
        if S['spoiler'] == 'duck': s0 = .012; yy = top(s0) + .012; zz = zof(S, s0) + .02; ww = halfw(S, .03) * .86
        else: s0 = K['rh'] - .012; yy = top(s0) + .0; zz = zof(S, s0) - .02; ww = railx(S, K['rh']) * .96
        v = [(-ww, yy - .01, zz + .12), (ww, yy - .01, zz + .12), (ww, yy + .03, zz - .08), (-ww, yy + .03, zz - .08), (-ww, yy - .02, zz - .06), (ww, yy - .02, zz - .06)]
        B.add(v, [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)], *GLOSSK)
    return B

def build_wheel(lod):
    B = Buf(); R = .335; TY = ('#0c0c0d', .88, 0., 0., 0.); AL = ('#c9cdd3', .28, 1., 0., 0.); DK = ('#17181a', .6, .3, 0., 0.); DISC = ('#6d7178', .35, .9, 0., 0.)
    if lod == 2:
        v, f = lathe_x([(R * .98, -.1), (R, 0), (R * .98, .1), (.22, .105), (.001, .1)], 8); B.add(v, f[:24], *TY); B.add(v, f[24:], '#8d939b', .4, .8); return B
    seg = 16 if lod == 0 else 10
    prof = [(.238, -.105), (.300, -.114), (.327, -.096), (R, -.055), (R, .055), (.327, .096), (.300, .114), (.238, .105)] if lod == 0 else [(.24, -.11), (.325, -.10), (R, 0), (.325, .10), (.24, .11)]
    B.add(*lathe_x(prof, seg), *TY)
    # rim lip + barrel
    B.add(*lathe_x([(.238, .105), (.232, .112), (.222, .108), (.214, .06)], seg), *AL)
    # back plate + brake disc
    v, f = lathe_x([(.214, .06), (.20, .035), (.105, .03), (.001, .03)], seg); B.add(v, f[:seg], *DK); B.add(v, f[seg:2 * seg], *DISC); B.add(v, f[2 * seg:], *DK)
    # spokes: 5 twin spokes, slightly dished, with thickness
    for k in range(5):
        for tw in ((-1, 1) if lod == 0 else (0,)):
            a = math.tau * k / 5 + tw * .17; ca, sa = math.cos(a), math.sin(a)
            def P(r, t, x): return (x, r * ca - t * sa, r * sa + t * ca)
            w0, w1 = (.022, .017) if lod == 0 else (.045, .03)
            v = [P(.045, -w0, .088), P(.045, w0, .088), P(.222, w1, .106), P(.222, -w1, .106), P(.045, -w0, .055), P(.045, w0, .055), P(.222, w1, .075), P(.222, -w1, .075)]
            B.add(v, [(0, 1, 2, 3), (1, 5, 6, 2), (4, 0, 3, 7)] if lod == 0 else [(0, 1, 2, 3)], *AL)
    v, f = lathe_x([(.062, .05), (.06, .092), (.045, .1), (.001, .1)], 10 if lod == 0 else 6); B.add(v, f, *AL)
    if lod == 0:
        v, f = lathe_x([(.024, .101), (.001, .1015)], 8); B.add(v, f, *DK)
    return B

def build_car(name, S, objs, mats):
    setup(S); meta = None
    hi = body_hi(S, 2); hv, hf, hm = mesh_data(hi); bvh = bvh_of(hv, hf)
    hi1 = body_hi(S, 1); hi2 = body_hi(S, 1, False)
    for lod, (target, q, off) in enumerate(((2700, 1., .008), (760, .5, .02), (230, .22, .045))):
        src = (hi, hi1, hi2)[lod]
        o = src.copy(); o.data = src.data.copy(); link(o); o = decimate(o, target)
        v, f, m = mesh_data(o); kill(o)
        paint = Buf(); dark = Buf(); bvh = bvh_of(v, f); PANEL_DEPTH[0] = (2, 1, 0)[lod]
        pf = [ff for ff, mm in zip(f, m) if mm == 0]; df = [ff for ff, mm in zip(f, m) if mm == 1]
        paint.add(v, pf, '#ffffff'); 
        D = build_details(S, bvh, q, off, lod)
        if lod < 2: D.add(v, df, '#0a0a0b', .9, 0., 0., 0., False)
        po = buf_object('car_%s_paint_%d' % (name, lod), paint, sharp=38., mat=mats[0], attrs=False)
        do = buf_object('car_%s_detail_%d' % (name, lod), D, sharp=40., mat=mats[1])
        if lod == 0:
            K = scan(S); wy = S['R']; wx = S['W'] / 2 - .125
            po['wheels'] = [wx, wy, S['zf'], -wx, wy, S['zf'], wx, wy, S['zr'], -wx, wy, S['zr']]; po['R'] = S['R']
            po['roof'] = [S['_top'](K['sp']) + .02, zof(S, K['sp'])]; po['size'] = [S['W'], S['_top'](K['sp']), S['L']]
        objs += [po, do]; print('car', name, 'lod', lod, 'paint', paint.tris(), 'detail', D.tris()); sys.stdout.flush()
    kill(hi, hi1, hi2)

def build_all(objs, mats, only=None):
    for name in (only or list(SPECS)): build_car(name, SPECS[name], objs, mats)
    for lod in range(3):
        w = build_wheel(lod); objs.append(buf_object('wheel_%d' % lod, w, sharp=35., mat=mats[1])); print('wheel', lod, w.tris())
if __name__ == '__main__':
    try:
        reset(); mats = [material('KitPaint'), material('KitDetail')]; objs = []
        build_all(objs, mats, sys.argv[sys.argv.index('--') + 2:] or None)
        export_glb(os.path.join(OUT, 'kit_cars.glb'), objs); print('EXPORTED', len(objs))
    except Exception: traceback.print_exc(); sys.exit(1)
