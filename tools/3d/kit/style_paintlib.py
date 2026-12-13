"""Painted material library for the Cartoon look (v20 lookdev).

Bakes 16 hand-painted-style TILEABLE detail textures (512 px each) into one 4x4 atlas:
    public/3d/models/tex/paint_atlas.jpg   (2048 x 2048)
Layer order (row-major, the game's lookpro_v20.js uses the same indices):
    0 plaster  1 brick  2 stone  3 roof tiles  4 slate/shingles  5 wood planks  6 paving slabs  7 asphalt
    8 grass    9 sand   10 metal 11 fabric     12 foliage        13 ceramic tile 14 cobbles     15 bark
The textures are DETAIL maps: neutral-ish, mean ~0.5 (linear), multiplied x2 over each material's own colour in the
shader, so every place keeps its palette and only gains painted detail (courses, planks, grain, top-lit bevels,
edge highlights, chips, soft colour variation).

Everything is generated procedurally with periodic (FFT-filtered) noise and analytic patterns, so every tile wraps
exactly. Run inside Blender (uses Blender's numpy; saves through bpy.data.images) or with plain python3 + Pillow:
    Blender:  exec(compile(open(p).read(),p,'exec'),{'OUT':'/path/paint_atlas.jpg'})
    python3 style_paintlib.py /path/paint_atlas.jpg
"""
import numpy as np, os, sys

S = 512
TAU = 2 * np.pi
_rng = np.random.default_rng(20261213)
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S          # 0..1, y down


def pnoise(sigma_px, seed=None, aniso=(1.0, 1.0)):
    """periodic gaussian-filtered noise, zero mean, unit std. aniso stretches (x,y) feature size."""
    r = np.random.default_rng(seed) if seed is not None else _rng
    w = r.standard_normal((S, S))
    f = np.fft.fftfreq(S)
    fy, fx = np.meshgrid(f, f, indexing='ij')
    sx, sy = sigma_px * aniso[0], sigma_px * aniso[1]
    g = np.exp(-2 * (np.pi ** 2) * ((fx * sx) ** 2 + (fy * sy) ** 2))
    n = np.real(np.fft.ifft2(np.fft.fft2(w) * g))
    n = (n - n.mean()) / (n.std() + 1e-9)
    return n.astype(np.float32)


def fbm(base, octs=4, seed=0, aniso=(1, 1)):
    out = np.zeros((S, S), np.float32); a = 1.0; t = 0
    for i in range(octs):
        out += a * pnoise(base / (2 ** i), seed + i * 17, aniso); t += a; a *= .5
    return out / t


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(v, tint=(1, 1, 1)):
    return np.stack([v * tint[0], v * tint[1], v * tint[2]], -1)


def hue_var(img, amt, seed):
    """soft warm/cool colour variation (painted look)"""
    n = pnoise(40, seed)
    w = np.stack([1 + amt * n, 1 + amt * .2 * n, 1 - amt * n], -1)
    return img * w


def cells_rows(rows, per_row, offset=.5, jitter=0.0, seed=1):
    """running-bond cells. returns (u,v) local in-cell coords 0..1, cell id, and row index (all tile-periodic)"""
    r = np.random.default_rng(seed)
    row = np.floor(yy * rows).astype(int)
    v = yy * rows - row
    shift = (row % 2) * offset / per_row
    xs = (xx + shift) % 1.0
    col = np.floor(xs * per_row).astype(int)
    u = xs * per_row - col
    cid = (row * 97 + col) % 4096
    rnd = r.random(4096).astype(np.float32)
    return u, v, cid, row, rnd


