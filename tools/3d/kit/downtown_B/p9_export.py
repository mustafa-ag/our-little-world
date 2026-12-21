# Downtown B, parts 9.2-9.4: export copy and glTF.
# Scene 'downtown_B_export' (rebuilt every run, the main scene is never changed):
#   dtB_static      everything that is not the Burj or a repeated prop, joined (one glTF primitive per material)
#   dtB_burj_near   the Burj, near version;  dtB_burj_far  its far version (the game switches by distance)
#   P_<kind>_<lod>  one prototype per repeated prop and LOD, at the origin (the game instances them)
#   dtB_inst        an empty whose extras hold every prop spot: {kind: {d: [lod switch distances], s: [[x,y,z,a,sx,sy,sz]...]}}
#                   in GAME coordinates (y up, z south); a = turn about y (same angle as Blender's z turn).
# Materials for the phone: colour images as 512 px JPEG copies, normal maps left out, the night window maps (p9_night.py)
# as emissive textures on the facade materials (the game keeps their strength at 0 by day).
# Export: GLB, Draco (positions at 17 bits: 14 opened cracks on the 1.5 km ground mesh), +Y up, use_active_scene. The main scene's materials are restored afterwards.
#   g={'KIT':KIT}; exec(open(KIT+'downtown_B/p9_export.py').read(), g)
import os, bpy, json, re, numpy as np
KIT = globals()['KIT']
ROOT = KIT.rsplit('kit/', 1)[0]
OUT = globals().get('OUT', ROOT + 'repo/public/3d/models/downtown_B.glb')
TEX = KIT + 'downtown_B/export/tex/'; os.makedirs(TEX, exist_ok=True)
RES = globals().get('RES', 512)
SKIP = {'dtB_plant_src', 'dtB_review_rig', 'dtB_protos'}
PROPS = {'dtB_furniture', 'dtB_plants'}
LODD = {'rail': [45], 'railpost': [45], 'bench': [45], 'bin': [45], 'lamp': [45], 'palm': [30, 70, 160], 'planter': [45],
        'planting': [30], 'bush': [22, 60], 'bushf': [22, 60], 'bed': [35], 'bedbase': [], 'potbase': [], 'pot': []}
NIGHT = {'dtB_towerglass': 'towerglass', 'dtB_towerstone': 'towerstone', 'dtB_midwall': 'midwall', 'dtB_oldtown': 'oldtown',
         'dtB_shopfront': 'shopfront', 'dtB_shopwin': 'shopfront', 'dtB_soukshop': 'soukshop', 'dtB_mallglass': 'mallglass',
         'dtB_burjglass': 'burjglass'}
src = bpy.data.scenes['downtown_B']
ex = bpy.data.scenes.get('downtown_B_export') or bpy.data.scenes.new('downtown_B_export')
for o in list(ex.objects):
    me = o.data if o.type == 'MESH' else None; bpy.data.objects.remove(o, do_unlink=True)
    if me and me.users == 0: bpy.data.meshes.remove(me)
win = bpy.context.window; win.scene = src
dg = bpy.context.evaluated_depsgraph_get()


def kind_of(mesh_name):
    """dtB_proto_palm_lod2.004 -> ('palm', 2)"""
    n = re.sub(r'\.\d+$', '', mesh_name)[len('dtB_proto_'):]
    m = re.match(r'(.+)_lod(\d)$', n)
    return (m.group(1), int(m.group(2))) if m else (n, 0)


def copy(o, name, world=True):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    if world: me.transform(o.matrix_world)
    n = bpy.data.objects.new(name, me); ex.collection.objects.link(n); return n


def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)


static, protos, inst, scene_tris = [], {}, {}, {'static': 0, 'burj': 0}
for o in src.objects:
    if o.type != 'MESH': continue
    c = o.users_collection[0].name
    if c in SKIP: continue
    if o.name.startswith('dtB_proto_'):                                   # prototypes (hidden sources)
        k, l = kind_of(o.data.name); protos[(k, l)] = o; continue
    if c in PROPS:
        k, l = kind_of(o.data.name); M = o.matrix_world; t = M.to_translation(); s = M.to_scale(); a = M.to_euler('XYZ').z
        inst.setdefault(k, []).append([round(t.x, 3), round(t.z, 3), round(-t.y, 3), round(a, 4), round(s.x, 4), round(s.z, 4), round(s.y, 4)])
        continue
    if (o.hide_get() or o.hide_viewport or o.hide_render) and o.name != 'dtB_burj_lod1': continue   # hidden sources (mall roof AC unit at 0,0)
    if c == 'dtB_burj':
        n = copy(o, 'dtB_burj_far' if 'lod1' in o.name else 'dtB_burj_near'); scene_tris['burj'] += tris(n); continue
    static.append(copy(o, 'x_' + o.name)); scene_tris['static'] += tris(static[-1])
# protos: also the furniture sources in dtB_protos
for o in bpy.data.collections['dtB_protos'].objects:
    k, l = kind_of(o.data.name); protos[(k, l)] = o
pnodes = {}
for (k, l), o in sorted(protos.items()):
    if k not in inst: continue
    pnodes['P_%s_%d' % (k, l)] = copy(o, 'P_%s_%d' % (k, l), world=False)
win.scene = ex
with bpy.context.temp_override(window=win, scene=ex, selected_editable_objects=static, selected_objects=static, active_object=static[0], object=static[0]):
    bpy.ops.object.join()
