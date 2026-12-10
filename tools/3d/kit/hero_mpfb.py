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
def make_human(HS, TS, MACRO=MACRO):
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
def dress_head(HS, AS, bm, skin, hair=None, brows='eyebrow001/eyebrow001.mhclo', lashes='eyelashes01/eyelashes01.mhclo', rig=False, eyes_mat='MAKESKIN', skin_type='ENHANCED_SSS'):
    sp = AS.find_asset_absolute_path(skin, 'skins'); HS.set_character_skin(sp, bm, skin_type=skin_type); kw = dict(set_up_rigging=rig, interpolate_weights=rig, import_subrig=False, import_weights=rig, subdiv_levels=1)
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
def fit_rig_natural(arm, cx=.0033, sh=1.334):
    """Keep the realistic proportions: scale the whole figure so the shoulders sit at the game's shoulder height, then turn
    arms, hands, fingers and legs to the same directions as the game skeleton's rest pose. Returns the new joint positions."""
    from mathutils import Matrix, Vector, Quaternion
    S0 = (sh - .023) / arm.data.bones['mixamorig:LeftArm'].head_local.z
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
FACE_F = {'mouth-angles-up': .85, 'l-cheek-volume-incr': .35, 'r-cheek-volume-incr': .35, 'mouth-upperlip-volume-incr': .25, 'mouth-lowerlip-volume-incr': .25, 'nose-scale-horiz-decr': .35, 'l-cheek-trans-up': .3, 'r-cheek-trans-up': .3}
FACE_M = {'mouth-angles-up': .55}
def MM(**k): d = dict(gender=1., age=.47, muscle=.55, weight=.48, height=.5, proportions=.62, cupsize=.5, firmness=.5); d.update(k); return d
PEOPLE = dict(
    mama=dict(macro=dict(gender=.0, age=.58, muscle=.36, weight=.40, height=.46, proportions=.72, cupsize=.46, firmness=.55), sh=1.334, skin='onlytheghosts_middle_aged_eurasian_female', hair='long01', haircol='blonde', browcol='brown', robe='#15151b', shawl=True, glasses=True, bangle=True, shoes='shoes03', face=FACE_F),
    baba=dict(macro=MM(age=.72, muscle=.46, weight=.58), sh=1.425, skin='middleage_caucasian_male', hair='short04', haircol='black', clothes=['male_casualsuit05'], shoes='shoes01', face=FACE_M),
    bro1=dict(macro=MM(age=.46, muscle=.60), sh=1.455, skin='young_caucasian_male', tint=(.74, .57, .43), hair='short02', haircol='black', clothes=['male_casualsuit03'], shoes='shoes05', face=FACE_M),
    bro2=dict(macro=MM(age=.45, muscle=.52, weight=.52), sh=1.435, skin='young_caucasian_male2', tint=(.70, .53, .39), hair='short04', haircol='black', clothes=['male_casualsuit06'], shoes='shoes06', face=FACE_M),
    sister=dict(macro=dict(gender=.0, age=.47, muscle=.38, weight=.28, height=.46, proportions=.8, cupsize=.40, firmness=.6), sh=1.315, skin='callharvey3d_midtoned_female', hair=None, clothes=[('female_elegantsuit01', 'top'), ('female_casualsuit01', 'bottom')], cloth_tint=(.09, .09, .10), hijab='#8f5560', shoes='shoes03', face=FACE_F),
    moomoo=dict(macro=MM(age=.47, muscle=.58, weight=.47), sh=1.465, skin='young_caucasian_male', tint=(.84, .68, .50), hair='culturalibre_hair_05', haircol='black', beard_paint=True, clothes=['male_casualsuit01'], shoes='shoes04', face=dict(FACE_M, **{'nose-scale-horiz-incr': .35, 'mouth-lowerlip-volume-incr': .4, 'mouth-upperlip-volume-incr': .3}), ring=True))
