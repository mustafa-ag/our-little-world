# Downtown B, part 8.1-8.2: palms (the game's own palm, recoloured) and round planters. Spots -> cache/plants.json
import os, random
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p7_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_plants'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith(('dtB_proto_palm', 'dtB_proto_planter', 'dtB_i_palm', 'dtB_i_planter'))]
def vmat(n, rough=.6):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF'); a = nt.nodes.get('vc') or nt.nodes.new('ShaderNodeVertexColor'); a.name = 'vc'; a.layer_name = 'Color'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; m.use_backface_culling = False; return m
PM = vmat('dtB_palm', .8); PM.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .15
def recol(r, g, b, z):
    """Leaves to a deep warm green (lighter towards the tips stays), bark to a sandy brown."""
    if g > r * 1.15: l = .30 * r + .6 * g + .1 * b; return (l * .34, l * .78, l * .13)
    l = .4 * r + .6 * g; return (l * 1.15, l * .80, l * .50)
def proto(name, srcs):
    """Join source meshes, positions baked, colours remapped."""
    V, F, C, S = [], [], [], []
    for s in srcs:
        o = bpy.data.objects[s]; me = o.data; k = len(V); V += [tuple(o.matrix_world @ v.co) for v in me.vertices]; at = me.color_attributes['Color']
        for p in me.polygons:
            F.append([k + i for i in p.vertices]); S.append(p.use_smooth); zc = p.center.z; ring = 1.0
            if 'trunk' in s: ring = (1.18 if int(zc / (8 / 34 if s.endswith('_0') else 8 / 12)) % 2 else .78) * (.8 + .025 * zc)
            for li in p.loop_indices: q = at.data[li if at.domain == 'CORNER' else me.loops[li].vertex_index].color; C.append((*[min(1, v * ring) for v in recol(q[0], q[1], q[2], 0)], 1))
    return emit(name, V, F, C, S)
def emit(name, V, F, C, S):
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); me.clear_geometry(); me.from_pydata(V, [], F); me.materials.clear(); me.materials.append(PM)
    a = me.color_attributes.get('Color') or me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', [x for q in C for x in q]); me.polygons.foreach_set('use_smooth', S); me.update()
    o = bpy.data.objects.new(name, me); c.objects.link(o); o.hide_render = True; o.hide_set(True); return o
for l in range(3): proto('dtB_proto_palm' + ('', '_lod1', '_lod2')[l], ['palm_trunk_%d' % l, 'palm_crown_%d' % l])
# far palm: three-sided trunk, nine folded fronds
V, F, C = [], [], []
def tri(*p, col):
    k = len(V); V.extend(G(*q) for q in p); F.append((k, k + 1, k + 2)); C.extend([(*col, 1)] * 3)
BK, GD, GL_ = (.26, .18, .11), (.035, .16, .022), (.075, .27, .035)
for k in range(3):
    a, b = math.tau * k / 3, math.tau * (k + 1) / 3; p = [(.27 * math.cos(a), 0, .27 * math.sin(a)), (.27 * math.cos(b), 0, .27 * math.sin(b)), (.46 + .17 * math.cos(b), 8.0, .17 * math.sin(b)), (.46 + .17 * math.cos(a), 8.0, .17 * math.sin(a))]
    tri(p[0], p[2], p[1], col=BK); tri(p[0], p[3], p[2], col=BK)
for k in range(8):
    a = math.tau * k / 8 + .2; d = (math.cos(a), math.sin(a)); s = (-d[1], d[0]); up = k % 4 == 0; R_, y1, y2 = (3.1, 9.6, 8.9) if up else (3.7, 8.9, 7.3)
    A, M, T = (.48, 8.1, 0), (.48 + d[0] * R_ * .5, y1, d[1] * R_ * .5), (.48 + d[0] * R_, y2, d[1] * R_); w = .75
    Lf, Rt = (M[0] + s[0] * w, y1 - .28, M[2] + s[1] * w), (M[0] - s[0] * w, y1 - .28, M[2] - s[1] * w); tri(A, Lf, T, col=GD if k % 2 else GL_); tri(A, T, Rt, col=GL_ if k % 2 else GD)
far = emit('dtB_proto_palm_lod3', V, F, C, [False] * len(F))
# planters: a turned bowl with a rolled lip and a foot, soil inside (its greenery comes in 8.3)
FACT.update({'dtB_planter': ((.86, .74, .56), .55, 0, {}), 'dtB_soil': ((.10, .055, .03), .95, 0, {})}); MATS5 += [m for m in ('dtB_planter', 'dtB_soil') if m not in MATS5]
for l, (n, pr) in enumerate(((20, [(.50, 0), (.54, .03), (.54, .09), (.50, .13), (.66, .24), (.80, .42), (.86, .46), (.88, .50), (.86, .54), (.80, .55), (.76, .52), (.75, .46)]), (7, [(.52, 0), (.87, .54), (.76, .47)]))):
    b = B5(); b.lathe(W0, 0, 0, pr, 'dtB_planter', seg=n, mats=None); R_ = [(.755 * math.cos(math.tau * k / n), .755 * math.sin(math.tau * k / n)) for k in range(n)]; flat(b, R_, .47, 'dtB_soil'); o = b.done('dtB_proto_planter' + ('_lod1' if l else ''), c, dist=.001); o.hide_render = True; o.hide_set(True)