def bevel_cell(u, v, gap, round_=.0, aspect=1.0):
    """inside mask (soft), and a top-lit bevel term: + on top/left edges, - on bottom/right"""
    du = np.minimum(u, 1 - u) * aspect; dv = np.minimum(v, 1 - v)
    d = np.minimum(du, dv)
    if round_ > 0:  # round corners
        cu = np.maximum(gap + round_ - du, 0); cv = np.maximum(gap + round_ - dv, 0)
        d = np.where((cu > 0) & (cv > 0), gap + round_ - np.sqrt(cu ** 2 + cv ** 2), d)
    inside = smooth(gap * .6, gap * 1.15, d)
    edge = smooth(gap * 1.0, gap * 2.8, d)          # 0 at the edge, 1 in the middle
    top = np.where(v < .5, 1.0, -1.0) * (dv <= du) + np.where(u < .5, .5, -.5) * (du < dv)
    return inside, (1 - edge) * top, edge


def norm(img, mean=.5):
    lum = img.mean()
    img = img * (mean / (lum + 1e-9))
    return np.clip(img, 0, 1)


# ---------------------------------------------------------------- the 16 painted tiles
def dabs(n, seed, L0, L1, amp, width=.35):
    """soft painted brush dabs: short elongated strokes at random angles (tile-wrapped)"""
    rr = np.random.default_rng(seed); out = np.zeros((S, S), np.float32)
    for k in range(n):
        cx, cy = rr.random(2); a = rr.random() * np.pi; L = L0 + (L1 - L0) * rr.random(); W = L * width
        r = int((L + 2 / S) * S) + 2; ix, iy = int(cx * S), int(cy * S)
        ys = (np.arange(iy - r, iy + r) % S); xs = (np.arange(ix - r, ix + r) % S)
        gy, gx = np.meshgrid((np.arange(iy - r, iy + r) / S - cy), (np.arange(ix - r, ix + r) / S - cx), indexing='ij')
        ca, sa = np.cos(a), np.sin(a); p_ = gx * ca + gy * sa; q_ = -gx * sa + gy * ca
        d = (p_ / L) ** 2 + (q_ / W) ** 2
        w = np.clip(1 - d, 0, 1) ** 1.5 * amp * (rr.random() * 2 - 1)
        out[np.ix_(ys, xs)] += w
    return out


def t_plaster():
    # painted render: soft blotchy repaint patches + short soft brush dabs + fine speckle
    v = .5 + .08 * fbm(40, 4, 1)
    v += .05 * (smooth(.3, 1.2, pnoise(16, 4)) - .5)
    v += dabs(700, 8, .03, .08, .07)
    v += .015 * pnoise(1, 3)
    v -= .05 * smooth(1.9, 2.6, pnoise(5, 5))
    return hue_var(rgb(v), .02, 6)


def t_brick():
    u, v, cid, row, rnd = cells_rows(8, 4, .5, seed=11)
    inside, bev, mid = bevel_cell(u, v, .045, .05, aspect=.5)
    tone = .48 + .14 * (rnd[cid] - .5)
    face = tone + .035 * fbm(10, 3, 12) + .02 * pnoise(1.5, 13)
    face += .06 * bev                                   # top-lit bevel
    face += .03 * (.5 - v)                               # each brick lighter on top
    chip = smooth(2.2, 2.8, pnoise(4, 14)) * (1 - mid)  # chipped corners
    face -= .08 * chip
    mortar = .66 + .03 * pnoise(2, 15)
    out = face * inside + mortar * (1 - inside)
    img = rgb(out)
    img = img * np.stack([1 + .06 * (rnd[(cid + 7) % 4096] - .5), np.ones_like(out), 1 - .06 * (rnd[(cid + 7) % 4096] - .5)], -1)
    return img


