# Downtown B, part 1.0: new seamless 1024 tiles (colour + normal).
#   promenade 3.0 m (cream limestone slabs 0.75, a terracotta course every 3 m), marble 2.4 m (forecourt slabs 1.2),
#   lawn 2.0 m (short grass, 1 m mowing stripes). Same helpers as kit/style_B_tex.py and kit/mamahouse_B/tiles.py.
#   exec(open(KIT+'downtown_B/tiles.py').read(), {'KIT': KIT, 'ONLY': ['promenade']})
import numpy as np, math
KIT = globals()['KIT']
_g = {'OUTDIR': KIT + 'style_B_tex/', 'ONLY': ['__defs_only__']}
exec(open(KIT + 'style_B_tex.py').read(), _g)
pnoise, smooth, save, normal_from, R = _g['pnoise'], _g['smooth'], _g['save'], _g['normal_from'], _g['R']
_h = {'KIT': KIT, 'ONLY': ['__none__']}
exec(open(KIT + 'mamahouse_B/tiles.py').read(), _h)
aniso_noise, uv_m = _h['aniso_noise'], _h['uv_m']
ONLY = globals().get('ONLY')


def promenade():
    """Warm limestone slabs 0.75 x 0.60 in running bond, 3 mm joints, per-slab tone, fine speckle. Tile 3.0 m.
    (The terracotta band along the shore is geometry, cut into the ground: a tile course would cross it.)"""
    T, S, Sv = 3.0, .75, .60
    u, v = uv_m(T, T)
    cv = np.floor(v / Sv).astype(int) % 5
    stag = (cv % 2) * S / 2
    uu = np.mod(u + stag, S); fv = v - np.floor(v / Sv) * Sv
    d = np.minimum(np.minimum(uu, S - uu), np.minimum(fv, Sv - fv))
    solid = smooth(.001, .004, d)
    cu = (np.floor(np.mod(u + stag, T) / S).astype(int)) % 4
    tone = np.random.default_rng(101).random((5, 4))[cv, cu]
    cream = np.array((.68, .55, .38))
    col = cream * (.88 + .2 * tone[..., None])
    speck = pnoise(102, 60, 260)[..., None]; big = pnoise(103, 1, 4)[..., None]
    col = col * (.93 + .12 * speck) * (.92 + .16 * big)
    joint = np.array((.40, .32, .22))
    col = joint + (col - joint) * solid[..., None]
    h = solid * .002 + (speck[..., 0] - .5) * .0004
    return col, h, (T, T)


def marble():
    T, S = 2.4, 1.2
    u, v = uv_m(T, T)
    cu = np.floor(u / S).astype(int) % 2; cv = np.floor(v / S).astype(int) % 2
    a = u - np.floor(u / S) * S; b = v - np.floor(v / S) * S
    d = np.minimum(np.minimum(a, S - a), np.minimum(b, S - b))
    solid = smooth(.0008, .002, d)
    # veins: long diagonal lines (periodic: 2 cycles of u+v over the tile) gently bent by low noise, two sets
    w1 = pnoise(111, 1, 3) * 1.6 + pnoise(112, 3, 9) * .35
    w2 = pnoise(115, 1, 4) * 1.4
    def lines(phase, k, width):
        t = np.abs(np.sin(phase))
        return 1 - smooth(0, width, t)
    v1 = lines((u + v) / T * 2 * math.pi * 1 + w1 * 2.5 + cu * 1.3 + cv * .7, 1, .05)
    v2 = lines((u - v) / T * 2 * math.pi * 2 + w2 * 3 + cv * 2.1, 2, .03) * .5
    vein = np.clip(v1 + v2, 0, 1) * (.5 + .5 * pnoise(116, 2, 8))     # veins fade in and out
    cloud = pnoise(114, 2, 12)[..., None]
    base = np.array((.80, .72, .60)); vein_c = np.array((.52, .44, .36)); warm = np.array((.86, .76, .58))
    tone = np.random.default_rng(113).random((2, 2))[cv, cu][..., None]
    col = base * (.94 + .08 * tone) + (warm - base) * cloud * .5
    col = col + (vein_c - col) * (vein[..., None] * .6)
    joint = np.array((.55, .48, .40))
    col = joint + (col - joint) * solid[..., None]
    h = solid * .0008
    return col, h, (T, T)


