# "Pro" Juju (target look: stylized-realistic, painted). A clean MakeHuman (MPFB) female base fitted to HER game skeleton
# (her.glb mixamo rig, rest = bind pose) so every clip keeps working; her outfit modelled on it (white long-sleeved top with a
# scoop neck and cuffs, long dark-teal A-line skirt with big folds and a waistband, dark-brown ankle boots), long dark wavy
# hair as sculpted clumps with a middle part; face and clothes hand-painted into one atlas (paint_heroes.py).
# Scene "style_jujupro" only. PHASE letters: f fit body, c clothes, h hair, j join+atlas, b bake, v hair colours, P preview,
# x export (EXPORT=path), S shots.
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
if KIT not in sys.path: sys.path.insert(0, KIT)
import importlib, pro_hero_lib as L
importlib.reload(L)
PHASE = globals().get('PHASE', 'f')
sc = L.scene('style_jujupro')
res = {}
PRE = 'mixamorig:'

def JJ(arm, n): return arm.matrix_world @ arm.data.bones[PRE + n].head_local
def get_rig():
    arm = sc.objects.get('jjp_rig')
    if arm is None:
        new = L.import_glb(sc, os.path.join(os.path.dirname(KIT), 'her.glb'))
        arm = next(o for o in new if o.type == 'ARMATURE'); arm.name = 'jjp_rig'
        for o in new:
            if o.type == 'MESH': L.kill(o)
    for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    return arm
CHILD = {'Hips': 'Spine', 'Spine': 'Spine1', 'Spine1': 'Spine2', 'Spine2': 'Neck', 'Neck': 'Head'}
for s_ in ('Left', 'Right'):
    CHILD.update({s_ + 'Shoulder': s_ + 'Arm', s_ + 'Arm': s_ + 'ForeArm', s_ + 'ForeArm': s_ + 'Hand', s_ + 'Hand': s_ + 'HandMiddle1',
                  s_ + 'UpLeg': s_ + 'Leg', s_ + 'Leg': s_ + 'Foot', s_ + 'Foot': s_ + 'ToeBase', s_ + 'ToeBase': s_ + 'Toe_End'})
    for f_ in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'):
        for k in (1, 2, 3): CHILD[s_ + 'Hand' + f_ + str(k)] = s_ + 'Hand' + f_ + str(k + 1)

def vgw(o, prefixes):
    """per vertex summed weight of groups whose name (without the mixamo prefix) starts with any of prefixes"""
    idx = {g.index for g in o.vertex_groups if any(g.name.replace(PRE, '').startswith(p) for p in prefixes)}
    w = np.zeros(len(o.data.vertices), 'f')
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in idx: w[v.index] += g.weight
    return w
