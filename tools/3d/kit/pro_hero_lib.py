# Shared helpers for the "pro" heroes (style_jujupro.py, style_moomoopro.py): stylized-realistic Juju and Moomoo
# restyled from her.glb and the Avaturn GLB, on the same skeletons. Blender coords (z up) here.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
R = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d')
KIT = R + '/kit'
OUT = KIT + '/heroes/pro'
os.makedirs(OUT, exist_ok=True)

def scene(name):
    sc = bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
    if bpy.context.window: bpy.context.window.scene = sc
    return sc

def wipe(sc, pred=lambda o: True):
    for o in list(sc.objects):
        if pred(o): bpy.data.objects.remove(o, do_unlink=True)

def import_glb(sc, path):
    acts = set(bpy.data.actions); before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    for a in list(bpy.data.actions):
        if a not in acts: bpy.data.actions.remove(a)
    new = [o for o in sc.objects if o not in before]
    for o in new:
        if o.type == 'ARMATURE': o.animation_data_clear()
    return new

def ensure(sc, n, kind):
    o = bpy.data.objects.get(n)
    if o is None:
        o = bpy.data.objects.new(n, bpy.data.lights.new(n, kind) if kind in ('SUN', 'AREA', 'POINT') else bpy.data.cameras.new(n))
    if o.name not in sc.objects: sc.collection.objects.link(o)
    return o

def studio(sc, size=(900, 1200), bg=(.62, .74, .95)):
    sun = ensure(sc, 'pro_sun_' + sc.name, 'SUN'); sun.data.energy = 4.0; sun.data.color = (1, .93, .82); sun.data.angle = math.radians(8)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    fill = ensure(sc, 'pro_fill_' + sc.name, 'SUN'); fill.data.energy = 1.0; fill.data.color = (.7, .82, 1); fill.rotation_euler = (math.radians(70), 0, math.radians(140))
    rim = ensure(sc, 'pro_rim_' + sc.name, 'SUN'); rim.data.energy = 3.0; rim.data.color = (1, .95, .9); rim.rotation_euler = (math.radians(100), 0, math.radians(200))
    cam = ensure(sc, 'pro_cam_' + sc.name, 'CAM'); sc.camera = cam
    w = bpy.data.worlds.get('pro_world') or bpy.data.worlds.new('pro_world'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*bg, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    sc.render.engine = 'BLENDER_EEVEE'
    for k, val in (('use_raytracing', True), ('use_shadows', True), ('taa_render_samples', 32), ('use_fast_gi', True)):
        try: setattr(sc.eevee, k, val)
        except Exception: pass
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100; sc.render.use_compositing = False
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
    return cam

def shoot(sc, shots, out, size=(900, 1200)):
    """shots: (name, cam location, target, lens) in Blender coords"""
    cam = studio(sc, size); done = []
    for name, loc, tgt, lens in shots:
        cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        cam.data.clip_start = .02
        sc.render.filepath = os.path.join(out, name); bpy.ops.render.render(write_still=True, scene=sc.name); done.append(name)
    return done

def std_shots(hz, prefix):
    """front / 3/4 portrait and full body for a figure facing -y (Blender), head at height hz"""
    return [(prefix + '_face', (0, -.95, hz + .03), (0, 0, hz - .01), 75),
            (prefix + '_34', (-.62, -.72, hz + .06), (0, 0, hz - .02), 75),
            (prefix + '_full', (-1.2, -3.6, 1.05), (0, 0, .86), 50),
            (prefix + '_back', (.3, 2.2, 1.4), (0, 0, 1.1), 50)]

# ---------------- mesh utilities (Blender coords) ----------------
import numpy as np
def verts(o):
    n = len(o.data.vertices); co = np.empty(n * 3, 'f'); o.data.vertices.foreach_get('co', co); return co.reshape(-1, 3)
def set_verts(o, co):
    o.data.vertices.foreach_set('co', np.asarray(co, 'f').ravel()); o.data.update()
def normals(o):
    n = len(o.data.vertices); no = np.empty(n * 3, 'f'); o.data.vertices.foreach_get('normal', no); return no.reshape(-1, 3)
def weights(o, names):
    """summed weight of the named vertex groups per vertex"""
    idx = {o.vertex_groups[n].index for n in names if n in o.vertex_groups}; w = np.zeros(len(o.data.vertices), 'f')
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in idx: w[v.index] += g.weight
    return w
def scale_region(o, w, pivot, s):
    co = verts(o); p = np.array(pivot, 'f'); co = co + (s - 1.) * (co - p) * w[:, None]; set_verts(o, co)
def raw(sc, name, v, f):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v], [], [tuple(x) for x in f]); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def evaluated(o, name):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e)
    n = bpy.data.objects.new(name, me); o.users_collection[0].objects.link(n); n.matrix_world = o.matrix_world.copy(); return n
