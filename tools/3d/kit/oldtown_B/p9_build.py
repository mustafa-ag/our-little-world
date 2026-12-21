# Old Town B, part 9: cached parts -> Blender meshes + materials -> blend/oldtown_v###.blend (if --blend) -> Draco GLB.
#   bl.sh - p9_build.py [--blend]
import sys, os, bpy, json, pickle, numpy as np, collections, glob
ROOT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/'); K = ROOT + 'kit/oldtown_B/'
OUT = ROOT + 'wt/oldtown/public/3d/models/oldtown_B.glb'; args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
scn = bpy.context.scene; scn.name = 'oldtown_B'
MAT = dict(stone=.8, ashlar=.8, harl=.9, slate=.55, setts=.38, flags=.6, rock=.95, lawn=.95, leaf=.9, atlas=.62, facA=.75, facB=.8, facC=.75, metal=.34, water=.05)
NIGHT = {'facA', 'facB', 'facC', 'atlas'}


def material(n):
    m = bpy.data.materials.get('otB_' + n)
    if m: return m
    m = bpy.data.materials.new('otB_' + n); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = MAT[n]
    b.inputs['Metallic'].default_value = .55 if n == 'metal' else 0; m.use_backface_culling = True
    img = {'metal': 'atlas'}.get(n, n)
    if n == 'water': b.inputs['Base Color'].default_value = (.10, .42, .52, 1); return m
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(K + 'tex/' + img + '.jpg', check_existing=True)
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(vc.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    if n in NIGHT:
        e = nt.nodes.new('ShaderNodeTexImage'); e.image = bpy.data.images.load(K + 'tex/' + n + '_night.jpg', check_existing=True); nt.links.new(e.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    return m


objs = collections.defaultdict(dict)
for p in sorted(glob.glob(K + 'cache/p?.pkl')):
    for (l, a, c, mat), g in pickle.load(open(p, 'rb')).items():
        name = l if l.startswith('P_') or l == 'fountain' else 'otB_%s_%d_%d' % (l, a, c)
        o = objs[name].setdefault(mat, [[], [], [], [], []]); n = len(o[0])
        o[0] += g[0]; o[1] += g[1]; o[2] += g[2]; o[3] += [tuple(i + n for i in f) for f in g[3]]; o[4] += g[4]
tris = collections.Counter()
for name, ms in objs.items():
    V, UV, C, F, S, MI = [], [], [], [], [], []; mats = list(ms)
    for mi, mat in enumerate(mats):
        v, uv, c, f, s = ms[mat]; uv = [list(q) for q in uv]
        if mat not in ('atlas', 'metal', 'water', 'facA', 'facB', 'facC'):      # keep tile coordinates small (Draco precision)
            if name.startswith('otB_b') and mat in ('setts', 'flags', 'lawn'):
                pass
            for q in ([] if name.startswith('otB_b') and mat in ('setts', 'flags', 'lawn') else f):
                du, dv = min(int(np.floor(uv[i][0])) for i in q), min(int(np.floor(uv[i][1])) for i in q)
                if (du or dv) and len(q) == len(set(q)) and max(q) - min(q) == len(q) - 1 and not getattr(material, 'shared', False):
                    if all(s_ is False for s_ in [s[0]]) or True:
                        for i in q: uv[i] = [uv[i][0] - du, uv[i][1] - dv]
        n = len(V); V += [(x, -z, y) for x, y, z in v]; UV += uv; C += [tuple(q) + (1.0,) for q in c]; F += [tuple(i + n for i in q) for q in f]; S += s; MI += [mi] * len(f)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    for mat in mats: me.materials.append(material(mat))
    me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', S)
    li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', np.array(UV, np.float32)[li].ravel())
    ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.array(C, np.float32).ravel()); me.color_attributes.active_color = ca; me.update()
    if name.startswith('otB_') and not name.startswith('otB_h'): me.normals_split_custom_set_from_vertices(np.tile(np.array([0, 0, 1], np.float32), (len(V), 1)))   # flat-shaded in the game (screen-space normals): nothing to download
    o = bpy.data.objects.new(name, me); scn.collection.objects.link(o); tris[name.split('_')[1] if name.startswith('otB') else name] += sum(len(q) - 2 for q in F)
e = bpy.data.objects.new('otB_inst', None); scn.collection.objects.link(e); I_ = json.load(open(K + 'cache/inst.json'))
e['lanterns'] = json.dumps([[round(v, 1) for v in q] for q in json.load(open(K + 'cache/lanterns.json'))], separators=(',', ':')); G = json.load(open(K + 'cache/gen.json'))
import base64                                                              # windows and quoins as packed int16 (cm, mrad)
BLOB = {}


def pk(L, m, name):
    BLOB[name] = np.array([[round(v * k) for v, k in zip(r, m)] for r in L], np.int16).tobytes(); return 1

pk(G['win'], (50, 50, 50, 1000, 100, 100, 1, 100), 'win'); pk(G['quo'], (50, 50, 50, 1000, 1000, 100), 'quo'); A_ = json.load(open(K + 'tex/atlas.json')); e['atlasn'] = json.dumps(list(A_)); e['atlas'] = json.dumps(list(A_.values()), separators=(',', ':'))
e['inst'] = json.dumps({k: dict(d=v['d'], s=pk(v['s'], (50, 50, 50, 1000, 100, 100, 100), 'i_' + k)) for k, v in I_.items()}, separators=(',', ':'))
BX = [r for p in sorted(glob.glob(K + 'cache/p?.box.json')) for r in json.load(open(p))]; print('boxes', len(BX))
bb = np.empty(len(BX), np.dtype([('a', '<i2', 7), ('c', '<u2'), ('t', 'u1'), ('s', 'u1'), ('l', 'u1'), ('_', 'u1')])); bb['a'] = [r[:7] for r in BX]; bb['c'] = [r[7] for r in BX]; bb['t'] = [r[8] for r in BX]; bb['s'] = [r[9] for r in BX]; bb['l'] = [r[10] for r in BX]; bb['_'] = 0
open(K + 'cache/box.bin', 'wb').write(bb.tobytes())
print('TRIS', dict(tris), 'objects', len(objs))
if '--blend' in args:
    n = 1
    while os.path.exists(ROOT + 'blend/oldtown_v%03d.blend' % n): n += 1
    bpy.ops.wm.save_as_mainfile(filepath=ROOT + 'blend/oldtown_v%03d.blend' % n, compress=True, copy=True); print('saved v%03d' % n)
kw = {}
pr = bpy.ops.export_scene.gltf.get_rna_type().properties
if 'export_vertex_color' in pr: kw['export_vertex_color'] = 'ACTIVE' if '--act' in args else 'MATERIAL'
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_active_scene=True, export_yup=True, export_apply=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=10,
                          export_draco_position_quantization=14, export_draco_texcoord_quantization=12, export_draco_color_quantization=8, export_draco_normal_quantization=8, export_image_format='AUTO', export_extras=True, export_cameras=False, export_lights=False, **kw)