if 'f' in PHASE:
    from bl_ext.blender_org.mpfb.services.humanservice import HumanService as HS
    from bl_ext.blender_org.mpfb.services.targetservice import TargetService as TS
    from bl_ext.blender_org.mpfb.services.assetservice import AssetService as AS
    L.wipe(sc, lambda o: o.type in ('MESH', 'ARMATURE'))
    arm = get_rig()
    md = TS.get_default_macro_info_dict()
    md.update(dict(gender=0., age=.5, muscle=.5, weight=.42, height=.45, proportions=1., cupsize=.5, firmness=.6))
    md['race'] = dict(asian=.05, caucasian=.85, african=.1)
    bm = HS.create_human(scale=.1, macro_detail_dict=md); bm.name = 'jjp_base'
    # a softer, more sculpted face: oval head, fuller lips, a small straight nose, eyes a touch larger (not anime), high cheekbones
    # a pretty, softly defined stylized face: oval, high cheekbones, a narrow straight nose bridge, open almond eyes with a
    # lifted outer corner, shaped lips (cupid's bow, fuller lower lip), a small neat chin; eyes only a little larger
    F = {'head-oval': .7, 'head-age-decr': .25, 'l-eye-scale-incr': .18, 'r-eye-scale-incr': .18, 'l-eye-height2-incr': .3, 'r-eye-height2-incr': .3,
         'l-eye-corner2-up': .35, 'r-eye-corner2-up': .35, 'l-eye-corner1-up': .2, 'r-eye-corner1-up': .2,
         'mouth-lowerlip-volume-incr': .65, 'mouth-upperlip-volume-incr': .55, 'mouth-cupidsbow-incr': .7, 'mouth-angles-up': .8, 'mouth-scale-horiz-decr': .12,
         'nose-scale-horiz-decr': .35, 'nose-width1-decr': .35, 'nose-width2-decr': .25, 'nose-hump-decr': .4, 'nose-point-width-decr': .4, 'nose-point-up': .25, 'nose-volume-decr': .3,
         'l-cheek-bones-incr': .55, 'r-cheek-bones-incr': .55, 'l-cheek-volume-decr': .25, 'r-cheek-volume-decr': .25,
         'chin-width-decr': .4, 'chin-height-decr': .15, 'chin-prominent-incr': .2, 'eyebrows-angle-up': .25, 'eyebrows-trans-up': .15}
    for k, v in F.items():
        if v:
            try: TS.load_target(bm, TS.target_full_path(k), weight=v, name=None)
            except Exception as e: res.setdefault('tgt_err', []).append(k + ':' + str(e)[:60])
    rig = HS.add_builtin_rig(bm, 'mixamo', import_weights=True)
    mr = next(o for o in sc.objects if o.type == 'ARMATURE' and o is not arm)
    mr.name = 'jjp_mpfb_rig'
    # eyes (a separate low-poly mesh, painted later)
    p = AS.find_asset_absolute_path('low-poly/low-poly.mhclo', 'eyes')
    before = set(sc.objects); HS.add_mhclo_asset(p, bm, asset_type='Eyes', set_up_rigging=True, interpolate_weights=True, import_subrig=False, import_weights=True)
    eyes = [o for o in sc.objects if o not in before and o.type == 'MESH']; eyes[0].name = 'jjp_eyes'
    TS.bake_targets(bm)
    # pose the MakeHuman rig onto her skeleton: the torso keeps its natural shape (no rotation; only stretched to her spine
    # heights), arms/legs/fingers turn to her bone directions and lengths, head and neck sit on her joints
    bpy.context.view_layer.objects.active = mr
    for ob in bpy.context.view_layer.objects: ob.select_set(False)
    mr.select_set(True)
    for b in mr.data.bones: b.inherit_scale = 'NONE'
    bpy.ops.object.mode_set(mode='POSE'); order = []
    def walk(b):
        order.append(b)
        for c in b.children: walk(c)
    for b in mr.data.bones:
        if b.parent is None: walk(b)
    MP = lambda n: mr.data.bones[PRE + n].head_local
    dy = JJ(arm, 'Hips').y - MP('Hips').y
    SH = .95
    TORSO = ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'RightShoulder')
    errs = []
    for b in order:
        n = b.name.replace(PRE, '')
        if PRE + n not in arm.data.bones: continue
        h0 = b.head_local.copy(); H = JJ(arm, n); R = Matrix.Identity(4); c = CHILD.get(n)
        if 'Hand' in n and n[-1] in '1234':
            # fingers ride rigidly on the hand (her finger joints are unreliable): the same transform as the hand bone
            hb = mr.data.bones[PRE + n.split('Hand')[0] + 'Hand']; hp = mr.pose.bones[hb.name]
            pb = mr.pose.bones[b.name]; pb.matrix = hp.matrix @ hb.matrix_local.inverted() @ b.matrix_local
            bpy.context.view_layer.update(); continue
        if n in TORSO:
            if n in ('Hips', 'Spine', 'Spine1', 'Spine2'): H = Vector((H.x, h0.y + dy, H.z))
            if n == 'Head': D = (1., 1., 1.)
            elif n.endswith('Shoulder'): D = (SH, SH, SH)
            else:
                sv = (JJ(arm, c).z - JJ(arm, n).z) / max(1e-4, MP(c).z - MP(n).z); D = (SH, SH, sv)
        else:
            D = (1, 1, 1)
            if c and PRE + c in arm.data.bones and PRE + c in mr.data.bones:
                d0 = MP(c) - h0; d1 = JJ(arm, c) - H
                if d0.length > 1e-5 and d1.length > 1e-5:
                    R = d0.rotation_difference(d1).to_matrix().to_4x4(); k = d1.length / d0.length; D = (k, k, k)
                    if 'Hand' in n and n[-1] in '1234': D = (1.04, 1.04, 1.04)   # MakeHuman finger lengths, slightly larger hands
            elif b.parent is not None:
                pn = b.parent.name.replace(PRE, ''); pb_ = mr.pose.bones[b.parent.name]
                R = (pb_.matrix.to_3x3().normalized() @ b.parent.matrix_local.to_3x3().inverted()).to_4x4()
        pb = mr.pose.bones[b.name]
        pb.matrix = Matrix.Translation(H) @ R @ Matrix.Diagonal((*D, 1)) @ Matrix.Translation(-h0) @ b.matrix_local
        bpy.context.view_layer.update(); errs.append((pb.head - H).length)
    bpy.ops.object.mode_set(mode='OBJECT')
    res['fit_err'] = max(errs)
    for o in [bm] + eyes:
        for m in list(o.modifiers):
            if m.type == 'ARMATURE':
                with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier=m.name)
        o.parent = None
    # keep only the body (drop helper geometry)
    me = bm.data; gi = bm.vertex_groups['body'].index
    keep = np.zeros(len(me.vertices), bool)
    for v in me.vertices:
        for g in v.groups:
            if g.group == gi and g.weight > .5: keep[v.index] = True
    b_ = bmesh.new(); b_.from_mesh(me); b_.verts.ensure_lookup_table()
    bmesh.ops.delete(b_, geom=[v for v in b_.verts if not keep[v.index]], context='VERTS'); b_.to_mesh(me); b_.free()
    for m in list(bm.modifiers): bm.modifiers.remove(m)
    L.kill(mr)
    for o in [bm] + eyes: L.bind(o, arm)
    for o in [bm] + eyes:
        for p in o.data.polygons: p.use_smooth = True
    # finger weights go to the hand bone (the hand is rigid in the game, like the cartoon version)
    for S_ in ('Left', 'Right'):
        hg = bm.vertex_groups.get(PRE + S_ + 'Hand') or bm.vertex_groups.new(name=PRE + S_ + 'Hand')
        fg = {g.index for g in bm.vertex_groups if g.name.startswith(PRE + S_ + 'Hand') and g.name[-1] in '1234'}
        for v in bm.data.vertices:
            w = sum(g.weight for g in v.groups if g.group in fg)
            if w > 0: hg.add([v.index], w, 'ADD')
        for gi in sorted(fg, reverse=True): bm.vertex_groups.remove(bm.vertex_groups[gi])
    # slightly larger hands; then the heroic build: legs 8% longer (rig rest changes, the game drives a copy of this rig)
    for S_ in ('Left', 'Right'):
        L.scale_region(bm, np.clip(vgw(bm, (S_ + 'Hand',)), 0, 1), JJ(arm, S_ + 'Hand'), 1.08)
    res['dleg'] = L.lengthen_legs(sc, arm, [bm] + eyes, 1.08, PRE)
    # landmarks for the painter
    import json
    ev = L.verts(eyes[0]); meta = {}
    for sx in (1, -1):
        q = ev[(ev[:, 0] - .0037) * sx > 0]; f = q[np.argmin(q[:, 1])]; meta['eye%d' % sx] = [float(x) for x in f]
    li = bm.vertex_groups['lips'].index; lp = np.array([v.co[:] for v in bm.data.vertices if any(g.group == li and g.weight > .5 for g in v.groups)])
    meta['lips'] = [float(lp[:, 0].mean()), float(lp[:, 2].min()), float(lp[:, 2].max()), float(lp[:, 0].min()), float(lp[:, 0].max()), float(lp[:, 1].min())]
    meta['head'] = list(JJ(arm, 'Head'))
    json.dump(meta, open(L.OUT + '/jj_meta.json', 'w')); res['meta'] = meta
    res['tris'] = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in [bm] + eyes}
