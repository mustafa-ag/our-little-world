# Kite B: shapes shared by the parts (exec after lib.py)
P = 'kiB_paint'
def fr(x, y, z, a=0.):
    """Upright frame at (x, y, z) turned by a: u right, v up, d towards the viewer (a = 0 faces the sea, +z)."""
    c, s = math.cos(a), math.sin(a); return lambda u, v, d=0: (x + u * c + d * s, y + v, z - u * s + d * c)
def sub(F, u0, v0, d0): return lambda u, v, d=0: F(u0 + u, v0 + v, d0 + d)
def lie(F, v0=0): return lambda u, v, d=0: F(u, v0 + d, -v)                       # on its back: d is up
def vary(b, c, k=.08):
    c = PAL[c] if isinstance(c, str) else c; r = 1 + (b.r.random() - .5) * 2 * k; return tuple(min(1, v * r) for v in c)
def hexa(b, m, Q, col, t=None, smooth=False):
    """Box from 8 corners (4 + 4, both counter-clockwise seen from the second set)."""
    b.add(m, Q, [[4, 5, 6, 7], [3, 2, 1, 0], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], col)
def beam(b, p, q, w, h, col, m=P, c=.012):
    """Bevelled square bar between two points."""
    p, q = Vector(p), Vector(q); t = (q - p).normalized(); sd = t.cross(Vector((0, 1, 0))); sd = (sd if sd.length > .05 else Vector((1, 0, 0))).normalized(); up = sd.cross(t).normalized()
    if b.lod or c <= 0: R_ = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    else: x, y = w / 2, h / 2; R_ = [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]
    n = len(R_); V = [tuple(o + sd * a + up * e) for o in (p, q) for a, e in R_]; b.add(m, V, [[k, n + k, n + (k + 1) % n, (k + 1) % n] for k in range(n)] + [list(range(n)), list(range(2 * n - 1, n - 1, -1))], col)
def boards(b, F, u0, v0, u1, v1, w=.24, col='white', k=.07, d=.035, top=None, m=P):
    """Vertical boards with grooves; top(u) lets the upper edge slope."""
    n = max(1, round((u1 - u0) / w)); g = (u1 - u0) / n
    for i in range(n):
        a, e = u0 + i * g + .006, u0 + (i + 1) * g - .006; ta, te = (top(a), top(e)) if top else (v1, v1); c = vary(b, col, k); s = .014
        if b.lod: b.add(m, [F(a, v0, d), F(e, v0, d), F(e, te, d), F(a, ta, d)], [[0, 1, 2, 3]], c); continue
        V = [F(a, v0, 0), F(a + s, v0, d), F(e - s, v0, d), F(e, v0, 0), F(a, ta, 0), F(a + s, ta, d), F(e - s, te, d), F(e, te, 0)]
        b.add(m, V, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [4, 5, 6, 7]], cols=[tuple(v * .86 for v in c), c, tuple(v * .80 for v in c), c])
_tx = {}
def text(b, s, F, size, mat='kiB_letters', col='white', depth=.05, off=.012, bev=.008, face=None, res=2):
    """Bold modelled letters centred on F's origin (baseline v = 0). Returns the width."""
    k = (s, size, depth, off, bev, res)
    if k not in _tx:
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth / 2; cu.offset = off; cu.bevel_depth = bev; cu.bevel_resolution = 0; cu.resolution_u = res; cu.align_x = 'CENTER'; cu.space_character = 1.06
        o = bpy.data.objects.new('t', cu); scene().collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        _tx[k] = ([tuple(v.co) for v in me.vertices], [(list(p.vertices), p.normal.z) for p in me.polygons]); bpy.data.objects.remove(o); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
    V, FF = _tx[k]; side = [f for f, n in FF if n < .5 and n > -.9]; fro = [f for f, n in FF if n >= .5]
    for fs, m, c in ((fro, mat, face or col), (side, P, col)):
        use = sorted({i for f in fs for i in f}); ix = {u: i for i, u in enumerate(use)}; b.add(m, [F(V[i][0], V[i][1], V[i][2] + depth / 2) for i in use], [[ix[i] for i in f] for f in fs], c)
    return max(v[0] for v in V) - min(v[0] for v in V)