def lawn():
    """Short grass, 2 m tile. (21 Dec) Redone: the first version's detail was too fine and too weak (pnoise has a
    spread of only +-.1), so the 512 px game copy came out one flat green. Now clumps of 5-25 cm, blade streaks and
    25 cm-1 m patches at full contrast, which survive 512 px (4 mm a pixel). No mowing stripes in the tile: the game
    draws 2.5 m stripes in world space (dtbLawn in dtb_v20.js), they would fight a 1 m tile stripe."""
    T = 2.0
    z = lambda n: (n - .5) / .1
    blades = z(aniso_noise(121, 20, 120, 1, 4)); clump = z(pnoise(122, 8, 40)); patch = z(pnoise(124, 2, 8))
    t = np.clip(.5 + .17 * clump + .10 * blades + .10 * patch, 0, 1)[..., None]
    base = np.array((.035, .16, .02)); light = np.array((.17, .42, .06)); tip = np.array((.30, .42, .10))
    col = base + (light - base) * t
    col = col + (tip - col) * (np.clip(blades - 1.2, 0, 1) * .45)[..., None]
    h = (.5 * clump + .3 * blades + .2 * patch) * .0012
    return np.clip(col, 0, 1), h, (T, T)


def mallstone():
    """Mall facade: cream limestone panels 1.2 x 0.6 in stack bond, 6 mm shadowed reveals, soft per-panel tone. 2.4 m."""
    T, W, H = 2.4, 1.2, .6
    u, v = uv_m(T, T)
    cu = np.floor(u / W).astype(int) % 2; cv = np.floor(v / H).astype(int) % 4
    a = u - np.floor(u / W) * W; b = v - np.floor(v / H) * H
    d = np.minimum(np.minimum(a, W - a), np.minimum(b, H - b))
    solid = smooth(.002, .006, d)
    tone = np.random.default_rng(131).random((4, 2))[cv, cu][..., None]
    base = np.array((.80, .70, .54))
    fine = pnoise(132, 40, 200)[..., None]; cloud = pnoise(133, 2, 10)[..., None]
    col = base * (.92 + .10 * tone) * (.95 + .10 * fine) * (.94 + .12 * cloud)
    col = col * (1 - .10 * smooth(.05, .0, b)[..., None])             # faint shade under each panel's top reveal
    joint = np.array((.42, .35, .26))
    col = joint + (col - joint) * solid[..., None]
    h = solid * .004 + (fine[..., 0] - .5) * .0006
    return col, h, (T, T)


