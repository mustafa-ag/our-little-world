# Damac B, part 9: spot lists and glTF. Reads the newest blend (nothing is saved back). In the GLB, in GAME coordinates:
#   dmB_g_<cell>   ground (map squares of CELL m, so the frustum skips the ones out of view);  dmB_mama_near/far  Mama's house and garden
#   P_<kind>_<lod> prototypes at the origin: house a b c d (2 = box with the baked facade), palm, lamp, parasol, boug, bush, bushf
#   dmB_inst       extras: {kind: [[x, z, rot, scale] ...]};  LOD distances live in outskirtsb_v20.js
import os, numpy as np
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/damac_B/lib.py')).read(), L); globals().update({k: v for k, v in L.items() if not k.startswith('__')})
OUT = os.environ.get('GLB', ROOT + 'wt/damac/public/3d/models/damac_B.glb'); EXT = '/tmp/dm_tex/'; os.makedirs(EXT, exist_ok=True); CELL = 450
src = scene(); ex = bpy.data.scenes.new('damac_B_export')
FLAT = {'dmB_stone': PAL['stone'], 'dmB_cement': (.62, .56, .45), 'dmB_oak': (.50, .27, .10), 'dmB_glow': (1, .75, .40)}          # far meshes: fewer materials, fewer draw calls
def dup(o, name, M=None, flat=False):
    me = o.data.copy(); me.name = name; n = bpy.data.objects.new(name, me); ex.collection.objects.link(n)
    if M: me.transform(M)
    if flat:
        ms = [m.name for m in me.materials]
        if any(m in FLAT for m in ms):
            if 'dmB_paint' not in ms: me.materials.append(mat('dmB_paint')); ms.append('dmB_paint')
            ca = me.color_attributes.get('Color') or me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER'); pi = ms.index('dmB_paint')
            for p in me.polygons:
                m = ms[p.material_index]
                if m in FLAT:
                    for i in p.loop_indices: ca.data[i].color = (*FLAT[m], 1)
                    p.material_index = pi
            used = sorted({p.material_index for p in me.polygons}); remap = {u: i for i, u in enumerate(used)}; idx = [remap[p.material_index] for p in me.polygons]; keep = [me.materials[u] for u in used]
            me.materials.clear(); [me.materials.append(m) for m in keep]; me.polygons.foreach_set('material_index', idx)
    return n
def join(L_, name):
    bpy.context.window.scene = ex
    with bpy.context.temp_override(scene=ex, selected_editable_objects=L_, selected_objects=L_, active_object=L_[0], object=L_[0]): bpy.ops.object.join()
    L_[0].name = L_[0].data.name = name; return L_[0]
ob = bpy.data.objects; cnt = {}
g = join([dup(o, 'x' + o.name) for o in bpy.data.collections['dm_ground'].objects], 'g'); me0 = g.data; c = np.empty(len(me0.polygons) * 3); me0.polygons.foreach_get('center', c); c = c.reshape(-1, 3); cid = np.floor(c[:, 0] / CELL).astype(int) * 10 + np.floor(c[:, 1] / CELL).astype(int)
for i, k in enumerate(sorted(set(cid.tolist()))):
    m2 = me0.copy(); bm = bmesh.new(); bm.from_mesh(m2); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if cid[f.index] != k], context='FACES'); bm.to_mesh(m2); bm.free(); o = bpy.data.objects.new('dmB_g_%d' % i, m2); m2.name = o.name; ex.collection.objects.link(o); cnt[o.name] = tris(o)
bpy.data.objects.remove(g, do_unlink=True)
MW = Matrix.Translation(G(MO[0], 0, MO[1])) @ Matrix.Rotation(MO[2], 4, 'Z')
for a, b, f in (('mama', 'dmB_mama_near', False), ('mama_1', 'dmB_mama_far', True)): cnt[b] = tris(dup(ob[a], b, MW, f))
for t in 'abcd':
    for l in range(3): n = 'P_%s_%d' % ('house' + t, l); cnt[n] = tris(dup(ob['H_' + t + ('_%d' % l if l else '')], n, None, l == 1))
for k in ('palm', 'lamp', 'parasol', 'boug', 'bush', 'bushf'):
    for l in range(4):
        if 'P_%s_%d' % (k, l) in ob: n = 'P_%s_%d' % (k, l); s_ = dup(ob[n], n + 'x'); s_.name = 'E' + n; cnt[n] = tris(s_)
# ---- spots
R = random.Random(5); r3 = lambda h: [round(h[0], 3), round(h[1], 3), round(h[2], 4), round(h[3] if len(h) > 3 else 1, 3)]; inst = {}
hsh = lambda h: abs(math.sin(h[0] * 12.9898 + h[1] * 78.233) * 43758.5453) % 1
inst['housea'] = [r3(h) for h in D['th_a'] if hsh(h) < .5]; inst['housed'] = [r3(h) for h in D['th_a'] if hsh(h) >= .5]; inst['houseb'] = [r3(h) for h in D['th_b']]; inst['housec'] = [r3(h) for h in D['th_c']]
kd = [k for k in D['kids'] if k.get('bb') and isinstance(k.get('M'), list)]
inst['palm'] = [r3((m[0], m[2], m[3], m[4])) for k in kd if abs(k['bb'][1][1] - 8) < .01 for m in k['M']]; inst['lamp'] = [r3((m[0], m[2], m[3], m[4])) for k in kd if k['m'] == 'KitMat' and abs(k['bb'][1][1] - 3.66) < .01 for m in k['M']]
inst['parasol'] = [r3(h) for h in D['umbrella']]; inst['boug'] = [r3(h) for h in D['bush']]
S = [(*a, *b, l['w'] / 2) for l in D['lines'] for a, b in zip(l['p'], l['p'][1:])]
def road_d(x, z):
    q = 1e9
    for ax, az, bx, bz, w in S:
        dx, dz = bx - ax, bz - az; t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / max(dx * dx + dz * dz, 1e-9))); q = min(q, math.hypot(x - ax - dx * t, z - az - dz * t) - w)
    return q
