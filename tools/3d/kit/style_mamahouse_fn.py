# Mama's house (mama_house_in), style B ("Cartoon" in the game): a cozy home with soft shading, chunky rounded toy-like
# furniture, plain colours (the glTF exporter can't carry procedural textures), warm daylight with a sky-blue fill.
# Builds its own scene "style_mamahouse" (nothing else in the file is touched).
# Run as is -> preview renders in kit/preview/. Run with EXPORT=<path.glb> -> joins meshes by material and exports.
# Coordinates: helpers take GAME coordinates (x right, y up, z towards the front door); Blender gets (x, -z, y), which
# the y-up glTF export turns back into game coordinates, so the game adds the model at the origin with no rotation.
# Furniture tops must match A2_PLATS in tools/3d/v20/house_v20.js (Tiger climbs them).
import bpy, bmesh, math, os, random
from mathutils import Vector

random.seed(11)
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
OUT = os.path.join(KIT, 'preview')
os.makedirs(OUT, exist_ok=True)
SCN = 'style_mamahouse'
sc = bpy.data.scenes.get(SCN)
if sc:
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    sc = bpy.data.scenes.new(SCN)
bpy.context.window.scene = sc
col = sc.collection
W, D0, D1, H = 8, -5, 6, 4.4


def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)


MATS = {}


def mat(name, rgb, rough=.5, coat=0.0, sheen=0.0, emit=0.0, spec=.45):
    key = 'mh_' + name
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.get(key) or bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    c = lin(rgb)
    b.inputs['Base Color'].default_value = c
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
    if emit:
        b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = emit
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = c
    m.roughness = rough
    MATS[key] = m
    return m


def G(x, y, z):
    return Vector((x, -z, y))


def link(name, me, m):
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    me.materials.append(m)
    return o