def shopfront():
    """Ground storey on the plain stretches: 18 m x 6 m, four shops 4.5 m wide. Stone plinth 0-0.3, lit window 0.3-3.6
    (mullions every 1.5 m, transom 3.0), bronze sign band 3.6-4.4 with an abstract light strip (no names), stone above."""
    TW, TH = 18.0, 6.0
    u, v = uv_m(TW, TH)
    shop = np.floor(u / 4.5).astype(int) % 4; su = u - np.floor(u / 4.5) * 4.5
    rng = np.random.default_rng(141)
    warm = np.array([(.95, .72, .42), (.90, .80, .62), (.98, .66, .50), (.80, .78, .72)])[shop]
    accent = np.array([(.75, .12, .15), (.10, .35, .70), (.90, .55, .10), (.15, .55, .35)])[shop]
    stone = np.array((.80, .70, .54)) * (.95 + .1 * pnoise(142, 30, 160)[..., None])
    col = stone.copy()
    # window interior: bright back wall, shelves, product blobs, a soft floor glow, darker near the glass top
    win = (v > .3) & (v < 3.6)
    shelves = (np.abs(np.mod(v - .3, .55) - .27) > .24) & (v < 2.6) & (v > .7)
    # goods: rows of upright boxes standing on each shelf (random widths/heights per slot, wraps per shop)
    sh_i = np.floor((v - .3) / .55).astype(int); sv = np.mod(v - .3, .55)       # shelf row, height above that shelf
    slot = np.floor(su / .18).astype(int); fs = np.mod(su, .18)
    rs = np.random.default_rng(143)
    hgt = rs.uniform(.20, .30, (8, 26)); wid = rs.uniform(.12, .16, (8, 26)); pick = rs.random((8, 26))
    si = np.clip(sh_i, 0, 7); sl = np.clip(slot, 0, 25)
    goods = (v > .85) & (v < 2.6) & (sv > .04) & (sv < .04 + hgt[si, sl]) & (fs < wid[si, sl]) & (pick[si, sl] > .25)
    gcol = accent * (.55 + .6 * pick[si, sl][..., None]) + (1 - pick[si, sl][..., None]) * .25
    inner = warm * (.62 + .25 * smooth(3.6, .6, v)[..., None])
    inner = np.where(shelves[..., None], inner * .45, inner)
    inner = np.where(goods[..., None], gcol, inner)
    inner = inner * (.85 + .3 * pnoise(144, 2, 8)[..., None])
    refl = smooth(.3, 3.6, v)[..., None] * .15                       # sky reflection grows towards the top
    inner = inner * (1 - refl) + np.array((.55, .68, .85)) * refl
    col = np.where(win[..., None], inner, col)
    # frames: mullions every 1.5 m (6 cm), transom at 3.0, frame round the window (8 cm), dark bronze
    bronze = np.array((.20, .14, .08))
    mu = np.abs(np.mod(su + .75, 1.5) - .75) < .03
    fr = win & (mu | (np.abs(v - 3.0) < .03) | (np.abs(v - .34) < .04) | (np.abs(v - 3.56) < .04) | (su < .08) | (su > 4.42))
    col = np.where(fr[..., None], bronze, col)
    # sign band
    sign = (v > 3.6) & (v < 4.4)
    col = np.where(sign[..., None], bronze * 1.2, col)
    # abstract logo: a rounded light bar with a round badge in front (no letters, no names)
    bar = sign & (np.abs(v - 4.0) < .09) & (su > 1.75) & (su < 3.5)
    badge = sign & (np.hypot(su - 1.45, v - 4.0) < .22)
    ring = sign & (np.abs(np.hypot(su - 1.45, v - 4.0) - .22) < .025)
    glyph = bar | badge
    col = np.where(ring[..., None], np.array((1.0, .92, .70)), col)
    col = np.where(badge[..., None] & ~ring[..., None], accent, col)
    glyph = bar
    col = np.where(glyph[..., None], np.array((1.0, .92, .70)), col)
    # pier reveal between shops (dark line) and plinth tone
    col = np.where((su < .02)[..., None] | (su > 4.48)[..., None], col * .45, col)
    col = np.where((v < .3)[..., None], stone * .85, col)
    h = np.where(win, -.01, 0.0) + np.where(fr, .012, 0) + np.where(sign, .02, 0)
    return col, h, (TW, TH)


def mallglass():
    """The glass band (12-15 m): 1.5 m panes, 6 cm silver frames, a clean tinted sky reflection: deep blue low, pale
    high, one soft bright streak, a slight per-pane tilt in tone. 6 x 3 m."""
    TW, TH = 6.0, 3.0
    u, v = uv_m(TW, TH)
    pane = np.floor(u / 1.5).astype(int) % 4; fu = np.mod(u, 1.5) / 1.5
    lo, hi = np.array((.10, .26, .46)), np.array((.52, .70, .88))
    tilt = np.random.default_rng(152).uniform(-.25, .25, 4)[pane]
    g = np.clip(v / 3.0 + tilt * (fu - .5), 0, 1)
    col = lo + (hi - lo) * smooth(0, 1, g)[..., None]
    streak = np.exp(-((v - 1.9 - .5 * tilt) / .18) ** 2)[..., None] * .35
    col = col + (np.array((.95, .97, 1.0)) - col) * streak
    col = col * (.95 + .08 * np.random.default_rng(153).random(4)[pane][..., None])
    a = np.mod(u, 1.5); fr = (np.minimum(a, 1.5 - a) < .03) | (np.minimum(v, 3 - v) < .04) | (np.abs(v - 1.5) < .02)
    col = np.where(fr[..., None], np.array((.66, .66, .64)), col)
    h = np.where(fr, .01, 0.0)
    return col, h, (TW, TH)