HS = [h for k in ('th_a', 'th_b', 'th_c') for h in D[k]] + [(MO[0], MO[1], MO[2])]; bl = D['blds']; offl = lambda x, z: math.hypot(x - C[0], z - C[1]) - rad(math.atan2(z - C[1], x - C[0])); far = lambda x, z, P, d: all((x - q[0]) ** 2 + (z - q[1]) ** 2 > d * d for q in P)
pp = [(p[0], p[1]) for p in inst['palm']]; put = []; inst['bush'] = []; inst['bushf'] = []; tries = 0
def local(h, x, z): c_, s_ = math.cos(h[2]), math.sin(h[2]); dx, dz = x - h[0], z - h[1]; return dx * c_ - dz * s_, dx * s_ + dz * c_
def ok(x, z, r):
    if road_d(x, z) < 2.0 + r or offl(x, z) < 11.2 or not far(x, z, pp, 1.3) or max(abs(x), abs(z)) > 446: return False
    for h in HS:
        if abs(x - h[0]) + abs(z - h[1]) > 26: continue
        u, v = local(h, x, z); hw, hz = (4.7, 6.3) if h is not HS[-1] else (6.4, 18)
        if abs(u) < hw + r and -hz - r < v < hz + r: return False
        if abs(u - 1.4) < 1.6 and 0 < v < 14: return False                                       # keep the way to the front doors open
    return True
for h in HS[:-1]:                                                                                # small beds in the gaps between houses and at the back
    for _ in range(3):
        for _t in range(6):
            a = R.random() * 6.283; d = 7.5 + R.random() * 7; x, z = h[0] + math.cos(a) * d, h[1] + math.sin(a) * d
            if ok(x, z, .5) and far(x, z, put, 2.2):
                for j in range(2 if R.random() < .5 else 1):
                    q = (x + j * .95 * math.cos(a * 3), z + j * .95 * math.sin(a * 3))
                    if ok(*q, .4): put.append(q); inst['bushf' if R.random() < .55 else 'bush'].append(r3((*q, R.random() * 6.28, .7 + .45 * R.random())))
                break
for _ in range(500):                                                                             # sparse desert scrub
    x, z = R.uniform(-440, 440), R.uniform(-440, 440)
    if ok(x, z, .6) and far(x, z, put, 6): put.append((x, z)); inst['bush'].append(r3((x, z, R.random() * 6.28, .5 + .5 * R.random())))
e = bpy.data.objects.new('dmB_inst', None); ex.collection.objects.link(e); e['inst'] = json.dumps(inst, separators=(',', ':'))
# ---- materials: 512 px JPEG copies, night maps as emission
done = {}; next(n for n in mat('dmB_glow').node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = 1
def jpg(im, res):
    if im.name in done: return done[im.name]
    w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); cp = bpy.data.images.new('j_' + im.name, w, h, alpha=False); cp.colorspace_settings.name = im.colorspace_settings.name; cp.pixels.foreach_set(px)
    if w > res: cp.scale(res, res)
    p = EXT + bpy.path.clean_name(im.name.split('.')[0]) + '.jpg'; cp.filepath_raw = p; cp.file_format = 'JPEG'; cp.save(filepath=p, quality=84); cp.source = 'FILE'; cp.filepath = p; cp.reload(); done[im.name] = cp; return cp
for m in {s.material for o in ex.objects if o.type == 'MESH' for s in o.material_slots if s.material}:
    nt = m.node_tree; big = m.name in ('dmB_far', 'dmB_pane')
    for n in list(nt.nodes):
        if n.type == 'TEX_IMAGE' and n.image: n.image = jpg(n.image, 1024 if big else 512)
    if big:
        b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = jpg(bpy.data.images.load(DTEX + ('dm_far_night' if m.name == 'dmB_far' else 'dm_pane_night') + '.png'), 1024); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
        nt.links.new(uv.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
for o in ex.objects:
    if o.name.startswith('EP_'): 
        q = bpy.data.objects.get(o.name[1:]); 
        if q: q.name = 'src_' + q.name
        o.name = o.name[1:]
bpy.context.window.scene = ex
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_active_scene=True, export_yup=True, export_apply=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=16,
                          export_image_format='AUTO', export_tangents=False, export_cameras=False, export_lights=False, export_extras=True, export_materials='EXPORT')
print('EXPORT', round(os.path.getsize(OUT) / 1e6, 2), 'MB', cnt, {k: len(v) for k, v in inst.items()}, 'ground', sum(v for k, v in cnt.items() if k.startswith('dmB_g')))
