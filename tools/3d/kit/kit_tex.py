# The shared kit texture set (CC0 Quaternius Downtown City / Medieval Village / Stylized Nature MegaKits, resized and
# recoloured for the Gulf, plus a few made here). One set for every kit-built place: public/3d/models/tex/kit/.
# Plain python3 + Pillow:  python3 kit_tex.py <quaternius dir> <out dir>
# The far-LOD facade tiles (kt_far_*.jpg) are rendered by style_kit_oasis.py (FARTEX=1), not here.
import sys, os, math, random
from PIL import Image, ImageOps, ImageEnhance, ImageDraw, ImageFilter, ImageChops
Q, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
DT = os.path.join(Q, 'downtowncitymegakit/Exports/glTF (Godot)')
MV = os.path.join(Q, 'medievalvillagemegakit/Medieval Village MegaKit[Standard]/Textures')
NA = os.path.join(Q, 'stylizednaturemegakit/glTF')
random.seed(3)


def load(p, size=None):
    im = Image.open(p).convert('RGB')
    return im.resize((size, size), Image.LANCZOS) if size else im


def save(im, name, q=82):
    if name.endswith('.png'):
        im.save(os.path.join(OUT, name), optimize=True)
    else:
        im.convert('RGB').save(os.path.join(OUT, name + '.jpg'), quality=q, optimize=True)


def colorize(im, dark, light, mix=1.0, cutoff=1):
    g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=cutoff)
    return Image.blend(im, ImageOps.colorize(g, dark, light), mix)


