# Downtown B, phase 3 helpers: everything is modelled in a LOCAL frame at the origin (x right, y up, z front), joined to
# one mesh per asset, then placed with the game's position and rot (three.js rotation.y = Blender rotation z).
import os, math
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
exec(open(KIT + 'downtown_B/lib.py').read(), globals())
TILES.update({'dtB_mallstone': ('mallstone', 2.4, 2.4), 'dtB_shopwin': ('shopfront', 18.0, 6.0), 'dtB_mallglass': ('mallglass', 6.0, 3.0),
              'dtB_wood': ('oak', 1.2, 1.2)})
TROUGH.update({'dtB_mallstone': .55, 'dtB_shopwin': .12, 'dtB_mallglass': .08, 'dtB_wood': .45})
FACT.update({
    'dtB_gold': ((.96, .61, .15), .30, .55, {}), 'dtB_led': ((1.0, .80, .45), .4, 0, {'emit': 3.0}),
    'dtB_bronze': ((.20, .13, .07), .35, 1.0, {}), 'dtB_litpanel': ((1.0, .62, .26), .5, 0, {'emit': .9}),
    'dtB_clearglass': ((.55, .78, .88), .05, 0, {'alpha': .13}), 'dtB_lobby': ((.86, .74, .56), .6, 0, {'emit': .25}),
    'dtB_awning_red': ((.74, .05, .04), .7, 0, {}), 'dtB_awning_cream': ((.92, .86, .72), .7, 0, {}),
    'dtB_teal': ((.02, .30, .33), .45, 0, {}), 'dtB_cream': ((.90, .84, .70), .5, 0, {}),
    'dtB_steel': ((.62, .65, .68), .28, 1.0, {}), 'dtB_navy': ((.03, .06, .14), .4, 0, {}),
    'dtB_coffee': ((.16, .07, .03), .25, 0, {}), 'dtB_steam': ((.96, .96, .96), .8, 0, {}),
    'dtB_pastry': ((.80, .42, .12), .6, 0, {})})

for _n in ('dtB_gold', 'dtB_clearglass'):                          # tuned in phase 3: refresh a cached material
    _m = bpy.data.materials.get(_n)
    if _m: _m['mhB'] = 0; mat(_n)


def custom(name, c, V, F, m, want=None, bev=0.0, closed=True):
    """Mesh from local game coords. closed: recalc outward. want: (x,y,z) every face should look that way."""
    bm = bmesh.new(); vs = [bm.verts.new(G(*v)) for v in V]
    for f in F: bm.faces.new([vs[i] for i in f])
    if closed: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if want:
        w = G(*want); bm.normal_update()
        for f in bm.faces:
            if f.normal.dot(w) < 0: f.normal_flip()
    o = from_bm(name, c, bm, m); box_uv(o)
    if bev: return finish(o, bev, 1)
    return o


def plan_prism(name, c, poly, y0, y1, m, bev=0.0):
    n = len(poly); V = [(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly]
    return custom(name, c, V, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, bev=bev)


def text(name, c, s, capheight, at, m, depth=.06, yaw=0.0, bold=.0, width=None, res=4):
    """Lettering facing local +z, centred on at (x, y middle, z back face). Blender's built-in font."""
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = depth / 2; cu.offset = bold; cu.resolution_u = res
    t = bpy.data.objects.new(name + '_c', cu); c.objects.link(t); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(t.evaluated_get(dg))
    bpy.data.objects.remove(t); bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    k = capheight / (max(ys) - min(ys)); cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    kx = k if not width else min(k, width / (max(xs) - min(xs))); kz = depth / (max(zs) - min(zs))
    for v in me.vertices: v.co = G(at[0] + (v.co.x - cx) * kx, at[1] + (v.co.y - cy) * k, at[2] + (v.co.z - min(zs)) * kz)
    me.materials.clear(); me.materials.append(mat(m)); me.update()
    o = bpy.data.objects.new(name, me); c.objects.link(o); box_uv(o)
    for p in me.polygons: p.use_smooth = False
    return o


def join(objs, name):
    """Apply modifiers, join to one mesh; normals keep their custom shading."""
    objs = [o for o in objs if o]; a = objs[0]
    for o in objs:
        if o.data.users > 1: o.data = o.data.copy()
    with bpy.context.temp_override(selected_editable_objects=objs, selected_objects=objs, active_object=a, object=a):
        bpy.ops.object.convert(target='MESH')
    with bpy.context.temp_override(selected_editable_objects=objs, selected_objects=objs, active_object=a, object=a):
        bpy.ops.object.join()
    a.name = name; a.data.name = name
    return a


def place(o, fr, local=(0, 0, 0), yaw=0.0):
    """Put a local-frame object at the game frame fr {x, z, rot}."""
    M = Matrix.Translation(G(fr['x'], 0, fr['z'])) @ Matrix.Rotation(fr['rot'], 4, 'Z') @ Matrix.Translation(G(*local)) @ Matrix.Rotation(yaw, 4, 'Z')
    o.matrix_world = M; return o


def arch_pts(a, sill, spring, apex, seg=8):
    """Pointed arch outline (x, y), counter-clockwise from the bottom left. Convex."""
    h = apex - spring
    if h < a * 1.02:                                                  # low arch: half an ellipse (a pointed one would dip at the top)
        R = [(a * math.cos(math.pi / 2 * k / seg), spring + h * math.sin(math.pi / 2 * k / seg)) for k in range(seg + 1)]
        return [(-a, sill), (a, sill)] + R + [(-x, y) for x, y in R[::-1][1:]]
    r = (a * a + h * h) / (2 * a); R = []
    th = math.atan2(h, r - a) if r > a else math.pi - math.atan2(h, a - r)
    for k in range(seg + 1):
        t = th * k / seg; R.append((a - r + r * math.cos(t), spring + r * math.sin(t)))
    return [(-a, sill), (a, sill)] + R + [(-x, y) for x, y in R[::-1][1:]]


def clip(P, p, d):
    """Segment of the line p + t d inside the convex ccw polygon P."""
    t0, t1 = -1e9, 1e9
    for i in range(len(P)):
        a, b = P[i - 1], P[i]; ex, ey = b[0] - a[0], b[1] - a[1]
        if abs(ex) + abs(ey) < 1e-9: continue
        num = ex * (p[1] - a[1]) - ey * (p[0] - a[0]); den = ex * d[1] - ey * d[0]       # inside: num + t den >= 0
        if abs(den) < 1e-9:
            if num < 0: return None
            continue
        t = -num / den
        if den > 0: t0 = max(t0, t)
        else: t1 = min(t1, t)
    return (t0, t1) if t1 - t0 > .08 else None
