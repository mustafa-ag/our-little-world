# Downtown B, part 9.1: night window maps.
# One emissive map per facade tile, on the same cell grid as the day tile (tiles.py), so every lit pane sits exactly in
# a painted window. About 40 % of windows lit, warm tones with a few cool office whites; shops and the souk fully lit.
# Saved as 256 px JPEG (the game multiplies them by an emissive strength that is 0 by day).
#   g={'KIT':KIT}; exec(open(KIT+'downtown_B/p9_night.py').read(), g)
import numpy as np, bpy, os
KIT = globals()['KIT']
T = {'KIT': KIT, 'ONLY': ['__none__']}
exec(open(KIT + 'downtown_B/tiles.py').read(), T)
OUT = KIT + 'downtown_B/export/tex/'; os.makedirs(OUT, exist_ok=True)
S = 256
ONLY = globals().get('ONLY')
WARM = np.array((1.0, .66, .32)); SOFT = np.array((1.0, .80, .52)); COOL = np.array((.82, .90, 1.0))


def tone(r):
    """Per-window colour from a random number: mostly warm, some soft, a few cool."""
    c = np.where((r < .55)[..., None], WARM, np.where((r < .85)[..., None], SOFT, COOL))
    return c * (.55 + .45 * np.mod(r * 7.3, 1))[..., None]


def cells(W, H, TW, TH, seed, frac=.42):
    a, y, cu, cv, rn = T['_cells'](W, H, TW, TH, seed)
    lit = rn[4][cv, cu] < frac
    return a, y, lit, tone(rn[5][cv, cu])


def towerglass():
    a, y, lit, c = cells(1.5, 3.6, 12.0, 14.4, 201)
    d = np.minimum(a, 1.5 - a); g = (d >= .045) & (y >= .56)
    m = g & lit; return np.where(m[..., None], c * (.7 + .3 * T['smooth'](.6, 3.4, y))[..., None], 0)


def towerstone():
    a, y, lit, c = cells(3.0, 3.6, 12.0, 14.4, 211, .45)
    x = np.abs(a - 1.5); g = (x <= 1.10) & (y >= .95) & (y <= 3.33) & (x >= .035) & (np.abs(y - 2.75) >= .03) & (np.abs(x - 1.10) >= .04)
    return np.where((g & lit)[..., None], c, 0)


def midwall():
    a, y, cu, cv, rn = T['_cells'](3.0, 3.6, 12.0, 14.4, 221)
    x = np.abs(a - 1.5); door = (cu + cv) % 4 == 0; y0 = np.where(door, .30, .95); hw = np.where(door, 1.0, .86)
    g = (x < hw) & (y > y0) & (y < 3.0) & ~((x < .035) | (np.abs(y - 2.45) < .03))
    lit = rn[4][cv, cu] < .45; c = tone(rn[5][cv, cu])
    cur = (x > hw - .28) & (rn[2][cv, cu] < .6)                                  # curtains glow softer
    return np.where((g & lit)[..., None], c * np.where(cur, .6, 1.0)[..., None], 0)


def oldtown():
    col, h, _ = T['oldtown']()
    lum = col.mean(-1); m = (h < 1e-6) & (lum > .25)                               # inside the arches, not the lattice bars
    return np.where(m[..., None], WARM * (.75 + .25 * lum)[..., None], 0)


def shopfront():
    col, h, _ = T['shopfront']()
    u, v = T['uv_m'](18.0, 6.0)
    win = (v > .3) & (v < 3.6) & (h < 0)                                           # window interior (frames are raised)
    sign = (v > 3.6) & (v < 4.4) & (col.mean(-1) > .6)                             # the light bar and badge ring
    return np.where(win[..., None], col * 1.1, np.where(sign[..., None], np.array((1.0, .9, .7)), 0))


def soukshop():
    col, h, _ = T['soukshop']()
    return np.clip(col * 1.15, 0, 1)


def mallglass():
    u, v = T['uv_m'](6.0, 3.0)
    a = np.mod(u, 1.5); fr = (np.minimum(a, 1.5 - a) < .03) | (np.minimum(v, 3 - v) < .04) | (np.abs(v - 1.5) < .02)
    return np.where(fr[..., None], 0, SOFT * (.45 + .25 * T['smooth'](0, 3, v))[..., None])


def burjglass():
    u, v = T['uv_m'](6.2, 8.6); a = np.mod(u, 1.55); y = np.mod(v, 4.3)
    pu = np.floor(u / 1.55).astype(int) % 4; fl = np.floor(v / 4.3).astype(int) % 2
    lit = np.random.default_rng(193).random((2, 4))[fl, pu] < .35
    d = np.minimum(a, 1.55 - a); g = (d >= .14) & (y >= .6)
    return np.where((g & lit)[..., None], SOFT * .55, 0)


def save(name, rgb):
    k = rgb.shape[0] // S
    small = rgb.reshape(S, k, S, k, 3).mean((1, 3))
    srgb = np.where(small <= .0031308, small * 12.92, 1.055 * np.clip(small, 0, 1) ** (1 / 2.4) - .055)
    img = bpy.data.images.get(name) or bpy.data.images.new(name, S, S, alpha=False)
    if tuple(img.size) != (S, S): img.scale(S, S)
    px = np.ones((S, S, 4), np.float32); px[..., :3] = srgb
    img.pixels.foreach_set(px[::-1].ravel())
    p = OUT + name + '.jpg'; img.filepath_raw = p; img.file_format = 'JPEG'
    img.save(filepath=p, quality=88)
    img.source = 'FILE'; img.filepath = p; img.reload()
    return p, round(float((small.max(-1) > .05).mean()), 3)


done = {}
for nm, fn in (('towerglass', towerglass), ('towerstone', towerstone), ('midwall', midwall), ('oldtown', oldtown),
               ('shopfront', shopfront), ('soukshop', soukshop), ('mallglass', mallglass), ('burjglass', burjglass)):
    if ONLY and nm not in ONLY: continue
    done[nm] = save('sB_' + nm + '_night', fn())
result = {'night': done}