def thatch(b, x0, z0, x1, z1, y, rise, rl=0., t=.20, seg=1.0):
    """Thick thatched hip roof with a shaggy lower edge. rl = extra ridge length factor."""
    m = 'kiB_thatch'; W_, D_ = x1 - x0, z1 - z0; h = min(W_, D_) / 2; rx0, rx1 = (x0 + h * .92, x1 - h * .92) if W_ > D_ else ((x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05); zc = (z0 + z1) / 2; Y = y + rise
    def pan(a, e, ra, re):                                             # eave a->e (seen from outside left to right), ridge ra->re, slightly bellied
        a, e, ra, re = map(Vector, (a, e, ra, re)); n = max(2, round((e - a).length / .34)); lv = 5; ru = random.Random(int(a.x * 7 + a.z * 13)); up = ((ra + re) / 2 - (a + e) / 2); sl = up.length; nn = (e - a).cross(up).normalized(); V, F_, UV = [], [], []
        for j in range(lv + 1):
            f = j / lv; p, q = a.lerp(ra, f), e.lerp(re, f); w0 = (e - a).length; s0 = f
            for i in range(n + 1):
                g_ = i / n; o = p.lerp(q, g_) + nn * (.10 * math.sin(math.pi * min(1, f * 1.0)) - .02); V.append(tuple(o)); UV.append((((o - a).dot((e - a).normalized())) / 2, f * sl / 2))
        FV = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(lv) for i in range(n)]
        b.add(m, V, FV, uv=[[UV[i] for i in f] for f in FV], smooth=True)
        V2, U2, F2 = [], [], []                                        # fringe: straw tufts of different length hanging over the edge
        for i in range(n * 2 + 1):
            g_ = i / (n * 2); o = a.lerp(e, g_) + nn * -.02; dr = t * (1.0 + .55 * (ru.random() - .4) + (.35 if i % 2 else 0)); out = Vector((nn.x, 0, nn.z)).normalized() * .05; V2 += [tuple(o), tuple(o + out + Vector((0, -dr, 0)))]; U2 += [(g_ * w0 / 2, .23), (g_ * w0 / 2, .02)]
        F2 = [[2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i] for i in range(n * 2)]; b.add(m, V2, F2, uv=[[U2[i] for i in f] for f in F2])
    A_, B_, C_, D2 = (x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0); R0, R1 = (rx0, Y, zc), (rx1, Y, zc)
    pan(A_, B_, R0, R1); pan(B_, C_, R1, R1); pan(C_, D2, R1, R0); pan(D2, A_, R0, R0)
    for a, e in ((A_, R0), (D2, R0), (B_, R1), (C_, R1), (R0, R1)):    # rolled hips
        if (Vector(a) - Vector(e)).length > .3: b.tube(m, [Vector(a).lerp(Vector(e), k / 4) + Vector((0, .10 * math.sin(math.pi * k / 4) + .02, 0)) for k in range(5)], .085, 6)
    b.add(P, [(x0 + .1, y - .02, z1 - .1), (x1 - .1, y - .02, z1 - .1), (x1 - .1, y - .02, z0 + .1), (x0 + .1, y - .02, z0 + .1)], [[3, 2, 1, 0]], 'wood')
def scallops(b, F, u0, u1, v, d0, d1, drop, cols=('coral', 'cream'), w=.34, val=.20):
    """Striped awning: from (v, d0) out to (v - drop, d1), rounded valance; both sides."""
    n = max(3, round((u1 - u0) / w)); g = (u1 - u0) / n
    for k in range(n):
        a, e = u0 + k * g, u0 + (k + 1) * g; c = PAL[cols[k % len(cols)]]; md = (d0 + d1) / 2; mv = v - drop * .42
        sc = [(a + g * (1 - math.cos(math.pi * i / 4)) / 2, v - drop - val * (.55 + .45 * math.sin(math.pi * i / 4))) for i in range(5)]
        V = [F(a, v, d0), F(e, v, d0), F(e, mv, md), F(a, mv, md), F(e, v - drop, d1), F(a, v - drop, d1)] + [F(p, q, d1 + .02) for p, q in sc]
        up = [[3, 2, 1, 0], [5, 4, 2, 3], [6, 7, 8, 9, 10, 4, 5]]; b.add(P, V, up + [f[::-1] for f in up], cols=[c, c, tuple(x * .93 for x in c)] + [tuple(x * .55 for x in c)] * 3)
def bulb(b, x, y, z, r=.055):
    V = [(x, y + r * 1.2, z), (x, y - r * 1.5, z)] + [(x + r * math.cos(k * 1.5708), y - r * .2, z + r * math.sin(k * 1.5708)) for k in range(4)]; b.add('kiB_glow', V, [[0, 2 + (k + 1) % 4, 2 + k] for k in range(4)] + [[1, 2 + k, 2 + (k + 1) % 4] for k in range(4)], smooth=True)
def wire(b, p, q, sag=.35, step=.62, n=6):
    p, q = Vector(p), Vector(q); at = lambda t: p.lerp(q, t) - Vector((0, sag * 4 * t * (1 - t), 0)); pts = [at(i / n) for i in range(n + 1)]
    for a, e in zip(pts, pts[1:]): b.add(P, [tuple(a + Vector((0, .012, 0))), tuple(a - Vector((0, .012, 0))), tuple(e - Vector((0, .012, 0))), tuple(e + Vector((0, .012, 0)))], [[0, 1, 2, 3], [3, 2, 1, 0]], 'iron')
    m = max(1, round((q - p).length / step))
    for i in range(m): o = at((i + .5) / m); bulb(b, o.x, o.y - .07, o.z)
def disc(b, m, x, y, z, r, seg=12, col=None): b.add(m, [(x + r * math.cos(6.2832 * k / seg), y, z - r * math.sin(6.2832 * k / seg)) for k in range(seg)], [list(range(seg))], col)
def ball(b, x, y, z, r, col, seg=8, rg=4, sy=1., cols=None, m=P):
    pr = [(r * math.sin(math.pi * i / rg) if 0 < i < rg else .0005, -r * sy * math.cos(math.pi * i / rg)) for i in range(rg + 1)]; V = [(x + p * math.cos(6.2832 * k / seg), y + h, z - p * math.sin(6.2832 * k / seg)) for p, h in pr for k in range(seg)]
    b.add(m, V, [[i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k] for i in range(rg) for k in range(seg)], col, smooth=True, cols=[cols[k % len(cols)] for i in range(rg) for k in range(seg)] if cols else None)
