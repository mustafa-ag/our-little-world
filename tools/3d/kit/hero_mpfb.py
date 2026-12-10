# Mama on a MakeHuman (MPFB) base: realistic body, skin, hair; then our own outfit on top.
# Run: blender -b --python hero_mpfb.py -- <outdir> <stage> [args]
import bpy, sys, os, json, math, traceback
ARGS = sys.argv[sys.argv.index('--') + 1:]; OUT = ARGS[0]; STAGE = ARGS[1] if len(ARGS) > 1 else 'probe'
def mpfb():
    import addon_utils
    try: bpy.ops.preferences.addon_enable(module='bl_ext.blender_org.mpfb')
    except Exception as e: print('enable', e)
    from bl_ext.blender_org.mpfb.services.humanservice import HumanService
    from bl_ext.blender_org.mpfb.services.targetservice import TargetService
    from bl_ext.blender_org.mpfb.services.assetservice import AssetService
    return HumanService, TargetService, AssetService
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
MACRO = dict(gender=.0, age=.58, muscle=.36, weight=.40, height=.46, proportions=.72, cupsize=.46, firmness=.55)
RACE = dict(asian=.15, caucasian=.75, african=.10)
def make_human(HS, TS):
    md = TS.get_default_macro_info_dict(); print('MACRO_DEFAULT', json.dumps(md))
    for k, v in MACRO.items():
        if k in md: md[k] = v
    md['race'] = dict(RACE)
    bm = HS.create_human(scale=.1, macro_detail_dict=md); return bm
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def equip(HS, AS, bm, sub, name, atype, **kw):
    p = AS.find_asset_absolute_path(name, sub)
    if not p or not os.path.exists(p): print('WARN2 missing asset', sub, name); return None
    before = set(bpy.data.objects); HS.add_mhclo_asset(p, bm, asset_type=atype, **kw); new = [o for o in bpy.data.objects if o not in before]; print('INFO2 equipped', sub, name, [o.name for o in new]); return new[0] if new else None
def dress_head(HS, AS, bm, skin, hair=None, brows='eyebrow001/eyebrow001.mhclo', lashes='eyelashes01/eyelashes01.mhclo', rig=False, eyes_mat='MAKESKIN'):
    sp = AS.find_asset_absolute_path(skin, 'skins'); HS.set_character_skin(sp, bm, skin_type='ENHANCED_SSS'); kw = dict(set_up_rigging=rig, interpolate_weights=rig, import_subrig=False, import_weights=rig, subdiv_levels=1)
    parts = dict(eyes=equip(HS, AS, bm, 'eyes', 'high-poly/high-poly.mhclo', 'Eyes', material_type=eyes_mat, **kw), brows=equip(HS, AS, bm, 'eyebrows', brows, 'Eyebrows', **kw),
                 lashes=equip(HS, AS, bm, 'eyelashes', lashes, 'Eyelashes', **kw), teeth=equip(HS, AS, bm, 'teeth', 'teeth_base/teeth_base.mhclo', 'Teeth', **kw))
    if hair: parts['hair'] = equip(HS, AS, bm, 'hair', hair, 'Hair', **kw)
    bpy.context.view_layer.objects.active = bm
    for p in bm.data.polygons: p.use_smooth = True
    s = bm.modifiers.new('Subdiv', 'SUBSURF'); s.levels = 1; s.render_levels = 2
    return parts
JUJU = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'her_bones.json')))['bones']
def jv(n):
    from mathutils import Vector
    p = JUJU['mixamorig:' + n][0]; return Vector((p[0], -p[2], p[1]))                         # game -> Blender
