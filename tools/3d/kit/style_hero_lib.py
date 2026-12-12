# Shared helpers for the Cartoon heroes (style_juju_fn.py, style_moomoo_fn.py, style_tiger_fn.py).
# Everything is authored in GAME coordinates (x = her left, y up, z forward); kitlib's G2B/B2G convert.
# Colour/PBR convention (same as the people kit): COLOR_0 = colour, uv0 = (slot/16, rough) with slot 8 = fixed colour.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
if KIT not in sys.path: sys.path.insert(0, KIT)
import importlib, kitlib
importlib.reload(kitlib)
from kitlib import Buf, buf_object, lathe_y, lathe_x, raw_object, evaluated, kill, mesh_data, decimate, sstep, lerp, srgb, B2G, G2B

FIX = 8 / 16
def scene(name):
    sc = bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
    if bpy.context.window: bpy.context.window.scene = sc
    kitlib.link = lambda o: (sc.collection.objects.link(o), o)[1]
    return sc
def clear(sc, pred=lambda o: True):
    for o in list(sc.objects):
        if not pred(o): continue
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        try:
            if d is not None and d.users == 0:
                if isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
                elif isinstance(d, bpy.types.Armature): bpy.data.armatures.remove(d)
        except Exception: pass

# ---------- closed primitives ----------
def ellipsoid(c, r, seg=16, rings=10, q=None):
    prof = [(max(.0004, math.sin(math.pi * i / rings)), -math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    v, f = lathe_y(prof, seg, cap_top=True, cap_bot=True); out = []
    for p in v:
        w = Vector((p[0] * r[0], p[1] * r[1], p[2] * r[2]))
        if q is not None: w = q @ w
        out.append(tuple(w + Vector(c)))
    return out, f
def capsule(a, b, ra, rb, seg=14, sx=1., sz=1.):
    a = Vector(a); b = Vector(b); d = b - a; L = max(d.length, 1e-5); n = 4; prof = []
    for i in range(n + 1):
        t = -math.pi / 2 + math.pi / 2 * i / n; prof.append((max(.0004, ra * math.cos(t)), ra * math.sin(t)))
    for i in range(n + 1):
        t = math.pi / 2 * i / n; prof.append((max(.0004, rb * math.cos(t)), L + rb * math.sin(t)))
    v, f = lathe_y(prof, seg, cap_top=True, cap_bot=True); q = Vector((0, 1, 0)).rotation_difference(d.normalized())
    return [tuple(a + q @ Vector((p[0] * sx, p[1], p[2] * sz))) for p in v], f
def chain(pts, r0, r1, seg=10, rf=None, side=None, wide=1., thin=1.):
    """a closed tube through pts (a lock of hair, a tail, a strap): radius r0 -> r1, rounded ends.
    side: a direction the section is widened along (wide), squashed across (thin) -> flat ribbons of hair"""
    pts = [Vector(p) for p in pts]; n = len(pts); v = []; f = []
    up = Vector((0, 1, 0))
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if side is not None:
            sv = Vector(side) - d * d.dot(Vector(side)); a = sv.normalized() if sv.length > 1e-4 else d.cross(up).normalized()
        else: a = d.cross(up if abs(d.dot(up)) < .95 else Vector((1, 0, 0))).normalized()
        b = d.cross(a).normalized()
        t = i / (n - 1); r = lerp(r0, r1, t) * (rf(t) if rf else 1.)
        for k in range(seg):
            th = math.tau * k / seg; v.append(tuple(p + a * math.cos(th) * r * wide + b * math.sin(th) * r * thin))
    for i in range(n - 1):
        for k in range(seg): a_ = i * seg + k; b_ = i * seg + (k + 1) % seg; f.append((a_, b_, b_ + seg, a_ + seg))
    # end caps pulled to a point (rounded)
    for end, i0, sgn in ((0, 0, -1), (1, n - 1, 1)):
        d = (pts[min(i0 + 1, n - 1)] - pts[max(i0 - 1, 0)]).normalized(); ci = len(v); v.append(tuple(pts[i0] + d * sgn * lerp(r0, r1, end) * .7))
        for k in range(seg):
            a_ = i0 * seg + k; b_ = i0 * seg + (k + 1) % seg; f.append((a_, b_, ci) if end == 0 else (b_, a_, ci))
    return v, orient_tube(v, f, pts, seg)
def orient_tube(v, f, pts, seg):
    out = []
    for ff in f:
        i = min(ff[0] // seg, len(pts) - 1); P = [Vector(v[k]) for k in ff]
        n = (P[1] - P[0]).cross(P[2] - P[0]); m = sum(P, Vector()) / len(P)
        out.append(ff if n.dot(m - pts[i]) > 0 else tuple(reversed(ff)))
    return out
def loft(rings, seg=24, cx=0., wave=None):
    """rings: (y, rx, rzF, rzB[, zc]) bottom->top; elliptical sections, closed"""
    v = []; f = []; n = seg
    for j, r in enumerate(rings):
        y, rx, zf, zb = r[:4]; zc = r[4] if len(r) > 4 else 0.
        for i in range(n):
            a = math.tau * i / n; s, c = math.sin(a), math.cos(a); k = wave(j, a) if wave else 1.
            v.append((cx + rx * s * k, y, zc + (zf if c > 0 else zb) * c * k))
    for j in range(len(rings) - 1):
        for i in range(n): a = j * n + i; b = j * n + (i + 1) % n; f.append((a, b, b + n, a + n))
    f.append(tuple((len(rings) - 1) * n + i for i in range(n))); f.append(tuple(reversed(range(n))))
    return v, f
def torus(c, R, r, seg=20, rs=8, axis=(0, 1, 0), sx=1., sz=1.):
    v = []; f = []
    for i in range(seg):
        a = math.tau * i / seg
        for j in range(rs):
            b = math.tau * j / rs; rr = R + r * math.cos(b); v.append(Vector((rr * math.sin(a) * sx, r * math.sin(b), rr * math.cos(a) * sz)))
    for i in range(seg):
        for j in range(rs):
            a = i * rs + j; b = ((i + 1) % seg) * rs + j; c2 = ((i + 1) % seg) * rs + (j + 1) % rs; d = i * rs + (j + 1) % rs
            ctr = Vector((R * math.sin(math.tau * i / seg) * sx, 0, R * math.cos(math.tau * i / seg) * sz))
            q = (a, d, c2, b); P = [v[k] for k in q]; n = (P[1] - P[0]).cross(P[3] - P[0])
            f.append(q if n.dot(sum(P, Vector()) / 4 - ctr) > 0 else tuple(reversed(q)))
    q = Vector((0, 1, 0)).rotation_difference(Vector(axis).normalized())
    return [tuple(Vector(c) + q @ p) for p in v], f
def join(prims):
    v = []; f = []
    for pv, pf in prims:
        o = len(v); v += list(pv); f += [tuple(i + o for i in ff) for ff in pf]
    return v, f
def orient(v, f, c):
    vote = 0; c = Vector(c)
    for ff in f:
        a, b, d = Vector(v[ff[0]]), Vector(v[ff[1]]), Vector(v[ff[2]]); m = sum((Vector(v[i]) for i in ff), Vector()) / len(ff)
        vote += 1 if (b - a).cross(d - a).dot(m - c) > 0 else -1
    return f if vote >= 0 else [tuple(reversed(x)) for x in f]

def solid(prims, voxel=.006, smooth=2, cut=None, floor=True):
    v, f = join(prims); o = raw_object('hr_tmp', v, f)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.adaptivity = 0.
    if smooth:
        s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = smooth
    e = evaluated(o, 'hr_sol'); kill(o)
    if cut:
        cv, cf = join(cut); co = raw_object('hr_cut', cv, cf); cm = co.modifiers.new('r', 'REMESH'); cm.mode = 'VOXEL'; cm.voxel_size = voxel; cm.adaptivity = 0.
        ce = evaluated(co, 'hr_cutE'); kill(co)
        b = e.modifiers.new('b', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = ce; b.solver = 'EXACT'
        e2 = evaluated(e, 'hr_sol2'); kill(e, ce); e = e2
        s = e.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = 1; e2 = evaluated(e, 'hr_sol3'); kill(e); e = e2
    bm = bmesh.new(); bm.from_mesh(e.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    if floor:
        for vv in bm.verts:
            if vv.co.z < .004: vv.co.z = .004
    bm.to_mesh(e.data); bm.free()
    return e
def cut_hem(v, f, y, pred=None, below=True):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in v]
    for ff in f:
        try: bm.faces.new([vs[i] for i in ff])
        except ValueError: pass
    bm.verts.ensure_lookup_table()
    if pred is None: geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    else:
        fs = [fa for fa in bm.faces if pred(fa.calc_center_median())]; es = {e for fa in fs for e in fa.edges}; vv = {x for fa in fs for x in fa.verts}
        geom = list(vv) + list(es) + fs
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, y, 0), plane_no=(0, -1 if below else 1, 0), clear_outer=True, clear_inner=False)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update(); out = ([tuple(x.co) for x in bm.verts], [tuple(x.index for x in fa.verts) for fa in bm.faces]); bm.free(); return out
def finish(e, tris):
    e = decimate(e, tris); v, f, _ = mesh_data(e); kill(e); return v, f

# ---------- rig ----------
def load_rig(sc, path, name, prefix):
    """import the game's own skeleton (rest pose = bind pose), drop its meshes and clips; returns (armature, joints in game coords)"""
    acts = set(bpy.data.actions); before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in sc.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE')
    for o in new:
        if o.type != 'ARMATURE': bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions):
        if a not in acts: bpy.data.actions.remove(a)
    arm.animation_data_clear(); arm.name = name
    J = {}
    for b in arm.data.bones:
        J[b.name[len(prefix):] if b.name.startswith(prefix) else b.name] = Vector(B2G(arm.matrix_world @ b.head_local))
        if any(k in b.name for k in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb', '_End', 'headfront')): b.use_deform = False
    return arm, J
def joints_of(arm, prefix):
    J = {}
    for b in arm.data.bones: J[b.name[len(prefix):] if b.name.startswith(prefix) else b.name] = Vector(B2G(arm.matrix_world @ b.head_local))
    return J

def manual_weights(o, arm, fn, prefix):
    names = set()
    for v in o.data.vertices:
        for n, w in fn(B2G(v.co)): names.add(n)
    for n in names: o.vertex_groups.new(name=prefix + n)
    for v in o.data.vertices:
        for n, w in fn(B2G(v.co)):
            if w > 1e-4: o.vertex_groups[prefix + n].add([v.index], w, 'REPLACE')
def auto_weights(sc, objs, arm):
    for o in sc.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    bad = [o for o in objs if not any(len(v.groups) for v in o.data.vertices)]
    good = [o for o in objs if o not in bad]
    for dst in bad:  # bone heat failed: copy from the nearest weighted vertex of the other parts
        pts = []
        for o in good:
            gn = {g.index: g.name for g in o.vertex_groups}
            for v in o.data.vertices: pts.append((o.matrix_world @ v.co, [(gn[g.group], g.weight) for g in v.groups]))
        kd = KDTree(len(pts))
        for i, (c, _) in enumerate(pts): kd.insert(c, i)
        kd.balance()
        for v in dst.data.vertices:
            c, i, d = kd.find(dst.matrix_world @ v.co)
            for gname, w in pts[i][1]:
                vg = dst.vertex_groups.get(gname) or dst.vertex_groups.new(name=gname); vg.add([v.index], w, 'REPLACE')
    return [o.name for o in bad]

def part(sc, name, v, f, col, slot=FIX, rough=.5, sharp=60.):
    b = Buf().add(v, f, col, slot, rough); o = buf_object(name, b, sharp=sharp); o.name = name; return o
def part_buf(name, B, sharp=60.):
    o = buf_object(name, B, sharp=sharp); o.name = name; return o

def export_hero(sc, objs, arm, path, joined_name, draco=True):
    """parent to the armature, join into one skinned mesh (one draw call), export with Draco"""
    for o in sc.objects: o.select_set(False)
    for o in objs:
        if not any(m.type == 'ARMATURE' for m in o.modifiers):
            m = o.modifiers.new('arm', 'ARMATURE'); m.object = arm
        o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted()
        o.select_set(True)
    mat = bpy.data.materials.get('HeroKit') or bpy.data.materials.new('HeroKit')
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(mat)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active; j.name = joined_name
    for o in sc.objects: o.select_set(False)
    j.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    kw = dict(filepath=path, export_format='GLB', use_selection=True, use_active_scene=True, export_yup=True, export_vertex_color='ACTIVE',
              export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_materials='EXPORT', export_extras=False,
              export_normals=True, export_tangents=False, export_animations=False, export_skins=True)
    if draco: kw.update(export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=14,
                        export_draco_normal_quantization=10, export_draco_texcoord_quantization=10, export_draco_color_quantization=10)
    bpy.ops.export_scene.gltf(**kw)
    return j, sum(len(p.vertices) - 2 for p in j.data.polygons), os.path.getsize(path)

def preview(sc, objs, shots, out, size=(1200, 1200)):
    """render vertex-coloured copies (the game's colours) from a few cameras"""
    vm = bpy.data.materials.get('hr_vcol') or bpy.data.materials.new('hr_vcol'); vm.use_nodes = True; nt = vm.node_tree; b = nt.nodes.get('Principled BSDF')
    a = nt.nodes.get('hr_attr') or nt.nodes.new('ShaderNodeVertexColor'); a.name = 'hr_attr'; a.layer_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .68
    try: b.inputs['Coat Weight'].default_value = 0.; b.inputs['Specular IOR Level'].default_value = .35
    except Exception: pass
    for o in objs: o.data.materials.clear(); o.data.materials.append(vm)
    def ensure(n, kind):
        o = bpy.data.objects.get(n)
        if o is None: o = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN') if kind == 'sun' else bpy.data.cameras.new(n))
        if o.name not in sc.objects: sc.collection.objects.link(o)
        return o
    sun = ensure('hr_sun_' + sc.name, 'sun'); sun.data.energy = 4.2; sun.data.color = (1, .94, .84); sun.data.angle = math.radians(10); sun.rotation_euler = (math.radians(55), 0, math.radians(-25))
    fill = ensure('hr_fill_' + sc.name, 'sun'); fill.data.energy = 1.2; fill.data.color = (.75, .85, 1); fill.rotation_euler = (math.radians(60), 0, math.radians(150))
    cam = ensure('hr_cam_' + sc.name, 'cam'); sc.camera = cam
    w = bpy.data.worlds.get('hr_world') or bpy.data.worlds.new('hr_world'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .72, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
    sc.render.engine = 'BLENDER_EEVEE'
    for k, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('taa_render_samples', 48), ('use_fast_gi', True)):
        try: setattr(sc.eevee, k, val)
        except Exception: pass
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.use_compositing = False
    done = []
    for name, loc, tgt, lens in shots:
        cam.location = Vector(G2B(loc)); cam.rotation_euler = (Vector(G2B(tgt)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        sc.render.filepath = os.path.join(out, name); bpy.ops.render.render(write_still=True, scene=sc.name); done.append(name)
    return done
