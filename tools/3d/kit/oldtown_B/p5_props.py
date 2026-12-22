# Old Town B, part 5: props. Prototypes P_<kind>_<lod> at the origin (the game instances them), and fixed dressing:
# bunting over the Old Town streets, flower beds in the gardens (flat: no collision), slope bushes and trees on the rock.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *
from p3_castle import rays, radius
INST = {}; BARK = (.34, .20, .11)


def tree(name, seed, g0, g1, h=7.4):
    rnd = random.Random(seed); hub = h * .60; L = [(0, h * .66, 0, h * .27)]
    for k in range(5): a = k * 2 * pi / 5 + rnd.uniform(-.3, .3); L.append((cos(a) * h * .20, hub + rnd.uniform(-.5, .5), sin(a) * h * .20, h * rnd.uniform(.17, .215)))
    L.append((rnd.uniform(-.4, .4), h * .86, rnd.uniform(-.4, .4), h * .17))
    at(None, name='P_%s_0' % name)
    tube('atlas', [(0, -.2, 0), (.03, .5, 0), (.0, 1.4, .05), (.08, 2.6, 0), (.05, hub, 0)], [.34, .22, .18, .16, .10], 7, BARK, 'p_wood')
    for k in range(3): a = k * 2.1 + .5; tube('atlas', [(.03, 1.9 + k * .2, 0), (cos(a) * .7, 2.9, sin(a) * .7), (cos(a) * 1.3, hub, sin(a) * 1.3)], [.11, .08, .04], 5, BARK, 'p_wood')
    for i, (x, y, z, r) in enumerate(L): blob('leaf', (x, y, z), r, (1.08, .86, 1.08), 1, seed + i, .09, g0, g1)
    at(None, name='P_%s_1' % name); tube('atlas', [(0, -.2, 0), (.03, hub, 0)], [.24, .13], 5, BARK, 'p_wood')
    for i, (x, y, z, r) in enumerate([L[0], L[1], L[3], L[6]]): blob('leaf', (x * (1.15 if i else 1), y, z * (1.15 if i else 1)), r * 1.22, (1.1, .86, 1.1), 1 if i == 0 else 0, seed + i, .09, g0, g1)
    at(None, name='P_%s_2' % name); tube('atlas', [(0, -.2, 0), (.03, hub, 0)], [.24, .13], 3, BARK, 'p_wood'); blob('leaf', (0, h * .66, 0), h * .35, (1.05, .84, 1.05), 0, seed, .08, g0, g1); blob('leaf', (h * .12, h * .80, h * .05), h * .2, (1, .9, 1), 0, seed + 3, .08, g0, g1)


def bush():
    at(None, name='P_bush_0')
    for i, (x, z, r) in enumerate([(0, 0, .62), (.55, .15, .44), (-.45, .3, .46), (.05, -.45, .42)]): blob('leaf', (x, r * .62, z), r, (1.1, .85, 1.1), 1, 40 + i, .10, (.10, .26, .06), (.62, .86, .26))
    for k in range(9): a = k * 2.4; blob('atlas', (cos(a) * .55, .72 + .14 * sin(k * 3.1), sin(a) * .5), .09, (1, 1, 1), 0, k, .1, (.9, .55, .05), (1, .80, .12), tex='p_flowers')
    at(None, name='P_bush_1'); blob('leaf', (0, .36, 0), .78, (1.2, .8, 1.1), 0, 40, .1, (.10, .26, .06), (.66, .86, .24))


def lamp():
    """cast-iron street lamp: fluted post on a stepped base, ladder bar, tapering glass lantern with a crown"""
    c = (.035, .05, .06); g = (1, .82, .46)
    at(None, name='P_lamp_0'); o = (0, 0, 0)
    lathe('atlas', [(.24, 0), (.24, .14), (.17, .2), (.18, .62), (.12, .72), (.075, .9), (.06, 2.6), (.09, 2.66), (.055, 2.74), (.045, 3.35), (.10, 3.42)], o, 8, c, 'p_iron')
    tube('atlas', [(-.34, 3.0, 0), (.34, 3.0, 0)], .025, 5, c, 'p_iron'); lathe('atlas', [(.10, 3.42), (.235, 3.95)], o, 6, g, 'p_lamp', False); lathe('atlas', [(.30, 3.93), (.30, 3.99), (.12, 4.18), (.05, 4.22), (.07, 4.30), (0, 4.42)], o, 6, c, 'p_iron', False)
    for k in range(6): a = k * pi / 3; tube('atlas', [(cos(a) * .10, 3.42, sin(a) * .10), (cos(a) * .24, 3.95, sin(a) * .24)], .014, 3, c, 'p_iron')
    at(None, name='P_lamp_1'); lathe('atlas', [(.2, 0), (.17, .6), (.06, .9), (.05, 3.4)], o, 4, c, 'p_iron'); lathe('atlas', [(.10, 3.42), (.235, 3.95)], o, 4, g, 'p_lamp', False); lathe('atlas', [(.30, 3.95), (0, 4.35)], o, 4, c, 'p_iron', False)


