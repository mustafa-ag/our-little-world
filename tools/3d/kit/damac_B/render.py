# Damac B critic renders. Env: V='name:px,py,pz,tx,ty,tz,lens;...'  LINE='H_a,H_b' (temporary line-up along x), OUT prefix, CLAY=1, SRC=blend open already
import os, math, sys
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/damac_B/lib.py')).read(), L)
bpy, G = L['bpy'], L['G']; sc = L['scene'](); E = os.environ
if E.get('BUILD'):
    for f in E['BUILD'].split(','): exec(open(L['KIT'] + 'damac_B/' + f).read(), {'__name__': '__main__'})
    if E.get('SAVE'): L['backup']()
rc = L['coll']('dm_rig')
if E.get('LINE'):
    show = E['LINE'].split(','); gap = float(E.get('GAP', 9.4))
    for o in sc.objects: o.hide_render = True
    for i, n in enumerate(show):
        o = bpy.data.objects[n].copy(); rc.objects.link(o); o.hide_render = False; o.location = G((i - (len(show) - 1) / 2) * gap, 0, 0)
    me = bpy.data.meshes.new('gr'); me.from_pydata([G(-60, -.01, 60), G(60, -.01, 60), G(60, -.01, -60), G(-60, -.01, -60)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('gr'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.45, .36, .24, 1); me.materials.append(m); rc.objects.link(bpy.data.objects.new('gr', me))
if E.get('HIDE'):
    for n in E['HIDE'].split(','):
        for o in bpy.data.collections[n].objects: o.hide_render = True
s = bpy.data.lights.new('sun', 'SUN'); so = bpy.data.objects.new('sun', s); rc.objects.link(so); s.energy = float(E.get('SE', 5)); s.color = (1, .90, .76); s.angle = .025
az = [float(x) for x in E.get('SUN', '-.6,.8,34').split(',')]; el = math.radians(az[2]); d = L['Vector']((az[0], 0, az[1])).normalized(); so.rotation_euler = (-G(d.x * math.cos(el), math.sin(el), d.z * math.cos(el))).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .60, .86, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); rc.objects.link(cam); sc.camera = cam; cam.data.clip_end = 2000
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = [int(x) for x in E.get('RES', '960x600').split('x')]; sc.render.image_settings.file_format = 'JPEG'
if E.get('CLAY'):
    m = bpy.data.materials.new('clay'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.62, .62, .6, 1); sc.view_layers[0].material_override = m
for v in E['V'].split(';'):
    n, q = v.split(':'); q = [float(x) for x in q.split(',')]; cam.location = G(*q[:3]); cam.rotation_euler = (G(*q[3:6]) - G(*q[:3])).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = q[6]
    sc.render.filepath = L['KIT'] + 'preview/damac_B/' + E.get('OUT', 'r') + '_' + n + '.jpg'; bpy.ops.render.render(write_still=True)