st = static[0]; st.name = st.data.name = 'dtB_static'
# (21 Dec) split the town into CELL-metre map squares by face centre, so the game's frustum culling skips the squares out
# of view (one merged mesh was drawn whole: at the start view only 16k of its 248k triangles were on screen).
# Faces are cut along their own edges; at 17-bit Draco a shared seam vertex moves by at most ~1 mm.
CELL = globals().get('CELL', 450)
chunks = []
if CELL:
    import bmesh
    me0 = st.data; n = len(me0.polygons)
    c = np.empty(n * 3); me0.polygons.foreach_get('center', c); c = c.reshape(-1, 3)
    o_ = globals().get('CELL_OFF', 0)            # (tried CELL/2 to put the spawn mid-square: worse, 387k/206 calls vs 358k/191)
    cid = np.floor((c[:, 0] + o_) / CELL).astype(int) * 1000 + np.floor((c[:, 1] + o_) / CELL).astype(int)
    for key in sorted(set(cid.tolist())):
        m2 = me0.copy(); bm = bmesh.new(); bm.from_mesh(m2); bm.faces.ensure_lookup_table()
        keep = cid == key
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep[f.index]], context='FACES')
        bm.to_mesh(m2); bm.free()
        nm = 'dtB_static_c%02d' % len(chunks)
        m2.name = nm; o2 = bpy.data.objects.new(nm, m2); ex.collection.objects.link(o2); chunks.append(o2)
    bpy.data.objects.remove(st, do_unlink=True); bpy.data.meshes.remove(me0)
    st = chunks[0]
emp = bpy.data.objects.new('dtB_inst', None); ex.collection.objects.link(emp)
emp['inst'] = json.dumps({k: {'d': LODD[k], 's': v} for k, v in inst.items()}, separators=(',', ':'))
# ---- materials
objs = [o for o in ex.objects if o.type == 'MESH']
mats = {s.material for o in objs for s in o.material_slots if s.material}
swapped, unplugged, added = {}, [], []
for m in mats:
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == 'NORMAL_MAP' and n.outputs[0].links:
            for lk in list(n.outputs[0].links): unplugged.append((m.name, n.name, lk.to_node.name, lk.to_socket.identifier)); nt.links.remove(lk)
        if n.type == 'TEX_IMAGE' and n.image and n.image.name not in swapped and not n.image.name.endswith('_n') and n.outputs['Color'].links:
            im = n.image; w, h = im.size
            px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px)
            old = bpy.data.images.get('jpg_' + im.name)
            if old: bpy.data.images.remove(old)
            cp = bpy.data.images.new('jpg_' + im.name, w, h, alpha=False)
            cp.colorspace_settings.name = im.colorspace_settings.name; cp.pixels.foreach_set(px)
            if w > RES: cp.scale(RES, RES)
            p = TEX + bpy.path.clean_name(im.name) + '.jpg'; cp.filepath_raw = p; cp.file_format = 'JPEG'
            cp.save(filepath=p, quality=82); cp.source = 'FILE'; cp.filepath = p; cp.reload()
            swapped[im.name] = (im, cp)
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE' and n.image and n.image.name in swapped: n.image = swapped[n.image.name][1]
    if m.name in NIGHT:
        b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        base = b.inputs['Base Color'].links[0].from_node
        ni = nt.nodes.new('ShaderNodeTexImage'); ni.name = 'p9_night'
        ni.image = bpy.data.images.load(TEX + 'sB_%s_night.jpg' % NIGHT[m.name], check_existing=True)
        if base.inputs['Vector'].links: nt.links.new(base.inputs['Vector'].links[0].from_socket, ni.inputs['Vector'])
        nt.links.new(ni.outputs['Color'], b.inputs['Emission Color'])
        added.append((m.name, b.inputs['Emission Strength'].default_value)); b.inputs['Emission Strength'].default_value = 1.0
counts = {'static': sum(tris(o) for o in ex.objects if o.name.startswith('dtB_static')), 'chunks': len(chunks), 'burj': sum(tris(o) for o in ex.objects if o.name.startswith('dtB_burj')),
          'protos': {n: tris(o) for n, o in pnodes.items()}, 
          'materials': len(mats), 'spots': {k: len(v) for k, v in inst.items()}}
# drawn triangles at the spawn (same LOD rule as the game): static + near Burj + every prop at its LOD
SP = json.load(open(KIT + 'dt_fn_data.json'))['sp']
drawn = counts['static'] + counts['burj']
for k, v in inst.items():
    for s in v:
        dist = ((s[0] - SP[0]) ** 2 + (s[2] - SP[1]) ** 2) ** .5; l = sum(dist >= x for x in LODD[k])
        drawn += counts['protos'].get('P_%s_%d' % (k, l), 0)
counts['drawn_at_spawn_with_both_burjs'] = drawn
try:
    bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_active_scene=True, export_yup=True, export_apply=False,
                              export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                              export_draco_position_quantization=globals().get('QP', 17),
                              export_image_format='AUTO', export_tangents=False, export_cameras=False, export_lights=False,
                              export_extras=True, export_materials='EXPORT')
finally:
    for m in mats:
        nt = m.node_tree
        for n in nt.nodes:
            if n.type == 'TEX_IMAGE' and n.image:
                for orig, cp in swapped.values():
                    if n.image == cp: n.image = orig
    for (mn, nn, tn, ts) in unplugged:
        nt = bpy.data.materials[mn].node_tree; a = nt.nodes[nn]; b = nt.nodes[tn]
        nt.links.new(a.outputs[0], next(s for s in b.inputs if s.identifier == ts))
    for mn, es in added:
        nt = bpy.data.materials[mn].node_tree; nt.nodes.remove(nt.nodes['p9_night'])
        nt.nodes[next(n.name for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')].inputs['Emission Strength'].default_value = es
    win.scene = src
result = {'out': OUT, 'mb': round(os.path.getsize(OUT) / 1e6, 2), 'scene_tris': scene_tris, 'counts': counts,
          'jpeg': len(swapped), 'normal_maps_left_out': len(unplugged), 'night_maps': len(added)}
