# Mama — hero character sculpt for Our Little World. Stages: head (face preview), full (all parts + beauty renders), bake (game-ready glb).
import sys, os, math, json, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hero_lib import *
ARGS = sys.argv[sys.argv.index('--') + 1:]; OUT = ARGS[0]; STAGE = ARGS[1] if len(ARGS) > 1 else 'head'; H = float(ARGS[2]) if len(ARGS) > 2 else .00125
CX = .0033
SKIN = srgb('#e6b58c'); LIP = srgb('#b85f6c'); HAIRC = srgb('#5a5a5a'); TOP = srgb('#c98adf'); BOT = srgb('#6b4f9e'); SHOE = srgb('#3a2b3a')
E = (.0330, 1.5620, .0590); ER = .0196     # eyeball centre (mirrored x) and radius

# landmarks: skull top 1.678, hairline ~1.648, brows 1.586, eyes 1.562, nose base 1.526, mouth 1.501, chin 1.452
def lens(S, c, a, hu, hl, tilt=0.):
    """Almond eye opening (2D lens in x,y, extruded along z): c = corner-line centre, a = half width, hu/hl = upper/lower arc heights."""
    x, y, _ = local(S, c, rot('z', tilt) if tilt else None)
    Ru = (a * a + hu * hu) / (2 * hu); Rl = (a * a + hl * hl) / (2 * hl)
    du = np.sqrt(x * x + (y - (hu - Ru)) ** 2) - Ru; dl = np.sqrt(x * x + (y - (Rl - hl)) ** 2) - Rl
    return np.maximum(du, dl), du, dl
EYE = dict(a=.0172, hu=.0088, hl=.0057, tilt=5., dy=-.0024)
def skull_base(Pc):
    d = ell(Pc, (0, 1.592, -.012), (.0740, .0860, .0920))
    d = smin(d, ell(Pc, (0, 1.543, .021), (.0665, .0770, .0630), rot('x', -20)), .020)
    return d
def brow_y(ax):
    t = np.clip((ax - .0105) / .0450, 0, 1); return 1.5835 + .0080 * np.sin(np.pi * np.clip(t * .72, 0, 1)) - .0050 * t * t
MOUTH = dict(w=.0210, y=1.5030, smile=.0036, tU=.0056, tL=.0076, hU=.0022, hL=.0030)
def lips(x, Y):
    """Lip relief as a height map over the front of the face: returns height, colour mask and the mouth line."""
    q = MOUTH; ax = np.abs(x); u = np.clip(ax / q['w'], 0, 1); ym = q['y'] + q['smile'] * u * u - .0006 * np.exp(-(x / .004) ** 2); tap = np.sqrt(np.clip(1 - u * u, 0, 1))
    tU = q['tU'] * tap ** .85 * (1 - .22 * np.exp(-(x / .0032) ** 2) + .10 * np.exp(-((ax - .0062) / .0045) ** 2)) + 1e-6; tL = q['tL'] * tap ** 1.1 * (1 + .06 * np.exp(-(x / .008) ** 2)) + 1e-6
    v = Y - ym; vu = np.clip(v / tU, 0, 1); vl = np.clip(-v / tL, 0, 1); pu = (4 * vu ** .75 * (1 - vu ** .75)) ** .5; pl = (4 * vl ** .85 * (1 - vl ** .85)) ** .5
    h = (q['hU'] * pu * (v > 0) + q['hL'] * pl * (v <= 0)) * tap ** .6
    line = np.exp(-(v / .0008) ** 2) * sstep(1.10, .92, ax / q['w']); h = h - .0016 * line * (.55 + .45 * u)
    h = h - .0016 * np.exp(-((Y - (ym - q['tL'] - .0040)) / .0038) ** 2) * np.exp(-(x / .013) ** 2)           # dip under the lower lip
    h = h - .0007 * np.exp(-(x / .0026) ** 2) * sstep(q['y'] + .0045, q['y'] + .009, Y) * sstep(1.529, 1.520, Y)  # philtrum
    h = h - .0010 * np.exp(-(((ax - q['w'] - .0012) / .0022) ** 2 + ((Y - q['y'] - q['smile']) / .0026) ** 2))   # corner dimples
    mask = np.where(v > 0, sstep(.0, .10, vu) * sstep(1., .90, vu), sstep(.0, .08, vl) * sstep(1., .90, vl)) * (u < 1)
    return dict(h=h, mask=mask, line=line, v=v)
def face_parts(P):
    """All the pieces of the face as distance fields (kept separately so they can also drive the painting)."""
    X, Y, Z = P; x = X - CX; Pc = (x, Y, Z); S = (np.abs(x), Y, Z); M = (x, Y - .0030 * (x / .02) ** 2, Z); MS = (np.abs(x), M[1], Z)
    F = {}
    d = skull_base(Pc); F['skull'] = d
    d = smin(d, ell(Pc, (0, 1.4850, .0560), (.0200, .0235, .0250)), .026)                    # chin
    d = ssub(d, (Y - 1.4600 - .30 * (.0600 - Z)) / 1.044, .020)                              # jaw underside rises toward the ear
    d = smin(d, ell(S, (.0400, 1.5440, .0490), (.0210, .0200, .0230)), .026)                 # cheekbones
    d = d - .0016 * np.exp(-((Y - brow_y(np.abs(x))) / .0065) ** 2) * sstep(.058, .040, np.abs(x)) * sstep(.03, .05, Z)   # brow ridge
    d = ssub(d, ell(S, (.0330, 1.5610, .0900), (.0240, .0150, .0150)), .012)                 # eye sockets
    # nose
    d = smin(d, cap(Pc, (0, 1.5730, .0800), (0, 1.5390, .0950), .0056, .0066), .010)
    d = smin(d, sphere(Pc, (0, 1.5352, .0985), .0078), .007)
    d = smin(d, sphere(S, (.0086, 1.5312, .0898), .0050), .007)
    F['nostril'] = ell(S, (.0058, 1.5262, .0930), (.0030, .0020, .0042)); d = ssub(d, F['nostril'], .002)
    # eyelids + almond opening
    F['lid'] = sphere(S, E, ER + .0018); d = smin(d, F['lid'], .005)
    op, du, dl = lens(S, (E[0], E[1] + EYE['dy'], E[2]), EYE['a'], EYE['hu'], EYE['hl'], EYE['tilt']); F['open'] = np.maximum(op, E[2] + .003 - Z); F['openU'] = du; F['openL'] = dl
    d = ssub(d, F['open'], .0007)
    # mouth: lips are raised from the face by a height profile, so their shape stays crisp whatever the face underneath does
    d = smin(d, ell(Pc, (0, 1.5030, .0665), (.0290, .0210, .0215)), .024)
    L = lips(x, Y); F['lips'] = L['mask']; F['mline'] = L['line']; d = d - L['h'] * sstep(.045, .065, Z)
    # ears
    Re = rot('y', 7)
    F['ear'] = ell(S, (.0690, 1.5520, -.0160), (.0048, .0255, .0150), Re); d = smin(d, F['ear'], .005)
    d = ssub(d, ell(S, (.0736, 1.5535, -.0130), (.0034, .0150, .0085), Re), .003)
    d = smin(d, sphere(S, (.0678, 1.5285, -.0095), .0068), .004)
    F['pearl'] = sphere(S, (.0712, 1.5240, -.0068), .0046); d = smin(d, F['pearl'], .0006)
    # neck
    F['d'] = d; return F
HS = 1.10; HPIV = (CX, 1.552, .0)
def hinv(P): return tuple(HPIV[k] + (P[k] - HPIV[k]) / HS for k in range(3))
def hfwd(V): return (np.asarray(V) - np.array(HPIV)) * HS + np.array(HPIV)
def head_field(P):
    d = face_parts(hinv(P))['d'] * HS; return smin(d, cap((P[0] - CX, P[1], P[2]), (0, 1.330, -.026), (0, 1.462, -.012), .0478, .0428), .022)

