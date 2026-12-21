# Kite Beach B: shared helpers (from damac_B/lib.py). Meshes are written as plain vertex/face lists per material (class B) in GAME coordinates (or house-local
# ones: x right, y up, +z = the front) and turned into Blender objects by obj().  L = {}; exec(open(KIT+'kite_B/lib.py').read(), L)
import bpy, bmesh, math, os, json, random
from mathutils import Vector, Matrix, geometry
ROOT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/'); KIT = ROOT + 'kit/'; BLEND = ROOT + 'blend/'
SCN = 'kite_B'; DTEX = KIT + 'kite_B/tex/'; STEX = KIT + 'style_B_tex/'
KT = KIT + 'kite_B/tex/'
TILES = {'kiB_sand': (KT + 'kb_sand', 4, 4), 'kiB_deck': (KT + 'kb_deck', 2, 2), 'kiB_thatch': (KT + 'kb_thatch', 2, 2), 'kiB_tower': (KT + 'kb_tower', 1, 1)}
TINT = {}
ROUGH = {'kiB_sand': .95, 'kiB_deck': .7, 'kiB_thatch': .9, 'kiB_tower': .5}
PAL = dict(trim=(.90, .86, .78), stone=(.70, .62, .50), teal=(.05, .33, .40), white=(.92, .90, .85), iron=(.02, .05, .09), terra=(.60, .20, .08), brass=(.80, .55, .18),
           wood=(.36, .17, .07), woodl=(.55, .30, .12), leaf=(.045, .24, .04), leafl=(.14, .42, .06), pink=(.86, .06, .34), pinkl=(.98, .30, .55), soil=(.10, .06, .035),
           cream=(.92, .84, .66), red=(.72, .07, .04), lemon=(.95, .72, .05), kerb=(.66, .64, .60), paint=(.90, .88, .80), shut=(1., 0., 1.), aqua=(.10, .50, .52), coral=(.86, .20, .14), sun=(.96, .56, .06), mint=(.42, .74, .56), rope=(.62, .46, .26), post=(.42, .22, .10), sandc=(.80, .66, .46), navy=(.03, .10, .24), grey=(.42, .45, .48))


def G(x, y, z): return Vector((x, -z, y))
def bay(x):                                                       # the coast bends towards the sea on both sides (also in kiteb_v20.js)
    a = max(abs(x) - 34, 0); return (.0011 if x > 0 else .0007) * a * a
def shore(x): return 12 + bay(x)
def bway(x): return bay(x) * .8                                   # the boardwalk follows it, a little straighter
def to_world(o, x, z):
    c, s = math.cos(o[2]), math.sin(o[2]); return (o[0] + x * c + z * s, o[1] - x * s + z * c)


def scene():
    sc = bpy.data.scenes.get(SCN) or bpy.data.scenes.new(SCN); bpy.context.window.scene = sc; return sc
def coll(name, clear=True):
    sc = scene(); c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in [x.name for x in sc.collection.children]: sc.collection.children.link(c)
    if clear:
        for o in list(c.objects):
            me = o.data; bpy.data.objects.remove(o, do_unlink=True)
            if me and hasattr(me, 'polygons') and me.users == 0: bpy.data.meshes.remove(me)
    return c
def backup():
    n = 1
    while os.path.exists(BLEND + 'kite_v%03d.blend' % n): n += 1
    p = BLEND + 'kite_v%03d.blend' % n; bpy.data.libraries.write(p, {bpy.data.scenes[SCN]}, fake_user=True, compress=True); print('SAVED', p); return p


def mat(name):
    m = bpy.data.materials.get(name)
    if m and m.get('kiB'): return m
    m = m or bpy.data.materials.new(name); m['kiB'] = 1; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], out.inputs['Surface'])
    b.inputs['Roughness'].default_value = ROUGH.get(name, .7); b.inputs['Specular IOR Level'].default_value = .4
    if name in TILES:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TILES[name][0] + '.png', check_existing=True)
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; nt.links.new(uv.outputs[0], t.inputs[0]); src = t.outputs[0]
        if name in TINT:
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*TINT[name], 1); src = mx.outputs[2]
        nt.links.new(src, b.inputs['Base Color'])
    elif name in ('kiB_glow', 'kiB_letters'):
        b.inputs['Base Color'].default_value = (1, .82, .5, 1); b.inputs['Emission Color'].default_value = (1, .70, .32, 1); b.inputs['Emission Strength'].default_value = 1
    elif name == 'kiB_foam':
        b.inputs['Base Color'].default_value = (.95, .98, .96, 1); b.inputs['Alpha'].default_value = .62; m.surface_render_method = 'BLENDED'
    elif name == 'kiB_glass':
        b.inputs['Base Color'].default_value = (.55, .80, .86, 1); b.inputs['Alpha'].default_value = .35; b.inputs['Roughness'].default_value = .25; m.surface_render_method = 'BLENDED'
    else:                                                                              # kiB_paint, kiB_inside, kiB_kite, kiB_cloth, kiB_palm: vertex colours
        a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5
    return m