def aim_child(n):
    if n == 'Hips': return 'Spine'
    if n == 'Spine': return 'Spine1'
    if n == 'Spine1': return 'Spine2'
    if n == 'Spine2': return 'Neck'
    if n == 'Neck': return 'Head'
    for s in ('Left', 'Right'):
        t = {s + 'Shoulder': s + 'Arm', s + 'Arm': s + 'ForeArm', s + 'ForeArm': s + 'Hand', s + 'Hand': s + 'HandMiddle1', s + 'UpLeg': s + 'Leg', s + 'Leg': s + 'Foot', s + 'Foot': s + 'ToeBase', s + 'ToeBase': s + 'Toe_End'}
        if n in t: return t[n]
        for f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'):
            for k in (1, 2, 3):
                if n == '%sHand%s%d' % (s, f, k): return '%sHand%s%d' % (s, f, k + 1)
    return None
def fit_rig_to_juju(arm):
    """Pose the MakeHuman rig so every joint sits where the game skeleton has it (direction + length per bone)."""
    from mathutils import Matrix, Vector
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE'); order = []
    def walk(b):
        order.append(b)
        for c in b.children: walk(c)
    for b in arm.data.bones:
        if b.parent is None: walk(b)
    errs = []
    for b in order:
        n = b.name.replace('mixamorig:', ''); pb = arm.pose.bones[b.name]
        if 'mixamorig:' + n not in JUJU: continue
        H = jv(n); h0 = b.head_local.copy(); R = Matrix.Identity(4); s = 1.
        c = aim_child(n)
        if c and 'mixamorig:' + c in JUJU and n != 'Head':
            t0 = arm.data.bones['mixamorig:' + c].head_local if ('mixamorig:' + c) in arm.data.bones else b.tail_local
            d0 = t0 - h0; d1 = jv(c) - H
            if d0.length > 1e-5 and d1.length > 1e-5: R = d0.rotation_difference(d1).to_matrix().to_4x4(); s = d1.length / d0.length
        elif n == 'Head': s = arm.pose.bones['mixamorig:Neck'].matrix.to_scale()[0] if False else 1.
        M = Matrix.Translation(H) @ R @ Matrix.Diagonal((s, s, s, 1)) @ Matrix.Translation(-h0) @ b.matrix_local
        pb.matrix = M; bpy.context.view_layer.update(); errs.append((pb.head - H).length)
    bpy.ops.object.mode_set(mode='OBJECT'); print('INFO2 rig fit max err %.5f' % max(errs))
RELAX = 'pose=rest' not in ARGS
def is_limb(n):
    n = n.replace('Left', '').replace('Right', ''); return n in ('Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg') or (n.startswith('Hand') and n[-1] in '123')
def fit_rig_natural(arm, cx=.0033):
    """Keep the realistic proportions: scale the whole figure so the shoulders sit at the game's shoulder height, then turn
    arms, hands, fingers and legs to the same directions as the game skeleton's rest pose. Returns the new joint positions."""
    from mathutils import Matrix, Vector, Quaternion
    S0 = (1.334 - .023) / arm.data.bones['mixamorig:LeftArm'].head_local.z
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE'); order = []; W = {}; J = {}
    def walk(b):
        order.append(b)
        for c in b.children: walk(c)
    for b in arm.data.bones:
        if b.parent is None: walk(b)
    for b in order:
        n = b.name.replace('mixamorig:', ''); h0 = b.head_local.copy()
        if b.parent is None or b.parent.name not in W: H = Vector((cx + S0 * h0.x, S0 * h0.y, S0 * h0.z)); Qp = Quaternion()
        else: Hp, Qp = W[b.parent.name]; H = Hp + S0 * (Qp @ (h0 - b.parent.head_local))
        Q = Qp.copy(); c = aim_child(n)
        if n.endswith('Foot') or n.endswith('ToeBase'): Q = Quaternion()
        elif is_limb(n) and c and ('mixamorig:' + c) in JUJU and ('mixamorig:' + n) in JUJU:
            t0 = arm.data.bones['mixamorig:' + c].head_local if ('mixamorig:' + c) in arm.data.bones else b.tail_local
            d0 = Qp @ (t0 - h0); d1 = jv(c) - jv(n)
            if RELAX:                                                          # a natural standing pose (Blender axes: x side, -y front, z up)
                sg = 1. if n.startswith('Left') else -1.; k = n.replace('Left', '').replace('Right', '')
                rel = dict(Arm=(sg * .27, -.02, -1.), ForeArm=(sg * .12, -.13, -1.), Hand=(sg * .06, -.14, -1.), UpLeg=(-sg * .035, 0., -1.), Leg=(-sg * .035, .03, -1.))
                if k in rel: d1 = Vector(rel[k])
            if d0.length > 1e-6 and d1.length > 1e-6: Q = d0.rotation_difference(d1) @ Qp
        W[b.name] = (H, Q); J[b.name] = H.copy()
        if not b.children: J[b.name + '#tip'] = H + S0 * (Q @ (b.tail_local - h0))
        arm.pose.bones[b.name].matrix = Matrix.Translation(H) @ Q.to_matrix().to_4x4() @ Matrix.Diagonal((S0, S0, S0, 1)) @ Matrix.Translation(-h0) @ b.matrix_local; bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode='OBJECT'); print('INFO2 natural fit scale %.4f' % S0); return J