def head_colors(X, Y, Z):
    X, Y, Z = hinv((X, Y, Z)); P = (X, Y, Z); F = face_parts(P); x = np.abs(X - CX); n = len(X)
    col = np.tile(SKIN, (n, 1)); orm = np.tile(np.array([1, .5, 0], F32), (n, 1))
    def blend(c, w):
        nonlocal col; col = mix(col, np.tile(srgb(c), (n, 1)), np.clip(w, 0, 1).astype(F32))
    g = lambda c, r: np.exp(-(((x - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2) / (r * r)))
    blend('#f0c8a4', .35 * g((0, 1.615, .07), .04))                                # lighter forehead
    blend('#dc7f66', .50 * g((.046, 1.531, .066), .021))                           # blush
    blend('#dd8a70', .30 * g((0, 1.535, .100), .011) + .30 * g((.071, 1.55, -.016), .022) + .16 * g((0, 1.47, .07), .016))
    blend('#c98f73', .30 * g((.031, 1.563, .078), .017))                           # warmth around the eyes
    lidU = (1 - sstep(.0, .004, F['lid'])) * sstep(.0, .004, F['openU']) * (Y > E[1]); blend('#a9788c', .30 * lidU)
    crease = (1 - sstep(.0006, .0016, np.abs(F['openU'] - .0034))) * (1 - sstep(.0, .004, F['lid'])) * (Y > E[1] + .003); blend('#9a6650', .45 * crease)
    fr = (Z > .055); lips = F['lips'] * fr; blend(LIP, lips * .95); orm[:, 1] = np.where(lips > .5, .28, orm[:, 1])
    blend('#f0a9a6', .28 * lips * g((0, 1.4975, .092), .007))                      # soft highlight on the lower lip
    blend('#6e2c33', .9 * sstep(.35, .8, F['mline']) * fr)
    blend('#6b3a33', (1 - sstep(.0, .0012, F['nostril'])) * .8)
    inside = 1 - sstep(-.0004, .0004, F['open']); blend('#d99a8c', inside * .85)   # lid rims
    liner = (1 - sstep(.0, .0011 + .0007 * sstep(.030, .044, x), np.abs(F['openU']))) * (F['openL'] < .0005) * (Z > E[2]) * (1 - sstep(.0015, .003, F['lid'])); blend('#1c1210', liner * .95)
    lo = (1 - sstep(.0, .0007, np.abs(F['openL']))) * (F['openU'] < .0005) * (Z > E[2]); blend('#7a4a3c', lo * .45)
    # brows: arched, tapering
    t = np.clip((x - .0105) / .0450, 0, 1); yb = brow_y(x); th = .0042 * np.clip(np.sin(np.pi * np.clip(.16 + .84 * t, 0, 1) ** .55), 0, 1) ** .8 * (1 - .45 * t) + .0002
    hairs = 1.
    brow = (1 - sstep(th * .35, th, np.abs(Y - yb))) * sstep(0., .07, t) * sstep(1., .93, t) * (Z > .035); blend('#332b29', brow * .95 * hairs); orm[:, 1] = np.where(brow > .5, .75, orm[:, 1])
    pearl = 1 - sstep(.0, .0005, F['pearl']); blend('#f6f1e8', pearl); orm[:, 1] = np.where(pearl > .5, .14, orm[:, 1])
    return col, orm
def paint_head(o):
    X, Y, Z = verts_game(o); set_colors(o, *head_colors(X, Y, Z))

def lashes():
    """Upper lashes: a fan of tapered spikes along the upper lid edge."""
    V = []; Q = []; n = 32; a, hu = EYE['a'], EYE['hu']; Ru = (a * a + hu * hu) / (2 * hu); ct, st = math.cos(math.radians(EYE['tilt'])), math.sin(math.radians(EYE['tilt'])); Rl = ER + .0020
    for sx in (-1, 1):
        for k in range(n):
            u = -.84 + 1.78 * k / (n - 1); lx = a * u; ly = (hu - Ru) + math.sqrt(Ru * Ru - lx * lx); dx, dy = lx * ct - ly * st, lx * st + ly * ct + EYE['dy']
            dz = math.sqrt(max(1e-8, Rl * Rl - dx * dx - dy * dy)); base = np.array([E[0] + dx, E[1] + dy, E[2] + dz])
            L = (.0024 + .0024 * (u + 1) / 2) * (1 + .25 * math.sin(k * 2.4)); d = np.array([.34 * u + .10, .40, .85]); d /= np.linalg.norm(d); side = np.array([1, .15 * -u, 0.]); side /= np.linalg.norm(side); w = .00048
            tip = base + d * L + np.array([0, .0008, 0]); p = [base - side * w, base + side * w, tip]; o = len(V)
            for q in p: V.append((CX + sx * q[0], q[1], q[2]))
            Q.append((o, o + 1, o + 2) if sx > 0 else (o + 1, o, o + 2))
    o = make_mesh('lashes', hfwd(np.array(V, F32)).astype(F32), np.array(Q, np.int32)); nn = len(V); set_colors(o, np.tile(srgb('#120c0a'), (nn, 1)), np.tile(np.array([1, .6, 0], F32), (nn, 1))); return o

IRIS = .0080
def eye_colors(tt, pp):
    n = len(tt); ti = math.asin(IRIS / ER)
    sclera = np.tile(srgb('#efe9e2'), (n, 1)); sclera = mix(sclera, np.tile(srgb('#e3bdb4'), (n, 1)), (.5 * sstep(.9, 1.5, tt)).astype(F32))
    fib = .5 + .5 * np.sin(pp * 31 + 3 * np.sin(pp * 7)); u = np.clip(tt / ti, 0, 1)
    iris = mix(np.tile(srgb('#2c190d'), (n, 1)), np.tile(srgb('#7a4a22'), (n, 1)), (fib * (1 - np.abs(u - .58) * 1.7).clip(0, 1)).astype(F32))
    iris = mix(iris, np.tile(srgb('#9a6a30'), (n, 1)), (.45 * sstep(.35, .8, u) * (np.sin(pp) < -.2) * (1 - sstep(.8, .95, u))).astype(F32))   # light pooling at the bottom of the iris
    iris = mix(iris, np.tile(srgb('#180e08'), (n, 1)), sstep(.84, 1., u).astype(F32))
    col = mix(sclera, iris, (1 - sstep(ti * .97, ti * 1.03, tt)).astype(F32)); col = mix(col, np.tile(srgb('#050404'), (n, 1)), (1 - sstep(ti * .37, ti * .43, tt)).astype(F32))
    return col
def eyes():
    seg, rings = 64, 40; th = np.linspace(0, np.pi, rings + 1, dtype=F32); ph = np.linspace(0, 2 * np.pi, seg, endpoint=False, dtype=F32)
    T, Ph = np.meshgrid(th, ph, indexing='ij'); ti = math.asin(IRIS / ER)
    bulge = .0008 * np.clip(1 - (T / (ti * 1.12)) ** 2, 0, 1); r = ER + bulge
    lx, ly, lz = r * np.sin(T) * np.cos(Ph), r * np.sin(T) * np.sin(Ph), r * np.cos(T)
    Q = []
    for j in range(rings):
        for i in range(seg): a = j * seg + i; b = j * seg + (i + 1) % seg; Q.append((a, b, b + seg, a + seg))
    Q = np.array(Q, np.int32); objs = []; col = eye_colors(T.ravel(), Ph.ravel()); orm = np.tile(np.array([1, .06, 0], F32), (len(col), 1))
    for sx in (-1, 1):
        V = hfwd(np.stack([CX + sx * E[0] + lx.ravel(), E[1] + ly.ravel(), E[2] + lz.ravel()], 1)).astype(F32); o = make_mesh('eye_%s' % ('L' if sx > 0 else 'R'), V, Q); set_colors(o, col, orm); objs.append(o)
    return objs

BUN = (0, 1.618, -.122); HC0 = (0, 1.585, -.012)
def hair_parts(P):
    X, Y, Z = P; x = X - CX; Pc = (x, Y, Z); S = (np.abs(x), Y, Z); F = {}
    sk = skull_base(Pc)
    lift = .0050 + .0050 * sstep(1.60, 1.68, Y) + .0020 * sstep(.02, -.06, Z)                # thicker on top and at the back
    d = sk - lift
    d = smin(d, ell(Pc, (.008, 1.664, .030), (.052, .018, .046)), .016)                       # swept-back volume over the forehead
    d = smin(d, ell(Pc, (0, 1.580, -.072), (.060, .056, .040)), .020)                         # gathered toward the bun
    bun = ell(Pc, BUN, (.043, .041, .036), rot('x', -18)); F['bun'] = bun; d = smin(d, bun, .006)
    # strand clumps flowing back to the bun: rounded ridges, sharp valleys, two scales
    px, py, pz = 0., .26, -.965; vx, vy, vz = x - HC0[0], Y - HC0[1], Z - HC0[2]
    phi = np.arctan2(vy * -.965 + vz * -.26, vx); w1 = .10 * vnoise(P, 30.) + .04 * vnoise(P, 80., 3.)
    r1 = 1 - np.abs(np.sin(phi * 11 + 4.5 * w1)); r2 = 1 - np.abs(np.sin(phi * 37 + 9 * w1 + 1.3)); g = 1.25 * r1 ** .8 + .40 * r2 - 1.1; rel = .0034 * (r1 ** .8 - .62) + .0010 * (r2 - .5)
    bx, by, bz = local(Pc, BUN, rot('x', -18)); phb = np.arctan2(by, bx); rb = np.sqrt(bx * bx + by * by)
    b1 = 1 - np.abs(np.sin(phb * 2.5 + rb * 70 + bz * 20)); b2 = 1 - np.abs(np.sin(phb * 8 + rb * 190)); gb = 1.25 * b1 ** .8 + .40 * b2 - 1.1; relb = .0034 * (b1 ** .8 - .62) + .0010 * (b2 - .5)
    wb = 1 - sstep(.002, .010, bun); F['strand'] = g * (1 - wb) + gb * wb; rel = rel * (1 - wb) + relb * wb; F['q'] = np.where(wb > .5, (phb * 2.5 + rb * 70) * 9, phi * 150 + 14 * w1)
    hl = ell(Pc, (0, 1.500, .120), (.0840, .1500, .1000)); hl = np.minimum(hl, ell(S, (.0720, 1.490, .0050), (.0450, .0780, .0560))); F['hl'] = hl
    d = d - rel * sstep(.0, .012, hl)
    d = ssub(d, hl, .005)                                                                     # hairline: forehead, temples, in front of / below the ears
    d = ssub(d, ell(Pc, (0, 1.440, -.060), (.130, .062, .110)), .010)                         # nape
    F['d'] = d; return F
def hair_field(P): return hair_parts(hinv(P))['d'] * HS
def hair_colors(X, Y, Z):
    X, Y, Z = hinv((X, Y, Z)); F = hair_parts((X, Y, Z)); n = len(X); s = F['strand']; q = F['q']
    col = np.tile(srgb('#6b6b72'), (n, 1)); col = mix(col, np.tile(srgb('#9d9da5'), (n, 1)), (.7 * sstep(-.2, .5, s)).astype(F32)); col = mix(col, np.tile(srgb('#2e2e34'), (n, 1)), (.85 * sstep(-.35, -1.0, s)).astype(F32))
    st = np.sin(q) * .6 + np.sin(q * 2.7 + 1.) * .4; col = mix(col, np.tile(srgb('#dcdce2'), (n, 1)), (.55 * sstep(.45, .8, st)).astype(F32)); col = mix(col, np.tile(srgb('#3a3a41'), (n, 1)), (.45 * sstep(-.45, -.8, st)).astype(F32))
    return col, np.tile(np.array([1, .38, 0], F32), (n, 1))
def paint_hair(o):
    X, Y, Z = verts_game(o); set_colors(o, *hair_colors(X, Y, Z))

# =====================================================================================================================
# Body: joints come from the game skeleton, so everything lines up with the rig the game already animates.
JB = json.load(open(os.environ.get('OLW_BONES') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'her_bones.json')))['bones']
def J(n):
    p = JB['mixamorig:' + n][0]; return np.array([p[0] - CX, p[1], p[2]])           # left-side joint, x measured from the body centre
