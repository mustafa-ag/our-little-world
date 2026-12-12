# The shared UK kit for the europe agent's London and Oadby places (exec'd after style_europe_lib.py and after the place
# script has loaded D = its europe_<place>.json): a London palette, low-poly instanced windows / doors / chimneys /
# dormers / quoins, and uk_building(), which dresses any OSM footprint as a chunky London building (Portland stone,
# stucco, yellow stock or red brick) with a rusticated or plinth ground floor, string course, rounded cornice, a hipped
# or mansard slate roof with chimneys and dormers, sash windows and a coloured front door on the longest street side.
# Walls stand exactly on the footprint the game uses for collision. Windows and bands skip party walls (edges whose
# outside is inside another building).
# ---------------- palette (the game's Cartoon grade adds ~40% saturation: keep these a little soft) ----------------
M = dict(
    portland=mat('portland', (222, 198, 152), .75), portlandD=mat('portlandD', (186, 162, 124), .8),
    stucco=mat('stucco', (238, 220, 186), .6, coat=.1), stuccoD=mat('stuccoD', (200, 182, 150), .7),
    stock=mat('stock', (214, 170, 116), .85), stockD=mat('stockD', (176, 134, 90), .85),
    redb=mat('redb', (196, 92, 70), .85), redbD=mat('redbD', (150, 66, 52), .85),
    trim=mat('trim', (246, 242, 232), .45, coat=.2),
    slate=mat('slate', (84, 100, 124), .55, coat=.25), lead=mat('lead', (122, 132, 148), .65),
    glass=mat('glass', (30, 54, 96), .25, coat=.5, spec=.6), glassLit=mat('glassLit', (40, 64, 106), .25, coat=.5, spec=.6),
    goth=mat('goth', (218, 186, 134), .7), gothD=mat('gothD', (192, 156, 106), .75), gothL=mat('gothL', (236, 218, 180), .6),
    gold=mat('gold', (246, 196, 72), .25, spec=.9, metal=.35, coat=.4),
    dial=mat('dial', (252, 248, 232), .35), black=mat('black', (36, 38, 46), .45, coat=.3),
    gslate=mat('gslate', (70, 88, 118), .5, coat=.3), gslateD=mat('gslateD', (58, 72, 98), .6), shade=mat('shade', (60, 52, 44), .9),
    green=mat('green', (40, 128, 92), .4, coat=.5), lampG=mat('lampG', (255, 238, 190), .3, emit=1.5),
    red=mat('red', (222, 34, 40), .3, coat=.6), white=mat('white', (250, 250, 248), .4, coat=.2),
    brick=mat('brick', (176, 84, 62), .85), pot=mat('pot', (214, 120, 76), .7),
    doorR=mat('doorR', (206, 36, 52), .3, coat=.6), doorB=mat('doorB', (36, 84, 176), .3, coat=.6),
    doorG=mat('doorG', (28, 120, 84), .3, coat=.6), doorK=mat('doorK', (34, 36, 44), .3, coat=.6),
    doorY=mat('doorY', (240, 186, 40), .3, coat=.6),
    eye=mat('eye', (244, 246, 250), .3, coat=.4, metal=.2), pod=mat('pod', (180, 224, 246), .05, coat=.9, spec=.9),
    flagB=mat('flagB', (20, 50, 140), .6, sheen=.3), flagR=mat('flagR', (214, 24, 40), .6, sheen=.3), flagW=mat('flagW', (250, 250, 250), .6, sheen=.3),
    # preview-only ground (the game keeps its own ground, roads and Thames)
    pave=mat('pave', (214, 208, 196), .9), asph=mat('asph', (70, 74, 84), .9), grass=mat('grass', (110, 196, 84), .8),
    water=mat('water', (60, 150, 210), .05, coat=1.0, spec=1.0),
)
STY = {  # wall, plinth, trim, weight
    'portland': ('portland', 'portlandD', 'trim'), 'stucco': ('stucco', 'stuccoD', 'trim'),
    'stock': ('stock', 'stockD', 'trim'), 'redb': ('redb', 'redbD', 'trim')}

# ---------------- instanced parts (kept low-poly: there are thousands of each) ----------------
def quad(w, h, y0=0.0, z=0.0):
    return [(-w / 2, y0, z), (w / 2, y0, z), (w / 2, y0 + h, z), (-w / 2, y0 + h, z)], [(0, 1, 2, 3)]


def rect_pts(w, h, y0=0.0):
    return [(-w / 2, y0), (w / 2, y0), (w / 2, y0 + h), (-w / 2, y0 + h)]


