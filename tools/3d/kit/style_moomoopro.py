# "Pro" Moomoo (target look: stylized-realistic, painted): restyled from his Avaturn avatar (kit/heroes/avaturn_moomoo_idle.glb)
# on the same 52-joint skeleton. Scene "style_moomoopro" only. Phases (PHASE):
#   'g' geometry: import, heroic proportions (head/hands/feet a little larger), sculpted curly hair mass, beard relief,
#       hidden body faces removed, one joined skinned mesh 'mmp' with UV layers 'src' (source textures) + 'atlas'.
#   'b' bake: maps for the painter (colour from the sources, position, normal, AO, part id) -> heroes/pro/mm_*.npy
#   'x' export: atlas image (heroes/pro/mm_atlas.jpg, painted outside Blender by paint_heroes.py) -> EXPORT glb (Draco)
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
if KIT not in sys.path: sys.path.insert(0, KIT)
import importlib, pro_hero_lib as L
importlib.reload(L)
PHASE = globals().get('PHASE', 'g')
sc = L.scene('style_moomoopro')
res = {}

def J(arm, n): return arm.matrix_world @ arm.data.bones[n].head_local

if 'g' in PHASE:
    L.wipe(sc, lambda o: o.type in ('MESH', 'ARMATURE'))
    new = L.import_glb(sc, KIT + '/heroes/avaturn_moomoo_idle.glb')
    arm = next(o for o in new if o.type == 'ARMATURE'); arm.name = 'mmp_rig'
    parts = {}
    for o in new:
        if o.type != 'MESH': continue
        k = o.name.split('.')[0].replace('avaturn_', '')
        if k.startswith('hair'): hair_src = parts.setdefault('hairsrc', []).append(o); continue
        o.name = 'mmp_' + k; parts[k] = o
    body, look, shoes = parts['body'], parts['look_0'], parts['shoes_0']
    # --- heroic build: legs 8% longer (rig rest changes; the game drives this rig from his clips), about 8 heads tall
    DLEG = L.lengthen_legs(sc, arm, [body, look, shoes] + parts['hairsrc'], 1.08)
    res['dleg'] = DLEG
    import json; json.dump({'dleg': DLEG}, open(L.OUT + '/mm_meta.json', 'w'))
    # --- heroic proportions: head, hands and feet a little larger (vertices only; the skeleton is untouched)
    HEAD = J(arm, 'Head'); piv = Vector((0, HEAD.y + .005, HEAD.z - .045))
    for o in (body,):
        L.scale_region(o, np.clip(L.weights(o, ['Head']), 0, 1), piv, 1.0)
    # broader shoulders, a narrower waist (shirt, body and jeans together so they stay matched)
    SP2 = J(arm, 'Spine2'); NKj = J(arm, 'Neck'); HPj = J(arm, 'Hips')
    for o in (body, look):
        co = L.verts(o); z = co[:, 2]
        wS = np.clip((z - (SP2.z - .06)) / .1, 0, 1) * np.clip((NKj.z + .02 - z) / .05, 0, 1) * (np.abs(co[:, 0]) < .24)
        co[:, 0] *= 1 + .05 * wS
        wW = np.exp(-((z - (HPj.z + .1)) / .09) ** 2) * (np.abs(co[:, 0]) < .2)
        co[:, 0] *= 1 - .06 * wW; co[:, 1] = HPj.y + (co[:, 1] - HPj.y) * (1 - .04 * wW)
        L.set_verts(o, co)
    for S in ('Left', 'Right'):
        hb = [b.name for b in arm.data.bones if b.name.startswith(S + 'Hand')]
        for o in (body, look):
            L.scale_region(o, np.clip(L.weights(o, hb), 0, 1), J(arm, S + 'Hand'), 1.08)
        F = J(arm, S + 'Foot')
        for o in (shoes, body, look):
            w = np.clip(L.weights(o, [S + 'Foot', S + 'ToeBase']), 0, 1)
            if o is look: w = w * 0  # the jeans hems stay
            L.scale_region(o, w, Vector((F.x, F.y - .03, 0.)), 1.06)
    # --- hidden body faces (under the shirt, jeans, shoes) go: fewer triangles, more atlas room for the face
    cover = [look, shoes]; bv = []
    for c in cover:
        cv = L.verts(c); bv.append(BVHTree.FromPolygons([Vector(x) for x in cv], [tuple(p.vertices) for p in c.data.polygons]))
    hid = L.hidden_by(body, bv)
    bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    dead = [f for f in bm.faces if all(hid[v.index] for v in f.verts)]
    # keep a ring of margin: only delete faces whose neighbours are hidden as well
    dead_set = set(dead); keep = set()
    for f in dead:
        for e in f.edges:
            for g in e.link_faces:
                if g not in dead_set: keep.add(f)
    dead = [f for f in dead if f not in keep]
    bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(body.data); bm.free(); body.data.update()
    res['body_faces_cut'] = len(dead)
    # --- lighter hands and shoes (they were the densest parts)
    md = look.modifiers.new('dec', 'DECIMATE'); md.ratio = .85; md.use_symmetry = True; md.symmetry_axis = 'X'
    with bpy.context.temp_override(object=look, active_object=look): bpy.ops.object.modifier_apply(modifier='dec')
    md = shoes.modifiers.new('dec', 'DECIMATE'); md.ratio = .6; md.use_symmetry = True; md.symmetry_axis = 'X'
    with bpy.context.temp_override(object=shoes, active_object=shoes): bpy.ops.object.modifier_apply(modifier='dec')
    # --- simplify the face geometry a little: cleaner planes, no scan bumps (eyes, lids and lips kept)
    Hd0 = J(arm, 'Head'); co = L.verts(body)
    eyes = [Vector((.0404, -.0765, 1.7376 - 1.6406)) + Hd0, Vector((-.0343, -.0778, 1.7376 - 1.6406)) + Hd0]
    bmf = bmesh.new(); bmf.from_mesh(body.data); bmf.verts.ensure_lookup_table()
    sel = [v for v in bmf.verts if v.co.z > Hd0.z - .09 and not v.is_boundary and min((v.co - e).length for e in eyes) > .02]
    for _ in range(2):
        upd = {v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in sel}
        for v, c_ in upd.items(): v.co = v.co * .7 + c_ * .3
    bmf.to_mesh(body.data); bmf.free(); body.data.update()
    # --- beard relief: lift the skin where his (photo) beard is, so the goatee reads as a sculpted shape
    tex = L.base_image(body)
    W, H = tex.size; px = np.empty(W * H * 4, 'f'); tex.pixels.foreach_get(px); px = px.reshape(H, W, 4)
    uvl = body.data.uv_layers[0].data; vuv = np.zeros((len(body.data.vertices), 2), 'f')
    for p in body.data.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): vuv[vi] = uvl[li].uv
    xy = (vuv * [W - 1, H - 1]).astype(int).clip(0, W - 1); c = px[xy[:, 1], xy[:, 0], :3]; lum = c.mean(1)
    co = L.verts(body); no = L.normals(body)
    Hd = J(arm, 'Head')
    rel = co - np.array(Hd)
    # lower face, front: chin + moustache band (mouth at about Head.z + .02 after scaling)
    face = (rel[:, 1] < -.04) & (rel[:, 2] < .045) & (rel[:, 2] > -.075) & (np.abs(rel[:, 0]) < .055)
    m = face & (lum < .30)
    # smooth the mask over the mesh
    bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    mk = m.astype('f')
    for it in range(3):
        nm = mk.copy()
        for v in bm.verts:
            if not face[v.index]: continue
            nb = [e.other_vert(v).index for e in v.link_edges]; nm[v.index] = .5 * mk[v.index] + .5 * np.mean(mk[nb])
        mk = nm
    bm.free()
    co = co + no * (mk[:, None] * .005); L.set_verts(body, co)
    res['beard_verts'] = int(m.sum())
    # --- sculpted curly hair: a base mass that hugs the scalp + ~170 tight curls, unioned by a voxel remesh
    hs = parts['hairsrc']; hv = []; hf = []
    for o in hs:
        o2 = L.verts(o); k = len(hv); hv += [Vector(x) for x in o2]; hf += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
    hb = BVHTree.FromPolygons(hv, hf)
    co = L.verts(body); no = L.normals(body)
    scalp = []
    for i in range(len(co)):
        p = Vector(co[i]); r = p - Hd
        if r.z < -.01: continue
        loc, nrm, idx, d = hb.find_nearest(p)
        if d is not None and d < .022 and r.z > .035 and not (r.y < -.045 and r.z < .155) and not (r.y < .0 and abs(r.x) > .06 and r.z < .11): scalp.append(i)
    random.seed(7)
    # ONE sculpted hair mass: thick and rounded on top, tapering to nothing at the sides, back and hairline (a fade),
    # with curl clumps bumped into the top; then a voxel remesh (one clean volume) and a light decimate
    sco = [Vector(co[i]) for i in scalp]; sno = [Vector(no[i]) for i in scalp]
    bmz = bmesh.new(); bmz.from_mesh(body.data); bmz.verts.ensure_lookup_table(); sset = set(scalp)
    edge = [bmz.verts[i].co.copy() for i in scalp if any(e.other_vert(bmz.verts[i]).index not in sset for e in bmz.verts[i].link_edges)]; bmz.free()
    ek = KDTree(len(edge))
    for k_, p_ in enumerate(edge): ek.insert(p_, k_)
    ek.balance()
    def thick(p):
        r = p - Hd; top = max(0., min(1., (r.z - .05) / .08)); front = max(0., min(1., (-r.y - .0) / .08))
        _, _, de = ek.find(p); fade = max(0., min(1., de / .03)); fade = fade * fade * (3 - 2 * fade)
        return (.0025 + .022 * top * (.8 + .2 * front) + .004 * front * top) * fade
    prims = []
    for i in range(0, len(sco), 2):
        p = sco[i]; n = sno[i]; t = thick(p)
        prims.append(L.ellipsoid(p + n * (t * .5 - .002), (t * .62 + .006,) * 3, 8, 6))
    # curl clumps on the top: rounded lumps that read as sculpted curl clusters
    chosen = []; order = list(range(len(sco))); random.shuffle(order)
    for i in order:
        p = sco[i]; r = p - Hd
        if r.z < .07: continue
        if all((p - sco[j]).length > .021 for j in chosen): chosen.append(i)
    for i in chosen:
        p = sco[i]; n = sno[i]; t = thick(p)
        if t < .006: continue
        c = p + n * (t * .95)
        prims.append(L.ellipsoid(c, (.0115, .0115, .0095), 10, 7))
        # a small coil groove: a second, offset lump gives each clump a curl twist
        u = n.orthogonal().normalized(); ang = random.uniform(0, math.tau); w = n.cross(u)
        prims.append(L.ellipsoid(c + (u * math.cos(ang) + w * math.sin(ang)) * .007 + n * .002, (.0075, .0075, .0065), 8, 6))
    v, f = L.join(prims)
    ho = L.raw(sc, 'mmp_hair_raw', v, f)
    ho = L.remesh(ho, .0024, 1, 5200, 'mmp_hair')
    for p in ho.data.polygons: p.use_smooth = True
    L.smart_uv(ho, 'UVMap', 70)
    ca = ho.data.color_attributes.new('aux', 'FLOAT_COLOR', 'POINT')
    for v_ in ho.data.vertices: ca.data[v_.index].color = (.5, .5, .5, 1.)
    res['curls'] = len(chosen); res['scalp'] = len(scalp)
    for o in hs: L.kill(o)
    ho.vertex_groups.new(name='Head').add(list(range(len(ho.data.vertices))), 1., 'REPLACE')
    L.bind(ho, arm)
    for p in ho.data.polygons: p.use_smooth = True
    res['tris'] = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in sc.objects if o.type == 'MESH'}
    res['total'] = sum(res['tris'].values())
