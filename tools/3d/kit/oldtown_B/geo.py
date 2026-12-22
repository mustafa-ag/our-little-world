# Old Town B: geometry buckets + helpers (plain Python, no Blender). GAME coordinates (x east, y up, z south).
# Buckets: B[(layer, cx, cz, material)] = [V, UV, C, F, S]. Layers and map squares: see BRIEF.md.
import json, os, math, random, pickle
from math import sin, cos, pi, hypot, floor, sqrt, atan2
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(HERE)
D = json.load(open(KIT + '/style_edioldtown_data.json'))
AT = json.load(open(HERE + '/tex/atlas.json'))
TILE = dict(stone=3.6, ashlar=3.2, harl=2.8, slate=2.4, setts=2.88, flags=3.6, rock=12.0, lawn=3.0, leaf=2.2)
CELL = dict(b=190.0, m=95.0, d=47.5, h=1e9, p=1e9)      # h: always-on hero pieces (castle, rock), p: prototypes
B = {}
CUR = dict(layer='b', x=0.0, z=0.0, name=None)


def at(layer, x=None, z=None, name=None):
    CUR['layer'] = layer; CUR['name'] = name
    if x is not None: CUR['x'], CUR['z'] = x, z


def bucket(mat):
    if CUR['name']: k = (CUR['name'], 0, 0, mat)
    else:
        c = CELL[CUR['layer']]; k = (CUR['layer'], int((CUR['x'] + 380) // c), int((CUR['z'] + 380) // c), mat)
    return B.setdefault(k, [[], [], [], [], []])


def put(mat, V, UV, C, F, smooth=False):
    g = bucket(mat); o = len(g[0]); g[0].extend(V); g[1].extend(UV)
    g[2].extend(C if isinstance(C, list) else [C] * len(V)); g[3].extend(tuple(i + o for i in f) for f in F); g[4].extend([smooth] * len(F))


BOX = []; TEXN = list(AT)                                                 # packed boxes: built by the game (otbBuild)
SKIPB = dict(k=1, f=2, t=4, u=8, l=16, r=32)


def rec(mat, tex, o, U, N, u0, u1, w0, w1, n0, n1, col, skip, ch):
    """store a box/pane as numbers when it is upright and in a town layer; False if it must be a mesh"""
    if CUR['name'] or CUR['layer'] not in 'bmdh' or isinstance(col, list) or abs(U[1]) > 1e-4 or abs(N[1]) > 1e-4 or mat not in ('stone', 'atlas'): return False
    c = comb(o, U, (u0 + u1) / 2, UP, (w0 + w1) / 2, N, (n0 + n1) / 2); bits = sum(SKIPB[q] for q in skip)
    if U[0] * N[2] - U[2] * N[0] < 0:                                     # make u point to the viewer's right
        U = tuple(-v for v in U); bits = (bits & 15) | ((bits & 16) << 1) | ((bits & 32) >> 1)
    q = [min(31, max(0, round(math.sqrt(max(0, v)) * 31))) for v in col]
    BOX.append([round(c[0] * 64), round(c[1] * 200), round(c[2] * 64), round(atan2(-U[2], U[0]) * 10000), round((u1 - u0) * 200), round((w1 - w0) * 200), round((n1 - n0) * 500), q[0] << 10 | q[1] << 5 | q[2],
                TEXN.index(tex) if mat == 'atlas' else 255, bits | (128 if ch else 0), 'bmdh'.index(CUR['layer'])]); return True


def save(name):
    json.dump(BOX, open(HERE + '/cache/' + name + '.box.json', 'w')); pickle.dump(B, open(HERE + '/cache/' + name + '.pkl', 'wb'))
    t = {}
    for (l, a, b, m), g in B.items(): t[l] = t.get(l, 0) + sum(len(f) - 2 for f in g[3])
    print(name, t, 'total', sum(t.values()), 'boxes', len(BOX)); return t


# ---- vectors
def add(a, b, k=1.0): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): l = sqrt(dot(a, a)) or 1; return (a[0] / l, a[1] / l, a[2] / l)
def comb(o, U, u, W, w, N, n): return tuple(o[i] + U[i] * u + W[i] * w + N[i] * n for i in range(3))
UP = (0.0, 1.0, 0.0)
def mul(c, k): return tuple(min(1.0, v * k) for v in c)
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def order(P, n):
    a, b, c = P[0], P[1], P[2]
    return dot(cross(sub(b, a), sub(c, a)), n) >= 0


def quad(mat, P, n, uv, col):
    """4 (or 3) points, wound to face n; uv list; col one colour or a list."""
    if not isinstance(col, list): col = [col] * len(P)
    f = tuple(range(len(P))); put(mat, P, uv, col, [f if order(P, n) else f[::-1]])


def tuv(mat, P, U, W):
    t = TILE[mat]; return [(dot(p, U) / t, dot(p, W) / t) for p in P]


def auv(name, flip=False):
    """atlas rect -> uv of (bl, br, tr, tl); u right, v up"""
    x, y, w, h = AT[name]; u0, u1, v0, v1 = x / 2048, (x + w) / 2048, 1 - (y + h) / 1536, 1 - y / 1536
    if flip: u0, u1 = u1, u0
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def rectq(mat, o, U, W, N, u0, u1, w0, w1, n, col, tex=None, flip=False):
    """rectangle in the frame (o,U,W) at depth n"""
    if tex and dot(U, cross(W, N)) < 0: flip = not flip
    if tex and W is UP and rec(mat, tex, o, U, N, u0, u1, w0, w1, n, n, col, 'ktulr', 0): return
    P = [comb(o, U, u0, W, w0, N, n), comb(o, U, u1, W, w0, N, n), comb(o, U, u1, W, w1, N, n), comb(o, U, u0, W, w1, N, n)]
    uv = auv(tex, flip) if tex else tuv(mat, P, U, W)
    quad(mat, P, N, uv, col)


def box(mat, o, U, W, N, u0, u1, w0, w1, n0, n1, col, skip='k', ch=0.0, tex=None, taper=0.0):
    """box in frame (o; U along, W up, N out). skip letters: k back, f front, t top, u under, l left, r right.
    ch: chamfer round the front face. tex: atlas patch (else world tile). taper: front face shrinks at the top by this."""
    if W is UP and 'f' not in skip or (W is UP and 'f' in skip):
        if rec(mat, tex, o, U, N, u0, u1, w0, w1, n0, n1, col, skip, ch): return

    def face(P, n, A, Bx):
        uv = auv(tex) if tex else tuv(mat, P, A, Bx)
        quad(mat, P, n, uv, col)
    c = lambda u, w, n: comb(o, U, u, W, w, N, n)
    nu, nw, nn = (-U[0], -U[1], -U[2]), (-W[0], -W[1], -W[2]), (-N[0], -N[1], -N[2])
    e = n1 - ch
    if 'f' not in skip: face([c(u0 + ch, w0 + ch, n1), c(u1 - ch, w0 + ch, n1), c(u1 - ch, w1 - ch, n1), c(u0 + ch, w1 - ch, n1)], N, U, W)
    if 'k' not in skip: face([c(u0, w0, n0), c(u1, w0, n0), c(u1, w1, n0), c(u0, w1, n0)], nn, U, W)
    if 't' not in skip: face([c(u0, w1, e), c(u1, w1, e), c(u1, w1, n0), c(u0, w1, n0)], W, U, N)
    if 'u' not in skip: face([c(u0, w0, n0), c(u1, w0, n0), c(u1, w0, e), c(u0, w0, e)], nw, U, N)
    if 'l' not in skip: face([c(u0, w0, n0), c(u0, w0, e), c(u0, w1, e), c(u0, w1, n0)], nu, N, W)
    if 'r' not in skip: face([c(u1, w0, e), c(u1, w0, n0), c(u1, w1, n0), c(u1, w1, e)], U, N, W)
    if ch:
        hl = mul(col, 1.12) if not isinstance(col, list) else col
        def cf(P, n, A, Bx):
            quad(mat, P, n, auv(tex) if tex else tuv(mat, P, A, Bx), hl)
        if 't' not in skip: cf([c(u0 + ch, w1 - ch, n1), c(u1 - ch, w1 - ch, n1), c(u1, w1, e), c(u0, w1, e)], add(N, W), U, W)
        if 'u' not in skip: cf([c(u0, w0, e), c(u1, w0, e), c(u1 - ch, w0 + ch, n1), c(u0 + ch, w0 + ch, n1)], add(N, nw), U, W)
        if 'l' not in skip: cf([c(u0, w0, e), c(u0 + ch, w0 + ch, n1), c(u0 + ch, w1 - ch, n1), c(u0, w1, e)], add(N, nu), U, W)
        if 'r' not in skip: cf([c(u1 - ch, w0 + ch, n1), c(u1, w0, e), c(u1, w1, e), c(u1 - ch, w1 - ch, n1)], add(N, U), U, W)


def lathe(mat, prof, pos, seg, col, tex=None, smooth=True, a0=0.0, a1=2 * pi, lobes=0, amp=0.0, cols=None):
    """turned shape: prof [(r, y)...] bottom to top (outside faces out). cols: one colour per profile point."""
    V, UV, C, F = [], [], [], []; t = TILE.get(mat, 1.0); n = len(prof); full = abs(a1 - a0 - 2 * pi) < 1e-6
    r = auv(tex) if tex else None; L = 0.0; ls = [0.0]
    for i in range(1, n): L += hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]); ls.append(L)
    rm = max(p[0] for p in prof)
    for i, (rr, y) in enumerate(prof):
        for k in range(seg + 1):
            a = a0 + (a1 - a0) * k / seg; q = rr * (1 + amp * abs(sin(lobes * a / 2)) if lobes else 1)
            V.append((pos[0] + cos(a) * q, pos[1] + y, pos[2] + sin(a) * q))
            if r: UV.append((r[0][0] + (r[1][0] - r[0][0]) * k / seg, r[0][1] + (r[2][1] - r[0][1]) * ls[i] / (L or 1)))
            else: UV.append((a * max(1, round(rm * 2 * pi / t)) / (2 * pi) if full else a * rm / t, (pos[1] + ls[i]) / t))
            C.append(cols[i] if cols else col)
    for i in range(n - 1):
        for k in range(seg):
            a, b, c, d = i * (seg + 1) + k, i * (seg + 1) + k + 1, (i + 1) * (seg + 1) + k + 1, (i + 1) * (seg + 1) + k
            f = [d, c, b, a]
            if prof[i][0] < 1e-6: f = [d, c, a]
            elif prof[i + 1][0] < 1e-6: f = [d, b, a]
            F.append(tuple(f))
    put(mat, V, UV, C, F, smooth)