def shell(name, src, vmask, off, smooth=2, offs=None):
    """a garment shell: the faces of src whose vertices are all in vmask, pushed out along the normals (off may vary per vertex)"""
    me = src.data; bmb = bmesh.new(); bmb.from_mesh(me); bmb.verts.ensure_lookup_table()
    dead = [f for f in bmb.faces if not all(vmask[v.index] for v in f.verts)]
    bmesh.ops.delete(bmb, geom=dead, context='FACES')
    bmb.verts.ensure_lookup_table(); bmb.normal_update()
    oi = [v.index for v in bmb.verts]
    bmesh.ops.delete(bmb, geom=[v for v in bmb.verts if not v.link_faces], context='VERTS'); bmb.verts.ensure_lookup_table()
    # remember the source vertex of every shell vertex (for weights): via a float layer
    for dl in list(bmb.verts.layers.deform.values()): bmb.verts.layers.deform.remove(dl)   # no stale weights (they index the body's groups)
    nm = bpy.data.meshes.new(name); bmb.to_mesh(nm); bmb.free()
    o = bpy.data.objects.new(name, nm); sc.collection.objects.link(o)
    # smooth the shell a little (no body detail under cloth), then push out
    co = L.verts(o); 
    bm2 = bmesh.new(); bm2.from_mesh(nm); bm2.verts.ensure_lookup_table()
    nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm2.verts]; bnd = np.array([v.is_boundary for v in bm2.verts]); bm2.free()
    for _ in range(smooth):
        avg = np.array([co[n].mean(0) if n else co[i] for i, n in enumerate(nb)]); co = np.where(bnd[:, None], co, co * .5 + avg * .5)
    # the cut edges (neckline, cuffs) become smooth curves: average along the boundary only (no spikes)
    bn = [[j for j in n if bnd[j]] if bnd[i] else [] for i, n in enumerate(nb)]
    for _ in range(8):
        avg = np.array([co[n].mean(0) if len(n) == 2 else co[i] for i, n in enumerate(bn)]); co = np.where(bnd[:, None], co * .4 + avg * .6, co)
    L.set_verts(o, co); nm.update()
    no = L.normals(o)
    ctr = co.mean(0); rad = co - ctr; rad[:, 2] = 0
    if (no[:, :2] * rad[:, :2]).sum() < 0: no = -no   # point the push outwards whatever the source winding
    d = off if offs is None else offs(co)
    co = co + no * (np.asarray(d)[:, None] if np.ndim(d) else d); L.set_verts(o, co)
    for p in nm.polygons: p.use_smooth = True
    return o, nb, bnd