def joints_json(J, dy, path):
    """Write joints in the same format as the game skeleton dump (game coords), adding finger-tip and toe-tip joints."""
    out = {}
    for k, v in J.items():
        name = k
        if k.endswith('#tip'):
            b = k[:-4]
            if b.endswith('3') and 'Hand' in b: name = b[:-1] + '4'
            elif b.endswith('ToeBase'): name = b.replace('ToeBase', 'Toe_End')
            elif b.endswith('Head'): name = 'mixamorig:HeadTop_End'
            else: continue
        out[name] = [[round(v.x, 5), round(v.z + dy, 5), round(-v.y, 5)], [0, 0, 0], None, True]
    json.dump({'bones': out}, open(path, 'w')); return out
def apply_armature(objs, arm):
    for o in objs:
        if o.type != 'MESH': continue
        for md in list(o.modifiers):
            if md.type == 'ARMATURE':
                with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
                    try: bpy.ops.object.modifier_apply(modifier=md.name)
                    except Exception as e: print('WARN2 apply', o.name, e)
def gverts(o):
    import numpy as np
    n = len(o.data.vertices); co = np.empty(n * 3, 'f'); o.data.vertices.foreach_get('co', co); co = co.reshape(n, 3); mw = np.array(o.matrix_world, 'f'); co = co @ mw[:3, :3].T + mw[:3, 3]
    return co[:, 0].copy(), co[:, 2].copy(), -co[:, 1].copy()                                  # game coords
