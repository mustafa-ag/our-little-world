# Downtown B, part 4.4: place the furniture on the game's spots. Writes cache/furniture.json for the export (phase 9):
#   {name: [[x, z, rot, scale_x], ...]}. In Blender every instance is a linked copy: LOD0 within NEAR of the spawn, else LOD1.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
NEAR = 45.0; INSET = .40; MOD = 2.4
c = coll('dtB_furniture'); clear(c)
SH = DATA['shore']; out = {k: [] for k in ('rail', 'railpost', 'bench', 'bin', 'lamp')}
# ---- railing: which part of each shore edge has the game's railing (its points sit every 2.4 m from 1.2 m on)
E = shore_edges(); iv = []
def on_edge(a, b):
    l = math.dist(a, b); ux, uz = (b[0] - a[0]) / l, (b[1] - a[1]) / l
    s = sorted((p[0] - a[0]) * ux + (p[1] - a[1]) * uz for p in SH if abs((p[0] - a[0]) * -uz + (p[1] - a[1]) * ux) < .12 and -.1 < (p[0] - a[0]) * ux + (p[1] - a[1]) * uz < l + .1)
    return l, s
for a, b in E:
    l, s = on_edge(a, b); g = []
    for v in s:
        if g and v - g[-1][1] < 2.7: g[-1][1] = v
        else: g.append([v, v])
    iv.append([l, [(0.0 if p - 1.2 < 1.4 else p - 1.2, l if l - q < 2.65 else q + 1.2) for p, q in g]])
# polylines: walk each chain; an edge too short to own a point joins its railed neighbours
lines = []; cur = None
def at(a, b, s, l): return (a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l)
for i, (a, b) in enumerate(E):
    l, g = iv[i]
    linked = cur is not None and math.dist(cur[-1], a) < .02
    if not linked and cur: lines.append(cur); cur = None
    if not g:
        if linked and l < 1.35 : cur.append(b)
        elif cur: lines.append(cur); cur = None
        continue
    for s0, s1 in g:
        if cur and s0 == 0: cur.append(at(a, b, s1, l))
        else:
            if cur: lines.append(cur)
            cur = [at(a, b, s0, l), at(a, b, s1, l)]
        if s1 < l: lines.append(cur); cur = None
if cur: lines.append(cur)
changed = True                                                        # a ring may start in the middle of a run: link ends
while changed:
    changed = False
    for i in range(len(lines)):
        for j in range(len(lines)):
            if i != j and math.dist(lines[i][-1], lines[j][0]) < .02:
                lines[i] += lines[j][1:]; lines.pop(j); changed = True; break
        if changed: break
def simplify(P):
    Q = [P[0]]
    for k, p in enumerate(P[1:], 1):
        if math.dist(Q[-1], p) > .9 or k == len(P) - 1: Q.append(p)
    if len(Q) > 2 and math.dist(Q[-1], Q[-2]) < .9: Q.pop(-2)
    return Q
kd = shore_kd(E, .1); inland = land_test()
def offset(P, closed):
    R = []; n = len(P)
    for i, p in enumerate(P):
        d0 = Vector(p) - Vector(P[i - 1]) if i or closed else None; d1 = Vector(P[(i + 1) % n]) - Vector(p) if i < n - 1 or closed else None
        d0 = (d0 or d1).normalized(); d1 = (d1 or d0).normalized(); n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x)); m = n0 + n1
        if m.length < .62:                                             # hairpin: cut the corner with two posts
            R += [tuple(Vector(p) - d0 * 1.6 + n0 * INSET), tuple(Vector(p) + d1 * 1.6 + n1 * INSET)]; continue
        m.normalize(); R.append(tuple(Vector(p) + m * INSET * min(2.0, 1 / m.dot(n0))))
    return R
stretch = []; total = 0
for P_ in lines:
    closed = math.dist(P_[0], P_[-1]) < .02 and len(P_) > 3
    if closed: P_ = P_[:-1]
    Q = offset(simplify(P_), closed)
    K = [Q[0]]
    for p in Q[1:]:
        if math.dist(K[-1], p) > .5: K.append(p)
    if not closed:                                                    # a free end at a sharp point of land: pull it back onto the quay
        for e, nb_ in ((0, 1), (-1, -2)):
            v = Vector(K[nb_]) - Vector(K[e]); L_ = v.length; v.normalize(); t = 0
            while t < L_ - .6 and (not inland(*(Vector(K[e]) + v * t)) or kd.find((*(Vector(K[e]) + v * t), 0))[2] < .3): t += .1
            K[e] = tuple(Vector(K[e]) + v * t)
    segs = list(zip(K, K[1:])) + ([(K[-1], K[0])] if closed else [])
    for a, b in segs:
        l = math.dist(a, b); nb = max(1, math.ceil(l / MOD - .2)); total += l
        ux, uz = (b[0] - a[0]) / l, (b[1] - a[1]) / l; rot = math.atan2(-uz, ux); sx = l / nb / MOD; stretch.append(sx)
        for k in range(nb):
            s = (k + .5) * l / nb; out['rail'].append([a[0] + ux * s, a[1] + uz * s, rot, sx])
    if not closed: out['railpost'].append([K[-1][0], K[-1][1], rot, 1.0])