def t_stone():
    # ashlar: 4 courses of mixed heights, random block lengths per course
    rr = np.random.default_rng(21)
    hs = np.array([.3, .2, .28, .22]); edges = np.concatenate([[0], np.cumsum(hs)])
    out = np.zeros((S, S), np.float32); bevs = np.zeros_like(out); ins = np.zeros_like(out); mids = np.zeros_like(out)
    for k in range(4):
        m = (yy >= edges[k]) & (yy < edges[k + 1])
        v = (yy - edges[k]) / hs[k]
        n = rr.integers(2, 4); cuts = np.sort(rr.random(n)); cuts = np.concatenate([cuts, [cuts[0] + 1]])
        for j in range(n):
            a, b = cuts[j], cuts[j + 1]
            xs = (xx - a) % 1.0
            mm = m & (xs < (b - a))
            u = xs / (b - a)
            inside, bev, mid = bevel_cell(u, v, .035 / max(hs[k], .1) * .25 + .02, .06, aspect=(b - a) / hs[k])
            tone = .5 + .12 * (rr.random() - .5)
            out[mm] = tone; bevs[mm] = bev[mm]; ins[mm] = inside[mm]; mids[mm] = mid[mm]
    face = out + .05 * fbm(14, 4, 22) + .025 * pnoise(1.5, 23) + .07 * bevs
    face -= .09 * smooth(2.0, 2.7, pnoise(5, 24)) * (1 - mids)
    face -= .05 * smooth(2.4, 3.0, pnoise(2, 25, (4, 1)))     # hairline cracks
    mortar = .62 + .03 * pnoise(2, 26)
    return hue_var(rgb(face * ins + mortar * (1 - ins)), .03, 27)


def t_rooftile():
    rows, per = 6, 6
    row = np.floor(yy * rows).astype(int); v = yy * rows - row
    shift = (row % 2) * .5 / per
    xs = (xx + shift) % 1.0; col = np.floor(xs * per).astype(int); u = xs * per - col
    rnd = np.random.default_rng(31).random(4096).astype(np.float32); cid = (row * 97 + col) % 4096
    barrel = np.cos((u - .5) * np.pi) ** .7                  # rounded clay tile across
    lip = smooth(.78, .98, v)                                  # the lower lip (lighter, catches light)
    shadow = smooth(.0, .22, v)                                # shadow under the course above
    sep = smooth(.0, .07, np.minimum(u, 1 - u))
    val = .34 + .26 * barrel + .1 * lip
    val = val * (.55 + .45 * shadow) * (.55 + .45 * sep)
    val += .12 * (rnd[cid] - .5) + .03 * fbm(12, 3, 32) + .015 * pnoise(1.3, 33)
    img = rgb(val)
    w = rnd[(cid + 3) % 4096] - .5
    return img * np.stack([1 + .08 * w, 1 - .02 * w, 1 - .08 * w], -1)


def t_slate():
    u, v, cid, row, rnd = cells_rows(6, 4, .5, seed=41)
    inside, bev, mid = bevel_cell(u, v, .03, .04, aspect=.6)
    tone = .5 + .16 * (rnd[cid] - .5)
    face = tone + .04 * fbm(8, 3, 42, (2, 1)) + .02 * pnoise(1.2, 43)
    face += .1 * smooth(.7, .98, v)                    # lighter lower edge
    face -= .12 * smooth(.25, .0, v)                    # shadow under the row above
    face -= .06 * smooth(2.1, 2.7, pnoise(4, 44)) * (1 - mid)
    out = face * inside + .28 * (1 - inside)
    return hue_var(rgb(out), .04, 45)


def t_wood():
    planks = 6
    row = np.floor(yy * planks).astype(int); v = yy * planks - row
    rr = np.random.default_rng(51); offs = rr.random(planks)
    joint = (xx + offs[row]) % 1.0
    jd = np.minimum(joint, 1 - joint)
    rnd = rr.random(planks).astype(np.float32)
    grain = fbm(3, 3, 52, (14, 1)) * .7 + .3 * np.sin((yy * planks * 9 + fbm(20, 3, 53, (6, 1)) * 1.6) * TAU) * .5
    val = .48 + .12 * (rnd[row] - .5) + .07 * grain
    knots = smooth(2.6, 3.1, pnoise(5, 54, (1.6, 1)))
    val -= .14 * knots
    gap = smooth(.0, .06, np.minimum(v, 1 - v)) * smooth(.0, .012, jd)
    val += .05 * smooth(.25, .0, v) - .05 * smooth(.75, 1., v)     # top-lit bevel on each plank
    val = val * (.3 + .7 * gap)
    img = rgb(val)
    return img * np.stack([1 + .05 * (rnd[row] - .5), np.ones_like(val), 1 - .05 * (rnd[row] - .5)], -1)