import struct
# the packed numbers go into the GLB as one raw byte attribute (_data) of a point mesh; otB_inst.extras.dir = {name: [offset, bytes]}
BLOB['box'] = open(K + 'cache/box.bin', 'rb').read(); raw, dirs = b'', {}
for k, v in BLOB.items(): raw += b'\0' * (-len(raw) % 4); dirs[k] = [len(raw), len(v)]; raw += v
raw += b'\0' * (-len(raw) % 4); f = open(OUT, 'rb').read(); n = struct.unpack('<I', f[12:16])[0]; j = json.loads(f[20:20 + n]); bn = f[28 + n:]; bn += b'\0' * (-len(bn) % 4)
j['bufferViews'].append(dict(buffer=0, byteOffset=len(bn), byteLength=len(raw))); j['accessors'].append(dict(bufferView=len(j['bufferViews']) - 1, componentType=5121, count=len(raw), type='SCALAR')); bn += raw; j['buffers'][0]['byteLength'] = len(bn)
j['meshes'].append(dict(name='otB_data', primitives=[dict(attributes={'_DATA': len(j['accessors']) - 1}, mode=0)])); j['nodes'].append(dict(name='otB_data', mesh=len(j['meshes']) - 1)); j['scenes'][0]['nodes'].append(len(j['nodes']) - 1)
next(q for q in j['nodes'] if q.get('name') == 'otB_inst')['extras']['dir'] = json.dumps(dirs, separators=(',', ':')); js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
open(OUT, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(bn)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(bn), b'BIN\0') + bn)
f = open(OUT, 'rb').read(); n = struct.unpack('<I', f[12:16])[0]; j = json.loads(f[20:20 + n]); sz = collections.Counter()
for m in j['meshes']:
    for p in m['primitives'] if m['name'] != 'otB_data' else []: sz[(m['name'].split('_')[1] if m['name'].startswith('otB') else 'proto', j['materials'][p['material']]['name'][4:])] += j['bufferViews'][p['extensions']['KHR_draco_mesh_compression']['bufferView']]['byteLength'] // 100 / 10
print('KB', sz.most_common(16), 'json', n // 1000, 'images', sum(j['bufferViews'][i['bufferView']]['byteLength'] for i in j['images']) // 1000)
print('GLB MB', round(os.path.getsize(OUT) / 1e6, 2))