def kill(*objs):
    for o in objs:
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0 and isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
def remesh(o, voxel, smooth=1, tris=None, name=None):
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.adaptivity = 0.
    if smooth:
        s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = smooth
    e = evaluated(o, name or o.name + '_r'); kill(o)
    if tris: e = decimate(e, tris)
    return e
def decimate(o, tris):
    t = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if t <= tris: return o
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / t; m.use_collapse_triangulate = True
    e = evaluated(o, o.name + '_d'); kill(o); return e
def ellipsoid(c, r, seg=12, rings=8, R=None):
    v = []; f = []
    for j in range(rings + 1):
        th = math.pi * j / rings
        for i in range(seg):
            ph = math.tau * i / seg; p = Vector((r[0] * math.sin(th) * math.cos(ph), r[1] * math.sin(th) * math.sin(ph), r[2] * math.cos(th)))
            if R is not None: p = R @ p
            v.append(tuple(Vector(c) + p))
    for j in range(rings):
        for i in range(seg):
            a = j * seg + i; b = j * seg + (i + 1) % seg; f.append((a, a + seg, b + seg, b))
    return v, f
def tube(pts, radii, seg=8, flat=1., side=None):
    """closed tube through pts (list of Vector) with per-point radius; flat squashes the section across 'side'"""
    n = len(pts); v = []; f = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = Vector(side) if side is not None else (Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0)))
        a = (ref - d * d.dot(ref)); a = a.normalized() if a.length > 1e-6 else d.orthogonal().normalized(); b = d.cross(a).normalized()
        for k in range(seg):
            t = math.tau * k / seg; v.append(tuple(p + a * math.cos(t) * radii[i] * flat + b * math.sin(t) * radii[i]))
    for i in range(n - 1):
        for k in range(seg): a_ = i * seg + k; b_ = i * seg + (k + 1) % seg; f.append((a_, b_, b_ + seg, a_ + seg))
    c0 = len(v); v.append(tuple(pts[0] - (pts[1] - pts[0]).normalized() * radii[0] * .5)); c1 = len(v); v.append(tuple(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1] * .5))
    for k in range(seg):
        f.append((c0, (k + 1) % seg, k)); f.append((c1, (n - 1) * seg + k, (n - 1) * seg + (k + 1) % seg))
    return v, f
def join(prims):
    v = []; f = []
    for pv, pf in prims:
        o = len(v); v += list(pv); f += [tuple(i + o for i in ff) for ff in pf]
    return v, f
def bind(o, arm, weights_fn=None):
    """parent to the armature with an Armature modifier"""
    o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted()
    if not any(m.type == 'ARMATURE' for m in o.modifiers):
        m = o.modifiers.new('arm', 'ARMATURE'); m.object = arm
def set_weights(o, wmap):
    """wmap: list per vertex of [(group, w)]"""
    for v_i, lst in enumerate(wmap):
        for g, w in lst:
            vg = o.vertex_groups.get(g) or o.vertex_groups.new(name=g); vg.add([v_i], w, 'REPLACE')
