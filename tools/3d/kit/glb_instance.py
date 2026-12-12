"""Turn the 'P_<key>' prototype nodes of a GLB into GPU instances (EXT_mesh_gpu_instancing), placed from <glb>.inst.json
({key: [[x, y, z, yaw, sx, sy, sz], ...]} in game coordinates = glTF y-up coordinates).
usage: python3 glb_instance.py <in.glb> <inst.json> <out.glb>
One prototype = one draw call and one copy of its mesh, however many windows/doors/lamps use it."""
import json, struct, sys, math, re


def quantize(J, BIN):
    """KHR_mesh_quantization for the static meshes (not the instanced prototypes): positions as normalised int16 with
    the scale/offset moved onto the node, normals as normalised int8, indices as uint16 where they fit. ~2.5x smaller."""
    def acc_data(ai):
        a = J['accessors'][ai]
        bv = J['bufferViews'][a['bufferView']]
        o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        fmt = {5126: 'f', 5125: 'I', 5123: 'H', 5121: 'B'}[a['componentType']]
        sz = struct.calcsize(fmt)
        st = bv.get('byteStride', n * sz)
        return [struct.unpack_from('<%d%s' % (n, fmt), BIN, o + i * st) for i in range(a['count'])]
    new = bytearray()
    views = []

    def add(raw, stride=None, target=None):
        while len(new) % 4:
            new.append(0)
        v = {'buffer': 0, 'byteOffset': len(new), 'byteLength': len(raw)}
        if stride:
            v['byteStride'] = stride
        if target:
            v['target'] = target
        new.extend(raw)
        views.append(v)
        return len(views) - 1
    accs = []
    node_of = {}
    for ni, nd in enumerate(J['nodes']):
        if 'mesh' in nd:
            node_of.setdefault(nd['mesh'], []).append(ni)
    for mi, m in enumerate(J['meshes']):
        nodes = node_of.get(mi, [])
        inst = any(J['nodes'][n].get('name', '').startswith('P_') for n in nodes) or len(nodes) != 1
        for pr in m['primitives']:
            at = pr['attributes']
            P = acc_data(at['POSITION'])
            if inst:
                lo = [min(p[i] for p in P) for i in range(3)]
                hi = [max(p[i] for p in P) for i in range(3)]
                raw = b''.join(struct.pack('<3f', *p) for p in P)
                accs.append({'bufferView': add(raw, 12, 34962), 'componentType': 5126, 'count': len(P), 'type': 'VEC3', 'min': lo, 'max': hi})
                at['POSITION'] = len(accs) - 1
            else:
                lo = [min(p[i] for p in P) for i in range(3)]
                hi = [max(p[i] for p in P) for i in range(3)]
                c = [(lo[i] + hi[i]) / 2 for i in range(3)]
                h = [max((hi[i] - lo[i]) / 2, 1e-4) for i in range(3)]
                q = [[max(-32767, min(32767, int(round((p[i] - c[i]) / h[i] * 32767)))) for i in range(3)] for p in P]
                raw = b''.join(struct.pack('<3hxx', *v) for v in q)
                accs.append({'bufferView': add(raw, 8, 34962), 'componentType': 5122, 'normalized': True, 'count': len(P), 'type': 'VEC3',
                             'min': [min(v[i] for v in q) for i in range(3)], 'max': [max(v[i] for v in q) for i in range(3)]})   # raw component values (spec)
                at['POSITION'] = len(accs) - 1
                nd = J['nodes'][nodes[0]]
                nd['translation'] = c
                nd['scale'] = h
            if 'NORMAL' in at:
                N = acc_data(at['NORMAL'])
                raw = b''.join(struct.pack('<3bx', *[max(-127, min(127, int(round(v * 127)))) for v in n]) for n in N)
                accs.append({'bufferView': add(raw, 4, 34962), 'componentType': 5120, 'normalized': True, 'count': len(N), 'type': 'VEC3'})
                at['NORMAL'] = len(accs) - 1
            for k in [k for k in at if k not in ('POSITION', 'NORMAL')]:
                a0 = J['accessors'][at[k]]
                bv = J['bufferViews'][a0['bufferView']]
                n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a0['type']]
                csz = {5126: 4, 5125: 4, 5123: 2, 5122: 2, 5121: 1, 5120: 1}[a0['componentType']]
                el = n * csz
                st = bv.get('byteStride', el)
                o = bv.get('byteOffset', 0) + a0.get('byteOffset', 0)
                raw = b''.join(bytes(BIN[o + i * st:o + i * st + el]) + b'\0' * ((-el) % 4) for i in range(a0['count']))
                a2 = {kk: vv for kk, vv in a0.items() if kk not in ('bufferView', 'byteOffset')}
                a2['bufferView'] = add(raw, el + (-el) % 4, 34962)
                accs.append(a2)
                at[k] = len(accs) - 1
            if 'indices' in pr:
                I = [i[0] for i in acc_data(pr['indices'])]
                big = max(I) > 65535
                raw = struct.pack('<%d%s' % (len(I), 'I' if big else 'H'), *I)
                accs.append({'bufferView': add(raw, None, 34963), 'componentType': 5125 if big else 5123, 'count': len(I), 'type': 'SCALAR'})
                pr['indices'] = len(accs) - 1
    J['accessors'] = accs
    J['bufferViews'] = views
    for k in ('extensionsUsed', 'extensionsRequired'):
        J.setdefault(k, [])
        if 'KHR_mesh_quantization' not in J[k]:
            J[k].append('KHR_mesh_quantization')
    return new


