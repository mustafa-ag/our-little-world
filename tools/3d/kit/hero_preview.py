# Quick local preview of the hero sculpt: sphere-traces the same distance fields the Blender script meshes.
import sys, types, math, time, numpy as np
from PIL import Image
for mname in ('bpy', 'bmesh', 'mathutils'): sys.modules[mname] = types.ModuleType(mname)
sys.modules['mathutils'].Vector = object
PATH = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'hero_mama.py')
def load():
    sys.argv = ['x', '--', '/tmp', 'none']; src = open(PATH).read(); src = src[:src.index('\ntry: main()')]
    ns = {'__file__': PATH, '__name__': 'hero'}; exec(compile(src, PATH, 'exec'), ns); return ns
def build_parts(ns, names=None):
    out = []; CX = ns['CX']
    for p in ns['PARTS']:
        out.append((p['name'], p['field'], p['colors'], np.array(p['lo']), np.array(p['hi'])))
        if p.get('mirror'):
            lo = np.array(p['lo']); hi = np.array(p['hi']); out.append((p['mirror'], ns['mirrored'](p['field']), ns['mirrored_c'](p['colors']), np.array([2 * CX - hi[0], lo[1], lo[2]]), np.array([2 * CX - lo[0], hi[1], hi[2]])))
    E, ER = ns['E'], ns['ER']
    hinv = ns['hinv']; HS = ns['HS']
    out.append(('eyes', lambda P: ns['sphere']((np.abs(hinv(P)[0] - CX), hinv(P)[1], hinv(P)[2]), E, ER) * HS, None, np.array([CX - .07, E[1] - .04, E[2] - .04]), np.array([CX + .07, E[1] + .04, E[2] + .05])))
    if names: out = [o for o in out if o[0] in names or o[0].split('_')[0] in names]
    return out
def render(ns, yaw=0., pitch=0., cen=(0, 1.555, 0), half=(.115, .15), px=.0005, parts=None, out=None):
    F32 = np.float32; W = int(2 * half[0] / px); Hh = int(2 * half[1] / px); cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    f = np.array([-sy * cp, -sp, -cy * cp]); r = np.array([cy, 0, -sy]); u = np.cross(r, f); u = -u if u[1] < 0 else u
    sx = (np.arange(W) + .5) * px - half[0]; sv = half[1] - (np.arange(Hh) + .5) * px; SX, SV = np.meshgrid(sx, sv)
    O = np.array(cen)[None, :] + SX.ravel()[:, None] * r + SV.ravel()[:, None] * u - f * .9; O = O.astype(F32); N = len(O)
    E, ER, CX = ns['E'], ns['ER'], ns['CX']; PL = build_parts(ns, parts)
    def pd(part, X, Y, Z):
        lo, hi = part[3], part[4]; qx = np.maximum(lo[0] - X, X - hi[0]); qy = np.maximum(lo[1] - Y, Y - hi[1]); qz = np.maximum(lo[2] - Z, Z - hi[2]); bd = np.maximum(qx, np.maximum(qy, qz))
        o = np.maximum(bd, .045); m = bd < .045
        if m.any(): o[m] = part[1]((X[m], Y[m], Z[m]))
        return o
    def fields(X, Y, Z): return [pd(p, X, Y, Z) for p in PL]
    def scene(X, Y, Z):
        fs = fields(X, Y, Z); d = fs[0]
        for q in fs[1:]: d = np.minimum(d, q)
        return d
    t = np.zeros(N, F32); hit = np.zeros(N, bool); act = np.arange(N)
    for it in range(140):
        P = O[act] + f.astype(F32) * t[act, None]; d = scene(P[:, 0], P[:, 1], P[:, 2]); t[act] += (d * .8).astype(F32)
        done = d < max(.00012, px * .12); hit[act[done]] = True; act = act[~done & (t[act] < 1.8)]
        if len(act) == 0: break
    idx = np.nonzero(hit)[0]; P = O[idx] + f.astype(F32) * t[idx, None]; X, Y, Z = P[:, 0], P[:, 1], P[:, 2]; e = max(.0004, px * .5)
    nrm = np.stack([scene(X + e, Y, Z) - scene(X - e, Y, Z), scene(X, Y + e, Z) - scene(X, Y - e, Z), scene(X, Y, Z + e) - scene(X, Y, Z - e)], 1); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
    fs = fields(X, Y, Z); which = np.argmin(np.stack(fs, 1), 1); col = np.zeros((len(idx), 3), F32); rough = np.full(len(idx), .5, F32); metal = np.zeros(len(idx), F32)
    for k, p in enumerate(PL):
        m = which == k
        if not m.any(): continue
        if p[0] == 'eyes':
            hx, hy, hz = ns['hinv']((X[m], Y[m], Z[m])); dx, dy, dz = np.abs(hx - CX) - E[0], hy - E[1], hz - E[2]; tt = np.arccos(np.clip(dz / ER, -1, 1)); pp = np.arctan2(dy, dx); col[m] = ns['eye_colors'](tt, pp); rough[m] = .06
        else: c, o_ = p[2](X[m], Y[m], Z[m]); col[m] = c; rough[m] = o_[:, 1]; metal[m] = o_[:, 2]
    a1 = .008; a2 = .03
    ao = np.clip(scene(X + nrm[:, 0] * a1, Y + nrm[:, 1] * a1, Z + nrm[:, 2] * a1) / a1, 0, 1) ** .8 * .6 + .4 * np.clip(scene(X + nrm[:, 0] * a2, Y + nrm[:, 1] * a2, Z + nrm[:, 2] * a2) / a2, 0, 1)
    def L(d): d = np.array(d, float); return d / np.linalg.norm(d)
    key = L(r * .55 + np.array([0, .65, 0]) - f * .75); fill = L(-r * .8 + np.array([0, .2, 0]) - f * .6); rim = L(-r * .5 + np.array([0, .5, 0]) + f * .8); V = -f
    dk = np.clip((nrm @ key + .25) / 1.25, 0, 1); df = np.clip((nrm @ fill + .4) / 1.4, 0, 1); dr = np.clip(nrm @ rim, 0, 1) ** 2
    Hv = L(key + V); spec = np.clip(nrm @ Hv, 0, 1) ** (4 / np.maximum(rough, .05) ** 2 * .5) * (1 - rough) ** 2
    lit = col * (1.15 * dk[:, None] * np.array([1, .96, .9]) + .38 * df[:, None] * np.array([.85, .9, 1.]) + .22) * ao[:, None] + .5 * dr[:, None] * ao[:, None] * .3 + spec[:, None] * (.7 + 1.5 * metal[:, None] * col)
    img = np.tile(np.array([.33, .36, .41], F32), (N, 1)); img[idx] = lit; img = np.clip(img, 0, 1) ** (1 / 2.2)
    im = Image.fromarray((img.reshape(Hh, W, 3) * 255).astype(np.uint8))
    if out: im.save(out)
    return im
if __name__ == '__main__':
    AV = list(sys.argv); ns = load(); sys.argv = AV; t0 = time.time(); views = [(0, 0), (35, 0), (90, 0)] if len(sys.argv) < 3 else [tuple(map(float, v.split(','))) for v in sys.argv[2].split(';')]
    kw = eval(sys.argv[3]) if len(sys.argv) > 3 else {}
    ims = [render(ns, y, p, **kw) for (y, p) in views]; g = Image.new('RGB', (sum(i.width for i in ims), ims[0].height)); x = 0
    for i in ims: g.paste(i, (x, 0)); x += i.width
    g.save(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/olw3d/hp.png'); print('%.1fs' % (time.time() - t0), g.size)