def small():
    """prototypes: chimney pots (3 clays), window flower boxes (1 m, 3 plantings), wall lantern (N = +z)"""
    X, Z = (1, 0, 0), (0, 0, 1); o = (0, 0, 0)
    for i, c in enumerate([(.80, .36, .18), (.86, .62, .40), (.70, .28, .16)]):
        at(None, name='P_pot%s_0' % 'abc'[i]); lathe('atlas', [(.17, 0), (.13, .10), (.15, .50), (.21, .56), (.18, .70)], o, 7, c, 'p_clay', cols=[mul(c, .7), c, c, mul(c, 1.15), mul(c, .8)]); lathe('atlas', [(.18, .70), (0, .58)], o, 7, (.04, .03, .03), 'p_clay')
        at(None, name='P_pot%s_1' % 'abc'[i]); lathe('atlas', [(.16, 0), (.19, .70), (0, .66)], o, 4, c, 'p_clay', cols=[mul(c, .8), c, (.05, .03, .03)])
    for i, cs in enumerate([[(.95, .10, .18), (1, .92, .85), (.95, .10, .18), (.92, .30, .62)], [(1, .70, .08), (1, .42, .10), (1, .92, .85), (1, .70, .08)], [(.55, .20, .80), (.95, .45, .75), (.40, .30, .90), (1, .92, .85)]]):
        at(None, name='P_fbox%s_0' % 'abc'[i]); box('atlas', o, X, UP, Z, -.5, .5, 0, .22, .05, .36, (.14, .30, .20), skip='k', tex='p_wood', ch=.02)
        for k in range(4): blob('atlas', ((k - 1.5) * .24, .30 + .04 * (k % 2), .22 + .03 * (k % 2)), .19, (1, .85, .95), 0, k + i * 5, .12, (.03, .28, .06), cs[k], tex='p_flowers')
        for k in range(5): blob('leaf', ((k - 2) * .2, .17, .37), .10, (1, 1.3, .5), 0, k, .1, (.10, .3, .06), (.4, .75, .2))
    c = (.035, .04, .05); at(None, name='P_lantern_0'); p = (0, 0, .5)
    tube('atlas', [(0, .1, .02), (0, .46, .14), (0, .5, .5)], .028, 5, c, 'p_iron'); lathe('atlas', [(.09, -.02), (.16, .32)], p, 6, (1, .80, .42), 'p_lamp', False)
    lathe('atlas', [(.0, -.08), (.11, -.02), (.10, .0)], p, 6, c, 'p_iron', False); lathe('atlas', [(.20, .31), (.21, .35), (.07, .47), (.0, .56)], p, 6, c, 'p_iron', False)