def soukstone():
    """Souk walls: honey sandstone ashlar, courses 0.30, blocks 0.6/0.8 in running bond, worn soft joints. 2.4 m."""
    T, H = 2.4, .30
    u, v = uv_m(T, T); cv = np.floor(v / H).astype(int) % 8
    wid = np.where(cv % 2 == 0, .8, .6); uu = np.mod(u + np.array([0, .25, .37, .1, .5, .4, .2, .55])[cv], T)
    cu = np.floor(uu / wid).astype(int); a = uu - cu * wid; b = v - np.floor(v / H) * H
    d = np.minimum(np.minimum(a, wid - a), np.minimum(b, H - b)); solid = smooth(.003, .013, d)
    tone = np.random.default_rng(161).random((8, 4))[cv, np.minimum(cu, 3)][..., None]
    fine = pnoise(162, 40, 200)[..., None]; cloud = pnoise(163, 2, 10)[..., None]
    col = np.array((.95, .64, .33)) * (.86 + .20 * tone) * (.94 + .12 * fine) * (.93 + .14 * cloud)
    col = col + np.array((.03, .0, -.03)) * (tone - .5)
    joint = np.array((.62, .37, .17)); col = joint + (col - joint) * (.15 + .85 * solid)[..., None]
    return col, solid * .006 + (fine[..., 0] - .5) * .0012, (T, T)


def lattice():
    """Mashrabiya: carved walnut eight-point star lattice with warm light behind. 1.0 m, 4 stars."""
    T, P = 1.0, .25
    u, v = uv_m(T, T); x = np.mod(u, P) - P / 2; y = np.mod(v, P) - P / 2
    r1 = np.maximum(np.abs(x), np.abs(y)); r2 = (np.abs(x) + np.abs(y)) / math.sqrt(2); star = np.minimum(r1, r2)   # 8-point star = union of two squares
    line = np.abs(star - .078) < .0105
    ax, ay = P / 2 - np.abs(x), P / 2 - np.abs(y)
    line |= ((ax < .0095) & (np.abs(y) > .085)) | ((ay < .0095) & (np.abs(x) > .085)) | (np.abs(np.abs(x) - np.abs(y)) < .012) & (r2 > .105)
    line |= (np.minimum(ax, 9) < .0095) | (np.minimum(ay, 9) < .0095)
    g = pnoise(171, 3, 60)[..., None]; wood = np.array((.40, .22, .10)) * (.8 + .4 * g)
    glow = np.array((.99, .74, .36)) * (.80 + .25 * pnoise(172, 2, 5)[..., None])
    return np.where(line[..., None], wood, glow), np.where(line, .012, 0.0), (T, T)


def soukshop():
    """Four warm souk shops, 2.0 x 2.12 m each: rugs, brass lamps, spice jars, folded textiles. No lettering."""
    TW, TH = 8.0, 2.12
    u, v = uv_m(TW, TH); sh = np.floor(u / 2).astype(int) % 4; x = np.mod(u, 2) - 1
    glow = np.exp(-((x / 1.1) ** 2 + ((v - 1.7) / 1.3) ** 2))[..., None]
    col = np.array((.34, .15, .06)) + np.array((.60, .42, .20)) * glow
    pal = np.array([(.72, .07, .05), (.02, .38, .42), (.95, .60, .10), (.12, .16, .42), (.93, .84, .66), (.60, .20, .42), (.20, .45, .20), (.90, .34, .08)])
    def put(m, c):
        nonlocal col
        col = np.where(m[..., None], c, col)
    rng = np.random.default_rng(181)
    for k in range(3):                                                # shop 0: hanging rugs with borders and diamonds
        cx = -.62 + .62 * k; a, b = np.abs(x - cx), np.abs(v - 1.12); base = pal[(0, 3, 1)[k]]; R_ = sh == 0
        put(R_ & (a < .27) & (b < .86), base); put(R_ & (a < .235) & (b < .825) & ~((a < .205) & (b < .795)), pal[4])
        for q in range(4): d = a / .16 + np.abs(v - .50 - .41 * q) / .18; put(R_ & (d < 1), pal[2]); put(R_ & (d < .62), pal[(7, 0, 7)[k]]); put(R_ & (d < .28), pal[4])
        put(R_ & (a < .27) & (b > .86) & (b < .91) & (np.mod(x * 40, 1) < .6), pal[4])
    for cx, cy, r in ((-.65, 1.45, .17), (-.18, 1.15, .22), (.30, 1.55, .15), (.68, 1.2, .19), (-.62, .62, .17), (.28, .55, .2), (.72, .6, .14)):     # shop 1: lamps
        R_ = sh == 1; d = np.hypot(x - cx, (v - cy) * .85); put(R_ & (np.abs(x - cx) < .012) & (v > cy), np.array((.35, .2, .08))); put(R_ & (d < r), pal[int(rng.integers(0, 4))])
        put(R_ & (d < r) & (np.mod((x - cx) * 14 + (v - cy) * 14, 1) < .22), pal[2]); put(R_ & (d < r * .5), np.array((1.0, .88, .55))); put(R_ & (np.abs(v - cy - r * 1.1) < .035) & (np.abs(x - cx) < r * .45), np.array((.80, .50, .14)))
    for row in range(4):                                              # shops 2, 3: shelves
        y0 = .06 + .50 * row; put((sh >= 2) & (v > y0 - .05) & (v < y0), np.array((.28, .13, .05)))
        for q in range(7):
            cx = -.84 + .28 * q; h = rng.uniform(.22, .36); R_ = sh == 2; w = .095 * (1 - .5 * np.clip((v - y0) / h - .55, 0, 1) ** 1.2); c_ = pal[int(rng.integers(0, 8))]
            put(R_ & (np.abs(x - cx) < w) & (v > y0) & (v < y0 + h), c_); put(R_ & (np.abs(x - cx) < .06) & (v > y0 + h) & (v < y0 + h + .05), pal[2])
        for q in range(4):
            for s_ in range(4):
                R_ = sh == 3; put(R_ & (np.abs(x + .72 - .48 * q) < .20) & (v > y0 + .085 * s_) & (v < y0 + .085 * s_ + .075), pal[int(rng.integers(0, 8))])
    col = np.clip(col * (.88 + .24 * glow), 0, 1) * (.95 + .08 * pnoise(182, 3, 60)[..., None])
    return col, np.zeros(u.shape), (TW, TH)