# ---- benches on their solids (facing the water), a bin behind every second one inside the same solid
for i, b in enumerate([b for b in DATA['M'] if b['h'] == .5]):
    cx, cz = sum(p[0] for p in b['r']) / 4, sum(p[1] for p in b['r']) / 4
    s = min(SH, key=lambda s: math.dist((s[0] - 3.4 * s[2], s[1] - 3.4 * s[3]), (cx, cz))); rot = math.atan2(s[2], s[3])
    out['bench'].append([cx, cz, rot, 1.0])
    if i % 2 == 0:
        co, si = math.cos(rot), math.sin(rot); x, z = .52, -.66; out['bin'].append([cx + co * x + si * z, cz - si * x + co * z, rot, 1.0])
# ---- lamps: the old spots; one that stands right in front of a bench moves 2.6 m along the shore. The neck leans over
# the path: lakeside lamps turn to the land, road lamps keep their direction (towards the road)
old = json.load(open(KIT + 'downtown_B/cache/old_inst.json'))['inst']['lamp']; moved = 0
for x, z, a, s in old:
    q, i, d = kd.find((x, z, 0)); rot = a
    if d < 2.2: rot = a + math.pi
    near = min(out['bench'], key=lambda b: math.dist(b[:2], (x, z)))
    if math.dist(near[:2], (x, z)) < 2.6:
        tx, tz = math.cos(near[2]), -math.sin(near[2]); sg = 1 if (x - near[0]) * tx + (z - near[1]) * tz >= 0 else -1; x += tx * sg * 2.6; z += tz * sg * 2.6; moved += 1
    def rail_d(u, v): return min(math.dist((u, v), (r[0] + math.cos(r[2]) * t * r[3], r[1] - math.sin(r[2]) * t * r[3])) for r in out['rail'] for t in (-1.2, -.6, 0, .6, 1.2))
    if d < 4 and rail_d(x, z) < .9:                                    # standing in the railing: the nearest clear spot on land
        x, z = next((x + R_ * math.cos(a_), z + R_ * math.sin(a_)) for R_ in (1.0, 1.5, 2.0, 3.0) for a_ in [k * math.pi / 6 for k in range(12)]
                    if inland(x + R_ * math.cos(a_), z + R_ * math.sin(a_)) and rail_d(x + R_ * math.cos(a_), z + R_ * math.sin(a_)) > 1.1
                    and min(math.dist(b[:2], (x + R_ * math.cos(a_), z + R_ * math.sin(a_))) for b in out['bench']) > 2.4); moved += 1
    out['lamp'].append([x, z, rot, 1.0])
json.dump({k: [[round(q, 3) for q in v] for v in w] for k, w in out.items()}, open(KIT + 'downtown_B/cache/furniture.json', 'w'))
drawn = {}
for k, w in out.items():
    for x, z, rot, sx in w:
        lod = '' if zone_d(x, z) < NEAR else '_lod1'; me = bpy.data.objects['dtB_proto_' + k + lod].data
        o = bpy.data.objects.new('dtB_i_' + k, me); c.objects.link(o); o.location = G(x, 0, z); o.rotation_euler = (0, 0, rot); o.scale = (sx, 1, 1)
        drawn[k + lod] = drawn.get(k + lod, 0) + 1
bpy.context.view_layer.update()
T = {k: v * tris([bpy.data.objects['dtB_proto_' + k]]) for k, v in drawn.items()}
result = {'counts': {k: len(v) for k, v in out.items()}, 'drawn': drawn, 'tris': T, 'tris_total': sum(T.values()), 'rail_lines': len(lines), 'rail_m': round(total),
          'stretch': [round(min(stretch), 2), round(max(stretch), 2), sum(1 for s in stretch if not .8 <= s <= 1.2), len(stretch)], 'lamps_moved': moved}
