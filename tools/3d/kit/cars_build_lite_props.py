# Adds far copies of the shared Cartoon tree and lamps (made from the last LOD in kit_props_fn.glb) to the light car set and exports.
# run: tools/agent_test/bl.sh blend/cars_v001.blend kit/cars_B/build_lite_props.py <kit_props_fn.glb> <out.glb> <backup.blend>
import bpy, sys, os
PROPS, OUT, BLEND = sys.argv[sys.argv.index('--') + 1:][:3]
sc = bpy.data.scenes['style_cars']; bpy.context.window.scene = sc
bpy.ops.import_scene.gltf(filepath=PROPS); keep = {'tree_crown_2': ('lite_tree_crown_3', 110), 'lamp_mod_2': ('lite_lamp_mod_3', 64), 'lamp_old_2': ('lite_lamp_old_3', 72)}
for o in [o for o in sc.objects if not o.name.startswith('lite')]:
    if o.name not in keep: bpy.data.objects.remove(o, do_unlink=True); continue
    n, tri = keep[o.name]; o.name = n; bpy.context.view_layer.objects.active = o
    cur = sum(len(p.vertices) - 2 for p in o.data.polygons)
    m = o.modifiers.new('w', 'WELD'); m.merge_threshold = .004
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tri / cur
    for md in list(o.modifiers): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.modifier_apply(modifier=md.name)
    print(n, cur, '->', sum(len(p.vertices) - 2 for p in o.data.polygons), [round(x, 2) for x in o.dimensions], [u.name for u in o.data.uv_layers], [c.name for c in o.data.color_attributes])
for o in sc.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, use_active_scene=True, export_apply=False, export_yup=True,
    export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_materials='EXPORT',
    export_extras=False, export_normals=True, export_tangents=False, export_animations=False, export_draco_mesh_compression_enable=True,
    export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=14, export_draco_color_quantization=10)
print('bytes', os.path.getsize(OUT)); bpy.ops.wm.save_as_mainfile(filepath=BLEND)