FACE = {'mouth-angles-up': .85, 'l-cheek-volume-incr': .35, 'r-cheek-volume-incr': .35, 'mouth-upperlip-volume-incr': .25, 'mouth-lowerlip-volume-incr': .25, 'nose-scale-horiz-decr': .35, 'l-cheek-trans-up': .3, 'r-cheek-trans-up': .3}
def build(HS, TS, AS, skin, hair, hair_grey=True):
    import numpy as np
    bm = make_human(HS, TS)
    for t, w in FACE.items():
        try: TS.load_target(bm, TS.target_full_path(t), weight=w, name=t)
        except Exception as e: print('WARN2 target', t, e)
    HS.add_builtin_rig(bm, 'mixamo', import_weights=True); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    parts = dress_head(HS, AS, bm, skin, hair, rig=True)
    try: TS.bake_targets(bm)
    except Exception as e: print('WARN2 bake', e)
    shoes = equip(HS, AS, bm, 'clothes', 'shoes03/shoes03.mhclo', 'Clothes', set_up_rigging=True, interpolate_weights=True, import_subrig=False, import_weights=True, subdiv_levels=1)
    JN = fit_rig_natural(arm); meshes = [o for o in bpy.data.objects if o.type == 'MESH']; apply_armature(meshes, arm)
    for o in meshes: o.parent = None
    bpy.context.view_layer.update(); bpy.data.objects.remove(arm, do_unlink=True)
    X, Y, Z = gverts(bm); gi = bm.vertex_groups['body'].index; isb = np.array([any(g.group == gi for g in v.groups) for v in bm.data.vertices]); gy = float(min(gverts(shoes)[1].min(), Y[isb].min())) if shoes else float(Y[isb].min())
    for o in meshes: o.location.z -= gy
    bpy.context.view_layer.update(); X, Y, Z = gverts(bm); bones = os.path.join(OUT, 'mama_bones.json'); joints_json(JN, -gy, bones); os.environ['OLW_BONES'] = bones; print('INFO2 ground shift %.4f' % gy); print('INFO2 body bbox y %.3f..%.3f x %.3f..%.3f' % (Y[isb].min(), Y[isb].max(), X[isb].min(), X[isb].max()), int(isb.sum()))
    np.savez(os.path.join(OUT, 'body.npz'), X=X, Y=Y, Z=Z, isb=isb, tri=np.array([list(p.vertices)[:3] for p in bm.data.polygons], 'i'))
    if 'bodyonly' in ARGS: return bm, parts
    # ---- our outfit, sculpted around the same joints ----
    av = sys.argv; sys.argv = ['x', '--', OUT, 'none']; import hero_mama as HM; sys.argv = av
    from hero_lib import Grid, sculpt_np, chunked, make_mesh, set_colors, skin_material, torus_mesh
    x = X - HM.CX; fit = HM.tailor(X[isb], Y[isb], Z[isb]); print('INFO2 fit', {k: (np.round(v, 4).tolist() if not isinstance(v, bool) else v) for k, v in fit.items()})
    HM.SHOE_FOOT = False; scale = float(([a[2:] for a in ARGS if a.startswith('s=')] or ['1'])[0]); objs = {}
    mw = bm.matrix_world; G = np.stack([X, Y, Z], 1); quads = np.array([list(p.vertices) for p in bm.data.polygons if len(p.vertices) == 4 and all(isb[v] for v in p.vertices)]); qa, qb, qc, qd = (G[quads[:, k]] for k in range(4))
    pts = np.concatenate([G[isb]] + [(1 - u) * (1 - v) * qa + u * (1 - v) * qb + u * v * qc + (1 - u) * v * qd for u in (.25, .75) for v in (.25, .75)])
    pS = (np.abs(pts[:, 0] - HM.CX), pts[:, 1], pts[:, 2]); pt, pL, pr = HM.along(pS, HM.EL, HM.WR); ptop = fit['collar'] - fit['slope'] * (pts[:, 2] - fit['zc'])
    cover = (pts[:, 1] < ptop - .004) & (pts[:, 1] > .11) & ~((pt > .5) & (pr < .075)); cp = pts[cover]; xw = float(max(np.abs(cp[:, 0] - HM.CX).max(), HM.WR[0] + .03)) + .07
    lo = (HM.CX - xw, .05, float(cp[:, 2].min()) - .08); hi = (HM.CX + xw, fit['collar'] + .04, float(cp[:, 2].max()) + .10); HM.setup_robe(cp, lo, hi, .0013 * scale); print('INFO2 robe grid', HM.ROBE['g'].shape, len(cp))
    for name, field, colors, mk in (('robe', HM.robe_field, HM.robe_colors, dict(sheen=.4, weave=.10)), ('shawl', HM.shawl_field, HM.shawl_colors, dict(sheen=.6, weave=.22))):
        V, Q = sculpt_np(name, HM.ROBE['g'], field, 2); col, orm = chunked(colors, V[:, 0], V[:, 1], V[:, 2]); o = make_mesh(name, V, Q); set_colors(o, col, orm); o.data.materials.append(skin_material(name, **mk)); objs[name] = o
    gold = np.array([[HM.GOLD[0], HM.GOLD[1], HM.GOLD[2]]], 'f'); a = (HM.WR - HM.EL) / np.linalg.norm(HM.WR - HM.EL)
    o = torus_mesh('bangle', HM.lerp(HM.EL, HM.WR, .975) + np.array([HM.CX, 0, 0]), a + np.array([.10, 0, .06]), .0310, .0026, squash=1.5); n = len(o.data.vertices); set_colors(o, np.tile(gold, (n, 1)), np.tile(np.array([1, .22, 1.], 'f'), (n, 1))); o.data.materials.append(skin_material('bangle'))
    if 'noglasses' not in ARGS and parts.get('eyes'):                              # glasses: round rims, bridge and temple arms, placed from the eyes
        ex, ey, ez = gverts(parts['eyes']); R_ = .0235; zf = float(ez.max()) + .011; cs = []
        def tube(nm, p0, p1, rr, k=10):
            p0, p1 = np.array(p0, float), np.array(p1, float); a_ = (p1 - p0) / np.linalg.norm(p1 - p0); u = np.cross(a_, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(a_, u); an = np.linspace(0, 2 * np.pi, k, endpoint=False); ring = np.cos(an)[:, None] * u + np.sin(an)[:, None] * v
            return make_mesh(nm, np.concatenate([p0 + rr * ring, p1 + rr * ring]).astype('f'), np.array([(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], np.int32))
        gl = []
        for sg in (1, -1):
            mk = (ex - HM.CX) * sg > 0; c = np.array([float((ex[mk].max() + ex[mk].min()) / 2), float((ey[mk].max() + ey[mk].min()) / 2) - .002, zf]); cs.append(c)
            gl.append(torus_mesh('rim%d' % sg, c, (0, 0, 1), R_, .0015, seg=64, ring=10)); gl.append(tube('temple%d' % sg, c + np.array([sg * R_, .004, 0]), c + np.array([sg * (R_ + .012), .008, -.105]), .0013))
        gl.append(tube('bridge', cs[0] + np.array([-R_, .006, 0]), cs[1] + np.array([R_, .006, 0]), .0014)); gm = skin_material('glasses')
        for o in gl: n = len(o.data.vertices); set_colors(o, np.tile(np.array([[.05, .04, .04]], 'f'), (n, 1)), np.tile(np.array([1, .3, 1.], 'f'), (n, 1))); o.data.materials.append(gm)
    # ---- hide the body wherever cloth covers it ----
    S = (np.abs(x), Y, Z); t, L, r = HM.along(S, HM.EL, HM.WR); hand = (t > HM.CUFF_T - .03) & (r < .07); top = fit['collar'] - fit['slope'] * (Z - fit['zc'])
    hide = (Y > .11) & (Y < top - .014) & ~((t > .72) & (r < .07))
    vg = bm.vertex_groups.new(name='olw_hide'); vg.add([int(i) for i in np.nonzero(hide)[0]], 1., 'REPLACE'); mk = bm.modifiers.new('olw_hide', 'MASK'); mk.vertex_group = 'olw_hide'; mk.invert_vertex_group = True
    while bm.modifiers.find('olw_hide') > 1: 
        with bpy.context.temp_override(object=bm, active_object=bm): bpy.ops.object.modifier_move_up(modifier='olw_hide')
    print('INFO2 hidden body verts', int(hide.sum()), 'of', len(hide))
    if parts.get('hair'): grey_hair(parts['hair'], ([a[8:] for a in ARGS if a.startswith('haircol=')] or ['blonde'])[0])
    if parts.get('brows'): grey_hair(parts['brows'], 'brown')
    return bm, parts
HAIRCOL = dict(grey=((1, 1, 1), .06, [(.25, .42), (.6, .80)]), blonde=((1., .80, .46), .0, [(.2, .55), (.5, .88)]), black=((.16, .13, .12), .0, [(.5, .45)]), brown=((.42, .27, .17), .0, [(.4, .5)]), darkbrown=((.24, .16, .11), .0, [(.4, .5)]))
def grey_hair(o, name='grey'):
    """Recolour the hair texture: take its light/dark pattern, lift it, then tint it."""
    tint, sat, pts = HAIRCOL[name]
    for ms in o.material_slots:
        nt = ms.material.node_tree
        for n in list(nt.nodes):
            if n.type == 'BSDF_PRINCIPLED':
                inp = n.inputs['Base Color']
                if inp.links:
                    src = inp.links[0].from_socket; hsv = nt.nodes.new('ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = sat
                    cur = nt.nodes.new('ShaderNodeRGBCurve'); c = cur.mapping.curves[3]
                    for p in pts: c.points.new(*p)
                    cur.mapping.update(); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.; mx.inputs[7].default_value = (*tint, 1)
                    nt.links.new(src, hsv.inputs['Color']); nt.links.new(hsv.outputs['Color'], cur.inputs['Color']); nt.links.new(cur.outputs['Color'], mx.inputs[6]); nt.links.new(mx.outputs[2], inp)
VIEWS = dict(full=((1.25, 1.12, 3.35), (0, .86, 0), 64, (1000, 1500)), back=((-1.3, 1.15, -3.3), (0, .86, 0), 64, (1000, 1500)), portrait=((.40, 1.54, .98), (0, 1.47, 0), 85, (1000, 1250)),
             face=((-.12, 1.56, .80), (0, 1.545, .02), 100, (1000, 1250)), hands=((.78, .93, .52), (.325, .845, .04), 90, (1100, 1000)), front=((0, 1.0, 3.6), (0, .86, 0), 64, (1000, 1500)))
def shoot(views, samples=64, prefix='mama2_'):
    from hero_lib import setup_render, backdrop, add_light, add_camera, render
    setup_render((1000, 1250), samples); backdrop((.42, .40, .46)); sc = bpy.context.scene; sc.view_settings.exposure = -1.0 if sc.view_settings.view_transform == 'Standard' else -.3
    add_light('key', (1.8, 2.6, 2.6), 330, 1.8, (1., .95, .88), (0, 1.25, 0)); add_light('fill', (-2.4, 1.5, 2.0), 90, 3.0, (.82, .88, 1.), (0, 1.1, 0)); add_light('rim', (-1.4, 2.5, -2.4), 300, 1.4, (1, .97, .94), (0, 1.3, 0)); add_light('kick', (2.0, .6, -1.2), 60, 2., (.9, .85, 1.), (0, .8, 0))
    for name in views:
        loc, tgt, lens, res = VIEWS[name]; sc.render.resolution_x, sc.render.resolution_y = res; cam = add_camera(loc, tgt, lens); render(os.path.join(OUT, prefix + name + '.png')); bpy.data.objects.remove(cam, do_unlink=True)
def main():
    HS, TS, AS = mpfb(); clear()
    if STAGE == 'build':
        skin = ([a[5:] for a in ARGS if a.startswith('skin=')] or ['onlytheghosts_middle_aged_eurasian_female/onlytheghosts_middle_aged_eurasian_female.mhmat'])[0]; hair = ([a[5:] for a in ARGS if a.startswith('hair=')] or ['long01/long01.mhclo'])[0]
        build(HS, TS, AS, skin, None if hair == 'none' else hair, hair_grey='nogrey' not in ARGS); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'mama_mh.blend')); print('saved build'); return
    if STAGE == 'render':
        bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'mama_mh.blend')); shoot([a for a in ARGS[2:] if a in VIEWS] or ['full', 'portrait']); return
    if STAGE == 'thumbs':
        import shutil; data = os.path.dirname(os.path.dirname(AS.find_asset_absolute_path('high-poly/high-poly.mhclo', 'eyes'))); td = os.path.join(OUT, 'thumbs'); os.makedirs(td, exist_ok=True); n = 0
        for sub in ARGS[2:]:
            for root, _, files in os.walk(os.path.join(os.path.dirname(data), sub)):
                for f in files:
                    if f.endswith('.thumb'): shutil.copy(os.path.join(root, f), os.path.join(td, sub + '__' + f[:-6] + '.png')); n += 1
        print('OK thumbs', n); return
    if STAGE == 'face':
        from hero_lib import setup_render, backdrop, add_light, add_camera, render
        skins = [a for a in ARGS[2:] if a.startswith('skin=')] or ['skin=middleage_caucasian_female/middleage_caucasian_female.mhmat']; hair = ([a[5:] for a in ARGS[2:] if a.startswith('hair=')] or [None])[0]
        for k, s in enumerate(skins):
            clear(); bm = make_human(HS, TS); parts = dress_head(HS, AS, bm, s[5:], hair)
            if k == 0: print('INFO2 mats', [(o.name, [ms.material.name if ms.material else None for ms in o.material_slots]) for o in bpy.data.objects if o.type == 'MESH'])
            setup_render((900, 1125), 64); backdrop((.42, .40, .46)); sc = bpy.context.scene; sc.view_settings.exposure = -1.0 if sc.view_settings.view_transform == 'Standard' else -.3
            add_light('key', (1.8, 2.6, 2.6), 330, 1.8, (1., .95, .88), (0, 1.25, 0)); add_light('fill', (-2.4, 1.5, 2.0), 90, 3.0, (.82, .88, 1.), (0, 1.1, 0)); add_light('rim', (-1.4, 2.5, -2.4), 300, 1.4, (1, .97, .94), (0, 1.3, 0))
            for vn, loc, tgt, lens in (('a', (.22, 1.50, .85), (0, 1.47, .02), 90), ('b', (.62, 1.50, .55), (0, 1.47, .0), 90)):
                cam = add_camera(loc, tgt, lens); render(os.path.join(OUT, 'mp_face%d%s.png' % (k, vn))); bpy.data.objects.remove(cam, do_unlink=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'mpfb_face.blend')); print('saved face'); return
    if STAGE == 'probe':
        bm = make_human(HS, TS); print('BASEMESH', bm.name, len(bm.data.vertices), [round(x, 3) for x in bm.dimensions], [m.type for m in bm.modifiers])
        try: rig = HS.add_builtin_rig(bm, 'mixamo', import_weights=True)
        except Exception: traceback.print_exc(); rig = None
        arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
        if arm:
            J = {b.name: [round(x, 4) for x in (arm.matrix_world @ b.head_local)] for b in arm.data.bones}; print('BONES', len(J)); json.dump(J, open(os.path.join(OUT, 'mpfb_bones.json'), 'w'))
            for n in ('mixamorig:Hips', 'mixamorig:Head', 'mixamorig:HeadTop_End', 'mixamorig:LeftArm', 'mixamorig:LeftForeArm', 'mixamorig:LeftHand', 'mixamorig:LeftUpLeg', 'mixamorig:LeftFoot', 'Hips', 'Head', 'LeftArm'):
                if n in J: print('J', n, J[n])
        print('PACKS', AS.system_assets_pack_is_installed(), AS.get_pack_names() if AS.have_any_pack_meta_data() else None)
        print('SKINS', len(AS.list_mhmat_assets('skins')), 'HAIR', len(AS.list_mhclo_assets('hair')), 'CLOTHES', len(AS.list_mhclo_assets('clothes')))
        # quick clay render to look at the body
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x = 900; sc.render.resolution_y = 1200
        try:
            p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
            for d in p.devices: d.use = True
            sc.cycles.device = 'GPU'
        except Exception as e: print('gpu', e)
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .8
        for nm, loc, e in (('k', (2, -3, 3), 400), ('f', (-3, -2, 2), 120)):
            l = bpy.data.lights.new(nm, 'AREA'); l.energy = e; l.size = 2; o = bpy.data.objects.new(nm, l); sc.collection.objects.link(o); o.location = loc
            from mathutils import Vector
            o.rotation_euler = (Vector((0, 0, 1.0)) - o.location).to_track_quat('-Z', 'Y').to_euler()
        from mathutils import Vector
        for nm, loc, tgt, lens in (('body', (1.6, -4.2, 1.1), (0, 0, .85), 60), ('head', (.35, -1.0, 1.58), (0, 0, 1.53), 85)):
            c = bpy.data.cameras.new(nm); c.lens = lens; o = bpy.data.objects.new(nm, c); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
            sc.render.filepath = os.path.join(OUT, 'mpfb_probe_%s.png' % nm); bpy.ops.render.render(write_still=True); print('rendered', nm)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'mpfb_probe.blend')); print('saved probe')
try: main()
except Exception: traceback.print_exc(); sys.exit(1)