def copy_weights_nearest(dst, src, filt=None):
    """per vertex of dst: weights of the nearest vertex of src"""
    from mathutils.kdtree import KDTree
    sv = verts(src); kd = KDTree(len(sv))
    for i, p in enumerate(sv):
        if filt is None or filt(p): kd.insert(p, i)
    kd.balance(); gn = {g.index: g.name for g in src.vertex_groups}; out = []
    for p in verts(dst):
        _, i, _ = kd.find(p); out.append([(gn[g.group], g.weight) for g in src.data.vertices[i].groups])
    set_weights(dst, out)
def base_image(o):
    nt = o.data.materials[0].node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    n = b.inputs['Base Color'].links[0].from_node
    while n.type != 'TEX_IMAGE': n = n.inputs[0].links[0].from_node
    return n.image

# ---------------- atlas UVs ----------------
def uv_islands(me, uvname):
    """face islands (lists of polygon indices) connected through shared UV edges"""
    uv = me.uv_layers[uvname].data; par = list(range(len(me.polygons)))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    ed = {}
    for p in me.polygons:
        li = list(p.loop_indices); vs = list(p.vertices)
        for k in range(len(vs)):
            a, b = vs[k], vs[(k + 1) % len(vs)]; ua = tuple(round(x, 5) for x in uv[li[k]].uv); ub = tuple(round(x, 5) for x in uv[li[(k + 1) % len(vs)]].uv)
            key = (min(a, b), max(a, b)); val = (ua, ub) if a < b else (ub, ua)
            if key in ed:
                q, qv = ed[key]
                if qv == val: par[find(p.index)] = find(q)
            else: ed[key] = (p.index, val)
    isl = {}
    for p in me.polygons: isl.setdefault(find(p.index), []).append(p.index)
    return list(isl.values())
def tri_area(a, b, c): return .5 * abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]))
def normalize_density(o, uvname, factor_fn, small=3e-4):
    """scale every UV island so its texel density is factor_fn(island centre in 3D) (relative units)"""
    me = o.data; uv = me.uv_layers[uvname].data; co = [v.co for v in me.vertices]
    for isl in uv_islands(me, uvname):
        a3 = 0.; a2 = 0.; c = Vector()
        for pi in isl:
            p = me.polygons[pi]; a3 += p.area; c += p.center * p.area; li = list(p.loop_indices)
            for k in range(1, len(li) - 1): a2 += tri_area(uv[li[0]].uv, uv[li[k]].uv, uv[li[k + 1]].uv)
        if a3 <= 1e-9 or a2 <= 1e-12: continue
        c /= a3; s = math.sqrt(a3 / a2) * factor_fn(c) * (.4 if a3 < small else 1.)
        lis = [li for pi in isl for li in me.polygons[pi].loop_indices]
        m = Vector((sum(uv[l].uv[0] for l in lis) / len(lis), sum(uv[l].uv[1] for l in lis) / len(lis)))
        for l in lis: uv[l].uv = (uv[l].uv - m) * s + m
def pack(o, uvname, margin=.004, select=None):
    me = o.data; me.uv_layers.active = me.uv_layers[uvname]
    for p in me.polygons: p.select = True if select is None else bool(select[p.index])
    for ob in bpy.context.view_layer.objects: ob.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    win = bpy.context.window; area = next((a for a in win.screen.areas if a.type == 'VIEW_3D'), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.context.scene.tool_settings.use_uv_select_sync = True
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=margin, shape_method='CONCAVE')
        bpy.ops.object.mode_set(mode='OBJECT')
