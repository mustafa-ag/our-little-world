# Damac B, part 5: far townhouses. Renders each type's front, side and back flat (no shadows) into one 1024 atlas (day + night windows) and
# builds H_<t>_2: a box with a roof wearing that picture. Row = type (12 m high), columns: front 8.96 m, side 12 m, back 8.96 m, roof patch.
import os, numpy as np
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/damac_B/lib.py')).read(), L); globals().update({k: v for k, v in L.items() if not k.startswith('__')})
S = 1024; HP = 256; PXM = HP / 12; WF, WS = 8.96, 12.0; pf, ps = 191, 256; TY = 'abcd'
L3 = {'RUN': 0, '__name__': 'x'}; exec(open(KIT + 'damac_B/p3_houses.py').read(), L3); L3['PAL']['shut'] = (.05, .30, .38)
main = scene(); sc = bpy.data.scenes.new('bake'); bpy.context.window.scene = sc; cam = bpy.data.objects.new('bc', bpy.data.cameras.new('bc')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 100
w = bpy.data.worlds.new('bw'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
def emis(m, night):
    """Swap every material for flat emission: day = its own colour, night = the lit panes and lanterns only."""
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); e = nt.nodes.get('bk_e') or nt.nodes.new('ShaderNodeEmission'); e.name = 'bk_e'
    for l in list(e.inputs[0].links): nt.links.remove(l)
    lk = b.inputs['Base Color'].links
    if not night:
        if lk: nt.links.new(lk[0].from_socket, e.inputs[0])
        else: e.inputs[0].default_value = b.inputs['Base Color'].default_value
    elif m.name == 'dmB_pane':
        t = nt.nodes.new('ShaderNodeTexImage'); t.name = 'bk_n'; t.image = bpy.data.images.load(DTEX + 'dm_pane_night.png', check_existing=True); nt.links.new(nt.nodes['UV Map'].outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], e.inputs[0])
    else: e.inputs[0].default_value = (1, .7, .35, 1) if m.name == 'dmB_glow' else (0, 0, 0, 1)
    nt.links.new(e.outputs[0], out.inputs[0])
def undo(m):
    if m.name == 'dmB_glow': next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = 1
    next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .4
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); nt.links.new(b.outputs[0], out.inputs[0])
    for n in ('bk_e', 'bk_n'):
        if nt.nodes.get(n): nt.nodes.remove(nt.nodes[n])
atl = {0: np.zeros((S, S, 4), np.float32), 1: np.zeros((S, S, 4), np.float32)}; atl[0][..., 3] = atl[1][..., 3] = 1; atl[0][..., :3] = (.93, .90, .84)
bc = bpy.data.collections.new('bk'); sc.collection.children.link(bc); obs = []
for fn in ('A', 'Bt', 'Ct', 'Dt'): obs.append(L3[fn](0).obj('bk_' + fn, bc))
ms = {s.material for o in obs for s in o.material_slots}; SS = 3
for night in (0, 1):
    for m in ms:
        if night: emis(m, 1)
        else: next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = 0; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = 0    # day: lit by a plain white sky, so the picture holds colour x occlusion (soft shade under eaves, balconies and in the arches)
    for r, o in enumerate(obs):
        for q in obs: q.hide_render = q is not o
        for x0, wpx, wm, loc, rz in ((0, pf, WF, (0, -40, 6), 0), (pf, ps, WS, (40, 0, 6), math.pi / 2), (pf + ps, pf, WF, (0, 40, 6), math.pi)):
            cam.location = loc; cam.rotation_euler = (math.pi / 2, 0, rz); cam.data.ortho_scale = max(wm, 12); sc.render.resolution_x, sc.render.resolution_y = wpx * SS, HP * SS; bg.inputs[0].default_value = (0, 0, 0, 1) if night else (1, 1, 1, 1)
            p = '/tmp/dm_bk.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); a = np.empty(wpx * HP * SS * SS * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
            a = a.reshape(HP, SS, wpx, SS, 4).mean((1, 3)); atl[night][r * HP:(r + 1) * HP, x0:x0 + wpx] = a
for m in ms: undo(m)
rt = bpy.data.images.load(DTEX + 'dm_rooftile.png', check_existing=True); a = np.empty(1024 * 1024 * 4, np.float32); rt.pixels.foreach_get(a); a = a.reshape(1024, 1024, 4); a = a.reshape(256, 4, 256, 4, 4).mean((1, 3)); X0 = 2 * pf + ps + 16
atl[0][0:512, X0:X0 + 256] = np.tile(a, (2, 1, 1)); atl[0][512:768, X0:X0 + 256, :3] = (.84, .76, .66)
for nm, n in (('dm_far', 0), ('dm_far_night', 1)):
    im = bpy.data.images.new(nm, S, S, alpha=False); im.pixels.foreach_set(np.clip(atl[n], 0, 1).ravel()); im.filepath_raw = DTEX + nm + '.png'; im.file_format = 'PNG'; im.save()