def tube(mat, path, rad, seg, col, tex=None, smooth=True, cap=False):
    V, UV, C, F = [], [], [], []; t = TILE.get(mat, 1.0); r = auv(tex) if tex else None; L = 0; n = len(path)
    if not isinstance(rad, (list, tuple)): rad = [rad] * n
    ref = (0.31, 0.2, 0.93)
    for i, p in enumerate(path):
        T = norm(sub(path[min(i + 1, n - 1)], path[max(i - 1, 0)])); X = norm(cross(ref if abs(dot(ref, T)) < .95 else (1, 0, 0), T)); Y = cross(T, X)
        if i: L += sqrt(dot(sub(p, path[i - 1]), sub(p, path[i - 1])))
        for k in range(seg + 1):
            a = 2 * pi * k / seg; V.append(tuple(p[j] + (X[j] * cos(a) + Y[j] * sin(a)) * rad[i] for j in range(3)))
            UV.append((r[0][0] + (r[1][0] - r[0][0]) * k / seg, r[0][1] + (r[2][1] - r[0][1]) * (i / max(1, n - 1))) if r else (k / seg * max(1, round(rad[0] * 6.3 / t)), L / t))
            C.append(col[i] if isinstance(col, list) else col)
    for i in range(n - 1):
        for k in range(seg):
            a = i * (seg + 1) + k; F.append((a, a + 1, a + seg + 2, a + seg + 1))
    put(mat, V, UV, C, F, smooth)


