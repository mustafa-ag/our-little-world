# Sculpting toolkit for hero characters: shapes are blended as signed-distance fields in numpy (smooth unions / carving),
# turned into a dense mesh with surface nets, painted per vertex, then rendered and baked in Blender.
# Authoring coords are GAME coords (x right, y up, z forward); converted to Blender only when meshes are created.
import bpy, bmesh, math, sys, os, time
import numpy as np
from mathutils import Vector

F32 = np.float32
def G2B(p): return (p[0], -p[2], p[1])
def srgb(h):
    if not isinstance(h, str): return np.array(h, F32)
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([(x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c], F32)

class Grid:
    def __init__(s, lo, hi, h):
        s.h = h; s.lo = np.array(lo, F32); n = [int(math.ceil((hi[i] - lo[i]) / h)) + 1 for i in range(3)]; s.shape = tuple(n)
        s.X = (lo[0] + h * np.arange(n[0], dtype=F32)).reshape(-1, 1, 1); s.Y = (lo[1] + h * np.arange(n[1], dtype=F32)).reshape(1, -1, 1); s.Z = (lo[2] + h * np.arange(n[2], dtype=F32)).reshape(1, 1, -1)
    @property
    def P(s): return (s.X, s.Y, s.Z)

# ---- distance primitives; P is a tuple of broadcastable coordinate arrays ----
def rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return {'x': ((1, 0, 0), (0, c, -s), (0, s, c)), 'y': ((c, 0, s), (0, 1, 0), (-s, 0, c)), 'z': ((c, -s, 0), (s, c, 0), (0, 0, 1))}[axis]
def mmul(A, B): return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def local(P, c, R=None):
    x, y, z = P[0] - c[0], P[1] - c[1], P[2] - c[2]
    if R is None: return x, y, z
    # R maps local -> world, so local = R^T * world
    return (R[0][0] * x + R[1][0] * y + R[2][0] * z, R[0][1] * x + R[1][1] * y + R[2][1] * z, R[0][2] * x + R[1][2] * y + R[2][2] * z)
def sphere(P, c, r): x, y, z = local(P, c); return np.sqrt(x * x + y * y + z * z) - r
def ell(P, c, r, R=None):
    x, y, z = local(P, c, R); k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def cap(P, a, b, ra, rb):
    ax, ay, az = P[0] - a[0], P[1] - a[1], P[2] - a[2]; bx, by, bz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; bb = bx * bx + by * by + bz * bz
    t = np.clip((ax * bx + ay * by + az * bz) / bb, 0, 1); dx, dy, dz = ax - bx * t, ay - by * t, az - bz * t
    return np.sqrt(dx * dx + dy * dy + dz * dz) - (ra + (rb - ra) * t)
def box(P, c, half, r=0., R=None):
    x, y, z = local(P, c, R); qx, qy, qz = np.abs(x) - half[0] + r, np.abs(y) - half[1] + r, np.abs(z) - half[2] + r
    return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - r
def torus(P, c, R_, r, Rm=None, sy=1.):
    x, y, z = local(P, c, Rm); q = np.sqrt(x * x + z * z) - R_; return np.sqrt(q * q + (y / sy) ** 2) - r
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ssub(a, b, k): return -smin(-a, b, k)          # a with b carved out
def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def mirror(P, cx=0.): return (np.abs(P[0] - cx) + cx, P[1], P[2])
def vnoise(P, freq, seed=0.):
    """cheap smooth pseudo-noise in [-1,1] from a few rotated sines"""
    x, y, z = P[0] * freq, P[1] * freq, P[2] * freq
    return (np.sin(x * 1.0 + y * 1.7 + seed) * np.cos(z * 1.3 - x * .6 + seed * 2.1) + np.sin(y * 2.1 - z * 1.1 + seed * .7) * np.cos(x * 1.9 + z * .8) * .7 + np.sin(z * 2.9 + x * 2.3 + y * .5 + seed * 1.3) * .4) / 2.1

# ---- meshing ----
_CORN = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]
_EDG = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
def surface_nets(f, lo, h):
    """Dual contouring without normals: one vertex per sign-changing cell, one quad per sign-changing grid edge."""
    ins = f < 0; nx, ny, nz = f.shape; c = np.zeros((nx - 1, ny - 1, nz - 1), np.uint8)
    for (a, b, d) in _CORN: c += ins[a:nx - 1 + a, b:ny - 1 + b, d:nz - 1 + d]
    I, J, K = np.nonzero((c > 0) & (c < 8)); n = len(I); vid = np.full(c.shape, -1, np.int32); vid[I, J, K] = np.arange(n, dtype=np.int32)
    acc = np.zeros((n, 3), F32); cnt = np.zeros(n, F32); fv = [f[I + a, J + b, K + d] for (a, b, d) in _CORN]
    for (a, b) in _EDG:
        fa, fb = fv[a], fv[b]; m = (fa < 0) != (fb < 0); t = np.where(m, fa / np.where(m, fa - fb, 1), 0).astype(F32)
        pa = np.array(_CORN[a], F32); pb = np.array(_CORN[b], F32); acc += m[:, None] * (pa + (pb - pa) * t[:, None]); cnt += m
    V = np.asarray(lo, F32) + h * (np.stack([I, J, K], 1).astype(F32) + acc / cnt[:, None]); quads = []
    m = ins[:-1, 1:-1, 1:-1] != ins[1:, 1:-1, 1:-1]; i, j, k = np.nonzero(m)
    q = np.stack([vid[i, j, k], vid[i, j + 1, k], vid[i, j + 1, k + 1], vid[i, j, k + 1]], 1); fl = ins[i, j + 1, k + 1]; q[fl] = q[fl][:, ::-1]; quads.append(q)
    m = ins[1:-1, :-1, 1:-1] != ins[1:-1, 1:, 1:-1]; i, j, k = np.nonzero(m)
    q = np.stack([vid[i, j, k], vid[i, j, k + 1], vid[i + 1, j, k + 1], vid[i + 1, j, k]], 1); fl = ins[i + 1, j, k + 1]; q[fl] = q[fl][:, ::-1]; quads.append(q)
    m = ins[1:-1, 1:-1, :-1] != ins[1:-1, 1:-1, 1:]; i, j, k = np.nonzero(m)
    q = np.stack([vid[i, j, k], vid[i + 1, j, k], vid[i + 1, j + 1, k], vid[i, j + 1, k]], 1); fl = ins[i + 1, j + 1, k]; q[fl] = q[fl][:, ::-1]; quads.append(q)
    return V, np.ascontiguousarray(np.concatenate(quads)[:, ::-1]).astype(np.int32)