def bunting():
    """strings of flags between facing houses over the Old Town footways"""
    n = 0; cs = [(.86, .08, .10), (1, .80, .12), (.08, .34, .70), (1, .96, .88), (.05, .46, .30)]
    for f in D['footLines']:
        acc = 0
        for i in range(len(f) - 1):
            a, b = f[i], f[i + 1]; L = hypot(b[0] - a[0], b[1] - a[1]); acc += L
            if L < 4 or acc < 17: continue
            mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if not ((140 < mx < 400 and -120 < mz < 75) or (-80 < mx < 270 and 120 < mz < 290)) or ground(mx, mz) > .1: continue
            nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; hit = []
            for s in (-1, 1):
                for k in range(4, 30):
                    if bld_at(mx + nx * s * k * .5, mz + nz * s * k * .5) >= 0: hit.append(s * k * .5); break
            if len(hit) < 2 or hit[1] - hit[0] < 5: continue
            if min(BLD[bld_at(mx + nx * h, mz + nz * h)]['h'] for h in hit) < 8: continue
            acc = 0; at('m', mx, mz); p0, p1 = [(mx + nx * h, 6.6, mz + nz * h) for h in hit]; W = hit[1] - hit[0]; m = max(6, int(W / .75)); n += 1
            pt = lambda t: (p0[0] + (p1[0] - p0[0]) * t, 6.6 - 4 * .9 * t * (1 - t), p0[2] + (p1[2] - p0[2]) * t); U = (nx, 0, nz); N = (U[2], 0, -U[0])
            for k in range(m):
                q, r = pt((k + .12) / m), pt((k + .88) / m); t = ((q[0] + r[0]) / 2, (q[1] + r[1]) / 2 - .62, (q[2] + r[2]) / 2)
                for s in (1, -1): quad('atlas', [q, r, t], tuple(v * s for v in N), auv('p_cloth')[:3], cs[k % 5])
    print('bunting strings', n)


BEDS = dict(beda=[], bedb=[], bedc=[])


def bed_protos():
    cs = [(.92, .08, .14), (1, .75, .10), (.80, .22, .66), (1, .96, .90), (.45, .20, .80), (1, .42, .10)]; r = 1.6
    for i, two in enumerate(((0, 3, 1), (4, 2, 3), (1, 5, 4))):
        at(None, name='P_bed%s_0' % 'abc'[i]); lathe('atlas', [(r + .1, 0), (r + .06, .10), (r - .06, .10), (r - .08, .05), (0, .09)], (0, 0, 0), 18, (.22, .12, .07), 'p_wood')
        for ring, (rr, m, sz) in enumerate(((1.38, 16, .22), (.92, 11, .23), (.45, 6, .24), (0, 1, .3))):
            for k in range(m): b = k * 2 * pi / m + ring; blob('atlas', (cos(b) * rr, .16 + .02 * ring, sin(b) * rr), sz, (1, .72, 1), 0, k + ring, .1, (.03, .26, .06), cs[two[ring % 3]], tex='p_flowers')
    U, N = (1, 0, 0), (0, 0, 1); o = (0, 0, 0)                               # awning module, 1.7 m wide, top edge at y 0
    for i, col in enumerate([(.78, .06, .05), (.05, .36, .28), (.08, .20, .52), (.95, .60, .08)]):
        at(None, name='P_awn%s_0' % 'abcd'[i]); w = 1.7 / 4
        for k in range(4):
            c = (1, .95, .84) if k % 2 else col; a, b = -.85 + k * w, -.85 + (k + 1) * w; q = lambda u, yy, d: comb(o, U, u, UP, yy, N, d); m = (a + b) / 2
            quad('atlas', [q(a, 0, .30), q(b, 0, .30), q(b, -.42, 1.25), q(a, -.42, 1.25)], (0, 1.5, 1), auv('p_cloth'), [mul(c, .85)] * 2 + [c] * 2)
            quad('atlas', [q(b, -.02, .30), q(a, -.02, .30), q(a, -.44, 1.25), q(b, -.44, 1.25)], (0, -1.5, -1), auv('p_cloth'), mul(c, .5))
            quad('atlas', [q(a, -.42, 1.25), q(b, -.42, 1.25), q(b, -.60, 1.27), q(m, -.69, 1.27), q(a, -.60, 1.27)], N, [auv('p_cloth')[j] for j in (0, 1, 2, 2, 3)], c)