_ICO = {}
def ico(sub):
    if sub in _ICO: return _ICO[sub]
    t = (1 + sqrt(5)) / 2
    V = [norm(v) for v in [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(sub):
        M, N = {}, []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in M: V.append(norm(tuple((V[a][i] + V[b][i]) / 2 for i in range(3)))); M[k] = len(V) - 1
            return M[k]
        for a, b, c in F: x, y, z = mid(a, b), mid(b, c), mid(c, a); N += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = N
    _ICO[sub] = (V, F); return V, F


def blob(mat, pos, r, s, sub, seed, bump, c0, c1, smooth=True, tex=None):
    """lumpy ball; colour from c0 (under) to c1 (top)"""
    V0, F = ico(sub); rnd = random.Random(seed); ph = [rnd.uniform(0, 6.3) for _ in range(6)]; V, UV, C = [], [], []
    t = TILE.get(mat, 1.0); R = auv(tex) if tex else None
    for x, y, z in V0:
        k = 1 + bump * (sin(3.1 * x + ph[0]) * cos(2.7 * z + ph[1]) + .7 * sin(4.3 * y + ph[2] + 2 * x) + .5 * sin(6.1 * z + ph[3]) * cos(5.3 * x + ph[4]))
        p = (pos[0] + x * r * s[0] * k, pos[1] + y * r * s[1] * k, pos[2] + z * r * s[2] * k); V.append(p)
        if R: UV.append((R[0][0] + (R[1][0] - R[0][0]) * (.5 + .5 * x), R[0][1] + (R[2][1] - R[0][1]) * (.5 + .5 * y)))
        else:
            a = atan2(z, x); UV.append((a * r / t, y * r / t * 1.2))
        C.append(mix(c0, c1, min(1, max(0, .5 + .55 * y))))
    if not R:   # box projection per face keeps the leaf / rock pattern even (no pole pinching)
        V2, U2, C2, F2 = [], [], [], []
        for f in F:
            a, b, c = (V[i] for i in f); n = cross(sub3(b, a), sub3(c, a)); ax = max(range(3), key=lambda i: abs(n[i])); i0, i1 = [(2, 1), (0, 2), (0, 1)][ax]
            o = len(V2); V2 += [a, b, c]; U2 += [(p[i0] / t, p[i1] / t) for p in (a, b, c)]; C2 += [C[i] for i in f]; F2.append((o, o + 1, o + 2))
        if not smooth: put(mat, V2, U2, C2, F2, False); return
        put(mat, V2, U2, C2, F2, True); return
    put(mat, V, UV, C, F, smooth)


sub3 = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2])


