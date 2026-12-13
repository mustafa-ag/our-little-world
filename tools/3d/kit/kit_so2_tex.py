# Kit look test (Silicon Oasis): prepares the Quaternius kit textures (CC0) for the game: resized (<=1024), JPG where
# there is no alpha, a few Gulf recolours. Plain python3 + Pillow.  python3 kit_so2_tex.py <downtown glTF dir> <nature glTF dir> <out dir>
import sys, os
from PIL import Image, ImageOps, ImageEnhance
DT, NA, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
def jpg(src, name, size, q=82, fn=None):
    im = Image.open(src).convert('RGB').resize((size, size), Image.LANCZOS)
    if fn: im = fn(im)
    im.save(os.path.join(OUT, name + '.jpg'), quality=q, optimize=True)
def png(src, name, size, colors=None):
    im = Image.open(src).convert('RGBA')
    w, h = im.size; s = size / max(w, h)
    im = im.resize((max(4, int(w * s)), max(4, int(h * s))), Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.png'), optimize=True)
def colorize(im, dark, light, mix=1.0):
    g = ImageOps.grayscale(im)
    g = ImageOps.autocontrast(g, cutoff=1)
    c = ImageOps.colorize(g, dark, light)
    return Image.blend(im, c, mix)
# downtown kit
T = lambda n: os.path.join(DT, n + '.png')
jpg(T('T_RedBrick_BaseColor'), 'kt_brick', 1024)
jpg(T('T_RedBrick_BaseColor'), 'kt_sandbrick', 1024, fn=lambda im: colorize(im, (184, 148, 112), (252, 236, 210)))
jpg(T('T_Trim_BaseColor'), 'kt_trim', 1024)
jpg(T('T_Trim_BaseColor'), 'kt_stone', 1024, fn=lambda im: Image.blend(im, colorize(im, (176, 166, 150), (252, 248, 240)), .85))
jpg(T('T_MetalConcrete_BaseColor'), 'kt_metal', 1024)
jpg(T('T_Concrete_BaseColor'), 'kt_concrete', 1024, fn=lambda im: ImageEnhance.Brightness(colorize(im, (120, 112, 100), (236, 226, 210), .6)).enhance(1.05))
jpg(T('T_RoofSlate_BaseColor'), 'kt_slate', 512)
jpg(T('T_Ornaments_BaseColor'), 'kt_orn', 512)
jpg(T('T_lit_interior_1'), 'kt_int1', 256)
jpg(T('T_lit_interior_2'), 'kt_int2', 256)
jpg(T('T_dark_interior'), 'kt_int3', 256)
for n, k in (('T_RedBrick_Normal', 'kt_brick_n'), ('T_Trim_Normal', 'kt_trim_n'), ('T_MetalConcrete_Normal', 'kt_metal_n'),
             ('T_Concrete_Normal', 'kt_concrete_n'), ('T_RoofSlate_Normal', 'kt_slate_n'), ('T_Ornaments_Normal', 'kt_orn_n')):
    jpg(T(n), k, 512 if k in ('kt_slate_n', 'kt_orn_n', 'kt_concrete_n') else 1024, q=88)
# nature kit
N = lambda n: os.path.join(NA, n + '.png')
jpg(N('Bark_NormalTree'), 'nk_bark', 512)
jpg(N('Bark_NormalTree_Normal'), 'nk_bark_n', 512, q=88)
png(N('Leaves_NormalTree_C'), 'nk_leaves', 512)
png(N('Leaves_TwistedTree_C'), 'nk_bushleaves', 512)
png(N('Flowers'), 'nk_flowers', 512)
png(N('Grass'), 'nk_grass', 256)
png(N('Leaves'), 'nk_plants', 512)
png(N('Leaf_Pine_C'), 'nk_pine', 512)
tot = 0
for f in sorted(os.listdir(OUT)):
    s = os.path.getsize(os.path.join(OUT, f)); tot += s; print(f, s // 1024, 'KB')
print('total', tot // 1024, 'KB')
# plaster (the trim sheet's plain upper strip, mirrored to tile both ways) and a paving made from it (joints drawn)
from PIL import ImageDraw, ImageFilter
st = Image.open(os.path.join(OUT, 'kt_stone.jpg'))
w, h = st.size
crop = st.crop((0, int(h * .01), w, int(h * .44))).resize((1024, 512), Image.LANCZOS)
pl = Image.new('RGB', (1024, 1024))
pl.paste(crop, (0, 0))
pl.paste(ImageOps.flip(crop), (0, 512))
pl.save(os.path.join(OUT, 'kt_plaster.jpg'), quality=82, optimize=True)
pv = ImageEnhance.Brightness(colorize(pl, (170, 150, 125), (248, 236, 214), .7)).enhance(1.0)
d = ImageDraw.Draw(pv)
for k in range(5):  # 4 x 4 slabs per tile, offset rows
    y = k * 256
    d.rectangle((0, y - 3, 1024, y + 3), fill=(150, 136, 118))
for r in range(4):
    for k in range(5):
        x = k * 256 + (128 if r % 2 else 0)
        d.rectangle((x - 3, r * 256, x + 3, r * 256 + 256), fill=(150, 136, 118))
pv = pv.filter(ImageFilter.GaussianBlur(.8))
pv.save(os.path.join(OUT, 'kt_paving.jpg'), quality=82, optimize=True)
for f in ('kt_plaster.jpg', 'kt_paving.jpg'):
    print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, 'KB')
