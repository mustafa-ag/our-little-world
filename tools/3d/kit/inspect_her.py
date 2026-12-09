import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import *
OUT = sys.argv[sys.argv.index('--') + 1]
reset()
bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(OUT), 'her.glb'))
info = {'objs': [], 'bones': {}}
for o in bpy.context.scene.objects:
    info['objs'].append([o.name, o.type, [round(x, 4) for x in o.location], [round(x, 4) for x in o.scale], [round(x, 4) for x in o.rotation_euler], o.parent.name if o.parent else None])
    if o.type == 'ARMATURE':
        for b in o.data.bones:
            h = o.matrix_world @ b.head_local; t = o.matrix_world @ b.tail_local
            info['bones'][b.name] = [[round(x, 4) for x in B2G(h)], [round(x, 4) for x in B2G(t)], b.parent.name if b.parent else None, b.use_deform]
    if o.type == 'MESH':
        vs = [o.matrix_world @ v.co for v in o.data.vertices]; g = [B2G(v) for v in vs]
        info['mesh'] = dict(n=len(vs), tris=sum(len(p.vertices) - 2 for p in o.data.polygons), min=[round(min(p[i] for p in g), 3) for i in range(3)], max=[round(max(p[i] for p in g), 3) for i in range(3)], groups=len(o.vertex_groups))
        # body silhouette samples: half-width (x) and depth (z) extents at heights
        prof = []
        for k in range(0, 36):
            y0 = k * .05; sl = [p for p in g if y0 <= p[1] < y0 + .05]
            if sl: prof.append([round(y0, 2), round(min(p[0] for p in sl), 3), round(max(p[0] for p in sl), 3), round(min(p[2] for p in sl), 3), round(max(p[2] for p in sl), 3)])
        info['prof'] = prof
info['actions'] = [a.name for a in bpy.data.actions]
json.dump(info, open(os.path.join(OUT, 'her_bones.json'), 'w'))
print('BONES', len(info['bones']), info['objs'], info.get('mesh'))