# ---- 2D
def area2(r): return sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r))) / 2


def in_ring(x, z, r):
    c = False; j = len(r) - 1
    for i in range(len(r)):
        a, b = r[i], r[j]
        if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]: c = not c
        j = i
    return c


def seg_dist(x, z, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz or 1
    t = max(0, min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / L2)); return hypot(x - a[0] - dx * t, z - a[1] - dz * t)


def clean_ring(r, eps=.05):
    out = []
    for p in r:
        if not out or hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > eps: out.append((p[0], p[1]))
    if len(out) > 2 and hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < eps: out.pop()
    return out


def simplify(r, eps=.25):
    """drop points that lie on the line between their neighbours (within eps): long straight walls stay one quad"""
    ch = True; r = list(r)
    while ch and len(r) > 4:
        ch = False
        for i in range(len(r)):
            a, p, b = r[i - 1], r[i], r[(i + 1) % len(r)]
            if seg_dist(p[0], p[1], a, b) < eps and hypot(p[0]-a[0], p[1]-a[1]) + hypot(p[0]-b[0], p[1]-b[1]) < hypot(a[0]-b[0], a[1]-b[1]) * 1.02: r.pop(i); ch = True; break
    return r


def offset_ring(r, d):
    """inwards by d for a ring with positive area2 (outward normal (dz,-dx))"""
    n = len(r); out = []
    for i in range(n):
        p0, p1, p2 = r[i - 1], r[i], r[(i + 1) % n]
        a = hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1; b = hypot(p2[0] - p1[0], p2[1] - p1[1]) or 1
        n1 = (-(p1[1] - p0[1]) / a, (p1[0] - p0[0]) / a); n2 = (-(p2[1] - p1[1]) / b, (p2[0] - p1[0]) / b)
        m = (n1[0] + n2[0], n1[1] + n2[1]); l = hypot(*m)
        if l < 1e-4: m = n1
        else: m = (m[0] / l, m[1] / l)
        k = m[0] * n1[0] + m[1] * n1[1]; L = d / max(k, .35); out.append((p1[0] + m[0] * L, p1[1] + m[1] * L))
    return out


