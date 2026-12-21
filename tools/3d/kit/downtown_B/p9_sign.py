# Downtown B, phase 9.9: the gold "THE DUBAI MALL" letters above the entrance get their own material (dtB_signgold),
# so the game can light them at night without lighting every gold trim. Letters: the gold islands of dtB_entrance that lie
# wholly in the band z 15.79-17.21 (Blender), x 8.3-17.9, each less than 1.45 m tall. Idempotent.
import bpy, bmesh
o = bpy.data.objects['dtB_entrance']; me = o.data; mw = o.matrix_world
gold = bpy.data.materials['dtB_gold']
sg = bpy.data.materials.get('dtB_signgold')
if not sg:
    sg = gold.copy(); sg.name = 'dtB_signgold'
b = sg.node_tree.nodes['Principled BSDF']
b.inputs['Emission Color'].default_value = (1.0, .72, .36, 1); b.inputs['Emission Strength'].default_value = 1.0
if 'dtB_signgold' not in [s.material.name for s in o.material_slots if s.material]: me.materials.append(sg)
slots = [s.material.name if s.material else '' for s in o.material_slots]
gi, si = slots.index('dtB_gold'), slots.index('dtB_signgold')
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
seen = set(); moved = 0; letters = 0
for f in bm.faces:
    if f.index in seen or f.material_index not in (gi, si): continue
    st = [f]; seen.add(f.index); grp = []
    while st:
        g = st.pop(); grp.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen and h.material_index in (gi, si): seen.add(h.index); st.append(h)
    P = [mw @ v.co for g in grp for v in g.verts]
    z0, z1 = min(p.z for p in P), max(p.z for p in P); x0, x1 = min(p.x for p in P), max(p.x for p in P)
    if z0 > 15.79 and z1 < 17.21 and z1 - z0 < 1.45 and x0 > 8.3 and x1 < 17.9:
        letters += 1
        for g in grp: g.material_index = si; moved += 1
bm.to_mesh(me); bm.free(); me.update()
result = {'islands': letters, 'faces': moved, 'gold_left': sum(1 for p in me.polygons if p.material_index == gi)}
