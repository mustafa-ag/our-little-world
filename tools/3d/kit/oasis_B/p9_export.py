# Oasis B, part 9: export copy and glTF (from kit/downtown_B/p9_export.py). Nothing is saved: the blend stays as it was.
#   osB_static_cNN  ground, buildings, SO2, cafe, joined and cut into CELL-metre map squares
#   P_<kind>_<lod>  prototypes; osB_inst: empty whose extras hold every prop spot (cache/props.json, game coordinates)
import os, bmesh, re, sys, numpy as np
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/oasis_B/lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
OUT = KIT.rsplit('kit/', 1)[0] + 'wt/oasis/public/3d/models/oasis_B.glb'; TX = KIT + 'oasis_B/export/tex/'; os.makedirs(TX, exist_ok=True); DN = KIT + 'downtown_B/export/tex/'
RES, CELL, CO = 512, 260, (170, 130)
NIGHT = {'osB_shops': TX + 'shops_night.jpg', 'dtB_towerglass': DN + 'sB_towerglass_night.jpg', 'dtB_towerstone': DN + 'sB_towerstone_night.jpg', 'dtB_midwall': DN + 'sB_midwall_night.jpg', 'dtB_shopfront': DN + 'sB_shopfront_night.jpg', 'dtB_shopwin': DN + 'sB_shopfront_night.jpg',
         'osB_villa0': TX + 'villa_night.jpg', 'osB_villa1': TX + 'villa_night.jpg', 'osB_villa2': TX + 'villa_night.jpg'}
LODD = {'palm': [24, 65, 150], 'ring': [30], 'lamp': [28], 'bush': [16, 100], 'bushf': [16, 100], 'table': [16], 'tableb': [16], 'chair': [16], 'bench': [16], 'bin': [18], 'bed': [90]}
src = bpy.data.scenes[SCN]; ex = bpy.data.scenes.new('oasis_B_export'); win = bpy.context.window; win.scene = src; dg = bpy.context.evaluated_depsgraph_get()
def copy(o, name, world=True):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    if world: me.transform(o.matrix_world)
    n = bpy.data.objects.new(name, me); ex.collection.objects.link(n); return n
static = [copy(o, 'x_' + o.name) for cn in ('osB_ground', 'osB_so2', 'osB_cafe', 'osB_town') for o in bpy.data.collections[cn].objects if o.type == 'MESH']
tag = [int(o.name.startswith('x_osB_cafe')) for o in static for _ in range(len(o.data.polygons))]
P = json.load(open(KIT + 'oasis_B/cache/props.json')); O_ = bpy.data.objects; pn = {}
P = {k: v for k, v in P.items() if v}
for k in P:
    for l in range(4):
        base = 'bushf' if k == 'balc' else k; s = '' if l == 0 else '_lod%d' % l
        if k == 'balc': s = ['_lod1', '_lod2', None, None][l]
        if s is None: break
        o = O_.get('osB_proto_' + base + s) or O_.get('dtB_proto_' + base + s)
        if o is None: break
        pn['P_%s_%d' % (k, l)] = copy(o, 'P_%s_%d' % (k, l), world=False)
LODD['balc'] = [60]
win.scene = ex
with bpy.context.temp_override(window=win, scene=ex, selected_editable_objects=static, selected_objects=static, active_object=static[0], object=static[0]): bpy.ops.object.join()
st = static[0]; me0 = st.data; n = len(me0.polygons)
# plain opaque colours -> one material with vertex colours (a draw call less for each of them in every map square)
flat_, ml = {}, list(me0.materials)
for i_, m_ in enumerate(ml):
    nt = m_.node_tree; b_ = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED'); I_ = b_.inputs
    if any(nd.type in ('TEX_IMAGE', 'VERTEX_COLOR', 'ATTRIBUTE') for nd in nt.nodes) or I_['Alpha'].default_value < 1 or I_['Emission Strength'].default_value > 0 or I_['Metallic'].default_value > .5 or m_.name in ('osB_window', 'osB_windowlit', 'osB_sand', 'dtB_clearglass', 'dtB_poolwater', 'dtB_kerb', 'dtB_roadpaint'): continue
    k_ = np.array(I_['Base Color'].default_value[:3]); l_ = max(float(k_ @ [.2126, .7152, .0722]), 1e-3); flat_[i_] = np.clip(k_ * min(1, .5 / l_) / .85, 0, 1)   # the hook's own tone rule, undone for its x.85