if 'c' in PHASE:
    arm = get_rig(); body = sc.objects['jjp_base']
    L.wipe(sc, lambda o: o.name.startswith('jjp_c_'))
    full = body.copy(); full.data = body.data.copy(); full.name = 'jjp_c_full'; sc.collection.objects.link(full)
    co = L.verts(body)
    wHead = vgw(body, ('Head', 'Neck')); wHand = vgw(body, ('LeftHand', 'RightHand')); wLeg = vgw(body, ('LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg'))
    wFoot = vgw(body, ('LeftFoot', 'RightFoot', 'LeftToe', 'RightToe'))
    NK = JJ(arm, 'Neck'); HP = JJ(arm, 'Hips'); SP2 = JJ(arm, 'Spine2')
    WAIST = JJ(arm, 'Spine').z + .02          # the skirt's waistband top (high-waisted)
    # ---- white top: torso + arms down to the wrists, a small scoop at the front
    neck_line = lambda p: (NK.z - .035 - .045 * np.clip((-(p[:, 1] - NK.y) - .0) / .08, 0, 1) * np.clip(1 - np.abs(p[:, 0]) / .07, 0, 1))
    wArm = vgw(body, ('LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftShoulder', 'RightShoulder'))
    topm = ((co[:, 2] > WAIST - .07) | (wArm > .4)) & (wHead < .5) & (wHand < .35) & (co[:, 2] < neck_line(co))
    topm &= ~((wLeg > .5))
    def top_off(c):
        o_ = np.full(len(c), .0045)
        o_ += .004 * np.clip((WAIST + .06 - c[:, 2]) / .1, 0, 1)            # a little looser at the waist
        return o_
    top, tnb, tbnd = shell('jjp_c_top', body, topm, 0, 3, top_off)
    # big readable folds: bunching on the inner elbows and above the waist, soft diagonal pulls from the bust
    tco = L.verts(top); tno = L.normals(top)
    for S_, sg in (('Left', 1), ('Right', -1)):
        e = np.array(JJ(arm, S_ + 'ForeArm')); h = np.array(JJ(arm, S_ + 'Hand')); a = np.array(JJ(arm, S_ + 'Arm'))
        for (p0, p1, amp, k) in ((a, e, .0035, 45.), (e, h, .003, 55.)):
            d = p1 - p0; L_ = np.linalg.norm(d); d /= L_; t = (tco - p0) @ d
            rad = np.linalg.norm((tco - p0) - np.outer(t, d), axis=1); near = (t > -.02) & (t < L_ + .02) & (rad < .09)
            ang = np.arctan2(tco[:, 1] - p0[1], (tco[:, 0] - p0[0]) * sg)
            wave = np.sin(t * k + ang * 2.) * np.exp(-((t - L_) / .07) ** 2 if p1 is e else -((t - L_) / .09) ** 2)
            tco += tno * (amp * wave * near)[:, None]
    wW = np.exp(-((tco[:, 2] - WAIST) / .07) ** 2) * (np.abs(tco[:, 0]) < .18)
    tco[:, 0] *= 1 - .07 * wW; tco[:, 1] = SP2.y + (tco[:, 1] - SP2.y) * (1 - .05 * wW)
    wz = (tco[:, 2] - (WAIST - .07)); band = np.clip(1 - wz / .12, 0, 1)
    tco += tno * (.003 * np.sin(np.arctan2(tco[:, 1], tco[:, 0]) * 9) * band)[:, None]
    L.set_verts(top, tco)
    # ---- the long A-line skirt with big soft folds and a waistband
    ring = co[(np.abs(co[:, 2] - WAIST) < .02) & (wHead < .1) & (wHand < .1) & (wArm < .1)]
    cx, cy = float(ring[:, 0].mean()), float(ring[:, 1].mean())
    rx = (float(np.abs(ring[:, 0] - cx).max()) + .012) * .93; ry = (float(np.abs(ring[:, 1] - cy).max()) + .012) * .95
    hips_r = co[(np.abs(co[:, 2] - (HP.z - .06)) < .03) & (wHand < .1) & (wArm < .1)]
    hx_ = float(np.abs(hips_r[:, 0] - cx).max()) + .022; hy_ = float(np.abs(hips_r[:, 1] - cy).max()) + .022
    HEM = .17; NS = 96; rings = []
    zs = [WAIST + .01, WAIST - .02, WAIST - .05, HP.z - .02, HP.z - .07, HP.z - .13, .8, .72, .64, .56, .48, .40, .33, .27, .22, HEM]
    for j, z in enumerate(zs):
        t = (WAIST - z) / (WAIST - HEM)
        if z >= HP.z - .02: ax, ay = rx + (hx_ - rx) * min(1, (WAIST - z) / max(.01, WAIST - HP.z + .02)), ry + (hy_ - ry) * min(1, (WAIST - z) / max(.01, WAIST - HP.z + .02))
        else:
            k = (HP.z - .02 - z) / (HP.z - .02 - HEM); ax = hx_ + .17 * k ** 1.15; ay = hy_ + .15 * k ** 1.15
        fold = .06 * max(0, (t - .12) / .88) ** 1.1
        rings.append((z, ax, ay, fold))
    sv = []; sf = []
    for j, (z, ax, ay, fold) in enumerate(rings):
        for i in range(NS):
            a = math.tau * i / NS
            f = fold * (.7 * math.sin(a * 9 + .6) + .3 * math.sin(a * 5 + 1.7))
            sv.append((cx + (ax + f) * math.cos(a), cy + (ay + f) * math.sin(a), z + (.008 * math.sin(a * 9 + .6) if j == len(rings) - 1 else 0)))
    for j in range(len(rings) - 1):
        for i in range(NS):
            a_ = j * NS + i; b_ = j * NS + (i + 1) % NS; sf.append((a_, b_, b_ + NS, a_ + NS))
    # hem: turn the cloth inwards (thickness) so the edge reads
    base = (len(rings) - 1) * NS; k0 = len(sv)
    for i in range(NS):
        x, y, z = sv[base + i]; dx, dy = x - cx, y - cy; l = math.hypot(dx, dy)
        sv.append((cx + dx * (1 - .012 / l), cy + dy * (1 - .012 / l), z + .006))
    for i in range(NS): a_ = base + i; b_ = base + (i + 1) % NS; sf.append((b_, a_, k0 + i, k0 + (i + 1) % NS))
    sk = L.raw(sc, 'jjp_c_skirt_raw', sv, sf)
    for p in sk.data.polygons: p.use_smooth = True
    sk.name = 'jjp_c_skirt'; skirt = sk
    # waistband: a smooth band over the skirt top
    wv = []; wf = []
    for j, z in enumerate((WAIST + .016, WAIST + .004, WAIST - .03, WAIST - .042)):
        e = .004 if j in (1, 2) else 0.
        for i in range(48):
            a = math.tau * i / 48; wv.append((cx + (rx + .006 + e) * math.cos(a), cy + (ry + .006 + e) * math.sin(a), z))
    for j in range(3):
        for i in range(48): a_ = j * 48 + i; b_ = j * 48 + (i + 1) % 48; wf.append((a_, b_, b_ + 48, a_ + 48))
    wb = L.raw(sc, 'jjp_c_band', wv, wf)
    for p in wb.data.polygons: p.use_smooth = True
    # ---- ankle boots: the feet and ankles, a flat sole and a block heel
    bootm = (co[:, 2] < .30) & (wLeg + wFoot > .3)
    boot, bnb, bbnd = shell('jjp_c_boots', body, bootm, .005, 2)
    md_ = boot.modifiers.new('d', 'DECIMATE'); md_.ratio = .55
    boot = L.evaluated(boot, 'jjp_c_boots2'); L.kill(sc.objects['jjp_c_boots']); boot.name = 'jjp_c_boots'
    bco = L.verts(boot)
    for S_ in ('Left', 'Right'):
        F_ = np.array(JJ(arm, S_ + 'Foot')); T_ = np.array(JJ(arm, S_ + 'ToeBase'))
        side = (bco[:, 0] - 0) * (1 if S_ == 'Left' else -1) > 0
        heel = side & (bco[:, 1] > F_[1] - .03) & (bco[:, 2] < F_[2] - .02)
        bco[heel, 2] = np.minimum(bco[heel, 2], np.maximum(0., bco[heel, 2] - .05))
        low = side & (bco[:, 2] < .025); bco[low, 2] = np.maximum(bco[low, 2] - .012, 0.)
    L.set_verts(boot, bco)
    # ---- the body: keep only what shows (head, neck, the scoop of the chest, hands)
    showm = (wHead > .3) | (wHand > .3) | ((co[:, 2] > neck_line(co) - .012) & (np.abs(co[:, 0]) < .085) & (co[:, 1] < NK.y + .01) & (co[:, 2] > WAIST + .1))
    bmb = bmesh.new(); bmb.from_mesh(body.data); bmb.verts.ensure_lookup_table()
    bmesh.ops.delete(bmb, geom=[f for f in bmb.faces if not any(showm[v.index] for v in f.verts)], context='FACES')
    bmesh.ops.delete(bmb, geom=[v for v in bmb.verts if not v.link_faces], context='VERTS')
    bmb.to_mesh(body.data); bmb.free()
    co2 = L.verts(body); dg = body.vertex_groups.new(name='jjp_dec')
    fz = [i for i in range(len(co2)) if not (co2[i][2] > NK.z + .05 and co2[i][1] < NK.y - .02)]
    dg.add(fz, 1., 'REPLACE')
    md_ = body.modifiers.new('dec', 'DECIMATE'); md_.ratio = .55; md_.vertex_group = 'jjp_dec'; md_.vertex_group_factor = 1.
    body.modifiers.move(len(body.modifiers) - 1, 0)
    with bpy.context.temp_override(object=body, active_object=body): bpy.ops.object.modifier_apply(modifier='dec')
    body.vertex_groups.remove(body.vertex_groups['jjp_dec'])
    bmb = bmesh.new(); bmb.from_mesh(body.data); bmb.verts.ensure_lookup_table()
    # smooth away the little step at the base of the neck (from fitting the neck to her skeleton)
    bmb.verts.ensure_lookup_table()
    for _ in range(6):
        upd = {}
        for v in bmb.verts:
            if NK.z - .06 < v.co.z < NK.z + .03 and not v.is_boundary and abs(v.co.x) < .09:
                nb = [e.other_vert(v).co for e in v.link_edges]; upd[v] = sum(nb, Vector()) / len(nb)
        for v, c_ in upd.items(): v.co = v.co * .5 + c_ * .5
    bmb.to_mesh(body.data); bmb.free()
    # weights: shells copy the body's nearest weights; the skirt mostly follows the hips with a little of each thigh
    # trims: a rolled edge along the neckline and the cuffs (hides the cut edge, reads as a real hem)
    bm3 = bmesh.new(); bm3.from_mesh(top.data); bm3.verts.ensure_lookup_table()
    bedges = [e for e in bm3.edges if e.is_boundary]; adj = {}
    for e in bedges:
        a_, b_ = e.verts[0].index, e.verts[1].index; adj.setdefault(a_, []).append(b_); adj.setdefault(b_, []).append(a_)
    tco = L.verts(top); seen = set(); prims = []
    for st_ in list(adj):
        if st_ in seen: continue
        loop = [st_]; seen.add(st_); cur = st_
        while True:
            nx = [n for n in adj[cur] if n not in seen]
            if not nx: break
            cur = nx[0]; loop.append(cur); seen.add(cur)
        if len(loop) < 8: continue
        P_ = [Vector(tco[i]) for i in loop]; zc = sum(p.z for p in P_) / len(P_)
        if zc < WAIST - .02: continue          # the waist edge is under the skirt
        P_ = P_[::2] + [P_[0]]
        for _ in range(2): P_ = [P_[0]] + [(P_[k - 1] + P_[k] * 2 + P_[k + 1]) / 4 for k in range(1, len(P_) - 1)] + [P_[-1]]
        prims.append(L.tube(P_, [.0055] * len(P_), 7))
    bm3.free()
    if prims:
        v_, f_ = L.join(prims); trim = L.raw(sc, 'jjp_c_trim', v_, f_)
        for p in trim.data.polygons: p.use_smooth = True
        L.copy_weights_nearest(trim, full); L.bind(trim, arm)
    for o in (top, boot, wb): L.copy_weights_nearest(o, full)
    L.kill(full)
    # skirt: hips at the waist, then a share of each thigh that grows towards the hem (so it sways, never splits)
    sco = L.verts(skirt); wm = []
    for p in sco:
        t = min(1., max(0., (WAIST - .03 - p[2]) / (WAIST - .03 - .45))); t = t * t * (3 - 2 * t)
        lst = [(PRE + 'Hips', 1.)]
        if t > 0:
            for S_, sg in (('Left', 1), ('Right', -1)):
                f = min(1., max(0., (p[0] - cx) * sg / .16 + .5)); f = f * f * (3 - 2 * f)
                if f > 0: lst.append((PRE + S_ + 'UpLeg', .3 * t * f))
            tot = sum(w for _, w in lst[1:]); lst[0] = (PRE + 'Hips', 1. - tot)
        wm.append(lst)
    L.set_weights(skirt, wm)
    for o in (top, boot, wb, skirt): L.bind(o, arm)
    res['tris'] = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in sc.objects if o.type == 'MESH'}
    res['waist'] = WAIST; res['hem'] = HEM
    import json; mf = L.OUT + '/jj_meta.json'; meta = json.load(open(mf)); meta['waist'] = WAIST; json.dump(meta, open(mf, 'w'))
