# Damac B, part 0: new tiles. rooftile 2.4 m (barrel tiles .30 x .40), sand 4 m, stucco 3 m, and the pane atlas (4x2 panes,
# day + night). Saved to kit/damac_B/tex/ (the shared kit/style_B_tex is read only for us). Run: bl.sh - tiles.py
import numpy as np, math, os, bpy
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
OUT = KIT + 'damac_B/tex/'; os.makedirs(OUT, exist_ok=True)
g = {'OUTDIR': OUT, 'ONLY': ['__none__']}; exec(open(KIT + 'style_B_tex.py').read(), g)
h_ = {'KIT': KIT, 'ONLY': ['__none__']}; src = open(KIT + 'mamahouse_B/tiles.py').read()
pnoise, smooth, R = g['pnoise'], g['smooth'], g['R']
exec(src, h_); aniso, uv_m = h_['aniso_noise'], h_['uv_m']
z = lambda n: (n - .5) / .1


def rooftile():
    """Barrel tiles: 8 columns x 6 courses. u along the eave, v up the slope. Shading is painted in (no normal maps on phones)."""
    T, W, C = 2.4, .30, .40
    u, v = uv_m(T, T); cu = np.floor(u / W).astype(int) % 8
    cov = (np.mod(np.floor(u / (W / 2)), 2) == 0)                                   # crest (cover) and valley (pan) halves
    fu = (u / W) % 1; fv = (v / C) % 1; cv = np.floor(v / C).astype(int) % 6
    rg = np.random.default_rng(501); tone = rg.random((6, 8))[cv, cu]; hue = rg.random((6, 8))[cv, cu]
    base = np.array((.60, .14, .045)); hot = np.array((.78, .25, .08)); dark = np.array((.40, .085, .035))
    col = base + (hot - base) * np.clip((tone - .45) * 1.7, 0, 1)[..., None] + (dark - base) * np.clip((.35 - tone) * 1.8, 0, 1)[..., None]
    col = col * (1 + .22 * (hue[..., None] - .5) * np.array((0, 1, .8)))
    crest = np.cos((fu - .5) * 2 * math.pi) * .5 + .5                                # 1 on the crest (u=.5), 0 in the valley
    col = col * (.48 + .66 * smooth(0, .9, crest))[..., None]
    lip = smooth(0, .10, fv); col = col * (.45 + .55 * lip)[..., None]                # shadow under the course above
    col = col * (1 + .28 * smooth(.80, .97, fv) * crest)[..., None] * (1 + .07 * z(pnoise(502, 10, 60)))[..., None]
    return np.clip(col, 0, 1), (T, T)


def sand():
    T = 4.0; u, v = uv_m(T, T)
    warp = z(pnoise(511, 1, 5)) * .10
    rip = np.sin((v + warp + .25 * np.sin(u / T * 2 * math.pi) * .3) / T * 2 * math.pi * 13)
    patch = z(pnoise(512, 1, 4)); fine = z(pnoise(513, 60, 300)); mid = z(pnoise(514, 6, 24))
    fade = np.clip(.5 + .45 * z(pnoise(515, 1, 4)), .1, 1)                            # ripples come and go
    t = .5 + .16 * rip * fade + .06 * fine + .07 * mid + .07 * patch
    a, b = np.array((.60, .40, .21)), np.array((.86, .66, .40))
    col = a + (b - a) * np.clip(t, 0, 1)[..., None]
    peb = (z(pnoise(516, 90, 200)) > 2.9)[..., None]; col = np.where(peb, col * .72, col)
    return np.clip(col, 0, 1), (T, T)


def stucco():
    """Hand-trowelled render: overlapping soft strokes, lighter worn patches, a few hairline marks. Near white: tinted per house."""
    T = 3.0; st = z(aniso(521, 3, 30, 1, 3)); st2 = z(aniso(522, 3, 26, 3, 1)); m = np.clip(.5 + .5 * z(pnoise(523, 1, 4)), 0, 1)
    s = st * m + st2 * (1 - m); patch = smooth(-.6, 2.2, z(pnoise(524, 2, 14))); fine = z(pnoise(525, 60, 260))
    base = np.array((.86, .79, .67)); pale = np.array((.97, .93, .85))
    col = base * (1 + .032 * s + .02 * fine)[..., None]; col = col + (pale - col) * (.55 * patch)[..., None]
    warm = smooth(.5, 2, z(pnoise(526, 2, 8)))[..., None]; col = col * (1 - .09 * warm * np.array((.4, .8, 1.3)))
    return np.clip(col, 0, 1), (T, T)


