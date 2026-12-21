# Downtown B, phase 9.10: the mall roof read as one flat slab from the rocket ride (246,000 m2 of plain colour).
#  1. Deck texture 'roofdeck' (12 m tile): 2 m membrane sheets with lap seams, staggered end laps, per-sheet tone. The deck gets world box UVs at that scale.
#  2. Walkways: 1.6 m paved strips (5 cm proud) between the three domes, starting past the dome planters.
#  3. Barrel-vault skylights in rows along the mall's long axis: curb 0.45 m, glass vault rising 1.2 m over 4.6 m,
#     glazing bars every 3 m. Kept 14 m from the facade, clear of the domes (+14 m), the AC units (8 m) and the walkways (4 m).
#  4. Dome and vault glass get a warm emission colour (the game sets its strength: 0 by day, lit at night).
# Re-runnable: removes its own objects first. Nothing above 28 m (the domes stay the highest things on the roof).
import os, math
import numpy as np
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
L = {}; exec(open(KIT + 'downtown_B/lib.py').read(), L)
bpy, bmesh, G = L['bpy'], L['bmesh'], L['G']
from mathutils import Vector
Y = 25.8
# ---- 1. texture --------------------------------------------------------------------------------------------------
T = {'KIT': KIT, 'ONLY': ['__none__']}; exec(open(KIT + 'downtown_B/tiles.py').read(), T)
pnoise, smooth, save, normal_from, uv_m, R = T['pnoise'], T['smooth'], T['save'], T['normal_from'], T['uv_m'], T['R']
def roofdeck():
    TS, SW, SL = 12.0, 2.0, 6.0
    u, v = uv_m(TS, TS)
    cu = np.floor(u / SW).astype(int) % 6
    stag = (cu % 2) * SL / 2
    vv = np.mod(v + stag, SL); cv = (np.floor(np.mod(v + stag, TS) / SL).astype(int)) % 2
    a = u - np.floor(u / SW) * SW
    lap = smooth(.0, .035, a) * smooth(.0, .02, SW - a)                 # seam along each sheet edge
    end = smooth(.0, .02, vv) * smooth(.0, .02, SL - vv)                 # end laps
    weld = np.exp(-((a - .05) / .02) ** 2) * .5                          # the welded lip beside each seam catches light
    tone = np.random.default_rng(141).random((6, 2))[cu, cv][..., None]
    base = np.array((.70, .69, .65))
    stain = smooth(.52, .68, pnoise(142, 1, 3))[..., None]
    fine = pnoise(143, 60, 300)[..., None]; streak = T['aniso_noise'](144, 4, 30, 1, 8)[..., None]
    col = base * (.95 + .07 * tone) * (.96 + .08 * fine) * (.985 + .03 * streak)
    # (no low-frequency stains: inside a 12 m tile they repeat as a blotch pattern seen from the rocket ride)
    col = col * (1 + .05 * weld[..., None])
    seam = np.array((.44, .43, .40))
    m = (lap * end)[..., None]
    col = seam + (col - seam) * (.35 + .65 * m)
    h = lap * end * .003 + weld * .002 + (fine[..., 0] - .5) * .0004
    return np.clip(col, 0, 1), h, (TS, TS)
col, h, tile = roofdeck()
files = [save('sB_roofdeck', col), save('sB_roofdeck_n', normal_from(h, tile, 1.0), srgb=False)]
L['TILES']['dtB_roofdeck'] = ('roofdeck', 12.0, 12.0); L['TROUGH']['dtB_roofdeck'] = .78
md = bpy.data.materials['dtB_roofdeck']
if 'mhB' in md: del md['mhB']
L['mat']('dtB_roofdeck')
deck = bpy.data.objects['dtB_mall_roof_deck']; L['box_uv'](deck)
# ---- glass emission (night) ---------------------------------------------------------------------------------------
gm = bpy.data.materials['dtB_domeglass']; b = gm.node_tree.nodes['Principled BSDF']
b.inputs['Emission Color'].default_value = (1.0, .78, .48, 1); b.inputs['Emission Strength'].default_value = 1.0
# ---- footprint helpers (as p2_roof) ------------------------------------------------------------------------------
c = L['coll']('dtB_mall')
for o in list(c.objects):
    if o.name.startswith(('dtB_mall_roof_sky', 'dtB_mall_roof_walk')): bpy.data.objects.remove(o, do_unlink=True)
ring = L['clean_ring'](L['DATA']['L'][76]['r'])
R_ = np.array(ring); A_ = R_; B_ = np.roll(R_, -1, 0); D_ = B_ - A_
def dist_edge(x, z):
    t = np.clip(((x - A_[:, 0]) * D_[:, 0] + (z - A_[:, 1]) * D_[:, 1]) / (D_ ** 2).sum(1), 0, 1)
    return float(np.min(np.hypot(A_[:, 0] + t * D_[:, 0] - x, A_[:, 1] + t * D_[:, 1] - z)))
