# Oasis B, round 2 textures (plain python3 + PIL): sB_shops.png = 16 different shop fronts, 4 x 4 cells of 4.5 x 6 m
# (each drawn 4x and reduced), sB_shops_night.png = its lit windows and signs; sB_asphalt.png = neutral grey asphalt.
import os, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
K = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/'); O = K + 'oasis_B/tex/'
F = '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf'; N = 1024; PX, PY = N / 4.5, N / 6
CREAM, INK = (243, 228, 198), (44, 40, 44)
R, G_, Y, B, T, P, OR, W, BR = (206, 62, 52), (56, 132, 76), (238, 182, 62), (52, 104, 172), (24, 128, 132), (222, 126, 146), (226, 122, 48), (250, 240, 222), (126, 78, 44)
SH = [('BAKERY', (122, 62, 34), CREAM, 'loaf', 0), ('FLOWERS', (36, 104, 66), CREAM, 'bouquet', 1), ('BOOKS', (28, 66, 108), Y, 'book', 0), ('FRUIT', (222, 138, 40), W, 'crate', 2), ('TAILOR', (92, 36, 58), CREAM, 'dress', 1), ('PHARMACY', (238, 240, 232), G_, 'bottle', 0),
      ('KARAK', (196, 74, 38), W, 'cup', 2), ('LAMPS', (30, 34, 44), Y, 'lamp', 1), ('SWEETS', (226, 130, 152), W, 'jar', 0), ('BARBER', (22, 96, 116), W, 'chair', 2), ('TOYS', (240, 186, 50), R, 'ball', 1), ('CARPETS', (134, 38, 34), Y, 'rug', 0),
      ('SHOES', (236, 218, 184), BR, 'shoe', 2), ('GIFTS', (18, 118, 108), W, 'box', 0), ('PLANTS', (90, 124, 60), W, 'plant', 1), ('PIZZA', (178, 44, 36), W, 'cup', 2)]
rn = random.Random(5); jit = lambda c, k=22: tuple(max(0, min(255, v + rn.randint(-k, k))) for v in c)
def item(d, k, x, y, s, cols):
    """One product standing on y, about s px high, centred on x."""
    c = jit(rn.choice(cols)); e = lambda a, b_, p, q, f: d.ellipse((x + a * s, y - q * s, x + p * s, y - b_ * s), fill=f); r = lambda a, b_, p, q, f, rad=.06: d.rounded_rectangle((x + a * s, y - q * s, x + p * s, y - b_ * s), rad * s, fill=f); pg = lambda L, f: d.polygon([(x + a * s, y - b_ * s) for a, b_ in L], fill=f)
    if k == 'loaf': e(-.5, 0, .5, .55, c); [d.line([(x + q * s, y - .12 * s), (x + (q + .12) * s, y - .44 * s)], fill=(250, 214, 150), width=int(.05 * s)) for q in (-.25, -.05, .15)]
    elif k == 'bouquet': r(-.2, 0, .2, .45, jit((150, 160, 168))); [e(a - .16, b_, a + .16, b_ + .32, jit(rn.choice(cols))) for a, b_ in ((-.28, .5), (.26, .52), (0, .72), (-.12, .42), (.12, .44))]; pg([(-.35, .5), (0, .35), (.35, .5), (0, .45)], G_)
    elif k == 'book': x0 = -.5; [(r(x0 + i * .125, 0, x0 + i * .125 + .11, rn.uniform(.62, .95), jit(rn.choice(cols)), .02)) for i in range(8)]
    elif k == 'crate': r(-.5, 0, .5, .38, jit((170, 116, 66)), .02); [e(-.46 + i * .23, .28, -.46 + i * .23 + .26, .54, c) for i in range(4)]; d.line([(x - .5 * s, y - .2 * s), (x + .5 * s, y - .2 * s)], fill=BR, width=int(.04 * s))
    elif k == 'dress': pg([(-.12, .95), (.12, .95), (.2, .78), (.1, .58), (.32, .12), (-.32, .12), (-.1, .58), (-.2, .78)], c); e(-.07, .93, .07, 1.07, (226, 190, 150)); d.line([(x, y), (x, y - .12 * s)], fill=INK, width=int(.04 * s))
    elif k == 'bottle': [(r(a, 0, a + .2, .5, jit(rn.choice(cols)), .04), r(a + .06, .5, a + .14, .66, W, .02)) for a in (-.45, -.18, .09)]
    elif k == 'cup': pg([(-.22, .5), (.22, .5), (.15, 0), (-.15, 0)], c); r(-.26, .48, .26, .58, W, .02); e(.12, .14, .36, .4, c)
    elif k == 'lamp': pg([(-.32, .5), (.32, .5), (.18, .95), (-.18, .95)], (255, 222, 140)); r(-.04, .06, .04, .5, BR); e(-.2, 0, .2, .12, c)
    elif k == 'jar': r(-.24, 0, .24, .62, (236, 226, 214), .08); [e(a, b_, a + .16, b_ + .16, jit(rn.choice(cols))) for a in (-.22, -.07, .07) for b_ in (.04, .19, .34)]; r(-.2, .62, .2, .76, c, .04)
    elif k == 'chair': r(-.28, .3, .28, .44, c); r(-.26, .44, -.12, 1.0, c); r(-.05, 0, .05, .3, INK); e(-.25, -.03, .25, .08, (180, 184, 190))
    elif k == 'ball': e(-.33, 0, .33, .66, c); d.arc((x - .33 * s, y - .66 * s, x + .33 * s, y), 20, 160, fill=W, width=int(.07 * s))
    elif k == 'rug': r(-.42, 0, .42, 1.0, c, .02); r(-.33, .1, .33, .9, jit(rn.choice(cols)), .02); pg([(0, .78), (.2, .5), (0, .22), (-.2, .5)], W)
    elif k == 'shoe': pg([(-.4, 0), (.42, 0), (.42, .14), (.05, .3), (-.12, .5), (-.4, .46)], c)
    elif k == 'box': r(-.34, 0, .34, .56, c, .03); r(-.05, 0, .05, .56, W, .01); r(-.34, .24, .34, .33, W, .01); e(-.18, .54, 0, .7, W); e(0, .54, .18, .7, W)
    elif k == 'plant': pg([(-.2, .34), (.2, .34), (.14, 0), (-.14, 0)], (196, 104, 62)); [d.polygon([(x, y - .3 * s), (x + (a - .1) * s, y - .7 * s), (x + a * s * 1.25, y - .98 * s), (x + (a + .1) * s, y - .66 * s)], fill=jit(G_)) for a in (-.36, -.14, .1, .32)]
