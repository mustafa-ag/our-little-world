# Oasis B, part 0.1: a new file with scene oasis_B and Downtown B's prototypes (palms, planters, bushes, beds, pots, benches, bins, lamps, café tables, chairs).
import bpy, os
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
sc = bpy.context.scene; sc.name = 'oasis_B'
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
L = {}; exec(open(KIT + 'oasis_B/lib.py').read(), L)
names = ['palm', 'palm_lod1', 'palm_lod2', 'palm_lod3', 'planter', 'planter_lod1', 'planting', 'planting_lod1', 'bush', 'bush_lod1', 'bush_lod2', 'bushf', 'bushf_lod1', 'bushf_lod2', 'bed', 'bed_lod1', 'bedbase', 'pot', 'potbase', 'bench', 'bench_lod1', 'bin', 'bin_lod1', 'lamp', 'lamp_lod1']
want = ['dtB_proto_' + n for n in names] + ['dtB_cafe_table_red', 'dtB_cafe_table_teal', 'dtB_cafe_chair']
with bpy.data.libraries.load(L['BLEND'] + 'downtown_v027.blend', link=False) as (a, b): b.objects = [n for n in want if n in a.objects]
c = L['coll']('dtB_protos')
for o in b.objects:
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o); o.parent = None; o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); o.hide_render = True
for ob, n in (('dtB_cafe_table_red', 'table'), ('dtB_cafe_table_teal', 'tableb'), ('dtB_cafe_chair', 'chair')):
    o = bpy.data.objects[ob]; o.name = o.data.name = 'dtB_proto_' + n
for o in c.objects: o.data.name = o.name
bpy.data.orphans_purge(do_recursive=True)
L['say'](protos=len(c.objects), missing=[n for n in want if n not in [x.name for x in b.objects] and not n.startswith('dtB_cafe')], scenes=[s.name for s in bpy.data.scenes], mats=[m.name for m in bpy.data.materials])
L['save']('protos')