def t_paving():
    n = 4
    col = np.floor(xx * n).astype(int); row = np.floor(yy * n).astype(int)
    u = xx * n - col; v = yy * n - row
    rnd = np.random.default_rng(61).random(64).astype(np.float32); cid = (row * 8 + col) % 64
    inside, bev, mid = bevel_cell(u, v, .025, .05)
    face = .5 + .09 * (rnd[cid] - .5) + .03 * fbm(18, 4, 62) + .02 * pnoise(1.2, 63) + .07 * bev
    face -= .06 * smooth(2.2, 2.8, pnoise(5, 64)) * (1 - mid)
    out = face * inside + .3 * (1 - inside)
    return hue_var(rgb(out), .03, 65)


def t_asphalt():
    v = .5 + .05 * fbm(50, 3, 71) + .06 * pnoise(.9, 72) + .05 * smooth(1.6, 2.6, pnoise(.8, 73))
    v -= .05 * smooth(1.8, 2.6, pnoise(30, 74))          # patches / repairs
    return rgb(v)


def t_grass():
    blades = fbm(1.6, 2, 81, (1, 5))                     # vertical-ish strokes
    clumps = fbm(26, 3, 82)
    v = .5 + .12 * clumps + .07 * blades + .03 * pnoise(1, 83)
    img = rgb(v)
    w = pnoise(34, 84)                                    # yellow-green vs blue-green patches
    return img * np.stack([1 + .05 * w, 1 + .015 * w, 1 - .06 * w], -1)


def t_sand():
    rip = np.sin((yy + .04 * fbm(40, 3, 91, (3, 1))) * TAU * 7) * .5 + .5
    v = .5 + .05 * fbm(40, 3, 92) + .03 * rip + .05 * pnoise(.8, 93)
    return hue_var(rgb(v), .03, 94)


def t_metal():
    v = .5 + .04 * fbm(30, 3, 101) + .03 * pnoise(1.2, 102, (40, 1))
    v -= .05 * smooth(2.4, 3.0, pnoise(1, 103, (30, 1)))     # scratches
    v -= .05 * smooth(1.6, 2.6, pnoise(14, 104))             # soft wear
    return rgb(v)


def t_fabric():
    weave = (np.sin(xx * TAU * 96) * np.sin(yy * TAU * 96)) * .5
    folds = fbm(50, 3, 111, (1, 4))
    v = .5 + .035 * weave + .06 * folds + .02 * pnoise(1, 112)
    return rgb(v)


def t_foliage():
    # clustered painted leaves: many small leaf ellipses, each lit from the top, darker gaps
    rr = np.random.default_rng(121)
    val = np.full((S, S), .3, np.float32) + .04 * fbm(30, 3, 122)
    for k in range(900):
        cx, cy = rr.random(2); a = rr.random() * np.pi; L = .035 + .03 * rr.random(); W = L * .45
        dx = (xx - cx + .5) % 1 - .5; dy = (yy - cy + .5) % 1 - .5
        ca, sa = np.cos(a), np.sin(a)
        p = dx * ca + dy * sa; q = -dx * sa + dy * ca
        d = (p / L) ** 2 + (q / W) ** 2
        m = d < 1
        if not m.any():
            continue
        shade = .5 + .25 * (-dy[m] / L) + .15 * rr.random() - .05 * d[m]     # lit from above
        shade += .06 * (np.abs(q[m]) < W * .12)                                # a midrib highlight
        val[m] = shade
    val += .02 * pnoise(1, 123)
    img = rgb(val)
    w = pnoise(24, 124)
    return img * np.stack([1 + .06 * w, 1 + .02 * w, 1 - .08 * w], -1)