def png(src, name, size):
    im = Image.open(src).convert('RGBA')
    w, h = im.size
    s = size / max(w, h)
    im = im.resize((max(4, int(w * s)), max(4, int(h * s))), Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.png'), optimize=True)


D = lambda n: os.path.join(DT, n + '.png')
M = lambda n: os.path.join(MV, n + '.png')
N = lambda n: os.path.join(NA, n + '.png')
# --- downtown kit (towers): bricks, trim sheet, metal, concrete, ornaments
save(load(D('T_RedBrick_BaseColor'), 1024), 'kt_brick')
save(colorize(load(D('T_RedBrick_BaseColor'), 1024), (184, 148, 112), (252, 236, 210)), 'kt_sandbrick')
save(load(D('T_Trim_BaseColor'), 1024), 'kt_trim')
tr = load(D('T_Trim_BaseColor'), 1024)
save(Image.blend(tr, colorize(tr, (176, 166, 150), (252, 248, 240)), .85), 'kt_stone')
save(load(D('T_MetalConcrete_BaseColor'), 512), 'kt_metal')
save(ImageEnhance.Brightness(colorize(load(D('T_Concrete_BaseColor'), 512), (120, 112, 100), (236, 226, 210), .6)).enhance(1.05), 'kt_concrete')
save(load(D('T_Ornaments_BaseColor'), 512), 'kt_orn')
for n, k, s in (('T_RedBrick_Normal', 'kt_brick_n', 512), ('T_Trim_Normal', 'kt_trim_n', 512), ('T_MetalConcrete_Normal', 'kt_metal_n', 512),
                ('T_Concrete_Normal', 'kt_concrete_n', 256), ('T_Ornaments_Normal', 'kt_orn_n', 256)):
    save(load(D(n), s), k, q=88)
# --- medieval kit (villas, roofs, ground): plaster render, round roof tiles, painted wood, stone trim, paving
pl = load(M('T_Plaster_BaseColor'), 1024)
pl2 = Image.blend(colorize(pl, (206, 192, 174), (255, 251, 244), .8), Image.new('RGB', pl.size, (246, 238, 226)), .45)  # calm render
save(ImageEnhance.Brightness(pl2).enhance(1.02), 'kt_plaster')  # near-white render (tinted per building)
save(load(M('T_Plaster_Normal'), 512), 'kt_plaster_n', q=88)
rt = load(M('T_RoundTiles_BaseColor'), 1024)
# take out most of the moss (green): pull green towards the tile's terracotta
px = rt.load()
for y in range(rt.size[1]):
    for x in range(rt.size[0]):
        r, g, b = px[x, y]
        if g > r * .9 and g > b:
            px[x, y] = (int(r * .5 + 190 * .5), int(g * .35 + 92 * .65), int(b * .5 + 60 * .5))
save(ImageEnhance.Color(rt).enhance(1.08), 'kt_tiles')
save(load(M('T_RoundTiles_Normal'), 512), 'kt_tiles_n', q=88)
save(load(M('T_WoodTrim_BaseColor'), 1024), 'kt_wood')
save(load(M('T_WoodTrim_Normal'), 512), 'kt_wood_n', q=88)
# painted wood (white with the grain showing; shutters / fascias / frames get their colour from the material tint)
save(colorize(load(M('T_WoodTrim_BaseColor'), 1024), (176, 172, 166), (255, 255, 255), 1.0, cutoff=2), 'kt_woodp')
save(load(M('T_RockTrim_BaseColor'), 512), 'kt_rock')
save(load(M('T_RockTrim_Normal'), 512), 'kt_rock_n', q=88)
# sandy paving slabs: the medieval cut-stone wall, warmed to a pale Gulf sandstone
br = load(M('T_Brick_BaseColor'), 1024)
save(ImageEnhance.Brightness(colorize(br, (150, 118, 84), (250, 232, 200), .9)).enhance(1.04), 'kt_paving')
save(load(M('T_Brick_Normal'), 512), 'kt_paving_n', q=88)
# asphalt: the downtown kit's asphalt, lifted to a mid grey (it reads navy-black under the warm grade otherwise)
asp = load(D('T_Concrete_Asphalt_BaseColor'), 1024)
asp = colorize(asp, (92, 94, 98), (160, 160, 162), .85, cutoff=2)
asp = Image.blend(asp, Image.new('RGB', asp.size, (128, 129, 132)), .45)  # calmer: the blotches read as dirt at 1 m
save(asp, 'kt_asphalt')
# grass ground: the plaster's soft mottling, coloured lawn green, with small blade strokes
g = ImageOps.autocontrast(ImageOps.grayscale(load(M('T_Plaster_BaseColor'), 512)), cutoff=1)
gr = ImageOps.colorize(g, (70, 120, 40), (150, 196, 84))
d = ImageDraw.Draw(gr)
for i in range(5000):
    x, y = random.randrange(512), random.randrange(512)
    L = random.uniform(3, 8)
    a = random.uniform(-.5, .5) - math.pi / 2
    c = random.choice([(96, 150, 52), (170, 210, 100), (80, 130, 44), (190, 220, 120)])
    for ox in (-512, 0, 512):
        for oy in (-512, 0, 512):
            d.line((x + ox, y + oy, x + ox + math.cos(a) * L, y + oy + math.sin(a) * L), fill=c, width=1)
save(gr.filter(ImageFilter.GaussianBlur(.4)), 'kt_grass')
# --- nature kit (trees, bushes, flowers, grass tufts)
save(load(N('Bark_NormalTree'), 512), 'nk_bark')
save(load(N('Bark_NormalTree_Normal'), 256), 'nk_bark_n', q=88)
png(N('Leaves_NormalTree_C'), 'nk_leaves', 512)
png(N('Leaves_TwistedTree_C'), 'nk_bushleaves', 512)
png(N('Flowers'), 'nk_flowers', 512)
png(N('Grass'), 'nk_grass', 256)
png(N('Leaves'), 'nk_plants', 512)
# --- our own: a date-palm frond (alpha card: rachis along the middle, leaflets either side, light-to-dark)
W, H = 256, 1024
fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(fr)
for i in range(70):
    t = i / 69
    y = 20 + t * (H - 40)
    L = (W / 2 - 6) * (math.sin(math.pi * min(1, t * 1.15)) ** .6) * (1 - .2 * t)
    for s in (-1, 1):
        ang = (.35 + .25 * t) * s
        x1 = W / 2 + s * L
        y1 = y + L * .55 + 4
        shade = .75 + .25 * (1 - t) + random.uniform(-.06, .06)
        col = (int(58 * shade), int(132 * shade), int(52 * shade), 255)
        col2 = (int(110 * shade), int(176 * shade), int(70 * shade), 255)
        d.polygon([(W / 2, y - 2), (x1, y1 - 3), (x1, y1 + 1), (W / 2, y + 7)], fill=col)
        d.line((W / 2, y + 1, x1, y1 - 1), fill=col2, width=1)
d.line((W / 2, 0, W / 2, H), fill=(150, 140, 80, 255), width=5)
fr.save(os.path.join(OUT, 'kp_frond.png'), optimize=True)
# palm trunk: diamond leaf-base pattern
W, H = 256, 512
tk = Image.new('RGB', (W, H), (128, 100, 70))
d = ImageDraw.Draw(tk)
for r in range(16):
    for c in range(5):
        x = c * W / 4 + (W / 8 if r % 2 else 0)
        y = r * H / 16
        sh = random.uniform(.85, 1.1)
        d.polygon([(x - W / 8, y + 4), (x, y - 10), (x + W / 8, y + 4), (x, y + H / 16 + 6)], fill=(int(150 * sh), int(118 * sh), int(80 * sh)), outline=(86, 64, 44))
save(tk.filter(ImageFilter.GaussianBlur(.6)), 'kp_trunk')
tot = 0
for f in sorted(os.listdir(OUT)):
    s = os.path.getsize(os.path.join(OUT, f))
    tot += s
    print(f, s // 1024, 'KB')
print('total', tot // 1024, 'KB')