def burjglass():
    """Burj curtain wall: 4 panes of 1.55 m with bright steel fins, 2 floors of 4.3 m with a silver spandrel. 6.2 x 8.6 m."""
    TW, TH = 6.2, 8.6
    u, v = uv_m(TW, TH); pu = np.floor(u / 1.55).astype(int) % 4; fl = np.floor(v / 4.3).astype(int) % 2
    a = np.mod(u, 1.55); y = np.mod(v, 4.3)
    rn = np.random.default_rng(191); tone = rn.random((2, 4))[fl, pu][..., None]; tilt = rn.uniform(-.3, .3, (2, 4))[fl, pu]
    g = np.clip((y - .9) / 3.4 + tilt * (a / 1.55 - .5), 0, 1)[..., None]
    col = (np.array((.05, .20, .42)) * (1 - g) + np.array((.24, .52, .80)) * g) * (.90 + .16 * tone)
    sp = y < .55; col = np.where(sp[..., None], np.array((.52, .62, .73)) * (.96 + .06 * tone), col)
    col = np.where((np.abs(y - .55) < .05)[..., None], np.array((.40, .48, .56)), col)
    d = np.minimum(a, 1.55 - a); fin = d < .085; col = np.where(fin[..., None], np.array((.90, .93, .96)), col)
    col = np.where(((d >= .085) & (d < .14))[..., None], col * .72, col)                 # the fin's own shade line
    return col, np.where(fin, .03, np.where(sp, .01, 0.0)), (TW, TH)


def _cells(W, H, TW, TH, seed):
    u, v = uv_m(TW, TH); nu, nv = int(round(TW / W)), int(round(TH / H)); cu = np.floor(u / W).astype(int) % nu; cv = np.floor(v / H).astype(int) % nv
    return u - np.floor(u / W) * W, v - np.floor(v / H) * H, cu, cv, np.random.default_rng(seed).random((6, nv, nu))


def _glass(a, y, W, y0, y1, r1, r2, lo=(.015, .12, .20), hi=(.15, .44, .58)):
    """Painted sky reflection in one pane: dark low, light high, a tilt and tone of its own."""
    g = np.clip((y - y0) / (y1 - y0) + (r1 - .5) * .7 * (a / W - .5), 0, 1)[..., None]
    c = (np.array(lo) * (1 - g) + np.array(hi) * g) * (.86 + .26 * r2)[..., None]
    st = np.exp(-(((a / W - .5) * .9 + (y - y0) / (y1 - y0) - .9 - .3 * r1) / .07) ** 2)[..., None] * .30
    return c + (np.array((.86, .95, 1.0)) - c) * st