ribbon = L.ribbon
if 'h' in PHASE:
    arm = get_rig(); body = sc.objects['jjp_base']; top = sc.objects['jjp_c_top']
    L.wipe(sc, lambda o: o.name.startswith('jjp_h_'))
    random.seed(11)
    HJ = JJ(arm, 'Head'); NK = JJ(arm, 'Neck'); SP2 = JJ(arm, 'Spine2')
    bco = L.verts(body)
    headv = bco[(bco[:, 2] > HJ.z + .02)]
    C = Vector((float(headv[:, 0].mean()), float((headv[:, 1].min() + headv[:, 1].max()) / 2 + .008), float(HJ.z + .088)))
    cv = []; cf = []
    for o in (body, top):
        k = len(cv); cv += [Vector(x) for x in L.verts(o)]; cf += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
    bvh = BVHTree.FromPolygons(cv, cf)
    def push_out(p, clear):
        q, n, _, d = bvh.find_nearest(p, .25)
        if q is None: return p, Vector((0, 0, 1))
        if (p - q).dot(n) < 0 or d < clear: return q + n * clear, n
        return p, n
    def head_pt(th, ph, side, r):
        return C + Vector((math.sin(th) * math.sin(ph) * side, -math.sin(th) * math.cos(ph), math.cos(th))) * r
    rh = .104
    clumps = []
    # (start azimuth at the part, azimuth at ear level, length below the ears, kind) ; 0 front .. pi back
    PLAN = [(.35, 1.30, .36, 'front'), (.62, 1.42, .40, 'front'), (.95, 1.62, .50, 'side'), (1.25, 1.85, .56, 'back'), (1.6, 2.1, .60, 'back'),
            (1.95, 2.35, .62, 'back'), (2.3, 2.6, .62, 'back'), (2.65, 2.85, .60, 'back'), (2.95, 3.05, .58, 'back')]
    for side in (1, -1):
        for (p0, p1, length, kind) in PLAN:
            for layer in (0, 1):
                if layer and kind == 'front': continue
                j0 = random.uniform(-.05, .05); pa = p0 + j0 + .12 * layer; pb = min(3.1, p1 + j0 + .1 * layer)
                pts = []; th0 = .02 + .06 * layer
                for k in range(7):
                    u = k / 6.; th = th0 + (1.78 - th0) * u; ph = pa + (pb - pa) * (u * u * (3 - 2 * u))
                    pts.append(head_pt(th, ph, side, rh + .005 * layer + .008 * math.sin(u * math.pi) + .009 * max(0., 1 - u * 1.6)))
                # below the ears: march down step by step, staying just outside the body and the top
                L0 = length * random.uniform(.93, 1.05); nseg = 11; step = L0 / nseg
                fw = Vector((0, -1, 0)) if kind == 'front' else (Vector((0, 1, 0)) if kind == 'back' else Vector((0, 0, 0)))
                p = pts[-1].copy(); cl = .012 + .005 * layer
                for k in range(1, nseg + 1):
                    t = k / nseg
                    d = Vector((0, 0, -1)) + fw * (.35 * max(0, .6 - t)) + Vector((p.x - C.x, 0, 0)).normalized() * .12 * max(0, .5 - t)
                    p = p + d.normalized() * step
                    p, n = push_out(p, cl); pts.append(p.copy())
                per = random.uniform(.10, .13); ph0 = random.uniform(0, 6.28); amp = .014 + .004 * layer
                for k in range(7, len(pts)):
                    t = (k - 6) / (len(pts) - 7); tan = Vector((-(pts[k].y - C.y), pts[k].x - C.x, 0)).normalized()
                    pts[k] = pts[k] + tan * amp * min(1, t * 1.8) * math.sin((pts[6].z - pts[k].z) / per * math.tau + ph0)
                ns = []
                for it in range(3):
                    for k in range(len(pts)):
                        pp, n = push_out(pts[k], cl * (.75 if k < 7 else 1.)); pts[k] = pp
                        if it == 2: ns.append(n)
                    if it < 2:   # smooth the path (no kinks), the ends stay
                        pts = [pts[0]] + [pts[k - 1] * .25 + pts[k] * .5 + pts[k + 1] * .25 for k in range(1, len(pts) - 1)] + [pts[-1]]
                sides_ = []
                for k in range(len(pts)):
                    dd = pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]
                    rad = Vector((pts[k].x - C.x, pts[k].y - C.y, 0)); nn = (ns[k] * .5 + rad.normalized() * .5) if rad.length > 1e-6 else ns[k]
                    sv_ = nn.cross(dd); sv_ = sv_.normalized() if sv_.length > 1e-6 else Vector((1, 0, 0))
                    if sides_ and sv_.dot(sides_[-1]) < 0: sv_ = -sv_
                    sides_.append(sv_)
                for _ in range(2):
                    sides_ = [sides_[0]] + [(sides_[k - 1] + sides_[k] * 2 + sides_[k + 1]).normalized() for k in range(1, len(sides_) - 1)] + [sides_[-1]]
                # the waves, after the smoothing: side to side along the clump's own width, growing to the tips
                wper = random.uniform(.09, .12); wph = random.uniform(0, 6.28)
                for k in range(7, len(pts)):
                    t = (k - 6) / (len(pts) - 7)
                    pts[k] = pts[k] + sides_[k] * (.017 * min(1, t * 1.7)) * math.sin((pts[6].z - pts[k].z) / wper * math.tau + wph)
                N_ = len(pts); w = []; th_ = []
                for k in range(N_):
                    t = k / (N_ - 1); w.append((.032 if kind != 'front' else .026) * (1 - .6 * t ** 1.6) * (.8 if k == 0 else 1.)); th_.append(.0085 * (1 - .45 * t))
                clumps.append((pts, w, th_, sides_, side, pa, kind == 'front'))
    V = []; Fc = []; aux = []; UVL = []
    for ci, (pts, w, th_, sides_, side, ph2, front) in enumerate(clumps):
        v, f, uv = ribbon(pts, w, th_, sides_, 8)
        k = len(V); V += v; Fc += [tuple(i + k for i in ff) for ff in f]; tone = random.random(); UVL += uv
        aux += [(tone, u[1], u[0]) for u in uv]
    # an inner cap + back panel so nothing shows between clumps
    cap = []
    for th_i in range(7):
        for ph_i in range(16):
            th = .05 + 1.6 * th_i / 6; ph = math.pi * ph_i / 15
            for side in (1, -1): cap.append(head_pt(th, ph, side, rh - .006))
    # a thin dark cap on the top of the head: no scalp shows at the parting or between clumps
    bmc = bmesh.new(); bmc.from_mesh(body.data); bmc.verts.ensure_lookup_table()
    topv = {v.index for v in bmc.verts if (v.co - C).length > 0 and v.co.z > C.z + .01 and not (v.co.y < C.y - .06 and v.co.z < C.z + .075)}
    bmesh.ops.delete(bmc, geom=[f for f in bmc.faces if not all(v.index in topv for v in f.verts)], context='FACES')
    bmesh.ops.delete(bmc, geom=[v for v in bmc.verts if not v.link_faces], context='VERTS')
    for dl in list(bmc.verts.layers.deform.values()): bmc.verts.layers.deform.remove(dl)
    bmc.normal_update()
    for v in bmc.verts: v.co = v.co + v.normal * .003
    bmc.verts.index_update(); k0 = len(V)
    V += [tuple(v.co) for v in bmc.verts]; Fc += [tuple(v.index + k0 for v in f.verts) for f in bmc.faces]; bmc.free()
    UVL += [((x[0] - C.x) * 3 + 2., (x[1] - C.y) * 3 + .5) for x in V[k0:]]; aux += [(.5, 0., .25)] * (len(V) - k0)
    ho = L.raw(sc, 'jjp_h_hair', V, Fc)
    L.set_uv_from_verts(ho, 'UVMap', UVL)
    ca = ho.data.color_attributes.new('aux', 'FLOAT_COLOR', 'POINT')
    for i, a in enumerate(aux): ca.data[i].color = (a[0], a[1], a[2], 1.)
    for p in ho.data.polygons: p.use_smooth = True
    # an under-layer: the scalp offset, dark, fills the gaps at the part and between clumps
    sm = bco[:, 2] > 0
    scalp_idx = [i for i in range(len(bco)) if (Vector(bco[i]) - C).length > .0 and bco[i][2] > C.z - .035 and not (bco[i][1] < C.y - .055 and bco[i][2] < C.z + .06) ]
    wm = []
    hco = L.verts(ho)
    for p in hco:
        z = p[2]; t = min(1., max(0., (NK.z + .03 - z) / .12)); u = min(1., max(0., (SP2.z + .02 - z) / .25))
        lst = [(PRE + 'Head', 1 - t)]
        if t > 0: lst.append((PRE + 'Spine2', t * (1 - u))); 
        if t > 0 and u > 0: lst.append((PRE + 'Spine1', t * u))
        wm.append(lst)
    L.set_weights(ho, wm); L.bind(ho, arm)
    res['hair_tris'] = sum(len(p.vertices) - 2 for p in ho.data.polygons); res['clumps'] = len(clumps)
    res['C'] = list(C)