def ring_ok(o, off, d):
    if len(off) < 3: return False
    A0, A1 = area2(o), area2(off)
    if A1 <= 0 or A1 > A0: return False
    per = sum(hypot(o[i][0] - o[i - 1][0], o[i][1] - o[i - 1][1]) for i in range(len(o))); ex = A0 - per * d
    return ex > 0 and abs(A1 - ex) < .25 * A0 and all(in_ring(x, z, o) for x, z in off)


def earclip(pts, idx):
    """triangles of a simple polygon (indices), any winding"""
    A = sum(pts[idx[i - 1]][0] * pts[idx[i]][1] - pts[idx[i]][0] * pts[idx[i - 1]][1] for i in range(len(idx)))
    if A < 0: idx = idx[::-1]
    idx = list(idx); T = []; guard = 0
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(idx) > 3 and guard < 20000:
        n = len(idx); hit = False
        for i in range(n):
            guard += 1; ia, ib, ic = idx[i - 1], idx[i], idx[(i + 1) % n]; a, b, c = pts[ia], pts[ib], pts[ic]
            if cr(a, b, c) <= 1e-9: continue
            if any(j not in (ia, ib, ic) and cr(a, b, pts[j]) >= -1e-9 and cr(b, c, pts[j]) >= -1e-9 and cr(c, a, pts[j]) >= -1e-9 and pts[j] not in (a, b, c) for j in idx): continue
            T.append((ia, ib, ic)); idx.pop(i); hit = True; break
        if not hit: idx.pop(min(range(n), key=lambda i: abs(cr(pts[idx[i - 1]], pts[idx[i]], pts[idx[(i + 1) % n]]))))
    if len(idx) == 3: T.append(tuple(idx))
    return T


def tess(rings):
    """polygon with holes -> (pts, triangles): each hole is joined to the outer ring by its nearest visible bridge"""
    pts = [tuple(p) for r in rings for p in r]; base = [0]
    for r in rings: base.append(base[-1] + len(r))
    out = list(range(len(rings[0])))
    if area2(rings[0]) < 0: out = out[::-1]
    for h in sorted(range(1, len(rings)), key=lambda h: -max(p[0] for p in rings[h])):
        hi = list(range(base[h], base[h + 1]))
        if area2(rings[h]) > 0: hi = hi[::-1]
        best = min(((pts[a][0] - pts[b][0]) ** 2 + (pts[a][1] - pts[b][1]) ** 2, i, j) for i, a in enumerate(out) for j, b in enumerate(hi))
        _, i, j = best; out = out[:i + 1] + hi[j:] + hi[:j + 1] + out[i:]
    return pts, earclip(pts, out)


def flat(mat, rings, y, col, tile=None):
    pts, T = tess(rings); t = tile or TILE[mat]; V = [(x, y, z) for x, z in pts]; F = []
    for a, b, c in T:
        n = cross(sub(V[b], V[a]), sub(V[c], V[a])); F.append((a, b, c) if n[1] >= 0 else (a, c, b))
    u0, v0 = math.floor(pts[0][0] / t), math.floor(pts[0][1] / t); put(mat, V, [(x / t - u0, z / t - v0) for x, z in pts], col, F)