def pip(x, z):
    x0, z0, x1, z1 = A_[:, 0], A_[:, 1], B_[:, 0], B_[:, 1]
    cr = ((z0 > z) != (z1 > z)) & (x < (x1 - x0) * (z - z0) / np.where(z1 == z0, 1e-12, z1 - z0) + x0); return cr.sum() % 2 == 1
def seg_d(p, a, b):
    p, a, b = np.array(p), np.array(a), np.array(b); d = b - a
    t = np.clip(np.dot(p - a, d) / max(np.dot(d, d), 1e-9), 0, 1); return float(np.linalg.norm(a + t * d - p))
def seg_seg(a, b, c_, d_):
    return min(seg_d(a, c_, d_), seg_d(b, c_, d_), seg_d(c_, a, b), seg_d(d_, a, b))
domes = []
for k in range(3):
    o = bpy.data.objects['dtB_mall_roof_dome%d_curb' % k]; me = o.data
    P = [o.matrix_world @ v.co for v in me.vertices]; cx = sum(p.x for p in P) / len(P); cz = -sum(p.y for p in P) / len(P)
    rr = max(math.hypot(p.x - cx, -p.y - cz) for p in P)
    domes.append((cx, cz, rr))
acs = [(o.matrix_world.translation.x, -o.matrix_world.translation.y) for o in bpy.data.objects
       if o.name.startswith('dtB_mall_roof_ac_') and not o.name.endswith('_src')]
# ---- 2. walkways --------------------------------------------------------------------------------------------------
pairs = sorted(((math.dist(domes[i][:2], domes[j][:2]), i, j) for i in range(3) for j in range(i + 1, 3)))[:2]
walks = []; bm = bmesh.new()
WW, WH = .8, .05
for _, i, j in pairs:
    (x0, z0, r0), (x1, z1, r1) = domes[i], domes[j]; L_ = math.dist((x0, z0), (x1, z1))
    ux, uz = (x1 - x0) / L_, (z1 - z0) / L_
    a = (x0 + ux * (r0 + 5.5), z0 + uz * (r0 + 5.5)); b_ = (x1 - ux * (r1 + 5.5), z1 - uz * (r1 + 5.5))
    if not all(pip(*p) and dist_edge(*p) > 3 for p in [a, b_] + [(a[0] + (b_[0] - a[0]) * t, a[1] + (b_[1] - a[1]) * t) for t in np.linspace(0, 1, 12)]): continue
    walks.append((a, b_))
    nx, nz = -uz * WW, ux * WW
    q = [(a[0] + nx, a[1] + nz), (b_[0] + nx, b_[1] + nz), (b_[0] - nx, b_[1] - nz), (a[0] - nx, a[1] - nz)]
    lo = [bm.verts.new(G(x, Y, z)) for x, z in q]; hi = [bm.verts.new(G(x, Y + WH, z)) for x, z in q]
    bm.faces.new(hi)
    for k in range(4): bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for f in bm.faces:
    if f.normal.z < -.5: f.normal_flip()
wk = L['from_bm']('dtB_mall_roof_walks', c, bm, 'dtB_paving'); L['box_uv'](wk); L['finish'](wk, bev=.015, seg=1)
# ---- 3. barrel-vault skylights ------------------------------------------------------------------------------------
C0 = R_.mean(0); ev, evec = np.linalg.eigh(np.cov((R_ - C0).T)); ax = evec[:, 1]; nx_ = np.array((-ax[1], ax[0]))
S_ = (R_ - C0) @ ax; W_ = (R_ - C0) @ nx_
LS, WV, RISE, CURB = 36.0, 5.0, 1.2, .45
strips = []
# (21 Dec) less regular: rows staggered by half a step, each strip 24-48 m long and shifted up to +-6 m along / 1.5 m
# across, about one in eight left out. Seeded, so a re-run gives the same roof.
rgs = np.random.default_rng(951)
for ri, w0 in enumerate(np.arange(W_.min() + 20, W_.max() - 20, 36.0)):
    for s0 in np.arange(S_.min() + 20 - 27 * (ri % 2), S_.max() - 20, 54.0):
        LSi = float(rgs.choice([24.0, 30.0, 36.0, 42.0, 48.0])); s = s0 + rgs.uniform(-6, 6); w = w0 + rgs.uniform(-1.5, 1.5)
        if rgs.random() < .12: continue
        cxz = C0 + ax * s + nx_ * w; a = cxz - ax * LSi / 2; b_ = cxz + ax * LSi / 2
        cs = [a + nx_ * WV / 2, a - nx_ * WV / 2, b_ + nx_ * WV / 2, b_ - nx_ * WV / 2, cxz]
        if not all(pip(*p) and dist_edge(*p) >= 14 for p in cs): continue
        if any(seg_d((dx, dz), a, b_) < dr + 14 for dx, dz, dr in domes): continue
        if any(seg_d(p, a, b_) < 8 for p in acs): continue
        if any(seg_seg(a, b_, np.array(p), np.array(q)) < 4 + WV / 2 for p, q in walks): continue
        if any(seg_seg(a, b_, p, q) < 6 for p, q in strips): continue      # strips in a row keep 6 m apart
        strips.append((a, b_))