SH, EL, WR = J('LeftArm'), J('LeftForeArm'), J('LeftHand'); ANK, TOE = J('LeftFoot'), J('LeftToe_End')
GOLD = srgb('#d8ae58'); TRIM = srgb('#4d3585'); SOLE = srgb('#1b141b')
def lerp(a, b, t): return a + (b - a) * t
def table(pts, n=400, sig=5):
    """Smooth lookup table through control rows (y, a, b, ...) for lofted shapes."""
    ys = np.array([p[0] for p in pts], float); yy = np.linspace(ys[0], ys[-1], n); k = np.exp(-.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2); k /= k.sum(); out = [yy]
    for c in range(1, len(pts[0])):
        v = np.interp(yy, ys, [p[c] for p in pts]); e = 3 * sig; vp = np.concatenate([2 * v[0] - v[e:0:-1], v, 2 * v[-1] - v[-2:-e - 2:-1]]); out.append(np.convolve(vp, k, mode='valid'))
    return out
def loft(x, Y, Z, tab, scale=1.):
    """Stack of ellipses: rows (y, rx, rz, zc). Returns approximate distance and the angle around the axis."""
    rx = np.interp(Y, tab[0], tab[1]) * scale; rz = np.interp(Y, tab[0], tab[2]) * scale; z = Z - np.interp(Y, tab[0], tab[3])
    k0 = np.sqrt((x / rx) ** 2 + (z / rz) ** 2); k1 = np.sqrt((x / rx ** 2) ** 2 + (z / rz ** 2) ** 2); return k0 * (k0 - 1) / np.maximum(k1, 1e-9), np.arctan2(z, x)
def along(P, a, b):
    """Axis coordinate t (0 at a, 1 at b), length, and radial distance from the line a-b."""
    ax, ay, az = P[0] - a[0], P[1] - a[1], P[2] - a[2]; d = b - a; L = float(np.linalg.norm(d)); d = d / L; s = ax * d[0] + ay * d[1] + az * d[2]
    rx, ry, rz = ax - s * d[0], ay - s * d[1], az - s * d[2]; return s / L, L, np.sqrt(rx * rx + ry * ry + rz * rz)
def motif(u, v, p=.016):
    """Embroidered band: two border lines and a chain of diamonds. u along the band (metres), v across (0..1)."""
    f = np.abs(((u / p) % 1.) - .5) * 2; q = f + np.abs(v - .5) * 2.2; dia = (q < .78) & (q > .50); dot = (f * f + ((v - .5) * 2.2) ** 2) < .035
    line = (np.abs(v - .12) < .045) | (np.abs(v - .88) < .045); return ((dia | dot | line) & (v > 0) & (v < 1)).astype(F32)