def link(o): bpy.context.scene.collection.objects.link(o); return o
def smooth_np(V, Q, iters=1, factor=.5):
    """Laplacian smoothing on the quad mesh, in numpy (bmesh is far too slow for millions of vertices)."""
    n = len(V); k = Q.shape[1]
    for _ in range(iters):
        acc = np.zeros((n, 3), np.float64); cnt = np.zeros(n, np.float64)
        for a in range(k):
            i0 = Q[:, a]; i1 = Q[:, (a + 1) % k]
            for c in range(3): acc[:, c] += np.bincount(i0, weights=V[i1, c], minlength=n) + np.bincount(i1, weights=V[i0, c], minlength=n)
            cnt += np.bincount(i0, minlength=n) + np.bincount(i1, minlength=n)
        V = (V + factor * (acc / np.maximum(cnt, 1)[:, None] - V)).astype(F32)
    return V
def make_mesh(name, V, Q, smooth_iter=0):
    """V: (n,3) game coords; Q: (m,4) or (m,3) indices."""
    if smooth_iter: V = smooth_np(V, Q, smooth_iter)
    me = bpy.data.meshes.new(name); n = len(V); m = len(Q); k = Q.shape[1]
    co = np.empty((n, 3), F32); co[:, 0] = V[:, 0]; co[:, 1] = -V[:, 2]; co[:, 2] = V[:, 1]
    me.vertices.add(n); me.vertices.foreach_set('co', co.ravel()); me.loops.add(m * k); me.loops.foreach_set('vertex_index', np.ascontiguousarray(Q).ravel().astype(np.int32))
    me.polygons.add(m); me.polygons.foreach_set('loop_start', np.arange(m, dtype=np.int32) * k)
    try: me.polygons.foreach_set('loop_total', np.full(m, k, np.int32))
    except Exception: pass
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update()
    return link(bpy.data.objects.new(name, me))
