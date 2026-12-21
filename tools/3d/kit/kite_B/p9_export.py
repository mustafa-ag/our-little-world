# Kite B, part 9: spot lists and glTF (reads the newest blend, saves nothing). In the GLB, in GAME coordinates: kiB_sand, kiB_sea, kiB_s_<cell>
# (still things in map squares, one primitive per material), kiB_far, P_<kind>_<lod>, K_<name>, kiB_inst {kind:[[x,y,z,rot,scale]]}.
import os, numpy as np
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/kite_B/lib.py')).read(), L); globals().update({k: v for k, v in L.items() if not k.startswith('__')})
OUT = os.environ.get('GLB', ROOT + 'wt/kite/public/3d/models/kite_B.glb'); EXT = '/tmp/ki_tex/'; os.makedirs(EXT, exist_ok=True)
scene(); ex = bpy.data.scenes.new('kite_B_export'); C = bpy.data.collections; cnt = {}
def dup(o, name):
    me = o.data.copy(); me.transform(o.matrix_basis); n = bpy.data.objects.new('E_' + name, me); ex.collection.objects.link(n)
    for m in o.modifiers:
        if m.type == 'WEIGHTED_NORMAL': w = n.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = m.keep_sharp; w.weight = m.weight
    cnt[name] = cnt.get(name, 0) + tris(n); return n
def join(L_, name):
    bpy.context.window.scene = ex
    for o in L_:                                                          # bake weighted normals before joining
        if o.modifiers:
            with bpy.context.temp_override(scene=ex, active_object=o, object=o, selected_objects=[o]): bpy.ops.object.modifier_apply(modifier='wn')
    if len(L_) > 1:
        with bpy.context.temp_override(scene=ex, selected_editable_objects=L_, selected_objects=L_, active_object=L_[0], object=L_[0]): bpy.ops.object.join()
    L_[0].name = 'E_' + name; return L_[0]
def split(o, name, cell):
    me0 = o.data; c = np.empty(len(me0.polygons) * 3); me0.polygons.foreach_get('center', c); c = c.reshape(-1, 3); cid = cell(c[:, 0], -c[:, 1])
    for i in sorted(set(cid.tolist())):
        m2 = me0.copy(); bm = bmesh.new(); bm.from_mesh(m2); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if cid[f.index] != i], context='FACES'); bm.to_mesh(m2); bm.free()
        used = sorted({p.material_index for p in m2.polygons}); rm = {u: k for k, u in enumerate(used)}; idx = [rm[p.material_index] for p in m2.polygons]; keep = [m2.materials[u] for u in used]; m2.materials.clear(); [m2.materials.append(m) for m in keep]; m2.polygons.foreach_set('material_index', idx)
        n = bpy.data.objects.new('E_%s_%d' % (name, i), m2); ex.collection.objects.link(n); cnt['%s_%d' % (name, i)] = tris(n)
    bpy.data.objects.remove(o, do_unlink=True)
for n in ('kiB_sand', 'kiB_sea'): dup(bpy.data.objects[n], n)
still = [o for k in ('kb_ground', 'kb_kiosks', 'kb_props') if k in C for o in C[k].objects if o.type == 'MESH' and o.name not in ('kiB_sand', 'kiB_sea')]
if still: split(join([dup(o, 'x') for o in still], 'x'), 'kiB_s', lambda x, z: np.digitize(x, (-30, 0, 30))); cnt.pop('x')
if 'kb_far' in C and len(C['kb_far'].objects): split(join([dup(o, 'y') for o in C['kb_far'].objects], 'y'), 'kiB_far', lambda x, z: np.digitize(x, (-150, 60, 260))); cnt.pop('y')
for k in ('kb_protos', 'kb_kites'):
    for o in (C[k].objects if k in C else ()): dup(o, o.name)
inst = json.loads(bpy.data.scenes[SCN].get('inst', '{}'))
e = bpy.data.objects.new('kiB_inst', None); ex.collection.objects.link(e); e['inst'] = json.dumps(inst, separators=(',', ':'))
done = {}
def jpg(im, res):
    if im.name in done: return done[im.name]
    w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); cp = bpy.data.images.new('j_' + im.name, w, h, alpha=False); cp.colorspace_settings.name = im.colorspace_settings.name; cp.pixels.foreach_set(px)
    if w > res: cp.scale(res, res)
    p = EXT + bpy.path.clean_name(im.name.split('.')[0]) + '.jpg'; cp.filepath_raw = p; cp.file_format = 'JPEG'; cp.save(filepath=p, quality=84); cp.source = 'FILE'; cp.filepath = p; cp.reload(); done[im.name] = cp; return cp
for m in {s.material for o in ex.objects if o.type == 'MESH' for s in o.material_slots if s.material}:
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for n in list(nt.nodes):
        if n.type == 'TEX_IMAGE' and n.image: n.image = jpg(n.image, {'kiB_thatch': 512, 'kiB_deck': 768}.get(m.name, 1024))
    if m.name == 'kiB_tower':
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = jpg(bpy.data.images.load(KT + 'kb_tower_night.png'), 1024); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; nt.links.new(uv.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
for o in bpy.data.objects:
    if ex not in o.users_scene and not o.name.startswith('E_'): o.name = 'src_' + o.name
for o in ex.objects:
    if o.name.startswith('E_'): o.name = o.name[2:]
bpy.context.window.scene = ex
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_active_scene=True, export_yup=True, export_apply=True, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=16,
                          export_image_format='AUTO', export_tangents=False, export_cameras=False, export_lights=False, export_extras=True, export_materials='EXPORT')
print('EXPORT', round(os.path.getsize(OUT) / 1e6, 2), 'MB', cnt, {k: len(v) for k, v in inst.items()}, 'total', sum(cnt.values()))