TORSO = table([(.76, .186, .136, .002), (.80, .186, .136, .002), (.90, .180, .132, .000), (1.00, .160, .122, .004), (1.08, .139, .110, .008), (1.16, .139, .110, .010), (1.24, .146, .116, .012), (1.30, .142, .104, .000), (1.345, .124, .084, -.008), (1.372, .084, .067, -.017), (1.392, .0615, .0580, -.0185), (1.43, .0585, .0555, -.016), (1.46, .0585, .0555, -.014)])
HEM_Y = .795; CUFF_T = .90; SLEEVE_END = lerp(EL, WR, CUFF_T)
NECK_A = (0, 1.330, -.026); NECK_B = (0, 1.468, -.012); NECK_GROW = 0.; NECK_DZ = 0.; SHOE_FOOT = True
# FIT: garment measurements. Defaults are the hand-designed ones; tailor() replaces them with ones measured off a real body.
FIT = dict(on=False, collar=1.4180, slope=.20, zc=-.014, pl_y0=1.225, btn=(1.345, 1.305, 1.265), ra=(.046, .042, .0370), neck=None, zmid=0.)
def tunic_parts(P):
    X, Y, Z = P; x = X - CX; Pc = (x, Y, Z); S = (np.abs(x), Y, Z); F = {}
    d, th = loft(x, Y, Z - NECK_DZ * sstep(1.345, 1.385, Y), TORSO, 1 + (NECK_GROW / .058) * sstep(1.355, 1.385, Y)); F['th'] = th
    if not FIT['on']:
        d = smin(d, ell(Pc, (0, 1.300, -.008), (.128, .085, .092)), .03)                       # upper chest / back
        d = smin(d, ell(S, (.062, 1.238, .058), (.064, .060, .056)), .035)                     # bust
        d = smin(d, cap(S, (.030, 1.358, -.014), tuple(SH + np.array([-.006, .0, 0])), .040, .044), .03)                  # shoulders
    ra = FIT['ra']; arm = smin(cap(S, tuple(SH), tuple(EL), ra[0], ra[1]), cap(S, tuple(EL), tuple(SLEEVE_END), ra[1], ra[2]), .012)
    t, L, r = along(S, EL, WR); F['ft'] = t; F['fr'] = r; F['fang'] = np.arctan2(Z - lerp(EL[2], WR[2], np.clip(t, 0, 1)), S[0] - lerp(EL[0], WR[0], np.clip(t, 0, 1)))
    cuff = np.exp(-((t - (CUFF_T - .055)) / .050) ** 8) * (r < .06); F['cuff'] = cuff; arm = arm - .0016 * cuff
    rel = np.sqrt((S[0] - EL[0]) ** 2 + (Y - EL[1]) ** 2 + (Z - EL[2]) ** 2)
    arm = arm - .0012 * np.exp(-(rel / .062) ** 2) * np.sin(rel * 2 * np.pi / .019 + 1.) * (.55 + .45 * np.cos(F['fang'] - 2.6))   # soft creases around the elbow
    d = smin(d, arm, .022 if not FIT['on'] else .018)
    # soft folds below the bust, deepening toward the hem; a little all-over softness
    A = sstep(1.20, .82, Y); fold = np.sin(th * 7 + 1.1) + .6 * np.sin(th * 12 - .7 + 3 * Y) + .35 * np.sin(th * 19 + 2.)
    body_m = sstep(.05, .0, d) * (r > .05); d = d - .0048 * A * fold * body_m - .0010 * vnoise(P, 28.)
    # hem: cut, then open up underneath
    d = smax(d, HEM_Y - Y, .003); d = np.where(r > .07, ssub(d, np.maximum(d + .0075, Y - .875), .0015), d)
    # sleeve end: cut square and hollow so the wrist comes out of a real opening
    d = smax(d, (t - CUFF_T) * L, .0025) if False else np.where(r < .07, smax(d, (t - CUFF_T) * L, .0025), d)
    d = ssub(d, np.maximum(cap(S, tuple(lerp(EL, WR, .55)), tuple(lerp(EL, WR, 1.1)), FIT['ra'][2] - .0070, FIT['ra'][2] - .0080), -(t - .60) * L), .0015)
    # neck opening and a small stand collar, open at the front
    top = FIT['collar'] - FIT['slope'] * (Z - FIT['zc']); F['collar'] = top - Y              # stand collar: the funnel is cut on a slant, higher at the back
    d = smax(d, Y - top, .0025)
    if FIT['neck'] is None: F['neckhole'] = cap((x, Y, Z - NECK_DZ), NECK_A, NECK_B, .0518 + NECK_GROW, .0470 + NECK_GROW); d = ssub(d, np.maximum(F['neckhole'], 1.335 - Y), .0020); nz = .040
    else: ny, ncz, nrx, nrz = FIT['neck']; F['neckhole'] = ell(Pc, (0, ny, ncz), (nrx, .11, nrz)); d = ssub(d, np.maximum(F['neckhole'], FIT['collar'] - FIT['slope'] * (Z - FIT['zc']) - .026 - Y), .0020); nz = ncz + nrz + .004
    d = ssub(d, ell(Pc, (0, FIT['collar'] + .001, nz), (.0075, .0240, .03)), .003)           # small notch at the front
    # placket with three buttons
    pl = np.exp(-(x / .0135) ** 8) * sstep(FIT['pl_y0'], FIT['pl_y0'] + .015, Y) * (Z > FIT['zmid']); F['placket'] = pl; d = d - .0012 * pl * sstep(.02, .0, np.abs(d))
    F['d0'] = d; btn = None
    for by, bz in BTN:
        b = ell(Pc, (0, by, bz), (.0062, .0062, .0030)); btn = b if btn is None else np.minimum(btn, b)
    F['btn'] = btn; d = np.minimum(d, btn) if btn is not None else d
    F['hemv'] = (Y - HEM_Y) / .050; F['d'] = d; return F
BTN = []
def _place_buttons():
    """Find the cloth surface along the centre line so the buttons sit on it."""
    global BTN; BTN = []; out = []
    for by in FIT['btn']:
        z = np.linspace(FIT['zmid'], FIT['zmid'] + .25, 1001); f = tunic_parts((np.full_like(z, CX), np.full_like(z, by), z))['d0']; k = np.nonzero(f < 0)[0]; out.append((by, float(z[k[-1]]) + .0010))
    BTN = out