def sash_parts(w=1.15, h=1.95):
    """a white sash window frame: the frame face and its inner reveal, the meeting rail, a sill (32 triangles)"""
    f, d = .12, .11
    V, F = frame2d(rect_pts(w, h), rect_pts(w - 2 * f, h - 2 * f, f), d)
    n = 4
    F = [fc for k, fc in enumerate(F) if k % 3 != 1]          # no outer sides (they sit against the wall)
    P = [(V, F)]
    y = h * .5
    P.append(([(-w / 2 + f, y - .04, .06), (w / 2 - f, y - .04, .06), (w / 2 - f, y + .04, .06), (-w / 2 + f, y + .04, .06),
               (-w / 2 + f, y + .04, 0), (w / 2 - f, y + .04, 0)], [(0, 1, 2, 3), (3, 2, 5, 4)]))
    V, F = rbox(w + .3, .12, .26, 0, 1)                   # sill
    P.append((xf(V, (0, -.12, .13)), F))
    return P


make_proto('win', M['trim'], sash_parts())
make_proto('win_tall', M['trim'], sash_parts(1.15, 2.4))
make_proto('glass', M['glass'], [quad(.95, 1.75, .1, .02)])
make_proto('glassL', M['glassLit'], [quad(.95, 1.75, .1, .02)])
make_proto('glass_tall', M['glass'], [quad(.95, 2.2, .1, .02)])
make_proto('glassL_tall', M['glassLit'], [quad(.95, 2.2, .1, .02)])
# a stone lintel over the stone buildings' windows
V, F = rbox(1.5, .24, .16, 0, 1)
make_proto('lint_p', M['portland'], [(xf(V, (0, 0, .08)), F)])
make_proto('lint_t', M['trim'], [(xf(V, (0, 0, .08)), F)])

V, F = rbox(.9, 1.0, .9, 0, 1)
make_proto('pil_t', M['trim'], [(V, F)])
make_proto('pil_p', M['portlandD'], [(V, F)])

# London front doors: a panelled door with a fanlight, a white pilaster surround with a little cornice, and a step
def door_parts():
    P = []
    V, F = rbox(1.15, 2.3, .12, 0, 1)
    P.append((xf(V, (0, .25, .06)), F))
    for y in (.55, 1.55):
        for x in (-.27, .27):
            V, F = rbox(.4, .8, .06, 0, 1)
            P.append((xf(V, (x, y, .13)), F))
    return P


for c in ('doorR', 'doorB', 'doorG', 'doorK', 'doorY'):
    make_proto(c, M[c], door_parts())
P = []
for x in (-.75, .75):
    V, F = rbox(.28, 2.9, .22, 0, 1)
    P.append((xf(V, (x, 0, .11)), F))
V, F = rbox(2.0, .3, .34, 0, 1)
P.append((xf(V, (0, 2.9, .17)), F))
V, F = rbox(1.9, .22, .7, 0, 1)                         # step
P.append((xf(V, (0, 0, .35)), F))
fan = [(.55 * cos(a), 2.56 + .3 * sin(a)) for a in [i / 10 * pi for i in range(11)]]
make_proto('door_sur', M['trim'], P)
fanV, fanF = extrude2d([(x, y) for x, y in fan] + [(-.55, 2.55), (.55, 2.55)][:0], .04)
make_proto('fan', M['glassLit'], [(xf(fanV, (0, 0, .08)), fanF)])

# chimney stacks: brick with a stone cap, and three chimney pots
P = []
V, F = rbox(1.7, 2.4, .95, 0, 1)
P.append((V, F))
V, F = rbox(1.95, .25, 1.15, 0, 1)
P.append((xf(V, (0, 2.4, 0)), F))
make_proto('chim', M['brick'], P)
P = []
for x in (-.5, 0, .5):
    V, F = lathe([(.17, 0), (.14, .58), (0, .5)], 5)
    P.append((xf(V, (x, 2.65, 0)), F))