def beds():
    """floral clock and round beds on the garden lawns near the fountain (flat plants, nothing solid)"""
    G = [clean_ring(p[0]) for p in D['grass']]; rnd = random.Random(12); done = []
    cs = [(.92, .08, .14), (1, .75, .10), (.80, .22, .66), (1, .96, .90), (.45, .20, .80), (1, .42, .10)]
    for t in range(4000):
        a, d = rnd.uniform(0, 6.3), rnd.uniform(16, 75); x, z = SPAWN[0] + cos(a) * d, SPAWN[1] + sin(a) * d; r = 1.6
        g = [q for q in G if in_ring(x, z, q)]
        if not g or min(seg_dist(x, z, g[0][i - 1], g[0][i]) for i in range(len(g[0]))) < r + .7 or ground(x, z) > .01 or any(hypot(x - e[0], z - e[1]) < 13 for e in done): continue
        if any(seg_dist(x, z, f[i], f[i + 1]) < r + 1.8 for f, q in FLB if q[0] < x < q[2] and q[1] < z < q[3] for i in range(len(f) - 1)): continue
        if any(hypot(x - q[0], z - q[2]) < 3 for q in D['tree']): continue
        done.append((x, z)); BEDS['bed' + 'abc'[len(done) % 3]].append([round(x, 2), 0, round(z, 2), round(rnd.uniform(0, 6), 2), 1, 1, 1])
        if len(done) >= 14: break
    print('beds', len(done))


def slope():
    R, AL = rays(); rnd = random.Random(21); T, S = [], []
    from p2_tenements import bld_at
    for i, (b, d, al) in enumerate(R):
        def spot(f):
            s = 14.0
            for _ in range(30): s = .5 * s + .5 * f * radius(b[0] + d[0] * s, b[1] + d[1] * s)
            x, z = b[0] + d[0] * s, b[1] + d[1] * s; t, off = ramp_t(x, z); return x, z, -.05 < t < 1 and abs(off) < 28
        if i % 4 == 0:
            x, z, bad = spot(.992)
            if not bad and bld_at(x, z) < 0 and all(hypot(x - q[0], z - q[2]) > 9 for q in T): T.append([round(x, 2), .6, round(z, 2), round(i * 2.3 % 6.28, 2)] + [round(rnd.uniform(.72, 1.05), 2)] * 3)
        for f in (.97,):
            if rnd.random() < .34:
                x, z, bad = spot(f)
                if not bad: s = round(rnd.uniform(1.0, 1.9), 2); S.append([round(x, 2), .1, round(z, 2), round(i * 1.7 % 6.28, 2), s, s, s])
    for q in json.load(open(HERE + '/cache/ledges.json')):                  # bushes sit on the crag's ledges (p3)
        if rnd.random() < .5: s = round(min(1.5, q[3] * .42) * rnd.uniform(.7, 1.1), 2); S.append([round(q[0], 2), round(q[1], 2), round(q[2], 2), round(rnd.uniform(0, 6.2), 2), s, round(s * .85, 2), s])
    INST['treeb'] = dict(d=[34, 90], s=T); INST['bush'] = dict(d=[45], s=S); print('slope trees', len(T), 'bushes', len(S))


if __name__ == '__main__':
    tree('tree', 3, (.07, .20, .05), (.50, .74, .20)); tree('treeb', 9, (.05, .17, .06), (.30, .58, .20), 6.6); bush(); lamp(); small(); bed_protos(); bunting(); beds(); slope()
    dx, dz = MILE[0] - GATE[0], MILE[1] - GATE[1]; L = hypot(dx, dz)     # lamps on the esplanade (as before: standing on the parapets' inner side)
    INST['lamp'] = dict(d=[35, 260], s=[[round(GATE[0] + dx * t - dz / L * o, 2), round(ground(GATE[0] + dx * t - dz / L * o, GATE[1] + dz * t + dx / L * o), 2), round(GATE[1] + dz * t + dx / L * o, 2), 0, 1, 1, 1] for t in (.26, .36, .58, .80) for o in (-13.0, 13.0)])
    G = json.load(open(HERE + '/cache/gen.json'))
    for i in range(3): INST['pot' + 'abc'[i]] = dict(d=[38, 150], s=[q[:3] + [0, 1, 1, 1] for q in G['inst']['pot'] if q[3] == i])
    for k in ('fboxa', 'fboxb', 'fboxc', 'lantern'): INST[k] = dict(d=[60], s=G['inst'][k])
    for k in BEDS: INST[k] = dict(d=[60], s=BEDS[k])
    for k in ('awna', 'awnb', 'awnc', 'awnd'): INST[k] = dict(d=[70], s=G['inst'][k])
    INST['tree'] = dict(d=[26, 70], s=[[t[0], t[1], t[2], round(t[0] * 2.3 % 6.28, 2)] + [t[3]] * 3 for t in D['tree']])
    json.dump(INST, open(HERE + '/cache/inst.json', 'w')); save('p5')