_place_buttons()
def tailor(X, Y, Z):
    """Cut the tunic and skirt to a real body (arrays of body points, game coords): cross-sections become the garment's
    ellipses with some ease, the cloth hangs straight down from the bust and shoulder blades, and the collar sits on the neck."""
    global TORSO, SKIRT, FIT
    x = np.abs(X - CX); x0, Y0, Z0 = x, Y, Z; t_, L_, r_ = along((x, Y, Z), EL, WR); keep = ~((t_ > .35) & (r_ < .085)); X, Y, Z, x = X[keep], Y[keep], Z[keep], x[keep]; Xa, Ya, Za = X, Y, Z   # forearms and hands never count as body width
    ys = np.arange(.74, 1.60, .01); hw = np.zeros(len(ys)); zf = np.zeros(len(ys)); zb = np.zeros(len(ys))
    for k, y in enumerate(ys):
        band = np.abs(Y - y) < .012
        ax = np.interp(y, [WR[1], EL[1], SH[1]], [WR[0], EL[0], SH[0]]); band &= x < min(ax - .060, SH[0] + .004) if y < SH[1] + .03 else x < SH[0] + .004     # leave the arms out; the sleeves cover them
        if band.sum() < 3: hw[k], zf[k], zb[k] = hw[k - 1], zf[k - 1], zb[k - 1]; continue
        hw[k] = x[band].max(); zf[k] = Z[band].max(); zb[k] = Z[band].min()
    kn = next(k for k, y in enumerate(ys) if y > SH[1] + .04 and hw[k] < .078); yn = ys[kn]                 # where the neck starts
    nb = (np.abs(Y - (yn + .012)) < .010) & (x < .09); ncz = (Z[nb].max() + Z[nb].min()) / 2; nb &= Z < ncz + .055; nrx = x[nb].max() + .0045; nrz = (Z[nb].max() - Z[nb].min()) / 2 + .0045; ncz = (Z[nb].max() + Z[nb].min()) / 2
    for k in range(kn, len(ys)): hw[k], zf[k], zb[k] = nrx + .0010, ncz + nrz + .0010, ncz - nrz - .0010                 # collar: a short tube round the neck
    # drape: below the armpits the cloth hangs from the fullest point above it
    k0 = int(np.argmin(np.abs(ys - (SH[1] - .09))))
    for k in range(k0 - 1, -1, -1):
        zf[k] = max(zf[k], zf[k + 1] - .0045); zb[k] = min(zb[k], zb[k + 1] + .0040); hw[k] = max(hw[k], hw[k + 1] - .0040)
    ease = .0055 + .0035 * sstep(SH[1], SH[1] - .12, ys); flare = sstep(1.02, .78, ys)
    rx = hw + ease + .012 * flare; rz = (zf - zb) / 2 + ease + .006 * flare; zc = (zf + zb) / 2
    TORSO = table([(float(y), float(a), float(b), float(c)) for y, a, b, c in zip(ys, rx, rz, zc)], sig=4)
    # skirt: at least as wide as the hips and legs, flaring to the hem; centred on the body
    ys2 = np.arange(.09, 1.05, .02); h2 = np.interp(ys2, ys, hw); f2 = np.interp(ys2, ys, zf); b2 = np.interp(ys2, ys, zb)
    for k, y in enumerate(ys2):
        band = (np.abs(Y - y) < .02) & (x < .26) & ((y > .74) | (Y < .76))
        if y < .74 and band.sum() > 3: h2[k] = x[band].max(); f2[k] = Z[band].max(); b2[k] = Z[band].min()
    zc_hip = float(np.interp(.9, ys, zc)); srx = np.maximum(np.interp(ys2, SKIRT[0], SKIRT[1]), h2 + .020) ; srz = np.maximum(np.interp(ys2, SKIRT[0], SKIRT[2]), (f2 - b2) / 2 + .022)
    top = ys2 > .80; srx[top] = np.minimum(srx[top], np.interp(ys2[top], ys, rx) - .010); srz[top] = np.minimum(srz[top], np.interp(ys2[top], ys, rz) - .010)
    szc = np.where(ys2 > .78, np.interp(ys2, ys, zc), float(np.interp(.78, ys, zc))); SKIRT = table([(float(y), float(a), float(b), float(c)) for y, a, b, c in zip(ys2, srx, srz, szc)], sig=6)
    # sleeves: measured arm thickness plus ease
    S = (x0, Y0, Z0); tu, Lu, ru = along(S, SH, EL); tf, Lf, rf = along(S, EL, WR)
    def rad(t, r, t0, lim): mk = (np.abs(t - t0) < .06) & (r < lim); return float(np.percentile(r[mk], 90)) if mk.sum() > 5 else lim * .6
    ra = (min(rad(tu, ru, .5, .056), .044) + .005, min(max(rad(tu, ru, .95, .05), rad(tf, rf, .08, .05)), .040) + .007, rad(tf, rf, .86, .05) + .0090)
    collar = float(yn + .014); zmid = float(np.interp(SH[1] - .08, ys, zc))
    FIT = dict(on=True, collar=collar, slope=.24, zc=float(ncz), pl_y0=collar - .185, btn=(collar - .068, collar - .108, collar - .148), ra=ra, neck=(float(yn + .012), float(ncz), float(nrx), float(nrz)), zmid=zmid)
    _place_buttons(); return FIT
# ---- robe + shawl: cut straight from the body. The cloth is the body's own surface pushed outward (so shoulders, chest and
# arms are anatomically right), joined to a hanging skirt and loose sleeves.
ROBE = {}; ROBE_COL = srgb('#15151b'); SHAWL_COL = srgb('#b78d55'); HEMR = .075; CT2 = .93
def shell_grid(pts, lo, hi, h, r):
    """Distance to a cloud of surface points minus r, on a grid: that surface pushed outward by r."""
    g = Grid(lo, hi, h); R = r + .016; D2 = np.full(g.shape, R * R, F32); gx, gy, gz = g.X.ravel(), g.Y.ravel(), g.Z.ravel()
    for p in pts:
        i0, i1 = np.searchsorted(gx, (p[0] - R, p[0] + R)); j0, j1 = np.searchsorted(gy, (p[1] - R, p[1] + R)); k0, k1 = np.searchsorted(gz, (p[2] - R, p[2] + R))
        if i1 <= i0 or j1 <= j0 or k1 <= k0: continue
        sub = D2[i0:i1, j0:j1, k0:k1]; np.minimum(sub, ((gx[i0:i1] - p[0]) ** 2)[:, None, None] + ((gy[j0:j1] - p[1]) ** 2)[None, :, None] + ((gz[k0:k1] - p[2]) ** 2)[None, None, :], out=sub)
    return g, np.sqrt(D2) - r
def setup_robe(pts, lo, hi, h, r=.018):
    g, D_ = shell_grid(pts, lo, hi, h, r); gx, gy, gz = g.X.ravel(), g.Y.ravel(), g.Z.ravel()
    ys = np.arange(.05, SH[1] - .05, .01); tr = np.interp(ys, TORSO[0], TORSO[1]); sr = np.interp(ys, SKIRT[0], SKIRT[1]); w = sstep(.80, .95, ys)
    rx = np.where(ys > .95, tr, np.maximum(sr, tr * w)); rz = np.where(ys > .95, np.interp(ys, TORSO[0], TORSO[2]), np.maximum(np.interp(ys, SKIRT[0], SKIRT[2]), np.interp(ys, TORSO[0], TORSO[2]) * w)); zc = np.where(ys > .80, np.interp(ys, TORSO[0], TORSO[3]), np.interp(ys, SKIRT[0], SKIRT[3]))
    ROBE.update(g=g, D=D_, gx=gx, gy=gy, gz=gz, h=h, tab=table([(float(a), float(b), float(c), float(d_)) for a, b, c, d_ in zip(ys, rx, rz, zc)], sig=6), top=SH[1] - .055)
def _shell(P):
    X, Y, Z = P; D = ROBE['D']; h = ROBE['h']
    if np.ndim(Y) == 3 and Y.shape[0] == 1: a = int(round((float(Y.flat[0]) - ROBE['gy'][0]) / h)); return D[:, a:a + Y.shape[1], :]
    ix = np.clip(np.rint((X - ROBE['gx'][0]) / h).astype(int), 0, D.shape[0] - 1); iy = np.clip(np.rint((Y - ROBE['gy'][0]) / h).astype(int), 0, D.shape[1] - 1); iz = np.clip(np.rint((Z - ROBE['gz'][0]) / h).astype(int), 0, D.shape[2] - 1); return D[ix, iy, iz]
