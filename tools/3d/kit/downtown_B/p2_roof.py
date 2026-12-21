# Downtown B, part 2.3: the mall roof. Deck at 25.8 (inside the parapet), three ribbed skylight domes placed at the
# points farthest from the facade (>= 20 m in, >= 90 m apart), raised roof-garden planters and air-con units (one mesh,
# linked copies). Nothing above 34 m.
import os, math
import numpy as np
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
L = {}; exec(open(KIT + 'downtown_B/lib.py').read(), L)
bpy, bmesh, G = L['bpy'], L['bmesh'], L['G']
from mathutils import Vector
L['TILES'].update({'dtB_mallstone': ('mallstone', 2.4, 2.4)}); L['TROUGH'].update({'dtB_mallstone': .55})
L['FACT'].update({'dtB_roofdeck': ((.62, .60, .56), .8, 0, {}), 'dtB_domeglass': ((.30, .52, .68), .08, 0, {'coat': .6}),
                  'dtB_domerib': ((.86, .84, .80), .4, 0, {}), 'dtB_acbody': ((.78, .78, .76), .5, 0, {}),
                  'dtB_acfan': ((.18, .18, .19), .45, .6, {})})
c = L['coll']('dtB_mall'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith('dtB_mall_roof')]
ring = L['clean_ring'](L['DATA']['L'][76]['r'])
Y = 25.8
# deck: the footprint polygon, triangulated
bm = bmesh.new(); vs = [bm.verts.new(G(x, Y, z)) for x, z in ring]
f = bm.faces.new(vs); f.normal_update()
if f.normal.z < 0: f.normal_flip()
bmesh.ops.triangulate(bm, faces=[f])
deck = L['from_bm']('dtB_mall_roof_deck', c, bm, 'dtB_roofdeck'); L['box_uv'](deck)
# clearance map: distance of grid points to the footprint edge (inside only)
R_ = np.array(ring); A_ = R_; B_ = np.roll(R_, -1, 0); D_ = B_ - A_
def dist_edge(x, z):
    t = np.clip(((x - A_[:, 0]) * D_[:, 0] + (z - A_[:, 1]) * D_[:, 1]) / (D_ ** 2).sum(1), 0, 1)
    return float(np.min(np.hypot(A_[:, 0] + t * D_[:, 0] - x, A_[:, 1] + t * D_[:, 1] - z)))
def pip(x, z):
    x0, z0, x1, z1 = A_[:, 0], A_[:, 1], B_[:, 0], B_[:, 1]
    cr = ((z0 > z) != (z1 > z)) & (x < (x1 - x0) * (z - z0) / np.where(z1 == z0, 1e-12, z1 - z0) + x0); return cr.sum() % 2 == 1
xs, zs = R_[:, 0], R_[:, 1]
cand = []
for x in np.arange(xs.min(), xs.max(), 8.0):
    for z in np.arange(zs.min(), zs.max(), 8.0):
        if pip(x, z): cand.append((dist_edge(x, z), float(x), float(z)))
cand.sort(reverse=True)
domes = []
for d, x, z in cand:
    if d < 20: break
    if all(math.dist((x, z), (q[1], q[2])) > 90 for q in domes): domes.append((d, x, z))
    if len(domes) == 3: break
# dome: curb + glass cap (lathe, 32 sides) + 12 ribs (tubes) + a crown ring
made = []
for k, (d, x, z) in enumerate(domes):
    Rd = min(16.0, d - 6.0); rise = min(6.5, 33.6 - Y - .8)
    curb = [(Rd + .5, 0), (Rd + .5, .8), (Rd, .8), (Rd, .0)]
    o = L['lathe']('dtB_mall_roof_dome%d_curb' % k, c, [(Rd + .5, 0.0), (Rd + .5, .8), (Rd - .05, .8)], (x, Y, z), 'dtB_domerib', seg=32, caps=False)
    prof = [(Rd * math.cos(a), .8 + rise * math.sin(a)) for a in np.linspace(0, math.pi / 2, 9)]
    prof[-1] = (0.0, prof[-1][1])
    o2 = L['lathe']('dtB_mall_roof_dome%d_glass' % k, c, prof, (x, Y, z), 'dtB_domeglass', seg=32, caps=False)
    ribs = []
    for r_i in range(12):
        a = 2 * math.pi * r_i / 12
        pts = [(x + (pr + .06) * math.cos(a), Y + h + .06, z + (pr + .06) * math.sin(a)) for pr, h in prof[:-1]]
        ribs.append(L['tube']('dtB_mall_roof_dome%d_rib%02d' % (k, r_i), c, pts, .10, 'dtB_domerib', seg=4))
    crown = L['lathe']('dtB_mall_roof_dome%d_crown' % k, c, [(1.2, rise + .55), (1.2, rise + .95), (.0, rise + 1.05)], (x, Y, z), 'dtB_domerib', seg=16, caps=True)
    # join ribs into one object
    for r_ in ribs: r_.select_set(True)
    with bpy.context.temp_override(active_object=ribs[0], selected_editable_objects=ribs):
        bpy.ops.object.join()
    ribs[0].name = 'dtB_mall_roof_dome%d_ribs' % k
    made += [o, o2, ribs[0], crown]