PARTS = [('jjp_base', 'jjp_skin', '#f2cbb2'), ('jjp_eyes', 'jjp_eye', '#ffffff'), ('jjp_c_top', 'jjp_top', '#f4f1ea'),
         ('jjp_c_trim', 'jjp_top', '#f4f1ea'), ('jjp_c_skirt', 'jjp_skirt', '#25484c'), ('jjp_c_band', 'jjp_skirt', '#25484c'), ('jjp_c_boots', 'jjp_boot', '#4a2d22'), ('jjp_h_hair', 'jjp_hair', '#1a1210')]
if 'j' in PHASE:
    arm = get_rig(); HJ = JJ(arm, 'Head'); NK = JJ(arm, 'Neck')
    objs = []; mats = {}
    for on, mn, col in PARTS:
        o = sc.objects[on]
        m = bpy.data.materials.get(mn) or bpy.data.materials.new(mn); m.use_nodes = True; N = m.node_tree.nodes
        if 'src' not in N: N.new('ShaderNodeRGB').name = 'src'
        c = tuple(int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)); N['src'].outputs[0].default_value = (*[x ** 2.2 for x in c], 1)
        o.data.materials.clear(); o.data.materials.append(m)
        if on != 'jjp_h_hair' and (not o.data.uv_layers or on in ('jjp_c_skirt', 'jjp_c_band', 'jjp_eyes', 'jjp_c_trim')):
            for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
            if on != 'jjp_h_hair': L.smart_uv(o, 'UVMap', 66)
            else: o.data.uv_layers.new(name='UVMap')
        u0 = o.data.uv_layers[0]; u0.name = 'UVMap'
        for u in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(u)
        a = o.data.uv_layers.new(name='atlas'); src = o.data.uv_layers['UVMap'].data
        for i in range(len(src)): a.data[i].uv = src[i].uv
        objs.append(o)
    fac = {'jjp_h_hair': lambda c: .6, 'jjp_base': lambda c: 4.0 if (c.z > HJ.z - .02 and c.y < HJ.y - .03) else (1.6 if c.z > NK.z - .03 else 1.15),
           'jjp_eyes': lambda c: (1.6 if c.y < -.09 else .3), 'jjp_c_top': lambda c: .85, 'jjp_c_trim': lambda c: .5, 'jjp_c_skirt': lambda c: .6, 'jjp_c_band': lambda c: .7, 'jjp_c_boots': lambda c: .8}
    for o in objs:
        if o.name in fac: L.normalize_density(o, 'atlas', fac[o.name], small=(0 if o.name == 'jjp_h_hair' else 3e-4))
    # one material slot per part (order = part id)
    slots = []
    for on, mn, col in PARTS:
        if mn not in slots: slots.append(mn)
    for o in objs:
        mn = o.data.materials[0].name; o.data.materials.clear()
        for s_ in slots: o.data.materials.append(bpy.data.materials[s_])
        for p in o.data.polygons: p.material_index = slots.index(mn)
    for ob in sc.objects: ob.select_set(False)
    for o in objs: o.select_set(True)
    base = objs[0]; bpy.context.view_layer.objects.active = base
    with bpy.context.temp_override(active_object=base, object=base, selected_objects=objs, selected_editable_objects=objs):
        bpy.ops.object.join()
    base.name = 'jjp'
    L.pack(base, 'atlas', .003)
    base.data.uv_layers['UVMap'].active_render = True; base.data.uv_layers.active = base.data.uv_layers['atlas']
    res['joined'] = sum(len(p.vertices) - 2 for p in base.data.polygons); res['slots'] = slots