def soft(o, w=.05, seg=3):
    if w <= 0:
        return o
    md = o.modifiers.new('bevel', 'BEVEL')
    md.width = w
    md.segments = seg
    md.limit_method = 'ANGLE'
    md.harden_normals = True
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def box(name, x0, z0, x1, z1, y0, y1, m, bev=.05, seg=3):
    """axis-aligned box from game-space bounds"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = link(name, me, m)
    o.location = G((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    o.scale = (abs(x1 - x0), abs(z1 - z0), abs(y1 - y0))
    bev = min(bev, abs(x1 - x0) / 2.2, abs(z1 - z0) / 2.2, abs(y1 - y0) / 2.2)
    # bevel in object space is scaled, so apply the scale first
    o.data.transform(__import__('mathutils').Matrix.Diagonal((*o.scale, 1)))
    o.scale = (1, 1, 1)
    return soft(o, bev, seg)


def cyl(name, x, y0, z, r, h, m, r2=None, seg=20, bev=.02):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = link(name, me, m)
    o.location = G(x, y0 + h / 2, z)
    for p in o.data.polygons:
        p.use_smooth = True
    return soft(o, bev, 2) if bev else o


def ball(name, x, y, z, r, m, s=(1, 1, 1), seg=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = link(name, me, m)
    o.location = G(x, y, z)
    o.scale = (s[0], s[2], s[1])
    return o


# ---------------- palette (bright, saturated, warm) ----------------
M = dict(
    plankA=mat('plankA', (206, 132, 70), .5, coat=.3), plankB=mat('plankB', (194, 122, 64), .5, coat=.3),
    plankC=mat('plankC', (214, 142, 78), .5, coat=.3),
    tileA=mat('tileA', (246, 240, 228), .3, coat=.3), tileB=mat('tileB', (52, 150, 230), .3, coat=.35),
    wall=mat('wall', (255, 226, 190), .8), wain=mat('wain', (70, 196, 200), .45, coat=.2), skirt=mat('skirt', (255, 250, 242), .4),
    white=mat('white', (252, 250, 246), .35, coat=.2),
    sofa=mat('sofa', (40, 110, 230), .7, sheen=.6), sofaD=mat('sofaD', (30, 84, 190), .7, sheen=.6),
    pillowY=mat('pillowY', (255, 196, 64), .7, sheen=.5), pillowP=mat('pillowP', (255, 112, 150), .7, sheen=.5),
    blanket=mat('blanket', (255, 244, 226), .85, sheen=.7),
    wood=mat('wood', (168, 108, 62), .5, coat=.3), woodD=mat('woodD', (120, 74, 44), .5, coat=.3),
    woodL=mat('woodL', (240, 180, 110), .45, coat=.35),
    mint=mat('mint', (84, 214, 178), .3, coat=.4), marble=mat('marble', (250, 248, 244), .2, coat=.5),
    steel=mat('steel', (196, 206, 216), .25, spec=.8), black=mat('black', (44, 44, 54), .4),
    gold=mat('gold', (240, 190, 70), .25, spec=.9),
    fridge=mat('fridge', (255, 160, 170), .3, coat=.5),
    glass=mat('glass', (178, 224, 255), .1, emit=1.6), sky=mat('sky', (150, 210, 255), .1, emit=2.2),
    curtain=mat('curtain', (255, 140, 120), .8, sheen=.5),
    rugA=mat('rugA', (214, 66, 80), .9, sheen=.4), rugB=mat('rugB', (255, 200, 90), .9, sheen=.4),
    rugC=mat('rugC', (40, 70, 140), .9, sheen=.4), rugD=mat('rugD', (255, 246, 230), .9, sheen=.4),
    leaf=mat('leaf', (64, 176, 84), .45, coat=.2), leafD=mat('leafD', (40, 140, 70), .45, coat=.2),
    pot=mat('pot', (232, 120, 80), .5, coat=.2), potB=mat('potB', (250, 245, 236), .4, coat=.2),
    lamp=mat('lamp', (255, 236, 180), .4, emit=3.0),
    bookR=mat('bookR', (236, 70, 90), .5), bookB=mat('bookB', (70, 140, 236), .5), bookY=mat('bookY', (255, 200, 60), .5),
    bookG=mat('bookG', (90, 200, 120), .5), bookV=mat('bookV', (170, 110, 230), .5),
    photo1=mat('photo1', (255, 180, 150), .6), photo2=mat('photo2', (150, 200, 255), .6), photo3=mat('photo3', (190, 240, 170), .6),
    fruitR=mat('fruitR', (240, 60, 60), .3, coat=.5), fruitO=mat('fruitO', (255, 150, 40), .3, coat=.5),
    fruitY=mat('fruitY', (255, 220, 60), .3, coat=.5),
    bowl=mat('bowl', (90, 190, 255), .3, coat=.5),
)
BOOKS = [M['bookR'], M['bookB'], M['bookY'], M['bookG'], M['bookV']]

# ---------------- the room ----------------
# floor: chunky wood planks in the living room, two-tone tiles in the kitchen
KZ = -2.4  # kitchen floor runs from the back wall to here
pl = [M['plankA'], M['plankB'], M['plankC']]
z, i = KZ, 0
while z < D1:
    z2 = min(D1, z + .55)
    x = -W
    j = 0
    while x < W:
        x2 = min(W, x + random.choice((2.6, 3.4, 4.2)) if j else x + random.choice((1.2, 2.0, 3.0)))
        box('fl_%d_%d' % (i, j), x + .01, z + .01, x2 - .01, z2 - .01, -.06, 0, pl[(i + j) % 3], .012, 1)
        x, j = x2, j + 1
    z, i = z2, i + 1
TS = .8
nx = int(2 * W / TS)
nz = int(round((KZ - D0) / TS))
for a in range(nx):
    for b in range(nz):
        x0, z0 = -W + a * TS, D0 + b * TS
        box('tile_%d_%d' % (a, b), x0 + .01, z0 + .01, x0 + TS - .01, min(KZ, z0 + TS) - .01, -.05, 0,
            M['tileA'] if (a + b) % 2 else M['tileB'], .015, 1)

# walls: cream plaster, mint wainscot panels, white skirting
def wall_x(name, x, sign):  # side wall at x, room on the -sign side
    t = .3
    box(name, x, D0 - .3, x + sign * t, D1 + .3, 0, H, M['wall'], .0)
    box(name + '_wain', x - sign * .04, D0, x, D1, .12, 1.25, M['wain'], .02, 1)
    box(name + '_rail', x - sign * .07, D0, x, D1, 1.25, 1.33, M['skirt'], .02, 1)
    box(name + '_skirt', x - sign * .06, D0, x, D1, 0, .16, M['skirt'], .02, 1)


def wall_z(name, z, sign, mats=True):
    t = .3
    box(name, -W - .3, z, W + .3, z + sign * t, 0, H, M['wall'], .0)
    box(name + '_wain', -W, z - sign * .04, W, z, .12, 1.25, M['wain'], .02, 1)
    box(name + '_rail', -W, z - sign * .07, W, z, 1.25, 1.33, M['skirt'], .02, 1)
    box(name + '_skirt', -W, z - sign * .06, W, z, 0, .16, M['skirt'], .02, 1)


wall_x('wall_l', -W, -1)
wall_x('wall_r', W, 1)
wall_z('wall_b', D0, -1)
# front wall (with the door) is its own object so the game can drop it out of the camera's way
fw = []
for nm, x0, x1 in (('a', -W - .3, -.9), ('b', .9, W + .3)):
    fw.append(box('front_' + nm, x0, D1, x1, D1 + .3, 0, H, M['wall'], 0))
fw.append(box('front_top', -.9, D1, .9, D1 + .3, 2.6, H, M['wall'], 0))
fw.append(box('door', -.8, D1 - .02, .8, D1 + .1, 0, 2.55, M['woodD'], .04))
fw.append(ball('door_knob', .55, 1.2, D1 - .06, .07, M['gold']))
for o in fw:
    o['front'] = 1

# windows: the big one on the right wall (looks out at the sky), a small one in the kitchen
def window_r(zc, yc, w, h):
    x = W - .02
    box('win_sky', x - .02, zc - w / 2, x + .02, zc + w / 2, yc - h / 2, yc + h / 2, M['sky'], 0)
    f = .12
    for a, b, c, d in ((zc - w / 2 - f, zc - w / 2, yc - h / 2 - f, yc + h / 2 + f), (zc + w / 2, zc + w / 2 + f, yc - h / 2 - f, yc + h / 2 + f),
                       (zc - w / 2, zc + w / 2, yc - h / 2 - f, yc - h / 2), (zc - w / 2, zc + w / 2, yc + h / 2, yc + h / 2 + f),
                       (zc - .04, zc + .04, yc - h / 2, yc + h / 2), (zc - w / 2, zc + w / 2, yc - .04, yc + .04)):
        box('win_f', x - .14, a, x, b, c, d, M['white'], .03, 2)
    box('win_sill', x - .32, zc - w / 2 - .25, x, zc + w / 2 + .25, yc - h / 2 - .2, yc - h / 2 - .08, M['white'], .04)
    # curtains: soft folds, tied back
    for s in (-1, 1):
        zz = zc + s * (w / 2 + .35)
        for k in range(4):
            cyl('curtain', x - .3, 0.4, zz + (k - 1.5) * .14, .1, yc + h / 2 + .25 - .4, M['curtain'], .12, 10, 0)
    box('rod', x - .34, zc - w / 2 - .8, x - .26, zc + w / 2 + .8, yc + h / 2 + .3, yc + h / 2 + .38, M['gold'], .03)


window_r(3.0, 2.3, 3.0, 1.9)
# kitchen window on the back wall, right of the fridge
zc = D0 + .02
box('kwin_sky', 6.0, zc - .02, 7.4, zc + .02, 1.7, 2.9, M['sky'], 0)
for a, b, c, d in ((5.88, 6.0, 1.58, 3.02), (7.4, 7.52, 1.58, 3.02), (6.0, 7.4, 1.58, 1.7), (6.0, 7.4, 2.9, 3.02), (6.66, 6.74, 1.7, 2.9)):
    box('kwin_f', a, zc, b, zc + .14, c, d, M['white'], .03, 2)
box('kwin_sill', 5.75, zc, 7.65, zc + .3, 1.5, 1.6, M['white'], .03)
for k, xx in enumerate((6.2, 7.1)):
    cyl('herb_pot', xx, 1.6, zc + .16, .1, .18, M['pot'], .08, 12)
    ball('herb', xx, 1.86, zc + .16, .16, M['leaf'], (1, .8, 1), 10)

# ---------------- living room ----------------
# sofa: seat top .5 (x -6..-2, z 2.4..3.4), back top 1.05 (z 3.4..4), arms top .75 (outside the seat)
box('sofa_base', -6.25, 2.35, -1.75, 4.0, .08, .3, M['sofaD'], .08)
for k in range(2):
    x0 = -6 + k * 2
    box('sofa_seat', x0 + .03, 2.4, x0 + 1.97, 3.45, .28, .5, M['sofa'], .1, 4)
    box('sofa_back', x0 + .03, 3.42, x0 + 1.97, 4.0, .3, 1.05, M['sofa'], .14, 4)
for xa in (-6.3, -2.0):
    box('sofa_arm', xa, 2.35, xa + .3, 4.0, .08, .75, M['sofa'], .12, 4)
for x in (-6.25, -1.95):
    for z in (2.45, 3.9):
        cyl('sofa_foot', x + .1 if x < -3 else x - .1, 0, z, .06, .1, M['woodD'], .045, 10, 0)
pil = ball('pillow', -5.3, .78, 3.25, .34, M['pillowY'], (1, .9, .45), 14)
pil.rotation_euler = (math.radians(-12), 0, math.radians(12))
pil = ball('pillow', -2.75, .78, 3.25, .34, M['pillowP'], (1, .9, .45), 14)
pil.rotation_euler = (math.radians(-12), 0, math.radians(-10))
box('blanket', -2.02, 2.55, -1.66, 3.5, .62, .8, M['blanket'], .08)
box('blanket2', -1.7, 2.55, -1.62, 3.5, .25, .8, M['blanket'], .03)

# coffee table: top .48 (x -1.2..0.2, z 1.2..2.2), round chunky legs
box('ct_top', -1.2, 1.2, .2, 2.2, .36, .48, M['woodL'], .05)
box('ct_shelf', -1.1, 1.3, .1, 2.1, .1, .16, M['wood'], .03)
for x in (-1.08, .08):
    for z in (1.32, 2.08):
        cyl('ct_leg', x, 0, z, .055, .36, M['wood'], .045, 10, 0)
cyl('fbowl', -.85, .48, 1.55, .2, .1, M['bowl'], .13, 16)
for k, (dx, dz, m) in enumerate(((-.07, 0, 'fruitR'), (.08, .03, 'fruitO'), (0, -.09, 'fruitY'))):
    ball('fruit', -.85 + dx, .64, 1.55 + dz, .08, M[m], seg=10)
for k in range(3):
    box('mag', -.35 + k * .05, 1.75 - k * .04, .05 + k * .05, 2.05 - k * .04, .48 + k * .02, .5 + k * .02, BOOKS[k], .005, 1)

# round rug in rings
for k, (r, m) in enumerate(((2.3, 'rugC'), (2.05, 'rugA'), (1.7, 'rugD'), (1.45, 'rugB'), (.9, 'rugA'), (.6, 'rugD'))):
    cyl('rug', -1.6, .0 + k * .004, 2.3, r, .012, M[m], seg=40, bev=0)

# bookshelf: top 2.05 (x -7.4..-6.6, z -1.2..1.6), open towards the room (+x)
box('bs_back', -7.4, -1.2, -7.28, 1.6, 0, 2.05, M['wood'], .02, 1)
for zz in (-1.2, 1.48):
    box('bs_side', -7.4, zz, -6.6, zz + .12, 0, 2.05, M['wood'], .03)
box('bs_top', -7.45, -1.25, -6.55, 1.65, 1.93, 2.05, M['woodD'], .04)
for y in (0, .66, 1.3):
    box('bs_shelf', -7.4, -1.1, -6.6, 1.5, y, y + .08, M['wood'], .02)
    zz = -1.04
    while zz < 1.36:
        h = random.uniform(.38, .55)
        t = random.uniform(.09, .16)
        lean = random.random() < .08
        b = box('book', -7.26, zz, -6.72, zz + t, y + .08, y + .08 + h, random.choice(BOOKS), .015, 1)
        if lean:
            b.rotation_euler.x = math.radians(10)
        zz += t + .015
        if random.random() < .12:
            zz += .25
cyl('bs_pot', -7.0, 2.05, -.8, .14, .22, M['potB'], .11, 14)
for k in range(5):
    a = k / 5 * 6.283
    lf = ball('bs_leaf', -7.0 + math.cos(a) * .14, 2.32, -.8 + math.sin(a) * .14, .13, M['leaf'], (1.4, .45, .7), 10)
    lf.rotation_euler.z = -a

# corner cabinet (x -7.4..-6.4, z -4.6..-2.7) and dresser (x -6.4..-4.6, z -4.6..-3.6): tops at 2.75
box('cab_body', -7.4, -4.6, -6.4, -2.7, 0, 2.62, M['mint'], .06)
box('cab_top', -7.45, -4.65, -6.35, -2.65, 2.62, 2.75, M['white'], .04)
for z0, z1 in ((-4.5, -3.7), (-3.65, -2.8)):
    box('cab_door', -6.42, z0, -6.36, z1, .15, 2.45, M['white'], .03)
    ball('cab_knob', -6.32, 1.3, (z0 + z1) / 2 + (.3 if z0 < -4 else -.3), .05, M['gold'], seg=8)
box('dr_body', -6.4, -4.6, -4.6, -3.6, 0, 2.62, M['mint'], .06)
box('dr_top', -6.4, -4.65, -4.55, -3.55, 2.62, 2.75, M['white'], .04)
# glass-fronted upper half with plates, drawers below
box('dr_back', -6.3, -4.6, -4.7, -4.5, 1.3, 2.5, M['white'], 0)
box('dr_shelf', -6.3, -4.5, -4.7, -3.7, 1.86, 1.9, M['white'], .01, 1)
for k in range(4):
    cyl('plate', -6.0 + k * .4, 1.36, -4.35, .17, .04, M['bowl'] if k % 2 else M['white'], seg=18, bev=0).rotation_euler.x = math.radians(80)
for k in range(3):
    cyl('vase', -5.95 + k * .55, 1.9, -4.1, .09 + k * .02, .22 + k * .08, [M['pot'], M['bowl'], M['fruitY']][k], .06 + k * .02, 12)
for k in range(3):
    y = .15 + k * .38
    box('dr_drawer', -6.3, -3.64, -4.7, -3.58, y, y + .33, M['white'], .03)
    box('dr_pull', -5.7, -3.6, -5.4, -3.54, y + .14, y + .19, M['gold'], .02, 1)

# floor lamp in the front-left corner, big plant by the window
cyl('fl_base', -7.3, 0, 5.4, .22, .05, M['black'], seg=16)
cyl('fl_pole', -7.3, 0, 5.4, .03, 2.0, M['gold'], seg=8, bev=0)
cyl('fl_shade', -7.3, 1.85, 5.4, .38, .45, M['lamp'], .26, 20)


def plant(x, z, s=1.0):
    cyl('pl_pot', x, 0, z, .3 * s, .55 * s, M['pot'], .24 * s, 16)
    cyl('pl_soil', x, .5 * s, z, .27 * s, .04, M['woodD'], seg=14, bev=0)
    for k in range(16):
        layer = k % 3
        a = k * 2.399 + random.random() * .3
        h = (.35 + layer * .32 + random.random() * .15) * s
        rr = (.34 - layer * .09) * s
        cyl('pl_stem', x + math.cos(a) * rr * .5, .5 * s, z + math.sin(a) * rr * .5, .02, h, M['leafD'], seg=5, bev=0)
        lf = ball('pl_leaf', x + math.cos(a) * rr, .5 * s + h, z + math.sin(a) * rr, (.3 - layer * .04) * s,
                  M['leaf' if k % 2 else 'leafD'], (1.25, .32, .85), 12)
        lf.rotation_euler = (0, math.radians(35 - layer * 12), -a)


plant(7.2, 5.3, 1.1)
plant(7.25, -1.4, .9)

# framed photos and a clock
for k, (zz, y, w, h, m) in enumerate(((-.6, 3.05, .7, .55, 'photo1'), (.35, 3.2, .55, .7, 'photo2'), (1.2, 2.95, .6, .5, 'photo3'))):
    box('frame', -W + .02, zz - w / 2 - .06, -W + .1, zz + w / 2 + .06, y - h / 2 - .06, y + h / 2 + .06, M['gold'], .02, 1)
    box('photo', -W + .1, zz - w / 2, -W + .12, zz + w / 2, y - h / 2, y + h / 2, M[m], 0)
cyl('clock', 0, 0, 0, .35, .07, M['white'], seg=24, bev=.02)
ck = [o for o in col.objects if o.name.startswith('clock')][-1]
ck.location = G(-4, 3.3, D0 + .05)
ck.rotation_euler.x = math.radians(90)
for k in range(2):
    hd = box('clock_hand', -4.015, D0 + .1, -3.985, D0 + .12, 3.3, 3.3 + (.24 if k else .17), M['black'], 0)
    if k:
        hd.rotation_euler.y = math.radians(-60)

# Tiger's corner: food bowl and a little mat
box('tg_mat', 5.6, -2.2, 6.6, -1.5, 0, .02, M['pillowP'], .01, 1)
for xx, m in ((5.85, 'bowl'), (6.35, 'fruitY')):
    cyl('tg_bowl', xx, .02, -1.85, .18, .1, M[m], .13, 16)

# ---------------- kitchen ----------------
# base cabinets + counter: top .95 (x -3.8..3.4, z -4.6..-3.4)
box('k_base', -3.8, -4.6, 3.4, -3.5, .1, .88, M['white'], .04)
box('k_kick', -3.75, -4.6, 3.35, -3.6, 0, .1, M['woodD'], .01, 1)
box('k_counter', -3.85, -4.62, 3.45, -3.4, .88, .95, M['marble'], .03)
for k in range(6):
    x0 = -3.7 + k * 1.2
    box('k_door', x0, -3.52, x0 + 1.1, -3.46, .16, .82, M['mint'], .03)
    box('k_pull', x0 + .4, -3.47, x0 + .7, -3.42, .7, .75, M['gold'], .02, 1)
# tiled splash between counter and upper cupboards
for a in range(18):
    for b in range(3):
        x0 = -3.8 + a * .4
        box('splash', x0 + .01, -4.62, x0 + .39, -4.58, .95 + b * .24 + .01, .95 + b * .24 + .23,
            M['tileB'] if (a + b) % 2 else M['tileA'], .01, 1)
# upper cupboards: top 3.45 (x -3.8..3.4, z -4.6..-3.7)
box('k_upper', -3.8, -4.6, 3.4, -3.7, 1.67, 3.35, M['white'], .04)
box('k_cornice', -3.85, -4.62, 3.45, -3.66, 3.35, 3.45, M['mint'], .03)
for k in range(6):
    x0 = -3.7 + k * 1.2
    box('k_udoor', x0, -3.72, x0 + 1.1, -3.66, 1.75, 3.28, M['mint'], .03)
    box('k_upull', x0 + .45, -3.67, x0 + .65, -3.62, 1.85, 1.9, M['gold'], .02, 1)
# sink, tap, hob and kettle
box('sink', -1.6, -4.4, -.4, -3.65, .9, .96, M['steel'], .03)
box('sink_in', -1.5, -4.3, -.5, -3.75, .9, .955, M['black'], .02)
cyl('tap', -1.0, .95, -4.5, .04, .4, M['steel'], seg=10, bev=0)
box('tap_spout', -1.04, -4.5, -.96, -4.2, 1.3, 1.36, M['steel'], .02, 1)
box('hob', 1.0, -4.4, 2.6, -3.6, .95, .98, M['black'], .02)
for x in (1.38, 2.22):
    for z in (-4.2, -3.8):
        cyl('burner', x, .98, z, .14, .015, M['steel'], seg=16, bev=0)
cyl('kettle', -2.8, .95, -4.1, .2, .32, M['fruitR'], .14, 16, .04)
box('kettle_h', -2.84, -4.16, -2.76, -4.04, 1.27, 1.37, M['black'], .02, 1)
cyl('jar', 3.0, .95, -4.3, .12, .3, M['potB'], seg=12)
cyl('jar_lid', 3.0, 1.25, -4.3, .12, .05, M['woodL'], seg=12, bev=0)
# pendant lights over the counter and the dining table
for x, z in ((-1.8, -3.6), (1.8, -3.6), (6.4, 1.8)):
    cyl('cord', x, 3.0 if z < 0 else 2.2, z, .012, H - (3.0 if z < 0 else 2.2), M['black'], seg=6, bev=0)
    yb = 3.0 if z < 0 else 2.2
    cyl('pendant', x, yb - .25, z, .3, .28, M['bookY'], .08, 18)
    ball('bulb', x, yb - .28, z, .1, M['lamp'], seg=10)

# fridge: top 2.3 (x 4.2..5.4, z -4.6..-3.4), rounded retro
box('fridge', 4.2, -4.6, 5.4, -3.45, .05, 2.3, M['fridge'], .18, 4)
box('fridge_gap', 4.22, -3.47, 5.38, -3.43, 1.46, 1.5, M['woodD'], .01, 1)
for y0, y1 in ((.5, 1.3), (1.65, 2.05)):
    box('fridge_h', 5.15, -3.44, 5.25, -3.36, y0, y1, M['steel'], .04)
for k, m in enumerate(('photo2', 'photo1', 'photo3')):
    box('magnet', 4.45 + k * .22, -3.46, 4.6 + k * .22, -3.42, 1.0 - k * .1, 1.18 - k * .1, M[m], .02, 1)

# dining table: top .75 (x 5.6..7.2, z 1..2.6), four chairs (seats .45) at z .45..1.0 and 2.6..3.15
box('dt_top', 5.6, 1.0, 7.2, 2.6, .64, .75, M['woodL'], .05)
box('dt_apron', 5.7, 1.1, 7.1, 2.5, .52, .64, M['wood'], .02)
for x in (5.75, 7.05):
    for z in (1.15, 2.45):
        cyl('dt_leg', x, 0, z, .06, .64, M['wood'], .05, 10, 0)
box('runner', 6.2, 1.0, 6.6, 2.6, .75, .77, M['rugA'], .01, 1)
cyl('dallah', 6.4, .77, 1.6, .13, .3, M['gold'], .07, 14, .03)
cyl('dallah_lid', 6.4, 1.07, 1.6, .07, .1, M['gold'], .02, 10, 0)
cyl('flower_vase', 6.4, .77, 2.1, .08, .26, M['bowl'], .06, 12)
for k in range(5):
    a = k / 5 * 6.283
    ball('flower', 6.4 + math.cos(a) * .1, 1.1, 2.1 + math.sin(a) * .1, .07, [M['pillowP'], M['bookY'], M['rugD']][k % 3], seg=8)


def chair(x0, z0, back_z):
    box('ch_seat', x0, z0, x0 + .5, z0 + .55, .38, .46, M['woodL'], .04)
    box('ch_pad', x0 + .04, z0 + .04, x0 + .46, z0 + .51, .45, .5, M['pillowY'], .04, 3)
    for dx in (.05, .45):
        for dz in (.05, .5):
            cyl('ch_leg', x0 + dx, 0, z0 + dz, .03, .38, M['wood'], seg=8, bev=0)
    zb = z0 + (.5 if back_z > 0 else .0)
    box('ch_back', x0 + .02, zb, x0 + .48, zb + .05, .46, 1.05, M['wood'], .03)


for x0 in (5.75, 6.55):
    chair(x0, .45, -1)
    chair(x0, 2.6, 1)

# ---------------- light: a warm sun through the windows, sky-blue fill, punchy grade ----------------
bpy.ops.object.select_all(action='DESELECT')
ld = bpy.data.lights.new('mh_sun', 'SUN')
ld.energy = 5.0
ld.color = (1, .92, .8)
ld.angle = math.radians(4)
sun = bpy.data.objects.new('mh_sun', ld)
col.objects.link(sun)
sun.rotation_euler = (0, math.radians(56), math.radians(25))  # from the big window side (+x), low enough to make a sun patch
ld2 = bpy.data.lights.new('mh_fill', 'AREA')
ld2.energy = 450
ld2.size = 12
ld2.color = (1, .94, .86)
fill = bpy.data.objects.new('mh_fill', ld2)
col.objects.link(fill)
fill.location = G(0, H + 2.5, .5)
w = sc.world or bpy.data.worlds.new('mh_world')
sc.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
bgn.inputs[0].default_value = lin((150, 200, 255))
bgn.inputs[1].default_value = .8
sc.render.engine = 'BLENDER_EEVEE'
for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('gtao_distance', 1.0),
                  ('use_fast_gi', True), ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('taa_render_samples', 48)):
    try:
        setattr(sc.eevee, attr, val)
    except Exception:
        pass
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = .25
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, 100
# a little bloom: its own compositor group, reading this scene's render layer (the beach's group reads the beach)
try:
    ng = bpy.data.node_groups.get('mh_bloom') or bpy.data.node_groups.new('mh_bloom', 'CompositorNodeTree')
    ng.nodes.clear()
    if not ng.interface.items_tree:
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new('CompositorNodeRLayers'); rl.scene = sc
    gln = ng.nodes.new('CompositorNodeGlare'); out = ng.nodes.new('NodeGroupOutput')
    try:
        gln.glare_type = 'BLOOM'
    except Exception:
        try:
            gln.inputs['Type'].default_value = 'Bloom'
        except Exception:
            pass
    ng.links.new(rl.outputs['Image'], gln.inputs['Image']); ng.links.new(gln.outputs['Image'], out.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True
except Exception as e:
    print('no bloom', e)
    sc.render.use_compositing = False

meshes = [o for o in col.objects if o.type == 'MESH']
if globals().get('EXPORT'):
    # apply the bevels, then join everything that shares a material (few draw calls for the phone); the front wall
    # pieces stay apart as 'mh_front' so the game can hide them when the camera is behind them
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.convert(target='MESH')
    groups = {}
    for o in [o for o in col.objects if o.type == 'MESH']:
        k = 'mh_front' if o.get('front') else o.data.materials[0].name
        groups.setdefault(k, []).append(o)
    for k, objs in groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1:
            bpy.ops.object.join()
        objs[0].name = k
    bpy.ops.object.select_all(action='DESELECT')
    for o in col.objects:
        o.select_set(o.type == 'MESH')
    bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True,
                              export_apply=True, export_yup=True, export_animations=False, export_lights=False)
    result = {'export': EXPORT, 'bytes': os.path.getsize(EXPORT), 'objects': len(groups),
              'tris': sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects if o.type == 'MESH')}
else:
    cam_d = bpy.data.cameras.new('mh_cam')
    cam_d.lens = 24
    cam = bpy.data.objects.new('mh_cam', cam_d)
    col.objects.link(cam)
    sc.camera = cam
    for o in meshes:  # cutaway: the front wall doesn't block the camera (the game does the same)
        if o.get('front'):
            o.visible_camera = False

    def shot(name, loc, target):
        cam.location = G(*loc)
        cam.rotation_euler = (G(*target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, name)
        bpy.ops.render.render(write_still=True)

    shots = globals().get('SHOTS', 'abc')
    if 'a' in shots:
        shot('mamahouse_fn_1.png', (1.5, 4.2, 9.5), (-.5, 1.0, -1.5))     # like the game camera, from the door
    if 'b' in shots:
        shot('mamahouse_fn_2.png', (-3.5, 2.6, 4.6), (2.5, 1.4, -4.2))    # across the room to the kitchen
    if 'd' in shots:
        shot('mamahouse_fn_4.png', (-6.5, 2.0, -1.0), (7.5, 1.6, 2.8))    # towards the big window and the dining table
    if 'c' in shots:
        shot('mamahouse_fn_3.png', (5.5, 3.6, 3.5), (-6.5, 1.6, -2.5))    # the climbing route: shelves and cabinets
    result = {'ok': True, 'objects': len(meshes),
              'tris_est': sum(len(o.data.polygons) for o in meshes)}
