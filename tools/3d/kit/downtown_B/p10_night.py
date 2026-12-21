# Downtown B, part 10.1: night window maps that do not repeat every facade tile.
# p9_night.py drew one lit-window pattern per facade tile (12 m, Burj 6.2 m), so the same lit/dark layout came back
# every tile and read as a checkerboard from a distance. Here each night map covers K x K day tiles (the game sets the
# emissive texture's repeat to 1/K, see DTB_NIGHTK in dtb_v20.js), so the pattern repeats only every 48 m (Burj ~50 m).
# Lighting is also less uniform: each storey row has a mood (mostly dark / normal / a whole office floor lit in cool
# white), plus soft clusters across neighbouring windows. Window geometry per cell is unchanged, so every lit pane
# still sits exactly in a painted window. Output 512 px JPEG.
#   g={'KIT':KIT}; exec(open(KIT+'downtown_B/p10_night.py').read(), g)
import numpy as np, bpy, os
KIT = globals()['KIT']
T = {'KIT': KIT, 'ONLY': ['__none__']}
exec(open(KIT + 'downtown_B/tiles.py').read(), T)
OUT = KIT + 'downtown_B/export/tex/'; os.makedirs(OUT, exist_ok=True)
S = 512
K = {'towerglass': 4, 'towerstone': 4, 'midwall': 4, 'burjglass': 8}
ONLY = globals().get('ONLY')
WARM = np.array((1.0, .66, .32)); SOFT = np.array((1.0, .80, .52)); COOL = np.array((.82, .90, 1.0))


def tone(r):
    c = np.where((r < .55)[..., None], WARM, np.where((r < .85)[..., None], SOFT, COOL))
    return c * (.55 + .45 * np.mod(r * 7.3, 1))[..., None]


def lighting(nu, nv, seed, base=.40):
    """Per cell: lit (bool) and colour. Storey moods + soft clusters, all periodic over the big tile."""
    rg = np.random.default_rng(seed)
    mood = rg.random(nv)
    p_row = np.where(mood < .20, .07, np.where(mood < .33, .88, base))          # dark floor / office floor / normal
    office = (mood >= .20) & (mood < .33)
    bu, bv = max(nu // 4, 1), max(nv // 3, 1)                                     # cluster blocks (periodic)
    blk = rg.random((bv, bu))
    cv_, cu_ = np.mgrid[0:nv, 0:nu]
    fu = cu_ / nu * bu; fv = cv_ / nv * bv                                        # bilinear, wrapping
    u0 = np.floor(fu).astype(int); v0 = np.floor(fv).astype(int); tu = fu - u0; tv = fv - v0
    b = lambda v, u: blk[v % bv, u % bu]
    cl = (b(v0, u0) * (1 - tu) * (1 - tv) + b(v0, u0 + 1) * tu * (1 - tv) + b(v0 + 1, u0) * (1 - tu) * tv
          + b(v0 + 1, u0 + 1) * tu * tv)
    p = np.clip(p_row[cv_] + np.where(office[cv_], 0, .45 * (cl - .5)), 0, 1)
    r = rg.random((3, nv, nu))
    lit = r[0] < p
    col = np.where(office[cv_][..., None], COOL * (.75 + .25 * r[1])[..., None], tone(r[2]))
    return lit, col


def units(nu, nv, seed, base=.42):
    """Homes: each storey row is split into flats of 2-4 windows that are lit or dark together (no diagonal blobs)."""
    rg = np.random.default_rng(seed)
    mood = rg.random(nv); p_row = np.where(mood < .15, .12, np.where(mood > .9, .75, base))
    lit = np.zeros((nv, nu), bool); col = np.zeros((nv, nu, 3))
    for v in range(nv):
        u, w = 0, int(rg.integers(1, 5))                                          # first flat of random width: no seam
        while u < nu:
            on = rg.random() < p_row[v]; c = tone(np.array(rg.random()))
            for x in range(u, min(u + w, nu)):
                lit[v, x] = (rg.random() < .88) if on else (rg.random() < .05)
                col[v, x] = c * (.85 + .3 * rg.random())
            u += w; w = int(rg.integers(2, 5))
    return lit, col


def cells(W, H, TW, TH, seed, k, base=.40, fn=None):
    a, y, cu, cv, _ = T['_cells'](W, H, TW * k, TH * k, seed)
    nu, nv = int(round(TW * k / W)), int(round(TH * k / H))
    lit, col = (fn or lighting)(nu, nv, seed + 7, base)
    return a, y, lit[cv, cu], col[cv, cu]


def towerglass():
    a, y, lit, c = cells(1.5, 3.6, 12.0, 14.4, 301, K['towerglass'])
    d = np.minimum(a, 1.5 - a); g = (d >= .045) & (y >= .56)
    return np.where((g & lit)[..., None], c * (.7 + .3 * T['smooth'](.6, 3.4, y))[..., None], 0)


def towerstone():
    a, y, lit, c = cells(3.0, 3.6, 12.0, 14.4, 311, K['towerstone'], .45, units)
    x = np.abs(a - 1.5); g = (x <= 1.10) & (y >= .95) & (y <= 3.33) & (x >= .035) & (np.abs(y - 2.75) >= .03) & (np.abs(x - 1.10) >= .04)
    return np.where((g & lit)[..., None], c, 0)


def midwall():
    k = K['midwall']
    a, y, cu, cv, rn = T['_cells'](3.0, 3.6, 12.0 * k, 14.4 * k, 321)
    lit, c = units(4 * k, 4 * k, 328, .45); lit = lit[cv, cu]; c = c[cv, cu]
    x = np.abs(a - 1.5); door = (np.mod(cu, 4) + np.mod(cv, 4)) % 4 == 0           # same doors as the day tile
    y0 = np.where(door, .30, .95); hw = np.where(door, 1.0, .86)
    g = (x < hw) & (y > y0) & (y < 3.0) & ~((x < .035) | (np.abs(y - 2.45) < .03))
    cur = (x > hw - .28) & (rn[2][cv, cu] < .6)
    return np.where((g & lit)[..., None], c * np.where(cur, .6, 1.0)[..., None], 0)


def burjglass():
    k = K['burjglass']
    a, y, lit, c = cells(1.55, 4.3, 6.2, 8.6, 393, k, .30)
    d = np.minimum(a, 1.55 - a); g = (d >= .14) & (y >= .6)
    return np.where((g & lit)[..., None], c * .75, 0)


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
    return p, round(float((small.max(-1) > .05).mean()), 3), os.path.getsize(p)


done = {}
for nm, fn in (('towerglass', towerglass), ('towerstone', towerstone), ('midwall', midwall), ('burjglass', burjglass)):
    if ONLY and nm not in ONLY: continue
    done[nm] = save('sB_' + nm + '_night', fn())
result = {'night': done, 'K': K}
