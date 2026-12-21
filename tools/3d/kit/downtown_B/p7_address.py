# Downtown B, part 7.2: The Address Downtown on its podium (L1): a slim stadium tower, cream fins, a stepped crown curving up to a spire.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/downtown_B/p7_lib.py')).read(), L)
globals().update({k: v for k, v in L.items() if not k.startswith('__')})
c = coll('dtB_city'); [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects) if o.name.startswith('dtB_address')]
CX, CZ, ROT, Y0, YT = 162.0, 244.0, .45, 18.8, 236.0; T = (math.cos(ROT), math.sin(ROT)); N = (-T[1], T[0]); GL, b = 'dtB_towerglass', B5()
def stadium(u0, u1, d, n=6):
    """Plan between u0 and u1 along T, depth d, round ends; counter-clockwise."""
    r = d / 2; P = [(u1 - r + r * math.cos(t), r * math.sin(t)) for t in [-math.pi / 2 + math.pi * k / n for k in range(n + 1)]] + [(u0 + r - r * math.cos(t), -r * math.sin(t)) for t in [-math.pi / 2 + math.pi * k / n for k in range(n + 1)]]
    return [(CX + T[0] * u + N[0] * v, CZ + T[1] * u + N[1] * v) for u, v in P]
def gw(R, y0, y1):
    """Glass ring with panes following the arc length, so the round ends keep whole, even panes."""
    s = 0; n = len(R)
    for i in range(n):
        p, q = R[i], R[(i + 1) % n]; l = math.dist(p, q); e = s + l
        b.face(W0, [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], GL, (q[1] - p[1], p[0] - q[0], 0), uv=[(s / 12, 0), (e / 12, 0), (e / 12, (y1 - y0) / 14.4), (s / 12, (y1 - y0) / 14.4)], smooth=True); s = e
base = stadium(-20, 20, 22); k = 7; st = (YT - Y0) / k
for j in range(k):
    gw(base, Y0 + j * st, Y0 + (j + 1) * st); y = Y0 + (j + 1) * st; O = grow(base, .6)
    strip(b, base, y - .7, O, y - .4, WT); strip(b, O, y - .4, O, y + .3, WT); strip(b, O, y + .3, base, y + .6, WT)
def ribs(y0, y1, d, us):
    for u in us:
        for s in (-1, 1):
            v = s * d / 2; t = (T[0] * s * -1, T[1] * s * -1); fr = ((CX + T[0] * u + N[0] * (v + s * .75), CZ + T[1] * u + N[1] * (v + s * .75)), t, (-t[1], t[0])); b.box(fr, -.45, .45, 0, .8, y0, y1, WT, skip='kbt'); b.face(fr, [(-.45, 0, y1), (.45, 0, y1), (.45, .8, y1), (-.45, .8, y1)], WT, (0, 0, 1))
ribs(Y0, YT + 3, 22, (-8, -4.8, -1.6, 1.6, 4.8, 8)); flat(b, base, YT + .3, RF)
y = YT; n = 8                                                          # crown: steps that climb towards the +T end in a curve
for q in range(n):
    f = (q + 1) / n; u0 = -20 + 33 * f ** .8; d = 22 * (1 - .52 * f); R = stadium(u0, 19.6 - 1.2 * f, d, 5); h = 7.6; gw(R, y, y + h); O = grow(R, .55); strip(b, R, y + h - .7, O, y + h - .4, WT); strip(b, O, y + h - .4, O, y + h + .3, WT); flat(b, O, y + h + .3, WT); y += h
px, pz = CX + T[0] * 16.0, CZ + T[1] * 16.0; b.lathe(W0, px, pz, [(1.5, y), (1.2, y + 12), (1.45, y + 12.4), (1.45, y + 13.2), (.85, y + 13.6), (.6, y + 30), (.8, y + 30.3), (.8, y + 30.9), (.4, y + 31.3), (0, y + 50)], SV, seg=8)
for a in (0, 1):                                                      # entrance canopy band round the podium roof, garden terrace rail
    R = stadium(-23 - a, 23 + a, 28 + 2 * a); strip(b, R, 19.5, R, 20.3 - .25 * a, WT); flat(b, R, 20.3 - .25 * a, WT) if a == 0 else None
o = b.done('dtB_address', c, dist=.002); bpy.context.view_layer.update(); pod = [tuple(p) for p in DATA['L'][1]['r']]
result = {'tris': tris([o]), 'top': round(y + 50, 1), 'tower_outside_podium': round(max(sdist(p, pod) for p in base), 2)}