def frame(a, b_):
    u = (b_ - a) / np.linalg.norm(b_ - a); n = np.array((-u[1], u[0])); return u, n
bc, bg, br = bmesh.new(), bmesh.new(), bmesh.new()
NA = 8
arc = [(WV / 2 - .2) * math.cos(t) for t in np.linspace(0, math.pi, NA + 1)], [CURB + RISE * math.sin(t) for t in np.linspace(0, math.pi, NA + 1)]
for a, b_ in strips:
    u, n = frame(a, b_)
    def P(s, w, y, bmx): p = a + u * s + n * w; return bmx.verts.new(G(float(p[0]), Y + y, float(p[1])))
    Ln = float(np.linalg.norm(b_ - a))
    # curb: rectangular ring, outer WV x Ln+.4, inner WV-.4 x Ln
    oc = [(-.2, -WV / 2), (Ln + .2, -WV / 2), (Ln + .2, WV / 2), (-.2, WV / 2)]
    ic = [(0, -WV / 2 + .2), (Ln, -WV / 2 + .2), (Ln, WV / 2 - .2), (0, WV / 2 - .2)]
    ob = [P(s, w, 0, bc) for s, w in oc]; ot = [P(s, w, CURB, bc) for s, w in oc]
    ib = [P(s, w, 0, bc) for s, w in ic]; it = [P(s, w, CURB, bc) for s, w in ic]
    for k in range(4):
        k1 = (k + 1) % 4
        bc.faces.new((ob[k], ob[k1], ot[k1], ot[k])); bc.faces.new((ot[k], ot[k1], it[k1], it[k])); bc.faces.new((it[k], it[k1], ib[k1], ib[k]))
    # glass vault: arc along w, swept from s 0 to Ln, arched end caps
    g0 = [P(0, arc[0][i], arc[1][i], bg) for i in range(NA + 1)]; g1 = [P(Ln, arc[0][i], arc[1][i], bg) for i in range(NA + 1)]
    for i in range(NA): bg.faces.new((g0[i], g0[i + 1], g1[i + 1], g1[i]))
    bg.faces.new(g0); bg.faces.new(g1[::-1])
    # ribs: every 3 m, flat bands 0.14 m wide lying 4 cm proud of the glass (read as glazing bars from above, 16 tris each)
    for s in list(np.arange(0, Ln + .01, 6.0)):                                  # (21 Dec) every 6 m: half the rib triangles
        s = min(max(s, .07), Ln - .07); rows = []
        for i in range(NA + 1):
            t = math.pi * i / NA; w = (WV / 2 - .2 + .04) * math.cos(t); y = CURB + (RISE + .04) * math.sin(t)
            if i in (0, NA): y = CURB + .02
            rows.append((P(s - .07, w, y, br), P(s + .07, w, y, br)))
        for i in range(NA): br.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))
for bmx in (bc, bg, br):
    bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces)
cu = L['from_bm']('dtB_mall_roof_sky_curbs', c, bc, 'dtB_domerib'); L['box_uv'](cu); L['finish'](cu, bev=.03, seg=1)
gl = L['from_bm']('dtB_mall_roof_sky_glass', c, bg, 'dtB_domeglass'); L['box_uv'](gl); L['finish'](gl, wn=False)
rb = L['from_bm']('dtB_mall_roof_sky_ribs', c, br, 'dtB_domerib'); L['box_uv'](rb); L['finish'](rb, wn=False)
for o in (cu, gl, rb):
    for p in o.data.polygons: p.use_smooth = o is not cu
new = [wk, cu, gl, rb]
bpy.context.view_layer.update()
bbs = {o.name: L['bb'](o) for o in new}
result = {'files': [os.path.basename(f) for f in files], 'domes': [[round(v, 1) for v in d] for d in domes], 'walks': len(walks),
          'skylights': len(strips), 'tris': L['tris'](new), 'bb': bbs,
          'lowest': min(b[1] for b in bbs.values()), 'highest': max(b[4] for b in bbs.values())}