def t_ceramic():
    n = 6
    col = np.floor(xx * n).astype(int); row = np.floor(yy * n).astype(int)
    u = xx * n - col; v = yy * n - row
    rnd = np.random.default_rng(131).random(64).astype(np.float32); cid = (row * 8 + col) % 64
    inside, bev, mid = bevel_cell(u, v, .04, .08)
    face = .52 + .05 * (rnd[cid] - .5) + .015 * fbm(10, 3, 132) + .06 * bev
    face += .05 * smooth(.35, .0, np.hypot(u - .3, v - .28))   # a soft glaze highlight
    return rgb(face * inside + .66 * (1 - inside))


def t_cobble():
    # rounded setts (Voronoi-ish via jittered grid)
    n = 7; rr = np.random.default_rng(141)
    jit = rr.random((n, n, 2)) * .5 + .25; tone = rr.random((n, n))
    best = np.full((S, S), 9.0, np.float32); second = np.full((S, S), 9.0, np.float32); t = np.zeros((S, S), np.float32)
    for i in range(n):
        for j in range(n):
            px = (i + jit[i, j, 0]) / n; py = (j + jit[i, j, 1]) / n
            dx = (xx - px + .5) % 1 - .5; dy = (yy - py + .5) % 1 - .5
            d = np.hypot(dx, dy * 1.15) * n
            upd = d < best
            second = np.where(upd, best, np.minimum(second, d)); t = np.where(upd, tone[i, j], t)
            best = np.minimum(best, d)
    edge = second - best
    inside = smooth(.06, .18, edge)
    dome = smooth(.7, .0, best)
    face = .42 + .12 * (t - .5) + .12 * dome + .03 * fbm(8, 3, 142)
    return hue_var(rgb(face * inside + .28 * (1 - inside)), .04, 143)


def t_bark():
    ridges = fbm(2.5, 3, 151, (1, 12))
    v = .5 + .12 * ridges + .04 * fbm(20, 3, 152) - .1 * smooth(1.2, 2.2, -ridges)
    return rgb(v)


TILES = [t_plaster, t_brick, t_stone, t_rooftile, t_slate, t_wood, t_paving, t_asphalt,
         t_grass, t_sand, t_metal, t_fabric, t_foliage, t_ceramic, t_cobble, t_bark]
NAMES = ['plaster', 'brick', 'stone', 'rooftile', 'slate', 'wood', 'paving', 'asphalt',
         'grass', 'sand', 'metal', 'fabric', 'foliage', 'ceramic', 'cobble', 'bark']


def build():
    atlas = np.zeros((S * 4, S * 4, 3), np.float32)
    for i, f in enumerate(TILES):
        img = norm(f().astype(np.float32), .5)
        r, c = divmod(i, 4)
        atlas[r * S:(r + 1) * S, c * S:(c + 1) * S] = img
    return atlas


def save(atlas, out):
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    try:
        import bpy
        H, W = atlas.shape[:2]
        im = bpy.data.images.get('lp_paint_atlas') or bpy.data.images.new('lp_paint_atlas', W, H, alpha=False)
        im.scale(W, H)
        im.colorspace_settings.name = 'Non-Color'
        px = np.concatenate([atlas[::-1], np.ones((H, W, 1), np.float32)], -1).ravel()
        im.pixels.foreach_set(px)
        im.filepath_raw = out; im.file_format = 'JPEG'
        sc = bpy.context.scene
        sc.render.image_settings.quality = 80
        im.save(filepath=out, quality=80) if hasattr(im, 'save') else im.save()
        return 'bpy'
    except ImportError:
        from PIL import Image
        Image.fromarray((atlas * 255 + .5).astype(np.uint8)).save(out, quality=80, optimize=True, progressive=True)
        return 'pil'


if __name__ == '__main__' or 'OUT' in globals():
    out = globals().get('OUT') or (sys.argv[1] if len(sys.argv) > 1 else 'paint_atlas.jpg')
    how = save(build(), out)
    result = {'out': out, 'via': how, 'bytes': os.path.getsize(out)}
    print(result)