# ---- spots
fu = json.load(open(KIT + 'downtown_B/cache/furniture.json')); inl = land_test(); kd = shore_kd(shore_edges(), .2); FUR = [f[:2] for f in fu['lamp'] + fu['bench'] + fu['bin']]
road = [[clean_ring(r) for r in rings_of(p)] for p in DATA['roads']]; BL = [[tuple(x) for x in b['r']] for b in DATA['L']]; bb = [(min(p[0] for p in r) - 3, min(p[1] for p in r) - 3, max(p[0] for p in r) + 3, max(p[1] for p in r) + 3) for r in BL]
rails = kdtree.KDTree(len(fu['rail']) * 5); k = 0
for r in fu['rail']:
    for t in (-1.2, -.6, 0, .6, 1.2): rails.insert((r[0] + math.cos(r[2]) * t * r[3], r[1] - math.sin(r[2]) * t * r[3], 0), k); k += 1
rails.balance()
def onroad(x, z): return any(sum(inside((x, z), r) for r in p) % 2 for p in road)
def wall_d(x, z): return min([sdist((x, z), r) for r, q in zip(BL, bb) if q[0] < x < q[2] and q[1] < z < q[3]] + [3.0])
def ok(x, z, m): return inl(x, z) and kd.find((x, z, 0))[2] > m + .25 and rails.find((x, z, 0))[2] > m + .05 and min(math.dist((x, z), f) for f in FUR) > m + .4 and wall_d(x, z) > m and not onroad(x, z) and not any(onroad(x + m * math.cos(a), z + m * math.sin(a)) for a in (0, 1.57, 3.14, 4.71))
grass = [[clean_ring(r) for r in rings_of(p)] for p in DATA['grass']]
def ongrass(x, z): return any(sum(inside((x, z), r) for r in p) % 2 for p in grass)
FULL = globals().get('FULL', []); out = {'palm': [], 'planter': []}; seen = []; moved = []; lost = []; rn = random.Random(8)
for i, (x, z) in enumerate(DATA['P']):
    if any(math.dist((x, z), q) < 1.2 for q in seen): continue
    seen.append((x, z)); near = zone_d(x, z) < 330 and not ongrass(x, z); sol = None
    for m in ((.95, .4) if near else (.4,)):
        if sol: break
        for R_ in (0, .4, .8, 1.2, 1.6):
            sol = next(((x + R_ * math.cos(a), z + R_ * math.sin(a), m) for a in [k * math.pi / 8 for k in range(16 if R_ else 1)] if ok(x + R_ * math.cos(a), z + R_ * math.sin(a), m)), None)
            if sol: break
    if not sol: lost.append((i, x, z)); sol = (x, z, .4)
    if sol[:2] != (x, z): moved.append(round(math.dist(sol[:2], (x, z)), 1))
    out['palm'].append([*sol[:2], rn.uniform(0, 6.28), rn.uniform(.85, 1.18)])
    if sol[2] > .5: out['planter'].append([*sol[:2], 0.0, 1.0])
json.dump({k: [[round(q, 3) for q in v] for v in w] for k, w in out.items()}, open(KIT + 'downtown_B/cache/plants.json', 'w'))
drawn = {}
PS = {(p[0], p[1]) for p in out['planter']}
for k, w in out.items():
    for x, z, rot, s in w:
        d = 0 if any(math.dist((x, z), q) < 30 for q in FULL) else zone_d(x, z); l = ('' if d < 30 else '_lod1' if d < 70 else '_lod2' if d < 160 else '_lod3') if k == 'palm' else ('' if d < 45 else '_lod1'); o = bpy.data.objects.new('dtB_i_' + k, bpy.data.objects['dtB_proto_' + k + l].data); c.objects.link(o)
        o.location = G(x, .12 if k == 'palm' and (x, z) in PS else 0, z); o.rotation_euler = (0, 0, rot); o.scale = (s, s, s); drawn[k + l] = drawn.get(k + l, 0) + 1
bpy.context.view_layer.update(); T = {k: tris([bpy.data.objects['dtB_proto_' + k]]) for k in ('palm', 'palm_lod1', 'palm_lod2', 'palm_lod3', 'planter', 'planter_lod1')}
result = {'counts': {k: len(v) for k, v in out.items()}, 'drawn': drawn, 'proto_tris': T, 'tris': sum(T[k] * v for k, v in drawn.items()), 'moved': (len(moved), max(moved)), 'no_clear_spot': lost}