def min_rect(r):
    best = None
    for i in range(len(r)):
        a, b = r[i - 1], r[i]; L = hypot(b[0] - a[0], b[1] - a[1])
        if L < .5: continue
        ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; us = [p[0] * ux + p[1] * uz for p in r]; vs = [-p[0] * uz + p[1] * ux for p in r]
        A = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or A < best[0]: best = (A, ux, uz, min(us), max(us), min(vs), max(vs))
    A, ux, uz, u0, u1, v0, v1 = best; cu, cv = (u0 + u1) / 2, (v0 + v1) / 2; hu, hv = (u1 - u0) / 2, (v1 - v0) / 2
    c = (cu * ux - cv * uz, cu * uz + cv * ux)
    if hv > hu: ux, uz, hu, hv = -uz, ux, hv, hu
    return c, (ux, uz), hu, hv, A


# ---- the place
PLAT = [tuple(p) for p in D['plateau']]; H = D['H']; GATE, MILE = D['gate'], D['mile']; SPAWN = D['spawn']; FC = D['fountain']


def ground(x, z):
    ins = in_ring(x, z, PLAT); d = min(seg_dist(x, z, PLAT[i], PLAT[(i + 1) % len(PLAT)]) for i in range(len(PLAT)))
    n = sin(x * .19 + z * .07) * .5 + sin(z * .23 - x * .11) * .3 + sin((x + z) * .47) * .2; R = 20 + n * 6
    h = H if ins else (H * (1 - d / R) ** .55 if d < R else 0); g, m = GATE, MILE; dx, dz = m[0] - g[0], m[1] - g[1]; L = hypot(dx, dz)
    t = ((x - g[0]) * dx + (z - g[1]) * dz) / (L * L); off = abs(((x - g[0]) * dz - (z - g[1]) * dx) / L)
    if -.1 < t < 1 and off < 26: h = max(h, H * (1 - max(0, t)) * (1 if off < 14 else max(0, 1 - (off - 14) / 12)))
    return h


def ramp_t(x, z):
    g, m = GATE, MILE; dx, dz = m[0] - g[0], m[1] - g[1]; L = hypot(dx, dz)
    return ((x - g[0]) * dx + (z - g[1]) * dz) / (L * L), ((x - g[0]) * dz - (z - g[1]) * dx) / L


BLD = []
for i, b in enumerate(D['buildings']):
    rr = [clean_ring(r) for r in b['p']]; rr = [r for r in rr if len(r) >= 3]
    if not rr: continue
    if area2(rr[0]) < 0: rr[0] = rr[0][::-1]
    for k in range(1, len(rr)):
        if area2(rr[k]) > 0: rr[k] = rr[k][::-1]
    xs, zs = [p[0] for p in rr[0]], [p[1] for p in rr[0]]
    BLD.append(dict(i=i, rings=rr, h=b['h'], y0=b['y0'], n=b['n'], inC=b['inC'], bb=(min(xs), min(zs), max(xs), max(zs)), c=(sum(xs) / len(xs), sum(zs) / len(zs))))
GRID = {}
for k, b in enumerate(BLD):
    x0, z0, x1, z1 = b['bb']
    for gx in range(int(x0 // 20), int(x1 // 20) + 1):
        for gz in range(int(z0 // 20), int(z1 // 20) + 1): GRID.setdefault((gx, gz), []).append(k)


def bld_at(x, z, skip=-1):
    for k in GRID.get((int(x // 20), int(z // 20)), []):
        if k == skip: continue
        q = BLD[k]['bb']
        if q[0] <= x <= q[2] and q[1] <= z <= q[3] and in_ring(x, z, BLD[k]['rings'][0]): return k
    return -1


FLB = []
for f in D['footLines']:
    xs, zs = [p[0] for p in f], [p[1] for p in f]; FLB.append((f, (min(xs) - 8, min(zs) - 8, max(xs) + 8, max(zs) + 8)))


def near_street(x, z, extra=5):
    for f, q in FLB:
        if q[0] <= x <= q[2] and q[1] <= z <= q[3] and any(seg_dist(x, z, f[i], f[i + 1]) < 4.5 for i in range(len(f) - 1)): return True
    return any(seg_dist(x, z, r['p'][i], r['p'][i + 1]) < r['w'] / 2 + extra for r in D['roadLines'] for i in range(len(r['p']) - 1))