def panes():
    """8 window panes (4 x 2 cells) seen as glass with a room behind: curtains, blinds, a plant, a lamp. Cream frame, one mullion and a
    transom painted in, so far houses read without modelled frames. Returns day, night."""
    y, x = np.mgrid[0:R, 0:R]; u = (x + .5) / R * 4; v = (1 - (y + .5) / R) * 2
    c = np.floor(u).astype(int) + 4 * np.floor(v).astype(int); a = u % 1; b = v % 1
    n = pnoise(531, 2, 9)
    top, bot = np.array((.16, .42, .62)), np.array((.035, .11, .20))
    day = bot + (top - bot) * smooth(.0, 1, b + .25 * (a - .5))[..., None]
    for k, (o, w) in enumerate(((.15, .10), (.42, .045))):                             # painted sky reflections, diagonal
        day = day + (np.array((.62, .80, .92)) - day) * (np.exp(-((a - b * .55 - o) / w) ** 2) * (.55 if k == 0 else .3))[..., None]
    room = np.array((1.0, .62, .26)); lit = {0: 1, 1: .9, 2: 0, 3: .75, 4: 1, 5: 0, 6: .55, 7: .95}
    amt = np.vectorize(lit.get, otypes=[float])(c)
    night = room * (amt * (.55 + .5 * smooth(0, 1, b)) * (.85 + .3 * n))[..., None]
    fold = .5 + .5 * np.sin(a * 2 * math.pi * 14)
    def put(m, col, k=1.0):
        nonlocal day, night
        m = m.astype(float)[..., None]; day = day + (col * np.ones_like(day) - day) * m; night = night * (1 - m * (1 - k))
    cur = np.array((.86, .78, .62)); gat = .16 + .16 * np.abs(b - .38) + .05 * (b > .38)          # tied-back curtains
    C_ = np.isin(c, (0, 3, 5, 7)); put(C_ & ((a < gat) | (a > 1 - gat)), cur * (.70 + .42 * fold)[..., None], .55)
    put(np.isin(c, (1,)) & (b > .55), np.array((.90, .84, .70)) * (.72 + .3 * (np.mod(b * 26, 1) > .25))[..., None], .5)          # roman blind
    put(np.isin(c, (6,)), np.array((.80, .74, .62)) * (.70 + .34 * (np.mod(b * 30, 1) > .3))[..., None], .5)                  # closed blind
    pot = np.isin(c, (2, 4)) & (np.abs(a - .32) < .09) & (b < .20); put(pot, np.array((.55, .20, .07)), .35)
    leaf = np.isin(c, (2, 4)) & (np.hypot((a - .32) / .17, (b - .33) / .16) < 1 + .35 * z(pnoise(532, 6, 30)) * .6) & (b > .18)
    put(leaf, np.array((.05, .26, .06)), .25)
    lamp = np.isin(c, (4, 7)) & (np.abs(a - .70) < .07 + .10 * (.52 - b)) & (b > .36) & (b < .52)
    day = np.where(lamp[..., None], np.array((.92, .80, .52)), day); night = np.where(lamp[..., None], np.array((1.0, .86, .55)) * 1.0, night)
    fr = (np.minimum(a, 1 - a) < .045) | (np.minimum(b, 1 - b) < .035) | (np.abs(a - .5) < .022) | (np.abs(b - .68) < .016)
    day = np.where(fr[..., None], np.array((.86, .82, .73)), day); night = np.where(fr[..., None], night * .0, night)
    return np.clip(day, 0, 1), np.clip(night, 0, 1)


for nm, fn in (('rooftile', rooftile), ('sand', sand), ('stucco', stucco)): g['save']('dm_' + nm, fn()[0])
d, n = panes(); g['save']('dm_pane', d); g['save']('dm_pane_night', n)
print('TILES', os.listdir(OUT))
