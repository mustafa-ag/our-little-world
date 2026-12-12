# Style test B (the Cartoon look in the game): the same Kite Beach with soft 3D shading (no flat cel bands), thin outlines only on
# characters, subtle surface texture (sand ripples, wood grain, wavy shiny water), ambient occlusion, a warm sun with a
# sky-blue fill, punchy colour grading and a little bloom. Runs style_kitebeach.py first (without its renders).
import bpy, os, math
from mathutils import Vector
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
g = {'__name__': '__style__', 'NO_RENDER': True}
g.update(globals().get('PASS', {}))
exec(compile(open(os.path.join(KIT, 'style_kitebeach.py')).read(), 'style_kitebeach.py', 'exec'), g)
sc = bpy.data.scenes['style_kitebeach']
col = sc.collection

def lin(rgb):
    return tuple(((v / 255) ** 2.2) for v in rgb) + (1,)

def principled(m, color, rough=.55, sheen=.0, bump=None, spec=.4, coat=0.0):
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = color
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
        b.inputs['Sheen Tint'].default_value = (1, 1, 1, 1)
    if bump:
        kind, scale, strength = bump
        tc = N('ShaderNodeTexCoord')
        if kind == 'wave':
            tx = N('ShaderNodeTexWave'); tx.inputs['Scale'].default_value = scale; tx.inputs['Distortion'].default_value = 4
        else:
            tx = N('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = scale; tx.inputs['Detail'].default_value = 4
        L(tc.outputs['Object'], tx.inputs['Vector'])
        bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength
        L(tx.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
        # a slight colour variation too, so big surfaces aren't flat
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = .12
        mx.inputs[6].default_value = color
        L(tx.outputs['Fac'], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
    L(b.outputs[0], out.inputs[0])

done = set()
for o in col.objects:
    if o.type != 'MESH':
        continue
    # outlines: keep a thin one on Tiger only
    is_tiger = any(m and m.name.startswith('st_tg_') for m in o.data.materials)
    for md in list(o.modifiers):
        if md.name == 'ink':
            if is_tiger:
                md.thickness = .006
            else:
                o.modifiers.remove(md)
    for m in o.data.materials:
        if not m or m.name in done or not m.name.startswith('st_') or m.name == 'st_ink':
            continue
        done.add(m.name)
        col_ = tuple(m.diffuse_color)
        k = m.name[3:]
        if k in ('sand', 'sandD'):  # warmer, richer sand (the first version was too pale under the game's grade)
            col_ = lin((240, 190, 116)) if k == 'sand' else lin((222, 158, 92))
            m.diffuse_color = col_
            principled(m, col_, .9, bump=('noise', 6, .25), spec=.2)
        elif k in ('trunk', 'trunkD', 'wood'):
            principled(m, col_, .7, bump=('wave', 8, .35))
        elif k == 'sea':
            principled(m, lin((30, 140, 230)), .08, bump=('noise', .25, .35), spec=.8)
        elif k in ('glass', 'tower'):
            principled(m, col_, .15 if k == 'glass' else .35, spec=.7)
        elif k.startswith('tg_'):
            principled(m, col_, .75, sheen=.6)
        elif k in ('leaf', 'leafD'):
            principled(m, col_, .45, sheen=.2, coat=.2)
        elif k in ('shallow', 'foam'):
            continue
        else:
            principled(m, col_, .35, coat=.3)

# light: a warm sun, the sky as soft fill, ambient occlusion, punchy grading
sun = bpy.data.objects['sun']
sun.data.energy = 4.2; sun.data.color = (1, .93, .82); sun.data.angle = math.radians(3)
bg = sc.world.node_tree.nodes.get('Background'); bg.inputs[1].default_value = 1.35
for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('gtao_distance', 1.5), ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('use_fast_gi', True)):
    try:
        setattr(sc.eevee, attr, val)
    except Exception:
        pass
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = .45
# a little bloom through the compositor, if this version allows it
try:
    ng = bpy.data.node_groups.get('olw_bloom') or bpy.data.node_groups.new('olw_bloom', 'CompositorNodeTree')
    ng.nodes.clear()
    if not ng.interface.items_tree:
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new('CompositorNodeRLayers'); gl = ng.nodes.new('CompositorNodeGlare'); out = ng.nodes.new('NodeGroupOutput')
    try:
        gl.glare_type = 'BLOOM'
    except Exception:
        gl.glare_type = 'FOG_GLOW'
    ng.links.new(rl.outputs['Image'], gl.inputs['Image']); ng.links.new(gl.outputs['Image'], out.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True
except Exception as e:
    print('no bloom', e)

if globals().get('EXPORT'):
    # game export: plain colours (the exporter can't carry procedural textures), everything but the camera and the sun
    for m in bpy.data.materials:
        if not m.name.startswith('st_') or not m.use_nodes:
            continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b:
            for l in list(b.inputs['Base Color'].links) + list(b.inputs['Normal'].links):
                m.node_tree.links.remove(l)
            b.inputs['Base Color'].default_value = m.diffuse_color
    bpy.ops.object.select_all(action='DESELECT')
    for o in col.objects:
        o.select_set(o.type in ('MESH', 'EMPTY'))
    bpy.ops.export_scene.gltf(filepath=EXPORT, export_format='GLB', use_selection=True, use_active_scene=True, export_apply=True, export_yup=True, export_animations=False)
    result = {'export': EXPORT, 'bytes': os.path.getsize(EXPORT), 'tris': sum(len(o.data.polygons) for o in col.objects if o.type == 'MESH')}
else:
    cam = sc.camera
    def shot(name, loc, target):
        cam.location = Vector(loc)
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(KIT, 'preview', name)
        bpy.ops.render.render(write_still=True)
    shot('style_beach_fn_1.png', (3.5, -9.5, 2.6), (1.0, 10, 3.2))
    shot('style_beach_fn_2.png', (-22, -14, 9), (2, 14, 2))
    result = {'ok': True, 'vt': sc.view_settings.view_transform, 'look': sc.view_settings.look}