def towerglass():
    """Glass tower: 1.5 m panes, 3.6 m storeys with white slab bands. 12 x 14.4 m."""
    a, y, cu, cv, rn = _cells(1.5, 3.6, 12.0, 14.4, 201); col = _glass(a, y, 1.5, .5, 3.6, rn[0][cv, cu], rn[1][cv, cu])
    blind = (rn[2][cv, cu] < .22) & (y > 3.6 - 1.6 * rn[3][cv, cu]); col = np.where(blind[..., None], col * .45 + np.array((.80, .78, .70)) * .5, col)
    d = np.minimum(a, 1.5 - a); fr = d < .045; col = np.where(fr[..., None], np.array((.62, .68, .72)), col)
    sl = y < .48; col = np.where(sl[..., None], np.array((.91, .90, .86)), col); col = np.where(((y >= .48) & (y < .56))[..., None], np.array((.42, .47, .50)), col)
    return col, np.where(sl, .05, np.where(fr, .02, 0.0)), (12.0, 14.4)


def towerstone():
    """Cream stone tower: piers every 3 m, two panes between, stone spandrels, a small balcony line. 12 x 14.4 m."""
    a, y, cu, cv, rn = _cells(3.0, 3.6, 12.0, 14.4, 211); x = np.abs(a - 1.5); n = pnoise(212, 6, 60)[..., None]
    stone = np.array((.84, .53, .27)) * (.94 + .10 * n); col = _glass(a, y, 3.0, .95, 3.3, rn[0][cv, cu], rn[1][cv, cu])
    cur = (rn[2][cv, cu] < .35)[..., None] * ((x > .78) & (y > .95))[..., None]; col = np.where(cur, col * .35 + np.array((.92, .84, .70)) * .6, col)
    fr = (x < .035) | (np.abs(y - 2.75) < .03) | (np.abs(x - 1.10) < .04); col = np.where(fr[..., None], np.array((.36, .28, .20)), col)
    wall = (x > 1.12) | (y < .90) | (y > 3.36); col = np.where(wall[..., None], stone, col)
    pier = x > 1.25; col = np.where(pier[..., None], stone * 1.06, col); col = np.where(((x > 1.20) & (x <= 1.25))[..., None], stone * .74, col)
    sill = (y > .82) & (y < .92) & (x < 1.25); col = np.where(sill[..., None], np.array((.95, .89, .76)), col); col = np.where(((y > .74) & (y <= .82) & (x < 1.2))[..., None], stone * .70, col)
    return np.clip(col, 0, 1), np.where(pier, .10, np.where(sill, .07, np.where(wall, .05, 0.0))), (12.0, 14.4)


def midwall():
    """Mid-rise: warm white render, framed windows 1.7 x 2.1 every 3 m with sills, every fourth one a balcony door. 12 x 14.4 m."""
    a, y, cu, cv, rn = _cells(3.0, 3.6, 12.0, 14.4, 221); x = np.abs(a - 1.5); n = pnoise(222, 4, 60)[..., None]
    wall = np.array((.90, .66, .40)) * (.94 + .09 * n); wall = np.where((y < .10)[..., None], wall * .84, wall); col = wall
    door = (cu + cv) % 4 == 0; y0 = np.where(door, .30, .95); hw = np.where(door, 1.0, .86); fr = (x < hw + .13) & (y > y0 - .13) & (y < 3.13)
    col = np.where(fr[..., None], np.array((.97, .94, .87)), col); g = (x < hw) & (y > y0) & (y < 3.0)
    gl = _glass(a, y, 3.0, .5, 3.1, rn[0][cv, cu], rn[1][cv, cu]); cur = (x > hw - .28) & (rn[2][cv, cu] < .6); gl = np.where(cur[..., None], gl * .3 + np.array((.93, .86, .72)) * .65, gl)
    col = np.where(g[..., None], gl, col); mu = g & ((x < .035) | (np.abs(y - 2.45) < .03)); col = np.where(mu[..., None], np.array((.33, .25, .18)), col)
    sh = (x < hw + .13) & (y > y0 - .30) & (y <= y0 - .13); col = np.where(sh[..., None], wall * .72, col)
    rail = door & (x < 1.12) & (y > .30) & (y < 1.30) & ((np.mod(a, .16) < .05) | (y > 1.22)); col = np.where(rail[..., None], np.array((.16, .20, .26)), col)
    return np.clip(col, 0, 1), np.where(g, 0.0, np.where(fr, .07, .04)), (12.0, 14.4)