def cell(i):
    name, fc, tc, kind, lay = SH[i]; im = Image.new('RGB', (N, N), (226, 206, 170)); d = ImageDraw.Draw(im); lit = Image.new('L', (N, N), 0); l = ImageDraw.Draw(lit); X = lambda m: m * PX; Yy = lambda m: N - m * PY
    def rc(x0, y0, x1, y1, f, t=d, rad=0): t.rounded_rectangle((X(x0), Yy(y1), X(x1), Yy(y0)), rad, fill=f)
    dk = tuple(int(v * .62) for v in fc); hi = tuple(min(255, int(v * 1.12 + 12)) for v in fc); cols = [R, G_, Y, B, T, P, OR, W, BR]; cols = {'loaf': [(206, 138, 66), (180, 104, 44), (228, 172, 96)], 'crate': [R, OR, Y, G_, (190, 40, 70)], 'bouquet': [P, R, Y, W, (170, 96, 176), OR], 'bottle': [W, G_, B, T, (190, 220, 226)], 'cup': [CREAM, OR, T, W]}.get(kind, cols)
    for k in range(6): rc(0, k * 1.0, 4.5, k + 1.0 - .02, jit((224, 204, 168), 5))                                        # stone piers and wall above
    rc(.16, 0, 4.34, 4.95, dk); rc(.22, 0, 4.28, 4.90, fc)                                                             # joinery
    rc(.22, 3.80, 4.28, 4.78, dk); rc(.30, 3.86, 4.20, 4.72, fc); rc(.30, 4.66, 4.20, 4.72, hi)                          # fascia board
    f = ImageFont.truetype(F, 150); bx = d.textbbox((0, 0), name, font=f); wd = bx[2] - bx[0]; sc = min(1, X(3.3) / wd); f = ImageFont.truetype(F, int(150 * sc * 1.0)); 
    for t_, c_ in ((d, tc), (l, 255)): t_.text((X(2.25), Yy(4.29)), name, font=f, fill=c_, anchor='mm')
    door = {0: (1.72, 2.78), 1: (3.02, 4.08), 2: (.42, 1.48)}[lay]; wins = {0: [(.42, 1.60), (2.90, 4.08)], 1: [(.42, 2.88)], 2: [(1.62, 4.08)]}[lay]
    wallc = jit((240, 214, 168), 10); flr = (188, 150, 108)
    def glass(x0, y0, x1, y1):
        rc(x0 - .05, y0 - .05, x1 + .05, y1 + .05, dk); rc(x0, y0, x1, y1, wallc); rc(x0, y0, x1, y1, 235, l)
        for k in range(12): t = k / 12; rc(x0, y1 - (y1 - y0) * .035 * (k + 1), x1, y1 - (y1 - y0) * .035 * k, tuple(int(v * (.70 + .3 * t)) for v in wallc))
    def shine(x0, y0, x1, y1):
        s_ = Image.new('L', (N, N), 0); q = ImageDraw.Draw(s_); w = x1 - x0; q.polygon([(X(x0 + w * .55), Yy(y1)), (X(x0 + w * .85), Yy(y1)), (X(x0 + w * .30), Yy(y0)), (X(x0), Yy(y0)), (X(x0), Yy(y0 + .2))], fill=44); m_ = Image.new('L', (N, N), 0); ImageDraw.Draw(m_).rectangle((X(x0), Yy(y1), X(x1), Yy(y0)), fill=255); im.paste((206, 232, 236), (0, 0), Image.composite(s_, Image.new('L', (N, N), 0), m_))
    for x0, x1 in wins:
        glass(x0, .72, x1, 3.0); big = kind in ('dress', 'rug', 'chair', 'lamp', 'plant'); rows = [(.86, 1.35), (2.12, .7)] if big else [(.82, .62), (1.50, .5), (2.12, .5)]
        for q, (y, s) in enumerate(rows):
            rc(x0, y - .07, x1, y, BR); step = s * (.78 if big else .95) * (.62 if kind in ('dress',) else 1); n = max(1, int((x1 - x0 - .06) / step)); st = (x1 - x0) / n
            for j in range(n): item(d, 'jar' if big and q and kind != 'plant' else kind, X(x0 + (j + .5) * st), Yy(y), s * PX * rn.uniform(.86, 1.0), cols)
        for j in range(3): cx = x0 + (j + .5) * (x1 - x0) / 3; d.ellipse((X(cx) - 14, Yy(2.98), X(cx) + 14, Yy(2.98) + 22), fill=(255, 246, 214))
        shine(x0, .72, x1, 3.0); m = round((x1 - x0) / 1.25)
        for j in range(1, m): xx = x0 + (x1 - x0) * j / m; rc(xx - .03, .72, xx + .03, 3.0, fc)
        rc(x0 - .02, .16, x1 + .02, .60, hi); m = max(2, round((x1 - x0) / .62)); [(rc(x0 + (x1 - x0) * j / m + .05, .22, x0 + (x1 - x0) * (j + 1) / m - .05, .54, dk), rc(x0 + (x1 - x0) * j / m + .08, .25, x0 + (x1 - x0) * (j + 1) / m - .08, .51, fc)) for j in range(m)]
    x0, x1 = door; rc(x0 - .06, 0, x1 + .06, 3.05, dk); rc(x0, .04, x1, 2.36, hi); rc(x0 + .14, .62, x1 - .14, 2.22, wallc); rc(x0 + .14, .62, x1 - .14, 2.22, 215, l); rc(x0 + .14, .14, x1 - .14, .50, fc); shine(x0 + .14, .62, x1 - .14, 2.22); rc(x0, 2.46, x1, 3.0, wallc); rc(x0, 2.46, x1, 3.0, 215, l); rc(x1 - .12, 1.0, x1 - .07, 1.42, (222, 176, 84))
    sg = (x0 + x1) / 2; rc(sg - .22, 1.72, sg + .22, 1.98, tc if tc != W else R, d, 8); d.text((X(sg), Yy(1.85)), 'OPEN', font=ImageFont.truetype(F, 34), fill=W if tc != W else W, anchor='mm')
    for a, b_ in wins + [door]:                                                                                          # small lights over the door and windows
        rc(a, 3.14, b_, 3.62, (208, 226, 222)); rc(a, 3.14, b_, 3.62, 120, l); m = max(2, round((b_ - a) / .5)); [rc(a + (b_ - a) * j / m - .025, 3.14, a + (b_ - a) * j / m + .025, 3.62, fc) for j in range(1, m)]
    ni = Image.composite(im, Image.new('RGB', (N, N), 0), lit); ni = Image.composite(Image.composite(Image.new('RGB', (N, N), (255, 226, 164)), ni, Image.eval(lit, lambda v: 255 if v == 255 else 0)), ni, Image.new('L', (N, N), 255))
    return im.resize((256, 256), Image.LANCZOS), ni.resize((128, 128), Image.LANCZOS)
A, Nn = Image.new('RGB', (1024, 1024)), Image.new('RGB', (512, 512))
for i in range(16): a, n = cell(i); x, y = i % 4, 3 - i // 4; A.paste(a, (x * 256, y * 256)); Nn.paste(n, (x * 128, y * 128))
A.save(O + 'sB_shops.png'); Nn.save(O + 'sB_shops_night.png'); Image.new('RGB', (8, 8), (128, 128, 255)).save(O + 'sB_shops_n.png')
a = Image.open(K + 'style_B_tex/sB_asphalt.png').convert('L'); av = sum(a.resize((64, 64)).getdata()) / 4096
def ch(g, c): return g.point([max(0, min(255, int(c + (v - av) * 1.25))) for v in range(256)])
Image.merge('RGB', (ch(a, 134), ch(a, 131), ch(a, 127))).save(O + 'sB_asphalt.png'); Image.open(K + 'style_B_tex/sB_asphalt_n.png').save(O + 'sB_asphalt_n.png')
