# street views for the pictures: free road points with houses on both sides and a long clear look ahead
from geo import *
import p2_tenements as T, json
def free(x, z, r=1.2): return all(T.bld_at(x + r * cos(a), z + r * sin(a)) < 0 for a in (0, 1.57, 3.14, 4.71))
def run(x, z, a, m=90):
    d = 0
    while d < m and T.bld_at(x + cos(a) * d, z + sin(a) * d) < 0: d += 1.5
    return d
out = [dict(name='castle_view', p=[-172, 3, -168], t=[0, 45, 30]), dict(name='aerial', p=[-260, 140, -260], t=[80, 10, 40], fov=60)]
for nm, x0, x1, z0, z1 in (('mile', 200, 370, -90, 60), ('grassmarket', -60, 160, 130, 280), ('princes', -330, 330, -330, -200), ('south', 100, 360, 60, 330), ('stcuth', -330, -160, -230, 60)):
    best = None
    for i in range(500):
        rnd = random.Random(i); x, z, a = rnd.uniform(x0, x1), rnd.uniform(z0, z1), rnd.uniform(0, 6.28)
        if not free(x, z): continue
        f = run(x, z, a); l, r = run(x + 8 * cos(a), z + 8 * sin(a), a + 1.57, 40), run(x + 8 * cos(a), z + 8 * sin(a), a - 1.57, 40)
        sc = min(f, 60) - 1.6 * max(l, r) - 3 * max(0, 5 - min(l, r))
        if best is None or sc > best[0]: best = (sc, x, z, a, f, l, r)
    sc, x, z, a, f, l, r = best; print(nm, [round(v, 1) for v in best]); out.append(dict(name=nm, p=[round(x, 1), 2.6, round(z, 1)], t=[round(x + 30 * cos(a), 1), 6.5, round(z + 30 * sin(a), 1)], fov=62))
lm = []
for nm, want in (('The Parish Church of St Cuthbert', 30), ('Church of St John the Evangelist', 34), ('Royal Scottish Academy', 38), ('National Gallery', 38), ('New College', 40), ('The Hub', 40)):
    b = next(b for b in BLD if b['n'] == nm); cx, cz = b['c']; best = None
    for i in range(400):
        rnd = random.Random(i); a = rnd.uniform(0, 6.28); d = rnd.uniform(want, want + 30); x, z = cx + d * cos(a), cz + d * sin(a)
        if not free(x, z): continue
        f = run(x, z, a + pi, d); sc = f - .3 * d
        if best is None or sc > best[0]: best = (sc, x, z)
    lm.append(dict(name=nm.split()[-1][:5].lower() + nm.split()[0][:3].lower(), p=[round(best[1], 1), ground(best[1], best[2]) + 2.6, round(best[2], 1)], t=[round(cx, 1), b['y0'] + b['h'] * .55, round(cz, 1)], fov=70))
g, m = GATE, MILE; lm.append(dict(name='gate', p=[g[0] + (m[0] - g[0]) * .42, ground(g[0] + (m[0] - g[0]) * .42, g[1] + (m[1] - g[1]) * .42) + 2.6, g[1] + (m[1] - g[1]) * .42], t=[g[0], 44, g[1]], fov=65))
json.dump(lm, open('shots_lm.json', 'w')); json.dump(out, open('shots.json', 'w'))