def robe_parts(P, plain=False):
    X, Y, Z = P; x = X - CX; S = (np.abs(x), Y, Z); F = {}; ra = FIT['ra']
    dl, th = loft(x, Y, Z, ROBE['tab']); F['th'] = th; dl = smax(dl - .042, Y - ROBE['top'], .04)      # the hanging cloth sits outside the body shell, so the torso stays smooth
    t, L, r = along(S, EL, WR); F['ft'] = t; F['fr'] = r; F['fang'] = np.arctan2(Z - lerp(EL[2], WR[2], np.clip(t, 0, 1)), S[0] - lerp(EL[0], WR[0], np.clip(t, 0, 1)))
    end = lerp(EL, WR, CT2); arm = smin(cap(S, tuple(SH), tuple(EL), ra[0] + .002, ra[1] + .006), cap(S, tuple(EL), tuple(end), ra[1] + .006, ra[2] + .018), .012)
    d = smin(smin(_shell(P), dl, .022), arm, .016)
    if not plain:
        A = sstep(1.16, .25, Y); fold = np.sin(th * 8 + .4) + .55 * np.sin(th * 13 + 1.9 + 2.2 * Y) + .40 * np.sin(th * 21 - 1.2) + .25 * np.sin(th * 5 - 2. * Y)
        d = d - (.0006 + .0036 * A ** 1.5) * fold * sstep(.035, .0, np.abs(dl)) * (r > .075) - .0008 * vnoise(P, 24.)
        rel = np.sqrt((S[0] - EL[0]) ** 2 + (Y - EL[1]) ** 2 + (Z - EL[2]) ** 2); d = d - .0014 * np.exp(-(rel / .07) ** 2) * np.sin(rel * 2 * np.pi / .021 + 1.) * (r < .09)
        d = smax(d, (HEMR + .004 * np.sin(th * 8 + .4)) - Y, .002)
        d = np.where(r < .09, smax(d, (t - CT2) * L, .0025), d); d = ssub(d, np.maximum(cap(S, tuple(lerp(EL, WR, .5)), tuple(lerp(EL, WR, 1.1)), ra[2] + .010, ra[2] + .010), -(t - .55) * L), .0015)
    F['hemv'] = (Y - HEMR) / .055; F['d'] = d; return F
def robe_field(P): return robe_parts(P)['d']
def robe_colors(X, Y, Z):
    F = robe_parts((X, Y, Z), plain=True); n = len(X); x = X - CX; col = np.tile(ROBE_COL, (n, 1)); orm = np.tile(np.array([1, .62, 0], F32), (n, 1))
    def put(c, w, rough=None, metal=None):
        nonlocal col; w = np.clip(w, 0, 1).astype(F32); col = mix(col, np.tile(c, (n, 1)), w)
        if rough is not None: orm[:, 1] = orm[:, 1] * (1 - w) + rough * w
        if metal is not None: orm[:, 2] = orm[:, 2] * (1 - w) + metal * w
    hv = F['hemv']; hem = (hv > 0) & (hv < 1) & (F['fr'] > .09); put(GOLD, hem * motif(F['th'] * .2, hv, .02), .35, .9)
    cv = (F['ft'] - (CT2 - .13)) / .13; cuff = (cv > 0) & (cv < 1.03) & (F['fr'] < .09); put(GOLD, cuff * motif(F['fang'] * .05, np.clip(cv, 0, 1), .0125), .35, .9)
    top = FIT['collar'] - FIT['slope'] * (Z - FIT['zc']); nk = (top - Y < .026) & (top - Y > .010) & (F['fr'] > .09) & (np.abs(x) < .12); put(GOLD, nk * 1., .35, .9)
    pv = (x + .017) / .034; pl = (pv > 0) & (pv < 1) & (Y > .98) & (Y < top) & (Z > FIT['zmid']); put(GOLD, pl * motif(Y, pv, .018), .35, .9)
    return col, orm
def shawl_parts(P):
    """A wide wrap over the shoulders that covers the whole chest: it hangs from a smooth barrel around the upper body,
    so nothing of the figure underneath shows through, and dips to a soft point at the front and back."""
    X, Y, Z = P; x = X - CX; ax = np.abs(x); S = (ax, Y, Z); F = {}; base = robe_parts(P, plain=True)['d']; zm = FIT['zmid']
    dl2, th = loft(x, Y, Z, TORSO); dl2 = smax(dl2 - .046, Y - (SH[1] + .01), .05); base = smin(base - .011, dl2, .04)
    tu, Lu, ru = along(S, SH, EL); front = np.maximum((1.04 + .75 * ax) - Y, (zm - .012) - Z); back = np.maximum((SH[1] - .30 + 2.2 * x * x) - Y, Z - (zm + .012))
    mask = np.minimum(front, back); mask = np.maximum(mask, np.where((ru < .12) & (ax > SH[0] - .03), (tu - .80) * Lu, -1.))
    top = FIT['collar'] - FIT['slope'] * (Z - FIT['zc']); mask = np.maximum(mask, Y - (top - .020))
    wave = (np.sin(th * 9 + 2.5 * Y) + .5 * np.sin(th * 17 - 1.)) * .0022 * sstep(SH[1], SH[1] - .12, Y); F['mask'] = mask; F['d'] = smax(base - wave, mask, .005); return F
def shawl_field(P): return shawl_parts(P)['d']
def shawl_colors(X, Y, Z):
    F = shawl_parts((X, Y, Z)); n = len(X); col = np.tile(SHAWL_COL, (n, 1)); e = -F['mask']
    st = (((e > .012) & (e < .020)) | ((e > .028) & (e < .033))).astype(F32); col = mix(col, np.tile(srgb('#f1e7cf'), (n, 1)), st); col = mix(col, np.tile(srgb('#b48d52'), (n, 1)), (.3 * (.5 + .5 * np.sin(Y * 900))).astype(F32) * (1 - st))
    return col, np.tile(np.array([1, .8, 0], F32), (n, 1))

def tunic_field(P): return tunic_parts(P)['d']
def tunic_colors(X, Y, Z):
    F = tunic_parts((X, Y, Z)); n = len(X); x = X - CX; col = np.tile(TOP, (n, 1)); orm = np.tile(np.array([1, .78, 0], F32), (n, 1))
    def put(c, w, rough=None, metal=None):
        nonlocal col; w = np.clip(w, 0, 1).astype(F32); col = mix(col, np.tile(c, (n, 1)), w)
        if rough is not None: orm[:, 1] = orm[:, 1] * (1 - w) + rough * w
        if metal is not None: orm[:, 2] = orm[:, 2] * (1 - w) + metal * w
    put(srgb('#b877d2'), .25 * (.5 + .5 * vnoise((X, Y, Z), 9.)))                                  # gentle tonal variation
    hv = F['hemv']; hem = (hv > 0) & (hv < 1) & (F['fr'] > .06); put(TRIM, hem * 1.); put(GOLD, hem * motif(F['th'] * .16, hv), .35, .9)
    cv = (F['ft'] - (CUFF_T - .11)) / .11; cuff = (cv > 0) & (cv < 1.05) & (F['fr'] < .06); put(TRIM, cuff * 1.); put(GOLD, cuff * motif(F['fang'] * .04, np.clip(cv, 0, 1), .0125), .35, .9)
    pv = (x + .0135) / .027; pl = (pv > 0) & (pv < 1) & (Y > FIT['pl_y0'] + .013) & (Z > FIT['zmid']); put(TRIM, pl * 1.); put(GOLD, pl * ((np.abs(pv - .1) < .06) | (np.abs(pv - .9) < .06)), .35, .9)
    cl = (F['collar'] < .0200) & (Y > FIT['collar'] - .058) & (F['fr'] > .06); put(TRIM, cl * 1.); put(GOLD, cl * (np.abs(F['collar'] - .0165) < .0016), .35, .9)
    put(GOLD, (F['btn'] < .0008) * 1., .28, 1.)
    return col, orm