make_proto('pots', M['pot'], P)
# dormer (slate cheeks and roof, facing +z) and its white window
P = []
V = [(-.75, 0, -1.4), (.75, 0, -1.4), (.75, 0, 0), (-.75, 0, 0), (-.75, 1.5, -1.4), (.75, 1.5, -1.4), (.75, 1.5, 0), (-.75, 1.5, 0)]
F = [(0, 1, 2, 3)[::-1], (3, 2, 6, 7), (1, 0, 4, 5), (0, 3, 7, 4), (2, 1, 5, 6)]
P.append((V, F))
V = [(-.95, 1.45, .15), (.95, 1.45, .15), (0, 2.2, .15), (-.95, 1.45, -1.5), (.95, 1.45, -1.5), (0, 2.2, -1.5)]
F = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (0, 2, 5, 3), (1, 4, 5, 2)]
P.append((V, F))
make_proto('dorm', M['slate'], P)
make_proto('dorm_w', M['trim'], [(xf(v, (0, .3, 0), s=.62), f) for v, f in sash_parts(1.15, 1.55)])
make_proto('dorm_g', M['glass'], [quad(.6, .85, .38, .02)])
# ---------------- generic London buildings on their footprints ----------------
WALL = Acc('wm_wall')
ROOF = Acc('wm_roof')
DOORC = ['doorR', 'doorB', 'doorG', 'doorK', 'doorY', 'doorB', 'doorK']


