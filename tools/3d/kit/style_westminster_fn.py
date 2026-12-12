# Westminster (london_westminster, crafted 'wm') in the Cartoon look ("style B"): Big Ben (the Elizabeth Tower) with
# glowing dials, the Palace of Westminster with buttresses, lancet windows, pinnacles and steep slate roofs, the Victoria
# Tower with its Union flag, the London Eye, Westminster Bridge's green parapets and three-globe lamps, two K6 phone boxes,
# and every other OSM building as a chunky London building (Portland stone, stucco, yellow stock and red brick) on its
# exact footprint (the game's collision is unchanged).
# Data: kit/europe_westminster.json from tools/3d/kit/europe_data.py (the footprints after prepareLondon).
# Run in Blender: exec with SHOTS='abcd' -> renders in kit/preview/; with EXPORT=<path.glb> -> joined by material, exported.
import os, math, json, random, re
SCN = 'style_westminster'
_kit = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
exec(compile(open(os.path.join(_kit, 'style_europe_lib.py')).read(), 'style_europe_lib.py', 'exec'))
D = json.load(open(os.path.join(KIT, 'europe_westminster.json')))
random.seed(5)

# ---------------- palette (the game's Cartoon grade adds ~40% saturation: keep these a little soft) ----------------
M = dict(
    portland=mat('portland', (230, 212, 172), .75), portlandD=mat('portlandD', (198, 178, 142), .8),
    stucco=mat('stucco', (246, 234, 208), .6, coat=.1), stuccoD=mat('stuccoD', (212, 198, 170), .7),
    stock=mat('stock', (214, 170, 116), .85), stockD=mat('stockD', (176, 134, 90), .85),
    redb=mat('redb', (196, 92, 70), .85), redbD=mat('redbD', (150, 66, 52), .85),
    trim=mat('trim', (252, 248, 238), .45, coat=.2),
    slate=mat('slate', (84, 100, 124), .55, coat=.25), lead=mat('lead', (122, 132, 148), .65),
    glass=mat('glass', (40, 70, 116), .12, coat=.6, spec=.7), glassLit=mat('glassLit', (48, 80, 126), .12, coat=.6, spec=.7),
    goth=mat('goth', (226, 196, 146), .7), gothD=mat('gothD', (200, 166, 116), .75), gothL=mat('gothL', (242, 228, 196), .6),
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
    V, F = rbox(.28, 2.9, .22, .03, 1)
    P.append((xf(V, (x, 0, .11)), F))
V, F = rbox(2.0, .3, .34, .04, 1)
P.append((xf(V, (0, 2.9, .17)), F))
V, F = rbox(1.9, .22, .7, .03, 1)                       # step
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
    V, F = lathe([(.17, 0), (.13, .5), (.17, .56), (.17, .62), (.12, .62), (0, .5)], 6)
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

# gothic: pointed lancet window (stone frame, glass, mullion and transom), buttress, pinnacle, merlon
def lancet(w, h, n=8):
    pts = [(-w / 2, 0), (w / 2, 0)]
    r = w * .9
    # right arc from (w/2, h - rise) up to the point (0, h)
    rise = math.sqrt(r * r - (r - w / 2) ** 2)
    cxr = w / 2 - r
    a0, a1 = 0.0, math.asin(rise / r)
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        pts.append((cxr + r * cos(a), h - rise + r * sin(a)))
    for i in range(1, n + 1):
        a = a1 - (a1 - a0) * i / n
        pts.append((-(cxr + r * cos(a)), h - rise + r * sin(a)))
    # dedupe the apex
    out = []
    for p in pts:
        if not out or hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-4:
            out.append(p)
    return out


def scale_pts(pts, k, cy):
    return [(x * k, cy + (y - cy) * k) for x, y in pts]


L_in = lancet(1.05, 3.1, 3)
L_out = [(x * 1.28, (y - 1.4) * 1.12 + 1.4) for x, y in L_in]
fv, ff = frame2d(L_out, L_in, .22)
P = [(fv, ff)]
for x, y, sx, sy in ((0, 0, .1, 2.95), (0, 1.6, 1.05, .1)):
    V, F = rbox(sx, sy, .1, 0, 1)
    P.append((xf(V, (x, y, .06)), F))
V, F = rbox(1.6, .18, .34, 0, 1)
P.append((xf(V, (0, -.18, .17)), F))
make_proto('lancet', M['gothL'], P)
gv, gf = extrude2d(L_in, .04)
make_proto('lancet_g', M['glass'], [(xf(gv, (0, 0, .03)), gf)])
make_proto('lancet_gL', M['glassLit'], [(xf(gv, (0, 0, .03)), gf)])
V, F = rbox(.9, 1.0, .55, 0, 1)                      # buttress (scaled to the wall height per instance)
make_proto('butt', M['gothD'], [(xf(V, (0, 0, .2)), F)])
P = []
V, F = rbox(1.0, .5, 1.0, 0, 1)
P.append((xf(V, (0, 0, .2)), F))
V, F = lathe([(.5, 0), (.48, 1.2), (.3, 1.35), (.12, 3.0), (0, 3.4)], 6)
P.append((xf(V, (0, .5, .2)), F))
make_proto('pinn', M['gothL'], P)
make_proto('pinn_t', M['gold'], [(xf(lathe([(0, -.15), (.14, 0), (.12, .14), (0, .3)], 8)[0], (0, 3.95, .2)), lathe([(0, -.15), (.14, 0), (.12, .14), (0, .3)], 8)[1])])
V, F = rbox(.7, .75, .42, 0, 1)
make_proto('merlon', M['gothL'], [(V, F)])
V, F = rbox(.8, .8, .5, 0, 1)
make_proto('merlon_p', M['portland'], [(V, F)])

def stack_count():
    return sum(len(v) for v in PLACE.values())


# ---------------- generic London buildings on their footprints ----------------
WALL = Acc('wm_wall')
ROOF = Acc('wm_roof')
DOORC = ['doorR', 'doorB', 'doorG', 'doorK', 'doorY', 'doorB', 'doorK']


RINGS = []
for _b in D['buildings']:
    _r = ccw([list(p) for p in _b['r']])
    RINGS.append((_r, (min(p[0] for p in _r), min(p[1] for p in _r), max(p[0] for p in _r), max(p[1] for p in _r))))


def hidden_side(x, z, me=None):
    """true if (x, z) is inside another building (a party wall or a yard between joined buildings)"""
    for r, bb in RINGS:
        if r is me or x < bb[0] or x > bb[2] or z < bb[1] or z > bb[3]:
            continue
        if in_ring(x, z, r):
            return True
    return False


def edge_hidden(a, b, nx, nz, r):
    mx, mz = (a[0] + b[0]) / 2 + nx * 1.5, (a[1] + b[1]) / 2 + nz * 1.5
    return in_ring(mx, mz, r) or hidden_side(mx, mz)


def windows_on(r, y0, h, sty, stone, tall, door_edge=None, door_col='doorK'):
    first = True
    for ei, (a, b, L, ux, uz, nx, nz, yaw) in enumerate(edges_out(r)):
        if L < 2.6 or edge_hidden(a, b, nx, nz, r):
            continue
        n = max(1, int((L - 1.6) / 3.6))
        step = L / n
        floors = [y0 + 1.05] if h < 30 else []
        y = y0 + 4.6
        while y + 2.5 < y0 + h - .8:
            floors.append(y)
            y += 3.5 if not tall else 4.2
        di = n // 2 if ei == door_edge else -1
        for i in range(n):
            t = (i + .5) * step
            x, z = a[0] + ux * t, a[1] + uz * t
            for fi, fy in enumerate(floors):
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
                if stone and sty == 'portland':
                    inst('lint_p' if sty == 'portland' else 'lint_t', (pos[0], fy + (2.45 if big else 2.0) * 1.15, pos[2]), yaw, 1.15)


def uk_building(b, bi):
    r = clean_ring(b['r'])
    if len(r) < 3:
        return
    r = ccw(r)
    h, y0 = b['h'], b.get('y0', 0) or 0
    hv = ((bi * 2654435761) % 1013) / 1013
    sty = 'portland' if h > 30 else ['portland', 'portland', 'stucco', 'stock', 'stock', 'redb'][int(hv * 6)]
    wm, pm, tm = (M[k] for k in STY[sty])
    stone = sty in ('portland', 'stucco')
    prism('w', r, y0 - .3, y0 + h, wm, acc=WALL)
    if stone and h >= 8:
        band(r, y0 - .3, y0 + 3.85, .12, pm, WALL)                  # a rusticated ground floor
    else:
        band(r, y0 - .3, y0 + .85, .14, pm, WALL)
    if h >= 8:
        band(r, y0 + 3.85, y0 + 4.15, .16, tm, WALL)
        # corner pilasters / quoins at the outside corners
        n = len(r)
        for i in range(n):
            a, b_, c = r[i - 1], r[i], r[(i + 1) % n]
            cr = (b_[0] - a[0]) * (c[1] - b_[1]) - (b_[1] - a[1]) * (c[0] - b_[0])
            la, lc = hypot(b_[0] - a[0], b_[1] - a[1]), hypot(c[0] - b_[0], c[1] - b_[1])
            if cr > 0 and la > 3 and lc > 3:
                ang = atan2(b_[1] - a[1], b_[0] - a[0])
                inst('pil_p' if sty == 'portland' else 'pil_t', (b_[0], y0 - .3, b_[1]), -ang, (1, h - .3, 1))
    rounded_band(r, y0 + h - .6, .55, .38, tm, WALL)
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
            for (a, bb, L, ux, uz, nx, nz, yaw) in edges_out(r):
                if L < 6:
                    continue
                nd = int((L - 3) / 6.0)
                for i in range(nd):
                    t = (i + .5) * L / nd
                    inst('dorm', (a[0] + ux * t - nx * 1.2, top + .3, a[1] + uz * t - nz * 1.2), yaw)
                    inst('dorm_w', (a[0] + ux * t - nx * 1.2, top + .3, a[1] + uz * t - nz * 1.2), yaw)
                    inst('dorm_g', (a[0] + ux * t - nx * 1.2, top + .3, a[1] + uz * t - nz * 1.2), yaw)
    # the longest street side gets the front door
    best, de = 0, None
    for ei, (a, bb, L, ux, uz, nx, nz, yaw) in enumerate(edges_out(r)):
        if L > best:
            best, de = L, ei
    windows_on(r, y0, h, sty, stone, h > 14 and sty in ('portland', 'stucco'), de if h < 30 else None, DOORC[bi % len(DOORC)])


def gothic_building(b, bi):
    r = clean_ring(b['r'], .6)
    if len(r) < 3:
        return
    r = ccw(r)
    h, y0 = b['h'], b.get('y0', 0) or 0
    prism('g', r, y0 - .3, y0 + h, M['goth'], acc=WALL)
    band(r, y0 - .3, y0 + 1.2, .2, M['gothD'], WALL)
    for yy in [y for y in (y0 + 6.4, y0 + 12.9, y0 + 19.4) if y < y0 + h - 3]:
        band(r, yy, yy + .3, .12, M['gothL'], WALL)
    band(r, y0 + h - .5, y0 + h + .7, .15, M['gothL'], WALL)
    for (a, bb, L, ux, uz, nx, nz, yaw) in edges_out(r):
        if L < 2:
            continue
        hid = edge_hidden(a, bb, nx, nz, r)
        nb = max(1, int(round(L / 5.2)))
        step = L / nb
        for i in range(nb + 1):
            t = i * step
            x, z = a[0] + ux * t, a[1] + uz * t
            if i < nb or True:
                inst('butt', (x, y0 - .3, z), yaw, (1, h + .3 + 1.0, 1))
                if i % 2 == 0:
                    inst('pinn', (x, y0 + h + .7, z), yaw)
                    inst('pinn_t', (x, y0 + h + .7, z), yaw)
        for i in range(nb):
            t = (i + .5) * step
            x, z = a[0] + ux * t, a[1] + uz * t
            fy = y0 + 1.6
            while fy + 3.3 < y0 + h - .8 and not hid:
                inst('lancet', (x, fy, z), yaw)
                inst('lancet_gL' if random.random() < .3 else 'lancet_g', (x, fy, z), yaw)
                fy += 6.5
        nm = int(L / 1.25)
        for i in range(nm):
            t = (i + .5) * L / nm
            inst('merlon', (a[0] + ux * t + nx * .05, y0 + h + .7, a[1] + uz * t + nz * .05), yaw)
    q = mansard(r, y0 + h + .05, 5.0, 4.0, M['gslate'], M['gslateD'], ROOF, ridge_m=M['gothL'])
    if q is not None and abs(area2(q)) > 250:
        ridge_roofs(q, y0 + h + 5.0, M['gslate'], ROOF, width=9.0, rise=4.2, ridge_m=M['gold'])
    return q


# ---------------- Big Ben (the Elizabeth Tower) ----------------
def big_ben(c, ang):
    yaw = -ang
    cx, cz = c
    A = Acc('bigben')
    W = lambda V, dy=0: xf(V, (cx, dy, cz), yaw)

    def bx(m, x, y, z, sx, sy, sz, bev=.12):
        V, F = rbox(sx, sy, sz, bev, 2)
        A.add(m, W(xf(V, (x, y, z))), F)

    def face(fn):
        for k in range(4):
            fn(k * pi / 2)

    def rot(V, a):
        return xf(V, (0, 0, 0), a)

    S = 11.0
    bx(M['gothD'], 0, -.5, 0, S + 1.6, 3.5, S + 1.6, .25)       # plinth
    bx(M['goth'], 0, 3, 0, S, 49, S, .2)                          # shaft
    for sx in (-1, 1):
        for sz in (-1, 1):
            bx(M['gothD'], sx * (S / 2 - .1), 2, sz * (S / 2 - .1), 1.7, 51.5, 1.7, .2)   # corner buttresses
            V, F = lathe([(.7, 0), (.66, 1.0), (.4, 1.2), (.28, 3.4), (0, 4.4)], 8, pi / 8)
            A.add(M['gothL'], W(xf(V, (sx * (S / 2 - .1), 53.5, sz * (S / 2 - .1)))), F)
    for y in (12, 22, 32, 42, 49.5):
        bx(M['gothL'], 0, y, 0, S + .7, .6, S + .7, .2)
    # vertical ribs and small lancet windows in the panels, every face
    for k in range(4):
        a = k * pi / 2
        for u in (-2.75, 0, 2.75):
            V, F = rbox(.4, 46, .5, .1, 1)
            A.add(M['gothL'], W(rot(xf(V, (u, 3.5, S / 2 + .1)), a)), F)
        for y in (6, 15.5, 25.5, 35.5, 44):
            for u in (-4.1, -1.4, 1.4, 4.1):
                V, F = extrude2d(lancet(1.1, 3.6, 4), .2)
                A.add(M['shade'], W(rot(xf(V, (u, y, S / 2 + .02)), a)), F)
                V, F = frame2d([(x * 1.3, (yy - 1.8) * 1.12 + 1.8) for x, yy in lancet(1.1, 3.6, 4)], lancet(1.1, 3.6, 4), .25)
                A.add(M['gothL'], W(rot(xf(V, (u, y, S / 2)), a)), F)
    # the clock stage: wider, with a big glowing dial on each face
    CS = 12.8
    bx(M['goth'], 0, 50, 0, CS, 12, CS, .25)
    bx(M['gothL'], 0, 49.6, 0, CS + .6, .7, CS + .6, .2)
    bx(M['gothL'], 0, 61.6, 0, CS + .8, .8, CS + .8, .25)
    DY, DR = 56.0, 4.6
    for k in range(4):
        a = k * pi / 2
        zf = CS / 2
        V, F = rbox(CS - .6, CS - 1.2, .3, .15, 2)               # gold square frame round the dial
        A.add(M['gold'], W(rot(xf(V, (0, DY - (CS - 1.2) / 2, zf + .02)), a)), F)
        V, F = rbox(CS - 1.6, CS - 2.2, .3, .1, 1)
        A.add(M['goth'], W(rot(xf(V, (0, DY - (CS - 2.2) / 2, zf + .12)), a)), F)
        V, F = lathe([(0, 0), (DR, 0), (DR, .25), (DR - .1, .35), (0, .35)], 48)  # the dial disc (faces +y -> turn to +z)
        A.add(M['dial'], W(rot(xf(V, (0, DY, zf + .2), pitch=pi / 2), a)), F)
        V, F = tube([(DR * cos(t), DY + DR * sin(t), zf + .62) for t in [i / 48 * 2 * pi for i in range(49)]], .32, 8, False)
        A.add(M['gold'], W(rot(V, a)), F)
        V, F = tube([((DR - 1.0) * cos(t), DY + (DR - 1.0) * sin(t), zf + .58) for t in [i / 48 * 2 * pi for i in range(49)]], .08, 6, False)
        A.add(M['black'], W(rot(V, a)), F)
        for hh in range(12):
            t = hh / 12 * 2 * pi
            V, F = rbox(.28, .9, .12, .04, 1)
            A.add(M['black'], W(rot(xf(V, ((DR - 1.2) * sin(t), DY + (DR - 1.2) * cos(t), zf + .6), roll=-t), a)), F)
        # hands: hour at ten past (pointing 10), minute at 2 -> "ten past ten"
        for L_, w_, t in ((2.6, .34, -2 * pi / 12 * 2), (3.6, .22, 2 * pi / 12 * 2)):
            pts = [(-w_ / 2, -.5), (w_ / 2, -.5), (w_ * .7, L_ * .6), (0, L_), (-w_ * .7, L_ * .6)]
            V, F = extrude2d(pts, .1)
            A.add(M['black'], W(rot(xf(V, (0, DY, zf + .72), roll=-t), a)), F)
        V, F = lathe([(0, 0), (.45, 0), (.4, .2), (0, .3)], 12)
        A.add(M['gold'], W(rot(xf(V, (0, DY, zf + .75), pitch=pi / 2), a)), F)
        # gold spandrels in the corners
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts = [(0, 0), (1.6, 0), (0, 1.6)]
                V, F = extrude2d(pts, .12)
                A.add(M['gold'], W(rot(xf(V, (sx * (CS / 2 - 1.0), DY + sy * (CS / 2 - 1.6), zf + .3), roll=(0 if sx < 0 and sy > 0 else pi / 2 if sx < 0 else pi if sy < 0 else -pi / 2) + pi), a)), F)
        # a gable over each clock
        pts = [(-5.6, 0), (5.6, 0), (0, 3.6)]
        V, F = extrude2d(pts, .6)
        A.add(M['goth'], W(rot(xf(V, (0, 62.4, zf - .1)), a)), F)
        V, F = tube([(-5.8, 62.4, zf + .2), (0, 66.2, zf + .2), (5.8, 62.4, zf + .2)], .22, 6, True)
        A.add(M['gold'], W(rot(V, a)), F)
        V, F = lathe([(0, 0), (.25, 0), (.18, .8), (0, 1.5)], 8)
        A.add(M['gold'], W(rot(xf(V, (0, 66.0, zf + .2)), a)), F)
    for sx in (-1, 1):
        for sz in (-1, 1):
            V, F = lathe([(.8, 0), (.75, 1.4), (.45, 1.6), (.3, 4.2), (0, 5.4)], 8, pi / 8)
            A.add(M['goth'], W(xf(V, (sx * CS / 2, 62.4, sz * CS / 2))), F)
            V, F = lathe([(0, 0), (.22, .1), (0, .6)], 8)
            A.add(M['gold'], W(xf(V, (sx * CS / 2, 67.8, sz * CS / 2))), F)
    # belfry: dark arcade with gold columns
    bx(M['shade'], 0, 62.4, 0, 10.2, 8, 10.2, .1)
    for k in range(4):
        a = k * pi / 2
        for u in (-5.0, -2.5, 0, 2.5, 5.0):
            V, F = lathe([(.42, 0), (.32, .4), (.3, 6.6), (.42, 7.0)], 8)
            A.add(M['gold'] if abs(u) < 5 else M['goth'], W(rot(xf(V, (u, 62.6, 5.2)), a)), F)
        for u in (-3.75, -1.25, 1.25, 3.75):
            V, F = frame2d([(x * 1.0, y) for x, y in lancet(2.5, 6.4)], [(x * .82, y * .97) for x, y in lancet(2.5, 6.4)], .3)
            A.add(M['goth'], W(rot(xf(V, (u, 62.6, 5.05)), a)), F)
    bx(M['gothL'], 0, 70, 0, 11.6, .9, 11.6, .2)
    # the spire roof: a tall pyramid with gold ribs, lucarnes, a little lantern and a needle with a cross
    Rb, Ht = 5.9, 16.0
    V = [(-Rb, 70.9, -Rb), (Rb, 70.9, -Rb), (Rb, 70.9, Rb), (-Rb, 70.9, Rb), (-1.6, 70.9 + Ht, -1.6), (1.6, 70.9 + Ht, -1.6), (1.6, 70.9 + Ht, 1.6), (-1.6, 70.9 + Ht, 1.6)]
    F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
    A.add(M['gslate'], W(V), F)
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        V, F = tube([(sx * Rb, 70.9, sz * Rb), (sx * 1.6, 70.9 + Ht, sz * 1.6)], .3, 6, True)
        A.add(M['gold'], W(V), F)
    for k in range(4):
        a = k * pi / 2
        for y, s_ in ((74.5, 1.0), (80.5, .7)):
            zf = Rb - (y - 70.9) / Ht * (Rb - 1.6)
            V, F = extrude2d([(x * s_, yy * s_) for x, yy in lancet(1.6, 2.6)], .5)
            A.add(M['gold'], W(rot(xf(V, (0, y, zf)), a)), F)
            V, F = extrude2d([(x * s_ * .7, yy * s_ * .8) for x, yy in lancet(1.6, 2.6)], .2)
            A.add(M['shade'], W(rot(xf(V, (0, y + .1, zf + .3)), a)), F)
    bx(M['gold'], 0, 86.8, 0, 3.6, .5, 3.6, .1)
    for k in range(8):
        a = k / 8 * 2 * pi
        V, F = rbox(.3, 2.4, .3, .05, 1)
        A.add(M['gold'], W(xf(V, (1.4 * cos(a), 87.3, 1.4 * sin(a)))), F)
    bx(M['shade'], 0, 87.3, 0, 2.4, 2.4, 2.4, .1)
    V, F = lathe([(1.9, 0), (1.9, .4), (1.2, .6), (.5, 4.0), (.22, 7.0), (0, 7.6)], 8, pi / 8)
    A.add(M['gslate'], W(xf(V, (0, 89.7, 0))), F)
    V, F = lathe([(0, 0), (.45, .2), (.45, .5), (0, .9)], 10)
    A.add(M['gold'], W(xf(V, (0, 96.9, 0))), F)
    V, F = rbox(.24, 2.4, .24, .05, 1)
    A.add(M['gold'], W(xf(V, (0, 97.6, 0))), F)
    V, F = rbox(1.3, .24, .24, .05, 1)
    A.add(M['gold'], W(xf(V, (0, 99.0, 0))), F)
    objs = A.done()
    for o in objs:
        if o.data.materials[0] == M['dial']:
            o['apart'] = 'wm_dial'
    return objs


# ---------------- the Victoria Tower, with its Union flag ----------------
def union_flag(x, y, z, yaw, Wf=12.0, Hf=6.0):
    """a waving Union flag: blue field, white and red diagonals, white and red crosses (layers a hair apart)"""
    parts = []
    nseg = 16

    def strip(m, x0, y0, x1, y1, w, dz):
        # a straight strip from (x0,y0) to (x1,y1) of width w, subdivided along x so it can wave
        L = hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -uy, ux
        V, F = [], []
        for i in range(nseg + 1):
            t = i / nseg
            px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            V.append((px + nx * w / 2, py + ny * w / 2, dz))
            V.append((px - nx * w / 2, py - ny * w / 2, dz))
        for i in range(nseg):
            F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        parts.append((m, V, F))

    strip(M['flagB'], 0, Hf / 2, Wf, Hf / 2, Hf, 0)
    for (a, b, c, d) in ((0, 0, Wf, Hf), (0, Hf, Wf, 0)):
        strip(M['flagW'], a, b, c, d, Hf * .2, .03)
        strip(M['flagR'], a, b, c, d, Hf * .07, .06)
    strip(M['flagW'], 0, Hf / 2, Wf, Hf / 2, Hf / 3, .09)
    strip(M['flagW'], Wf / 2, 0, Wf / 2, Hf, Hf / 3 * Wf / Wf, .09)
    strip(M['flagR'], 0, Hf / 2, Wf, Hf / 2, Hf / 5, .12)
    strip(M['flagR'], Wf / 2, 0, Wf / 2, Hf, Hf / 5, .12)
    A = Acc('flag')
    for m, V, F in parts:
        # clip to the flag rectangle and wave
        V2 = []
        for (px, py, dz) in V:
            px = min(max(px, 0), Wf)
            py = min(max(py, 0), Hf)
            w = sin(px / Wf * 2.6 * pi - .6) * .45 * (px / Wf) + .15 * sin(py / Hf * pi)
            V2.append((px, py - .25 * (px / Wf) ** 2, w + dz))
        A.add(m, xf(V2, (x, y, z), yaw), F)
    return A.done(sharp=0)


def victoria(c, ang):
    yaw = -ang
    cx, cz = c
    A = Acc('victoria')
    W = lambda V: xf(V, (cx, 0, cz), yaw)

    def rot(V, a):
        return xf(V, (0, 0, 0), a)

    S = 21.0
    V, F = rbox(S + 2, 4, S + 2, .3, 2)
    A.add(M['gothD'], W(xf(V, (0, -.5, 0))), F)
    V, F = rbox(S, 84, S, .3, 2)
    A.add(M['goth'], W(V), F)
    for y in (16, 30, 44, 58, 72, 83.5):
        V, F = rbox(S + .8, .7, S + .8, .2, 1)
        A.add(M['gothL'], W(xf(V, (0, y, 0))), F)
    for sx in (-1, 1):
        for sz in (-1, 1):
            V, F = lathe([(2.6, -.5), (2.6, 88), (3.0, 88.4), (3.0, 89.6), (2.2, 90), (1.6, 95), (.5, 98.5), (0, 99.5)], 8, pi / 8)
            A.add(M['gothD'], W(xf(V, (sx * S / 2, 0, sz * S / 2))), F)
            V, F = lathe([(0, 0), (.4, .2), (0, 1.2)], 8)
            A.add(M['gold'], W(xf(V, (sx * S / 2, 99.4, sz * S / 2))), F)
            for y in (16, 30, 44, 58, 72):
                V, F = lathe([(2.9, 0), (2.9, .7)], 8, pi / 8)
                A.add(M['gothL'], W(xf(V, (sx * S / 2, y, sz * S / 2))), F)
    for k in range(4):
        a = k * pi / 2
        for u in (-5.4, -1.8, 1.8, 5.4):
            V, F = rbox(.45, 78, .5, .1, 1)
            A.add(M['gothL'], W(rot(xf(V, (u, 4.5, S / 2 + .1)), a)), F)
        for y in (19, 33, 47, 61, 74.5):
            for u in (-7.2, -3.6, 0, 3.6, 7.2):
                L_ = lancet(1.6, 6.5 if y < 70 else 5.5, 5)
                V, F = extrude2d(L_, .2)
                A.add(M['glass'], W(rot(xf(V, (u, y, S / 2 + .02)), a)), F)
                V, F = frame2d([(x * 1.25, (yy - 3) * 1.08 + 3) for x, yy in L_], L_, .3)
                A.add(M['gothL'], W(rot(xf(V, (u, y, S / 2)), a)), F)
        # crenellated top
        for i in range(14):
            u = -S / 2 + .8 + i * (S - 1.6) / 13
            V, F = rbox(.9, 1.4, .6, .08, 2)
            A.add(M['gothL'], W(rot(xf(V, (u, 84.2, S / 2 - .1)), a)), F)
    # the royal entrance arch on the river side and the opposite side
    for a in (0, pi):
        L_ = lancet(9.0, 13.0, 12)
        V, F = extrude2d(L_, .4)
        A.add(M['shade'], W(rot(xf(V, (0, 0, S / 2 + .05)), a)), F)
        V, F = frame2d([(x * 1.18, yy * 1.08) for x, yy in L_], L_, .8)
        A.add(M['gothL'], W(rot(xf(V, (0, 0, S / 2)), a)), F)
        V, F = rbox(10, 1.2, .6, .15, 2)
        A.add(M['gold'], W(rot(xf(V, (0, 14.8, S / 2 + .2)), a)), F)
    V = [(-S / 2, 84, -S / 2), (S / 2, 84, -S / 2), (S / 2, 84, S / 2), (-S / 2, 84, S / 2), (0, 89, 0)]
    A.add(M['gslate'], W(V), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    # flagpole and the flag
    V, F = tube([(0, 86, 0), (0, 106, 0)], [.35, .2], 8, True)
    A.add(M['white'], W(V), F)
    V, F = lathe([(0, 0), (.5, .2), (0, .9)], 10)
    A.add(M['gold'], W(xf(V, (0, 105.9, 0))), F)
    objs = A.done()
    px, pz = W([(0, 0, 0)])[0][0], W([(0, 0, 0)])[0][2]
    objs += union_flag(px + .25 * cos(yaw), 98.6, pz - .25 * sin(yaw), yaw + .5)
    return objs


# ---------------- the London Eye ----------------
def london_eye(c, ang):
    yaw = -ang
    A = Acc('eye')
    W = lambda V: xf(V, (c[0], 0, c[1]), yaw)
    R, H = 60.0, 74.0
    N = 32
    for zz in (-2.2, 2.2):
        V, F = tube([(R * cos(t), H + R * sin(t), zz) for t in [i / 128 * 2 * pi for i in range(129)]], .9, 8, False)
        A.add(M['eye'], W(V), F)
        V, F = tube([((R - 4) * cos(t), H + (R - 4) * sin(t), zz * .6) for t in [i / 128 * 2 * pi for i in range(129)]], .45, 6, False)
        A.add(M['eye'], W(V), F)
    for i in range(N * 2):
        t0, t1 = i / (N * 2) * 2 * pi, (i + 1) / (N * 2) * 2 * pi
        for zz in (-2.2, 2.2):
            V, F = tube([(R * cos(t0), H + R * sin(t0), zz), ((R - 4) * cos(t1), H + (R - 4) * sin(t1), zz * .6)], .22, 4, False)
            A.add(M['eye'], W(V), F)
        V, F = tube([(R * cos(t0), H + R * sin(t0), -2.2), (R * cos(t0), H + R * sin(t0), 2.2)], .25, 4, False)
        A.add(M['eye'], W(V), F)
    for i in range(N):
        t = i / N * 2 * pi
        for zz in (-4.5, 4.5):
            V, F = tube([(0, H, zz), ((R - 4) * cos(t), H + (R - 4) * sin(t), zz * .13)], .12, 4, False)
            A.add(M['eye'], W(V), F)
        # the capsule: a glass pebble with white end rings, hanging outside the rim
        px, py = (R + 2.6) * cos(t), H + (R + 2.6) * sin(t)
        V, F = lathe([(0, -2.9), (.9, -2.75), (1.5, -2.2), (1.75, -1.2), (1.8, 0), (1.75, 1.2), (1.5, 2.2), (.9, 2.75), (0, 2.9)], 14)
        A.add(M['pod'], W(xf(V, (px, py, 0), pitch=pi / 2)), F)
        for zz in (-2.4, 2.4):
            V, F = lathe([(1.62, -.12), (1.7, 0), (1.62, .12)], 14)
            A.add(M['eye'], W(xf(V, (px, py, zz), pitch=pi / 2)), F)
        V, F = rbox(.9, .5, 1.1, .1, 1)
        A.add(M['eye'], W(xf(V, (px * (R + .6) / (R + 2.6), H + (py - H) * (R + .6) / (R + 2.6) - .25, 0))), F)
    V, F = lathe([(0, -6), (2.0, -6), (3.4, -4), (3.4, 4), (2.0, 6), (0, 6)], 20)
    A.add(M['eye'], W(xf(V, (0, H, 0), pitch=pi / 2)), F)
    V, F = lathe([(0, -7.5), (1.2, -7.5), (1.2, 7.5), (0, 7.5)], 12)
    A.add(M['gold'], W(xf(V, (0, H, 0), pitch=pi / 2)), F)
    # the A-frame legs from the bank, and the backstay cables
    for sx in (-1, 1):
        V, F = tube([(sx * 22, 0, -30), (sx * 3, H, -5)], [2.0, 1.3], 10, True)
        A.add(M['eye'], W(V), F)
        V, F = tube([(sx * 3, H - 2, -5), (sx * 26, 0, -72)], .25, 4, False)
        A.add(M['eye'], W(V), F)
    V, F = tube([(-12, 37, -17), (12, 37, -17)], .8, 8, True)
    A.add(M['eye'], W(V), F)
    for sx in (-1, 1):
        V, F = rbox(5, 1.6, 5, .3, 2)
        A.add(M['portlandD'], W(xf(V, (sx * 22, -.6, -30))), F)
    return A.done()


# ---------------- Westminster Bridge: green parapets and three-globe lamps ----------------
P = []
V, F = rbox(3.05, .22, .42, .06, 2)
P.append((V, F))
V, F = rbox(3.05, .22, .36, .08, 2)
P.append((xf(V, (0, .95, 0)), F))
for x in (-1.0, -.33, .33, 1.0):
    V, F = lathe([(.1, 0), (.16, .18), (.08, .45), (.12, .6), (.1, .76)], 6)
    P.append((xf(V, (x, .2, 0)), F))
V, F = rbox(.36, 1.25, .5, .06, 2)
P.append((xf(V, (-1.45, 0, 0)), F))
make_proto('rail', M['green'], P)
P = []
V, F = lathe([(.62, 0), (.62, .3), (.45, .45), (.4, 1.1), (.26, 1.3), (.2, 4.4), (.26, 4.55), (.2, 4.7), (.12, 5.0), (0, 5.05)], 10)
P.append((V, F))
for a in (0, 2 * pi / 3, 4 * pi / 3):
    V, F = tube([(0, 4.3, 0), (.6 * cos(a), 4.5, .6 * sin(a)), (.85 * cos(a), 4.85, .85 * sin(a))], .07, 6, True)
    P.append((V, F))
make_proto('lamp', M['green'], P)
P = []
for a in (0, 2 * pi / 3, 4 * pi / 3):
    V, F = lathe([(0, 0), (.2, .02), (.27, .18), (.24, .38), (.14, .5), (0, .52)], 10)
    P.append((xf(V, (.85 * cos(a), 4.86, .85 * sin(a))), F))
V, F = lathe([(0, 0), (.22, .05), (.2, .3), (0, .6)], 10)
P.append((xf(V, (0, 5.0, 0)), F))
make_proto('lampglobe', M['lampG'], P)
P = []
for a in (0, 2 * pi / 3, 4 * pi / 3):
    V, F = lathe([(0, 0), (.08, .04), (0, .22)], 6)
    P.append((xf(V, (.85 * cos(a), 5.37, .85 * sin(a))), F))
make_proto('lampcap', M['gold'], P)


def bridge():
    for x, z, ry, lamp in D['rails']:
        yaw = ry                      # the game's rail yaw (local x along the road)
        inst('rail', (x, 0, z), yaw)
        if lamp:
            inst('lamp', (x, 1.2, z), yaw)
            inst('lampglobe', (x, 1.2, z), yaw)
            inst('lampcap', (x, 1.2, z), yaw)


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


def central_tower(x, z, y):
    """the Palace's octagonal Central Tower: a lantern of lancets and pinnacles under a slate spire"""
    A = Acc('central')
    V, F = lathe([(6.2, 0), (6.2, 12), (6.8, 12.3), (6.8, 13), (5.4, 13.4), (5.4, 18), (6.0, 18.3), (6.0, 19)], 8, pi / 8)
    A.add(M['goth'], xf(V, (x, y, z)), F)
    for k in range(8):
        a = k / 8 * 2 * pi
        rr = 6.2 * cos(pi / 8) + .02
        V, F = extrude2d(lancet(2.4, 7.4, 4), .2)
        A.add(M['glassLit'], xf(xf(V, (0, 2.6, rr)), (x, y, z), a), F)
        V, F = frame2d([(px * 1.25, (py - 3.7) * 1.1 + 3.7) for px, py in lancet(2.4, 7.4, 4)], lancet(2.4, 7.4, 4), .3)
        A.add(M['gothL'], xf(xf(V, (0, 2.6, rr - .02)), (x, y, z), a), F)
        b_ = a + pi / 8
        V, F = lathe([(.5, 0), (.45, 1.2), (.3, 1.4), (.1, 4.2), (0, 4.6)], 6)
        A.add(M['gothL'], xf(V, (x + 6.5 * sin(b_), y + 19, z + 6.5 * cos(b_))), F)
        V, F = lathe([(0, 0), (.18, .1), (0, .5)], 6)
        A.add(M['gold'], xf(V, (x + 6.5 * sin(b_), y + 23.5, z + 6.5 * cos(b_))), F)
    V, F = lathe([(5.6, 0), (4.2, 5), (2.2, 11), (.5, 16), (0, 17)], 8, pi / 8)
    A.add(M['gslate'], xf(V, (x, y + 19, z)), F)
    V, F = lathe([(0, 0), (.4, .2), (0, 1.2)], 8)
    A.add(M['gold'], xf(V, (x, y + 35.8, z)), F)
    return A.done()


# ---------------- build ----------------
nb = ng = 0
for bi, b in enumerate(D['buildings']):
    if b.get('v') == 13:
        gothic_building(b, bi)
        ng += 1
        if re.search('palace of westminster', b.get('n', ''), re.I):
            r = ccw(clean_ring(b['r'], .6))
            o = obb(r)
            # a point well inside the palace for the Central Tower
            best = None
            for k in range(-6, 7):
                for j in range(-4, 5):
                    px = o['cx'] + cos(o['ang']) * k * o['W'] / 16 - sin(o['ang']) * j * o['D'] / 12
                    pz = o['cz'] + sin(o['ang']) * k * o['W'] / 16 + cos(o['ang']) * j * o['D'] / 12
                    if in_ring(px, pz, r):
                        dmin = min(hypot(px - a[0], pz - a[1]) for a in r)
                        if best is None or dmin - abs(k) * .8 > best[0]:
                            best = (dmin - abs(k) * .8, px, pz)
            if best:
                central_tower(best[1], best[2], b['h'] + 4.5)
    else:
        uk_building(b, bi)
        nb += 1
WALL.done()
ROOF.done()
big_ben(D['bigben']['c'], D['bigben']['ang'])
victoria(D['victoria']['c'], D['victoria']['ang'])
if D.get('eye'):
    london_eye(D['eye']['c'], D['eye']['ang'])
bridge()
for x, z, yaw in ((66, -9.9, 0), (56.89, -1.37, 1.7)):
    phone_box(x, z, yaw)
veg_kit()
ninst = flush_instances()

# ---------------- preview-only ground (the game keeps its own) ----------------
if not globals().get('EXPORT'):
    PG = Acc('pv')
    for poly in D['land']:
        r = poly[0]
        PG.add(M['pave'], [(x, 0, z) for x, z in r], [tuple(range(len(r)))[::-1]])
    for poly in D['grass']:
        r = poly[0]
        PG.add(M['grass'], [(x, .04, z) for x, z in r], [tuple(range(len(r)))[::-1]])
    for rl in D['roadLines']:
        p = rl['p']
        for i in range(len(p) - 1):
            a, b = p[i], p[i + 1]
            L = hypot(b[0] - a[0], b[1] - a[1])
            if L < .1:
                continue
            nx, nz = -(b[1] - a[1]) / L * rl['w'] / 2, (b[0] - a[0]) / L * rl['w'] / 2
            PG.add(M['asph'], [(a[0] + nx, .03, a[1] + nz), (b[0] + nx, .03, b[1] + nz), (b[0] - nx, .03, b[1] - nz), (a[0] - nx, .03, a[1] - nz)], [(0, 1, 2, 3)])
    PG.add(M['water'], [(-900, -1.0, -900), (900, -1.0, -900), (900, -1.0, 900), (-900, -1.0, 900)], [(0, 1, 2, 3)])
    for o in PG.done():
        o['preview'] = 1

sun = setup_world(sun_rot=(40, 0, -150), sun_e=6.0, sky=(80, 160, 255), sky_s=.7, exposure=.2)
if globals().get('EXPORT'):
    result = export_glb(EXPORT)
    result.update({'buildings': nb, 'gothic': ng, 'instances': ninst})
    json.dump(result, open(os.path.join(OUT, 'westminster_done.json'), 'w'))
else:
    shots = globals().get('SHOTS', 'ab')
    done = []
    sp = D.get('spawn_game', D['spawn'])
    bb = D['bigben']['c']
    V = {'a': ((sp[0] + 8, 4.0, sp[1] + 2), (bb[0], 42, bb[1]), 26),
         'b': ((260, 150, 210), (20, 10, 60), 22),
         'c': ((-70, 3.5, -40), (0, 30, 20), 22),
         'd': ((235, 3.0, -16), (330, 50, -280), 24),
         'e': ((40, 6, -60), (0, 60, 0), 22),
         'f': ((60, 30, 330), (-40, 40, 240), 24)}
    for k in shots:
        loc, tgt, lens = V[k]
        done.append(shoot('westminster_fn_%s.png' % k, loc, tgt, lens))
    result = {'renders': done, 'buildings': nb, 'gothic': ng, 'instances': ninst}
json.dump(result, open(os.path.join(OUT, 'westminster_done.json'), 'w'))