if 'j' in PHASE:
    # one skinned mesh, four materials (skin, cloth, shoe, hair) whose node 'src' gives the source colour; UV 'atlas'
    arm = sc.objects['mmp_rig']; Hd = J(arm, 'Head'); Nk = J(arm, 'Neck')
    body = sc.objects['mmp_body']; look = sc.objects['mmp_look_0']; shoes = sc.objects['mmp_shoes_0']; hair = next(o for o in sc.objects if o.name.startswith('mmp_hair'))
    hair.name = 'mmp_hairm'
    def srcmat(o, name):
        m = o.data.materials[0].copy(); m.name = name; nt = m.node_tree; N = nt.nodes
        img = L.base_image(o); t = N.new('ShaderNodeTexImage'); t.image = img; t.name = 'src'; u = N.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; nt.links.new(u.outputs[0], t.inputs[0])
        o.data.materials.clear(); o.data.materials.append(m)
    for o, n in ((body, 'mmp_skin'), (look, 'mmp_cloth'), (shoes, 'mmp_shoe')):
        old = bpy.data.materials.get(n)
        if old: bpy.data.materials.remove(old)
        srcmat(o, n)
    m = bpy.data.materials.get('mmp_hair') or bpy.data.materials.new('mmp_hair'); m.use_nodes = True; N = m.node_tree.nodes
    if 'src' not in N:
        r = N.new('ShaderNodeRGB'); r.name = 'src'; r.outputs[0].default_value = (.012, .009, .008, 1)
    hair.data.materials.clear(); hair.data.materials.append(m)
    for o in (body, look, shoes, hair):
        if 'atlas' not in o.data.uv_layers:
            a = o.data.uv_layers.new(name='atlas')
        src = o.data.uv_layers['UVMap'].data; dst = o.data.uv_layers['atlas'].data
        for i in range(len(src)): dst[i].uv = src[i].uv
    face = lambda c: 3.6 if (c.z > Hd.z - .07 and c.y < Hd.y - .02) else (1.5 if c.z > Nk.z else 1.)
    L.normalize_density(body, 'atlas', lambda c: face(c) if c.z > Nk.z - .05 else (1.15 if abs(c.x) > .6 else .8))
    L.normalize_density(look, 'atlas', lambda c: .95)
    L.normalize_density(hair, 'atlas', lambda c: .55, small=0)
    L.normalize_density(shoes, 'atlas', lambda c: .7)
    for ob in sc.objects: ob.select_set(False)
    for o in (body, look, shoes, hair): o.select_set(True)
    bpy.context.view_layer.objects.active = body
    with bpy.context.temp_override(active_object=body, object=body, selected_objects=[body, look, shoes, hair], selected_editable_objects=[body, look, shoes, hair]):
        bpy.ops.object.join()
    body.name = 'mmp'
    L.pack(body, 'atlas', .003)
    body.data.uv_layers['UVMap'].active_render = True; body.data.uv_layers.active = body.data.uv_layers['atlas']
    res['joined'] = sum(len(p.vertices) - 2 for p in body.data.polygons); res['mats'] = [m.name for m in body.data.materials]