def verts_game(o):
    n = len(o.data.vertices); co = np.empty(n * 3, F32); o.data.vertices.foreach_get('co', co); co = co.reshape(n, 3)
    return (co[:, 0].copy(), co[:, 2].copy(), -co[:, 1].copy())
def set_colors(o, rgb, orm=None):
    """rgb: (n,3) linear; orm: (n,3) = (ao, roughness, metal)."""
    me = o.data; n = len(me.vertices)
    for name, arr in (('Col', rgb), ('Orm', orm)):
        if arr is None: continue
        a = me.color_attributes.get(name) or me.color_attributes.new(name, 'FLOAT_COLOR', 'POINT'); d = np.ones((n, 4), F32); d[:, :3] = arr; a.data.foreach_set('color', d.ravel())
    me.color_attributes.active_color = me.color_attributes['Col']
def mix(a, b, t): return a + (b - a) * t[:, None]

def sculpt_np(name, grid, field, smooth_iter=1, cells=3_000_000):
    """Evaluate the field in slabs (keeps memory flat), mesh it, smooth it. Returns vertices (game coords) and quads."""
    t0 = time.time(); nx, ny, nz = grid.shape; f = np.empty(grid.shape, F32); step = max(1, cells // (nx * nz))
    for a in range(0, ny, step):
        b = min(ny, a + step); f[:, a:b, :] = np.broadcast_to(field((grid.X, grid.Y[:, a:b, :], grid.Z)), (nx, b - a, nz))
    V, Q = surface_nets(f, grid.lo, grid.h); del f
    if smooth_iter: V = smooth_np(V, Q, smooth_iter)
    print('sculpt', name, grid.shape, 'verts', len(V), 'quads', len(Q), '%.1fs' % (time.time() - t0)); sys.stdout.flush(); return V, Q
def sculpt(name, grid, field, smooth_iter=1):
    V, Q = sculpt_np(name, grid, field, smooth_iter); return make_mesh(name, V, Q)
def chunked(fn, X, Y, Z, n=400_000):
    """Run a colour function over big vertex arrays in pieces."""
    outs = [fn(X[a:a + n], Y[a:a + n], Z[a:a + n]) for a in range(0, len(X), n)]; return tuple(np.concatenate([o[k] for o in outs]) for k in range(len(outs[0])))
def torus_mesh(name, c, axis, R, r, seg=96, ring=20, squash=1.):
    axis = np.array(axis, float); axis /= np.linalg.norm(axis); u = np.cross(axis, (0, 1, 0) if abs(axis[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(axis, u)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False); b = np.linspace(0, 2 * np.pi, ring, endpoint=False); A, B = np.meshgrid(a, b, indexing='ij')
    rad = R + r * np.cos(B); P = np.array(c)[None, None, :] + rad[..., None] * (np.cos(A)[..., None] * u + np.sin(A)[..., None] * v) + (r * squash * np.sin(B))[..., None] * axis
    Q = [(i * ring + j, ((i + 1) % seg) * ring + j, ((i + 1) % seg) * ring + (j + 1) % ring, i * ring + (j + 1) % ring) for i in range(seg) for j in range(ring)]
    return make_mesh(name, P.reshape(-1, 3).astype(F32), np.array(Q, np.int32))

# ---- materials / render ----
def skin_material(name, sss=.0, sheen=0., coat=0., aniso=0., weave=0., pores=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    o = nt.nodes.new('ShaderNodeAttribute'); o.attribute_name = 'Orm'; sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o.outputs['Color'], sp.inputs['Color'])
    nt.links.new(sp.outputs['Green'], b.inputs['Roughness']); nt.links.new(sp.outputs['Blue'], b.inputs['Metallic'])
    def setv(k, v):
        if k in b.inputs: b.inputs[k].default_value = v
    if sss:
        setv('Subsurface Weight', sss); setv('Subsurface Radius', (1., .35, .2)); setv('Subsurface Scale', .012)
        nt.links.new(a.outputs['Color'], b.inputs['Subsurface Color']) if 'Subsurface Color' in b.inputs else None
    if sheen: setv('Sheen Weight', sheen); setv('Sheen Roughness', .45)
    if coat: setv('Coat Weight', coat); setv('Coat Roughness', .04)
    if aniso: setv('Anisotropic', aniso)
    if weave or pores:
        tc = nt.nodes.new('ShaderNodeTexCoord'); bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = weave or pores; bump.inputs['Distance'].default_value = .0004
        if weave:
            w1 = nt.nodes.new('ShaderNodeTexWave'); w2 = nt.nodes.new('ShaderNodeTexWave'); w2.bands_direction = 'Z'
            for w in (w1, w2): w.inputs['Scale'].default_value = 420.; w.inputs['Distortion'].default_value = .6; w.inputs['Detail'].default_value = 1.; nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
            mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; nt.links.new(w1.outputs['Fac'], mx.inputs[0]); nt.links.new(w2.outputs['Fac'], mx.inputs[1]); nt.links.new(mx.outputs[0], bump.inputs['Height'])
        else:
            nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900.; nz.inputs['Detail'].default_value = 3.; nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

def setup_render(res=(1000, 1250), samples=64):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type = 'METAL'; prefs.get_devices()
        for d in prefs.devices: d.use = True
        sc.cycles.device = 'GPU'
    except Exception as e: print('gpu', e)
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.film_transparent = False
    for vt in ((os.environ.get('OLW_VT') or 'AgX'), 'AgX', 'Filmic'):
        try: sc.view_settings.view_transform = vt; break
        except Exception: pass
    for lk in ('AgX - Punchy', 'AgX - Medium High Contrast'):
        try: sc.view_settings.look = lk; break
        except Exception: pass
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.55, .62, .72, 1); bg.inputs[1].default_value = .35
def add_light(kind, loc, energy, size=1., color=(1, 1, 1), target=(0, 1.2, 0)):
    d = bpy.data.lights.new(kind, 'AREA'); d.energy = energy; d.size = size; d.color = color; o = link(bpy.data.objects.new(kind, d)); o.location = G2B(loc)
    v = Vector(G2B(target)) - o.location; o.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler(); return o
def add_camera(loc, target, lens=70, dof=None):
    c = bpy.data.cameras.new('cam'); c.lens = lens; o = link(bpy.data.objects.new('cam', c)); o.location = G2B(loc)
    v = Vector(G2B(target)) - o.location; o.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = o
    if dof: c.dof.use_dof = True; c.dof.focus_distance = v.length; c.dof.aperture_fstop = dof
    return o
def backdrop(color=(.62, .66, .72)):
    """Seamless studio sweep: floor curving up into a back wall (behind -z), wide enough for any camera here."""
    prof = [(9., 0.)] + [(-4.5 - 2.5 * math.sin(a), 2.5 - 2.5 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)] + [(-7., 12.)]
    V = []; Q = []
    for k, (z, y) in enumerate(prof): V += [(-14, y, z), (14, y, z)]
    for k in range(len(prof) - 1): Q.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    V = np.array(V, F32); Q = np.array(Q, np.int32); objs = []
    for nm, flip in (('backdrop', False), ('backdrop2', True)):
        W = V.copy()
        if flip: W[:, 2] = -W[:, 2]; W[:, 2] = np.where(W[:, 2] < 8.9, W[:, 2], W[:, 2])
        o = make_mesh(nm, W, Q if not flip else np.ascontiguousarray(Q[:, ::-1])); m = bpy.data.materials.new('bd'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = .9
        o.data.materials.append(m); objs.append(o)
        if not flip: break
    return objs[0]
def render(path):
    bpy.context.scene.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); print('rendered', os.path.basename(path), '%.1fs' % (time.time() - t)); sys.stdout.flush()