if 'b' in PHASE:
    o = sc.objects['jjp']
    res['bake'] = L.bake_maps(sc, o, globals().get('SIZE', 1024), L.OUT + '/jj', kinds=tuple(globals().get('KINDS', ('col', 'pos', 'nrm', 'part', 'aux', 'ao'))))
if 'v' in PHASE:
    # long dark-brown hair painted per vertex: darker roots and undersides, warm mid-lengths, a soft painted sheen band
    o = sc.objects['jjp']; me = o.data; arm = get_rig(); HJ = JJ(arm, 'Head')
    ca = me.color_attributes.get('hcol') or me.color_attributes.new('hcol', 'BYTE_COLOR', 'POINT')
    aux = me.color_attributes['aux']; n = len(me.vertices); slots = [m.name for m in me.materials]; hid = slots.index('jjp_hair')
    hv = np.zeros(n, bool)
    for p in me.polygons:
        if p.material_index == hid: hv[list(p.vertices)] = True
    A = np.empty(n * 4, 'f'); aux.data.foreach_get('color', A); A = A.reshape(n, 4)
    No = L.normals(o); Co = L.verts(o)
    def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    tone = A[:, 0]; t = A[:, 1]; ar = A[:, 2]           # t along the clump (0 root .. 1 tip), ar around its section
    base = hx('#261a14'); mid = hx('#4a3024'); hl = hx('#94705a')
    c = base[None] * (1 - t[:, None] * .6) + mid[None] * (t[:, None] * .6)
    c = c * (.82 + .3 * tone[:, None])
    edge = np.abs(np.cos(ar * math.tau))                   # the clump's two thin edges
    c = c * (1 - .35 * edge[:, None] ** 3)
    under = np.clip(-No[:, 2], 0, 1); c = c * (1 - .35 * under[:, None])
    Lg = np.array([.2, -.5, .84]); Lg /= np.linalg.norm(Lg); nl = No @ Lg
    # a sheen band on the crown and a softer one on each wave crest
    z = Co[:, 2]; band = np.exp(-((z - (HJ.z + .14)) / .03) ** 2) + .45 * np.clip(np.sin(z * 55 + tone * 6), 0, 1) ** 4 * (z < HJ.z)
    sh = np.clip((nl - .2) / .45, 0, 1) * np.clip(band * 1.3, 0, 1) * (1 - edge) ** 1.5
    c = c * (1 - sh[:, None] * .7) + hl[None] * sh[:, None] * .7
    col = np.ones((n, 4), 'f'); col[hv, :3] = lin(np.clip(c[hv], 0, 1))
    ca.data.foreach_set('color', col.ravel()); me.color_attributes.active_color = ca
if 'P' in PHASE:
    o = sc.objects['jjp']; L.white_hcol(o); img = globals().get('ATLAS', L.OUT + '/jj_atlas.png')
    m = L.atlas_material('jjp_preview', img)
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0
if 'x' in PHASE:
    o = sc.objects['jjp']; arm = get_rig()
    res['export'] = L.export_glb(sc, o, arm, EXPORT, globals().get('ATLAS', L.OUT + '/jj_atlas.jpg'))
if 'H' in PHASE:
    arm = get_rig(); h = JJ(arm, 'LeftHand')
    res['shots'] = L.shoot(sc, [('jjp_hand', tuple(h + Vector((.05, -.35, .05))), tuple(h + Vector((0, 0, -.06))), 60)], L.OUT + '/look', (600, 600))
if 'S' in PHASE:
    arm = get_rig(); Hd = JJ(arm, 'Head')
    res['shots'] = L.shoot(sc, L.std_shots(Hd.z + .07, globals().get('TAG', 'jjp')), L.OUT + '/look', (700, 900))
result = res
