# Downtown B: critic renders. exec with {'MODE': 'clay'|'tex', 'VIEWS': 'spklrq', 'RES': (960, 540), 'TAG': 'p1'}
#   s = the game's start view (third person behind the spawn, towards the fountain)
#   p = along the promenade at eye height        k = kerb and road close-up (nearest kerb to the spawn)
#   l = above the lake towards the mall shore     r = rocket-ride height (17 m on the 44 m ring)
#   q = top (ortho) of the 350 m core
# Review-only objects (sun, sky, camera, a water plane at the game's -0.75) live in collection dtB_review_rig.
import os, math, bpy
from mathutils import Vector
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/lib.py')).read(), L)
G = L['G']; sc = L['scene']()
MODE = globals().get('MODE', 'tex'); VIEWS = globals().get('VIEWS', 'spklrq'); RES = globals().get('RES', (960, 540))
OUT = L['KIT'] + 'preview/downtown_B/'; os.makedirs(OUT, exist_ok=True)
rc = L['coll']('dtB_review_rig')
def obj(name, data):
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, data)
    if o.name not in rc.objects: rc.objects.link(o)
    return o
sun = obj('dt_rev_sun', bpy.data.lights.get('dt_rev_sun') or bpy.data.lights.new('dt_rev_sun', 'SUN'))
sun.data.energy = 5.5; sun.data.color = (1, .90, .76); sun.data.angle = math.radians(1.5)
el, az = math.radians(48), math.radians(globals().get('AZ', 215))                # B: 48 deg high, from the south-west-ish (game)
d = Vector((math.cos(el) * math.sin(az), -math.sin(el), math.cos(el) * math.cos(az)))   # game dir the light travels
sun.rotation_euler = G(*d).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.get('dt_rev_world') or bpy.data.worlds.new('dt_rev_world'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (.45, .60, .86, 1); bg.inputs['Strength'].default_value = .9
# water plane (the game's own water: a clear teal at -0.75)
wm = bpy.data.materials.get('dt_rev_water') or bpy.data.materials.new('dt_rev_water'); wm.use_nodes = True
bs = wm.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (.02, .22, .30, 1); bs.inputs['Roughness'].default_value = .06
if not bpy.data.objects.get('dt_rev_water'):
    me = bpy.data.meshes.new('dt_rev_water'); me.from_pydata([G(-480, -.75, -480), G(480, -.75, -480), G(480, -.75, 480), G(-480, -.75, 480)], [], [(0, 1, 2, 3)])
    me.materials.append(wm); wo = obj('dt_rev_water', me)
cam = obj('dt_rev_cam', bpy.data.cameras.get('dt_rev_cam') or bpy.data.cameras.new('dt_rev_cam')); sc.camera = cam
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = RES
clay = bpy.data.materials.get('dt_rev_clay') or bpy.data.materials.new('dt_rev_clay')
clay.use_nodes = True; clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.62, .62, .6, 1)
clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .7
vl = sc.view_layers[0]
# views computed from the data
SP, FC = L['SP'], L['FC']
dx, dz = SP[0] - FC[0], SP[1] - FC[1]; n = math.hypot(dx, dz); ux, uz = dx / n, dz / n
E = L['shore_edges'](); best = min(E, key=lambda e: math.dist(((e[0][0] + e[1][0]) / 2, (e[0][1] + e[1][1]) / 2), SP))
(ax, az_), (bx, bz) = best; tx, tz = bx - ax, bz - az_; tn = math.hypot(tx, tz); tx, tz = tx / tn, tz / tn
lx, lz = -tz, tx                                             # land side
mx, mz = (ax + bx) / 2, (az_ + bz) / 2
import json
kerb = json.load(open(L['KIT'] + 'downtown_B/cache/ground.json'))['kerb']
kb = min(kerb, key=lambda e: math.dist(e[0], SP)); (kx0, kz0), (kx1, kz1) = kb[0], kb[1]
ktx, ktz = kx1 - kx0, kz1 - kz0; kn = math.hypot(ktx, ktz) or 1; ktx, ktz = ktx / kn, ktz / kn
def _tw(fr, x, y, z):
    co, si = math.cos(fr['rot']), math.sin(fr['rot']); return (fr['x'] + co * x + si * z, y, fr['z'] - si * x + co * z)
