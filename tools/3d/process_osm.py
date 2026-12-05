import sys, os, json, math, urllib.request, urllib.parse, time
D = sys.argv[1]
sys.path.insert(0, os.path.join(D, 'pylib'))
from shapely.geometry import Polygon, LineString, MultiPolygon, box, Point, mapping
from shapely.ops import unary_union, linemerge, split
import shapely

UA = {'User-Agent': 'OurLittleWorld/0.1 (personal game project)'}
LAT0, LON0 = 25.0805, 55.1400
KX = math.cos(math.radians(LAT0)) * 111320.0
KZ = 110540.0
def xz(lon, lat):
    return ((lon - LON0) * KX, -(lat - LAT0) * KZ)

j = json.load(open(os.path.join(D, 'osm_marina.json')))
cpath = os.path.join(D, 'osm_coast.json')
if not os.path.exists(cpath):
    q = '[out:json][timeout:60];way["natural"="coastline"](25.060,55.115,25.100,55.165);out body;>;out skel qt;'
    for attempt in range(4):
        try:
            r = urllib.request.Request('https://overpass-api.de/api/interpreter', data=('data=' + urllib.parse.quote(q)).encode(), headers=UA)
            data = urllib.request.urlopen(r, timeout=120).read(); json.loads(data)
            open(cpath, 'wb').write(data); break
        except Exception as e:
            print('retry coast', e); time.sleep(5)
c = json.load(open(cpath))

nodes = {}
for e in j['elements'] + c['elements']:
    if e['type'] == 'node': nodes[e['id']] = xz(e['lon'], e['lat'])
ways = {e['id']: e for e in j['elements'] if e['type'] == 'way'}

def coords(w):
    return [nodes[n] for n in w['nodes'] if n in nodes]

H = 520
CORE = box(-H, -H, H, H)

# ---- sea from coastline ----
coast_lines = [LineString([nodes[n] for n in e['nodes'] if n in nodes]) for e in c['elements'] if e['type'] == 'way']
coast = linemerge(unary_union(coast_lines))
BIG = box(-1500, -1500, 1500, 1500)
pieces = list(split(BIG, coast).geoms) if not coast.is_empty else [BIG]
bcent = []
for w in ways.values():
    t = w.get('tags', {})
    if 'building' in t:
        cc = coords(w)
        if len(cc) >= 3: bcent.append(Point(sum(p[0] for p in cc) / len(cc), sum(p[1] for p in cc) / len(cc)))
def score(p): return sum(p.contains(b) for b in bcent)
pieces.sort(key=score)
sea = unary_union([p for p in pieces if score(p) == 0 and p.area < BIG.area * 0.95]) if len(pieces) > 1 else Polygon()
print('pieces', len(pieces), [round(p.area) for p in pieces], 'sea area', round(sea.area))

# ---- water polygons ----
water = [sea]
for e in j['elements']:
    t = e.get('tags', {})
    if e['type'] == 'way' and t.get('natural') == 'water':
        cc = coords(e)
        if len(cc) >= 4: water.append(Polygon(cc).buffer(0))
    if e['type'] == 'relation' and t.get('natural') == 'water':
        outers = [LineString(coords(ways[m['ref']])) for m in e['members'] if m['type'] == 'way' and m['role'] == 'outer' and m['ref'] in ways]
        inners = [LineString(coords(ways[m['ref']])) for m in e['members'] if m['type'] == 'way' and m['role'] == 'inner' and m['ref'] in ways]
        from shapely.ops import polygonize
        op = unary_union(list(polygonize(unary_union(outers))))
        ip = unary_union(list(polygonize(unary_union(inners)))) if inners else Polygon()
        water.append(op.difference(ip))
water = unary_union([w for w in water if not w.is_empty]).buffer(0)
land = CORE.difference(water).buffer(0)

def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']
def rnd(seq): return [[round(x, 1), round(y, 1)] for x, y in seq]
def pj(p):
    p = shapely.geometry.polygon.orient(p.simplify(0.3), 1.0)
    return [rnd(list(p.exterior.coords)[:-1])] + [rnd(list(i.coords)[:-1]) for i in p.interiors]