UK_OPT = globals().get('UK_OPT', {})
RINGS = []
GRID = {}
for _b in D['buildings']:
    _r = ccw([list(p) for p in _b['r']])
    _bb = (min(p[0] for p in _r), min(p[1] for p in _r), max(p[0] for p in _r), max(p[1] for p in _r))
    RINGS.append((_r, _bb))
    for gx in range(int(_bb[0] // 40), int(_bb[2] // 40) + 1):
        for gz in range(int(_bb[1] // 40), int(_bb[3] // 40) + 1):
            GRID.setdefault((gx, gz), []).append(len(RINGS) - 1)
RGRID = {}
for _rl in D['roadLines']:
    _p = _rl['p']
    for _i in range(len(_p) - 1):
        a, b = _p[_i], _p[_i + 1]
        for gx in range(int(min(a[0], b[0]) // 40) - 1, int(max(a[0], b[0]) // 40) + 2):
            for gz in range(int(min(a[1], b[1]) // 40) - 1, int(max(a[1], b[1]) // 40) + 2):
                RGRID.setdefault((gx, gz), []).append((a, b, _rl['w']))


def hidden_side(x, z, me=None):
    """true if (x, z) is inside another building (a party wall or a yard between joined buildings)"""
    for k in GRID.get((int(x // 40), int(z // 40)), ()):
        r, bb = RINGS[k]
        if r is me or x < bb[0] or x > bb[2] or z < bb[1] or z > bb[3]:
            continue
        if in_ring(x, z, r):
            return True
    return False


def road_near(x, z, extra=7.0):
    """the width of a road whose kerb is within extra metres of (x, z), else 0"""
    best = 0
    for a, b, w in RGRID.get((int(x // 40), int(z // 40)), ()):
        dx, dz = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dz * dz or 1e-9
        t = max(0, min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / L2))
        d = hypot(x - a[0] - dx * t, z - a[1] - dz * t)
        if d < w / 2 + extra:
            best = max(best, w)
    return best


def edge_hidden(a, b, nx, nz, r):
    mx, mz = (a[0] + b[0]) / 2 + nx * 1.5, (a[1] + b[1]) / 2 + nz * 1.5
    return in_ring(mx, mz, r) or hidden_side(mx, mz)


SHOPC = UK_OPT.get('shopc', ['shopR', 'shopN', 'shopG', 'shopK', 'shopP', 'shopT'])
if UK_OPT.get('shops'):
    for _c, _rgb in (('shopR', (196, 40, 52)), ('shopN', (32, 52, 112)), ('shopG', (30, 112, 72)), ('shopK', (40, 40, 48)),
                     ('shopP', (124, 50, 112)), ('shopT', (34, 146, 156))):
        M[_c] = mat(_c, _rgb, .35, coat=.5)
    M['shopglass'] = mat('shopglass', (70, 112, 142), .1, coat=.7, spec=.8)
    W_ = 4.0
    P = []
    for _x in (-W_ / 2 + .15, W_ / 2 - .15):
        V, F = rbox(.3, 3.5, .3, 0, 1)
        P.append((xf(V, (_x, 0, .15)), F))
    V, F = rbox(W_, .75, .35, 0, 1)
    P.append((xf(V, (0, 2.85, .17)), F))
    V, F = rbox(W_ - .6, .55, .2, 0, 1)
    P.append((xf(V, (0, 0, .1)), F))
    V, F = rbox(W_ + .2, .12, .45, 0, 1)
    P.append((xf(V, (0, 3.6, .22)), F))
    V, F = rbox(.08, 2.2, .08, 0, 1)                 # a glazing bar
    P.append((xf(V, (0, .55, .08)), F))
    for _c in SHOPC:
        make_proto(_c, M[_c], P)
    make_proto('shopgl', M['shopglass'], [quad(W_ - .6, 2.25, .55, .05)])
    P = []
    _xs = -1.2
    for _k, _w in enumerate((.32, .26, .34, .3, .22, .34, .28)):
        _h = .34 if _k % 3 else .4
        P.append(([(_xs, 3.04, .36), (_xs + _w, 3.04, .36), (_xs + _w, 3.04 + _h, .36), (_xs, 3.04 + _h, .36)], [(0, 1, 2, 3)]))
        _xs += _w + .08
    make_proto('shoptxt', M['trim'], P)
    def _awn(stripes):
        Vv, Ff = [], []
        n = 8
        for i in range(n):
            if stripes and i % 2:
                continue
            x0, x1 = -1.8 + 3.6 * i / n, -1.8 + 3.6 * (i + 1) / n
            o = len(Vv)
            d = .012 if stripes else 0
            Vv += [(x0, 2.75 + d, .35), (x1, 2.75 + d, .35), (x1, 2.2 + d, 1.6 + d), (x0, 2.2 + d, 1.6 + d), (x0, 1.95, 1.6 + d * 2), (x1, 1.95, 1.6 + d * 2)]
            Ff += [(o, o + 1, o + 2, o + 3), (o + 3, o + 2, o + 5, o + 4)]
        return [(Vv, Ff)]
    for _c in SHOPC:
        make_proto('awn' + _c[4:], M[_c], _awn(False))
    make_proto('awnW', M['trim'], _awn(True))


def shopfronts(a, L, ux, uz, nx, nz, yaw, y0, bi):
    """ground-floor shop units along one street side: painted surround with a fascia sign, big glass, some awnings"""
    n = max(1, int(L / 4.4))
    step = L / n
    for i in range(n):
        t = (i + .5) * step
        x, z = a[0] + ux * t + nx * .02, a[1] + uz * t + nz * .02
        c = SHOPC[(bi * 7 + i * 3) % len(SHOPC)]
        inst(c, (x, y0, z), yaw)
        inst('shopgl', (x, y0, z), yaw)
        inst('shoptxt', (x, y0, z), yaw)
        if (bi + i) % 3 == 0:
            inst('awn' + c[4:], (x, y0, z), yaw)
            inst('awnW', (x, y0, z), yaw)


def windows_on(r, y0, h, sty, stone, tall, door_edge=None, door_col='doorK', vis=None, shops=None, bi=0):
    first = True
    for ei, (a, b, L, ux, uz, nx, nz, yaw) in enumerate(edges_out(r)):
        if L < 2.6 or (vis is not None and not vis[ei]) or (vis is None and edge_hidden(a, b, nx, nz, r)):
            continue
        shop = shops is not None and shops[ei] and L >= 3.6
        if shop:
            shopfronts(a, L, ux, uz, nx, nz, yaw, y0, bi)
        n = max(1, int((L - 1.6) / UK_OPT.get('wsp', 3.6)))
        step = L / n
        floors = [y0 + 1.05] if h < 30 else []
        y = y0 + 4.6
        while y + 2.5 < y0 + h - .8:
            floors.append(y)
            y += 3.5 if not tall else 4.2
        di = n // 2 if ei == door_edge and not shop else -1
        for i in range(n):
            t = (i + .5) * step
            x, z = a[0] + ux * t, a[1] + uz * t
            for fi, fy in enumerate(floors):
                if shop and fy < y0 + 4:
                    continue
                pos = (x + nx * .01, fy, z + nz * .01)
                if fi == 0 and i == di and fy < y0 + 2:
                    inst(door_col, (x, y0, z), yaw)
                    inst('door_sur', (x, y0, z), yaw)
                    inst('fan', (x, y0, z), yaw)
                    continue
                big = tall and fi > 0 and fi == 1
                inst('win_tall' if big else 'win', pos, yaw, 1.15)
                lit = random.random() < .35
                inst(('glassL' if lit else 'glass') + ('_tall' if big else ''), pos, yaw, 1.15)
                if stone and sty == 'portland' and UK_OPT.get('lintels', True):
                    inst('lint_p' if sty == 'portland' else 'lint_t', (pos[0], fy + (2.45 if big else 2.0) * 1.15, pos[2]), yaw, 1.15)


def uk_building(b, bi):
    r = clean_ring(b['r'])
    if len(r) < 3:
        return
    r = ccw(r)
    h, y0 = b['h'], b.get('y0', 0) or 0
    hv = ((bi * 2654435761) % 1013) / 1013
    styles = UK_OPT.get('styles', ['portland', 'portland', 'stucco', 'stock', 'stock', 'redb'])
    sty = 'portland' if h > 30 else styles[int(hv * len(styles))]
    wm, pm, tm = (M[k] for k in STY[sty])
    stone = sty in ('portland', 'stucco')
    eds = list(edges_out(r))
    n_ = len(r)
    vis = [not edge_hidden(e[0], e[1], e[5], e[6], r) for e in eds]
    # band masks are per ring edge (edges_out drops zero-length ones; clean_ring leaves none)
    mask = vis if len(vis) == n_ else None
    shops = None
    if UK_OPT.get('shops'):
        shops = [v and e[2] >= 3.6 and road_near((e[0][0] + e[1][0]) / 2 + e[5] * 1.5, (e[0][1] + e[1][1]) / 2 + e[6] * 1.5, 4.5) > 0
                 for v, e in zip(vis, eds)]
    prism('w', r, y0 - .3, y0 + h, wm, acc=WALL)
    if shops and any(shops):
        band(r, y0 - .3, y0 + .15, .1, pm, WALL, mask=mask)
    elif stone and h >= 8:
        band(r, y0 - .3, y0 + 3.85, .12, pm, WALL, mask=mask)       # a rusticated ground floor
    else:
        band(r, y0 - .3, y0 + .85, .14, pm, WALL, mask=mask)
    if h >= 8:
        band(r, y0 + 3.85, y0 + 4.15, .16, tm, WALL, mask=mask)
        # corner pilasters / quoins at the outside corners
        n = len(r)
        for i in range(n):
            a, b_, c = r[i - 1], r[i], r[(i + 1) % n]
            cr = (b_[0] - a[0]) * (c[1] - b_[1]) - (b_[1] - a[1]) * (c[0] - b_[0])
            la, lc = hypot(b_[0] - a[0], b_[1] - a[1]), hypot(c[0] - b_[0], c[1] - b_[1])
            if cr > 0 and la > 3 and lc > 3:
                ang = atan2(b_[1] - a[1], b_[0] - a[0])
                inst('pil_p' if sty == 'portland' else 'pil_t', (b_[0], y0 - .3, b_[1]), -ang, (1, h - .3, 1))
    rounded_band(r, y0 + h - .6, .55, .38, tm, WALL, steps=UK_OPT.get('cornice', 3), mask=mask)
    o = obb(r)
    top = y0 + h
    if o['fill'] > .72 and o['W'] * o['D'] >= 30 and min(o['W'], o['D']) <= 26 and h < 45:
        H, ax, ridge = hip_roof(o, top + .02, .55, M['slate'], ROOF, over=.5, fascia=tm)
        c, s = cos(o['ang']), sin(o['ang'])
        for k in (-.33, .33):
            u, v = (k * o['W'], 0) if ax else (0, k * o['D'])
            px, pz = o['cx'] + u * c - v * s, o['cz'] + u * s + v * c
            hh = H * (1 - (abs(k * max(o['W'], o['D'])) - ridge) / (min(o['W'], o['D']) / 2 + .5)) if abs(k * max(o['W'], o['D'])) > ridge else H
            inst('chim', (px, top + max(0, hh) * .6, pz), -o['ang'] + (0 if ax else pi / 2))
            inst('pots', (px, top + max(0, hh) * .6, pz), -o['ang'] + (0 if ax else pi / 2))
        # dormers on the long slopes
        Lg, Sh = max(o['W'], o['D']), min(o['W'], o['D'])
        if Lg > 9 and Sh > 7:
            nd = int((Lg - 4) / 5.0)
            for side in (-1, 1):
                for i in range(nd):
                    t = ((i + .5) / nd - .5) * (Lg - 5)
                    inw = Sh / 2 + .5 - 1.6
                    u, v = (t, side * inw) if ax else (side * inw, t)
                    px, pz = o['cx'] + u * c - v * s, o['cz'] + u * s + v * c
                    yaw = -o['ang'] + (0 if side > 0 else pi) if ax else -o['ang'] + (pi / 2 if side < 0 else -pi / 2)
                    # facing outwards: local +z must point to the slope's outside
                    fx, fz = (0, side) if ax else (side, 0)
                    wx, wz = fx * c - fz * s, fx * s + fz * c
                    yaw = atan2(wx, wz)
                    hy = top + .02 + H * (1.6 / (Sh / 2 + .5)) - .3
                    for k in ('dorm', 'dorm_w', 'dorm_g'):
                        inst(k, (px, hy, pz), yaw)
    else:
        q = mansard(r, top + .02, 3.2, 2.4, M['slate'], M['lead'], ROOF)
        if q is not None and abs(area2(q)) > 300:
            oq = obb(q)
            w_, d_ = min(oq['W'] * .3, 9), min(oq['D'] * .3, 7)
            if in_ring(oq['cx'], oq['cz'], q):
                V, F = rbox(w_, 2.6, d_, .2, 2)
                ROOF.add(M['portlandD'], xf(V, (oq['cx'], top + 3.2, oq['cz']), -oq['ang']), F)
                V, F = rbox(w_ + .4, .3, d_ + .4, .1, 1)
                ROOF.add(M['trim'], xf(V, (oq['cx'], top + 5.8, oq['cz']), -oq['ang']), F)
        if q is not None:
            for ei, (a, bb, L, ux, uz, nx, nz, yaw) in enumerate(eds):
                if L < 6 or not vis[ei]:
                    continue
                nd = int((L - 3) / UK_OPT.get('dsp', 6.0))
                for i in range(nd):
                    t = (i + .5) * L / nd
                    inst('dorm', (a[0] + ux * t - nx * 1.2, top + .3, a[1] + uz * t - nz * 1.2), yaw)
                    inst('dorm_w', (a[0] + ux * t - nx * 1.2, top + .3, a[1] + uz * t - nz * 1.2), yaw)
                    inst('dorm_g', (a[0] + ux * t - nx * 1.2, top + .3, a[1] + uz * t - nz * 1.2), yaw)
    # the longest open side gets the front door
    best, de = 0, None
    for ei, (a, bb, L, ux, uz, nx, nz, yaw) in enumerate(eds):
        if L > best and vis[ei]:
            best, de = L, ei
    windows_on(r, y0, h, sty, stone, h > 14 and sty in ('portland', 'stucco'), de if h < 30 else None, DOORC[bi % len(DOORC)],
               vis=vis, shops=shops, bi=bi)
    return r, eds, vis, shops


# ---------------- K6 phone boxes (the game puts two near where she arrives; their collision stays) ----------------
def phone_box(x, z, yaw):
    A = Acc('phone')
    W = lambda V: xf(V, (x, 0, z), yaw)
    V, F = rbox(1.25, .2, 1.25, .04, 1)
    A.add(M['red'], W(V), F)
    for sx in (-1, 1):
        for sz in (-1, 1):
            V, F = rbox(.16, 2.25, .16, .04, 1)
            A.add(M['red'], W(xf(V, (sx * .52, .2, sz * .52))), F)
    for k in range(4):
        a = k * pi / 2
        V, F = rbox(.9, 1.75, .03, 0, 1)
        A.add(M['glassLit' if k == 0 else 'glass'], W(xf(xf(V, (0, .4, .53)), yaw=a)), F)
        for yy in [.4 + i * .25 for i in range(8)]:
            V, F = rbox(.92, .05, .07, .01, 1)
            A.add(M['red'], W(xf(xf(V, (0, yy, .54)), yaw=a)), F)
        for xx in (-.3, 0, .3):
            V, F = rbox(.05, 1.75, .07, .01, 1)
            A.add(M['red'], W(xf(xf(V, (xx, .4, .54)), yaw=a)), F)
        V, F = rbox(.9, .2, .06, .02, 1)
        A.add(M['white'], W(xf(xf(V, (0, 2.24, .56)), yaw=a)), F)
        V, F = extrude2d([(.6 * cos(t), .25 * sin(t)) for t in [i / 12 * pi for i in range(13)]], .2)
        A.add(M['red'], W(xf(xf(V, (0, 2.48, .55)), yaw=a)), F)
    V, F = rbox(1.2, .3, 1.2, .05, 1)
    A.add(M['red'], W(xf(V, (0, 2.15, 0))), F)
    V, F = lathe([(.62, 0), (.6, .25), (.45, .45), (0, .55)], 16, pi / 4)
    A.add(M['red'], W(xf(V, (0, 2.45, 0))), F)
    V, F = lathe([(0, 0), (.1, .03), (.08, .15), (0, .2)], 8)
    A.add(M['gold'], W(xf(V, (0, 2.98, 0))), F)
    return A.done()


