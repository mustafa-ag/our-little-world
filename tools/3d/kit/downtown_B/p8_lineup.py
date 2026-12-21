# Review only: temporary copies of the plant prototypes on the plaza, rendered, then removed. Params: TAG, VIEWS
import bpy, os
K = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/'); L = {}; exec(open(K + 'downtown_B/lib.py').read(), L); c = bpy.data.collections['dtB_plants']; t = []
for n, x, z in (('bush', -16.5, 4), ('bushf', -14.6, 4), ('potbase', -13.2, 4.6), ('pot', -13.2, 4.6), ('planter', -11.7, 4), ('planting', -11.7, 4), ('bedbase', -8.8, 4), ('bed', -8.8, 4), ('bush_lod1', -16.5, -2), ('bush_lod2', -14.8, -2), ('bushf_lod1', -13, -2), ('bushf_lod2', -11.3, -2), ('planter_lod1', -9.3, -2), ('planting_lod1', -9.3, -2)):
    o = bpy.data.objects.new('tmp_lineup', bpy.data.objects['dtB_proto_' + n].data); c.objects.link(o); o.location = L['G'](x, 0, z); t.append(o)
q = {'MODE': 'tex', 'VIEWS': globals().get('VIEWS', 'nd'), 'RES': (1280, 720), 'TAG': globals().get('TAG', 'p8c')}; exec(open(K + 'downtown_B/review.py').read(), q)
for o in t: bpy.data.objects.remove(o)