bpy.context.window.scene = main; bpy.data.scenes.remove(sc)
for o in obs: bpy.data.objects.remove(o, do_unlink=True)
TILES['dmB_far'] = (DTEX + 'dm_far', 1, 1); c = coll('dm_houses', clear=False)
for o in [o for o in c.objects if o.name.endswith('_2')]: bpy.data.objects.remove(o, do_unlink=True)
X, Z, XE, ZE = 3.92, 5.40, 4.3, 5.85
def far(r, y1, kind, rise, ytop=None):
    b = B(2); m = 'dmB_far'; v = lambda y: (r + min(max(y, .03), 11.97) / 12) * HP / S; uf = lambda x: (pf / 2 + x * PXM) / S; us = lambda z: (pf + ps / 2 - z * PXM) / S; ub = lambda x: (pf + ps + pf / 2 - x * PXM) / S
    def wall(P, uvf): b.add(m, P, [list(range(len(P)))], uv=[[uvf(p) for p in P]])
    F_ = lambda p: (uf(p[0]), v(p[1])); S_ = lambda p: (us(p[2]), v(p[1])); S2 = lambda p: (us(-p[2] * -1), v(p[1])); K = lambda p: (ub(p[0]), v(p[1]))
    hw = XE; gy = lambda x: y1 + rise * (1 - abs(x) / hw); hz = ZE; gz = lambda z: y1 + rise * (1 - abs(z) / hz)
    fr = [(-X, 0, Z), (X, 0, Z), (X, y1, Z), (-X, y1, Z)] if kind != 'gz' else [(-X, 0, Z), (X, 0, Z), (X, gy(X), Z), (0, gy(0), Z), (-X, gy(X), Z)]; wall(fr, F_); wall([(-x, y, -z) for x, y, z in fr], K)
    for s_ in (1, -1):
        P = [(X, 0, Z), (X, 0, -Z), (X, y1, -Z), (X, y1, Z)] if kind != 'gx' else [(X, 0, Z), (X, 0, -Z), (X, gz(Z), -Z), (X, gz(0), 0), (X, gz(Z), Z)]; wall(P if s_ > 0 else [(-x, y, z) for x, y, z in P][::-1], S_)
    def roof(P, W, Lm): b.add(m, P, [list(range(len(P)))], uv=[[((X0 + 3 + 250 * min(1, a_ / W)) / S, (3 + 500 * min(1, q / Lm)) / S) for a_, q in W_] for W_ in [Lm_W for Lm_W in [_uv]]]) if False else None
    def rf(P, uv): b.add(m, P, [list(range(len(P)))], uv=[[((X0 + 3 + 250 * a_) / S, (3 + 500 * q) / S) for a_, q in uv]])
    if kind == 'hip':
        h = XE; y = y1 + .1; t0, t1 = (0, y + rise, ZE - h), (0, y + rise, -ZE + h); rf([(-XE, y, ZE), (XE, y, ZE), t0], [(0, 0), (1, 0), (.5, 1)]); rf([(XE, y, -ZE), (-XE, y, -ZE), t1], [(0, 0), (1, 0), (.5, 1)])
        rf([(XE, y, ZE), (XE, y, -ZE), t1, t0], [(0, 0), (1, 0), (.63, 1), (.37, 1)]); rf([(-XE, y, -ZE), (-XE, y, ZE), t0, t1], [(0, 0), (1, 0), (.63, 1), (.37, 1)])
    elif kind == 'gx': rf([(-XE, y1, ZE), (XE, y1, ZE), (XE, y1 + rise, 0), (-XE, y1 + rise, 0)], [(0, 0), (1, 0), (1, 1), (0, 1)]); rf([(XE, y1, -ZE), (-XE, y1, -ZE), (-XE, y1 + rise, 0), (XE, y1 + rise, 0)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    elif kind == 'gz': rf([(XE, y1, ZE), (XE, y1, -ZE), (0, y1 + rise, -ZE), (0, y1 + rise, ZE)], [(0, 0), (1, 0), (1, 1), (0, 1)]); rf([(-XE, y1, -ZE), (-XE, y1, ZE), (0, y1 + rise, ZE), (0, y1 + rise, -ZE)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    else:                                                                                  # terrace + roof room
        dk = [((X0 + 60 + i * 60) / S, 600 / S) for i in range(4)]; b.add(m, [(-X, y1 - .8, Z), (X, y1 - .8, Z), (X, y1 - .8, -Z), (-X, y1 - .8, -Z)], [[0, 1, 2, 3]], uv=[dk]); q = .4
        wall([(-X, y1 - .9, q), (X, y1 - .9, q), (X, ytop, q), (-X, ytop, q)], F_); wall([(X, y1 - .9, -Z), (-X, y1 - .9, -Z), (-X, ytop, -Z), (X, ytop, -Z)], K); wall([(X, y1 - .9, q), (X, y1 - .9, -Z), (X, ytop, -Z), (X, ytop, q)], S_); wall([(-X, y1 - .9, -Z), (-X, y1 - .9, q), (-X, ytop, q), (-X, ytop, -Z)], S_)
        b.add(m, [(-X, ytop - .3, q), (X, ytop - .3, q), (X, ytop - .3, -Z), (-X, ytop - .3, -Z)], [[0, 1, 2, 3]], uv=[dk])
    return b
for i, a in enumerate((('a', 6.85, 'hip', 2.35), ('b', 7.6, 'flat', 0, 10.2), ('c', 6.2, 'gz', 2.55), ('d', 6.42, 'gx', 2.1))): o = far(i, *a[1:]).obj('H_%s_2' % a[0], c, weighted=False); print('FAR', o.name, tris(o), bbox(o))