if 'b' in PHASE:
    o = sc.objects['mmp']
    res['bake'] = L.bake_maps(sc, o, globals().get('SIZE', 1024), L.OUT + '/mm', kinds=tuple(globals().get('KINDS', ('col', 'pos', 'nrm', 'part', 'aux', 'ao'))))
if 'v' in PHASE:
    # hair colour, painted per vertex: near-black brown curls, warmer tips, a painted sheen on the tops of the curls
    o = sc.objects['mmp']; me = o.data
    ca = me.color_attributes.get('hcol') or me.color_attributes.new('hcol', 'BYTE_COLOR', 'POINT')
    aux = me.color_attributes['aux']; n = len(me.vertices)
    hv = np.zeros(n, bool)
    for p in me.polygons:
        if p.material_index == 3: hv[list(p.vertices)] = True
    A = np.empty(n * 4, 'f'); aux.data.foreach_get('color', A); A = A.reshape(n, 4)
    No = L.normals(o); Lg = np.array([.25, -.45, .86]); Lg /= np.linalg.norm(Lg)
    def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    base = hx('#0a0807'); tip = hx('#1c1613'); hl = hx('#4f433c')
    t = np.clip(A[:, 1], 0, 1); tone = A[:, 0]
    c = base[None] * (1 - t[:, None]) + tip[None] * t[:, None]
    c = c * (.85 + .3 * tone[:, None])
    nl = No @ Lg
    s = np.clip((nl - .55) / .3, 0, 1) * np.clip((t - .35) / .4, 0, 1)
    c = c * (1 - s[:, None] * .8) + hl[None] * s[:, None] * .8
    c = c * (.55 + .45 * np.clip(t, 0, 1))[:, None] * 1.25    # deep in the curls: darker (painted occlusion)
    col = np.ones((n, 4), 'f'); col[hv, :3] = c[hv]   # byte colours are sRGB-encoded by Blender from linear floats
    col[hv, :3] = lin(np.clip(col[hv, :3], 0, 1))
    ca.data.foreach_set('color', col.ravel()); me.color_attributes.active_color = ca
    res['hair_verts'] = int(hv.sum())
if 'P' in PHASE:
    o = sc.objects['mmp']; L.white_hcol(o); img = globals().get('ATLAS', L.OUT + '/mm_atlas.png')
    m = L.atlas_material('mmp_preview', img)
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0
if 'x' in PHASE:
    o = sc.objects['mmp']; arm = sc.objects['mmp_rig']
    res['export'] = L.export_glb(sc, o, arm, EXPORT, globals().get('ATLAS', L.OUT + '/mm_atlas.jpg'))
if 'S' in PHASE:
    d = L.OUT + '/look'; arm = sc.objects['mmp_rig']; Hd = J(arm, 'Head')
    res['shots'] = L.shoot(sc, L.std_shots(Hd.z + .07, globals().get('TAG', 'mmp')), d, (700, 900))
result = res
