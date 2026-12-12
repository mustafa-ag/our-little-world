"""Prepares the data the europe Cartoon builders need (run in the repo, not in Blender):
   python3 tools/3d/kit/europe_data.py <place> <out.json>
It repeats what the game's prepareXxx(city) does to city.buildings (landmarks taken out, heights changed), so the
cartoon buildings sit on exactly the footprints the game uses for collision (blds: outer ring, height h + y0)."""
import json, sys, math, re, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', '3d')

def centroid(r):
    return [sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)]

def foot_ang(r):
    best, ang = 0, 0
    for i in range(len(r)):
        a, b = r[i], r[(i + 1) % len(r)]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L > best:
            best, ang = L, math.atan2(b[1] - a[1], b[0] - a[0])
    return ang

def in_poly(x, z, poly):
    ins = False
    for ring in poly:
        n = len(ring)
        j = n - 1
        for i in range(n):
            xi, zi = ring[i]; xj, zj = ring[j]
            if (zi > z) != (zj > z) and x < (xj - xi) * (z - zi) / (zj - zi) + xi:
                ins = not ins
            j = i
    return ins

def take(city, rx):
    for i, b in enumerate(city['buildings']):
        if re.search(rx, b.get('n', ''), re.I):
            b = city['buildings'].pop(i)
            return {'c': centroid(b['p'][0]), 'ang': foot_ang(b['p'][0])}
    return None

def westminster(city):
    out = {}
    out['bigben'] = take(city, r'^elizabeth tower$')
    out['victoria'] = take(city, r'^victoria tower$')
    out['eye'] = take(city, r'london eye')
    G = re.compile(r'palace of westminster|westminster hall|st\.? stephen|parliament|jewel tower|chapter house|westminster abbey|st margaret|supreme court|portcullis|church house|middlesex|methodist central', re.I)
    for b in city['buildings']:
        if G.search(b.get('n', '')):
            b['v'] = 13
            b['h'] = 34 if re.search('abbey', b['n'], re.I) else 26 if re.search('palace|westminster hall', b['n'], re.I) else max(b['h'], 18)
    # Westminster Bridge parapets: same walk as placeLondon (3 m steps along road lines, off the land)
    rails = []
    for r in city['roadLines']:
        p = r['p']
        for i in range(len(p) - 1):
            a, b = p[i], p[i + 1]
            dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz)
            if l < 1:
                continue
            nx, nz = -dz / l, dx / l
            s = 0.0
            while s < l:
                x, z = a[0] + dx * s / l, a[1] + dz * s / l
                if not any(in_poly(x, z, L) for L in city['land']):
                    for sd in (-1, 1):
                        rails.append([round(x + nx * (r['w'] / 2 + .4) * sd, 2), round(z + nz * (r['w'] / 2 + .4) * sd, 2),
                                      round(-math.atan2(dz, dx), 4), 1 if round(s / 3) % 6 == 0 else 0])
                s += 3
    out['rails'] = rails
    return out

def westend(city):
    # placeLondon 'we': the Soho Square hut stands at the centre of the lawn nearest her arrival, turned to its longest edge
    sp = city['spawn']
    best, bd = None, 1e9
    for g in city['grass']:
        c = centroid(g[0])
        d = math.hypot(c[0] - sp[0], c[1] - sp[1])
        if d < bd:
            bd, best = d, (g, c)
    out = {}
    if best and bd < 90:
        out['hut'] = {'c': best[1], 'ang': foot_ang(best[0][0]), 'ring': best[0][0]}
        out['spawn_game'] = [best[1][0], best[1][1] - 12]
    return out


PLACES = {'westminster': ('city_westminster.json', westminster), 'westend': ('city_westend.json', westend)}

if __name__ == '__main__':
    place, dst = sys.argv[1], sys.argv[2]
    f, prep = PLACES[place]
    city = json.load(open(os.path.join(ROOT, f)))
    extra = prep(city)
    bl = []
    for b in city['buildings']:
        bl.append({'r': b['p'][0], 'h': max(4, b['h']), 'y0': b.get('y0', 0), 'n': b.get('n', ''), 'v': b.get('v')})
    data = {'place': place, 'spawn': city['spawn'], 'buildings': bl, 'land': city['land'], 'water': city['water'],
            'roads': city['roads'], 'grass': city['grass'], 'roadLines': city['roadLines'], 'half': city['half']}
    data.update(extra)
    if place == 'westminster':
        data['spawn_game'] = [177.506, -22.108]   # placeLondon moves her onto the bridge
    json.dump(data, open(dst, 'w'))
    print(place, 'buildings', len(bl), 'hsum', sum(b['h'] for b in city['buildings']), {k: (len(v) if isinstance(v, list) else v) for k, v in extra.items()})