TILE = 200.0     # metres; detail parts are split into tiles the game hides when far from the camera (glass stays)
NOTILE = ('glass', 'glassL', 'glass_tall', 'glassL_tall', 'lancet_g', 'lancet_gL', 'dorm_g', 'rail', 'lamp', 'lampglobe', 'lampcap')


def tiles(key, lst):
    if key in NOTILE or key.startswith(('glass', 'K_')) or len(lst) < 400:
        return {None: lst}
    out = {}
    for e in lst:
        out.setdefault((int(math.floor(e[0] / TILE)), int(math.floor(e[2] / TILE))), []).append(e)
    return out


def main(src, ij, dst):
    d = open(src, 'rb').read()
    assert d[:4] == b'glTF'
    jl = struct.unpack('<I', d[12:16])[0]
    J = json.loads(d[20:20 + jl])
    off = 20 + jl
    bl = struct.unpack('<I', d[off:off + 4])[0]
    BIN = bytearray(d[off + 8:off + 8 + bl])
    assert not J.get('images'), 'textures: not handled here'
    if 'KHR_draco_mesh_compression' not in J.get('extensionsUsed', []):
        BIN = quantize(J, BIN)       # Draco-compressed exports are already small: only add the instancing
    I = json.load(open(ij))
    used = 0
    scene_nodes = J['scenes'][J.get('scene', 0)]['nodes']
    for ni in range(len(J['nodes'])):
        node = J['nodes'][ni]
        nm = re.sub(r'\.\d{3}$', '', node.get('name', ''))      # Blender adds .001 when another scene has the same name
        if not nm.startswith('P_'):
            continue
        lst = I.get(nm[2:])
        if not lst:
            continue
        for k in ('translation', 'rotation', 'scale', 'matrix'):
            node.pop(k, None)
        first = True
        for t, part in tiles(nm[2:], lst).items():
            if first:
                nd = node
                first = False
            else:
                nd = {'name': nm, 'mesh': node['mesh']}
                J['nodes'].append(nd)
                scene_nodes.append(len(J['nodes']) - 1)
            if t is not None:
                nd['name'] = '%s@%d_%d' % (nm, t[0], t[1])
            attrs = {}
            unit = all(abs(e[4] - 1) < 1e-4 and abs(e[5] - 1) < 1e-4 and abs(e[6] - 1) < 1e-4 for e in part)
            for an, n, fn in (('TRANSLATION', 3, lambda e: e[0:3]),
                              ('ROTATION', 4, lambda e: [0.0, math.sin(e[3] / 2), 0.0, math.cos(e[3] / 2)]),
                              ('SCALE', 3, lambda e: e[4:7])):
                if an == 'SCALE' and unit:
                    continue
                vals = [fn(e) for e in part]
                while len(BIN) % 4:
                    BIN.append(0)
                bo = len(BIN)
                short = an == 'ROTATION'
                for v in vals:
                    if short:
                        BIN += struct.pack('<4h', *[max(-32767, min(32767, int(round(c * 32767)))) for c in v])
                    else:
                        BIN += struct.pack('<%df' % n, *v)
                J['bufferViews'].append({'buffer': 0, 'byteOffset': bo, 'byteLength': len(vals) * n * (2 if short else 4)})
                acc = {'bufferView': len(J['bufferViews']) - 1, 'componentType': 5122 if short else 5126, 'count': len(vals), 'type': 'VEC%d' % n}
                if short:
                    acc['normalized'] = True
                if an == 'TRANSLATION':
                    acc['min'] = [min(v[i] for v in vals) for i in range(3)]
                    acc['max'] = [max(v[i] for v in vals) for i in range(3)]
                J['accessors'].append(acc)
                attrs[an] = len(J['accessors']) - 1
            nd.setdefault('extensions', {})['EXT_mesh_gpu_instancing'] = {'attributes': attrs}
            used += len(part)
    J.setdefault('extensionsUsed', [])
    if 'EXT_mesh_gpu_instancing' not in J['extensionsUsed']:
        J['extensionsUsed'].append('EXT_mesh_gpu_instancing')
    while len(BIN) % 4:
        BIN.append(0)
    J['buffers'][0]['byteLength'] = len(BIN)
    js = json.dumps(J, separators=(',', ':')).encode()
    while len(js) % 4:
        js += b' '
    out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(BIN))
    out += struct.pack('<I', len(js)) + b'JSON' + js + struct.pack('<I', len(BIN)) + b'BIN\x00' + bytes(BIN)
    open(dst, 'wb').write(out)
    print('instanced', used, 'parts on', sum(1 for n in J['nodes'] if 'extensions' in n), 'prototypes ->', dst, len(out), 'bytes')


if __name__ == '__main__':
    main(*sys.argv[1:4])