_bf = _lf = None
try:
    _fu = json.load(open(L['KIT'] + 'downtown_B/cache/furniture.json')); _n = lambda q: min(_fu[q], key=lambda b: math.dist(b[:2], SP))
    _bf, _lf = (dict(x=b[0], z=b[1], rot=b[2]) for b in (_n('bench'), _n('lamp')))
except FileNotFoundError: pass
V = {'s': (G(SP[0] + ux * 5, 2.6, SP[1] + uz * 5), G(SP[0] - ux * 20, .4, SP[1] - uz * 20), 24, 'PERSP'),
     'p': (G(mx + lx * 3.5 - tx * 4, 1.7, mz + lz * 3.5 - tz * 4), G(mx + lx * 2 + tx * 30, .2, mz + lz * 2 + tz * 30), 22, 'PERSP'),
     'k': (G(kx0 - ktz * 2.5 - ktx * 2, 1.1, kz0 + ktx * 2.5 - ktz * 2), G(kx0 + ktx * 4, 0, kz0 + ktz * 4), 26, 'PERSP'),
     'l': (G(FC[0] - ux * 30, 30, FC[1] - uz * 30), G(SP[0], 0, SP[1]), 24, 'PERSP'),
     'r': (G(FC[0] + 44, 17, FC[1]), G(SP[0], 0, SP[1] - 20), 22, 'PERSP'),
     'q': (G(-60, 400, 60), G(-60, 0, 60), 0, 'ORTHO'),
     # mall (phase 2): m = from the promenade towards the west lake front, b = a bay close-up, e = the entrance gap,
     # f = from the lake (fountain side) at 4 m, o = the mall's roof from above
     'm': (G(SP[0] + ux * 10, 1.7, SP[1] + uz * 10), G(-60, 6, -36), 24, 'PERSP'),
     'b': (G(-38, 1.6, -18), G(-48, 3.2, -34), 26, 'PERSP'),
     'e': (G(SP[0], 1.7, SP[1]), G(12, 6, -2), 24, 'PERSP'),
     'f': (G(FC[0] + 10, 4, FC[1] - 25), G(10, 9, -10), 20, 'PERSP'),
     **{k: (lambda fr, a, b, ln: (G(*_tw(fr, *a)), G(*_tw(fr, *b)), ln, 'PERSP'))(L['DATA'][f], a, b, ln) for k, f, a, b, ln in (
         # phase 3: A entrance front, B entrance 3/4, C doors close, D kiosk front, E kiosk 3/4, F counter close, H entrance + kiosk from the spawn side
         ('A', 'ent', (0, 2.2, 32), (0, 10, 0), 24), ('B', 'ent', (-17, 2, 22), (2, 8, 2), 24), ('C', 'ent', (-3, 1.7, 11), (1, 2.6, 0), 24),
         ('D', 'kiosk', (0, 2.0, 12), (0, 2.6, 0), 30), ('E', 'kiosk', (-7, 2.4, 9), (.2, 1.9, 1.5), 28), ('F', 'kiosk', (1.2, 1.75, 4.6), (-.2, 1.7, 0), 24),
         ('H', 'ent', (6, 2.4, 33), (-14, 6, 6), 22), ('I', 'kiosk', (-1.2, 1.5, 7.6), (-2.8, .95, 5.0), 30))},
     **({k: (G(*_tw(_bf, *a)), G(*_tw(_bf, *b)), ln, 'PERSP') for k, a, b, ln in (
         # phase 4, round the bench nearest the spawn (its front = +z = the water): J bench 3/4 front, K from behind over the lake, M lamp, N along the rail, P start view with the mall behind
         ('J', (-1.9, 1.35, 2.5), (.1, .5, 0), 30), ('K', (-1.2, 1.7, -4.5), (.3, .9, 3), 26), ('N', (-9, 1.65, 1.2), (6, .8, 2.9), 24))} if _bf else {}),
     **({'M': (G(*_tw(_lf, -2.2, 3.0, 3.6)), G(*_tw(_lf, 0, 2.9, .3)), 26, 'PERSP')} if _bf else {}),
     # phase 5: R souk from the spawn side of the lake, S along the arcade, T a gate, U a bay close-up, W from the air over the lake, X west arm boardwalk, Y abra and kiosk
     'R': (G(-25, 2.2, 62), G(-36, 9, 150), 24, 'PERSP'), 'S': (G(-101, 1.7, 166), G(-60, 5.5, 146), 24, 'PERSP'), 'T': (G(-62, 2.2, 127), G(-50, 7.5, 143), 22, 'PERSP'),
     'U': (G(-72, 1.7, 147.5), G(-67.5, 3.6, 152), 22, 'PERSP'), 'W': (G(-40, 34, 85), G(-38, 8, 165), 24, 'PERSP'), 'X': (G(-158, 1.8, 43), G(-190, 1.6, 70), 24, 'PERSP'), 'Y': (G(-190, 4, 92), G(-196, 1.2, 76), 24, 'PERSP'),
     # phase 6: 1 Burj from the promenade, 2 over the lake with the mall, 3 from its park, 4 a lobby at eye height, 5 setbacks close, 6 the top, 7 full and far side by side
     '1': (G(-95, 1.8, 30), G(-285, 330, -78), 13, 'PERSP'), '2': (G(20, 6, 118), G(-190, 150, -40), 15, 'PERSP'), '3': (G(-165, 30, 80), G(-285, 150, -78), 17, 'PERSP'),
     '4': (G(-262, 1.8, 16), G(-284, 13, -30), 20, 'PERSP'), '5': (G(-190, 300, 60), G(-286, 290, -78), 34, 'PERSP'), '6': (G(-200, 640, 30), G(-286, 680, -78), 26, 'PERSP'),
     '7': (G(-60, 260, 560), G(-210, 400, -78), 20, 'PERSP'),
     # phase 7: u The Address from the promenade, v the city from above the mall, w Old Town at eye height, x the Palace, y Boulevard Plaza from the Burj park, z the skyline over the lake, t The Address crown
     'u': (G(40, 1.8, 92), G(150, 105, 235), 17, 'PERSP'), 'v': (G(10, 210, -90), G(-60, 20, 330), 22, 'PERSP'), 'w': (G(58, 1.8, 226), G(20, 6, 250), 20, 'PERSP'), 'x': (G(-104, 5, 236), G(-132, 9, 300), 22, 'PERSP'),
     'y': (G(-300, 6, -215), G(-255, 84, -390), 18, 'PERSP'), 'z': (G(-5, 8, 12), G(-160, 50, 330), 18, 'PERSP'), 't': (G(60, 280, 110), G(165, 262, 248), 30, 'PERSP'),
     # phase 8: j the two-palm spot from 9 m, g the promenade palms at eye height, h... planter close-up is i2 = 'j'
     'j': (G(-42, 1.7, -17), G(-52.1, 4.6, -6.3), 20, 'PERSP'), 'g': (G(38, 1.8, 72), G(59, 4, 98), 22, 'PERSP'), 'i': (G(-210, 22, -20), G(-150, 3, 32), 26, 'PERSP'),
     'n': (G(-12, 2.6, 13), G(-12, .45, 4), 26, 'PERSP'), 'd': (G(-12, 1.9, 8.6), G(-13.4, .5, 4), 30, 'PERSP'),   # prototype line-up on the plaza (temporary copies)
     'h': (G(-24, 11, 46), G(-4, 0, 4), 24, 'PERSP'), 'c': (G(-16, 1.9, -4), G(-9, 1.2, -14.5), 24, 'PERSP'), 'a': (G(-341.6, 1.8, 56.9), G(-350.6, .5, 56.9), 24, 'PERSP'),   # phase 8: plaza with beds, kiosk pots, roadside bushes
     'o': (G(-20, 140, 90), G(40, 0, -120), 24, 'PERSP')}
done = []
vl.material_override = clay if MODE == 'clay' else None
for k in VIEWS:
    loc, tgt, lens, typ = V[k]
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = typ; cam.data.clip_end = 2000; cam.data.clip_start = .1
    if typ == 'ORTHO': cam.data.ortho_scale = 350; cam.rotation_euler = (0, 0, 0)
    else: cam.data.lens = lens
    sc.render.filepath = OUT + '%s_%s_%s.png' % (globals().get('TAG', 'p1'), MODE, k)
    bpy.ops.render.render(write_still=True, scene=sc.name); done.append(os.path.basename(sc.render.filepath))
vl.material_override = None
result = {'rendered': done}
