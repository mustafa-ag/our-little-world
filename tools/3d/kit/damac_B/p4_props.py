# Damac B, part 4: repeated props. Downtown B prototypes (palm, bush, bushf, lamp, bench) appended from blend/downtown_v027.blend and
# repainted into our two prop materials (dmB_paint vertex colours, dmB_glow), plus a parasol with a sun bed and a bougainvillea bush.
# Collection dm_props: P_<kind>_<lod>, all at the origin.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/damac_B/lib.py')).read(), L); globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dm_props'); P = 'dmB_paint'
want = ['palm', 'palm_lod1', 'palm_lod2', 'palm_lod3', 'bush', 'bush_lod1', 'bush_lod2', 'bushf', 'bushf_lod1', 'bushf_lod2', 'lamp', 'lamp_lod1', 'bench', 'bench_lod1']
with bpy.data.libraries.load(BLEND + 'downtown_v027.blend', link=False) as (src, dst): dst.objects = ['dtB_proto_' + w for w in want if 'dtB_proto_' + w in src.objects]
def base_col(m):
    if m.name.startswith('dtB_wood'): return (.42, .20, .08)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); return tuple(b.inputs['Base Color'].default_value)[:3]
for o in dst.objects:
    n = o.name[len('dtB_proto_'):].split('.')[0]; k, l = (n.split('_lod') + ['0'])[:2]; me = o.data.copy(); q = bpy.data.objects.new('P_%s_%s' % (k, l), me); me.name = q.name; c.objects.link(q)
    ms = [s for s in me.materials]
    if not (len(ms) == 1 and ms[0].name.startswith('dtB_palm')):
        cols = [base_col(m) for m in ms]; glow = [('glow' in m.name) for m in ms]; mi = [p.material_index for p in me.polygons]
        ca = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER') if 'Color' not in me.color_attributes else me.color_attributes['Color']; dat = [0] * (len(me.loops) * 4)
        for p in me.polygons:
            for i in p.loop_indices: dat[i * 4:i * 4 + 4] = [*cols[p.material_index], 1]
        ca.data.foreach_set('color', dat); me.materials.clear(); me.materials.append(mat(P)); me.materials.append(mat('dmB_glow')); me.polygons.foreach_set('material_index', [1 if glow[i] else 0 for i in mi])
        if not any(glow): me.materials.pop(index=1)
    else: me.materials.clear(); me.materials.append(mat('dmB_leaf'))
    print('PROP', q.name, tris(q), [m.name for m in me.materials], bbox(q))
    bpy.data.objects.remove(o, do_unlink=True)


def parasol(lod):
    b = B(lod, 4); n = 8; seg = 16 if lod == 0 else 8; R0 = 1.62
    b.lathe(P, [(.26, 0), (.28, .05), (.20, .09), (.05, .12), (.035, .14), (.035, 2.72), (.05, 2.76), (.0, 2.90)] if lod == 0 else [(.24, 0), (.24, .08), (.03, .10), (.03, 2.8)], (0, 0, 0), 8 if lod == 0 else 4, cols=['stone'] * 3 + ['woodl'] * 5, top=False)
    prof = [(.05, 2.74), (.70, 2.56), (1.25, 2.34), (R0, 2.12)] if lod == 0 else [(.05, 2.74), (R0, 2.12)]                                                       # canopy: ribs droop between, scalloped valance
    V = []; F_ = []; cc = []
    for r, y in prof: V += [(r * (1 if k % 2 == 0 or lod else .965) * math.cos(2 * math.pi * k / seg), y - (0 if k % 2 == 0 or lod else .035 * r / R0), -r * (1 if k % 2 == 0 or lod else .965) * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    m = len(prof)
    for i in range(m - 1):
        for k in range(seg): F_.append([i * seg + (k + 1) % seg, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + (k + 1) % seg]); cc.append('teal' if (k * n // seg) % 2 == 0 else 'cream')
    e = (m - 1) * seg; V += [(V[e + k][0] * 1.005, V[e + k][1] - (.13 if k % 2 == 0 else .20), V[e + k][2] * 1.005) for k in range(seg)]
    for k in range(seg): F_.append([e + (k + 1) % seg, e + k, m * seg + k, m * seg + (k + 1) % seg]); cc.append('cream' if (k * n // seg) % 2 == 0 else 'teal')
    b.add(P, V, F_, cols=cc)
    if lod == 0:
        for k in range(8): a = 2 * math.pi * k / 8; b.tube(P, [(.04 * math.cos(a), 2.30, -.04 * math.sin(a)), (.80 * math.cos(a), 2.50, -.80 * math.sin(a))], .012, 3, 'woodl')
    for sx in (-1,):                                                                       # sun bed: slatted frame, raised back, cushion and rolled towel
        x0, x1 = -1.15, -.45; 
        for x in (x0 + .05, x1 - .05):
            for z in (-.95, .80): b.box(P, x - .035, 0, z - .035, x + .035, .28, z + .035, .01, 'woodl')
        b.box(P, x0, .26, -1.05, x1, .33, .95, .02, 'woodl', bottom=True); b.box(P, x0 + .04, .33, -1.0, x1 - .04, .43, .35, .04, 'cream')
        q = [(.33, .33), (.95, .80), (.90, .87), (.30, .43)] if False else [(.35, .33), (.92, .76), (.86, .84), (.32, .43)]
        V = [(x0 + .04, y, z) for z, y in q] + [(x1 - .04, y, z) for z, y in q]; b.add(P, V, [[0, 1, 2, 3], [7, 6, 5, 4], [3, 2, 6, 7], [1, 0, 4, 5], [2, 1, 5, 6]], 'cream'); b.add(P, [(x0 + .04 + .22, .345 + .005 + .09, -.98), (x0 + .04 + .36, .44, -.98), (x0 + .40, .44, .33), (x0 + .26, .44, .33)], [[0, 1, 2, 3][::-1]], 'teal')
        if lod == 0: b.tube(P, [(x0 + .10, .90, .80), (x1 - .10, .90, .80)], .075, 8, 'teal')
    b.box(P, .35, 0, -.35, .85, .04, .15, .015, 'woodl') if False else b.lathe(P, [(.05, 0), (.04, .40), (.24, .42), (.24, .46)] if lod == 0 else [(.2, 0), (.2, .46)], (.65, 0, .1), 10 if lod == 0 else 5, 'woodl')
    if lod == 0: b.lathe(P, [(.035, 0), (.05, .13)], (.60, .46, .05), 7, 'lemon'); b.lathe(P, [(.035, 0), (.05, .13)], (.73, .46, .16), 7, 'red')
    return b
def boug(lod):
    b = B(lod, 9)
    for x, y, z, r in ((0, .15, 0, .72), (-.55, .05, .25, .50), (.5, .05, .35, .52), (.35, .05, -.5, .52), (-.4, .05, -.5, .50), (.05, .68, .05, .55)): b.tuft((x, y, z), r, r * 1.2, 'pink', leaves=34, nb=6)
    return b
for k, fn in (('parasol', parasol), ('boug', boug)):
    for lod in (0, 1): o = fn(lod).obj('P_%s_%d' % (k, lod), c); print('PROP', o.name, tris(o), bbox(o))