# ---- frames: (u, v, d) on a wall face -> local (x, y, z); u to the right as seen from outside, v up, d outwards
def front(zf): return lambda u, v, d=0: (u, v, zf + d)
def back(zb): return lambda u, v, d=0: (-u, v, zb - d)
def right(xr): return lambda u, v, d=0: (xr + d, v, -u)
def left(w): return lambda u, v, d=0: (-w - d, v, u)       # w = half width: the wall stands at x = -w
def flat(y): return lambda u, v, d=0: (u, y + d, -v)            # lying down, facing up: u = x, v = -z


MID = False      # True: the middle detail level: the same openings, reveals, frames, arches and balconies as LOD0, with plain edges, flat roof slopes and light plants


class B:
    def __init__(s, lod=0, seed=0): s.M = {}; s.lod = lod; s.mid = MID and lod == 0; s.r = random.Random(seed); s.npane = seed
    def add(s, m, V, F, col=None, uv=None, smooth=False, cols=None):
        """V [(x,y,z)], F [[i..]], uv per face-corner list or None (box projection), col = one colour or a PAL name, cols per face."""
        b = s.M.setdefault(m, dict(V=[], F=[], uv=[], col=[], sm=[])); n = len(b['V']); b['V'] += V
        col = PAL[col] if isinstance(col, str) else col
        for i, f in enumerate(F):
            b['F'].append([n + k for k in f]); b['uv'].append(uv[i] if uv else None); b['sm'].append(smooth)
            c = cols[i] if cols else col; c = PAL[c] if isinstance(c, str) else c; b['col'].append(c or (1, 1, 1))
    def paint(s, col, V, F, smooth=False, cols=None): s.add('kiB_paint', V, F, col, smooth=smooth, cols=cols)
    def quad(s, m, F, u0, v0, u1, v1, d=0, col=None, uv=None): s.add(m, [F(u0, v0, d), F(u1, v0, d), F(u1, v1, d), F(u0, v1, d)], [[0, 1, 2, 3]], col, uv=[uv] if uv else None)

    def cb(s, m, F, u0, v0, d0, u1, v1, d1, c=.02, col=None, back=False, bottom=True):
        """Chamfered box in a frame. LOD0: 44 tris (front chamfers only when back=False: 5 faces + bevels = 30). LOD1+: plain, no back."""
        if s.lod or s.mid or c <= 0:
            V = [F(u, v, d) for d in (d0, d1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
            Q = [[4, 5, 6, 7], [1, 2, 6, 5], [3, 0, 4, 7], [2, 3, 7, 6]] + ([[0, 1, 5, 4]] if bottom else []) + ([[3, 2, 1, 0]] if back else [])
            return s.add(m, V, Q, col)
        c = min(c, (u1 - u0) * .45, (v1 - v0) * .45, (d1 - d0) * .9)
        o = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; i = [(u0 + c, v0 + c), (u1 - c, v0 + c), (u1 - c, v1 - c), (u0 + c, v1 - c)]
        V = [F(*p, d0) for p in o] + [F(*p, d1 - c) for p in o] + [F(*p, d1) for p in i]; Q = [[8, 9, 10, 11]]
        for k in range(4):
            j = (k + 1) % 4
            if k == 0 and not bottom: Q.append([4 + k, 4 + j, 8 + j, 8 + k]); continue
            Q += [[k, j, 4 + j, 4 + k], [4 + k, 4 + j, 8 + j, 8 + k]]
        if back: Q.append([3, 2, 1, 0])
        s.add(m, V, Q, col, smooth=True)
    def box(s, m, x0, y0, z0, x1, y1, z1, c=.02, col=None, bottom=False):
        """Free-standing chamfered box: all vertical and top edges chamfered (bottom edge open unless bottom)."""
        if s.lod or s.mid or c <= 0:
            V = [(x, y, z) for y in (y0, y1) for x, z in ((x0, z1), (x1, z1), (x1, z0), (x0, z0))]
            Q = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]] + ([[3, 2, 1, 0]] if bottom else [])
            return s.add(m, V, Q, col)
        c = min(c, (x1 - x0) * .45, (y1 - y0) * .45, (z1 - z0) * .45)
        def ring(y, e, k): a, b_, p, q = x0 + e, x1 - e, z1 - e, z0 + e; return [(a + k, y, p), (b_ - k, y, p), (b_, y, p - k), (b_, y, q + k), (b_ - k, y, q), (a + k, y, q), (a, y, q + k), (a, y, p - k)]
        V = ring(y0, 0, c) + ring(y1 - c, 0, c) + ring(y1, c, c * .4); Q = []
        for r in (0, 8): Q += [[r + k, r + (k + 1) % 8, r + 8 + (k + 1) % 8, r + 8 + k] for k in range(8)]
        Q.append([16 + k for k in range(8)])
        if bottom: Q.append([7 - k for k in range(8)])
        s.add(m, V, Q, col, smooth=True)
    def lathe(s, m, prof, at, seg=12, col=None, cols=None, top=True):
        x, y, z = at; V = []; F = []; fc = []
        if s.mid: seg = max(4, seg // 2)
        for r, h in prof: V += [(x + r * math.cos(2 * math.pi * k / seg), y + h, z - r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
        for i in range(len(prof) - 1):
            for k in range(seg):
                a, b_ = i * seg + k, i * seg + (k + 1) % seg; F.append([a, b_, b_ + seg, a + seg]); fc.append(cols[i] if cols else col)
        if top and prof[-1][0] > 1e-3: F.append([(len(prof) - 1) * seg + k for k in range(seg)]); fc.append(cols[-1] if cols else col)
        s.add(m, V, F, smooth=True, cols=fc)
    def tube(s, m, pts, r, seg=6, col=None, r1=None):
        if s.mid: seg = 3
        P = [Vector(p) for p in pts]; n = len(P); V = []; F = []; pu = None
        for i, p in enumerate(P):
            t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
            if pu is None: pu = t.cross(Vector((1, 0, 0)) if abs(t.x) < .9 else Vector((0, 1, 0))).normalized()
            else: pu = (pu - t * pu.dot(t)).normalized()
            w = t.cross(pu); rr = r + ((r1 if r1 is not None else r) - r) * i / (n - 1)
            V += [tuple(p + (pu * math.cos(2 * math.pi * k / seg) + w * math.sin(2 * math.pi * k / seg)) * rr) for k in range(seg)]
        for i in range(n - 1): F += [[i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k] for k in range(seg)]
        F += [[(n - 1) * seg + k for k in range(seg)], [seg - 1 - k for k in range(seg)]]
        s.add(m, V, F, col, smooth=True)

    def wall(s, m, F, outer, holes=(), depth=.16, rm='kiB_paint', rcol='trim'):
        """A wall face with openings: outer and holes are lists of (u, v) CCW. LOD0 cuts holes and adds reveals; LOD1+ leaves it whole."""
        if s.lod or not holes:
            tri = geometry.tessellate_polygon([[Vector((*p, 0)) for p in outer]]); return s.add(m, [F(*p) for p in outer], [s._ccw(outer, t) for t in tri])
        P = [Vector(p) for p in outer]; fs = [list(range(len(outer)))]                       # (tessellate_polygon silently returned nothing for some aligned holes)
        for h in holes: fs.append(list(range(len(P), len(P) + len(h)))); P += [Vector(p) for p in h]
        Q, _, tri, *_ = geometry.delaunay_2d_cdt(P, [(f[i], f[(i + 1) % len(f)]) for f in fs for i in range(len(f))], [], 0, 1e-5, False); Q = [tuple(q) for q in Q]
        def pip(x, y, R): return sum((R[i][1] > y) != (R[i - 1][1] > y) and x < (R[i - 1][0] - R[i][0]) * (y - R[i][1]) / (R[i - 1][1] - R[i][1]) + R[i][0] for i in range(len(R))) % 2 == 1
        ce = lambda t: (sum(Q[i][0] for i in t) / 3, sum(Q[i][1] for i in t) / 3); tri = [t for t in tri if pip(*ce(t), outer) and not any(pip(*ce(t), h) for h in holes)]
        ar = lambda R: abs(sum(R[i][0] * R[(i + 1) % len(R)][1] - R[(i + 1) % len(R)][0] * R[i][1] for i in range(len(R)))) / 2; want = ar(outer) - sum(ar(h) for h in holes); got = sum(ar([Q[i] for i in t]) for t in tri)
        if abs(want - got) > .02 * want: print('WALL AREA', round(want, 2), round(got, 2))
        s.add(m, [F(*p) for p in Q], [s._ccw(Q, t) for t in tri])
        for h in holes:
            n = len(h); V = [F(*p, 0) for p in h] + [F(*p, -depth) for p in h]; s.add(rm, V, [[k, (k + 1) % n, (k + 1) % n + n, k + n] for k in range(n)], rcol)
    @staticmethod
    def _ccw(P, t):
        a, b, c = (P[i] for i in t); return list(t) if (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]) > 0 else [t[0], t[2], t[1]]

    # ---- parts
    def pane(s, F, u0, v0, u1, v1, d, cell=None):
        if cell is None: s.npane = (s.npane * 5 + 3) % 8 if s.r.random() < .8 else s.r.randrange(8); cell = s.npane
        cx, cy = cell % 4, cell // 4; e = .004; s.quad('kiB_pane', F, u0, v0, u1, v1, d, uv=[((cx + a + (e if a == 0 else -e)) / 4, (cy + b + (e if b == 0 else -e)) / 2) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
    def window(s, F, u, v, w, h, shut=None, sill=True, head='flat', fine=True, box=None, cell=None):
        """Centre u, sill height v. Returns the hole outline for wall(). Frame, mullion, transom, sill, lintel or arch, shutters."""
        a, b = u - w / 2, u + w / 2; t = v + h; dp = .15; L0 = s.lod == 0
        arch = head == 'arch'; ar = w / 2 * .55 if arch else 0
        hole = [(a, v), (b, v), (b, t)] + ([(u + math.cos(k / 8 * math.pi) * w / 2, t + math.sin(k / 8 * math.pi) * ar) for k in range(1, 8)] if arch else []) + [(a, t)]
        s.pane(F, a, v, b, t + ar, -dp if L0 else .012, cell)
        if L0:
            f = .07; P = 'kiB_paint'
            if fine:
                for q in ((a, v, a + f, t + ar), (b - f, v, b, t + ar), (a + f, v, b - f, v + f), (a + f, t - f if not arch else t - f / 2, b - f, t if not arch else t + f / 2), (u - .03, v + f, u + .03, t), (a + f, v + h * .66 - .025, b - f, v + h * .66 + .025)): s.cb(P, F, q[0], q[1], -dp, q[2], q[3], -dp + .07, 0, 'trim', bottom=False)
            if head == 'flat' and fine: s.cb(P, F, a - .14, t + .02, 0, b + .14, t + .20, .07, .025, 'trim')
            elif arch: s.arch(F, u, t, w / 2, ar, .17, .07)
        elif head == 'flat' and fine: s.cb('kiB_paint', F, a - .14, t + .02, 0, b + .14, t + .2, .06, 0, 'trim')
        if sill: s.cb('kiB_paint', F, a - .12, v - .11, 0, b + .12, v, .16, .03, 'trim')
        if shut:
            sw = min(.62, w * .5)
            for sx in (-1, 1):
                p, q = (a - .05 - sw, a - .05) if sx < 0 else (b + .05, b + .05 + sw); s.cb('kiB_paint', F, p, v - .02, .015, q, t + .02, .07, .015, shut)
                if L0 and s.mid: s.quad('kiB_paint', F, p + .08, v + .08, q - .08, t - .08, .074, tuple(k * .8 for k in PAL[shut]) if shut != 'shut' else shut)
                elif L0:
                    for y0, y1 in ((v + .10, v + h * .46), (v + h * .54, t - .10)):
                        n = 3; g = (y1 - y0) / n
                        for k in range(n): s.add('kiB_paint', [F(p + .07, y0 + g * k + .01, .072), F(q - .07, y0 + g * k + .01, .072), F(q - .07, y0 + g * (k + 1) - .02, .10), F(p + .07, y0 + g * (k + 1) - .02, .10), F(q - .07, y0 + g * (k + 1) - .02, .072), F(p + .07, y0 + g * (k + 1) - .02, .072)], [[0, 1, 2, 3], [3, 2, 4, 5]], shut)
        if box: s.flowerbox(F, u, v - .11, w, box)
        return hole
    def arch(s, F, u, v, r, ry, w, d, col='trim', m='kiB_paint', n=9):
        """Arch band above a spring line: n voussoirs, slightly gapped, so the arch reads as stones."""
        if s.lod: n = 4
        if s.mid: n = min(n, 6)
        for k in range(n):
            a0, a1 = math.pi * k / n, math.pi * (k + 1) / n; g = .012 if not s.lod else 0
            p = lambda a, e: (u + math.cos(a) * (r + e), v + math.sin(a) * (ry + e)); q = [p(a0 + g, 0), p(a0 + g, w), p(a1 - g, w), p(a1 - g, 0)]
            V = [F(*x, 0) for x in q] + [F(*x, d) for x in q]; s.add(m, V, [[4, 5, 6, 7], [1, 2, 6, 5], [3, 0, 4, 7], [0, 1, 5, 4], [2, 3, 7, 6]], col)
    def door(s, F, u, w, h, col='woodl', arch=True, v=0., m='kiB_paint', depth=.2, surround=.2, scol='trim', lamp=True, knob=1):
        a, b = u - w / 2, u + w / 2; t = v + h; ar = w / 2 if arch else 0
        hole = [(a, v), (b, v), (b, t)] + ([(u + math.cos(k / 8 * math.pi) * w / 2, t + math.sin(k / 8 * math.pi) * ar) for k in range(1, 8)] if arch else []) + [(a, t)]
        d = -depth if s.lod == 0 else .01; s.add(m, [F(*p, d) for p in hole], [list(range(len(hole)))], col)
        if s.lod == 0:
            for q0, q1 in ((.10, .40), (.47, .93)):
                for p0, p1 in ((a + .10, u - .05), (u + .05, b - .10)): s.cb(m, F, p0, v + h * q0, d, p1, v + h * q1, d + .035, .025, col, bottom=True)
            s.cb('kiB_paint', F, u + knob * w * .38 - .03, v + 1.0, d, u + knob * w * .38 + .03, v + 1.12, d + .08, .02, 'brass')
        for p, q in ((a - surround, a), (b, b + surround)): s.cb('kiB_paint', F, p, v, 0, q, t, .09, .025, scol)
        if arch: s.arch(F, u, t, w / 2, ar, surround, .09, scol)
        else: s.cb('kiB_paint', F, a - surround - .04, t, 0, b + surround + .04, t + surround, .12, .03, scol)
        if lamp: s.lantern(F, u - knob * (w / 2 + surround + .28), v + 2.05)
        return hole
    def lantern(s, F, u, v):
        if s.lod or s.mid: s.cb('kiB_paint', F, u - .09, v + .16, 0, u + .09, v + .24, .24, 0, 'iron'); return s.cb('kiB_glow', F, u - .07, v - .1, .06, u + .07, v + .16, .22, 0)
        s.cb('kiB_paint', F, u - .05, v + .16, 0, u + .05, v + .30, .05, .012, 'iron'); s.cb('kiB_paint', F, u - .02, v + .25, .04, u + .02, v + .29, .20, 0, 'iron')
        c = .17; g = lambda r, y: [F(u + r * x, v + y, c + r * z) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        Q = [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)]
        s.add('kiB_glow', g(.055, -.12) + g(.085, .12), Q); s.add('kiB_paint', g(.115, .12) + g(.02, .25), Q + [[3, 2, 1, 0]], 'iron'); s.add('kiB_paint', g(.03, -.17) + g(.07, -.12), Q, 'iron')
    def flowerbox(s, F, u, v, w, col='pink'):
        s.cb('kiB_paint', F, u - w / 2, v - .24, .02, u + w / 2, v, .30, .025, 'terra')
        n = max(2, round(w / (.5 if s.mid else .36))) if s.lod == 0 else 2
        for k in range(n):
            x = u - w / 2 + (k + .5) * w / n; s.tuft(F(x, v + .05, .16), w / n * .62, .27 + .06 * s.r.random(), col, leaves=14)
    def tuft(s, p, r, h, col='pink', seg=6, leaves=24, nb=3):
        """A leafy clump: a dark smooth core, folded leaves standing out of it, a few blossoms. Far: a faceted dome in leaf and flower colours."""
        if s.mid: leaves = 7; nb = 2; r *= 1.24; h *= 1.12
        x, y, z = p; R_ = s.r.random; j = lambda k=.16: 1 + (R_() - .5) * 2 * k; ph = R_() * 6; mix = lambda t: tuple(PAL['leaf'][i] + (PAL['leafl'][i] - PAL['leaf'][i]) * t for i in range(3))
        k0 = 1 if s.lod else .88; seg = 5; rings = [(1.0, 0), (.95, .5), (.5, .95)] if s.lod == 0 and not s.mid else [(1.0, 0), (.62, .85)]; V = []; F_ = []
        for q, (rr, hh) in enumerate(rings): V += [(x + math.cos(2 * math.pi * k / seg + ph + q * .5) * r * rr * k0 * j(), y + h * hh * k0 * j(.1), z - math.sin(2 * math.pi * k / seg + ph + q * .5) * r * rr * k0 * j()) for k in range(seg)]
        for i in range(len(rings) - 1): F_ += [[i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k] for k in range(seg)]
        F_.append([(len(rings) - 1) * seg + k for k in range(seg)])
        if s.lod: return s.add('kiB_paint', V, F_, cols=[(mix(.3 + .4 * R_()) if R_() < .72 or not col else tuple((PAL[col][i] * .7 + PAL['leaf'][i] * .3) for i in range(3))) for _ in F_])
        s.add('kiB_paint', V, F_, mix(.22 if s.mid else .05), smooth=True); LV = []; LF = []; lc = []
        for i in range(leaves):
            a = 2.399 * i + ph; e = math.asin(min(1, .02 + .96 * (i + .5) / leaves)); n = Vector((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))); c = Vector((x + n.x * r * .74, y + n.y * h * .78 + .06 * h, z + n.z * r * .74))
            up = (n * .55 + Vector((0, .55, 0)) + Vector((R_() - .5, R_() - .5, R_() - .5)) * .7).normalized(); sd = up.cross(n); sd = (sd if sd.length > .1 else up.cross(Vector((1, 0, .3)))).normalized(); q = min(r, .42) * (.42 + .22 * R_()); w = q * .40; t = c + up * q; i0 = len(LV)
            LV += [tuple(c), tuple(c + up * q * .45 + sd * w - n * w * .3), tuple(t), tuple(c + up * q * .45 - sd * w - n * w * .3)]; LF += [[i0, i0 + 1, i0 + 2], [i0, i0 + 2, i0 + 3]]; m = mix(min(1, .15 + .55 * n.y + .45 * R_()));
            if col == 'pink' and R_() < .42: m = tuple(a_ + (b_ - a_) * R_() * .8 for a_, b_ in zip(PAL['pink'], PAL['pinkl']))
            lc += [m, tuple(v * .82 for v in m)]
        s.add('kiB_paint', LV, LF, cols=lc)
        if col:
            for i in range(nb):
                a = 6.28 * (i + R_()) / nb; e = .15 + R_() * 1.0; n = Vector((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))); s.blossom(Vector((x + n.x * r * 1.06, y + n.y * h * 1.02 + .08 * h, z + n.z * r * 1.06)), n, .075 + .035 * R_(), col)
    def blossom(s, c, n, r, col):
        t = n.cross(Vector((0, 1, .01))).normalized(); b = n.cross(t); V = [tuple(c + n * r * .15)]; F_ = []; k = 2 if s.mid else 5; r *= 1.5 if s.mid else 1; ph = s.r.random() * 6
        for i in range(k * 2): a = ph + i * math.pi / k; rr = r * (1 if i % 2 == 0 else .45); V.append(tuple(c + (t * math.cos(a) + b * math.sin(a)) * rr + n * r * (.45 if i % 2 == 0 else .1)))
        F_ = [[0, 1 + i, 1 + (i + 1) % (k * 2)] for i in range(k * 2)]; c0 = PAL[col]; c1 = tuple(min(1, x * .55 + .45 * y) for x, y in zip(c0, PAL['pinkl' if col == 'pink' else 'white']))
        s.add('kiB_paint', V, F_, cols=[c0 if (i // 2) % 2 else c1 for i in range(len(F_))])
    def balcony(s, F, u0, u1, v, d, h=1.0, col='iron', kind='iron', boxes=True):
        s.cb('kiB_paint', F, u0 - .06, v - .18, 0, u1 + .06, v, d + .08, .035, 'trim')
        if s.lod == 0:
            for k in range(max(2, int((u1 - u0) / 1.3) + 1)):
                n = max(2, int((u1 - u0) / 1.3) + 1); x = u0 + .15 + (u1 - u0 - .3) * k / (n - 1)
                pr = [(0, v - .18), (0, v - .62), (.10, v - .55), (.16, v - .40), (d * .55, v - .30), (d * .75, v - .18)]                  # scrolled corbel
                V = [F(x - .07, q, p) for p, q in pr] + [F(x + .07, q, p) for p, q in pr]; n_ = len(pr)
                s.add('kiB_paint', V, [[k2, k2 + 1, n_ + k2 + 1, n_ + k2] for k2 in range(1, n_ - 1)] + [list(range(n_))[::-1], list(range(n_, 2 * n_))], 'trim')
        t = v + h; r = .025
        runs = [((u0, d), (u1, d)), ((u0, 0), (u0, d)), ((u1, 0), (u1, d))]
        for (a0, d0), (a1, d1) in runs:
            ln = math.hypot(a1 - a0, d1 - d0)
            if kind == 'iron':
                for y, rr in ((t, .035), (v + .10, .02)) if s.lod == 0 else ((t, .035),): s.tube('kiB_paint', [F(a0, y, d0), F(a1, y, d1)], rr, 5 if s.lod == 0 else 3, col)
                n = int(ln / (.30 if s.mid else .13)) if s.lod == 0 else 0
                for k in range(n + 1):
                    if not n: break
                    f = k / n; x, y = a0 + (a1 - a0) * f, d0 + (d1 - d0) * f; big = k % 5 == 0; w = .022 if big else .011
                    V = [F(x + p * w, q, y + e * w) for q in (v, t) for p, e in ((-1, 0), (0, 1), (1, 0), (0, -1))]; s.add('kiB_paint', V, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], col)
                if s.lod: s.quad('kiB_paint', F, a0, v + .45, a1, v + .55, d0, col) if d0 == d1 else None
            else:                                                                   # turned balusters under a stone rail
                L_ = [F(a0, t - .1, d0), F(a1, t - .1, d1)]
                if d0 == d1: s.cb('kiB_paint', F, a0 - .08, t - .12, d0 - .08, a1 + .08, t, d0 + .08, .03, 'trim', back=True)
                else: s.cb('kiB_paint', F, a0 - .08, t - .12, d0, a0 + .08, t, d1, .03, 'trim')
                n = int(ln / (.42 if s.mid else .26)) if s.lod == 0 else int(ln / .9)
                for k in range(n + (d0 == d1)):
                    f = (k + (0 if d0 == d1 else .5)) / n; p = F(a0 + (a1 - a0) * f, v, d0 + (d1 - d0) * f); e = h - .12
                    s.lathe('kiB_paint', [(.06, 0), (.06, .06 * e), (.03, .14 * e), (.075, .38 * e), (.03, .70 * e), (.055, .86 * e), (.055, e)] if s.lod == 0 and not s.mid else [(.06, 0), (.03, .14 * e), (.075, .38 * e), (.03, .7 * e), (.055, e)] if s.mid else [(.07, 0), (.05, e)], p, 6 if s.lod == 0 else 4, 'trim', top=False)
        if boxes:
            for x in ((u0 + u1) / 2,) if u1 - u0 < 2 else (u0 + .7, u1 - .7): s.flowerbox(lambda a, b, c=0: F(a, b, c + d), x, v + .62, .95)
    def cornice(s, x0, z0, x1, z1, y, prof, m='kiB_paint', col='trim', skip=()):
        """Band swept round a rectangular body; prof [(out, up)] bottom to top. One smooth-shaded ring per profile step."""
        n = len(prof); V = []; F_ = []
        for p, q in prof: V += [(x0 - p, y + q, z1 + p), (x1 + p, y + q, z1 + p), (x1 + p, y + q, z0 - p), (x0 - p, y + q, z0 - p)]
        for i in range(n - 1): F_ += [[i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k] for k in range(4)]
        s.add(m, V, F_, col)
    def slope(s, P0, ax, up, W, vmax, corr=.035, cells=None):
        """A roof slope of barrel tiles. P0 = eave start (seen from outside, left end), ax = unit along the eave, up = unit up the slope,
        vmax(u) = slope length at u (so hips and valleys cut the columns). LOD0: real corrugation, 4 strips per 30 cm column."""
        P0, ax, up = Vector(P0), Vector(ax), Vector(up); nn = ax.cross(up).normalized(); T = 2.4
        if s.lod == 0 and not s.mid:
            n = max(1, round(W / .30)); g = W / n; prof = [(0, 0), (.14, .75), (.36, 1), (.64, 1), (.86, .75), (1, 0)]
            V = []; F_ = []; UV = []
            for k in range(n):
                for i in range(len(prof) - 1):
                    (a, ha), (b, hb) = prof[i], prof[i + 1]; ua, ub = (k + a) * g, (k + b) * g; va, vb = vmax(ua), vmax(ub)
                    if va < .01 and vb < .01: continue
                    q = [P0 + ax * ua + nn * corr * ha, P0 + ax * ub + nn * corr * hb, P0 + ax * ub + up * vb + nn * corr * hb, P0 + ax * ua + up * va + nn * corr * ha]; i0 = len(V); V += [tuple(x) for x in q]
                    F_.append([i0, i0 + 1, i0 + 2, i0 + 3]); UV.append([((k + a) * .3 / T, 0), ((k + b) * .3 / T, 0), ((k + b) * .3 / T, vb / T), ((k + a) * .3 / T, va / T)])
                if vmax((k + .5) * g) > .3:                                               # end cap: the dark mouth of each cover tile
                    i0 = len(V); V += [tuple(P0 + ax * (k + a) * g + nn * corr * h - up * .001) for a, h in prof]; F_.append([i0 + 5 - i for i in range(6)]); UV.append([(.01, .001)] * 6)
            s.add('kiB_roof', V, F_, uv=UV)
        else:
            us = [0, W] ; 
            m = max((vmax(W * k / 40), k) for k in range(41))[0]; brk = sorted({0, W, *[W * k / 40 for k in range(1, 40) if abs(vmax(W * (k + 1) / 40) - 2 * vmax(W * k / 40) + vmax(W * (k - 1) / 40)) > .02]})
            pts = [(u, 0) for u in (0, W)] + [(u, vmax(u)) for u in reversed(brk) if vmax(u) > .01]
            s.add('kiB_roof', [tuple(P0 + ax * u + up * v + nn * .02) for u, v in pts], [list(range(len(pts)))], uv=[[(u / T, v / T) for u, v in pts]])
    def ridge(s, a, b, r=.11):
        """Ridge / hip caps: overlapping half-round tiles between two points."""
        a, b = Vector(a), Vector(b); ln = (b - a).length; n = max(1, round(ln / .42)) if s.lod == 0 and not s.mid else 1; t = (b - a) / ln; sd = t.cross(Vector((0, 1, 0))).normalized(); up = sd.cross(t)
        for k in range(n):
            p, q = a + t * (ln * k / n), a + t * (ln * (k + 1) / n + (.05 if s.lod == 0 else 0)); V = []; m = 5 if s.lod == 0 and not s.mid else 3
            for o, rr in ((p, r * 1.0), (q, r * .84)): V += [tuple(o + (sd * math.cos(math.pi * i / (m - 1)) + up * math.sin(math.pi * i / (m - 1)) * .9) * rr) for i in range(m)]
            c = s.r.choice([(.60, .15, .05), (.68, .20, .06), (.50, .11, .04)]); s.add('kiB_paint', V, [[i, m + i, m + i + 1, i + 1] for i in range(m - 1)] + ([[i for i in range(m)][::1]] if s.lod == 0 else []), c, smooth=False)
    def hip(s, x0, z0, x1, z1, y, rise, ev=.45):
        """Hip roof over a rectangle (eaves out by ev), with a boarded soffit."""
        x0, x1, z0, z1 = x0 - ev, x1 + ev, z0 - ev, z1 + ev; W, Dp = x1 - x0, z1 - z0; h = min(W, Dp) / 2; sl = math.hypot(h, rise); k = sl / h
        sy, cy = rise / sl, h / sl; vm = lambda W_: (lambda u: min(u, W_ - u, h) * k)
        s.slope((x0, y, z1), (1, 0, 0), (0, sy, -cy), W, vm(W)); s.slope((x1, y, z0), (-1, 0, 0), (0, sy, cy), W, vm(W))
        s.slope((x1, y, z1), (0, 0, -1), (-cy, sy, 0), Dp, vm(Dp)); s.slope((x0, y, z0), (0, 0, 1), (cy, sy, 0), Dp, vm(Dp))
        if W <= Dp: r0, r1 = (x0 + h, y + rise, z1 - h), (x0 + h, y + rise, z0 + h); cs = ((x0, z1, r0), (x1, z1, r0), (x0, z0, r1), (x1, z0, r1))
        else: r0, r1 = (x0 + h, y + rise, z1 - h), (x1 - h, y + rise, z1 - h); cs = ((x0, z1, r0), (x0, z0, r0), (x1, z1, r1), (x1, z0, r1))
        if (Vector(r0) - Vector(r1)).length > .1: s.ridge(r0, r1)
        for a, b, r in cs: s.ridge((a, y + .03, b), r)
        s.soffit(x0, z0, x1, z1, y)
    def soffit(s, x0, z0, x1, z1, y, t=.12):
        V = [(x0, y - t, z1), (x1, y - t, z1), (x1, y - t, z0), (x0, y - t, z0), (x0, y + .03, z1), (x1, y + .03, z1), (x1, y + .03, z0), (x0, y + .03, z0)]
        s.add('kiB_paint', V, [[3, 2, 1, 0]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)], cols=['trim'] + ['woodl'] * 4)
    def climber(s, F, pts, col='pink', dens=1.0):
        """Bougainvillea climbing along pts [(u, v, radius)]: a twisted stem and overlapping flowering clumps."""
        if s.lod == 0: s.tube('kiB_paint', [F(u + .06 * math.sin(i * 1.9), v, .08) for i, (u, v, r) in enumerate(pts)], .05, 5, 'wood', .02)
        if s.mid: pts = [q for a, b in zip(pts, pts[1:]) for q in (a, tuple((x + y) / 2 for x, y in zip(a, b)))] + [pts[-1]]          # close the gaps between the lighter clumps
        for u, v, r in pts:
            for _ in range(max(1, round(2 * dens)) if s.lod == 0 and not s.mid else 1):
                k = 1 if s.lod else .85; du, dv = ((s.r.random() - .5) * r * .9, (s.r.random() - .5) * r * 1.2) if s.lod == 0 else (0, 0); p = F(u + du, v + dv - .2 * r, .10); s.tuft(p, r * k * (1 if s.lod == 0 else .95), r * 1.1 * k, col)
    def awning(s, F, u0, u1, v, d, drop=.55, c0='teal', c1='cream'):
        n = max(3, round((u1 - u0) / .30)); g = (u1 - u0) / n
        for k in range(n):
            a, b = u0 + k * g, u0 + (k + 1) * g; c = c0 if k % 2 == 0 else c1; sc = [(a, v - drop - .16), (a + g * .2, v - drop - .235), (a + g * .5, v - drop - .26), (b - g * .2, v - drop - .235), (b, v - drop - .16)]
            V = [F(a, v, .02), F(b, v, .02), F(b, v - drop, d), F(a, v - drop, d)] + [F(p, q, d + .01) for p, q in (sc if s.lod == 0 else (sc[0], sc[-1]))]; f2 = [3, *range(4, len(V)), 2]
            s.add('kiB_paint', V, [[0, 3, 2, 1], f2, [1, 2, 3, 0], f2[::-1]], c)
        if s.lod == 0:
            for x in (u0 + .06, u1 - .06): s.tube('kiB_paint', [F(x, v - drop - .02, d - .03), F(x, v - drop - .45, .03)], .018, 5, 'iron')
    def pot(s, x, y, z, k=1.0, plant='leaf', col='pink'):
        s.lathe('kiB_paint', [(.17 * k, 0), (.24 * k, .30 * k), (.27 * k, .34 * k), (.27 * k, .42 * k), (.22 * k, .42 * k), (.20 * k, .36 * k)], (x, y, z), 10 if s.lod == 0 else 6, cols=['terra'] * 4 + ['soil'] * 2)
        s.tuft((x, y + .36 * k, z), .36 * k, .55 * k, col)

    def obj(s, name, c, weighted=True):
        me = bpy.data.meshes.new(name); V, F_, mi, UV, CO, SM = [], [], [], [], [], []; names = sorted(s.M)
        for k, m in enumerate(names):
            b = s.M[m]; n = len(V); V += [G(*v) for v in b['V']]; tw, th = TILES.get(m, ('', 1, 1))[1:]
            for f, uv, co, sm in zip(b['F'], b['uv'], b['col'], b['sm']):
                F_.append([n + i for i in f]); mi.append(k); SM.append(sm); CO += [(*co, 1)] * len(f)
                if uv: UV += uv
                else:
                    P = [b['V'][i] for i in f]; a, q, r = Vector(P[0]), Vector(P[1]), Vector(P[2]); nn = (q - a).cross(r - a)
                    if nn.length < 1e-9 and len(P) > 3: nn = (r - a).cross(Vector(P[3]) - a)
                    ax = max(range(3), key=lambda i: abs(nn[i])); sg = 1 if nn[ax] >= 0 else -1
                    UV += [((p[0] / tw, -p[2] / th) if ax == 1 else (-sg * p[2] / tw, p[1] / th) if ax == 0 else (sg * p[0] / tw, p[1] / th)) for p in P]
        me.from_pydata(V, [], F_); 
        for m in names: me.materials.append(mat(m))
        me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', SM)
        ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', [x for q in UV for x in q])
        ca = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER'); ca.data.foreach_set('color', [x for q in CO for x in q]); me.update()
        if weighted and s.lod == 0: me.set_sharp_from_angle(angle=math.radians(62))
        o = bpy.data.objects.new(name, me); c.objects.link(o)
        if weighted and s.lod == 0: w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 80
        return o


def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def bbox(o):
    P = [v.co for v in o.data.vertices]; return [round(f(q[i] for q in ((p.x, p.z, -p.y) for p in P)), 2) for f in (min, max) for i in range(3)]