SKIRT = table([(.09, .242, .200, .0), (.125, .240, .198, .0), (.20, .232, .190, .0), (.40, .214, .170, .0), (.60, .197, .150, .0), (.80, .166, .121, .0), (.90, .158, .116, .0), (1.00, .140, .106, .004), (1.04, .13, .10, .006)])
SK_HEM = .118
def skirt_parts(P):
    X, Y, Z = P; x = X - CX; F = {}
    th = np.arctan2(Z - np.interp(Y, SKIRT[0], SKIRT[3]), x); A = sstep(.80, .12, Y)
    fold = np.sin(th * 9 + .4) + .55 * np.sin(th * 15 + 1.9 + 2.2 * Y) + .40 * np.sin(th * 23 - 1.2) + .25 * np.sin(th * 5 - 2. * Y)
    sc = 1 + .12 * A * fold / 2.2; d, _ = loft(x, Y, Z, SKIRT, sc); F['th'] = th; F['fold'] = fold * A
    d = d - .0008 * vnoise(P, 22.) * A
    d = smax(d, (SK_HEM + .004 * np.sin(th * 9 + .4) * 1.) - Y, .002); d = smax(d, Y - 1.02, .01)
    d = ssub(d, np.maximum(d + .0085, Y - .42), .0015)
    F['hemv'] = (Y - SK_HEM) / .030; F['d'] = d; return F
def skirt_field(P): return skirt_parts(P)['d']
def skirt_colors(X, Y, Z):
    F = skirt_parts((X, Y, Z)); n = len(X); col = np.tile(BOT, (n, 1)); orm = np.tile(np.array([1, .72, 0], F32), (n, 1))
    col = mix(col, np.tile(srgb('#5a3f8c'), (n, 1)), (.35 * (.5 + .5 * vnoise((X, Y, Z), 7.))).astype(F32))
    hv = F['hemv']; band = ((hv > .35) & (hv < .62)) | ((hv > .95) & (hv < 1.12)); w = band.astype(F32); col = mix(col, np.tile(GOLD, (n, 1)), w); orm[:, 1] = orm[:, 1] * (1 - w) + .35 * w; orm[:, 2] = w * .9
    return col, orm