# air-con unit: one mesh (bevelled box with two fan grilles), linked copies in rows near each dome and along the back
bm = bmesh.new()
def bx(x0, y0, z0, x1, y1, z1, mi):
    v = [bm.verts.new(G(x, y, z)) for y in (y0, y1) for z in (z0, z1) for x in (x0, x1)]
    for f_ in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]:
        ff = bm.faces.new([v[i] for i in f_]); ff.material_index = mi
bx(-1.6, 0, -.9, 1.6, 1.2, .9, 0)
for fx in (-.8, .8):                                                   # fan rings (stepped discs) on top
    for r, h in ((.62, .04), (.16, .10)):
        ring_v = [bm.verts.new(G(fx + r * math.cos(a), 1.2 + h, r * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]
        base_v = [bm.verts.new(G(fx + r * math.cos(a), 1.2, r * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]
        for i in range(10):
            ff = bm.faces.new((base_v[i], base_v[(i + 1) % 10], ring_v[(i + 1) % 10], ring_v[i])); ff.material_index = 1
        ff = bm.faces.new(ring_v); ff.material_index = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
ac = L['from_bm']('dtB_mall_roof_ac_src', c, bm, ['dtB_acbody', 'dtB_acfan']); L['box_uv'](ac); L['finish'](ac, bev=.05, seg=1)
ac.hide_render = ac.hide_viewport = True
placed = 0; spots = []
for d, x, z in cand:
    if d < 12 or d > 60: continue
    if any(math.dist((x, z), (q[1], q[2])) < q[0] - 6 + 12 for q in [(min(16, dd - 6) + 6, xx, zz) for dd, xx, zz in domes]): continue
    if all(math.dist((x, z), s_) > 40 for s_ in spots): spots.append((x, z))
    if len(spots) == 6: break
for si, (x, z) in enumerate(spots):
    for j in range(4):
        o = bpy.data.objects.new('dtB_mall_roof_ac_%d_%d' % (si, j), ac.data); c.objects.link(o)
        o.location = G(x + (j % 2) * 4.2, Y, z + (j // 2) * 2.8); placed += 1
# planters: raised beds round each dome (stone sides, lawn top at Y+0.6)
bm = bmesh.new(); pl = 0
for d, x, z in domes:
    Rd = min(16.0, d - 6.0)
    for q in range(8):
        a = 2 * math.pi * (q + .5) / 8; px, pz = x + (Rd + 3.2) * math.cos(a), z + (Rd + 3.2) * math.sin(a)
        ta = (-math.sin(a), math.cos(a)); na = (math.cos(a), math.sin(a))
        def P(u, w, y): return bm.verts.new(G(px + ta[0] * u + na[0] * w, y, pz + ta[1] * u + na[1] * w))
        v = [P(u, w, y) for y in (Y, Y + .6) for w in (-1.0, 1.0) for u in (-3.0, 3.0)]
        for f_, mi in [((4, 6, 7, 5), 1), ((0, 4, 5, 1), 0), ((2, 3, 7, 6), 0), ((0, 2, 6, 4), 0), ((1, 5, 7, 3), 0)]:
            ff = bm.faces.new([v[i] for i in f_]); ff.material_index = mi
        pl += 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
pls = L['from_bm']('dtB_mall_roof_planters', c, bm, ['dtB_mallstone', 'dtB_lawn']); L['box_uv'](pls); L['finish'](pls, bev=.06, seg=1)
objs = [deck, pls] + made
ztop = max((o.matrix_world @ v.co).z for o in made for v in o.data.vertices)
# clearance: every dome curb inside the footprint by >= 6 m (dist_edge of the curb's outer ring)
clear = [round(d - min(16.0, d - 6.0) - .5, 1) for d, x, z in domes]
result = {'domes': [[round(x, 1), round(z, 1), round(min(16, d - 6), 1)] for d, x, z in domes], 'curb_clearance_m': clear,
          'ac_units': placed, 'planters': pl, 'top_y': round(ztop, 2),
          'tris': L['tris'](objs) + placed * L['tris']([ac])}