# ---- roads ----
WID = {'motorway': 22, 'motorway_link': 8, 'trunk': 18, 'primary': 15, 'primary_link': 7, 'secondary': 12, 'secondary_link': 7,
       'tertiary': 10, 'residential': 8, 'unclassified': 7, 'service': 5.5}
road_polys = []; road_lines = []; foot_lines = []
for w in ways.values():
    t = w.get('tags', {}); hw = t.get('highway')
    if not hw: continue
    cc = coords(w)
    if len(cc) < 2: continue
    ls = LineString(cc)
    if hw in WID:
        if t.get('tunnel') == 'yes': continue
        road_polys.append(ls.buffer(WID[hw] / 2, cap_style='round', join_style='round', quad_segs=4))
        if hw in ('primary', 'secondary', 'tertiary', 'residential', 'motorway', 'trunk') and ls.intersects(CORE):
            road_lines.append({'c': hw, 'w': WID[hw], 'p': rnd(ls.intersection(CORE).coords) if ls.intersection(CORE).geom_type == 'LineString' else rnd(cc)})
    elif hw in ('footway', 'pedestrian', 'path') and ls.intersects(CORE):
        foot_lines.append(rnd(cc))
roads = unary_union(road_polys).intersection(CORE).buffer(0)

# ---- surfaces ----
grass = []; sand = []; pools = []
for w in ways.values():
    t = w.get('tags', {}); cc = coords(w)
    if len(cc) < 4: continue
    pg = Polygon(cc).buffer(0)
    if t.get('landuse') == 'grass' or t.get('leisure') in ('park', 'garden', 'pitch'): grass.append(pg)
    elif t.get('natural') == 'beach': sand.append(pg)
    elif t.get('leisure') == 'swimming_pool': pools.append(pg)
grass = unary_union(grass).intersection(land).difference(roads) if grass else Polygon()
sand = unary_union(sand).intersection(land) if sand else Polygon()
pools = unary_union(pools).intersection(land) if pools else Polygon()

# ---- buildings ----
blds = []
for w in ways.values():
    t = w.get('tags', {})
    if 'building' not in t or t.get('building') in ('roof', 'construction'): continue
    cc = coords(w)
    if len(cc) < 4: continue
    pg = Polygon(cc).buffer(0)
    if pg.is_empty or not pg.intersects(CORE): continue
    h = None
    try: h = float(t.get('height', '').split()[0])
    except Exception: pass
    if h is None and t.get('building:levels'):
        try: h = float(t['building:levels']) * 3.4 + 4
        except Exception: pass
    if h is None: h = 7 if pg.area < 250 else 16
    for p in polys(pg):
        blds.append({'h': round(h, 1), 'n': t.get('name', ''), 'p': pj(p)})

# ---- spawn near marina edge on a footway, close to center ----
marina = [p for p in polys(water) if not p.intersects(box(-H, -H, -H + 1, H))]
best = None
for fl in foot_lines:
    for pt in fl:
        P = Point(pt)
        if not land.contains(P) or roads.contains(P): continue
        if any(Polygon(b['p'][0]).buffer(1.5).contains(P) for b in blds): continue
        dw = water.distance(P)
        if 4 < dw < 14:
            dc = math.hypot(pt[0], pt[1])
            if best is None or dc < best[0]: best = (dc, pt)
spawn = best[1] if best else [0, 0]

out = {'origin': [LAT0, LON0], 'half': H, 'land': [pj(p) for p in polys(land)], 'roads': [pj(p) for p in polys(roads)],
       'grass': [pj(p) for p in polys(grass)], 'sand': [pj(p) for p in polys(sand)], 'pools': [pj(p) for p in polys(pools)],
       'water': [pj(p) for p in polys(water.intersection(box(-1400, -1400, 1400, 1400)))], 'buildings': blds,
       'roadLines': road_lines, 'footLines': foot_lines, 'spawn': spawn,
       'attribution': 'Map data (c) OpenStreetMap contributors, ODbL'}
json.dump(out, open(os.path.join(D, 'city.json'), 'w'), separators=(',', ':'))
print('OK buildings', len(blds), 'roads', len(out['roads']), 'land', len(out['land']), 'water', len(out['water']), 'spawn', spawn,
      'size', os.path.getsize(os.path.join(D, 'city.json')))