fm = bpy.data.materials.new('osB_flat'); fm.use_nodes = True; fb = next(nd for nd in fm.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED'); fb.inputs['Roughness'].default_value = .6; ca = fm.node_tree.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'osbCol'; fm.node_tree.links.new(ca.outputs['Color'], fb.inputs['Base Color'])
me0.materials.append(fm); mi = np.empty(n, int); me0.polygons.foreach_get('material_index', mi); lt = np.empty(n, int); me0.polygons.foreach_get('loop_total', lt)
tab = np.ones((len(ml) + 1, 4), np.float32)
for i_, k_ in flat_.items(): tab[i_, :3] = k_
for a_ in list(me0.color_attributes): me0.color_attributes.remove(a_)
at_ = me0.color_attributes.new('osbCol', 'FLOAT_COLOR', 'CORNER'); at_.data.foreach_set('color', tab[np.repeat(mi, lt)].ravel()); me0.color_attributes.active_color = at_
mi[np.isin(mi, list(flat_))] = len(ml); me0.polygons.foreach_set('material_index', mi); me0.update()
c = np.empty(n * 3); me0.polygons.foreach_get('center', c); c = c.reshape(-1, 3); chunks = []
cid = np.floor((c[:, 0] + CO[0]) / CELL).astype(int).clip(-2, 2) * 1000 + np.floor((c[:, 1] + CO[1]) / CELL).astype(int).clip(-2, 2)
mi = np.empty(n, int); me0.polygons.foreach_get('material_index', mi); cid[mi == [m_.name for m_ in me0.materials].index('osB_sand')] = 0      # the desert: one piece
fc = np.hypot(c[:, 0] - CAFE['x'], c[:, 1] + CAFE['z']); cid[(fc < 15.5) & (np.array(tag) == 1)[np.arange(n)]] = 99999                       # the cafe: its own piece
for key in sorted(set(cid.tolist())):
    m2 = me0.copy(); bm = bmesh.new(); bm.from_mesh(m2); bm.faces.ensure_lookup_table(); keep = cid == key; bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep[f.index]], context='FACES'); bm.to_mesh(m2); bm.free()
    nm = 'osB_static_c%02d' % len(chunks); m2.name = nm; o2 = bpy.data.objects.new(nm, m2); ex.collection.objects.link(o2); chunks.append(o2)
bpy.data.objects.remove(st, do_unlink=True)
emp = bpy.data.objects.new('osB_inst', None); ex.collection.objects.link(emp); emp['inst'] = json.dumps({k: {'d': LODD.get(k, []), 's': v} for k, v in P.items()}, separators=(',', ':'))
def jpg(im, p, res=RES):
    w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); cp = bpy.data.images.new('jpg_' + im.name, w, h, alpha=False); cp.colorspace_settings.name = im.colorspace_settings.name; cp.pixels.foreach_set(px)
    if w > res: cp.scale(res, max(1, round(res * h / w)))
    cp.filepath_raw = p; cp.file_format = 'JPEG'; cp.save(filepath=p, quality=82); cp.source = 'FILE'; cp.filepath = p; cp.reload(); return cp
vn = bpy.data.images.load(OTEX + 'sB_villa_night.png', check_existing=True); jpg(vn, TX + 'villa_night.jpg'); jpg(bpy.data.images.load(OTEX + 'sB_shops_night.png', check_existing=True), TX + 'shops_night.jpg')
asph = bpy.data.images.load(OTEX + 'sB_asphalt.png', check_existing=False)
objs = [o for o in ex.objects if o.type == 'MESH']; mats = {s.material for o in objs for s in o.material_slots if s.material}; sw = {}
for m in mats:
    nt = m.node_tree
    if not nt: continue
    for nd in list(nt.nodes):
        if nd.type == 'NORMAL_MAP':
            for lk in list(nd.outputs[0].links): nt.links.remove(lk)
        if nd.type == 'TEX_IMAGE' and nd.image and not nd.image.name.startswith('jpg_') and '_n' not in nd.image.name and nd.outputs['Color'].links:
            im = asph if nd.image.name.startswith('sB_asphalt') else nd.image; sw[im.name] = sw.get(im.name) or jpg(im, TX + bpy.path.clean_name(im.name) + '.jpg', 1024 if 'shops' in im.name else RES); nd.image = sw[im.name]
    if m.name in NIGHT:
        b = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED'); base = b.inputs['Base Color'].links[0].from_node
        while base.type != 'TEX_IMAGE': base = next(i.links[0].from_node for i in base.inputs if i.links)
        ni = nt.nodes.new('ShaderNodeTexImage'); ni.image = bpy.data.images.load(NIGHT[m.name], check_existing=True)
        if base.inputs['Vector'].links: nt.links.new(base.inputs['Vector'].links[0].from_socket, ni.inputs['Vector'])
        nt.links.new(ni.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_active_scene=True, export_yup=True, export_apply=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
    export_draco_position_quantization=17, export_image_format='AUTO', export_tangents=False, export_cameras=False, export_lights=False, export_extras=True, export_materials='EXPORT')
say(flat=[ml[i_].name for i_ in flat_], mb=round(os.path.getsize(OUT) / 1e6, 2), static=sum(tris([o]) for o in chunks), chunks={o.name[-3:]: [tris([o]), len(set(p.material_index for p in o.data.polygons))] for o in chunks}, protos={k: tris([o]) for k, o in pn.items()}, mats=len(mats), jpeg=len(sw), names=sorted(m.name for m in mats))
