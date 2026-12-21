# Oasis B: critic renders.  bl.sh blend/oasis_vNNN.blend shot.py TAG name,name [clay]   Views below; game coordinates.
import os, sys, math, bpy
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
L = {}; exec(open(KIT + 'oasis_B/lib.py').read(), L); globals().update({k: v for k, v in L.items() if not k.startswith('__')})
a = sys.argv[sys.argv.index('--') + 1:]; TAG, VIEWS = a[0], a[1].split(','); CLAY = 'clay' in a[2:]; NIGHT = 'night' in a[2:]
sc = scene(); OUT = KIT + 'preview/oasis_B/'
W = lambda o, x, y, z: G(tw(o, x, z)[0], y, tw(o, x, z)[1])
V = {'spawn': (W(CR, .6, 2.7, 39.5), W(CR, 0, 1.9, 30), 50, (430, 860)), 'cine': (W(CR, -6, 22, 61), G(CR['x'], 18, CR['z']), 50, (430, 860)), 'door': (W(CR, -5, 1.9, 23), W(CR, 1, 2.4, 11), 62, (860, 560)), 'lobby': (W(CR, -4.5, 2.0, 15.5), W(CR, 1.5, 1.6, 7), 65, (860, 560)),
     'so2': (W(CR, -34, 6, 62), W(CR, 0, 20, 0), 50, (640, 760)), 'back': (W(CR, 40, 24, -50), W(CR, 0, 18, 0), 50, (640, 640)), 'crown': (W(CR, -12, 46, 45), W(CR, 0, 39, 8), 45, (860, 560)),
     'cafe': (W(CAFE, -7, 2.4, 17), W(CAFE, 0, 1.8, 3), 55, (860, 560)), 'cafec': (W(CAFE, 1, 1.8, 9), W(CAFE, 0, 1.8, 3), 55, (860, 560)), 'top': (G(SP[0], 210, SP[1] + .1), G(*[SP[0], 0, SP[1]]), 50, (760, 760)), 'aer': (G(60, 95, 90), G(-60, 5, -40), 55, (860, 560)),
     'street': (G(-5, 2.2, -45), G(-80, 10, 40), 60, (860, 560)), 'villas': (G(-135, 5, -84), G(-85, 4, -110), 60, (860, 560)), 'bing': (G(-65, 3, 25), G(-20, 20, 73), 65, (860, 640)), 'dia': (G(-62, 3, 2), G(-106, 18, 8), 65, (860, 640)), 'town': (G(-30, 60, 250), G(-40, 0, 0), 55, (860, 560)), 'plaza': (W(CR, 16, 3, 47), W(CR, -8, 3, 14), 60, (860, 560))}
rc = coll('osB_rig'); clear(rc)
sd = bpy.data.lights.new('os_sun', 'SUN'); so = bpy.data.objects.new('os_sun', sd); rc.objects.link(so); sd.energy = .15 if NIGHT else 5.0; sd.color = (.6, .7, 1) if NIGHT else (1, .90, .76); sd.angle = .03
d = Vector((-.92, -.62, -.25)); so.rotation_euler = G(*d).to_track_quat('-Z', 'Y').to_euler()           # from the east, about 33 deg up (as in the game)
w = bpy.data.worlds.get('os_world') or bpy.data.worlds.new('os_world'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.03, .05, .12, 1) if NIGHT else (.45, .60, .86, 1); bg.inputs[1].default_value = 1
cd = bpy.data.cameras.new('os_cam'); cam = bpy.data.objects.new('os_cam', cd); rc.objects.link(cam); sc.camera = cam; cd.clip_end = 2500; cd.sensor_fit = 'VERTICAL'
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
if CLAY:
    m = bpy.data.materials.new('os_clay'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.6, .6, .58, 1); sc.view_layers[0].material_override = m
for k in VIEWS:
    p, t, fov, res = V[k]; cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cd.angle = math.radians(fov); sc.render.resolution_x, sc.render.resolution_y = res; sc.render.image_settings.file_format = 'JPEG'
    sc.render.filepath = OUT + '%s_%s%s.jpg' % (TAG, k, '_clay' if CLAY else '_night' if NIGHT else ''); bpy.ops.render.render(write_still=True); print('SHOT', sc.render.filepath)