def smart_uv(o, uvname, angle=60.):
    me = o.data
    if uvname not in me.uv_layers: me.uv_layers.new(name=uvname)
    me.uv_layers.active = me.uv_layers[uvname]
    for ob in bpy.context.view_layer.objects: ob.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    win = bpy.context.window; area = next((a for a in win.screen.areas if a.type == 'VIEW_3D'), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=.003, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')

# ---------------- baking maps for the painter ----------------
def bake_maps(sc, o, size, prefix, kinds=('col', 'pos', 'nrm', 'part', 'aux', 'ao'), ao_samples=24, margin=6):
    """o: joined mesh, active UV 'atlas'; materials: one per part, each with a node 'src' (colour socket) built by the caller.
    Writes <prefix>_<kind>.npy (float16, HxWx4, rows bottom-up as Blender stores them)."""
    me = o.data; me.uv_layers.active = me.uv_layers['atlas']
    arm = o.parent if o.parent and o.parent.type == 'ARMATURE' else None
    if arm: arm.data.pose_position = 'REST'
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = False
    try:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
        for d in p.devices: d.use = True
        sc.cycles.device = 'GPU'
    except Exception: pass
    img = bpy.data.images.get(prefix + '_bake')
    if img is None or tuple(img.size) != (size, size): 
        if img: bpy.data.images.remove(img)
        img = bpy.data.images.new(prefix + '_bake', size, size, alpha=True, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    for ob in bpy.context.view_layer.objects: ob.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    out = {}
    for kind in kinds:
        for mi, m in enumerate(me.materials):
            nt = m.node_tree; N = nt.nodes
            for n in [n for n in N if n.name.startswith('bk_')]: N.remove(n)
            outn = next(n for n in N if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
            t = N.new('ShaderNodeTexImage'); t.name = 'bk_img'; t.image = img; N.active = t; t.select = True
            em = N.new('ShaderNodeEmission'); em.name = 'bk_em'; geo = N.new('ShaderNodeNewGeometry'); geo.name = 'bk_geo'
            if kind == 'col': nt.links.new(N['src'].outputs[0], em.inputs[0])
            elif kind == 'pos': nt.links.new(geo.outputs['Position'], em.inputs[0])
            elif kind == 'nrm': nt.links.new(geo.outputs['Normal'], em.inputs[0])
            elif kind == 'part':
                rgb = N.new('ShaderNodeRGB'); rgb.name = 'bk_rgb'; rgb.outputs[0].default_value = ((mi + .5) / 16, 1, 0, 1); nt.links.new(rgb.outputs[0], em.inputs[0])
            elif kind == 'aux':
                at = N.new('ShaderNodeAttribute'); at.name = 'bk_attr'; at.attribute_name = 'aux'; nt.links.new(at.outputs['Color'], em.inputs[0])
            if kind != 'ao':
                if 'bk_keep' not in N:
                    k = N.new('ShaderNodeValue'); k.name = 'bk_keep'
                m['bk_prev'] = outn.inputs[0].links[0].from_node.name if outn.inputs[0].links else ''
                nt.links.new(em.outputs[0], outn.inputs[0])
        if kind == 'ao':
            sc.cycles.samples = ao_samples
            bpy.ops.object.bake(type='AO', margin=margin, use_clear=True)
            sc.cycles.samples = 1
        else:
            bpy.ops.object.bake(type='EMIT', margin=margin, use_clear=True)
        a = np.empty(size * size * 4, 'f'); img.pixels.foreach_get(a)
        np.save(prefix + '_' + kind + '.npy', a.reshape(size, size, 4).astype(np.float32 if kind == 'pos' else np.float16)); out[kind] = True
        for m in me.materials:  # restore the surface link
            nt = m.node_tree; N = nt.nodes; outn = next(n for n in N if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
            prev = m.get('bk_prev', '')
            if prev and prev in N: nt.links.new(N[prev].outputs[0], outn.inputs[0])
    if arm: arm.data.pose_position = 'POSE'
    sc.render.engine = 'BLENDER_EEVEE'
    return out
def hidden_by(o, bvhs, ndir=16, reach=.6):
    """per vertex: True if every ray into the hemisphere around its normal hits one of bvhs (covered by clothes)"""
    co = verts(o); no = normals(o); hid = np.zeros(len(co), bool)
    rng = np.random.default_rng(3); D = rng.normal(size=(ndir * 3, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
    for i in range(len(co)):
        p = Vector(co[i]); n = Vector(no[i]); ok = True; cnt = 0
        for d in D:
            d = Vector(d)
            if d.dot(n) < .25: continue
            cnt += 1
            if not any(t.ray_cast(p + n * .0015, d, reach)[0] is not None for t in bvhs): ok = False; break
            if cnt >= ndir: break
        hid[i] = ok and cnt > 0
    return hid

# ---------------- preview + export with the painted atlas ----------------
def atlas_material(name, img_path, rough=.58):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); t = N.new('ShaderNodeTexImage'); u = N.new('ShaderNodeUVMap'); u.uv_map = 'atlas'
    ca = N.new('ShaderNodeVertexColor'); ca.layer_name = 'hcol'; mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1.
    img = bpy.data.images.get(os.path.basename(img_path))
    if img: img.filepath = img_path; img.reload()
    else: img = bpy.data.images.load(img_path)
    t.image = img; nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], mu.inputs[6]); nt.links.new(ca.outputs[0], mu.inputs[7])
    nt.links.new(mu.outputs[2], b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs['Roughness'].default_value = rough
    try: b.inputs['Specular IOR Level'].default_value = .4; b.inputs['Subsurface Weight'].default_value = 0.
    except Exception: pass
    return m
def export_glb(sc, o, arm, path, img_path, draco=True):
    """a copy of o with only the atlas UV + hcol colours and the textured material, exported with its armature"""
    c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c); c.name = o.name + '_exp'
    me = c.data
    for u in [u for u in me.uv_layers if u.name != 'atlas']: me.uv_layers.remove(u)
    for a in [a for a in me.color_attributes if a.name != 'hcol']: me.color_attributes.remove(a)
    m = bpy.data.materials.get(o.name + '_glb') or bpy.data.materials.new(o.name + '_glb'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); t = N.new('ShaderNodeTexImage')
    img = bpy.data.images.load(img_path, check_existing=False); img.name = os.path.basename(path).replace('.glb', ''); t.image = img
    nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(b.outputs[0], out.inputs[0]); b.inputs['Roughness'].default_value = .6
    me.materials.clear(); me.materials.append(m)
    mw = c.matrix_world.copy(); c.parent = None; me.transform(mw); c.matrix_world = Matrix.Identity(4)   # vertices in world space, no node transform
    c.parent = arm; c.matrix_parent_inverse = arm.matrix_world.inverted()
    if not any(md.type == 'ARMATURE' for md in c.modifiers):
        md = c.modifiers.new('arm', 'ARMATURE'); md.object = arm
    for ob in bpy.context.view_layer.objects: ob.select_set(False)
    c.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    kw = dict(filepath=path, export_format='GLB', use_selection=True, use_active_scene=True, export_yup=True, export_vertex_color='ACTIVE',
              export_all_vertex_colors=False, export_materials='EXPORT', export_extras=False, export_normals=True, export_tangents=False,
              export_animations=False, export_skins=True, export_image_format='JPEG', export_jpeg_quality=88)
    if draco: kw.update(export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=14,
                        export_draco_normal_quantization=10, export_draco_texcoord_quantization=12, export_draco_color_quantization=10)
    me.color_attributes.active_color = me.color_attributes['hcol']
    try: bpy.ops.export_scene.gltf(**kw)
    except TypeError:
        kw.pop('export_jpeg_quality', None); bpy.ops.export_scene.gltf(**kw)
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    kill(c); bpy.data.images.remove(img)
    return tris, os.path.getsize(path)

# ---------------- heroic proportions: longer legs (the rig's rest changes; the game drives a copy of this rig) ----------------
def lengthen_legs(sc, arm, meshes, k, pre=''):
    """thighs and shins k times longer (not thicker), the hips raised so the feet stay on the ground; applied to the meshes
    and made the new rest pose of arm. Returns the raise d (m)."""
    B = arm.data.bones
    up = B[pre + 'LeftUpLeg']; lg = B[pre + 'LeftLeg']; ft = B[pre + 'LeftFoot']
    Lu = (lg.head_local - up.head_local).length; Ll = (ft.head_local - lg.head_local).length
    W = lambda b: arm.matrix_world @ b.head_local
    d = (k - 1) * (abs(W(lg).z - W(up).z) + abs(W(ft).z - W(lg).z))
    for n in [b.name for b in B]:
        if any(n == pre + s + p for s in ('Left', 'Right') for p in ('Leg', 'Foot')): B[n].inherit_scale = 'NONE'
    for ob in bpy.context.view_layer.objects: ob.select_set(False)
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    hp = arm.pose.bones[pre + 'Hips']; hp.rotation_mode = 'QUATERNION'
    upv = arm.matrix_world.to_3x3().inverted() @ Vector((0, 0, d))
    hp.location = (arm.data.bones[pre + 'Hips'].matrix_local.to_3x3().inverted() @ upv); bpy.context.view_layer.update()
    for s in ('Left', 'Right'):
        for p in ('UpLeg', 'Leg'):
            arm.pose.bones[pre + s + p].scale = (1, k, 1)
        bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in meshes:
        for m in list(o.modifiers):
            if m.type == 'ARMATURE':
                with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.context.view_layer.objects.active = arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    for n in [b.name for b in arm.data.bones]: arm.data.bones[n].inherit_scale = 'FULL'
    for o in meshes:
        md = o.modifiers.new('arm', 'ARMATURE'); md.object = arm
    return d

def ribbon(pts, widths, thick, sides, seg=6):
    """a flattened hair clump through pts: wide along sides[i] (the scalp/back tangent), thin across; rounded tip"""
    n = len(pts); v = []; f = []; uvs = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        a = sides[i] - d * d.dot(sides[i]); a = a.normalized() if a.length > 1e-6 else d.orthogonal().normalized(); b = d.cross(a).normalized()
        for k in range(seg):
            t = math.tau * k / seg; c, s_ = math.cos(t), math.sin(t)
            # a lens-shaped section with a soft ridge on the outside
            v.append(tuple(p + a * c * widths[i] + b * s_ * thick[i] * (1.15 if s_ > 0 else .8))); uvs.append((k / seg, i / (n - 1)))
    for i in range(n - 1):
        for k in range(seg): a_ = i * seg + k; b_ = i * seg + (k + 1) % seg; f.append((a_, b_, b_ + seg, a_ + seg))
    tip = len(v); v.append(tuple(pts[-1] + (pts[-1] - pts[-2]).normalized() * thick[-1])); uvs.append((.5, 1.))
    for k in range(seg): f.append(((n - 1) * seg + k, (n - 1) * seg + (k + 1) % seg, tip))
    root = len(v); v.append(tuple(pts[0])); uvs.append((.5, 0.))
    for k in range(seg): f.append(((k + 1) % seg, k, root))
    return v, f, uvs

def set_uv_from_verts(o, name, uvs):
    """per-vertex (u around, v along) -> loop UVs; faces that wrap round the tube get u+1 so islands don't smear"""
    me = o.data; lay = me.uv_layers.get(name) or me.uv_layers.new(name=name)
    for p in me.polygons:
        us = [uvs[v][0] for v in p.vertices]; wrap = max(us) - min(us) > .5
        for li, v in zip(p.loop_indices, p.vertices):
            u, w = uvs[v]; lay.data[li].uv = ((u + 1. if (wrap and u < .5) else u), w)

def white_hcol(o):
    me = o.data; ca = me.color_attributes.get('hcol')
    if ca is None:
        ca = me.color_attributes.new('hcol', 'BYTE_COLOR', 'POINT'); ca.data.foreach_set('color', np.ones(len(ca.data) * 4, 'f'))
    me.color_attributes.active_color = ca