# ---- hand (left; the right one is a mirrored copy) ----
FING = {k: [J('LeftHand%s%d' % (k, i)) for i in (1, 2, 3, 4)] for k in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')}
FR = dict(Index=(.0078, .0070, .0064), Middle=(.0080, .0072, .0065), Ring=(.0075, .0068, .0061), Pinky=(.0066, .0060, .0054), Thumb=(.0096, .0086, .0076))
def hand_parts(P):
    """P in left-side coords (x measured from the body centre)."""
    x, Y, Z = P; Pl = (x, Y, Z); F = {}
    k1 = np.mean([FING[k][0] for k in ('Index', 'Middle', 'Ring', 'Pinky')], 0); a = k1 - WR; a /= np.linalg.norm(a); w = np.array([0, 0, 1.]); w -= a * (w @ a); w /= np.linalg.norm(w); nrm = np.cross(w, a); nrm = nrm if nrm[0] > 0 else -nrm
    R = ((w[0], a[0], nrm[0]), (w[1], a[1], nrm[1]), (w[2], a[2], nrm[2]))            # local axes: width, along the fingers, back of the hand
    pc = lerp(WR, k1, .56) + w * .004
    d = box(Pl, tuple(pc), (.0355, .040, .0105), .0105, R)                               # palm
    d = smin(d, ell(Pl, tuple(lerp(WR, FING['Thumb'][0], .62) - nrm * .004), (.016, .026, .013), R), .012)   # thumb pad
    d = smin(d, ell(Pl, tuple(lerp(WR, FING['Pinky'][0], .50) - nrm * .003 - w * .004), (.011, .028, .011), R), .010)
    d = smin(d, cap(Pl, tuple(WR - a * .075), tuple(WR + a * .012), .0275, .0238), .014)  # wrist and forearm
    F['nail'] = None; F['knuck'] = None
    for k in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'):
        j = FING[k]; rr = FR[k]; tip = j[3] + (j[3] - j[2]) / np.linalg.norm(j[3] - j[2]) * (.004 if k != 'Thumb' else .002)
        f = cap(Pl, tuple(j[0]), tuple(j[1]), rr[0], rr[1]); f = smin(f, cap(Pl, tuple(j[1]), tuple(j[2]), rr[1], rr[2]), .003); f = smin(f, cap(Pl, tuple(j[2]), tuple(tip), rr[2], rr[2] * .86), .003)
        base = lerp(WR, j[0], .72 if k != 'Thumb' else .5); f = smin(f, cap(Pl, tuple(base), tuple(j[0]), rr[0] * 1.02, rr[0]), .004)
        back = nrm if k != 'Thumb' else (nrm * .35 + w * .94)                              # the thumb is turned, its nail faces forward
        for qi, q in enumerate((j[0], j[1], j[2])):
            rk = rr[qi] * (.70 if qi == 0 else .60); kn = sphere(Pl, tuple(q + back * rr[qi] * .50), rk); F['knuck'] = kn if F['knuck'] is None else np.minimum(F['knuck'], kn); f = smin(f, kn, .0025)
        dirn = (tip - j[2]) / np.linalg.norm(tip - j[2]); side = np.cross(dirn, back); side /= np.linalg.norm(side); bk = np.cross(side, dirn)
        Rn = ((side[0], dirn[0], bk[0]), (side[1], dirn[1], bk[1]), (side[2], dirn[2], bk[2])); nc = lerp(j[2], tip, .62) + bk * rr[2] * .78
        nl = ell(Pl, tuple(nc), (rr[2] * .80, rr[2] * 1.25, rr[2] * .30), Rn); F['nail'] = nl if F['nail'] is None else np.minimum(F['nail'], nl); f = smin(f, nl, .0006)
        d = smin(d, f, .006) if k != 'Thumb' else smin(d, f, .008)
    F['d'] = d; F['wr_t'] = (x - WR[0]) * a[0] + (Y - WR[1]) * a[1] + (Z - WR[2]) * a[2]; return F
def hand_field_L(P): return hand_parts((P[0] - CX, P[1], P[2]))['d']
def hand_colors_L(X, Y, Z):
    F = hand_parts((X - CX, Y, Z)); n = len(X); col = np.tile(SKIN, (n, 1)); orm = np.tile(np.array([1, .5, 0], F32), (n, 1))
    kn = (1 - sstep(.0, .004, F['knuck'])).astype(F32); col = mix(col, np.tile(srgb('#d98f76'), (n, 1)), .28 * kn)
    nl = (1 - sstep(.0, .0005, F['nail'])).astype(F32); col = mix(col, np.tile(srgb('#e9b1ab'), (n, 1)), nl); orm[:, 1] = orm[:, 1] * (1 - nl) + .16 * nl
    return col, orm

# ---- shoe + ankle (left; mirrored for the right) ----
def shoe_parts(P):
    x, Y, Z = P; fx = (ANK[0] + TOE[0]) / 2; Pl = (x - fx, Y, Z); F = {}
    taper = 1 - .22 * sstep(.03, .125, Z)
    q = (Pl[0] / taper, Y, Z)
    d = smin(ell(q, (0, .036, -.030), (.0400, .050, .052)), ell(q, (0, .028, .058), (.0440, .034, .070)), .035)
    d = smax(d, -Y, .003)
    F['open'] = ell(Pl, (0, .092, -.012), (.0290, .050, .056)); d = ssub(d, F['open'], .003)
    foot = smin(ell(Pl, (0, .050, .010), (.0300, .034, .070)), cap(Pl, (ANK[0] - fx, .34, .0), (ANK[0] - fx, ANK[1] - .02, ANK[2]), .050, .0335), .02); foot = smin(foot, ell(Pl, (0, .075, -.030), (.031, .05, .038)), .015); foot = smax(foot, -Y + .012, .002)
    F['foot'] = foot if SHOE_FOOT else foot + 1.; d = np.minimum(d, foot) if SHOE_FOOT else d
    F['buckle'] = torus(Pl, (0, .0612, .0690), .0100, .0024, rot('x', 9)); d = smin(d, F['buckle'], .0006)
    F['d'] = d; return F
def shoe_field_L(P): return shoe_parts((P[0] - CX, P[1], P[2]))['d']
def shoe_colors_L(X, Y, Z):
    F = shoe_parts((X - CX, Y, Z)); n = len(X); col = np.tile(SHOE, (n, 1)); orm = np.tile(np.array([1, .32, 0], F32), (n, 1))
    sole = (Y < .009).astype(F32); col = mix(col, np.tile(SOLE, (n, 1)), sole); orm[:, 1] = orm[:, 1] * (1 - sole) + .8 * sole
    sk = (F['foot'] < .0006).astype(F32); col = mix(col, np.tile(SKIN, (n, 1)), sk); orm[:, 1] = orm[:, 1] * (1 - sk) + .5 * sk
    bk = (F['buckle'] < .0006).astype(F32); col = mix(col, np.tile(GOLD, (n, 1)), bk); orm[:, 1] = orm[:, 1] * (1 - bk) + .25 * bk; orm[:, 2] = bk
    return col, orm

def mirrored(f): return lambda P: f((2 * CX - P[0], P[1], P[2]))
def mirrored_c(f): return lambda X, Y, Z: f(2 * CX - X, Y, Z)
# name, field, colours, lo, hi, voxel (final), material kwargs
PARTS = [
    dict(name='head', field=head_field, colors=head_colors, lo=(CX - .105, 1.30, -.135), hi=(CX + .105, 1.705, .135), h=.0007, mat=dict(sss=.18)),
    dict(name='hair', field=hair_field, colors=hair_colors, lo=(CX - .11, 1.41, -.195), hi=(CX + .11, 1.72, .12), h=.0007, mat=dict(sheen=.3)),
    dict(name='tunic', field=tunic_field, colors=tunic_colors, lo=(CX - max(.38, SLEEVE_END[0] + .06), min(.775, SLEEVE_END[1] - .06), -.165), hi=(CX + max(.38, SLEEVE_END[0] + .06), 1.43, max(.165, SLEEVE_END[2] + .06)), h=.0011, mat=dict(sheen=.5)),
    dict(name='skirt', field=skirt_field, colors=skirt_colors, lo=(CX - .27, .09, -.225), hi=(CX + .27, 1.03, .225), h=.0014, mat=dict(sheen=.35)),
    dict(name='hand_L', field=hand_field_L, colors=hand_colors_L, lo=(CX + .27, .73, -.005), hi=(CX + .40, .98, .125), h=.0005, mat=dict(sss=.18), mirror='hand_R'),
    dict(name='shoe_L', field=shoe_field_L, colors=shoe_colors_L, lo=(CX + .015, -.004, -.095), hi=(CX + .135, .36, .14), h=.0008, mat=dict(coat=.3), mirror='shoe_R'),
]

VIEWS = dict(
    full=((1.25, 1.12, 3.35), (0, .86, 0), 64, (1000, 1500)), back=((-1.3, 1.15, -3.3), (0, .86, 0), 64, (1000, 1500)),
    portrait=((.40, 1.555, .98), (0, 1.505, 0), 85, (1000, 1250)), face=((-.10, 1.565, .80), (0, 1.555, .02), 95, (1000, 1250)),
    hands=((.78, .93, .52), (.325, .845, .04), 90, (1100, 1000)), profile=((1.0, 1.55, .12), (0, 1.52, 0), 85, (1000, 1250)), front=((0, 1.0, 3.6), (0, .835, 0), 80, (1000, 1500)))
def studio(views, samples=64):
    setup_render((1000, 1250), samples); backdrop((.42, .40, .46)); sc = bpy.context.scene; sc.view_settings.exposure = -.35 if sc.view_settings.view_transform != 'Standard' else -1.15
    add_light('key', (1.8, 2.6, 2.6), 330, 1.8, (1., .95, .88), (0, 1.25, 0)); add_light('fill', (-2.4, 1.5, 2.0), 90, 3.0, (.82, .88, 1.), (0, 1.1, 0)); add_light('rim', (-1.4, 2.5, -2.4), 300, 1.4, (1, .97, .94), (0, 1.3, 0)); add_light('kick', (2.0, .6, -1.2), 60, 2., (.9, .85, 1.), (0, .8, 0))
    for name in views:
        loc, tgt, lens, res = VIEWS[name]; sc.render.resolution_x, sc.render.resolution_y = res; cam = add_camera(loc, tgt, lens); render(os.path.join(OUT, 'mama_%s.png' % name)); bpy.data.objects.remove(cam, do_unlink=True)

MATS = dict(head=dict(sss=.2, pores=.04), hair=dict(sheen=.3), tunic=dict(sheen=.5, weave=.12), skirt=dict(sheen=.35, weave=.10), hand_L=dict(sss=.2, pores=.04), shoe_L=dict(coat=.35))
def build(only=None, scale=1.):
    objs = {}
    for p in PARTS:
        if only and p['name'] not in only: continue
        g = Grid(p['lo'], p['hi'], p['h'] * scale); V, Q = sculpt_np(p['name'], g, p['field'], 1); col, orm = chunked(p['colors'], V[:, 0], V[:, 1], V[:, 2]); mat = skin_material(p['name'], **MATS[p['name']])
        o = make_mesh(p['name'], V, Q); set_colors(o, col, orm); o.data.materials.append(mat); objs[p['name']] = o
        if p.get('mirror'):
            V2 = V.copy(); V2[:, 0] = 2 * CX - V2[:, 0]; o2 = make_mesh(p['mirror'], V2, np.ascontiguousarray(Q[:, ::-1])); set_colors(o2, col, orm); o2.data.materials.append(mat); objs[p['mirror']] = o2
    if not only or 'head' in only:
        lashes().data.materials.append(skin_material('lash'))
        for e in eyes(): e.data.materials.append(skin_material('eye_' + e.name, coat=1.))
    if not only or 'hand_L' in only:
        gold = np.array([[GOLD[0], GOLD[1], GOLD[2]]], F32); a = (WR - EL) / np.linalg.norm(WR - EL)
        for nm, c, ax, R_, r_, sq in (('bangle', lerp(EL, WR, .985) + np.array([CX, 0, 0]), a + np.array([.10, 0, .06]), .0282, .0026, 1.5), ('ring', lerp(FING['Ring'][0], FING['Ring'][1], .40) + np.array([CX, 0, 0]), FING['Ring'][1] - FING['Ring'][0], FR['Ring'][0] + .0003, .0011, 1.6)):
            o = torus_mesh(nm, c, ax, R_, r_, squash=sq); n = len(o.data.vertices); set_colors(o, np.tile(gold, (n, 1)), np.tile(np.array([1, .22, 1.], F32), (n, 1))); o.data.materials.append(skin_material(nm))
    return objs

def main():
    if STAGE == 'none': return
    blend = os.path.join(OUT, 'mama_hi.blend')
    if STAGE == 'build':
        bpy.ops.wm.read_factory_settings(use_empty=True); only = [a for a in ARGS[3:] if not a.startswith('s=')] or None; sc = [float(a[2:]) for a in ARGS[3:] if a.startswith('s=')]
        build(only, sc[0] if sc else 1.); bpy.ops.wm.save_as_mainfile(filepath=blend); print('saved', blend, sum(len(o.data.vertices) for o in bpy.data.objects if o.type == 'MESH'), 'verts')
    elif STAGE == 'render':
        bpy.ops.wm.open_mainfile(filepath=blend); studio(ARGS[3:] or ['full', 'portrait'], samples=int(float(ARGS[2])) if len(ARGS) > 2 else 64)
try: main()
except Exception: traceback.print_exc(); sys.exit(1)