def tint_skin(o, tint):
    n_ = 0
    for ms in o.material_slots:
        nt = ms.material.node_tree
        for n in list(nt.nodes):
            if n.type == 'BSDF_PRINCIPLED' and n.inputs['Base Color'].links:
                inp = n.inputs['Base Color']; src = inp.links[0].from_socket; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.; mx.inputs[7].default_value = (*tint, 1)
                nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], inp); n_ += 1
    print('INFO2 tinted nodes', n_)
def build(HS, TS, AS, who):
    import numpy as np
    from hero_lib import Grid, sculpt_np, chunked, make_mesh, set_colors, skin_material, torus_mesh
    cfg = PEOPLE[who]; bm = make_human(HS, TS, cfg['macro'])
    for t, w in cfg['face'].items():
        try: TS.load_target(bm, TS.target_full_path(t), weight=w, name=t)
        except Exception as e: print('WARN2 target', t, e)
    HS.add_builtin_rig(bm, 'mixamo', import_weights=True); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); A = lambda n: '%s/%s.%s' % (n, n, 'mhclo')
    parts = dress_head(HS, AS, bm, '%s/%s.mhmat' % (cfg['skin'], cfg['skin']), A(cfg['hair']) if cfg.get('hair') else None, rig=True, skin_type='MAKESKIN' if cfg.get('tint') else 'ENHANCED_SSS')
    try: TS.bake_targets(bm)
    except Exception as e: print('WARN2 bake', e)
    rk = dict(set_up_rigging=True, interpolate_weights=True, import_subrig=False, import_weights=True, subdiv_levels=1)
    worn = [equip(HS, AS, bm, 'clothes', A(c if isinstance(c, str) else c[0]), 'Clothes', **rk) for c in cfg.get('clothes', [])]; beard = equip(HS, AS, bm, 'clothes', A(cfg['beard']), 'Clothes', **rk) if cfg.get('beard') else None
    shoes = equip(HS, AS, bm, 'clothes', A(cfg['shoes']), 'Clothes', **rk)
    JN = fit_rig_natural(arm, sh=cfg['sh']); meshes = [o for o in bpy.data.objects if o.type == 'MESH']; apply_armature(meshes, arm)
    for o in meshes: o.parent = None
    bpy.context.view_layer.update(); bpy.data.objects.remove(arm, do_unlink=True)
    X, Y, Z = gverts(bm); gi = bm.vertex_groups['body'].index; isb = np.array([any(g.group == gi for g in v.groups) for v in bm.data.vertices]); gy = float(min(gverts(shoes)[1].min(), Y[isb].min())) if shoes else float(Y[isb].min())
    for o in meshes: o.location.z -= gy
    bpy.context.view_layer.update(); X, Y, Z = gverts(bm); bones = os.path.join(OUT, who + '_bones.json'); Jg = joints_json(JN, -gy, bones); os.environ['OLW_BONES'] = bones; print('INFO2 %s height %.3f' % (who, Y[isb].max()))
    if cfg.get('tint'): tint_skin(bm, cfg['tint'])
    if beard: grey_hair(beard, 'black')
    def keep_only(o, keep):
        vg = o.vertex_groups.new(name='olw_keep'); vg.add([int(i) for i in np.nonzero(keep)[0]], 1., 'REPLACE'); md = o.modifiers.new('olw_keep', 'MASK'); md.vertex_group = 'olw_keep'
    hipy = Jg['mixamorig:Hips'][0][1]
    for o, c in zip(worn, cfg.get('clothes', [])):
        if not o: continue
        part = None if isinstance(c, str) else c[1]
        if part: cy = gverts(o)[1]; keep_only(o, cy > hipy - .03 if part == 'top' else cy < hipy + .07)     # wear only the top or only the bottom of an outfit
        if cfg.get('cloth_tint') and part != 'bottom': grey_hair(o, 'grey'); tint_skin(o, cfg['cloth_tint'])
    if parts.get('hair'): grey_hair(parts['hair'], cfg.get('haircol', 'black'))
    if parts.get('brows') and cfg.get('browcol'): grey_hair(parts['brows'], cfg['browcol'])
    av = sys.argv; sys.argv = ['x', '--', OUT, 'none']; import hero_mama as HM; sys.argv = av
    CX = HM.CX; x = X - CX; scale = float(([a[2:] for a in ARGS if a.startswith('s=')] or ['1.2'])[0]); hide = np.zeros(len(X), bool)
    G = np.stack([X, Y, Z], 1); quads = np.array([list(p.vertices) for p in bm.data.polygons if len(p.vertices) == 4 and all(isb[v] for v in p.vertices)]); qa, qb, qc, qd = (G[quads[:, k]] for k in range(4))
    pts = np.concatenate([G[isb]] + [(1 - u) * (1 - v) * qa + u * (1 - v) * qb + u * v * qc + (1 - u) * v * qd for u in (.25, .75) for v in (.25, .75)])
    ex, ey, ez = gverts(parts['eyes']); eyy = float((ey.max() + ey.min()) / 2); ezf = float(ez.max())
    def mesh_from(name, g, D, col, orm, smooth=3, carve=None, extra=None, **mk):
        def f(P):
            a = int(round((float(P[1].flat[0]) - float(g.Y.flat[0])) / g.h)); d = D[:, a:a + P[1].shape[1], :]
            if extra is not None: dp, disp = extra(P); d = HM.smin(d, dp, .02) - disp
            return d if carve is None else np.maximum(d, carve(P))
        V, Q = sculpt_np(name, g, f, smooth); o = make_mesh(name, V, Q); n = len(V); set_colors(o, np.tile(np.array([col], 'f'), (n, 1)), np.tile(np.array([orm], 'f'), (n, 1))); o.data.materials.append(skin_material(name, **mk)); return o
    if cfg.get('turban') and not cfg.get('robe'):                                      # a wrapped turban, sculpted: cap, crossing bands of cloth with fold lines, and a knot at the front
        fx = float((ex.max() + ex.min()) / 2); C = np.array([fx, eyy + .040, ezf - .098]); yb = lambda z: eyy + .036 + .42 * (z - (ezf - .012))
        bands = [np.array(HM.rot('z', b)) @ np.array(HM.rot('x', a)) for a, b in ((-24, 0), (-30, 26), (-30, -26), (-12, 14), (-12, -14))]
        def tparts(P):
            X_, Y_, Z_ = P; d = HM.ell(P, tuple(C + np.array([0, .018, 0])), (.094, .100, .110)); acc = 0.
            for k, Rm in enumerate(bands):
                c = tuple(C + np.array([0, .014 + .010 * (k > 2), 0])); t_ = HM.torus(P, c, .086 - .006 * (k > 2), .0200, Rm, 1.25); u = HM.local(P, c, Rm)[1]; d = HM.smin(d, t_, .005); acc = acc + np.exp(-(np.maximum(t_, 0) / .008) ** 2) * np.sin(u * 620 + k)
            kn = HM.smin(HM.ell(P, (fx - .012, eyy + .098, ezf - .040), (.034, .019, .020), HM.rot('z', 28)), HM.ell(P, (fx + .012, eyy + .098, ezf - .040), (.034, .019, .020), HM.rot('z', -28)), .004); u2 = (X_ - fx)
            d = HM.smin(d, kn, .006); acc = acc + np.exp(-(np.maximum(kn, 0) / .008) ** 2) * np.sin(u2 * 700)
            d = d - .0013 * acc; return HM.smax(d, yb(Z_) - Y_, .005), acc
        g = Grid(tuple(C - np.array([.14, .11, .15])), tuple(C + np.array([.14, .16, .15])), .0009 * scale); V, Q = sculpt_np('turban', g, lambda P: tparts(P)[0], 1)
        base = np.array(HM.srgb(cfg['hijab'])); col, orm = chunked(lambda a, b, c: (np.outer(.80 + .20 * np.clip(tparts((a, b, c))[1], -1, 1), base).astype('f'), np.tile(np.array([1, .8, 0], 'f'), (len(a), 1))), V[:, 0], V[:, 1], V[:, 2])
        o = make_mesh('turban', V, Q); set_colors(o, col, orm); o.data.materials.append(skin_material('turban', sheen=.5, weave=.2)); hide |= (Y > yb(Z) + .012) & (Y > eyy - .07)
    if cfg.get('robe'):
        fit = HM.tailor(X[isb], Y[isb], Z[isb]); HM.ROBE_COL = HM.srgb(cfg['robe'])
        pS = (np.abs(pts[:, 0] - CX), pts[:, 1], pts[:, 2]); pt, pL, pr = HM.along(pS, HM.EL, HM.WR); ptop = fit['collar'] - fit['slope'] * (pts[:, 2] - fit['zc'])
        cover = (pts[:, 1] < ptop - .004) & (pts[:, 1] > .11) & ~((pt > .5) & (pr < .075)); cp = pts[cover]; xw = float(max(np.abs(cp[:, 0] - CX).max(), HM.WR[0] + .03)) + .07
        HM.setup_robe(cp, (CX - xw, .05, float(cp[:, 2].min()) - .08), (CX + xw, fit['collar'] + .04, float(cp[:, 2].max()) + .10), .0013 * scale)
        for name, field, colors, mk in (('robe', HM.robe_field, HM.robe_colors, dict(sheen=.4, weave=.10)), ('shawl', HM.shawl_field, HM.shawl_colors, dict(sheen=.6, weave=.22)))[:2 if cfg.get('shawl') else 1]:
            V, Q = sculpt_np(name, HM.ROBE['g'], field, 2); col, orm = chunked(colors, V[:, 0], V[:, 1], V[:, 2]); o = make_mesh(name, V, Q); set_colors(o, col, orm); o.data.materials.append(skin_material(name, **mk))
        S = (np.abs(x), Y, Z); t, L, r = HM.along(S, HM.EL, HM.WR); top = fit['collar'] - fit['slope'] * (Z - fit['zc']); hide |= (Y > .11) & (Y < top - .014) & ~((t > .72) & (r < .07))
        if cfg.get('bangle'):
            a = (HM.WR - HM.EL) / np.linalg.norm(HM.WR - HM.EL); o = torus_mesh('bangle', HM.lerp(HM.EL, HM.WR, .975) + np.array([CX, 0, 0]), a + np.array([.10, 0, .06]), .0310, .0026, squash=1.5); n = len(o.data.vertices)
            set_colors(o, np.tile(np.array([list(HM.GOLD)], 'f'), (n, 1)), np.tile(np.array([1, .22, 1.], 'f'), (n, 1))); o.data.materials.append(skin_material('bangle'))
        if cfg.get('hijab') and cfg.get('turban'):                                     # turban-style wrap: covers the hair, sits high, knotted at the front; face and neck stay free
            fx = float((ex.max() + ex.min()) / 2); ptop = fit['collar'] - fit['slope'] * (pts[:, 2] - fit['zc']); hd = pts[pts[:, 1] > ptop + .02]
            reg = lambda p: (p[:, 1] > eyy + .030) | ((p[:, 1] > eyy - .030) & (p[:, 2] < ezf - .108))
            rng = np.random.default_rng(3); kn = np.array([fx, eyy + .088, ezf - .045]) + rng.normal(size=(260, 3)) * np.array([.022, .012, .012]); hp = np.concatenate([hd[reg(hd)], kn])
            g, D = HM.shell_grid(hp, tuple(hp.min(0) - .05), tuple(hp.max(0) + .05), .0013 * scale, .022); mesh_from('hijab', g, D, list(HM.srgb(cfg['hijab'])), [1, .78, 0], 6, sheen=.5, weave=.15)
            Gh = np.stack([X, Y, Z], 1); hide |= (Y > top + .02) & ((Y > eyy + .037) | ((Y > eyy - .022) & (Z < ezf - .116)))
        elif cfg.get('hijab'):                                                           # headscarf: head and neck pushed outward, with a clean oval window cut for the face
            fx = float((ex.max() + ex.min()) / 2); fy = eyy - .034; rx_, ry_ = .060, .088
            ptop = fit['collar'] - fit['slope'] * (pts[:, 2] - fit['zc']); hp = pts[(pts[:, 1] > ptop - .06) & (np.abs(pts[:, 0] - CX) < .13)]
            def carve(P): q = np.sqrt(((P[0] - fx) / rx_) ** 2 + ((P[1] - fy) / ry_) ** 2); return np.where(P[2] > ezf - .075, (1 - q) * rx_, -1.) + 0 * P[1]
            g, D = HM.shell_grid(hp, tuple(hp.min(0) - .045), tuple(hp.max(0) + .045), .0013 * scale, .021); mesh_from('hijab', g, D, list(HM.srgb(cfg['hijab'])), [1, .78, 0], 6, carve=carve, sheen=.5, weave=.15)
            hide |= (Y > top - .02) & ~((((X - fx) / (rx_ + .004)) ** 2 + ((Y - fy) / (ry_ + .004)) ** 2 < 1) & (Z > ezf - .075))
    if beard and cfg.get('beard_trim'):                                             # trim to a chin beard and moustache
        bx, by, bz = gverts(beard); fxm = float((ex.max() + ex.min()) / 2); ym = eyy - .071; dx = np.abs(bx - fxm)
        keep_only(beard, ((dx < .031) | ((by < ym - .028) & (dx < .043))) & (by < ym + .024))
    if cfg.get('hijab') and not cfg.get('robe') and not cfg.get('turban'):          # draped hijab, sculpted smooth: head cover, wrap under the chin, cape over the shoulders, soft folds, rolled edge round the face
        fx = float((ex.max() + ex.min()) / 2); fy = eyy - .034; rx_, ry_ = .058, .086; yc = Jg['mixamorig:Neck'][0][1] - .050; shj = np.array(Jg['mixamorig:LeftArm'][0]); shY = float(shj[1]); shX = float(shj[0] - CX)
        hp = pts[(pts[:, 1] > yc) & (np.abs(pts[:, 0] - CX) < .135)]; bandz = pts[(np.abs(pts[:, 1] - shY) < .03) & (np.abs(pts[:, 0] - CX) < .1)][:, 2]; zc = float((bandz.max() + bandz.min()) / 2); Cs = (fx, eyy + .035, ezf - .098)
        def qf(P): return np.sqrt(((P[0] - fx) / rx_) ** 2 + ((P[1] - fy) / ry_) ** 2)
        def extra(P):
            X_, Y_, Z_ = P; d = HM.ell(P, Cs, (.091, .110, .111)); d = HM.smin(d, HM.ell(P, (fx, eyy - .135, ezf - .088), (.068, .075, .076)), .03)
            cape = HM.ell(P, (CX, shY + .012, zc), (shX + .034, .080, .128)); hem = shY - .062 + 1.6 * (X_ - CX) ** 2 - .012 * np.exp(-((X_ - CX) / .06) ** 2) * (Z_ > zc); cape = HM.smax(cape, hem - Y_, .006); d = HM.smin(d, cape, .035)
            th = np.arctan2(Z_ - zc, X_ - CX); lower = HM.sstep(eyy - .11, eyy - .17, Y_); disp = .0020 * (np.sin(th * 13 + 1.) + .5 * np.sin(th * 22 - .6 + 20 * Y_)) * lower
            disp = disp + .0007 * np.sin((Y_ + (X_ - fx) * .7) * 230.) * HM.sstep(eyy + .02, eyy + .06, Y_) + .0032 * np.exp(-(((qf(P) - 1) * rx_) / .0075) ** 2) * (Z_ > ezf - .09)
            return d, disp
        def carve(P): return np.where(P[2] > ezf - .075, (1 - qf(P)) * rx_, -1.) + 0 * P[1]
        lo = np.minimum(hp.min(0), [CX - shX - .06, shY - .11, zc - .16]) - .03; hi = np.maximum(hp.max(0), [CX + shX + .06, 0, zc + .16]) + .04
        g, D = HM.shell_grid(hp, tuple(lo), tuple(hi), .0013 * scale, .012); mesh_from('hijab', g, D, list(HM.srgb(cfg['hijab'])), [1, .78, 0], 2, carve=carve, extra=extra, sheen=.5, weave=.15)
        hide |= (Y > yc + .035) & ~((((X - fx) / (rx_ + .004)) ** 2 + ((Y - fy) / (ry_ + .004)) ** 2 < 1) & (Z > ezf - .075))
    if cfg.get('beard_paint'):                                                     # short beard grown into the skin: thin moustache, lines down past the mouth corners, full chin and a little along the jaw
        fxm = float((ex.max() + ex.min()) / 2); ym = eyy - .071; dx = np.abs(X - fxm); s = HM.sstep; fr = s(ezf - .085, ezf - .070, Z)
        mou = s(.036, .028, dx) * s(ym + .0045, ym + .008, Y) * s(ym + .0185 - .10 * dx, ym + .0145 - .10 * dx, Y)
        side = s(.021, .025, dx) * s(.038, .033, dx) * s(ym - .034, ym - .026, Y) * s(ym + .012, ym + .006, Y)
        chin = s(ym - .0215, ym - .0275, Y) * s(.044 + .9 * np.maximum(ym - .045 - Y, 0), .037 + .9 * np.maximum(ym - .045 - Y, 0), dx) * s(ym - .074, ym - .066, Y)
        soul = s(.008, .005, dx) * s(ym - .024, ym - .020, Y) * s(ym - .0105, ym - .013, Y)
        w = np.clip(np.maximum(np.maximum(mou, side), np.maximum(chin, soul)) * fr, 0, 1); ca = bm.data.color_attributes.new('beard', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.stack([w, w, w, np.ones_like(w)], 1).astype('f').ravel())
        for ms in bm.material_slots:
            nt = ms.material.node_tree
            for n in list(nt.nodes):
                if n.type == 'BSDF_PRINCIPLED' and n.inputs['Base Color'].links:
                    inp = n.inputs['Base Color']; src = inp.links[0].from_socket; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'beard'; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2600.; nz.inputs['Detail'].default_value = 2.
                    tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .30; mr.inputs[2].default_value = .62; mr.inputs[3].default_value = .86; mr.inputs[4].default_value = 1.; nt.links.new(nz.outputs['Fac'], mr.inputs[0])
                    ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.use_clamp = True; nt.links.new(at.outputs['Color'], ml.inputs[0]); nt.links.new(mr.outputs[0], ml.inputs[1])
                    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (.018, .014, .012, 1); nt.links.new(ml.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], inp)
        print('INFO2 beard verts', int((w > .5).sum()))
    if cfg.get('goatee'):                                                              # chin beard and moustache joined round the mouth
        ym = eyy - .071; px, py, pz = pts[:, 0] - CX, pts[:, 1], pts[:, 2]; ring_ = ((px / .029) ** 2 + ((py - ym + .016) / .040) ** 2 < 1) & ~((px / .0215) ** 2 + ((py - ym + .001) / .0135) ** 2 < 1) & (pz > ezf - .06) & (py < ym + .013)
        gp = pts[ring_]
        if len(gp) > 10: g, D = HM.shell_grid(gp, tuple(gp.min(0) - .02), tuple(gp.max(0) + .02), .0006, .0050); mesh_from('goatee', g, D + .0030, [.05, .035, .028], [1, .9, 0], 2)
        print('INFO2 goatee pts', len(gp))
    if cfg.get('ring'):
        a = np.array(Jg['mixamorig:LeftHandRing1'][0]); b = np.array(Jg['mixamorig:LeftHandRing2'][0]); o = torus_mesh('ring', a + (b - a) * .45, b - a, .0098, .0014, squash=1.6); n = len(o.data.vertices)
        set_colors(o, np.tile(np.array([[.85, .86, .9]], 'f'), (n, 1)), np.tile(np.array([1, .2, 1.], 'f'), (n, 1))); o.data.materials.append(skin_material('ring'))
    if cfg.get('glasses'):
        R_ = .0235; zf = ezf + .011; cs = []; gl = []
        def tube(nm, p0, p1, rr, k=10):
            p0, p1 = np.array(p0, float), np.array(p1, float); a_ = (p1 - p0) / np.linalg.norm(p1 - p0); u = np.cross(a_, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(a_, u); an = np.linspace(0, 2 * np.pi, k, endpoint=False); ring = np.cos(an)[:, None] * u + np.sin(an)[:, None] * v
            return make_mesh(nm, np.concatenate([p0 + rr * ring, p1 + rr * ring]).astype('f'), np.array([(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], np.int32))
        for sg in (1, -1):
            mk = (ex - CX) * sg > 0; c = np.array([float((ex[mk].max() + ex[mk].min()) / 2), float((ey[mk].max() + ey[mk].min()) / 2) - .002, zf]); cs.append(c)
            gl.append(torus_mesh('rim%d' % sg, c, (0, 0, 1), R_, .0015, seg=64, ring=10)); gl.append(tube('temple%d' % sg, c + np.array([sg * R_, .004, 0]), c + np.array([sg * (R_ + .012), .008, -.105]), .0013))
        gl.append(tube('bridge', cs[0] + np.array([-R_, .006, 0]), cs[1] + np.array([R_, .006, 0]), .0014)); gm = skin_material('glasses')
        for o in gl: n = len(o.data.vertices); set_colors(o, np.tile(np.array([[.05, .04, .04]], 'f'), (n, 1)), np.tile(np.array([1, .3, 1.], 'f'), (n, 1))); o.data.materials.append(gm)
    if hide.any():
        vg = bm.vertex_groups.new(name='olw_hide'); vg.add([int(i) for i in np.nonzero(hide)[0]], 1., 'REPLACE'); mk = bm.modifiers.new('olw_hide', 'MASK'); mk.vertex_group = 'olw_hide'; mk.invert_vertex_group = True
        while bm.modifiers.find('olw_hide') > 1:
            with bpy.context.temp_override(object=bm, active_object=bm): bpy.ops.object.modifier_move_up(modifier='olw_hide')
    return bm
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
def shoot(views, samples=64, prefix='mama2_', dy=0.):
    from hero_lib import setup_render, backdrop, add_light, add_camera, render
    setup_render((1000, 1250), samples); backdrop((.42, .40, .46)); sc = bpy.context.scene; sc.view_settings.exposure = -1.0 if sc.view_settings.view_transform == 'Standard' else -.3
    add_light('key', (1.8, 2.6, 2.6), 330, 1.8, (1., .95, .88), (0, 1.25, 0)); add_light('fill', (-2.4, 1.5, 2.0), 90, 3.0, (.82, .88, 1.), (0, 1.1, 0)); add_light('rim', (-1.4, 2.5, -2.4), 300, 1.4, (1, .97, .94), (0, 1.3, 0)); add_light('kick', (2.0, .6, -1.2), 60, 2., (.9, .85, 1.), (0, .8, 0))
    for name in views:
        loc, tgt, lens, res = VIEWS[name]; k = dy if name in ('portrait', 'face') else dy * .45; loc = (loc[0], loc[1] + k, loc[2]); tgt = (tgt[0], tgt[1] + k, tgt[2]); sc.render.resolution_x, sc.render.resolution_y = res; cam = add_camera(loc, tgt, lens); render(os.path.join(OUT, prefix + name + '.png')); bpy.data.objects.remove(cam, do_unlink=True)
def main():
    HS, TS, AS = mpfb(); clear()
    if STAGE == 'build':
        who = ARGS[2]; build(HS, TS, AS, who); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'fam_%s.blend' % who)); print('saved build', who); return
    if STAGE == 'render':
        who = ARGS[2]; bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'fam_%s.blend' % who)); shoot([a for a in ARGS[3:] if a in VIEWS] or ['full', 'portrait'], prefix='fam_%s_' % who, dy=PEOPLE[who]['sh'] - 1.334); return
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