def oldtown():
    """Old Town facade, full height 15 m, 12 m wide: arched doors and windows below, lattice oriel and arch pairs above, small arches on top."""
    TW, TH = 12.0, 15.0; u, v = uv_m(TW, TH); n = pnoise(232, 4, 70)[..., None]; n2 = pnoise(233, 2, 12)[..., None]
    wall = np.array((.86, .56, .29)) * (.92 + .08 * n) * (.94 + .12 * n2); col = wall.copy(); h = np.zeros(u.shape) + .06
    trim, wood, dark = np.array((.93, .80, .56)), np.array((.15, .065, .025)), np.array((.10, .07, .06))
    lu, lv = np.mod(u, .25) - .125, np.mod(v, .25) - .125; lat = np.abs(np.minimum(np.maximum(np.abs(lu), np.abs(lv)), (np.abs(lu) + np.abs(lv)) / 1.414) - .075) < .02
    latc = np.where(lat[..., None], wood, np.array((.96, .74, .40)))
    def arch(cx, w, y0, ys, ya, fill, t=.14):
        nonlocal col, h
        x = np.abs(u - cx); q = np.clip((v - ys) / (ya - ys), 0, 1); hw = np.where(v < ys, w, w * np.sqrt(np.clip(1 - q ** 1.7, 0, 1))); ins = (v > y0) & (v < ya) & (x < hw)
        q2 = np.clip((v - ys) / (ya + t - ys), 0, 1); hw2 = np.where(v < ys, w + t, (w + t) * np.sqrt(np.clip(1 - q2 ** 1.7, 0, 1))); out = (v > y0 - t * (y0 > .1)) & (v < ya + t) & (x < hw2)
        col = np.where((out & ~ins)[..., None], trim, col); col = np.where(ins[..., None], fill, col); sh = ins & ((v > ya - .25 - (x / w) ** 2 * (ya - ys)) | (x > hw - .07)); col = np.where(sh[..., None], col * .6, col); h = np.where(ins, 0.0, np.where(out, .09, h))
    doorc = np.where((np.mod(np.abs(u - 2.0), .42) < .05)[..., None] | (np.mod(v, .9) < .07)[..., None], wood * .6, wood)
    arch(2.0, .95, 0, 2.5, 3.6, np.where((v > 2.5)[..., None], latc, doorc)); arch(6.0, 1.15, .7, 2.6, 3.8, np.where((np.mod(u - 6.0 + .4, .77) < .06)[..., None] | (np.abs(v - 2.6) < .05)[..., None], wood, np.array((.98, .72, .36)) * (.75 + .3 * n))); arch(10.0, .95, .9, 2.5, 3.6, latc)
    band = (v > 4.7) & (v < 5.0); col = np.where(band[..., None], trim, col); col = np.where(((v > 4.58) & (v <= 4.7))[..., None], wall * .72, col); h = np.where(band, .12, h)
    for c_ in (1.35, 2.65, 9.35, 10.65): arch(c_, .42, 6.2, 8.0, 8.9, latc, .11)
    ox = np.abs(u - 6.0); ori = (ox < 1.35) & (v > 5.9) & (v < 9.4); oc = np.where(((ox > 1.22) | (np.abs(ox - .42) < .06) | (v < 6.2) | (v > 9.1) | (np.abs(v - 7.6) < .07))[..., None], wood * .85, latc); col = np.where(ori[..., None], oc, col); h = np.where(ori, .2, h)
    col = np.where(((ox < 1.4) & (v > 5.55) & (v <= 5.9))[..., None], wall * .62, col)
    for k in range(6): arch(1.0 + 2 * k, .30, 10.7, 11.7, 12.3, latc, .08)
    b2 = (v > 13.2) & (v < 13.55); col = np.where(b2[..., None], trim, col); col = np.where(((v > 13.05) & (v <= 13.2))[..., None], wall * .72, col); h = np.where(b2, .12, h)
    return np.clip(col, 0, 1), h * .6, (TW, TH)


done = {}
for name, fn in (('promenade', promenade), ('marble', marble), ('lawn', lawn), ('mallstone', mallstone), ('shopfront', shopfront), ('mallglass', mallglass), ('soukstone', soukstone), ('lattice', lattice), ('soukshop', soukshop), ('burjglass', burjglass), ('towerglass', towerglass), ('towerstone', towerstone), ('midwall', midwall), ('oldtown', oldtown)):
    if ONLY and name not in ONLY: continue
    col, h, tile = fn()
    done[name] = save('sB_' + name, col)
    done[name + '_n'] = save('sB_' + name + '_n', normal_from(h, tile, 1.0), srgb=False)
result = {'files': done}
